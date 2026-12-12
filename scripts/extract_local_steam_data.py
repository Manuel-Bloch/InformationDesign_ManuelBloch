"""Export game information from local Steam files without network access."""

from __future__ import annotations

import csv
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable, Iterator


STEAM_ROOT = Path(r"C:\Program Files (x86)\Steam")
OUTPUT_ROOT = Path(__file__).resolve().parents[1] / "data" / "raw" / "steam" / "local"

ACCOUNT_FIELDS = [
    "account_id",
    "app_id",
    "name",
    "total_playtime_minutes",
    "recent_playtime_minutes",
    "last_played_timestamp",
]
INSTALLED_FIELDS = ["app_id", "name", "last_played_timestamp"]
CONFIG_FIELDS = {
    "name": "name",
    "playtime": "total_playtime_minutes",
    "playtime_forever": "total_playtime_minutes",
    "playtime2wks": "recent_playtime_minutes",
    "playtime2weeks": "recent_playtime_minutes",
    "playtime_2weeks": "recent_playtime_minutes",
    "lastplayed": "last_played_timestamp",
}
TOKEN = re.compile(
    r'(?P<quoted>"(?:\\.|[^"\\])*")|(?P<brace>[{}])|'
    r'(?P<comment>//[^\r\n]*)|(?P<bare>[^\s{}"]+)'
)


class VDFError(ValueError):
    """A local Steam VDF file has invalid or unsupported syntax."""


