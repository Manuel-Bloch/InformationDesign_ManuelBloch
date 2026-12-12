import { tick } from 'svelte';
import type { Action } from 'svelte/action';

type MotionApi = {
	gsap: typeof import('gsap').gsap;
	ScrollTrigger: typeof import('gsap/ScrollTrigger').ScrollTrigger;
	SplitText: typeof import('gsap/SplitText').SplitText;
	Flip: typeof import('gsap/Flip').Flip;
	MorphSVGPlugin: typeof import('gsap/MorphSVGPlugin').MorphSVGPlugin;
};

let motionPromise: Promise<MotionApi> | undefined;
let refreshFrame = 0;

function scheduleRefresh(api: MotionApi) {
	if (refreshFrame) return;
	refreshFrame = requestAnimationFrame(() => {
		refreshFrame = 0;
		api.ScrollTrigger.refresh();
	});
}

function loadMotion(): Promise<MotionApi> {
	if (typeof window === 'undefined') {
		return Promise.reject(new Error('Motion can only be initialized in the browser.'));
	}

	if (!motionPromise) {
		motionPromise = Promise.all([
			import('gsap'),
			import('gsap/ScrollTrigger'),
			import('gsap/SplitText'),
			import('gsap/Flip'),
			import('gsap/MorphSVGPlugin')
		])
			.then(([core, scroll, split, flip, morph]) => {
				const api = {
					gsap: core.gsap,
					ScrollTrigger: scroll.ScrollTrigger,
					SplitText: split.SplitText,
					Flip: flip.Flip,
					MorphSVGPlugin: morph.MorphSVGPlugin
				};
				api.gsap.registerPlugin(api.ScrollTrigger, api.SplitText, api.Flip, api.MorphSVGPlugin);
				return api;
			})
			.catch((error: unknown) => {
				motionPromise = undefined;
				throw error;
			});
	}

	return motionPromise;
}

type MotionSetup<NodeType extends Element, Options> = (
	node: NodeType,
	options: Options,
	api: MotionApi
) => void | (() => void);

function motionAction<NodeType extends Element, Options>(
	node: NodeType,
	initialOptions: Options,
	setup: MotionSetup<NodeType, Options>,
	query = '(prefers-reduced-motion: no-preference)',
	waitForFonts = false
) {
	let destroyed = false;
	let generation = 0;
	let currentOptions = initialOptions;
	let media: ReturnType<MotionApi['gsap']['matchMedia']> | undefined;
	const preference = window.matchMedia(query);

	function update(options: Options) {
		currentOptions = options;
		const current = ++generation;
		media?.revert();
		media = undefined;
		if (!preference.matches) return;

		void loadMotion()
			.then(async (api) => {
				if (waitForFonts && document.fonts) await document.fonts.ready;
				if (destroyed || current !== generation) return;
				media = api.gsap.matchMedia();
				try {
					media.add(query, () => setup(node, options, api), node);
					if (document.fonts) {
						void document.fonts.ready
							.then(() => {
								if (!destroyed && current === generation && preference.matches) {
									scheduleRefresh(api);
								}
							})
							.catch((error: unknown) => console.error('Unable to refresh motion after fonts loaded:', error));
					}
				} catch (error) {
					media.revert();
					media = undefined;
					throw error;
				}
			})
			.catch((error: unknown) => {
				if (!destroyed && current === generation) {
					console.error('Unable to initialize motion:', error);
				}
			});
	}

	function onPreferenceChange() {
		update(currentOptions);
	}

	preference.addEventListener('change', onPreferenceChange);
	update(initialOptions);
	return {
		update,
		destroy() {
			destroyed = true;
			generation += 1;
			preference.removeEventListener('change', onPreferenceChange);
			media?.revert();
		}
	};
}

interface RevealOptions {
	start?: string;
	duration?: number;
}

interface TextOptions extends RevealOptions {
	unit?: 'words' | 'chars';
	stagger?: number;
}

const immersiveMotion = '(prefers-reduced-motion: no-preference) and (min-width: 64rem) and (hover: hover) and (pointer: fine)';

function playOnEnter(
	node: HTMLElement,
	timeline: gsap.core.Timeline,
	start: string,
	api: MotionApi
) {
	api.ScrollTrigger.create({
		trigger: node,
		start,
		once: true,
		onEnter: () => timeline.play()
	});
}

export const kineticText: Action<HTMLElement, TextOptions | undefined> = (node, options = {}) =>
	motionAction<HTMLElement, TextOptions | undefined>(node, options, (element, settings = {}, api) => {
		if (element.children.length > 0) {
			throw new Error('kineticText requires static, plain text without child elements.');
		}

		const unit = settings.unit ?? 'words';
		const split = api.SplitText.create(element, { type: unit, mask: unit, aria: 'auto' });
		try {
			const timeline = api.gsap.timeline({
				paused: true,
				onComplete: () => api.gsap.set(split.masks, { overflow: 'visible' })
			});
			timeline.from(unit === 'words' ? split.words : split.chars, {
				yPercent: 100,
				duration: settings.duration ?? 0.7,
				stagger: settings.stagger ?? 0.035,
				ease: 'power3.out',
				immediateRender: false
			});
			playOnEnter(element, timeline, settings.start ?? 'top 90%', api);
			return () => split.revert();
		} catch (error) {
			split.revert();
			throw error;
		}
	}, immersiveMotion, true);

