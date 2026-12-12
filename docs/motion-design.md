# Motion design

The reusable GSAP foundation for [masterprompt2.md](masterprompt2.md) is
implemented in `src/lib/motion/index.ts`. Chapter 1 uses kinetic text and a
scroll-linked, pointer-responsive decorative SVG. Chapter 2 keeps its timeline
in normal flow and fades between chart states. Chapter 3 transitions
between constellation arrangements. Chapter 4 reveals its headline with the
shared kinetic-text action while clock counts change immediately. Chapter 5
shows accurate point positions immediately when axes change. Chapter 6 masks
the final metric text while timeline marks update immediately, without interpolating amounts. Chapter 7 uses a
kinetic heading and static, selectable fingerprint geometry. Three.js or Lenis requires a concrete feature that cannot be served
simply and neither is installed.

Six decorative interludes connect the seven chapters. ScrollTrigger scrubs
their background colors, clipped color blocks, oversized chapter typography
and a parallax graphic; fold, orbit and slash variants change their silhouette.
The interludes are hidden from assistive technology and contain no controls or
data marks. The fourth-to-fifth transition may briefly pin its decorative
interlude on a suitable desktop viewport.
Actual chapter backgrounds and text colors do not interpolate, preserving
readable contrast. Reduced motion and unavailable JavaScript leave a static
two-color composition in normal flow. On viewports below 64rem or devices
without a fine hovering pointer, the split-text, decorative scroll and
interlude effects also use their static alternatives; pinned sections remain
in normal flow. Grain is disabled on smaller or coarse-pointer devices.

## Principles

- Motion communicates narrative sequence, state, relationships or navigation;
  it never changes the meaning of a quantitative mark.
- Avoid simultaneous effects and repeated fade-ins. Keep content visible and
  usable before scripts load and if animation initialization fails.
- Svelte owns state and DOM; D3 computes the final data geometry. Animate
  presentation around that geometry or between explicitly labeled faithful
  views, not synthetic data, numeric values or intermediate misleading shapes.
- Pointer effects are decorative enhancements, never the only way to reveal
  information. Keyboard, touch, selectors and table alternatives remain.
- Selected controls retain a visible pressed state; detail panels briefly draw a
  decorative accent when their selection changes. Values and marks remain
  accurate immediately. Navigation labels and button presses provide subtle
  feedback without replacing focus indicators or accessible names.

## Motion by chapter

| Chapter | Narrative motion | Reduced-motion / small-screen alternative |
|---|---|---|
| 01 (implemented) | Masked headline and subtitle reveals, pointer response and scroll-linked movement in decorative organic forms. | Static headline and forms with reduced motion; no pointer dependency on touch. |
| 02 (implemented) | A full-width timeline stays in normal flow with controls near the chart; chart states fade on metric and zoom changes. | Immediate chart changes and normal flow with reduced motion. |
| 03 (implemented) | Transition node positions between clustered, ranked and circular layouts without changing their areas; released nodes return to their layout. | Immediate view change with the same labels and selection. |
| 04 (implemented) | Kinetic heading reveal and selection emphasis on the radial clock; data intensities update without interpolating counts. | Static heading and immediate selection, native controls and table. |
| 05 (implemented) | Kinetic heading; metric changes show the final point positions immediately. | Immediate point positions and selection; no moving data points. |
| 06 (implemented) | Kinetic heading and a brief mask reveal of final spending totals; timeline marks update immediately. | Immediate values and static chart with scroll and month selector. |
| 07 (implemented) | Kinetic heading and selection emphasis on separately labeled, static data-derived fingerprint glyphs. | Static heading and immediate selection; identical data geometry. |

Chapter transitions can use color-block wipes or masked typography where they
improve wayfinding, without obstructing reading, focus or interaction. Parallax
must remain subtle, optional and nonessential. Avoid pinning when viewport
height, zoom, touch, reduced motion or content length would compromise access.

## Reusable utilities

Import Svelte actions from `src/lib/motion/index.ts` and attach them only to
elements that benefit from motion:

| Export | Purpose and constraints |
|---|---|
| `kineticText` | Split static plain text into masked words or characters on large fine-pointer viewports, retaining its accessible label. Elsewhere the original text stays visible. Do not use on nested markup, interactive children or text Svelte updates dynamically. |
| `maskedReveal` | Reveal a non-interactive element with a clip mask. |
| `scrollLinked` | Apply optional `x`, `y`, `rotation` or `scale` transforms while scrolling on large fine-pointer viewports. Use for decorative layers, not data marks or essential controls. |
| `chapterTransition` | Scrub the decorative interlude's color, clipped block, title and parallax mark with a single scoped ScrollTrigger on large fine-pointer viewports. Elsewhere the static interlude remains visible. |
| `magneticButton` | Move a child marked `data-magnetic-label` slightly toward a mouse pointer without moving the button's hit area. A large viewport, fine hover pointer and no reduced-motion preference are required; keyboard and touch use the unchanged native control. |
| `morphShape` | Morph a decorative SVG path to a supplied path with optional duration and repeat; the original path is restored on cleanup. Never morph quantitative data into misleading geometry. |
| `pinSection` | Pin a section only on large, tall fine-pointer viewports when the content fits within 80% of viewport height. Resize and content-size changes re-evaluate the pin; other contexts use normal document flow. |
| `createFlipTransition` | Create after mount, call `run(() => { /* update Svelte state */ })` for a layout change, and call `destroy()` on unmount. It captures direct children before the update and waits for Svelte to render before animating. Updates still happen immediately if motion is reduced or GSAP has not loaded. |

The actions accept optional start/end and timing settings appropriate to each
effect. Svelte actions automatically clean up on unmount and reinitialize on
option changes. GSAP and ScrollTrigger, SplitText, MorphSVG and Flip are loaded
and registered in the browser only when an eligible action or controller needs
them; no loading is required for initially reduced-motion users. A preference
change reverts active effects and restores static content. Errors are reported
to the console rather than blocking the static story.

The actions use scoped GSAP contexts and remove listeners and observers.
Scroll-based actions coalesce refreshes after fonts load into one animation
frame; `magneticButton` does not create scroll triggers or request a refresh.
`pinSection` also observes size
changes where supported. When dynamic content changes outside those utilities,
callers must arrange an appropriate ScrollTrigger refresh. Never hide content
in CSS before JavaScript initializes; the prerendered and no-JavaScript
experience remains readable. Split text uses an accessible label, while its
visual fragments are hidden from assistive technology. Avoid pinning content
whose focus or reading order could be obstructed.

## Future validation

When permitted, inspect representative mobile and desktop devices, preference
changes, keyboard and touch behavior, cleanup after navigation and static
subpath deployment. Confirm that animations do not obscure controls or distort
data.
