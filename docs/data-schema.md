# Data schema and CSV audit

## Scope and method

This is a read-only audit of the nine original CSV files, now preserved in `data/source/`, as inspected on 2026-12-09. Record counts exclude the header row. “Missing” means an empty CSV cell; `null` values inside JSON strings and empty JSON arrays are described separately. Types are inferred from observed populated values, not enforced by a schema. Dates and counts may change if the scraper refreshes the files.

The files contain 2,425 rows in total.

## Dataset inventory

| File | Rows | Date coverage / period |
|---|---:|---|
| `clubs.csv` | 14 | No date column |
| `doubles.csv` | 64 | `start_date`: 2026-09-09 to 2026-12-08 |
| `players.csv` | 185 | No date column |
| `rankings.csv` | 716 | Seasons `26/27` and `JVR 26/27`; no date column |
| `season_history.csv` | 8 | `start_date`: 2019-09-23 to 2026-09-25; `end_date`: 2020-06-30 to 2026-12-04 |
| `sets.csv` | 1,270 | No date column |
| `standings.csv` | 38 | Seasons `26/27` and `JVR 26/27`; no date column |
| `tournaments.csv` | 14 | `date`: 2020-01-04 to 2025-08-10 |
| `ttr_history.csv` | 116 | `date`: 2019-09-23 to 2026-12-04 |

## Columns, observed types, and blank cells

### `clubs.csv` — 14 rows

| Column | Observed type | Missing |
|---|---|---:|
| `club_number` | Integer identifier | 0 |
| `club_name` | Text | 0 |
| `group_ids` | Semicolon-delimited group identifiers (text) | 0 |
| `team_ids` | Semicolon-delimited team identifiers (text) | 0 |

### `doubles.csv` — 64 rows

| Column | Observed type | Missing |
|---|---|---:|
| `meeting_id` | Integer identifier | 0 |
| `match_index` | Integer | 0 |
| `start_date` | ISO datetime text with UTC offset | 0 |
| `team_home` | Text | 0 |
| `team_guest` | Text | 0 |
| `match_name` | Text (for example, `D1-D1`, `D2-D2`) | 0 |
| `game_type` | Text; all 64 rows are `double` | 0 |
| `players_home` | Semicolon-delimited player names (text) | 0 |
| `players_guest` | Semicolon-delimited player names (text) | 0 |
| `sets_home` | Integer | 0 |
| `sets_guest` | Integer | 0 |
| `match_json` | JSON object serialized as text | 0 |

### `players.csv` — 185 rows

| Column | Observed type | Missing |
|---|---|---:|
| `player_id` | Integer identifier | 0 |
| `player_name` | Text | 0 |
| `club_id` | Integer identifier | 0 |
| `team_id` | Integer identifier | 0 |
| `age_group` | Text | 13 |
| `current_ttr` | Integer | 19 |
| `peak_ttr` | Integer | 1 |
| `qttr` | Integer | 56 |
| `league` | Text | 0 |
| `playing_hand` | Text | 0 |
| `playing_style` | Text | 0 |

### `rankings.csv` — 716 rows

| Column | Observed type | Missing |
|---|---|---:|
| `ranking_type` | Text | 0 |
| `group_id` | Integer identifier | 496 |
| `season` | Text | 0 |
| `rank` | Text ranking label (including decimal-style labels) | 0 |
| `player_name` | Text | 0 |
| `player_id` | Text identifier | 404 |
| `team_name` | Text | 0 |
| `balance` | Text win-loss ratio | 496 |
| `ttr` | Integer | 220 |
| `source_url` | Text URL | 0 |
| `values_json` | JSON object serialized as text | 0 |

The ranking types are `andro_club` (496 rows), `group_spieler` (172), and `group_doppel` (48). Missingness is type-dependent: all `andro_club` rows have blank `group_id` and `balance`; `group_doppel` rows have blank `player_id` and `ttr`; `group_spieler` rows have blank `ttr`.

### `season_history.csv` — 8 rows

| Column | Observed type | Missing |
|---|---|---:|
| `season` | Text season label | 0 |
| `start_date` | ISO date | 0 |
| `end_date` | ISO date | 0 |
| `event_count` | Integer | 0 |
| `meeting_count` | Integer | 0 |
| `tournament_count` | Integer | 0 |
| `correction_count` | Integer | 0 |
| `matches_reported` | Integer | 0 |
| `matches_won` | Integer | 0 |
| `matches_lost` | Integer | 0 |
| `ttr_start` | Integer | 0 |
| `ttr_end` | Integer | 0 |
| `ttr_change_sum` | Integer | 0 |
| `event_names_json` | JSON array serialized as text | 0 |

### `sets.csv` — 1,270 rows

