# Creative direction and chapter redesign plan

[masterprompt2.md](masterprompt2.md) is authoritative for creative direction,
visuals, interaction and motion. Shared palette, type, spacing and grain
foundations, reusable motion utilities and all seven chapter compositions are
implemented. Existing data and interactions are preserved; see
[motion-design.md](motion-design.md) for motion and fallbacks.

## Exhibition identity

Make the story feel like an original digital exhibition rather than a dark
dashboard. Alternate light and dark environments, use strong color blocking,
asymmetric editorial compositions, meaningful full-bleed data displays,
organic forms, restrained grain and deliberate whitespace. Each chapter has a
distinct composition, while typography, navigation, interaction affordances
and data labeling create continuity. Do not copy layouts or assets from the
creative references in the brief, or rely on repetitive cards, generic
gradients, uniform layouts or repeated fade-ins.

### Palette and type

| Role | Color |
|---|---|
| Warm Paper | `#EDE9DF` |
| Ink | `#191816` |
| Burnt Orange / League of Legends | `#F45632` |
| Acid Lime / Steam | `#C5ED70` |
| Soft Lavender / supporting accent | `#B6ACED` |

Alternate Paper and Ink as environments. Orange and Lime identify platforms,
not outcomes or amounts. Use tested contrast variants when necessary; do not
rely on hue alone. Verify text, chart marks, focus outlines and controls against
their actual backgrounds; use text labels, shapes and patterns as additional cues.

Use **Space Grotesk** for expressive headlines, **DM Sans** for body and
interface text, and **IBM Plex Mono** for numbers, dates, scales and data
labels. These fonts are bundled locally with system fallbacks. Use fluid sizing and tight display
tracking without sacrificing zoom, wrapping or body-text readability.
Chapter openings vary in scale and alignment; the time, clock and performance
studies lead into expansive graphics, while the spending total and fingerprint
retain their own editorial emphasis. Platform-colored figures use contrast-aware
variants where needed and never replace their descriptive labels.

## Chapter-specific plan

All compositions below preserve existing calculations, datasets, filters,
selection, textual detail and table alternatives. On narrow screens, replace
spatially demanding or pinned layouts with a linear reading order and bounded
horizontal scrolling where necessary. Any new computed values must be derived
from the curated data, labeled with their scope and reviewed for privacy.
Touch users can tap constellation nodes or use the item selectors while
swiping to scroll. The timeline's native month-range selectors replace its
drag brush on coarse-pointer devices; scatterplot numeric bounds and record
selectors remain alternatives to precise gestures. Visualizations keep their
original scales and provide scrollable tables. Selecting an item from a nearby
menu brings its mark into view horizontally when it is in the current chart view,
without scrolling the page.

### 01 / Two Worlds

- **Implemented:** A Paper introduction layers an oversized kinetic headline
  with two interlocking, illustrative Orange/Lime SVG forms. The shapes do not
  encode data. An Ink ledger retains the separate recorded match and Steam
  process-session counts, dates and Steam caveats.
- **Interaction and motion:** The forms respond to pointer movement and
  scrolling; touch and reduced-motion readers receive the same information
  without relying on pointer interaction. Chapter and skip links remain.

### 02 / Time Investment

- **Implemented:** An Ink, full-width timeline keeps platform, metric and
  month selectors beside the chart. Its expandable period and zoom controls
  include the D3 month-range brush and immediate period summary.
- **Evidence:** Riot match and Steam process records remain separate, with
  coverage, start-month attribution, incomplete and long-session counts,
  overlap and active-playtime caveats. Their totals are not equivalent.
- **Interaction and motion:** Native range and zoom controls, month selection,
  the Steam duration distribution and a full data table remain available.
  The chart fades between accurate states; it remains in normal scroll flow
  so the controls and chart stay together. Reduced motion uses immediate updates.

### 03 / Mastery vs. Variety

- **Implemented:** Warm Paper with two separately scaled, selectable D3 force
  constellations: champion appearances and observed Steam games. Circle area
  encodes within-dataset counts and each chart includes a size key.
- **Evidence:** Keep period-filtered counts/shares, the random champion
  assignment caveat and incomplete Steam library
  limitation. Do not claim cross-platform preference or diversity.
- **Interaction and motion:** Clustered, ranked and circular arrangements
  transition without resizing the marks. Dragged nodes return to their
  positions. Node selection, keyboard navigation, selectors and full tables
  remain available; each constellation has its own shared layout selector.
  A compact selection readout stays with the chart on smaller screens.

### 04 / The Gaming Rhythm

