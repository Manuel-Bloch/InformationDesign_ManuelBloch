import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from playwright.sync_api import sync_playwright


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "scrape_steam_data.py"
spec = importlib.util.spec_from_file_location("scrape_steam_data", SCRIPT)
assert spec is not None and spec.loader is not None
scraper_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scraper_module)


class SteamScraperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.output = Path(self.temp.name)
        self.scraper = scraper_module.SteamScraper(self.page, self.output)
        patcher = patch.object(scraper_module, "MIN_REQUEST_INTERVAL", 0)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_games_extracts_card_not_store_menu_and_never_saves_form_data(self):
        self.page.set_content("""
            <div>
              <a href="https://store.steampowered.com/app/123/"><img></a>
              <span><a href="https://store.steampowered.com/app/123/">Game One</a></span>
              <div>TOTAL PLAYED<br>12 hours<br>LAST PLAYED<br>1 Jan 2025</div>
              <div><a href="https://steamcommunity.com/profiles/123456/achievements/123">ACHIEVEMENTS</a>
                <span>3/10</span></div>
              <div><a href="https://store.steampowered.com/app/123/">Store Page</a></div>
            </div>
            <input type="password" value="never-save-this">
            <input name="access_token" value="never-save-this">
        """)
        with patch.object(self.scraper, "open", return_value=True):
            games = self.scraper.games()

        self.assertEqual(len(games), 1)
        self.assertEqual(games[0]["name"], "Game One")
        self.assertEqual(games[0]["playtime"], "12 hours")
        self.assertEqual(games[0]["achievements"], "3/10")
        data = (self.output / "json" / "games.json").read_text(encoding="utf-8")
        self.assertNotIn("never-save-this", data)
        self.assertNotIn("achievement_url", data)
        with (self.output / "csv" / "games.csv").open(encoding="utf-8", newline="") as file:
            self.assertEqual(next(csv.DictReader(file))["app_id"], "123")

    def test_purchase_pagination_saves_each_loaded_row(self):
        self.page.set_content("""
            <table class="wallet_history_table"><tbody>
              <tr class="wallet_table_row"><td class="wht_date">1 Jan</td>
                <td class="wht_items">First game</td><td class="wht_total">$5</td></tr>
            </tbody></table>
            <button id="load_more_button" onclick="
              const row = document.querySelector('.wallet_table_row').cloneNode(true);
              row.querySelector('.wht_items').innerText = 'Second game';
              document.querySelector('tbody').appendChild(row);
              this.style.display = 'none';
            ">Load More Transactions</button>
        """)
        with patch.object(self.scraper, "open", return_value=True), \
             patch.object(self.scraper, "pause"):
            self.scraper.purchases()
        rows = json.loads((self.output / "json" / "purchases.json").read_text(encoding="utf-8"))
        self.assertEqual([row["items"] for row in rows], ["First game", "Second game"])
        self.assertEqual(rows[0]["total"], "$5")

    def test_virtualized_games_are_kept_when_rows_leave_the_page(self):
        self.page.set_content("""
            <div style="height: 1800px">
              <div id="card">
                <a href="https://store.steampowered.com/app/1/"><img></a>
                <span><a href="https://store.steampowered.com/app/1/">First</a></span>
              </div>
            </div>
            <script>
              addEventListener('scroll', () => {
                if (scrollY > 100) document.querySelector('#card').innerHTML = `
                  <a href="https://store.steampowered.com/app/2/"><img></a>
                  <span><a href="https://store.steampowered.com/app/2/">Second</a></span>`;
              });
            </script>
        """)
        with patch.object(self.scraper, "open", return_value=True):
            games = self.scraper.games()
        self.assertEqual({game["name"] for game in games}, {"First", "Second"})
        data = json.loads((self.output / "json" / "games.json").read_text(encoding="utf-8"))
        self.assertEqual({game["app_id"] for game in data}, {"1", "2"})

    def test_achievement_and_replay_dom_shapes(self):
        self.page.set_content("""
            <div><div><img><div><h1>Achievement One</h1><div>Completed objective</div></div></div>
              <div>Unlocked 1 Jan 2025</div><div>23%</div></div>
            <div><div>7</div><div>Games Played</div></div>
            <div><div>Badges Earned</div><div>3</div></div>
        """)
        achievements = self.page.evaluate(scraper_module.ACHIEVEMENTS_JS)
        stats = self.page.evaluate(scraper_module.REPLAY_JS)
        self.assertEqual(achievements[0]["name"], "Achievement One")
        self.assertEqual(achievements[0]["unlocked_at"], "1 Jan 2025")
        self.assertIn({"statistic": "Games Played", "value": "7"}, stats)
        self.assertIn({"statistic": "Badges Earned", "value": "3"}, stats)

    def test_steam_block_stops_subsequent_requests(self):
        response = SimpleNamespace(
            url="https://steamcommunity.com/some/path",
            request=SimpleNamespace(resource_type="fetch"),
            status=429,
        )
        self.scraper._on_response(response)
        with self.assertRaises(scraper_module.SteamBlocked):
            self.scraper.pause()


if __name__ == "__main__":
    unittest.main()
