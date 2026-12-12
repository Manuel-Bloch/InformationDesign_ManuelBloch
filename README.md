# TWO SIDES OF PLAY

**One player. Two worlds.**

An interactive data-storytelling project for “Visualize Your Online Life”,
exploring how one player's League of Legends activity differs from their Steam
activity. Findings must come from the available data, not from assumptions
about specialization or exploration.

## Status

The old concept has been removed, a curated, typed gaming dataset is prepared,
and shared design foundations and the application layout are in place.
Chapter 1 introduces the datasets with an interactive Three.js metaball sculpture and
coverage statistics. Chapter 2 provides separate interactive timelines with
period selection, zoom, duration/count switching and a Steam session distribution;
Chapter 3 explores recorded champion and game frequencies in separately scaled,
interactive constellations with clustered, ranked and circular layouts.
Chapter 4 explores recorded starts with an interactive weekday/hour clock and
matching match or session records, highlighting the busiest day-and-hour slot
in the current selection. Chapter 5 explores switchable match metrics
and outcomes with brushing, zooming and mode, champion and role filters.
Chapter 6 explores monthly Steam purchase spending and frequency through a
switchable timeline and currency and transaction-type filters. Chapter 7 draws a qualified conclusion through
interactive, independently normalized gaming fingerprints and links back to the observed records.

Shared platform, champion/game and platform-specific start-month selections
connect the activity chapters. Purchase aggregates and the full-period
conclusion remain separate from interactive selections.

The shared palette, type, spacing and texture foundations from
[masterprompt2](docs/masterprompt2.md) and all seven chapter redesigns are implemented.
Reusable GSAP motion utilities support the introduction; existing data,
calculations and functionality are preserved. Decorative scroll-linked
transitions connect the chapters, with reduced-motion fallbacks.
The footer's expandable “About the data” section explains the period, sources
and limits behind the story.

## Project

- SvelteKit, Svelte 5, TypeScript, Three.js, D3.js, GSAP and native CSS.
- The hero uses adapted shaders stored with the application; see
  [shader attribution](src/lib/assets/shaders/README.md) for credits and license.
- GitHub Actions deploys the default `main` branch to GitHub Pages at
  `https://manuel-bloch.github.io/twosidesofplay/` when Pages is configured
  to use GitHub Actions.
- GitLab Pages uses a manually triggered job on the default branch. The
  project-subpath build is supported; an actual deployment still needs review.
- The original private exports remain under `data/raw/`, which Git ignores.
- `src/lib/data/gaming.json` is a curated snapshot, exposed as `gamingData`
  from `src/lib/data/index.ts`. The page uses selected coverage fields and
  monthly (including per-game Steam), preference, weekday/hour and purchase aggregates, selected per-match
  fields and dated rhythm records during prerendering rather than sending the
  full dataset to the browser.

## Development

With Node.js and the project dependencies installed:

```powershell
npm run dev
npm run check
npm run build
```

`npm run dev` starts a local server; `check` runs Svelte/TypeScript diagnostics.
`BASE_PATH` can override the path derived from `CI_PAGES_URL` for subpath builds.
After building, `npm run check:publication` checks the artifact for credentials,
common private identifier fields, raw-file copies and source maps. These checks
cannot determine whether curated behavioral data is appropriate to publish.
Review the artifact and privacy implications before manually running the Pages
job. See [architecture](docs/architecture.md) for deployment limitations.

## Data preparation

The preparation script makes no network requests. Install `tzdata` from
`requirements.txt` if the Python environment has no IANA timezone database:

```powershell
python scripts\prepare_gaming_data.py
```

It reads the Riot JSON export and one Steam export and atomically regenerates
`src/lib/data/gaming.json`; it does not modify the raw inputs. If several Steam
session exports exist, select a folder by name:

```powershell
python scripts\prepare_gaming_data.py --steam-export <folder-name>
```

The selected Steam folder must contain `json/steam_sessions.json` and
`csv/purchases.csv`. The browser scraper described below
does **not** create `steam_sessions.json`; the existing process-session export
must be supplied separately. The local-file extractor is also not currently an
input to this preparation script. Missing or unsupported inputs stop preparation
with an error rather than being fabricated.

## Optional data collection

These commands are for a later, deliberate refresh; they are not required to
view the existing curated snapshot.

1. Install the Python packages in `requirements.txt` if using the collectors.
2. For Riot, copy `.env.example` to `.env`, set `RIOT_API_KEY` and `RIOT_PUUID`,
   then run `python scripts\fetch_riot_data.py`. The script uses `euw1` and
   `europe`, and reuses downloaded match details.
3. For Steam, install Chromium with `python -m playwright install chromium`,
   then run `python scripts\scrape_steam_data.py` and sign in manually in the
   visible browser. No Steam API key is required. Each run writes an incremental
   export under `data/raw/steam/`; unavailable sections are reported.
4. On Windows, `python scripts\extract_local_steam_data.py` can read local Steam
   files under `C:\Program Files (x86)\Steam` without network access or an API
   key. Its CSV output is separate from the current preparation pipeline.

## Interpretation and privacy

All chapters use the inclusive observation period **2025-11-20 to 2026-11-20**
in **Europe/Berlin**. The user confirmed that the Steam session timestamps
represent this timezone; Riot timestamps are converted from UTC with daylight
saving. Matches and sessions are included by start date with their complete
reported durations and statistics; purchases are filtered by individual date
before monthly aggregation. The first and last months are partial. Lifetime
mastery, ranked snapshots, Replay and library aggregates are excluded because
their statistics cannot be restricted to this period.

Steam process durations are not necessarily active playtime: incomplete
sessions retain missing durations and processes over 12 hours are flagged.
Coverage may be incomplete and an absence of records is not proof of
inactivity. Their measures differ, so total durations are not
directly comparable. Purchase totals remain separated by currency and cannot
currently be linked reliably to game usage or used for cost-per-hour.

Never publish `.env`, API keys, personal identifiers or raw account data.
Curated data excludes Riot PUUIDs, match IDs, other players' records, individual
purchase details and payment methods. The scatterplot exposes selected
individual match statistics; the rhythm clock exposes dates, hours and
champion or game names for individual starts. These and other behavioral data
require privacy review before publication.

## Documentation

- [Requirements](docs/requirements.md) and [architecture](docs/architecture.md)
- [Data schema and findings](docs/data-schema.md)
- [Storytelling](docs/storytelling.md) and [design direction](docs/design.md)
- [Motion design](docs/motion-design.md) and [creative brief](docs/masterprompt2.md)
- [Phase status](docs/tasks.md) and [project instructions](.github/copilot-instructions.md)
- [Original master prompt](docs/masterprompt.md) (historical)