| Column | Observed type | Missing |
|---|---|---:|
| `meeting_id` | Integer identifier | 0 |
| `match_index` | Integer | 0 |
| `match_name` | Text | 0 |
| `game_type` | Text (`single` or `double`) | 0 |
| `set_number` | Integer | 0 |
| `home_player_pair` | Text player name or semicolon-delimited names | 0 |
| `guest_player_pair` | Text player name or semicolon-delimited names | 0 |
| `home_points` | Integer | 0 |
| `guest_points` | Integer | 0 |
| `winner` | Text team name | 0 |

### `standings.csv` — 38 rows

| Column | Observed type | Missing |
|---|---|---:|
| `group_id` | Integer identifier | 0 |
| `season` | Text | 0 |
| `phase` | Text | 0 |
| `rank` | Integer | 0 |
| `team_name` | Text | 0 |
| `matches_played` | Text (usually a count; one withdrawal note) | 0 |
| `wins` | Integer | 1 |
| `draws` | Integer | 1 |
| `losses` | Integer | 1 |
| `games` | Text score ratio | 1 |
| `game_difference` | Signed integer | 1 |
| `points` | Text points ratio | 1 |
| `source_url` | Text URL | 0 |

The six blank result fields belong to the same withdrawn team row (`DJK Darching 1959`); its `matches_played` cell contains the text `zurückgezogen am 14.9.2026`, so that column cannot safely be treated as numeric without parsing and validation.

### `tournaments.csv` — 14 rows

| Column | Observed type | Missing |
|---|---|---:|
| `event_id` | Integer identifier | 0 |
| `date` | ISO date | 0 |
| `season` | Text | 0 |
| `tournament_name` | Text | 0 |
| `ttr_before` | Integer | 0 |
| `ttr_after` | Integer | 0 |
| `ttr_delta` | Integer | 0 |
| `match_count` | Integer | 0 |
| `source` | Text; all rows are `personal_ttr_history` | 0 |

### `ttr_history.csv` — 116 rows

| Column | Observed type | Missing |
|---|---|---:|
| `date` | ISO date | 0 |
| `event_date_time` | Datetime text without an explicit timezone | 0 |
| `event_type` | Text (`meeting`, `correction`, or `competition`) | 0 |
| `event_id` | Integer identifier | 0 |
| `event_name` | Text | 0 |
| `ttr_before` | Integer | 0 |
| `ttr_after` | Integer | 0 |
| `ttr_delta` | Integer | 0 |
| `match_location` | Text | 21 |
| `match_count` | Integer | 0 |
| `matches_won` | Integer | 0 |
| `matches_lost` | Integer | 0 |
| `opponents` | Semicolon-delimited names (text) | 106 |
| `matches_json` | JSON array serialized as text | 0 |
| `event_json` | JSON object serialized as text | 0 |

JSON columns have no blank cells, but may contain JSON `null` values or empty arrays. In particular, an empty `matches_json` array means no nested match details are supplied; it is not the same as a missing CSV cell.

## Identifiers and record grain

| Dataset | Observed identifier / grain |
|---|---|
| `clubs.csv` | `club_number` is unique (14/14). `club_name` is also unique in this snapshot. |
| `doubles.csv` | `(meeting_id, match_index)` is unique (64/64). Each nested `match_json.match_uuid` is populated and unique (64/64). `meeting_id` alone is not unique. |
| `players.csv` | `player_id` has 151 distinct values across 185 team-roster rows; 26 IDs occur more than once. `(player_id, team_id)` is unique (185/185) and represents a player/team assignment, not a match. |
| `rankings.csv` | No single stable row identifier is supplied. `player_id` is optional and repeats; ranking rows are observations by ranking type, season, group/source, and player or pair. |
| `season_history.csv` | `season` is unique (8/8); each row is an aggregate, not an event. |
| `sets.csv` | `(meeting_id, match_index, set_number)` is unique (1,270/1,270). |
| `standings.csv` | `(group_id, season, phase, rank)` and `(group_id, season, phase, team_name)` are each unique in this snapshot. |
| `tournaments.csv` | `event_id` is unique (14/14). |
| `ttr_history.csv` | `event_id` and `date` are each unique (116/116). |

## Relationships and join cautions

