# Gaming data schema

## Scope and preparation

`scripts/prepare_gaming_data.py` reads the private raw exports and atomically
regenerates `src/lib/data/gaming.json` without changing the inputs. Every
observation is restricted to **2025-11-20 through 2026-11-20 inclusive**,
using the Europe/Berlin local calendar. Riot UTC timestamps are converted with
daylight-saving rules before filtering. The user confirmed that the naive
Steam session timestamps represent Europe/Berlin local time; Steam purchase
dates are date-only local calendar dates.

Matches and sessions are selected by their start date; their complete reported
match statistics and process durations are attributed to that start, including
any portion after midnight or the period boundary. This is not a measure of
time clipped to the period. Purchases are filtered individually before monthly
aggregation, so the two November boundary months are partial. Missing records
are not evidence of inactivity.

The script requires Riot `summoner.json`, `match_ids.json` and matching detail
files, plus one Steam export with `json/steam_sessions.json` and
`csv/purchases.csv`. The Steam collectors do not produce that session JSON.
Lifetime mastery, ranked snapshots, Replay and library aggregates cannot be
restricted to these dates and are not included in the prepared dataset.

## Root

| Field | Meaning |
|---|---|
| `schemaVersion` | `2` |
| `observationPeriod` | Inclusive `start`, `end` and IANA `timezone`. |
| `riot` | Selected match records and first/last recorded-start coverage. |
| `steam` | Selected process sessions, monthly spending and coverage. |
| `comparison` | Coverage and comparability limitations. |

## Riot

Each match represents the selected player's participant record. `dateLocal`
and `hourLocal` are the Berlin-local start date and hour. The remaining fields
are `mode`, `queueId`, `durationSeconds`, `championId`, `championName`,
nullable `position`, `won`, `kills`, `deaths`, `assists`, `goldEarned`,
`damageToChampions` and `visionScore`.

`riot.coverage` contains `firstMatchDateLocal`, `lastMatchDateLocal` and
`matchCount`. First and last starts are not proof of continuous observation.
Modes and queues remain distinct when interpreting performance.

## Steam

Each process session has `date` and `hour` in the confirmed local timezone,
`appId`, `gameName`, nullable `processDurationSeconds`, `processCount`,
`status` and `longProcess`. Missing ends have null duration; durations over
12 hours are flagged, not removed. Process durations are not necessarily active
playtime and may overlap.

Each `monthlySpending` record groups selected transactions by `month`,
`currency` and `transactionType`, with `totalMinorUnits` and
`transactionCount`. Currencies are not converted or combined. Individual
purchases, product names and payment methods are omitted; purchase-to-game
joins and cost-per-hour are not supported.

`steam.coverage` reports first/last recorded session dates, session counts,
missing-end and long-process counts and threshold, timezone, purchase count and
first/last purchase months. These dates do not establish continuous coverage.

## Comparison and privacy

Both platforms use the same local calendar and requested window, but their
records, observed coverage and duration definitions differ. Calendar alignment
does not make their absolute durations or frequencies directly comparable.

Riot PUUIDs are used only for matching and privacy checking in memory. PUUIDs,
match IDs, other players' records and individual purchase details are excluded.
Curated behavioral records still require review before publication.
