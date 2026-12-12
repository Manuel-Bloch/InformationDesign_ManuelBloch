import csv
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from scripts import prepare_gaming_data as preparation


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class ObservationPeriodTests(unittest.TestCase):
    def test_riot_uses_berlin_boundaries_and_daylight_saving(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stamps = [
                "2025-11-19T22:59:59+00:00",
                "2025-11-19T23:00:00+00:00",
                "2026-07-01T22:30:00+00:00",
                "2026-11-20T22:59:59+00:00",
                "2026-11-20T23:00:00+00:00",
            ]
            ids = [f"match_{index}" for index in range(len(stamps))]
            write_json(root / "summoner.json", {"puuid": "private-identifier"})
            write_json(root / "match_ids.json", ids)
            player = {
                "puuid": "private-identifier", "championId": 1, "championName": "Test",
                "win": True, "teamPosition": "", "kills": 1, "deaths": 1, "assists": 1,
                "goldEarned": 1, "totalDamageDealtToChampions": 1, "visionScore": 1,
            }
            for match_id, stamp in zip(ids, stamps):
                timestamp = int(datetime.fromisoformat(stamp).timestamp() * 1000)
                write_json(root / "matches" / f"{match_id}.json", {
                    "metadata": {"matchId": match_id},
                    "info": {"participants": [player], "gameStartTimestamp": timestamp,
                             "gameMode": "TEST", "queueId": 1, "gameDuration": 60},
                })
            with patch.object(preparation, "RIOT", root):
                result, _ = preparation.prepare_riot()
            self.assertEqual(
                [(match["dateLocal"], match["hourLocal"]) for match in result["matches"]],
                [("2025-11-20", 0), ("2026-07-02", 0), ("2026-11-20", 23)],
            )
            self.assertEqual(result["coverage"]["matchCount"], 3)
            self.assertNotIn("championMastery", result)
            self.assertNotIn("rankedSnapshot", result)

    def test_steam_filters_start_dates_and_individual_transactions_before_grouping(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dates = ["2025-11-19", "2025-11-20", "2026-11-20", "2026-11-21"]
            sessions = [{
                "start": f"{day}T12:00:00", "end": f"{day}T12:01:00",
                "duration_seconds": 60, "status": "closed", "app_id": 1,
                "game_name": "Test", "process_count": 1,
            } for day in dates]
            write_json(root / "json" / "steam_sessions.json", {"sessions": sessions})
            (root / "csv").mkdir()
            with (root / "csv" / "purchases.csv").open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=["date", "type", "total"])
                writer.writeheader()
                for day in ["19 Nov, 2025", "20 Nov, 2025", "20 Nov, 2026", "21 Nov, 2026"]:
                    writer.writerow({"date": day, "type": "Purchase", "total": "1,00 €"})
            result = preparation.prepare_steam(root)
            self.assertEqual([row["date"] for row in result["processSessions"]], dates[1:3])
            self.assertEqual(result["coverage"]["purchaseCount"], 2)
            self.assertEqual([(row["month"], row["totalMinorUnits"]) for row in result["monthlySpending"]],
                             [("2025-11", 100), ("2026-11", 100)])
            self.assertNotIn("replay", result)
            self.assertNotIn("libraryGames", result)


if __name__ == "__main__":
    unittest.main()
