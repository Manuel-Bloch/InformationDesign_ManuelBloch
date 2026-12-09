# Beyond the Score — Requirements

## Project

Beyond the Score is an interactive data-storytelling single-page application about the user's personal table tennis year 2026. It should make the year's development and match activity understandable through a clear narrative grounded in the supplied records.

This document defines product requirements only; it does not implement application features.

## Data scope and integrity

- Use the original CSV files in `data/source/` as the source of truth. Inspect headers, values, date ranges, and relationships before using a field. Load the documented, pseudonymized frontend exports from `static/data/processed/`.
- Personal history is primarily represented by `ttr_history.csv`, including event dates, event names and types, TTR before and after each event, TTR change, and match outcomes where present.
- `doubles.csv` and `sets.csv` contain match and set details. Use them only when their keys and relationship to the user's personal records have been verified.
- `season_history.csv` describes table-tennis seasons, which do not necessarily align with the calendar year. Do not label season totals as calendar-year totals.
- Keep personal results distinct from club, team, opponent, ranking, or league-wide context. Clearly label any comparative context.
- Never fabricate records, values, missing data, events, or interpretations. Calculate displayed metrics from validated source rows and make assumptions explicit.
- Represent missing or invalid values as unavailable rather than replacing them with invented values. Do not imply that a missing date means no activity.
- Preserve the source CSVs.

### Current 2026 coverage

In the supplied snapshot, `ttr_history.csv` has 17 calendar-2026 entries dated January 14 through December 4, all with event type `meeting`. The 2026 records in `doubles.csv` are doubles. The snapshot therefore does not establish a complete calendar-year record or support claims about other 2026 event types. Derive the displayed coverage range from the valid data at runtime/build time, and describe the story as “2026 so far” until complete-year coverage is available.

## Mandatory features

### Story and content

- Present a coherent, readable story of the user's 2026 activity and TTR development, based only on what the data supports.
- Open with a concise year-to-date summary and clearly state the period covered.
- Separate observed facts from interpretation. Avoid unsupported superlatives, causal claims, or conclusions.
- Explain relevant measures and distinguish a calendar year from a table-tennis season.

### Real data visualizations

- Include an interactive TTR timeline for valid 2026 records, using actual dates and TTR values. Show changes and event markers without inventing intermediate data points.
- Include a visual summary of wins and losses for the covered period when the source fields are valid and can be aggregated without double counting. Label counts and time coverage.
- Make individual event details available from the visualization or a coordinated detail view, including the actual event date/name and recorded TTR change; include match outcome details only when present.
- Provide equivalent readable data labels or a data table/list so chart values are not available only through visual interpretation.
- Label axes, units, periods, and metrics clearly. Make missing values and date gaps understandable.

### Meaningful interaction

- Allow users to select a timeline event and inspect its source-backed details.
- Provide a way to narrow the displayed activity to a date range within 2026, with a clear way to restore the full available period.
- Keep summary values, visualizations, and event details consistent with the active selection/filter.
- Provide visible selected, focus, and empty/no-results states. Do not silently hide records due to invalid or unavailable fields.

### Responsive design and accessibility

- Support narrow mobile screens, tablets, and desktop layouts without horizontal overflow or loss of content.
- Make all controls operable with a keyboard and provide visible focus indicators and meaningful accessible names.
- Do not rely on color, hover, motion, or sound alone to communicate information. Provide text equivalents for important chart information and accessible descriptions for visualizations.
- Maintain readable text and sufficient contrast; respect reduced-motion preferences.
- Keep chart interaction usable with touch input as well as a pointer.

### Technical and deployment requirements

- Use the existing SvelteKit project with Svelte 5, TypeScript, D3.js where appropriate, and native CSS.
- Keep the app statically generated and compatible with GitLab Pages, including deployment under a project subpath.
- Ensure app routes, static assets, and CSV requests respect the configured base path; avoid assumptions that the site is hosted at the domain root.
- Ensure the deployed artifact includes the data files required by the app and matches the static adapter's output configuration.
- Validate changes with the project's `npm run check` and `npm run build` commands.

## Optional features

These are not required for the initial version and should be implemented only when explicitly prioritized:

- Compare the 2026 calendar-year results with previous years or table-tennis seasons, clearly explaining differences in period and data coverage.
- Add match- or set-level drill-downs using `doubles.csv` and `sets.csv` after verifying that records can be reliably joined to the user's own activity.
- Add contextual club, team, league, or ranking information from the corresponding CSVs, clearly distinguished from personal results.
- Add shareable filtered views, URL-persisted selections, or data export.
- Add decorative transitions or other presentation enhancements, provided they respect accessibility preferences and do not obscure the data.

## Out of scope unless requested

- Fabricated/demo data or synthetic values used to fill gaps.
- Claims that the 2026 record is complete before the source data covers the full intended period.
- New dependencies, backend services, user accounts, or features not explicitly requested.
