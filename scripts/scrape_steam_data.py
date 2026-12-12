"""Export accessible Steam data using a temporary, manually authenticated browser."""

from __future__ import annotations

import csv
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, Response, sync_playwright


ROOT = Path(__file__).resolve().parents[1] / "data" / "raw" / "steam"
GAMES_URL = "https://steamcommunity.com/my/games/?tab=all&l=english"
HISTORY_URL = "https://store.steampowered.com/account/history/?l=english"
ACCOUNT_URL = "https://help.steampowered.com/en/accountdata"
REPLAY_URL = "https://store.steampowered.com/replay/?l=english"
MIN_REQUEST_INTERVAL = 2.0
MAX_SCROLL_STEPS = 5000

GAME_FIELDS = ["app_id", "name", "playtime", "last_played", "achievements"]
PURCHASE_FIELDS = ["date", "items", "type", "price", "tax", "shipping", "total"]
ACHIEVEMENT_FIELDS = ["app_id", "game_name", "name", "description", "unlocked_at"]
REPLAY_FIELDS = ["year", "statistic", "value"]

GAMES_JS = r"""() => {
    const results = [];
    for (const link of document.querySelectorAll('a[href*="/app/"]')) {
        const name = link.innerText.trim();
        const url = new URL(link.href);
        const match = url.pathname.match(/^\/app\/(\d+)(?:\/|$)/);
        if (!name || link.parentElement?.tagName !== 'SPAN' ||
            url.hostname !== 'store.steampowered.com' || !match) continue;
        const id = match[1];
        let card = link;
        for (let i = 0; i < 7 && card.parentElement; i++) {
            card = card.parentElement;
            const links = [...card.querySelectorAll('a[href*="/app/"]')];
            const ids = new Set(links.map(a => new URL(a.href).pathname.match(/^\/app\/(\d+)/)?.[1]).filter(Boolean));
            if (links.length >= 2 && ids.size === 1 && ids.has(id)) break;
        }
        const lines = card.innerText.split('\n').map(s => s.trim()).filter(Boolean);
        const following = label => {
            const index = lines.findIndex(s => s.toUpperCase() === label);
            const value = index >= 0 ? lines[index + 1] : null;
            return value && !['TOTAL PLAYED', 'LAST PLAYED', 'ACHIEVEMENTS'].includes(value.toUpperCase())
                ? value : null;
        };
        const achievement = [...card.querySelectorAll('a[href*="/achievements/"]')]
            .find(a => {
                const u = new URL(a.href);
                return u.protocol === 'https:' && u.hostname === 'steamcommunity.com' &&
                    new RegExp('^/(?:profiles|id)/[^/]+/achievements/' + id + '/?$').test(u.pathname);
            }) || null;
        const achievementCount = achievement?.parentElement?.innerText.match(/\d+\s*\/\s*\d+/)?.[0] || null;
        results.push({
            app_id: id, name, playtime: following('TOTAL PLAYED'),
            last_played: following('LAST PLAYED'), achievements: achievementCount,
            achievement_url: achievement ? new URL(achievement.href).origin + new URL(achievement.href).pathname : null
        });
    }
    return results;
}"""

PURCHASES_JS = r"""() => [...document.querySelectorAll('tr.wallet_table_row')].map(row => {
    const get = selector => row.querySelector(selector)?.innerText.trim() || null;
    return {
        date: get('.wht_date'), items: get('.wht_items'), type: get('.wht_type'),
        price: get('.wht_base_price'), tax: get('.wht_tax'),
        shipping: get('.wht_shipping'), total: get('.wht_total')
    };
})"""

