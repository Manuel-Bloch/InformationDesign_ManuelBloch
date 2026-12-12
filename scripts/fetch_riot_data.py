"""Download personal League of Legends data from the Riot Games API."""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

import pandas as pd
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = PROJECT_ROOT / "data" / "raw" / "riot"
JSON_ROOT = DATA_ROOT / "json"
CSV_ROOT = DATA_ROOT / "csv"
PLATFORM_REGION = "euw1"
ROUTING_REGION = "europe"
PAGE_SIZE = 100
MAX_RETRIES = 5
REQUEST_TIMEOUT = 30


class RiotAPIError(RuntimeError):
    """Raised when a Riot API request cannot be completed."""


class RiotClient:
    def __init__(self, api_key: str) -> None:
        self.session = requests.Session()
        self.api_key = api_key

    @staticmethod
    def _retry_delay(response: requests.Response, attempt: int) -> float:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return max(0.0, float(retry_after))
            except ValueError:
                try:
                    retry_at = parsedate_to_datetime(retry_after)
                    if retry_at.tzinfo is None:
                        retry_at = retry_at.replace(tzinfo=timezone.utc)
                    return max(
                        0.0,
                        (retry_at - datetime.now(timezone.utc)).total_seconds(),
                    )
                except (TypeError, ValueError, OverflowError):
                    pass
        return min(2**attempt, 60)

    def get_json(
        self,
        url: str,
        *,
        endpoint: str,
        params: dict[str, int] | None = None,
    ) -> Any:
        headers = {"X-Riot-Token": self.api_key}
        for attempt in range(MAX_RETRIES + 1):
            try:
                response = self.session.get(
                    url,
                    params=params,
                    headers=headers,
                    timeout=REQUEST_TIMEOUT,
                )
            except requests.RequestException as error:
                if attempt == MAX_RETRIES:
                    raise RiotAPIError(
                        f"{endpoint} request failed after retries "
                        f"({type(error).__name__})."
                    ) from None
                delay = min(2**attempt, 60)
                print(
                    f"\nNetwork error for {endpoint}; retrying in {delay}s "
                    f"({attempt + 1}/{MAX_RETRIES})."
                )
                time.sleep(delay)
                continue

            if response.status_code == 429 or response.status_code >= 500:
                if attempt == MAX_RETRIES:
                    raise RiotAPIError(
                        f"{endpoint} failed after retries "
                        f"(HTTP {response.status_code})."
                    )
                delay = self._retry_delay(response, attempt)
                print(
                    f"\nHTTP {response.status_code} for {endpoint}; "
                    f"retrying in {delay:g}s ({attempt + 1}/{MAX_RETRIES})."
                )
                time.sleep(delay)
                continue

            if not response.ok:
                raise RiotAPIError(f"{endpoint} failed (HTTP {response.status_code}).")

            try:
                return response.json()
            except ValueError as error:
                raise RiotAPIError(f"{endpoint} returned invalid JSON.") from error

        raise RiotAPIError(f"{endpoint} could not be completed.")


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(data, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
        pd.json_normalize(rows, sep=".").to_csv(
            temporary_path,
            index=False,
            encoding="utf-8",
        )
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RiotAPIError(f"Missing required .env value: {name}.")
    return value


def fetch_match_ids(client: RiotClient, puuid: str) -> list[str]:
    page_folder = JSON_ROOT / "match_id_pages"
    page_folder.mkdir(parents=True, exist_ok=True)
    safe_puuid = quote(puuid, safe="")
    url = (
        f"https://{ROUTING_REGION}.api.riotgames.com/lol/match/v5/matches/"
        f"by-puuid/{safe_puuid}/ids"
    )
    match_ids: list[str] = []
    seen: set[str] = set()
    start = 0
    page_number = 0

    while True:
        page = client.get_json(
            url,
            endpoint="match history",
            params={"start": start, "count": PAGE_SIZE},
        )
        if not isinstance(page, list) or not all(
            isinstance(match_id, str) for match_id in page
        ):
            raise RiotAPIError("The match history response had an unexpected format.")

        for match_id in page:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", match_id):
                raise RiotAPIError("The match history contained an invalid match ID.")
            if match_id not in seen:
                match_ids.append(match_id)
                seen.add(match_id)

        save_json(page_folder / f"page_{page_number:05d}.json", page)
        save_json(JSON_ROOT / "match_ids.json", match_ids)
        print(
            f"\rMatch IDs collected: {len(match_ids)} "
            f"(page {page_number + 1})",
            end="",
            flush=True,
        )

        if len(page) < PAGE_SIZE:
            break
        start += len(page)
        page_number += 1

    print()
    return match_ids


def download_matches(client: RiotClient, match_ids: list[str]) -> None:
    match_folder = JSON_ROOT / "matches"
    match_folder.mkdir(parents=True, exist_ok=True)
    base_url = (
        f"https://{ROUTING_REGION}.api.riotgames.com/lol/match/v5/matches"
    )

    for index, match_id in enumerate(match_ids, start=1):
        match_path = match_folder / f"{match_id}.json"
        status = "cached"
        if not match_path.exists():
            match = client.get_json(
                f"{base_url}/{quote(match_id, safe='')}",
                endpoint="match details",
            )
            save_json(match_path, match)
            status = "downloaded"
        print(
            f"\rMatch details: {index}/{len(match_ids)} ({status})",
            end="",
            flush=True,
        )

    if match_ids:
        print()


def export_match_data(match_ids: list[str]) -> None:
    summaries: list[dict[str, Any]] = []
    participants: list[dict[str, Any]] = []
    teams: list[dict[str, Any]] = []

    for match_id in match_ids:
        match_path = JSON_ROOT / "matches" / f"{match_id}.json"
        match = load_json(match_path)
        metadata = match.get("metadata", {})
        info = match.get("info", {})
        match_data = {
            key: value
            for key, value in info.items()
            if key not in {"participants", "teams"}
        }
        summaries.append(
            {
                "match_id": metadata.get("matchId", match_id),
                **metadata,
                **match_data,
            }
        )
        participants.extend(
            {"match_id": match_id, **participant}
            for participant in info.get("participants", [])
        )
        teams.extend(
            {"match_id": match_id, **team}
            for team in info.get("teams", [])
        )

    write_csv(CSV_ROOT / "match_history.csv", [{"match_id": item} for item in match_ids])
    write_csv(CSV_ROOT / "matches.csv", summaries)
    write_csv(CSV_ROOT / "participants.csv", participants)
    write_csv(CSV_ROOT / "teams.csv", teams)


def fetch_player_data(client: RiotClient, puuid: str) -> None:
    safe_puuid = quote(puuid, safe="")
    base_url = f"https://{PLATFORM_REGION}.api.riotgames.com"
    endpoints = (
        ("summoner profile", f"/lol/summoner/v4/summoners/by-puuid/{safe_puuid}",
         "summoner.json", None),
        ("champion mastery",
         f"/lol/champion-mastery/v4/champion-masteries/by-puuid/{safe_puuid}",
         "champion_mastery.json", "champion_mastery.csv"),
        ("ranked statistics", f"/lol/league/v4/entries/by-puuid/{safe_puuid}",
         "ranked_entries.json", "ranked_entries.csv"),
    )
    for endpoint, path, json_name, csv_name in endpoints:
        try:
            data = client.get_json(f"{base_url}{path}", endpoint=endpoint)
            if csv_name is None:
                valid = isinstance(data, dict)
            else:
                valid = isinstance(data, list) and all(
                    isinstance(row, dict) for row in data
                )
            if not valid:
                raise RiotAPIError(f"{endpoint} returned an unexpected format.")
        except RiotAPIError as error:
            print(f"Warning: {error} Skipping {endpoint}.", file=sys.stderr)
            continue

        save_json(JSON_ROOT / json_name, data)
        if csv_name is not None:
            write_csv(CSV_ROOT / csv_name, data)


def run() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = required_env("RIOT_API_KEY")
    puuid = required_env("RIOT_PUUID")
    JSON_ROOT.mkdir(parents=True, exist_ok=True)
    CSV_ROOT.mkdir(parents=True, exist_ok=True)
    client = RiotClient(api_key)

    print(f"Downloading player statistics from {PLATFORM_REGION}...")
    fetch_player_data(client, puuid)

    print(f"Collecting match history from {ROUTING_REGION}...")
    match_ids = fetch_match_ids(client, puuid)
    print(f"Downloading details for {len(match_ids)} matches...")
    download_matches(client, match_ids)

    print("Exporting match CSV datasets...")
    export_match_data(match_ids)
    print(f"Done. JSON and CSV files saved under {DATA_ROOT}.")


def main() -> int:
    try:
        run()
    except RiotAPIError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"File error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
