# Beyond the Score

## Editorial premise

Tell the 2026 table tennis story through two separate measures: match outcomes and TTR movement. The available record is close to even by individual match results (19 wins, 18 losses) but ends 43 TTR points below its first 2026 reading. A late-season recovery and a stronger separate doubles record complicate that headline.

Present this as a **2026 snapshot through December 4**, not a complete year review. The supplied personal history has 17 meeting entries from January 14 to December 4, with no records between March 18 and September 24. A gap in the files is not evidence that no table tennis was played.

## Evidence and editorial rules

- Identify personal match records by the embedded `person_id` for Bloch, Manuel (`NU2184381`); do not expose technical identifiers in reader-facing copy.
- Keep the data grains separate: 17 TTR meeting entries and their 37 reported individual match outcomes; 21 detailed individual match records; 9 personal doubles matches and their 37 set records; and season-level aggregates.
- Only 21 of the 37 reported individual matches have nested match details, across 10 of the 17 events. The first seven events have empty `matches_json` arrays and no opponent names. Show unavailable detail explicitly.
- The nine personal doubles matches have a separate 7–2 record. Do not combine this with the 19–18 individual match record.
- Avoid explanations of why a TTR value changed unless the source supports them. Treat `expected_result` as an uninterpreted field until its definition and encoding are verified.
- Do not imply that a calendar gap is inactivity or that the December 4 data is a final full-year result.

## Chapter structure

### 1. Opening Serve

**Message**  
The record looks almost even on match outcomes, but not on rating movement: 19–18 in the individual match summaries alongside a 43-point TTR decrease from the first observed reading (1463) to the last (1420). Introduce the coverage limit immediately.

**Visualization**  
A compact editorial scorecard with separate figures for individual results, TTR movement, and doubles. Pair it with a visible date-coverage marker: January 14–December 4, with the March–September gap called out.

**Required data**  
`ttr_history.csv`: 2026 dates, `match_count`, `matches_won`, `matches_lost`, `ttr_before`, and `ttr_after`; `doubles.csv`: the nine verified personal matches. Compute summaries from their own records and label them by match type.

**User interaction**  
Selecting a scorecard figure moves to its evidence chapter. Selecting the coverage marker explains the missing interval and the as-of date.

### 2. Every Match — every result we can verify

**Message**  
The source reports 37 individual match outcomes, but provides nested details for only 21. Nine separate doubles results are available with set-by-set scores. The story must be transparent about what “every” means in this snapshot.

**Visualization**  
A filterable match ledger grouped by meeting date. Show all 17 event summaries; expand only where detailed individual match records exist. Present doubles in a separate lane with their 37 linked sets, not as individual TTR matches.

**Required data**  
`ttr_history.csv`: event date/name, `match_count`, win/loss totals, and `matches_json`; `doubles.csv`: personal identity in `match_json`, match key, date, teams, players, and set totals; `sets.csv`: matching `(meeting_id, match_index)` rows.

**User interaction**  
Filter by date or result and select a meeting to inspect available details. Where nested details are absent, retain the event-level result and state that match-by-match data is unavailable—do not generate placeholder matches.

### 3. The Journey

**Message**  
The observed TTR falls from 1463 to a low of 1383 after the October 23 event, then rises 37 points to 1420 by December 4. The late recovery is real in the records, but the long gap prevents a continuous year narrative.

**Visualization**  
A TTR timeline with event-level delta bars. Break the line across the March–September data gap rather than interpolating through it. Annotate the observed high, low, largest drop (−29 on October 16), largest gain (+20 on October 30), and last recorded value.

**Required data**  
`ttr_history.csv`: valid 2026 `date`, `ttr_before`, `ttr_after`, `ttr_delta`, and event labels. `players.csv` may supply the profile’s `peak_ttr` and `current_ttr`, but distinguish these profile fields from dated observations.

**User interaction**  
Select a point or delta bar to reveal the event summary. A date-range control updates the timeline and its summary; preserve visible gap and coverage cues for every selection.

### 4. Against All Odds — expectations versus results

**Message**  
The detailed match records include both actual outcomes and fields named `expected_result` and `other_ttr`. These may help explore whether outcomes differed from expectations, but the data alone does not establish that a match was an “upset.”

**Visualization**  
A match-level expectation-versus-outcome plot for the 21 detailed individual matches. If the meaning of `expected_result` is verified, show it on a clearly labeled expectation axis and distinguish wins and losses. Otherwise, adapt the chapter to “Opponent Rating and Result” and show only verified opponent ratings and outcomes.