ACHIEVEMENTS_JS = r"""() => {
    const result = [];
    for (const title of document.querySelectorAll('h1')) {
        const name = title.innerText.trim();
        if (!name || title.querySelector('a[href*="/app/"]') || /hidden achievements/i.test(name)) continue;
        let card = title;
        for (let i = 0; i < 7 && card.parentElement; i++) {
            const parent = card.parentElement;
            if (parent.querySelectorAll('h1').length !== 1) break;
            card = parent;
            if (card.querySelector('img') && /(?:Unlocked\s|[\d,.]+%)/i.test(card.innerText)) break;
        }
        if (!card.querySelector('img')) continue;
        const lines = card.innerText.split('\n').map(s => s.trim()).filter(Boolean);
        const index = lines.indexOf(name);
        if (index < 0) continue;
        const next = lines[index + 1] || null;
        const description = next && !/^(?:Unlocked\s|[\d,.]+%)/i.test(next) ? next : null;
        const unlocked = lines.find(line => /^Unlocked\s/i.test(line)) || null;
        result.push({name, description, unlocked_at: unlocked ? unlocked.replace(/^Unlocked\s+/i, '') : null});
    }
    return result;
}"""

REPLAY_JS = r"""() => {
    const labels = new Set([
        'Games Played', 'New Games', 'Achievements Unlocked',
        'Rare Achievements', 'Badges Earned',
        'Played With Keyboard + Mouse', 'With Controller'
    ]);
    const rows = [];
    for (const el of document.querySelectorAll('div,span')) {
        if (el.children.length || !labels.has(el.innerText.trim()) || !el.parentElement) continue;
        const label = el.innerText.trim();
        const lines = el.parentElement.innerText.split('\n').map(s => s.trim()).filter(Boolean);
        const index = lines.indexOf(label);
        const candidates = [lines[index - 1], lines[index + 1]];
        const value = candidates.find(s => s && /^[\d,.]+%?$/.test(s)) || null;
        if (value !== null) rows.push({statistic: label, value});
    }
    return rows;
}"""

ACCOUNT_JS = r"""() => {
    const wanted = new Set([
        'Purchase History', 'All Games, Playtime, and Personal Game Data',
        'Achievements', 'Steam Replay'
    ]);
    return [...new Set([...document.querySelectorAll('a[href]')]
        .map(a => a.innerText.trim()).filter(text => wanted.has(text)))];
}"""


class SteamBlocked(RuntimeError):
    pass


