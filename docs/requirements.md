# Requirements

## Purpose and status

**TWO SIDES OF PLAY — One player. Two worlds.** is a proposed interactive
story about personal League of Legends and Steam activity. Its research question
is: how does gaming behavior differ between specializing in one game and
exploring a platform? The answer must be evidence-led; the question does not
establish that either behavior occurred.

The current application has a prepared data layer, shared design foundations,
and a responsive layout. Chapter 1 introduces the data; Chapter 2 provides
separate interactive timelines, and Chapter 3 explores observed frequencies.
Chapter 4 presents a radial weekday/hour clock for each platform. Chapter 5 explores recorded
match metrics and outcomes with selectable axes, brushing and zooming. Chapter 6 presents monthly Steam spending and
transaction counts on an interactive two-track timeline. Chapter 7 summarizes the evidence and its limits through an interactive gaming fingerprint.
Deployment verification remains for a later phase.
The shared design-system foundations and all seven chapter redesigns are implemented.
Connected activity chapters share platform, category and platform-specific
start-month state, with visible context and a reset. Purchase aggregates and
full-period summaries remain independent of interactive selections.

## Data and interpretation

- Use the curated typed dataset derived from the available real exports. Retain
  original gaming files unchanged under `data/raw/`.
- Restrict starts and purchases centrally to 2025-11-20 through 2026-11-20
  inclusive in Europe/Berlin; attribute whole durations to start dates.
- Show observation periods, data grain and missing data. No fabricated values,
  silent substitutions, invented causes or claims of complete history.
- Treat Steam process duration as observed process duration, **not** confirmed
  active playtime. Identify incomplete sessions and flag long processes.
- Compare absolute activity only where periods and metric definitions are
  compatible. Steam process and Riot match measures do not establish
  comparable playtime totals.
- Keep Riot match modes and queues distinguishable. Exclude ranked, mastery,
  Replay and library aggregates that cannot be restricted to the period.
- Keep purchase currencies separate. Do not infer game-level purchase joins or
  cost-per-hour from the present data.
- Publish no credentials, personal identifiers, other players' raw records,
  payment methods or sensitive raw account data. Review even curated behavior
  data for re-identification risk before publication.

## Planned experience

- An original digital exhibition with seven distinct chapter compositions,
  expressive editorial typography, organic graphics and meaningful motion.
  Follow [storytelling.md](storytelling.md) and adapt unsupported sections.
- Meaningful, accessible interaction: relevant filters and selections, visible
  states, explanatory labels and data alternatives to hover-only tooltips.
- Responsive layouts, keyboard operation, readable contrast and reduced-motion
  support. Do not rely on color or animation alone to communicate meaning.
- Use Space Grotesk headlines, DM Sans body text and IBM Plex Mono numerical
  information, with accessible platform colors and reusable visualization
  components; see [design.md](design.md).
- Derive the Gaming Fingerprint from real, separately labeled records
  and explain its encoding and limitations.

## Technical and deployment requirements

- Continue with SvelteKit, Svelte 5, TypeScript, D3.js, native CSS and static
  JSON/CSV. Svelte owns rendering and state; D3 supplies scales, layouts and
  data transformations.
- Use GSAP for presentation and motion with browser-only initialization,
  cleanup, reduced-motion support and prerender-safe fallbacks. Consider
  Three.js or Lenis only for a specific feature requiring it.
- No backend, unnecessary dependency or runtime API request. Curated data must
  work in a static GitLab Pages deployment, including a project subpath.
- Preserve the existing Git and deployment configuration and raw gaming data.
- Follow the phased workflow in [tasks.md](tasks.md). Do not implement later
  phases without the requested approval.
