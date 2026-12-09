# Frontend data preparation

## Scope and outputs

Prepared on 2026-12-09 from the original CSVs, now preserved byte-for-byte under `data/source/` outside the public static directory. The selected interval is inclusive: **2025-11-10 through 2026-11-10**. Personal rows were identified from the source match data using the user's `person_id`; that identifier is not present in the exported files.

The original CSV contents remain unchanged; their location was moved from `static/data/` to `data/source/` so unredacted identities are not copied into the GitLab Pages build. The frontend-ready files are in `static/data/processed/`:

| Output | Rows | Grain |
|---|---:|---|
| `events.csv` | 19 | One personal TTR meeting entry |
| `individual_matches.csv` | 15 | One detailed individual match nested in a selected event |
| `doubles_matches.csv` | 6 | One personal doubles match |
| `sets.csv` | 25 | One set belonging to a selected personal doubles match |

All selected TTR events are meetings, dated 2025-11-12 through 2026-11-06. There are no tournament rows in the selected interval. The set records are child records of the six selected doubles matches; do not aggregate them as individual TTR matches.

This rolling 12-month export is not the same scope as a calendar-year 2026 story. It contains late-2025 records and ends before the later November/December 2026 events. Use it only with a story explicitly scoped to this interval, or prepare a separate calendar-2026 export before using the existing calendar-year narrative.

## Selection and exclusions

- Filter `ttr_history.csv` on its `date` field within the inclusive interval. Keep the 19 unique event rows.
- Flatten each selected row's `matches_json`; 15 detailed individual-match records are available. Events without nested details remain in `events.csv` with `detailed_matches=0`; no synthetic match rows are created.
- Filter `doubles.csv` by the same date interval and by the user's embedded `person_id`. This selects six matches.
- Keep only `sets.csv` records whose `(meeting_id, match_index)` belongs to one of those six selected doubles matches. This yields 25 sets.
- `tournaments.csv` has no rows in the interval. `season_history.csv`, `rankings.csv`, and `standings.csv` are not emitted because they are aggregates or season snapshots without a date grain suitable for this interval. `players.csv` and `clubs.csv` are reference snapshots, not dated events, and are not emitted.

## Joins and duplicate handling

- Assign local sequential `event_key` values (`E001`–`E019`) after sorting events by date. Individual-match rows use this key; no source event ID is exported.
- Join personal doubles to the selected TTR event by normalized date and exact home/away fixture. All six dates have exactly one TTR event, and all six fixture strings match. This is a validated date-and-fixture join; the source `event_id` and doubles `meeting_id` are different ID spaces.
- Join sets to doubles by `(meeting_id, match_index)`, then replace that source key with a generated `match_key` (`D001`–`D006`).
- Remove duplicate events by source `event_id`, nested individual matches by `(event_id, scheduled, other_person_id)`, doubles by `(meeting_id, match_index)`, and sets by `(meeting_id, match_index, set_number)`. No duplicate rows were found or removed in the selected records.
- Generated event and match keys are local to these exports and are not source-system identifiers.

## Normalization

- Export event and individual-match dates as ISO `YYYY-MM-DD` dates. The nested scheduled time is omitted because it has no explicit timezone.
- Parse timezone-aware doubles `start_date` values, convert to UTC, and export the ISO date. Set dates are inherited from their verified doubles parent.
- Convert `expected_result` decimal commas to decimal points. Keep TTR, set, match, and outcome values in separate numeric columns.
- Derive individual win/loss from `own_points` versus `other_points`; derive doubles and set win/loss from the personal side's score. Scores are expressed from the personal player's perspective where applicable.
- Omit raw event names, opponent lists, player names, team/club names, source IDs, URLs, and unrelated ranking/roster fields.

## Identity protection

- Replace every non-user player in the selected individual and doubles details with a consistent `Player NN` alias. Aliases are assigned deterministically for this export and shared across its files; no source-ID-to-alias mapping is exported.
- Remove all source player, event, match, and set identifiers. Replace event and match IDs with local sequential keys.
- Do not export team or club names. Doubles retains only the personal side (`home`/`away`) and role-based player aliases.
- Exact match dates, results, opponent TTR values, and `expected_result` values are retained for analysis. As these attributes may be linkable with outside records, the exports are **pseudonymized, not guaranteed irreversibly anonymous**. Treat them accordingly if publishing.

## Output schemas

- `events.csv`: `event_key`, `date`, `event_type`, `match_location`, `ttr_before`, `ttr_after`, `ttr_delta`, `matches_reported`, `matches_won`, `matches_lost`, `detailed_matches`.
- `individual_matches.csv`: `match_key`, `event_key`, `date`, `opponent_alias`, `opponent_ttr`, `expected_result`, `personal_sets`, `opponent_sets`, `result`.
- `doubles_matches.csv`: `match_key`, `event_key`, `date`, `match_type`, `personal_side`, `partner_alias`, `opponent_1_alias`, `opponent_2_alias`, `personal_sets`, `opponent_sets`, `result`.
- `sets.csv`: `match_key`, `event_key`, `date`, `set_number`, `personal_points`, `opponent_points`, `result`.

The source-file schema, coverage, and relationship audit is in [`data-schema.md`](./data-schema.md).
