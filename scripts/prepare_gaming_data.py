"""Prepare privacy-filtered gaming data from the local raw exports."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tempfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
RIOT = ROOT / "data" / "raw" / "riot" / "json"
STEAM = ROOT / "data" / "raw" / "steam"
OUTPUT = ROOT / "src" / "lib" / "data" / "gaming.json"
LONG_SESSION_SECONDS = 12 * 60 * 60
OBSERVATION_START = date(2025, 11, 20)
OBSERVATION_END = date(2026, 11, 20)
LOCAL_TIMEZONE = ZoneInfo("Europe/Berlin")
MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}


class PreparationError(ValueError):
    """The input data cannot be prepared safely."""


def read_json(path: Path) -> Any:
    try:
        with path.open(encoding="utf-8-sig") as file:
            return json.load(file)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise PreparationError(f"Unable to read valid JSON from {path.name}.") from error


def read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames or not {"date", "type", "total"} <= set(reader.fieldnames):
                raise PreparationError("Steam purchase CSV is missing required columns.")
            return list(reader)
    except (OSError, UnicodeError, csv.Error) as error:
        raise PreparationError(f"Unable to read valid CSV from {path.name}.") from error


def require_dict(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PreparationError(f"{label} must be an object.")
    return value


def require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise PreparationError(f"{label} must be a list.")
    return value


def require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PreparationError(f"{label} must be nonempty text.")
    return value.strip()


def optional_text(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise PreparationError(f"{label} must be text or missing.")
    return value.strip() or None


def require_int(value: Any, label: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise PreparationError(f"{label} must be an integer of at least {minimum}.")
    return value


def utc_date(timestamp_ms: Any, label: str) -> datetime:
    value = require_int(timestamp_ms, label, 1)
    try:
        return datetime.fromtimestamp(value / 1000, tz=timezone.utc)
    except (OverflowError, OSError, ValueError) as error:
        raise PreparationError(f"{label} is not a valid timestamp.") from error


def steam_datetime(value: Any, label: str) -> datetime:
    text = require_text(value, label)
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as error:
        raise PreparationError(f"{label} is not a valid timestamp.") from error
    if parsed.utcoffset() is not None:
        raise PreparationError(f"{label} unexpectedly has a timezone; review its handling.")
    return parsed


def steam_export(name: str | None) -> Path:
    if name:
        if Path(name).name != name or name in {".", ".."}:
            raise PreparationError("Select a Steam export by its folder name only.")
        candidate = STEAM / name
        if not candidate.is_dir():
            raise PreparationError("The selected Steam export folder does not exist.")
        return candidate
    candidates = sorted(
        path for path in STEAM.iterdir()
        if path.is_dir() and (path / "json" / "steam_sessions.json").is_file()
    )
    if len(candidates) != 1:
        raise PreparationError(
            "Expected one Steam session export; choose a folder with --steam-export."
        )
    return candidates[0]


def in_observation_period(value: date) -> bool:
    return OBSERVATION_START <= value <= OBSERVATION_END


def prepare_riot() -> tuple[dict[str, Any], set[str]]:
    profile = require_dict(read_json(RIOT / "summoner.json"), "Riot profile")
    puuid = require_text(profile.get("puuid"), "Riot PUUID")
    history = require_list(read_json(RIOT / "match_ids.json"), "Riot match history")
    if not all(isinstance(item, str) and re.fullmatch(r"[A-Za-z0-9_-]+", item) for item in history):
        raise PreparationError("Riot match history contains an invalid match ID.")
    if len(set(history)) != len(history) or not history:
        raise PreparationError("Riot match history is empty or contains duplicate IDs.")

    match_dir = RIOT / "matches"
    expected = set(history)
    found = {path.stem for path in match_dir.glob("*.json")}
    if expected != found:
        raise PreparationError(
            f"Riot match files do not match history: "
            f"{len(expected - found)} missing, {len(found - expected)} extra."
        )

    matches: list[dict[str, Any]] = []
    identifiers = {puuid}
    for match_id in history:
        match = require_dict(read_json(match_dir / f"{match_id}.json"), "Riot match")
        metadata = require_dict(match.get("metadata"), "Riot match metadata")
        if metadata.get("matchId") != match_id:
            raise PreparationError("A Riot match file has inconsistent metadata.")
        info = require_dict(match.get("info"), "Riot match information")
        participants = require_list(info.get("participants"), "Riot participants")
        player = []
        for participant in participants:
            item = require_dict(participant, "Riot participant")
            identifier = item.get("puuid")
            if isinstance(identifier, str) and identifier:
                identifiers.add(identifier)
            if identifier == puuid:
                player.append(item)
        if len(player) != 1:
            raise PreparationError("A Riot match does not contain exactly one matching player.")
        own = player[0]
        start = utc_date(info.get("gameStartTimestamp"), "Riot match start").astimezone(LOCAL_TIMEZONE)
        if not in_observation_period(start.date()):
            continue
        if not isinstance(own.get("win"), bool):
            raise PreparationError("Riot match outcome must be a boolean.")
        position = own.get("teamPosition")
        if not isinstance(position, str):
            raise PreparationError("Riot position must be text.")
        matches.append({
            "dateLocal": start.date().isoformat(),
            "hourLocal": start.hour,
            "mode": require_text(info.get("gameMode"), "Riot mode"),
            "queueId": require_int(info.get("queueId"), "Riot queue ID"),
            "durationSeconds": require_int(info.get("gameDuration"), "Riot duration", 1),
            "championId": require_int(own.get("championId"), "Champion ID", 1),
            "championName": require_text(own.get("championName"), "Champion name"),
            "position": position or None,
            "won": own["win"],
            "kills": require_int(own.get("kills"), "Kills"),
            "deaths": require_int(own.get("deaths"), "Deaths"),
            "assists": require_int(own.get("assists"), "Assists"),
            "goldEarned": require_int(own.get("goldEarned"), "Gold earned"),
            "damageToChampions": require_int(own.get("totalDamageDealtToChampions"), "Champion damage"),
            "visionScore": require_int(own.get("visionScore"), "Vision score"),
        })
    matches.sort(key=lambda item: (item["dateLocal"], item["hourLocal"]))
    if not matches:
        raise PreparationError("No Riot matches were recorded in the observation period.")

    return {
        "matches": matches,
        "coverage": {
            "firstMatchDateLocal": matches[0]["dateLocal"],
            "lastMatchDateLocal": matches[-1]["dateLocal"],
            "matchCount": len(matches),
        },
    }, identifiers


def purchase_date(value: str) -> datetime:
    match = re.fullmatch(r"(\d{1,2}) ([A-Za-z]+), (\d{4})", value.strip())
    if not match or match.group(2) not in MONTHS:
        raise PreparationError("A Steam purchase date has an unrecognized format.")
    try:
        return datetime(int(match.group(3)), MONTHS[match.group(2)], int(match.group(1)))
    except ValueError as error:
        raise PreparationError("A Steam purchase date is invalid.") from error


def purchase_total(value: str) -> tuple[str, int]:
    euro = re.fullmatch(r"(\d{1,3}(?:\.\d{3})*|\d+),(\d{2}|--)\s*\u20ac", value.strip())
    if euro:
        cents = 0 if euro.group(2) == "--" else int(euro.group(2))
        return "EUR", int(euro.group(1).replace(".", "")) * 100 + cents
    dollar = re.fullmatch(r"\$(\d+)\.(\d{2})\s+USD", value.strip())
    if dollar:
        return "USD", int(dollar.group(1)) * 100 + int(dollar.group(2))
    raise PreparationError("A Steam purchase total has an unrecognized currency or format.")


def prepare_steam(folder: Path) -> dict[str, Any]:
    data = require_dict(read_json(folder / "json" / "steam_sessions.json"), "Steam sessions")
    raw_sessions = require_list(data.get("sessions"), "Steam sessions")
    sessions = []
    for value in raw_sessions:
        row = require_dict(value, "Steam session")
        start = steam_datetime(row.get("start"), "Steam session start")
        if not in_observation_period(start.date()):
            continue
        status = require_text(row.get("status"), "Steam session status")
        duration = row.get("duration_seconds")
        if status == "closed":
            duration = require_int(duration, "Steam process duration")
            end = steam_datetime(row.get("end"), "Steam session end")
            if end < start or int((end - start).total_seconds()) != duration:
                raise PreparationError("A Steam session has inconsistent timing.")
        elif status == "missing_end":
            if duration is not None or row.get("end") is not None:
                raise PreparationError("An incomplete Steam session has inconsistent timing.")
        else:
            raise PreparationError("A Steam session has an unrecognized status.")
        sessions.append({
            "date": start.date().isoformat(),
            "hour": start.hour,
            "appId": require_int(row.get("app_id"), "Steam app ID", 1),
            "gameName": require_text(row.get("game_name"), "Steam game name"),
            "processDurationSeconds": duration,
            "processCount": require_int(row.get("process_count"), "Steam process count", 1),
            "status": status,
            "longProcess": duration is not None and duration > LONG_SESSION_SECONDS,
        })
    if not sessions:
        raise PreparationError("No Steam sessions were recorded in the observation period.")
    sessions.sort(key=lambda item: (item["date"], item["hour"]))

    monthly: dict[tuple[str, str, str], dict[str, Any]] = {}
    purchases = read_csv(folder / "csv" / "purchases.csv")
    purchase_count = 0
    for row in purchases:
        date = purchase_date(require_text(row.get("date"), "Purchase date"))
        if not in_observation_period(date.date()):
            continue
        purchase_count += 1
        currency, amount = purchase_total(require_text(row.get("total"), "Purchase total"))
        raw_type = require_text(row.get("type"), "Purchase type").splitlines()[0].strip()
        purchase_types = {"Purchase": "purchase", "In-Game Purchase": "in_game_purchase"}
        if raw_type not in purchase_types:
            raise PreparationError("A Steam purchase has an unrecognized transaction type.")
        transaction_type = purchase_types[raw_type]
        month = date.strftime("%Y-%m")
        entry = monthly.setdefault(
            (month, currency, transaction_type),
            {
                "month": month,
                "currency": currency,
                "transactionType": transaction_type,
                "totalMinorUnits": 0,
                "transactionCount": 0,
            },
        )
        entry["totalMinorUnits"] += amount
        entry["transactionCount"] += 1

    return {
        "processSessions": sessions,
        "monthlySpending": [monthly[key] for key in sorted(monthly)],
        "coverage": {
            "firstSessionDate": sessions[0]["date"],
            "lastSessionDate": sessions[-1]["date"],
            "sessionCount": len(sessions),
            "incompleteSessionCount": sum(item["status"] == "missing_end" for item in sessions),
            "longProcessCount": sum(item["longProcess"] for item in sessions),
            "longProcessThresholdSeconds": LONG_SESSION_SECONDS,
            "sessionTimezone": "Europe/Berlin",
            "processDurationIsActivePlaytime": False,
            "purchaseCount": purchase_count,
            "firstPurchaseMonth": min((item["month"] for item in monthly.values()), default=None),
            "lastPurchaseMonth": max((item["month"] for item in monthly.values()), default=None),
            "purchaseGameAppIdsAvailable": False,
        },
    }


def save_dataset(data: dict[str, Any], identifiers: set[str]) -> None:
    serialized = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if any(identifier in serialized for identifier in identifiers):
        raise PreparationError("A personal Riot identifier was detected in the prepared output.")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=OUTPUT.parent,
            prefix=".gaming.", suffix=".tmp", delete=False,
        ) as file:
            temporary = Path(file.name)
            file.write(serialized)
        os.replace(temporary, OUTPUT)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steam-export", help="Name of the Steam export folder to prepare.")
    args = parser.parse_args()
    try:
        riot, identifiers = prepare_riot()
        steam = prepare_steam(steam_export(args.steam_export))
        coverage = {
            "calendarDateBoundariesMatch": (
                riot["coverage"]["firstMatchDateLocal"] == steam["coverage"]["firstSessionDate"]
                and riot["coverage"]["lastMatchDateLocal"] == steam["coverage"]["lastSessionDate"]
            ),
            "timestampsShareKnownTimezone": True,
            "absoluteDurationComparable": False,
        }
        save_dataset(
            {
                "schemaVersion": 2,
                "observationPeriod": {
                    "start": OBSERVATION_START.isoformat(),
                    "end": OBSERVATION_END.isoformat(),
                    "timezone": "Europe/Berlin",
                },
                "riot": riot, "steam": steam, "comparison": coverage,
            },
            identifiers,
        )
    except (PreparationError, OSError) as error:
        print(f"Error preparing gaming data: {error}", file=sys.stderr)
        return 1
    mode_counts = Counter(item["mode"] for item in riot["matches"])
    currencies = Counter(item["currency"] for item in steam["monthlySpending"])
    print(f"Prepared {len(riot['matches'])} Riot matches; modes: {dict(mode_counts)}.")
    print(
        f"Prepared {len(steam['processSessions'])} Steam process sessions "
        f"({steam['coverage']['incompleteSessionCount']} incomplete; "
        f"{steam['coverage']['longProcessCount']} over 12 hours)."
    )
    print(
        f"Prepared {steam['coverage']['purchaseCount']} purchases as monthly totals "
        f"without currency conversion; currencies: {', '.join(sorted(currencies))}."
    )
    print(f"Prepared static dataset: {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
