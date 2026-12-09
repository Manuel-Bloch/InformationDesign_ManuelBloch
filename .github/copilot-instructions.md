# Beyond the Score

This repository is an interactive table tennis year-review single-page application (SPA). Follow these instructions when working in this project.

## Technology and implementation

- Use Svelte 5 and TypeScript. Prefer Svelte 5 runes and explicit TypeScript types.
- Use D3.js for data visualization where appropriate, native CSS for styling, and existing project conventions.
- Reuse and extend existing styles before adding new ones. Do not introduce a CSS framework, component library, or other dependency unless explicitly requested.
- Implement only features explicitly requested by the user. Do not add speculative functionality, polish, or scope.
- Keep changes focused, preserve existing scraper code and datasets, and do not replace or restructure files unrelated to the request.

## Data integrity

- Use the real CSV datasets in the repository as the source of truth. Inspect their headers and values before relying on fields or relationships.
- Never fabricate, sample, or infer records, statistics, labels, or conclusions. Derive displayed values from the actual source data.
- Handle missing or invalid values explicitly and consistently; do not silently substitute invented values.
- Keep source CSVs intact unless a user explicitly requests changes to them.
- Preserve raw CSVs under `data/source/` outside the public static directory. The frontend and GitLab Pages build must use only the curated, pseudonymized files in `static/data/processed/`; never publish raw source CSVs.

## Styling and interaction

- Use native CSS and the styles already present in the project.
- Keep interactive controls usable with keyboard and assistive technology; provide appropriate labels and meaningful chart descriptions.
- Respect responsive layouts and reduced-motion preferences when implementing interaction or animation.
- Avoid unnecessary abstraction and duplicated styling.

## Static hosting

- Target GitLab Pages. Keep the application compatible with static generation and ensure the production build can be served from a project subpath, not only from the domain root.
- Use SvelteKit-aware links and asset paths so the configured base path is respected. Do not hard-code root-relative URLs for app assets or routes.
- Keep deployment output and any GitLab Pages artifact configuration aligned. Do not add or modify deployment workflows unless the user asks.

## Validation

- Run the existing `npm run check` and `npm run build` commands after relevant changes.
- Add or update tests only for behavior explicitly requested or directly affected by the change.
- Report validation results and call out any requirement that cannot be met with the available source data.
