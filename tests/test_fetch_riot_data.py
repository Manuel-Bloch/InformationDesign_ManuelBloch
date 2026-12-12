import contextlib
import csv
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "fetch_riot_data.py"
spec = importlib.util.spec_from_file_location("fetch_riot_data", SCRIPT)
assert spec is not None and spec.loader is not None
fetcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetcher)


class FakeClient:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def get_json(self, url, *, endpoint, params=None):
        self.calls.append((url, endpoint, params))
        response = self.responses[endpoint]
        if isinstance(response, Exception):
            raise response
        if callable(response):
            return response(params)
        return response


class FetchPlayerDataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.json_root = root / "json"
        self.csv_root = root / "csv"
        for name, value in (("JSON_ROOT", self.json_root), ("CSV_ROOT", self.csv_root)):
            patcher = patch.object(fetcher, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_player_statistics_use_puuid_without_summoner_id(self):
        client = FakeClient({
            "summoner profile": {"puuid": "player"},
            "champion mastery": [{"championId": 1}],
            "ranked statistics": [{"tier": "GOLD"}],
        })

        fetcher.fetch_player_data(client, "player")

        self.assertEqual(len(client.calls), 3)
        for url, _, _ in client.calls:
            self.assertIn("/by-puuid/player", url)
        self.assertIn("/lol/league/v4/entries/by-puuid/player", client.calls[2][0])
        self.assertEqual(
            json.loads((self.json_root / "ranked_entries.json").read_text()),
            [{"tier": "GOLD"}],
        )
        with (self.csv_root / "ranked_entries.csv").open(newline="", encoding="utf-8") as file:
            self.assertEqual(next(csv.DictReader(file))["tier"], "GOLD")

    def test_optional_failures_do_not_prevent_matches_or_other_stats(self):
        client = FakeClient({
            "summoner profile": fetcher.RiotAPIError("summoner profile failed (HTTP 404)."),
            "champion mastery": {"unexpected": "shape"},
            "ranked statistics": [{"tier": "SILVER"}],
            "match history": lambda params: (
                [f"EUW1_{n}" for n in range(100)] if params["start"] == 0
                else ["EUW1_100"]
            ),
            "match details": {
                "metadata": {},
                "info": {"participants": [{"kills": 1}], "teams": []},
            },
        })
        cached_path = self.json_root / "matches" / "EUW1_0.json"
        fetcher.save_json(cached_path, {
            "metadata": {"matchId": "EUW1_0"},
            "info": {"participants": [], "teams": []},
        })
        warnings = io.StringIO()
        with patch.object(fetcher, "load_dotenv"), \
             patch.dict("os.environ", {"RIOT_API_KEY": "test-key", "RIOT_PUUID": "player"}), \
             patch.object(fetcher, "RiotClient", return_value=client), \
             contextlib.redirect_stderr(warnings), \
             contextlib.redirect_stdout(io.StringIO()):
            fetcher.run()

        self.assertIn("Warning: summoner profile failed", warnings.getvalue())
        self.assertIn("Warning: champion mastery returned", warnings.getvalue())
        self.assertTrue((self.json_root / "ranked_entries.json").exists())
        self.assertTrue((self.json_root / "matches" / "EUW1_100.json").exists())
        self.assertTrue((self.csv_root / "participants.csv").exists())
        history_calls = [call for call in client.calls if call[1] == "match history"]
        self.assertEqual([call[2]["start"] for call in history_calls], [0, 100])
        self.assertEqual(sum(call[1] == "match details" for call in client.calls), 100)

    def test_empty_ranked_response_replaces_previous_csv(self):
        path = self.csv_root / "ranked_entries.csv"
        fetcher.write_csv(path, [{"tier": "GOLD"}])
        client = FakeClient({
            "summoner profile": {"puuid": "player"},
            "champion mastery": [],
            "ranked statistics": [],
        })

        fetcher.fetch_player_data(client, "player")

        self.assertNotIn("GOLD", path.read_text(encoding="utf-8"))
        self.assertEqual(json.loads((self.json_root / "ranked_entries.json").read_text()), [])


if __name__ == "__main__":
    unittest.main()
