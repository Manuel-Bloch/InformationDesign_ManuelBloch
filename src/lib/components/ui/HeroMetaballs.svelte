<script lang="ts">
	import { onMount } from 'svelte';
	import vertexShader from '../../../../references/hero-visual/src/shaders/vert/base.vert?raw';
	import fragmentShader from '../../../../references/hero-visual/src/shaders/frag/output.frag?raw';

	// Shaders: Yuki Kojima / Codrops, Interactive Droplet-like Metaballs.
	// License and credits: references/hero-visual/README.md.
	let container: HTMLDivElement;
	let unavailable = $state(false);
	let ready = $state(false);
	let keyboardMove: ((event: KeyboardEvent, sphere: number) => void) | undefined;

	onMount(() => {
		let destroyed = false;
		let dispose: (() => void) | undefined;

		async function initialize() {
			const THREE = await import('three');
			if (destroyed) return;

			const renderer = new THREE.WebGLRenderer({ alpha: true });
			const scene = new THREE.Scene();
			const camera = new THREE.PerspectiveCamera(60, 1, 0.1, 50);
			const geometry = new THREE.PlaneGeometry(2, 2);
			const trail = Array.from({ length: 15 }, () => new THREE.Vector2());
			const centers = [new THREE.Vector2(-0.49, 0), new THREE.Vector2(0.49, 0)];
			const velocities = [new THREE.Vector2(), new THREE.Vector2()];
			const dragTarget = new THREE.Vector2();
			const dragOffset = new THREE.Vector2();
			const orbit = [new THREE.Vector2(), new THREE.Vector2()];
			const clock = new THREE.Clock(false);
			const uniforms = {
				uTime: { value: 0 },
				uResolution: { value: new THREE.Vector2(1, 1) },
				uPointerTrail: { value: trail },
				uCentersActive: { value: 1 },
				uLeagueCenter: { value: centers[0] },
				uSteamCenter: { value: centers[1] }
			};
			const material = new THREE.RawShaderMaterial({ vertexShader, fragmentShader, uniforms, transparent: true });
			const plane = new THREE.Mesh(geometry, material);
			const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
			let frame = 0;
			let visible = true;
			let width = 0;
			let height = 0;
			let homeX = 0;
			let elapsed = 0;
			let dragging: { sphere: number; pointerId: number } | null = null;
			let resizeObserver: ResizeObserver | undefined;
			let visibilityObserver: IntersectionObserver | undefined;

			function render() {
				renderer.render(scene, camera);
			}

			function animate() {
				frame = 0;
				if (destroyed || motion.matches || !visible || document.hidden) return;
				const delta = Math.min(clock.getDelta(), 0.05);
				elapsed += delta;
				const angle = elapsed * 0.16;
				const radius = 0.49 + 0.1 * Math.sin(elapsed * 0.34);
				orbit[0].set(homeX - radius * Math.cos(angle), -radius * 0.72 * Math.sin(angle));
				orbit[1].set(homeX + radius * Math.cos(angle), radius * 0.72 * Math.sin(angle));
				const steps = Math.max(1, Math.ceil(delta / (1 / 120)));
				const step = delta / steps;
				for (let iteration = 0; iteration < steps; iteration += 1) {
					const separation = centers[0].distanceTo(centers[1]);
					const attraction = Math.min(0.16, Math.max(0, separation - 0.65) * 0.16);
					for (let index = 0; index < centers.length; index += 1) {
						const held = dragging?.sphere === index;
						const goal = held ? dragTarget : orbit[index];
						const stiffness = held ? 70 : 3.5;
						const damping = held ? 17 : 3.3;
						velocities[index].x += ((goal.x - centers[index].x) * stiffness - velocities[index].x * damping) * step;
						velocities[index].y += ((goal.y - centers[index].y) * stiffness - velocities[index].y * damping) * step;
						if (!held && separation > 0.001) {
							const other = centers[1 - index];
							velocities[index].x += (other.x - centers[index].x) / separation * attraction * step;
							velocities[index].y += (other.y - centers[index].y) / separation * attraction * step;
						}
						centers[index].addScaledVector(velocities[index], step);
					}
				}
				uniforms.uTime.value += delta * 0.4;
				render();
				frame = requestAnimationFrame(animate);
			}

			function updateAnimation() {
				if (frame) cancelAnimationFrame(frame);
				frame = 0;
				if (!motion.matches && visible && !document.hidden && width > 0 && height > 0) {
					clock.start();
					frame = requestAnimationFrame(animate);
				} else {
					clock.stop();
				}
			}

			function resize() {
				const bounds = container.getBoundingClientRect();
				width = Math.round(bounds.width);
				height = Math.round(bounds.height);
				if (width <= 0 || height <= 0) {
					updateAnimation();
					return;
				}
				const nextHomeX = width / height > 1.8 ? 0.46 * width / height : 0;
				const shift = nextHomeX - homeX;
				centers.forEach((center) => { center.x += shift; });
				dragTarget.x += shift;
				homeX = nextHomeX;
				centers.forEach(clampPosition);
				clampPosition(dragTarget);
				renderer.setSize(width, height, false);
				camera.aspect = width / height;
				camera.updateProjectionMatrix();
				uniforms.uResolution.value.set(width, height);
				render();
				updateAnimation();
			}

			function pointFromPointer(event: PointerEvent): InstanceType<typeof THREE.Vector2> | null {
				const bounds = container.getBoundingClientRect();
				if (!bounds.width || !bounds.height) return null;
				const unit = Math.min(bounds.width, bounds.height);
				return new THREE.Vector2(
					((event.clientX - bounds.left) * 2 - bounds.width) / unit,
					(bounds.height - (event.clientY - bounds.top) * 2) / unit
				);
			}

			function sphereAt(point: InstanceType<typeof THREE.Vector2>): number | null {
				const distances = centers.map((center) => center.distanceTo(point));
				const nearest = distances[0] <= distances[1] ? 0 : 1;
				return distances[nearest] <= 0.48 ? nearest : null;
			}

			function clampPosition(position: InstanceType<typeof THREE.Vector2>) {
				const unit = Math.min(width, height);
				const maxX = Math.max(0, width / unit - 0.52);
				const maxY = Math.max(0, height / unit - 0.52);
				position.set(
					Math.max(-maxX, Math.min(maxX, position.x)),
					Math.max(-maxY, Math.min(maxY, position.y))
				);
			}

			function moveSphere(index: number, x: number, y: number) {
				dragTarget.set(x, y);
				clampPosition(dragTarget);
				if (motion.matches) {
					centers[index].copy(dragTarget);
					velocities[index].set(0, 0);
					render();
				}
			}

			function startDrag(event: PointerEvent) {
				if (dragging || (event.pointerType === 'mouse' && event.button !== 0)) return;
				const point = pointFromPointer(event);
				if (!point) return;
				const sphere = sphereAt(point);
				if (sphere === null) return;
				dragging = { sphere, pointerId: event.pointerId };
				dragOffset.copy(centers[sphere]).sub(point);
				dragTarget.copy(centers[sphere]);
				container.setPointerCapture(event.pointerId);
				container.style.cursor = 'grabbing';
			}

			function movePointer(event: PointerEvent) {
				const point = pointFromPointer(event);
				if (!point) return;
				if (dragging?.pointerId === event.pointerId) {
					moveSphere(dragging.sphere, point.x + dragOffset.x, point.y + dragOffset.y);
				} else if (!dragging && event.pointerType === 'mouse') {
					container.style.cursor = sphereAt(point) === null ? '' : 'grab';
				}
			}

			function endDrag(event: PointerEvent) {
				if (dragging?.pointerId !== event.pointerId) return;
				dragging = null;
				container.style.cursor = '';
				if (container.hasPointerCapture(event.pointerId)) container.releasePointerCapture(event.pointerId);
			}

			keyboardMove = (event, sphere) => {
				const directions: Record<string, [number, number]> = {
					ArrowLeft: [-0.08, 0], ArrowRight: [0.08, 0],
					ArrowUp: [0, 0.08], ArrowDown: [0, -0.08]
				};
				const direction = directions[event.key];
				if (!direction || !width || !height) return;
				event.preventDefault();
				moveSphere(sphere, centers[sphere].x + direction[0], centers[sphere].y + direction[1]);
				centers[sphere].copy(dragTarget);
				velocities[sphere].set(0, 0);
				render();
			};

			dispose = () => {
				if (frame) cancelAnimationFrame(frame);
				clock.stop();
				keyboardMove = undefined;
				resizeObserver?.disconnect();
				visibilityObserver?.disconnect();
				container.removeEventListener('pointermove', movePointer);
				container.removeEventListener('pointerdown', startDrag);
				container.removeEventListener('pointerup', endDrag);
				container.removeEventListener('pointercancel', endDrag);
				container.removeEventListener('lostpointercapture', endDrag);
				document.removeEventListener('visibilitychange', updateAnimation);
				motion.removeEventListener('change', updateAnimation);
				scene.remove(plane);
				geometry.dispose();
				material.dispose();
				renderer.dispose();
				renderer.domElement.remove();
			};

			resizeObserver = new ResizeObserver(resize);
			visibilityObserver = new IntersectionObserver(([entry]) => {
				visible = entry.isIntersecting;
				updateAnimation();
			});
			renderer.setClearColor(0xffffff, 0);
			camera.position.set(0, 0, 10);
			camera.lookAt(0, 0, 0);
			scene.add(plane);
			container.appendChild(renderer.domElement);
			container.addEventListener('pointermove', movePointer);
			container.addEventListener('pointerdown', startDrag);
			container.addEventListener('pointerup', endDrag);
			container.addEventListener('pointercancel', endDrag);
			container.addEventListener('lostpointercapture', endDrag);
			document.addEventListener('visibilitychange', updateAnimation);
			motion.addEventListener('change', updateAnimation);
			resizeObserver.observe(container);
			visibilityObserver.observe(container);
			resize();
			ready = true;
		}

		void initialize().catch((error: unknown) => {
			dispose?.();
			dispose = undefined;
			if (!destroyed) {
				console.error('Unable to initialize the hero metaballs:', error);
				unavailable = true;
				ready = false;
			}
		});

		return () => {
			destroyed = true;
			dispose?.();
		};
	});
