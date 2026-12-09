# Beyond the Score — Architecture

## Architectural goals

- Build a component-based SvelteKit SPA for the personal table tennis year review.
- Keep data loading, calculations, visualizations, and narrative presentation separate.
- Use only the supplied static datasets; do not require a backend, API service, or database.
- Support static generation and deployment to GitLab Pages, including a project subpath.

## Technology

- SvelteKit with Svelte 5 and TypeScript
- D3.js for data visualization and CSV parsing where appropriate
- Native CSS, with shared global design tokens
- SvelteKit static adapter

## Application structure

```text
data/
  source/        Preserved original CSV files; not published
src/
  lib/
    components/
      sections/   Independent storytelling sections
      ui/         Reusable interface elements
    data/         CSV loading, parsing, types, validation, and statistics
  routes/
    +page.svelte  Story composition and shared page-level interaction state
  styles/
    tokens.css    Global design tokens
    global.css    Global resets and base styles
static/
  data/
    processed/    Curated frontend CSV exports
  fonts/          Static font assets
```

Keep route files focused on composing the page and coordinating shared state. Place reusable presentation elements in `src/lib/components/ui/` and narrative sections in `src/lib/components/sections/`. Sections should be independently understandable and receive the data they need through typed props rather than loading CSV files themselves.

## Data flow

```text
data/source/*.csv (preserved raw inputs)
        ↓
documented date filtering, joins, and pseudonymization
        ↓
static/data/processed/*.csv
        ↓
central data loader and parser in src/lib/data/
        ↓
validated, typed records
        ↓
reusable statistics functions
        ↓
page-level data and state
        ↓
independent storytelling sections and visualizations
```

- Load each required dataset through one centralized data access layer. Sections must not make duplicate or ad hoc CSV requests.
- The data layer owns fetching, CSV parsing, field normalization, date handling, validation, and explicit handling of missing or invalid values.
- Keep types for source records and any normalized application data close to the data layer.
- Implement statistics as reusable, pure TypeScript functions: no DOM access, network requests, or hidden mutable state. Reuse these functions instead of recalculating metrics in components.
- Derive filters and selected-event details from the already loaded records. Keep page-level state for interactions shared across sections; keep isolated presentation state within the section that owns it.
- Use D3 for scales, axes, and visualization-specific calculations as needed. Svelte owns component structure, state, and accessible text; avoid having Svelte and D3 both mutate the same rendered elements.
- Treat the CSV files as the source of truth. Do not invent records or values, and do not infer relationships that have not been verified.

## Styling architecture

- Define shared CSS custom properties in `src/styles/tokens.css` for color, typography, spacing, sizing, borders, layering, chart colors, and motion.
- Import global styles and tokens once from the root application layout.
- Use tokens throughout component styles; keep only genuinely component-specific rules local to that component.
- Prefer extending existing styles and tokens over adding duplicate values or one-off global selectors.
- Ensure tokens support responsive layouts, readable contrast, focus states, and reduced-motion preferences.

## Static data and deployment

- Preserve the original source CSVs under `data/source/`, outside the public static directory. The frontend should load the curated, documented files from `static/data/processed/` rather than independently re-filtering or joining raw inputs.
- Only curated processed files should be published as static assets. Do not copy raw source files into the static build.
- `vite.config.ts` derives SvelteKit's base path from `CI_PAGES_URL` in GitLab Pages builds. Set `BASE_PATH` to override it; when neither variable is set, local development and root deployments use an empty base path.
- Build CSV request URLs from SvelteKit's `$app/paths` `base` value, and use base-aware links and assets so the application works from a GitLab Pages project path as well as a root path.
- Build the application with the SvelteKit static adapter. Configure the GitLab Pages artifact path to match the adapter output.
- Do not add runtime server endpoints, backend services, databases, or deployment workflows unless explicitly requested.