| Relationship | Observed result and caveat |
|---|---|
| `players.club_id` → `clubs.club_number` | All 14 distinct player club IDs are present in `clubs.csv`. |
| `players.team_id` → values inside `clubs.team_ids` | 36 of 43 distinct player team IDs are listed. Seven are not represented in the club lists, so this is a partial multi-value relationship. |
| Values inside `clubs.group_ids` → `rankings.group_id` and `standings.group_id` | All four listed group IDs appear in both datasets. |
| `rankings` ↔ `standings` | Four `(group_id, season)` pairs overlap. `rankings.group_id` is blank for all 496 `andro_club` rows. |
| `tournaments.event_id` → `ttr_history.event_id` | All 14 tournament IDs occur in history, and all 14 dates match. |
| `season_history.csv` ↔ `ttr_history.csv` | Season aggregates reconcile to all 116 history events: 95 meetings, 14 competitions (counted as tournaments in the season summary), and 7 corrections. This is an aggregate/date-range relationship, not a row-level foreign key. |
| `sets.csv` → `doubles.csv` | Join by `(meeting_id, match_index)`. 63 of 64 double-match rows have corresponding set rows; one does not. The sets file has no date, so date/year must come from a verified parent match. |
| `ttr_history.event_id` ↔ `doubles.meeting_id` | No IDs overlap. Do not treat these fields as a join key. |
| `players.csv` ↔ `rankings.csv` | Their `player_id` values do not overlap. Names overlap, but a name is not a guaranteed identifier; use the ranking row's own source context. |

`doubles.csv.match_json` and `ttr_history.csv.matches_json` contain nested player identifiers. The personal `person_id` observed in both is `NU2184381` for `Bloch, Manuel`. `players.csv` represents this player as numeric `player_id` `2184381`; this is a different representation and should not be joined by an undocumented string transformation. `doubles.match_json` also contains a separate competition `player_id` (`312099239`).

## Records belonging to the personal table tennis year 2026

The personal identity is corroborated by the nested match records naming `Bloch, Manuel` with `person_id` `NU2184381`, and by the matching player profile in `players.csv`. Use the following filters and keep event, individual-match, doubles-match, and season-aggregate grains distinct.

### Personal TTR event history

Select `ttr_history.csv` rows whose `date` is in calendar year 2026. There are 17 rows, all `meeting` events, dated 2026-01-14 through 2026-12-04. The event IDs are the row identifiers.

| Date | `event_id` | Event | TTR delta | Matches (won-lost) |
|---|---:|---|---:|---:|
| 2026-01-14 | 469866814 | BKA-Erwachsene \| BCF Wolfratshausen : BCF Wolfratshausen II | -24 | 2 (0-2) |
| 2026-01-23 | 469976016 | BKA-Erwachsene \| SV Warngau : BCF Wolfratshausen | +16 | 3 (3-0) |
| 2026-01-28 | 470050283 | BKA-Erwachsene \| BCF Wolfratshausen : SV Eurasburg-Beuerberg II | +2 | 2 (2-0) |
| 2026-02-04 | 470156313 | BKA-Erwachsene \| TV 1866 Bad Tölz III : BCF Wolfratshausen | +3 | 2 (2-0) |
| 2026-02-06 | 470174558 | BKA-Erwachsene \| TSV Dietramszell : BCF Wolfratshausen | -13 | 2 (0-2) |
| 2026-02-11 | 470262861 | BKA-Erwachsene \| BCF Wolfratshausen : TSV Bad Wiessee | -2 | 3 (1-2) |
| 2026-03-10 | 470678682 | BKA-Erwachsene \| TSV Wolfratshausen : BCF Wolfratshausen | -7 | 2 (1-1) |
| 2026-03-17 | 470804944 | BKA-Erwachsene \| SF Gmund-Dürnbach III : BCF Wolfratshausen | +4 | 3 (1-2) |
| 2026-09-25 | 471780237 | BKA-Erwachsene \| TSV Dietramszell : BCF Wolfratshausen | -3 | 2 (1-1) |
| 2026-10-02 | 471958509 | BKA-Erwachsene \| BCF Wolfratshausen : SG Hausham 1901 II | -14 | 2 (1-1) |
| 2026-10-16 | 472124138 | BKA-Erwachsene \| TV 1866 Bad Tölz III : BCF Wolfratshausen | -29 | 2 (0-2) |
| 2026-10-23 | 472185314 | BKB-Erwachsene \| TuS Holzkirchen 1888 III : BCF Wolfratshausen II | -13 | 2 (0-2) |
| 2026-10-30 | 472275180 | BKA-Erwachsene \| BCF Wolfratshausen : TSV Wolfratshausen | +20 | 2 (2-0) |
| 2026-11-06 | 472373219 | BKB-Erwachsene \| BCF Wolfratshausen II : SV Waakirchen-Marienstein | -2 | 2 (1-1) |
| 2026-11-13 | 472469931 | BKA-Erwachsene \| TuS Holzkirchen 1888 II : BCF Wolfratshausen | +13 | 2 (1-1) |
| 2026-11-27 | 472711145 | BKA-Erwachsene \| SV Eurasburg-Beuerberg/TSV 1926 Königsdorf (SG) III : BCF Wolfratshausen | +6 | 2 (1-1) |
| 2026-12-04 | 472826525 | BKA-Erwachsene \| BCF Wolfratshausen : TV Miesbach II | 0 | 2 (2-0) |

