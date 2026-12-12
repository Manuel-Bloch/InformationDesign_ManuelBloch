# Architecture

## Current state

- SvelteKit uses Svelte 5, TypeScript, D3.js and native CSS.
- `src/routes/+page.svelte` composes the site header, chapter navigation,
  data-led introduction, Chapters 2–7 and
  footer. Navigation and section IDs share one chapter list.
  `src/routes/+layout.ts` enables prerendering. Chapters 2–6 render interactive
  D3 layouts with Svelte; Chapter 7 summarizes those observations.
- `src/lib/components/sections/TwoWorlds.svelte` renders Chapter 1's
  coverage ledger and decorative SVG. Its pointer response is browser-only
  and cleans up on unmount; shared GSAP actions handle kinetic text and
  scroll-linked movement with reduced-motion fallbacks.
- `src/lib/data/gaming.json` is the prepared static snapshot.
  `src/lib/data/types.ts` describes its records, and `src/lib/data/index.ts`
  imports it and exports the typed `gamingData` value. `src/routes/+page.server.ts`
  selects coverage fields, derives monthly, preference, weekday/hour and purchase
  aggregates, and projects selected per-match and rhythm-start fields for the prerendered page.
  No runtime API call is needed, and the full dataset is not passed to the
  browser. Individual match statistics and dated rhythm records require privacy review.
- `src/styles/` contains the shared palette and design tokens, global layout
  utilities, typography and reduced-motion-aware animation. The root layout
  imports these styles and locally bundled Space Grotesk, DM Sans and IBM Plex
  Mono fonts. Light and dark chapter environments use shared color tokens and
  contrast variants; the shared surface texture is a local SVG data image.

## Data flow

```text
data/raw/riot/ and one data/raw/steam/<export>/  (private, ignored)
                         |
          scripts/prepare_gaming_data.py  (offline)
                         |
             src/lib/data/gaming.json
                         |
       src/lib/data/index.ts + types.ts
                         |
     +page.server.ts: coverage, aggregates and selected record fields
                         |
          prerendered Chapters 1 to 7
```

The page owns Svelte 5 reactive selection state rather than a module-level
singleton, keeping prerendered requests isolated. The selected platform is
shared by Chapters 2 and 4; champion and game selections are separate and
only filter their own platform. Each platform has its own inclusive start-month
range. Chapter 2's brush and selectors set that platform's range; its chart
still shows other months for context. Chapters 3, 4 and 7 use the corresponding
range, and Chapter 5 applies the Riot range and champion along with its local
queue and role filters. Constellations and fingerprints retain all categories
within their selected period so their shares have an explicit denominator;
selecting one filters the matching timeline and clock. The fingerprint's
`Other` group is inspection only. Global reset clears both platform selections
and ranges; local chart controls retain their own scopes.

The page uses date/hour records with champion or app IDs to rebuild filtered
counts, plus match dates for the match study. Per-game monthly Steam aggregates
are prepared server-side using the existing duration and bucket calculations,
instead of sending individual session durations to the browser. These added
aggregates and dated records remain personal behavioral data requiring privacy
review. Purchase totals, coverage and the final narrative's full-period summary
are not filtered by interactive activity selections; all are restricted to the
central observation period.

`src/lib/data/time-investment.ts` groups durations by the record's start month,
using the Berlin-local dates prepared offline. It preserves empty months as
unobserved rather than asserting inactivity, counts missing
ends separately, retains long processes and builds completed-session duration
buckets. Chapter 2 shows the two platforms separately, not as comparable hours.
`TimeInvestment.svelte` uses an isolated D3 brush and zoom behavior to select
whole-month ranges and adjust the visible domain. Svelte owns the selected
range, chart marks and summaries; native selectors, zoom controls and a table
provide alternatives. The timeline pin is scoped to viewports where it fits.

`src/lib/data/preferences.ts` counts champion appearances by champion ID and
Steam process sessions by app ID. Chapter 3 uses separately scaled D3 force
constellations with clustered, ranked and circular arrangements. Circle area
represents record count within each dataset; pointer dragging returns nodes to
their layout, and selection, keyboard navigation, selectors and tables expose
the underlying records. Force simulations are stopped and computed
synchronously, including during prerendering. Lifetime mastery snapshots are
excluded. Steam sessions are not active
playtime or a complete game library.