**Required data**  
`ttr_history.csv` → nested `matches_json`: `expected_result`, `other_ttr`, `own_points`, `other_points`, opponent name, and event date. These fields are present for 21 detailed matches across 10 events; they are not available for all 37 reported individual matches.

**User interaction**  
Select a match to inspect its actual outcome, opponent rating, and source-backed event. Filter by outcome or opponent rating only after validating their types and meanings. Do not label a result an upset until the expectation field is defined and parsed correctly.

### 5. Under Pressure — three deciding doubles sets

**Message**  
Three verified personal doubles matches went to a fifth set; the personal team won one and lost two. One deciding set ended 12–14. This is a small, specific sample—not evidence of a general “clutch” tendency.

**Visualization**  
Three set-sequence strips for those five-set doubles matches, highlighting the deciding set and showing the actual points from the personal team’s perspective. Keep the 37 recorded doubles sets available as context without inventing a pressure threshold.

**Required data**  
`doubles.csv`: the nine identity-verified personal matches and home/away side; `sets.csv`: set number, home/guest points, and winner joined by `(meeting_id, match_index)`. The three deciding-set scores from the personal team’s perspective are 7–11, 11–9, and 12–14.

**User interaction**  
Select a match to step through its recorded sets and inspect the deciding set. Provide a text score sequence alongside the visual and identify that the chapter covers doubles only.

### 6. Opponent Universe — the opponents on record

**Message**  
The available detailed individual matches name 21 opponents and include opponent TTR values from 919 to 1647. This is the detailed subset, not a complete list of everyone faced in 2026.

**Visualization**  
A sorted opponent-rating field or constellation linking each recorded opponent to the match date and result. Keep one mark per recorded match so repeat opponents remain visible if future data includes them.

**Required data**  
`ttr_history.csv` → nested `matches_json`: `other_person_id`, `other_person_name`, `other_ttr`, `other_team_name`, actual result, and scheduled time. `opponents` is blank for the first seven 2026 events, so it cannot fill the missing detailed records.

**User interaction**  
Select an opponent to reveal their recorded matches and outcomes; filter the available marks by team, rating range, or result. State that only the 21 detailed individual matches are represented.

### 7. Rhythm of Play

**Message**  
The records cluster in January–March and September–December: 3 meeting entries in January, 3 in February, 2 in March, 1 in September, 4 in October, 3 in November, and 1 through December 4. No 2026 entries are present from April through August.

**Visualization**  
A year calendar or month strip with marks only on recorded event dates. Distinguish the nine dates that also have a personal doubles result, while leaving months without source rows visibly identified as unrecorded in this dataset.

**Required data**  
`ttr_history.csv`: 2026 dates and event counts; `doubles.csv`: verified personal match dates. Both datasets have date gaps and different record grains.

**User interaction**  
Select a month to filter the event timeline and match ledger. Selecting an event date opens its records; a month with no rows should explain the data coverage rather than state that no play occurred.

### 8. Final Score — through December 4

**Message**  
Close with the latest defensible snapshot: 19–18 in reported individual match outcomes, TTR 1420 at the latest event, and 7–2 in the separate personal doubles matches. Make clear this is not a complete calendar-year final.

**Visualization**  
A closing split scorecard for individual outcomes, TTR change, and doubles, with an explicit “data through December 4, 2026” label and a link back to the full timeline. Do not merge the measures into one combined score.

**Required data**  
`ttr_history.csv`: 2026 event and outcome totals plus latest TTR; `doubles.csv`: nine personal doubles outcomes. `season_history.csv` and `rankings.csv` may be shown only as separately labeled season context: the 2026/27 season aggregate is 9–9, while the group ranking row shows 8:6 and has a different scope.

**User interaction**  
Allow readers to revisit the events behind each figure and reset all filters to the full available snapshot. Keep the coverage caveat visible in the closing view.

## Source files

- Personal event and individual-match history: `../data/source/ttr_history.csv`
- Personal doubles and team-match detail: `../data/source/doubles.csv`
- Set-level scores: `../data/source/sets.csv`
- Profile and current/peak TTR fields: `../data/source/players.csv`
- Season and ranking context: `../data/source/season_history.csv`, `../data/source/rankings.csv`
- Frontend-ready pseudonymized export for the 2025-11-10–2026-11-10 window: `../static/data/processed/`
- Detailed field coverage and join limits: `./data-schema.md`