def vdf_tokens(path: Path) -> Iterator[tuple[str, str]]:
    with path.open(encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            position = 0
            while position < len(line):
                if line[position].isspace():
                    position += 1
                    continue
                match = TOKEN.match(line, position)
                if match is None:
                    raise VDFError(f"Invalid VDF syntax on line {line_number}.")
                position = match.end()
                kind = match.lastgroup
                if kind == "comment":
                    break
                if kind is not None:
                    yield kind, match.group()


def decode_vdf(token: str) -> str:
    if not token.startswith('"'):
        return token
    content = token[1:-1]
    return re.sub(r'\\(["\\])', r"\1", content)


def selected_entries(
    path: Path, keep: Callable[[tuple[str, ...]], bool]
) -> Iterator[tuple[tuple[str, ...], str]]:
    """Parse structure but decode values only for explicitly selected keys."""
    sections: list[str] = []
    pending: str | None = None
    for kind, token in vdf_tokens(path):
        if kind == "brace":
            if token == "{":
                if pending is None:
                    raise VDFError("Unexpected opening brace.")
                sections.append(pending)
                pending = None
            else:
                if pending is not None or not sections:
                    raise VDFError("Unexpected closing brace.")
                sections.pop()
            continue
        if pending is None:
            if kind == "bare" and token.startswith("[$") and token.endswith("]"):
                continue
            pending = decode_vdf(token)
        else:
            entry_path = (*sections, pending)
            if keep(entry_path):
                yield entry_path, decode_vdf(token)
            pending = None
    if sections or pending is not None:
        raise VDFError("Unexpected end of VDF file.")


def warning(message: str) -> None:
    print(f"Warning: {message}", file=sys.stderr)


def config_key(path: tuple[str, ...]) -> bool:
    parts = tuple(part.casefold() for part in path)
    return (
        len(parts) == 7
        and parts[:5] == ("userlocalconfigstore", "software", "valve", "steam", "apps")
        and parts[5].isdigit()
        and parts[6] in CONFIG_FIELDS
    )


def manifest_key(path: tuple[str, ...]) -> bool:
    parts = tuple(part.casefold() for part in path)
    return len(parts) == 2 and parts[0] == "appstate" and parts[1] in {
        "appid",
        "name",
        "lastplayed",
    }


def library_key(path: tuple[str, ...]) -> bool:
    parts = tuple(part.casefold() for part in path)
    return (
        len(parts) in (2, 3)
        and parts[0] == "libraryfolders"
        and parts[1].isdigit()
        and (len(parts) == 2 or parts[2] == "path")
    )


def steam_libraries(root: Path) -> list[Path]:
    libraries = [root]
    config = root / "steamapps" / "libraryfolders.vdf"
    if not config.is_file():
        warning("Steam libraryfolders.vdf was not found; only the primary library will be scanned.")
        return libraries
    try:
        for _, value in selected_entries(config, library_key):
            candidate = Path(value)
            if not candidate.is_absolute():
                warning("Ignoring a Steam library with a non-absolute path.")
            elif candidate not in libraries:
                libraries.append(candidate)
    except (OSError, UnicodeError, VDFError) as error:
        warning(f"Could not fully read libraryfolders.vdf ({type(error).__name__}).")
    return libraries


def installed_games(libraries: list[Path]) -> dict[str, dict[str, str]]:
    games: dict[str, dict[str, str]] = {}
    for library in libraries:
        directory = library / "steamapps"
        if not directory.is_dir():
            warning(f"Steam library has no accessible steamapps directory: {directory}")
            continue
        for manifest in sorted(directory.glob("appmanifest_*.acf")):
            try:
                values = {
                    path[-1].casefold(): value
                    for path, value in selected_entries(manifest, manifest_key)
                }
            except (OSError, UnicodeError, VDFError) as error:
                warning(f"Could not read {manifest.name} ({type(error).__name__}).")
                continue
            app_id = values.get("appid", "")
            if not app_id.isdigit():
                warning(f"Manifest {manifest.name} has no valid app ID.")
                continue
            game = {
                "app_id": app_id,
                "name": values.get("name", ""),
                "last_played_timestamp": values.get("lastplayed", ""),
            }
            if app_id in games and games[app_id] != game:
                warning(f"App {app_id} appears in multiple libraries with differing metadata.")
            else:
                games[app_id] = game
    return games


def account_games(root: Path, installed: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    userdata = root / "userdata"
    if not userdata.is_dir():
        warning("Steam userdata directory was not found.")
        return []
    configs = sorted(userdata.glob("*/config/localconfig.vdf"))
    if not configs:
        warning("No localconfig.vdf files were found.")
    rows: list[dict[str, str]] = []
    for config in configs:
        account_id = config.parent.parent.name
        if not account_id.isdigit():
            warning("Ignoring a localconfig.vdf in a non-numeric account directory.")
            continue
        games: dict[str, dict[str, str]] = {}
        try:
            for path, value in selected_entries(config, config_key):
                app_id = path[-2]
                field = CONFIG_FIELDS[path[-1].casefold()]
                game = games.setdefault(app_id, {"account_id": account_id, "app_id": app_id})
                game[field] = value
        except (OSError, UnicodeError, VDFError) as error:
            warning(f"Could not fully read a localconfig.vdf ({type(error).__name__}).")
        for app_id, game in games.items():
            if not game.get("name"):
                game["name"] = installed.get(app_id, {}).get("name", "")
            rows.append(game)
    return rows


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    if not STEAM_ROOT.is_dir():
        print(f"Error: Steam directory not found: {STEAM_ROOT}", file=sys.stderr)
        return 1
    try:
        installed = installed_games(steam_libraries(STEAM_ROOT))
        accounts = account_games(STEAM_ROOT, installed)
        if not installed and not accounts:
            print("Error: No local Steam game data was found.", file=sys.stderr)
            return 1
        OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        account_path = OUTPUT_ROOT / f"account_games_{stamp}.csv"
        installed_path = OUTPUT_ROOT / f"installed_games_{stamp}.csv"
        write_csv(account_path, ACCOUNT_FIELDS, accounts)
        write_csv(installed_path, INSTALLED_FIELDS, list(installed.values()))
    except OSError as error:
        print(f"Error: Could not access or write local Steam data ({type(error).__name__}).", file=sys.stderr)
        return 1
    print(f"Saved {len(accounts)} account game rows and {len(installed)} installed game rows to {OUTPUT_ROOT}.")
    print("Blank fields mean the corresponding data was not available locally.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