export const maskedReveal: Action<HTMLElement, RevealOptions | undefined> = (node, options = {}) =>
	motionAction<HTMLElement, RevealOptions | undefined>(node, options, (element, settings = {}, api) => {
		if (element.matches('a, button, input, select, textarea, [tabindex]') ||
			element.querySelector('a, button, input, select, textarea, [tabindex]')) {
			throw new Error('maskedReveal must not contain interactive elements.');
		}
		const timeline = api.gsap.timeline({ paused: true });
		timeline.from(element, {
			clipPath: 'inset(0 100% 0 0)',
			duration: settings.duration ?? 0.8,
			ease: 'power3.out',
			immediateRender: false
		});
		playOnEnter(element, timeline, settings.start ?? 'top 90%', api);
	});

interface ScrollOptions {
	x?: number;
	y?: number;
	rotation?: number;
	scale?: number;
	start?: string;
	end?: string;
}

export const scrollLinked: Action<HTMLElement | SVGElement, ScrollOptions | undefined> = (
	node,
	options = {}
) =>
	motionAction<HTMLElement | SVGElement, ScrollOptions | undefined>(node, options, (element, settings = {}, api) => {
		const { start, end, ...transforms } = settings;
		api.gsap.to(element, {
			...transforms,
			ease: 'none',
			scrollTrigger: {
				trigger: element,
				start: start ?? 'top bottom',
				end: end ?? 'bottom top',
				scrub: true,
				invalidateOnRefresh: true
			}
		});
	}, immersiveMotion);

interface ChapterTransitionOptions {
	reverse?: boolean;
}

export const chapterTransition: Action<HTMLElement, ChapterTransitionOptions | undefined> = (
	node,
	options = {}
) =>
	motionAction<HTMLElement, ChapterTransitionOptions | undefined>(node, options, (element, settings = {}, api) => {
		const surface = element.querySelector<HTMLElement>('.chapter-transition__surface');
		const mask = element.querySelector<HTMLElement>('.chapter-transition__mask');
		const title = element.querySelector<HTMLElement>('.chapter-transition__title');
		const mark = element.querySelector<HTMLElement>('.chapter-transition__mark');
		if (!surface || !mask || !title || !mark) {
			throw new Error('Chapter transition is missing a decorative layer.');
		}
		const styles = getComputedStyle(element);
		const from = styles.getPropertyValue('--transition-from').trim();
		const to = styles.getPropertyValue('--transition-to').trim();
		if (!from || !to) throw new Error('Chapter transition requires two background colors.');

		const timeline = api.gsap.timeline({
			scrollTrigger: {
				trigger: element,
				start: 'top bottom',
				end: 'bottom top',
				scrub: true,
				invalidateOnRefresh: true
			}
		});
		timeline.fromTo(surface, { backgroundColor: from }, { backgroundColor: to, duration: 1, ease: 'none' }, 0)
			.fromTo(mask, { clipPath: 'inset(0 0 0% 0)' }, { clipPath: 'inset(0 0 100% 0)', duration: 1, ease: 'none' }, 0)
			.fromTo(title, { xPercent: settings.reverse ? 6 : -6, scale: 0.94 },
				{ xPercent: 0, scale: 1, duration: 1, ease: 'none' }, 0)
			.fromTo(mark, { yPercent: -18, rotation: settings.reverse ? -12 : 12 },
				{ yPercent: 18, rotation: settings.reverse ? 12 : -12, duration: 1, ease: 'none' }, 0);
	}, immersiveMotion);

export const magneticButton: Action<HTMLButtonElement> = (node) => {
	const label = node.querySelector<HTMLElement>('[data-magnetic-label]');
	if (!label) throw new Error('magneticButton requires a label element.');
	const preference = window.matchMedia(immersiveMotion);
	let destroyed = false;
	let generation = 0;
	let cleanup: (() => void) | undefined;

	function update() {
		const current = ++generation;
		cleanup?.();
		cleanup = undefined;
		if (!preference.matches) return;
		void loadMotion().then(({ gsap }) => {
			if (destroyed || current !== generation) return;
			const context = gsap.context(() => {
				const moveX = gsap.quickTo(label, 'x', { duration: 0.3, ease: 'power2.out' });
				const moveY = gsap.quickTo(label, 'y', { duration: 0.3, ease: 'power2.out' });
				function reset() {
					moveX(0);
					moveY(0);
				}
				function move(event: PointerEvent) {
					if (event.pointerType !== 'mouse' || node.disabled) return;
					const bounds = node.getBoundingClientRect();
					if (!bounds.width || !bounds.height) return;
					moveX(Math.max(-1, Math.min(1, (event.clientX - bounds.left) / bounds.width * 2 - 1)) * 5);
					moveY(Math.max(-1, Math.min(1, (event.clientY - bounds.top) / bounds.height * 2 - 1)) * 3);
				}
				node.addEventListener('pointermove', move);
				node.addEventListener('pointerleave', reset);
				node.addEventListener('pointercancel', reset);
				node.addEventListener('pointerdown', reset);
				return () => {
					node.removeEventListener('pointermove', move);
					node.removeEventListener('pointerleave', reset);
					node.removeEventListener('pointercancel', reset);
					node.removeEventListener('pointerdown', reset);
				};
			}, node);
			cleanup = () => context.revert();
		}).catch((error: unknown) => {
			if (!destroyed && current === generation) console.error('Unable to initialize button motion:', error);
		});
	}

	preference.addEventListener('change', update);
	update();
	return {
		destroy() {
			destroyed = true;
			generation += 1;
			preference.removeEventListener('change', update);
			cleanup?.();
		}
	};
};

