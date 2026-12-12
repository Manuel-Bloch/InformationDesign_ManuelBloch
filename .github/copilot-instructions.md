# TWO SIDES OF PLAY

This project is a SvelteKit gaming data story about League of Legends and
Steam. All seven chapters are implemented. Follow the user's requested phase
and do not describe planned features as implemented.
`docs/masterprompt2.md` is authoritative for creative direction, visuals,
interaction and motion; the chapter plan is in `docs/design.md` and the
motion plan is in `docs/motion-design.md`. Shared design foundations and the
All seven chapter redesigns are implemented.

## Implementation

- Use Svelte 5, TypeScript, D3.js for scales/layouts/transformations, native
  CSS and static data. Svelte owns rendering and state.
- Keep changes focused, reuse existing patterns and avoid unnecessary
  dependencies, backends and runtime API requests.
- The design system uses Space Grotesk headlines, DM Sans body text, IBM Plex
  Mono numbers and accessible Orange/League and Lime/Steam accents. Use the
  reusable GSAP utilities for motion with browser-only setup, cleanup and reduced-motion fallbacks;
  add Three.js or Lenis only for a specific justified feature.
- Follow the design, narrative and phased workflow documented in `docs/`.
- Keep GitLab Pages and project-subpath deployment in mind; use
  SvelteKit-aware links and asset paths.

## Data integrity and privacy

- Preserve original gaming exports under ignored `data/raw/`. Do not modify
  credentials, expose `.env`, or publish raw account records, personal
  identifiers, other players' records or payment methods.
- Use the typed data layer in `src/lib/data/`; inspect source coverage and
  schemas before deriving claims. Never fabricate or silently fill gaps.
- Steam process duration is not confirmed active playtime. Surface incomplete
  and long sessions. The user confirmed Europe/Berlin for its naive timestamps.
- Restrict prepared records to 2025-11-20 through 2026-11-20 inclusive in
  Europe/Berlin; exclude lifetime and incompatible-period aggregates.
- Compare absolute metrics only for compatible periods and definitions. Keep
  Riot modes, ranked snapshots and mastery scope distinct; never merge
  currencies or invent purchase-to-game joins or cost-per-hour.
- Review curated behavioral data for privacy and re-identification risk before
  publishing, even though technical personal identifiers were removed.

## Interaction and validation

- Design for keyboard, touch, accessible labels, responsive layouts and
  reduced motion; provide alternatives to hover- or color-only information.
- For the current chapter-transition task, do not start a development server or
  run automated tests. Respect subsequent user direction about verification;
  report any checks actually performed.