- **Implemented:** A Lavender typographic interlude leads to an interactive
  24-hour clock. Seven concentric rings represent weekdays, hourly sectors
  run clockwise and color intensity encodes starts; arc area does not encode count.
- **Evidence:** Counts describe recorded starts, not playtime. Display both
  in Europe/Berlin and explain potentially incomplete coverage; do not
  overlay or compare their clock patterns as equivalent.
- **Interaction and motion:** Platforms, hours and weekdays are selectable on
  the clock itself; segments reveal matching dated records. Native selectors,
  keyboard navigation and the complete table remain available. The heading
  uses a reduced-motion-aware reveal; zero cells remain visible and the clock
  scrolls within bounded space on small screens, with a compact selection readout.

### 05 / The Competitive Mind

- **Implemented:** An Ink analytical stage with an expansive scatterplot,
  switchable axes for duration, KDA and kill/death/assist counts, and outcome
  shapes. Zero-death matches occupy a separate lane when KDA is displayed.
- **Evidence:** Retain queue, champion and role filters, sample sizes,
  duration, KDA formula, outcomes and undefined zero-death ratios. Do not
  imply causation or automatically combine modes and queues.
- **Interaction and motion:** Select marks, brush a region, zoom and inspect
  matching records. Numeric bounds, keyboard traversal, record selector,
  details and the full filtered table remain available. A compact chart-tools
  panel keeps filters and metrics near the plot without pushing it away, and
  a plot-side readout follows the current selection. Axis changes show final
  positions immediately without interpolating fabricated values.

### 06 / The Price of Play

- **Implemented:** A warm Paper composition with an oversized currency-scoped
  spending total and a two-track monthly purchase timeline.
- **Evidence:** Retain spending and frequency by month, currency and type;
  distinguish missing records from proof of no purchases. Do not convert or
  combine currencies, invent game-level joins or calculate cost-per-hour.
- **Interaction and motion:** Switch spending and transaction counts between
  tracks, filter by currency and type, select a month or narrow the timeline
  to a year. Headline totals and the table retain the full filtered period.
  Month details show recorded groups; a single-transaction group exposes its
  amount, while multi-transaction groups expose only their combined total.
  Chart marks update immediately; metric text uses a short masked reveal without
  inventing intermediate amounts. Horizontal scrolling and native controls provide
  alternatives on smaller screens. Filters and selected-month feedback sit
  beside the chart rather than above the large spending headline.

### 07 / Two Sides, One Player

- **Implemented:** A final Ink exhibition wall with a **Gaming Fingerprint**
  and a full-period conclusion connecting month, mode, lineup, rhythm and
  spending observations without implying unsupported causal relationships.
- **Data mapping:** Two separately labeled glyphs: for each dataset,
  use segments for the top five observed champions or games plus an `Other`
  segment, with each angle proportional to its own record share. Display the
  actual counts, denominators, observation dates and legend; show an empty
  state instead of manufacturing segments. The glyphs describe different
  record types and must not imply a cross-platform ranking or comparison.
  Repeated ridges echo the segment angles; the smoothed outer contour follows
  segment share and is illustrative, not a precision scale. Contrasting colors,
  radial separators and matching legend numbers distinguish the segments;
  numbers on the glyph are omitted when a segment is too narrow to label.
- **Interaction and motion:** Keyboard, touch and pointer selection of
  segments or their value labels reveals the underlying counts and shares.
  Hovering or focusing either highlights its matching counterpart.
  On wide screens each legend and detail panel sits next to its glyph.
  The static geometry remains accurate, with a kinetic heading and
  reduced-motion fallback.
  Preserve the limitations on random champion assignment, Steam process
  duration, incomplete library and non-comparable periods.

## Shared building blocks and implementation sequence

Six full-width decorative color-and-type interludes connect the chapter
environments. They vary between fold, orbit and slash forms, with a brief
optional pin before Chapter 5. Their animated backgrounds stay separate from
chapter content so text contrast and visualization encodings remain intact.

Potential reusable pieces: an exhibition shell and chapter navigation;
contrast-aware color and typography tokens; responsive full-bleed chart frame
with scroll cues; accessible selection/detail and table patterns; a labeled
legend; decorative organic artwork separated from data marks; and a
deterministic fingerprint renderer. Keep Svelte in charge of state and DOM and
D3 in charge of geometry. See [motion-design.md](motion-design.md) for
GSAP lifecycle utilities.

Preserve working behavior at each step; validate actual data encodings,
responsive layouts, contrast, keyboard/touch use, reduced motion and static
deployment before claiming completion.