interface MorphOptions {
	target: string;
	duration?: number;
	repeat?: number;
}

export const morphShape: Action<SVGPathElement, MorphOptions> = (node, options) =>
	motionAction(node, options, (element, settings, api) => {
		if (!settings.target.trim()) {
			throw new Error('morphShape requires a target SVG path.');
		}
		const originalPath = element.getAttribute('d');
		api.gsap.to(element, {
			morphSVG: settings.target,
			duration: settings.duration ?? 1,
			repeat: settings.repeat ?? 0,
			yoyo: true,
			ease: 'sine.inOut'
		});
		return () => {
			if (originalPath === null) element.removeAttribute('d');
			else element.setAttribute('d', originalPath);
		};
	});

interface PinOptions {
	start?: string;
	end?: string;
}

export const pinSection: Action<HTMLElement, PinOptions | undefined> = (node, options = {}) =>
	motionAction<HTMLElement, PinOptions | undefined>(
		node,
		options,
		(element, settings = {}, api) => {
			let trigger: ScrollTrigger | undefined;
			let lastWidth = 0;
			let lastHeight = 0;
			let lastViewportHeight = 0;

			function syncPin() {
				const bounds = element.getBoundingClientRect();
				const height = Math.max(bounds.height, element.scrollHeight);
				const changed =
					bounds.width !== lastWidth ||
					height !== lastHeight ||
					window.innerHeight !== lastViewportHeight;
				lastWidth = bounds.width;
				lastHeight = height;
				lastViewportHeight = window.innerHeight;
				const fits = height <= window.innerHeight * 0.8;
				if (!fits) {
					trigger?.kill(true);
					trigger = undefined;
				} else if (!trigger) {
					trigger = api.ScrollTrigger.create({
						trigger: element,
						pin: element,
						start: settings.start ?? 'top top',
						end: settings.end ?? '+=100%',
						invalidateOnRefresh: true
					});
				} else if (changed) {
					trigger.refresh();
				}
			}

			const observer = typeof ResizeObserver === 'undefined' ? undefined : new ResizeObserver(syncPin);
			observer?.observe(element);
			window.addEventListener('resize', syncPin);
			syncPin();
			return () => {
				observer?.disconnect();
				window.removeEventListener('resize', syncPin);
				trigger?.kill(true);
			};
		},
		'(prefers-reduced-motion: no-preference) and (min-width: 64rem) and (min-height: 45rem) and (hover: hover) and (pointer: fine)'
	);

export function createFlipTransition(container: HTMLElement) {
	if (typeof window === 'undefined') {
		throw new Error('createFlipTransition must be called after mounting in the browser.');
	}

	const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
	let api: MotionApi | undefined;
	let destroyed = false;
	let generation = 0;
	let animation: gsap.core.Timeline | undefined;

	function clearAnimation() {
		animation?.revert();
		animation = undefined;
	}

	function onPreferenceChange() {
		if (reducedMotion.matches) clearAnimation();
		else loadFlip();
	}

	function loadFlip() {
		if (destroyed || api || reducedMotion.matches) return;
		void loadMotion()
			.then((loaded) => {
				if (!destroyed) api = loaded;
			})
			.catch((error: unknown) => {
				if (!destroyed) console.error('Unable to initialize layout motion:', error);
			});
	}

	reducedMotion.addEventListener('change', onPreferenceChange);
	loadFlip();

	return {
		async run(update: () => void) {
			if (destroyed) throw new Error('Cannot use a destroyed Flip transition.');
			const current = ++generation;
			clearAnimation();
			const state = api && !reducedMotion.matches
				? api.Flip.getState(Array.from(container.children))
				: undefined;
			update();
			await tick();
			if (state && api && !destroyed && current === generation && !reducedMotion.matches && container.isConnected) {
				animation = api.Flip.from(state, {
					targets: Array.from(container.children),
					duration: 0.45,
					ease: 'power2.inOut',
					absolute: false
				});
			}
		},
		destroy() {
			destroyed = true;
			generation += 1;
			reducedMotion.removeEventListener('change', onPreferenceChange);
			clearAnimation();
		}
	};
}