</script>

<figure class="metaballs">
	<div class="metaballs__canvas" bind:this={container} aria-hidden="true"></div>
	<div class="metaballs__controls" role="group" aria-label="Move the sculpture with arrow keys">
		<button type="button" disabled={!ready} onkeydown={(event) => keyboardMove?.(event, 0)}>League · arrow keys</button>
		<button type="button" disabled={!ready} onkeydown={(event) => keyboardMove?.(event, 1)}>Steam · arrow keys</button>
	</div>
	{#if unavailable}
		<p role="status">The interactive artwork is unavailable in this browser.</p>
	{/if}
</figure>

<style>
	.metaballs {
		position: relative;
		width: 100%;
		margin: 0;
	}

	.metaballs__canvas {
		width: 100%;
		aspect-ratio: 4 / 5;
		touch-action: none;
		overflow: hidden;
	}

	.metaballs__controls {
		position: absolute;
		z-index: 2;
		inset-block-end: 0;
		inset-inline-end: 0;
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
		clip-path: inset(50%);
		background: var(--color-background);
		font-size: var(--font-size-label, 0.875rem);
	}

	.metaballs__controls:focus-within {
		clip-path: none;
	}

	.metaballs__controls button {
		min-height: 44px;
		padding: 0.4rem 0.65rem;
		border: 0;
		border-block-end: 1px solid currentColor;
		background: transparent;
	}

	.metaballs__canvas :global(canvas) {
		display: block;
		width: 100%;
		height: 100%;
	}

	@media (min-width: 48.001rem) {
		.metaballs__canvas {
			aspect-ratio: 2.2 / 1;
		}

	}
</style>