class SteamScraper:
    def __init__(self, page: Page, output: Path) -> None:
        self.page = page
        self.output = output
        self.blocked_status: int | None = None
        self.last_request = 0.0
        self.unavailable: list[str] = []
        page.on("response", self._on_response)

    def _on_response(self, response: Response) -> None:
        host = urlparse(response.url).hostname or ""
        if (
            (host == "steamcommunity.com" or host.endswith(".steampowered.com"))
            and response.request.resource_type in {"document", "xhr", "fetch"}
            and response.status in {403, 429}
        ):
            self.blocked_status = response.status

    def check_blocked(self) -> None:
        if self.blocked_status is not None:
            raise SteamBlocked(
                f"Steam returned HTTP {self.blocked_status}; stopping all requests."
            )

    def pause(self) -> None:
        self.check_blocked()
        delay = MIN_REQUEST_INTERVAL - (time.monotonic() - self.last_request)
        if delay > 0:
            time.sleep(delay)
        self.last_request = time.monotonic()

    def warn(self, message: str) -> None:
        self.unavailable.append(message)
        print(f"Warning: {message}", file=sys.stderr, flush=True)
        save_json(self.output / "json" / "unavailable.json", self.unavailable)

    def open(self, url: str, section: str) -> bool:
        for attempt in range(2):
            self.pause()
            try:
                response = self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
                self.page.wait_for_timeout(1000)
                self.check_blocked()
                if response is not None and response.status >= 400:
                    self.warn(f"{section}: HTTP {response.status}.")
                    return False
                title = self.page.title().strip().lower()
                if title in {"access denied", "too many requests", "rate limit exceeded"}:
                    raise SteamBlocked(f"Steam displayed '{title}'; stopping all requests.")
                current = urlparse(self.page.url)
                if "login" in (current.hostname or "") or "/login" in current.path:
                    if attempt == 0:
                        print(f"{section} requires sign-in. Complete it in the browser.")
                        input("Press Enter after signing in: ")
                        continue
                    self.warn(f"{section}: sign-in did not complete.")
                    return False
                return True
            except PlaywrightError:
                self.check_blocked()
                self.warn(f"{section}: page could not be loaded.")
                return False
        return False

    def scroll_collect(self, collect: Callable[[], None], section: str) -> None:
        for _ in range(MAX_SCROLL_STEPS):
            self.check_blocked()
            collect()
            before = self.page.evaluate(
                "() => ({y: window.scrollY, bottom: window.scrollY + window.innerHeight,"
                " height: document.documentElement.scrollHeight})"
            )
            if before["bottom"] >= before["height"] - 2:
                self.page.wait_for_timeout(400)
                after = self.page.evaluate("() => document.documentElement.scrollHeight")
                if after <= before["height"]:
                    collect()
                    return
            self.pause()
            self.page.evaluate("() => window.scrollBy(0, Math.max(200, window.innerHeight * 0.7))")
            self.page.wait_for_timeout(250)
        self.warn(f"{section}: scroll limit reached; results may be incomplete.")

    def games(self) -> list[dict[str, Any]]:
        if not self.open(GAMES_URL, "Games"):
            return []
        games: dict[str, dict[str, Any]] = {}

        def collect() -> None:
            for game in self.page.evaluate(GAMES_JS):
                games[game["app_id"]] = game
            rows = [{key: game.get(key) for key in GAME_FIELDS} for game in games.values()]
            save_dataset(self.output, "games", rows, GAME_FIELDS)
            print(f"\rGames collected: {len(rows)}", end="", flush=True)

        self.scroll_collect(collect, "Games")
        print()
        if not games:
            self.warn("Games: no game cards found; the list may be unavailable or empty.")
        else:
            missing_playtime = sum(not game["playtime"] for game in games.values())
            if missing_playtime:
                self.warn(f"Games: playtime was not shown for {missing_playtime} entries.")
        return list(games.values())

    def purchases(self) -> None:
        if not self.open(HISTORY_URL, "Purchase history"):
            return
        if not self.page.locator("table.wallet_history_table").count():
            self.warn("Purchase history: transaction table not found.")
            return
        for _ in range(1000):
            self.check_blocked()
            rows = self.page.evaluate(PURCHASES_JS)
            save_dataset(self.output, "purchases", rows, PURCHASE_FIELDS)
            print(f"\rTransactions collected: {len(rows)}", end="", flush=True)
            button = self.page.locator("#load_more_button")
            if not button.count() or not button.is_visible():
                print()
                return
            self.pause()
            button.click()
            for _ in range(30):
                self.page.wait_for_timeout(500)
                self.check_blocked()
                if self.page.locator("tr.wallet_table_row").count() > len(rows):
                    break
            else:
                self.warn("Purchase history: load more did not return additional transactions.")
                return
        self.warn("Purchase history: pagination limit reached.")

    def account_data(self) -> None:
        if not self.open(ACCOUNT_URL, "Account data"):
            return
        labels = self.page.evaluate(ACCOUNT_JS)
        save_json(self.output / "json" / "account_data_sections.json", labels)
        if not labels:
            self.warn("Account data: relevant links were not found.")
        else:
            print(f"Account data: found {len(labels)} relevant section links.")

    def achievements(self, games: list[dict[str, Any]]) -> None:
        all_rows: list[dict[str, Any]] = []
        for index, game in enumerate(games, 1):
            url = game.get("achievement_url")
            if not url:
                self.warn(f"Achievements for app {game['app_id']}: no accessible link.")
                continue
            if not self.open(url, f"Achievements for app {game['app_id']}"):
                continue
            rows: dict[tuple[str, str], dict[str, Any]] = {}
            hidden_seen = False

            def collect() -> None:
                nonlocal hidden_seen
                for item in self.page.evaluate(ACHIEVEMENTS_JS):
                    row = {"app_id": game["app_id"], "game_name": game["name"], **item}
                    rows[(row["name"], row.get("description") or "")] = row
                hidden_seen = hidden_seen or self.page.get_by_text(
                    re.compile(r"\d+ hidden achievements", re.IGNORECASE)
                ).count() > 0
                save_json(self.output / "json" / "achievements" / f"{game['app_id']}.json", list(rows.values()))

            self.scroll_collect(collect, f"Achievements for app {game['app_id']}")
            if not rows:
                self.warn(f"Achievements for app {game['app_id']}: no visible achievement details.")
            if hidden_seen:
                self.warn(f"Achievements for app {game['app_id']}: hidden achievement details were not collected.")
            all_rows.extend(rows.values())
            save_dataset(self.output, "achievements", all_rows, ACHIEVEMENT_FIELDS)
            print(f"\rAchievement pages: {index}/{len(games)}; entries: {len(all_rows)}", end="", flush=True)
        if games:
            print()

    def replay(self) -> None:
        if not self.open(REPLAY_URL, "Steam Replay"):
            return
        paths = self.page.evaluate(r"""() => {
            const links = [...document.querySelectorAll('a[href]')].map(a => a.href);
            links.push(location.href);
            return [...new Set(links.map(h => {
                const u = new URL(h);
                return u.protocol === 'https:' && u.hostname === 'store.steampowered.com' &&
                    /^\/replay\/\d+\/20\d\d\/?$/.test(u.pathname)
                    ? u.origin + u.pathname : null;
            }).filter(Boolean))];
        }""")
        if not paths:
            self.warn("Steam Replay: no accessible annual replay links found.")
            return
        all_rows: list[dict[str, Any]] = []
        for path in sorted(paths):
            year = re.search(r"/(20\d\d)/?$", urlparse(path).path)
            if not year or not self.open(path + "?l=english", f"Replay {year.group(1) if year else ''}"):
                continue
            rows = [{"year": year.group(1), **row} for row in self.page.evaluate(REPLAY_JS)]
            if not rows:
                self.warn(f"Replay {year.group(1)}: no recognized annual statistics found.")
            save_json(self.output / "json" / "replay" / f"{year.group(1)}.json", rows)
            all_rows.extend(rows)
            save_dataset(self.output, "replay", all_rows, REPLAY_FIELDS)
            print(f"Replay {year.group(1)}: {len(rows)} statistics.")


