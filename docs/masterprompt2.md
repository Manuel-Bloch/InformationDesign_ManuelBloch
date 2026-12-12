# Creative Direction – TWO SIDES OF PLAY

## Objective

Transform the existing application into an immersive, award-inspired creative coding and interactive data storytelling experience.

The current design feels too cold, static and dashboard-like.

The new experience should feel like a digital exhibition, combining experimental graphic design, creative development, expressive typography, generative art and interactive data visualization.

Preserve all existing datasets, calculations and working functionality.

## Creative References

Use the following websites as inspiration for creative ambition, interaction design, motion and visual storytelling:

- https://tympanus.net/codrops/2026/08/20/run-rob-run-building-a-music-reactive-goo-with-three-js-and-webgpu/
- https://tympanus.net/codrops/2025/05/14/from-splittext-to-morphsvg-5-creative-demos-using-free-gsap-plugins/
- https://www.raviklaassens.com/

Do not directly copy their layouts or assets. Develop an original visual identity.

## Art Direction

Move away from conventional dashboard aesthetics.

Avoid:

- Repetitive card layouts
- Generic dark gaming interfaces
- Excessive rounded containers
- Uniform chapter layouts
- Conventional KPI cards
- Generic gradients
- Repetitive fade-in animations

Instead use:

- Experimental editorial layouts
- Oversized expressive typography
- Asymmetrical compositions
- Organic shapes
- Generative graphics
- Full-bleed visualizations
- Strong color blocking
- Layered compositions
- Subtle grain textures
- Intentional whitespace
- Alternating light and dark environments
- Unexpected but meaningful transitions

Every chapter should have its own visual composition while remaining part of a coherent visual identity.

## Color System

- Warm Paper: #EDE9DF
- Ink: #191816
- Burnt Orange: #F45632
- Acid Lime: #C5ED70
- Soft Lavender: #B6ACED

Use Burnt Orange for League of Legends and Acid Lime for Steam, with accessible contrast variants where necessary.

Alternate background colors throughout the experience.

## Typography

Use expressive display typography combined with functional interface typography.

Preferred fonts:

- Space Grotesk for display typography
- DM Sans for body text
- IBM Plex Mono for numerical information

Use fluid typography, oversized headlines, tight letter spacing and strong editorial hierarchy.

## Motion Design

Introduce GSAP as the primary animation library.

Use appropriate GSAP plugins such as ScrollTrigger, SplitText, MorphSVG and Flip.

Implement:

- Kinetic typography
- Scroll-linked animations
- Masked text reveals
- SVG path animations
- Shape morphing
- Staggered data transitions
- Animated chapter transitions
- Parallax layering
- Responsive cursor interactions
- Pinned storytelling sequences

Avoid animating everything simultaneously.

Motion should communicate hierarchy, relationships and narrative progression.

## Data as Visual Art

Treat the datasets as creative material.

Explore:

- Organic data-driven shapes
- Interactive particle systems
- Radial data visualizations
- Animated force-directed layouts
- Data-driven generative patterns
- Morphing between different visualization layouts
- Interactive game and champion constellations

Data points must remain accurate and interpretable.

Decorative effects must not distort quantitative information.

## Hero Experience

Create a memorable full-screen introduction.

Combine oversized typography with a distinctive interactive organic visual representing the two gaming worlds.

The visual should respond to pointer movement and scrolling.

Explore SVG, Canvas or Three.js depending on implementation complexity.

Avoid conventional hero cards and KPI grids.

## Chapter Design

Reimagine the composition of every existing chapter.

Use different storytelling techniques:

- Pinned visualizations
- Horizontal exploration
- Interactive data sculptures
- Animated timelines
- Full-screen data compositions
- Typographic interludes
- Progressive disclosure
- Direct manipulation of data points

Every visualization must offer meaningful exploration beyond hover tooltips.

## Final Experience

Create a unique Gaming Fingerprint derived from actual gaming data.

Use available metrics to generate a personalized visual composition representing my digital gaming identity.

Explain how the visual properties relate to the underlying data.

## Technical Requirements

Preserve SvelteKit, Svelte 5, TypeScript, D3.js and static GitLab Pages deployment.

Use GSAP for presentation and motion.

Keep Svelte responsible for application state and D3 responsible for data-driven geometry.

Introduce Three.js or Lenis only when required by a specific feature.

Ensure browser-only initialization of animation libraries, proper lifecycle cleanup and compatibility with prerendering.

Support mobile devices, keyboard navigation and reduced-motion preferences.

Provide lightweight fallbacks for expensive visual effects.

## Workflow

Do not redesign the entire application in one operation.

First inspect the current application and existing styles.

Create a detailed redesign plan for each chapter.

Update design.md and create motion-design.md.

Identify reusable creative components and animation utilities.

Do not modify existing application components yet.

Do not run automated tests or start the development server.

Wait for further instructions.