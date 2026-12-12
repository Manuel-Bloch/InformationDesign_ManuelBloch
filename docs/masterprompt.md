# Project Redesign – TWO SIDES OF PLAY

This is the original project brief. For creative direction, visual design,
interaction design and motion, [masterprompt2.md](masterprompt2.md) is
authoritative; the original phase instructions below are historical.

## 1. Project Reset

Completely redesign the existing project to fit the university assignment **"Visualize Your Online Life"**.

The previous table tennis concept is obsolete.

- Remove all table tennis datasets, components, visualizations, assets and references.
- Remove obsolete documentation and replace it with documentation for the new concept.
- Preserve the existing SvelteKit infrastructure, Git configuration and deployment configuration.
- Preserve all newly collected Steam and League of Legends datasets.
- Never delete API credentials or modify the original gaming datasets.

## 2. New Concept

**Project name:** TWO SIDES OF PLAY

**Subtitle:** One player. Two worlds.

Create an interactive data storytelling experience that explores my personal gaming behavior across League of Legends and Steam.

The central research question is:

How does my gaming behavior differ between specializing in a single game and exploring an entire gaming platform?

The experience should reveal patterns, habits, preferences, performance, time investment and digital consumption.

The narrative must be driven by actual findings rather than predetermined assumptions.

## 3. Data Analysis

Before implementing visualizations, inspect all available Steam and League of Legends datasets.

Identify:

- Available attributes and data types
- Date ranges
- Missing values
- Interesting patterns and correlations
- Comparable metrics across both platforms
- Data quality issues
- Potential storytelling opportunities

Use only real data. Never invent statistics.

Steam process durations must not automatically be interpreted as active playtime. Identify incomplete sessions and unusually long process durations.

Only compare absolute activity metrics across platforms when their observation periods are compatible.

Create a centralized, typed data layer that prepares the datasets for visualization.

## 4. Storytelling Structure

Build a vertically scrolling, interactive single-page experience.

### Chapter 01 – Two Worlds

Introduce the two gaming environments through a visually striking hero section.

Present meaningful headline statistics derived from the available datasets.

### Chapter 02 – Time Investment

Explore how much time I invest in gaming and how my activity changes over time.

Potential visualizations:

- Interactive timeline
- Monthly activity comparison
- Session duration distribution
- Cumulative gaming activity

### Chapter 03 – Mastery vs. Variety

Explore specialization in League of Legends compared to variety on Steam.

Potential visualizations:

- Circle packing
- Champion and game rankings
- Concentration of gaming activity
- Interactive distribution charts

### Chapter 04 – The Gaming Rhythm

Explore when I play and how gaming fits into my daily life.

Potential visualizations:

- Calendar heatmap
- Weekday and hour heatmap
- Circular 24-hour activity visualization
- Session start and duration patterns

### Chapter 05 – The Competitive Mind

Explore my League of Legends performance.

Potential visualizations:

- Win rate by champion
- Performance over time
- KDA distribution
- Match duration and performance correlations
- Role and champion preferences

### Chapter 06 – The Price of Play

Explore my Steam purchasing behavior.

Potential visualizations:

- Cumulative spending
- Purchase frequency
- Spending distribution
- Relationship between purchases and recorded game usage

Only calculate cost-per-hour metrics if the available playtime data supports meaningful conclusions.

### Chapter 07 – Two Sides, One Player

Conclude the experience with a personalized summary of the most interesting findings.

The final section should answer the central research question using evidence from the datasets.

Adapt, remove or replace chapters if the actual data does not support them.

## 5. Visual Design Direction

Create a completely new visual identity.

The design should combine:

- Editorial typography
- Digital exhibition and experimental graphic design
- Experimental information design
- Spotify Wrapped-inspired storytelling
- Minimalist, immersive interfaces
- Strong visual hierarchy

Avoid generic dashboard layouts, excessive cards, unnecessary gradients and conventional gaming UI clichés.

Use large typography, generous whitespace, asymmetrical compositions and full-width visualizations.

### Color Palette

- Warm Paper: #EDE9DF
- Ink: #191816
- Burnt Orange: #F45632
- Acid Lime: #C5ED70
- Soft Lavender: #B6ACED

Use Burnt Orange for League of Legends and Acid Lime for Steam, with
accessible contrast variants where necessary. Alternate light and dark environments.

### Typography

Use Space Grotesk for headlines, DM Sans for body text and IBM Plex Mono for
numerical information.

- Oversized editorial headlines
- Bold numerical statistics
- Clear, readable body text
- Small uppercase chapter labels
- Consistent typographic hierarchy

### Layout

- Mobile-first and fully responsive
- Full-screen introductory section
- Vertical scrollytelling
- Sticky visualization sections where appropriate
- Alternating editorial and data-focused layouts
- Minimal chapter navigation
- Consistent spacing system

## 6. Interactions

Make the visualizations genuinely interactive.

Include meaningful interactions where appropriate:

- Hover tooltips
- Platform filters
- Date range filters
- Interactive legends
- Champion and game selection
- Highlighting related data points
- Scroll-triggered transitions
- Animated chart entrances

Interactions must support exploration and understanding rather than serve purely decorative purposes.

Respect reduced-motion preferences.

## 7. Technical Requirements

Continue using the existing technology stack:

- SvelteKit
- Svelte 5
- TypeScript
- D3.js
- Native CSS
- Static JSON and CSV datasets
- GitLab Pages

Use Svelte for rendering and state management, and D3.js for scales, layouts and data transformations.

Create reusable visualization components.

Centralize design tokens, typography, global styles and animations.

Plan GSAP for presentation and motion. Introduce Three.js or Lenis only when
required by a specific feature; do not introduce backend services or runtime API requests.

Never expose API keys, personal identifiers, credentials or sensitive raw account data in the published application.

Ensure compatibility with static deployment.

## 8. Documentation

Update or recreate the following documentation:

- README.md
- requirements.md
- architecture.md
- storytelling.md
- design.md
- data-schema.md
- tasks.md
- copilot-instructions.md

All documentation must reflect the new project.

## 9. Implementation Workflow

Implement the redesign in small, independent phases:

1. Inspect the existing project and new datasets.
2. Remove obsolete table tennis content.
3. Analyze and prepare the gaming datasets.
4. Update the project documentation.
5. Establish the new design system.
6. Build the application layout.
7. Implement the storytelling chapters individually.
8. Add interactive D3 visualizations.
9. Refine responsiveness and accessibility.
10. Verify static deployment compatibility.

Do not attempt to implement the entire application in a single operation.

These original phase instructions are historical. See [tasks.md](tasks.md)
for current status and [masterprompt2.md](masterprompt2.md) for the current
creative direction and workflow.