def atomic_write(path: Path, writer: Callable[[Any], None]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as file:
            temporary_path = Path(file.name)
            writer(file)
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def save_json(path: Path, data: Any) -> None:
    atomic_write(path, lambda file: json.dump(data, file, ensure_ascii=False, indent=2))


def save_dataset(output: Path, name: str, rows: list[dict[str, Any]], fields: list[str]) -> None:
    save_json(output / "json" / f"{name}.json", rows)

    def write(file: Any) -> None:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    atomic_write(output / "csv" / f"{name}.csv", write)


def main() -> int:
    output = ROOT / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=False)
            try:
                context = browser.new_context(locale="en-US")
                page = context.new_page()
                scraper = SteamScraper(page, output)
                print("A temporary Chromium window will open. Sign in to Steam manually.")
                scraper.pause()
                response = page.goto(
                    "https://store.steampowered.com/login/",
                    wait_until="domcontentloaded",
                    timeout=30000,
                )
                scraper.check_blocked()
                if response is not None and response.status >= 400:
                    print(f"Error: Steam sign-in returned HTTP {response.status}.", file=sys.stderr)
                    return 1
                print("Sign in in the browser, including any Steam Guard prompts.")
                input("Press Enter after signing in: ")
                games = scraper.games()
                scraper.purchases()
                scraper.account_data()
                scraper.replay()
                scraper.achievements(games)
                print(f"Finished. Results: {output}")
                if scraper.unavailable:
                    print(f"Unavailable sections: {len(scraper.unavailable)}; see unavailable.json.")
            finally:
                browser.close()
    except SteamBlocked as error:
        print(f"Error: {error} Partial results: {output}", file=sys.stderr)
        return 1
    except (OSError, EOFError, PlaywrightError) as error:
        print(f"Error: {type(error).__name__}; unable to complete export.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(f"\nInterrupted. Partial results: {output}", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