The event rows report 37 individual matches in total (19 won, 18 lost) and a summed TTR delta of -43. These are totals from the supplied history rows, not proof that the full calendar year is present. The data has a gap from 2026-03-18 through 2026-09-24; the first and last observed dates also do not cover the calendar-year boundaries.

Nested `matches_json` contains 21 individual match records across 10 of the 17 events, each identifying `Bloch, Manuel` / `NU2184381`. The first seven 2026 event rows have empty `matches_json` arrays and blank `opponents`; their event-level result fields are populated but detailed opponents/match records are not.

### Personal doubles and related set records

In `doubles.csv`, select 2026 rows whose nested `match_json.mm_player11` through `mm_player22` includes `person_id` `NU2184381`. This identifies 9 doubles matches. The score below is home sets:guest sets; “side” indicates the player's team.

| Date | Match key (`meeting_id` / `match_index`) | Fixture | Score | Personal side |
|---|---|---|---:|---|
| 2026-09-25 | 16143799 / 2 | TSV Dietramszell — BCF Wolfratshausen | 3:2 | Away |
| 2026-10-02 | 16143831 / 2 | BCF Wolfratshausen — SG Hausham 1901 II | 3:1 | Home |
| 2026-10-16 | 16143800 / 2 | TV 1866 Bad Tölz III — BCF Wolfratshausen | 1:3 | Away |
| 2026-10-23 | 16193313 / 1 | TuS Holzkirchen 1888 III — BCF Wolfratshausen II | 1:3 | Away |
| 2026-10-30 | 16143828 / 2 | BCF Wolfratshausen — TSV Wolfratshausen | 3:0 | Home |
| 2026-11-06 | 16193320 / 1 | BCF Wolfratshausen II — SV Waakirchen-Marienstein | 3:2 | Home |
| 2026-11-13 | 16143793 / 1 | TuS Holzkirchen 1888 II — BCF Wolfratshausen | 1:3 | Away |
| 2026-11-27 | 16143822 / 1 | SV Eurasburg-Beuerberg/TSV 1926 Königsdorf (SG) III — BCF Wolfratshausen | 3:2 | Away |
| 2026-12-04 | 16143789 / 1 | BCF Wolfratshausen — TV Miesbach II | 3:0 | Home |

These nine match keys have 37 corresponding set rows in `sets.csv`. Join those rows with `(meeting_id, match_index)` and inherit the date only from the verified `doubles.csv` parent. Do not add these doubles scores to the TTR event `matches_won`, `matches_lost`, or `match_count`; they are a separate match grain.

### Other 2026-related records (context, not additional events)

- `season_history.csv` has one `2026/27` aggregate, 2026-09-25 to 2026-12-04: 9 events, all meetings; 18 matches reported (9 won, 9 lost); TTR 1442 to 1420, change -22. These nine events overlap the September–December rows in `ttr_history.csv`; do not count the aggregate as nine more events or as a full calendar-2026 total.
- `rankings.csv` has one `group_spieler` row for `Manuel Bloch` in season `26/27`, group `524183`, rank `2.2`, balance `8:6`; its `ttr` is blank. It is season ranking context without an event date, not a calendar-year match.
- `players.csv` has two profile/team rows for `Manuel Bloch` (`player_id` `2184381`, club `312099`) with team IDs `3115753` and `3116083`. They describe roster assignments, not 2026 events.
- `standings.csv` includes team-level entries for BCF Wolfratshausen teams in `26/27`; standings are club/team context, not personal results.
- `tournaments.csv` has no 2026 rows (its latest date is 2025-08-10). The 14 tournament rows are historical and their IDs are represented in `ttr_history.csv`.
- `clubs.csv` is reference data and has no date. Do not treat the whole `doubles.csv` file, all player profiles, rankings, standings, or club rows as personal 2026 records.

## Interpretation limits

- The supplied snapshot is not a complete calendar-year 2026 record: TTR history ends on December 4, and match-detail files have different coverage and grain.
- No event in a date gap is evidence of missing source coverage, not proof that no table tennis was played.
- Keep date-stamped event rows, nested singles details, doubles matches, set rows, player profiles, rankings, and season aggregates distinct.
- Do not join on player names alone, combine separate ID namespaces, or count aggregate and detail rows together.

## Frontend-ready exports

The dated, pseudonymized frontend subset and its filters, joins, aliases, normalization, and duplicate checks are documented in [`data-preparation.md`](./data-preparation.md). The original source CSV contents remain unchanged under `data/source/`; derived CSVs are stored in `static/data/processed/`.