`src/lib/data/gaming-rhythm.ts` counts recorded starts by weekday and hour.
Weekdays are derived from recorded calendar dates without converting Steam
timestamps. Chapter 4 presents each platform separately in a radial clock:
concentric weekday rings and hourly sectors use color intensity for start
counts. The clock, native selectors and table provide access to the data.
Selected segments reveal projected dates, hours and champion or game names
(and match modes). These projections also carry public champion or app IDs.
The individual records are included in the prerendered page and require
privacy review; no raw match or account identifiers are sent.
Both are labeled Europe/Berlin; the Steam source timezone was confirmed by the user.

`src/lib/data/competitive.ts` projects the fields used by Chapter 5 without
Riot match IDs. The scatterplot defaults to the most frequent mode and queue;
the mixed view is explicitly labeled. Switchable axes use duration, KDA and
kill/death/assist counts. A D3 brush highlights records within the selected
rectangle, with numeric bounds as a keyboard alternative; zooming changes the
visible domain without changing filtered totals. With KDA on the vertical axis,
zero-death matches are undefined, appear in a separate lane and cannot be
brushed. Its local record numbers are display indices.

`src/lib/data/price-of-play.ts` lays out the calendar across the observation
window while retaining the curated currency/type aggregates.
Chapter 6 uses D3 scales for two switchable monthly tracks, one currency at a
time, with type filters and selected-month breakdowns. The optional year window
only limits and rescales the timeline; headline totals and the table cover the
full filtered period. A group with one transaction identifies its amount;
larger groups provide combined amounts only. Months without matching records
have no marks or implied zero spending. Purchase-to-game usage cannot be established.

Chapter 7 derives two independently normalized fingerprint glyphs from the
existing preference counts: the five most frequent categories and the sum of
the rest. D3 calculates segment angles and a smoothed share-driven outline;
Svelte owns selection and labels. The conclusion also retains the existing
weekday/hour, match and purchase context, observation periods and caveats.

The preparation script identifies the Riot player in memory, selects explicit
fields, validates the match history against match files, and checks that Riot
PUUIDs are absent from its output. It applies the inclusive 2025-11-20 to
2026-11-20 window in Europe/Berlin to Riot and Steam starts and individual
purchase dates before deriving any aggregates. Complete reported match and
session durations follow their start date, even across a boundary. Steam purchases are reduced to monthly
currency/type totals; process-session timestamps are reduced to date and hour.
It atomically replaces the curated JSON and leaves raw inputs untouched.
Refer to [data-schema.md](data-schema.md) for fields and limitations.

The Steam browser collector and local-file extractor do not create the
`steam_sessions.json` required by the preparation script. A session export must
already be present in the selected Steam folder, alongside purchases.
If multiple session exports exist, use `--steam-export <folder-name>`.

## Planned creative redesign

Keep the route focused on story composition and shared state. Build independent
chapter content and reusable visualization components under `src/lib/components/`;
derive chart data from the centralized layer. Svelte owns the DOM and state;
D3 handles scales, layouts and transformations. Keep the platform/period
semantics and empty states explicit in each visualization.

The chapter layouts are described in [design.md](design.md). GSAP
and its ScrollTrigger, SplitText, Flip and MorphSVG plugins support the
browser-only utilities in `src/lib/motion/index.ts`; the introduction uses
the kinetic-text and scroll-linked actions. `ChapterTransition.svelte` inserts
six noninteractive color-and-type interludes between chapters, with a
desktop-only optional pin. Their animation is scoped to decorative layers,
leaving chapter surfaces, data marks, reading order and controls unchanged.
Component-scoped animations and triggers are cleaned
up, and prerendered and reduced-motion content remains usable. Three.js
and Lenis require a specific feature-based justification. See
[motion-design.md](motion-design.md) for lifecycle and fallback details.
The Gaming Fingerprint uses interpretable, separately scoped encodings from
curated data without changing existing calculations.

## Static hosting

`vite.config.ts` configures the static adapter and derives a base path from
`CI_PAGES_URL`, unless `BASE_PATH` overrides it. Use SvelteKit-aware links and
asset paths so a GitLab Pages project subpath works. The `.gitlab-ci.yml` Pages
job builds and checks the static artifact, then publishes `build/` as `public/`.
It must be started manually on the default branch after a privacy review.
The GitHub Actions Pages workflow instead builds with `BASE_PATH=/twosidesofplay`
and publishes `build/` after the same publication check. Configure GitHub Pages
to use GitHub Actions; the workflow runs on pushes to `main` or manually.
`npm run check:publication` checks configured Riot credentials, common private
identifier fields, private paths, source maps and byte-identical raw files when
raw inputs are present. It cannot identify every sensitive transformation:
the intentionally curated match, session and spending data still needs review.
Do not publish `data/raw/` or `.env`. Actual deployment and the GitLab runner's
environment require verification on the target project.
