<script lang="ts">
	import { forceCollide, forceSimulation, forceX, forceY, format, randomLcg } from 'd3';
	import type { SimulationNodeDatum } from 'd3';
	import { tick } from 'svelte';
	import { artwork } from '../../data/artwork';
	import type { Preference } from '../../data/preferences';
	import { revealInline } from '../../scroll-reveal';

	interface Props {
		kind: 'champion' | 'game';
		items: Preference[];
		topItems: Preference[];
		layout: 'clustered' | 'ranked' | 'circular';
		firstDate: string;
		lastDate: string;
		sharedId: number | null;
		onSelect: (id: number | null) => void;
	}

	interface Node extends SimulationNodeDatum {
		item: Preference;
		radius: number;
		x: number;
		y: number;
		targetX: number;
		targetY: number;
	}

	interface DragState {
		id: number;
		pointerId: number;
		x: number;
		y: number;
		offsetX: number;
		offsetY: number;
	}

	const width = 920;
	const maximumRadius = 30;
	const percentage = format('.1%');
	const integer = format(',');

	let { kind, items, topItems, layout = $bindable(), firstDate, lastDate, sharedId, onSelect }: Props = $props();
	let selectedId = $state<number | undefined>(undefined);
	let dragging = $state<DragState | null>(null);
	let chartScroll = $state<HTMLDivElement>();
	let selected = $derived(items.find((item) => item.id === sharedId) ?? items.find((item) => item.id === selectedId) ?? items[0]);
	let total = $derived(items.reduce((sum, item) => sum + item.count, 0));
	let topCount = $derived(Math.min(5, items.length));
	let topShare = $derived(items.slice(0, topCount).reduce((sum, item) => sum + item.count, 0));
	let height = $derived(Math.max(620, Math.ceil(items.length / 10) * 68 + 156));
	let nodes = $derived.by(() => {
		if (!items.length) return [];
		const maxCount = Math.max(...items.map((item) => item.count));
		const centerX = width / 2;
		const centerY = height / 2;
		const result: Node[] = items.map((item, index) => {
			const radius = maximumRadius * Math.sqrt(item.count / maxCount);
			const angle = index * Math.PI * (3 - Math.sqrt(5));
			const distance = Math.sqrt(index) * 12;
			return {
				item,
				radius,
				x: centerX + Math.cos(angle) * distance,
				y: centerY + Math.sin(angle) * distance,
				targetX: centerX,
				targetY: centerY
			};
		});

		if (layout === 'ranked') {
			result.forEach((node, index) => {
				node.targetX = 82 + (index % 10) * 84;
				node.targetY = 130 + Math.floor(index / 10) * 68;
				node.x = node.targetX;
				node.y = node.targetY;
			});
		} else if (layout === 'circular') {
			let index = 0;
			let ringRadius = 65;
			while (index < result.length) {
				const ring: Node[] = [];
				let circumferenceUsed = 0;
				while (index < result.length) {
					const span = 2 * result[index].radius + 10;
					if (ring.length && circumferenceUsed + span > 2 * Math.PI * ringRadius * 0.9) break;
					ring.push(result[index]);
					circumferenceUsed += span;
					index += 1;
				}
				let offset = 0;
				for (const node of ring) {
					const span = 2 * node.radius + 10;
					const angle = (2 * Math.PI * (offset + span / 2)) / circumferenceUsed - Math.PI / 2;
					node.targetX = centerX + Math.cos(angle) * ringRadius;
					node.targetY = centerY + Math.sin(angle) * ringRadius;
					node.x = node.targetX;
					node.y = node.targetY;
					offset += span;
				}
				ringRadius += 68;
			}
		}

		const strength = layout === 'clustered' ? 0.035 : 0.5;
		const simulation = forceSimulation<Node>(result)
			.randomSource(randomLcg(0.42))
			.force('x', forceX<Node>((node) => node.targetX).strength(strength))
			.force('y', forceY<Node>((node) => node.targetY).strength(strength))
			.force('collision', forceCollide<Node>((node) => node.radius + 4).iterations(3))
			.stop();
		simulation.tick(300);
		return result;
	});

	function share(count: number): string {
		return percentage(count / total);
	}

	function recordUnit(count: number): string {
		if (kind === 'champion') return count === 1 ? 'recorded match' : 'recorded matches';
		return count === 1 ? 'recorded session' : 'recorded sessions';
	}

	function nodeLabel(item: Preference): string {
		return `${item.name}: ${item.count} ${recordUnit(item.count)}, ${share(item.count)} of the selection`;
	}

	function visibleName(name: string, radius: number): string {
		const limit = Math.max(2, Math.floor((radius * 1.7) / 7));
		return name.length > limit ? `${name.slice(0, limit - 1)}…` : name;
	}

	function selectItem(id: number) {
		selectedId = id;
		onSelect(id);
	}

	async function selectItemFromControl(id: number) {
		selectItem(id);
		await tick();
		revealInline(chartScroll, chartScroll?.querySelector('.pack__node--selected'));
	}

	async function handleNodeKey(event: KeyboardEvent, index: number, svg: SVGSVGElement | null) {
		if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			selectItem(nodes[index].item.id);
			return;
		}

		let next: number;
		if (event.key === 'ArrowRight' || event.key === 'ArrowDown') {
			next = (index + 1) % nodes.length;
		} else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
			next = (index - 1 + nodes.length) % nodes.length;
		} else if (event.key === 'Home') {
			next = 0;
		} else if (event.key === 'End') {
			next = nodes.length - 1;
		} else {
			return;
		}

		event.preventDefault();
		selectItem(nodes[next].item.id);
		await tick();
		svg?.querySelector<SVGGElement>(`[data-node-index="${next}"]`)?.focus();
	}

	function pointerPosition(event: PointerEvent, svg: SVGSVGElement): DOMPoint | null {
		const matrix = svg.getScreenCTM();
		if (!matrix) return null;
		return new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
	}

	function startDrag(event: PointerEvent, node: Node) {
		if (event.pointerType === 'touch' || event.button !== 0 || !event.currentTarget) return;
		const element = event.currentTarget as SVGGElement;
		const svg = element.ownerSVGElement;
		if (!svg) return;
		const point = pointerPosition(event, svg);
		if (!point) return;
		selectItem(node.item.id);
		dragging = {
			id: node.item.id,
			pointerId: event.pointerId,
			x: node.x,
			y: node.y,
			offsetX: node.x - point.x,
			offsetY: node.y - point.y
		};
		element.setPointerCapture(event.pointerId);
	}

	function moveDrag(event: PointerEvent, node: Node) {
		if (!dragging || dragging.id !== node.item.id || dragging.pointerId !== event.pointerId) return;
		const svg = (event.currentTarget as SVGGElement).ownerSVGElement;
		if (!svg) return;
		const point = pointerPosition(event, svg);
		if (!point) return;
		dragging.x = Math.max(node.radius, Math.min(width - node.radius, point.x + dragging.offsetX));
		dragging.y = Math.max(node.radius, Math.min(height - node.radius, point.y + dragging.offsetY));
	}

	function endDrag(event: PointerEvent) {
		if (dragging?.pointerId === event.pointerId) dragging = null;
	}
</script>

<section class="pack" class:pack--steam={kind === 'game'} aria-labelledby={`${kind}-pack-heading`}>
	<header class="pack__heading">
		<p class="type-eyebrow pack__platform">{kind === 'champion' ? '01 / League of Legends' : '02 / Steam'}</p>
		<h3 id={`${kind}-pack-heading`}>
			{kind === 'champion' ? 'Champions in the mix' : 'Games in the mix'}
		</h3>
		<p class="type-label">
			All recorded starts: {firstDate} to {lastDate}
			Europe/Berlin
		</p>
		<p class="type-label">
			{sharedId === null ? 'Showing everyone.' : items.some((item) => item.id === sharedId)
				? 'Your choice follows you to the timeline and clock.'
				: 'No matches for your choice in these months. Explore another below.'}
			{#if sharedId !== null}<button type="button" onclick={() => onSelect(null)}>Clear {kind}</button>{/if}
		</p>
	</header>

	{#if topItems.length}
		<div class="pack__artwork">
			<p class="type-eyebrow">Full year / Top {topItems.length} / {kind === 'champion' ? 'Champion splash art' : 'Game covers'}</p>
			<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable lineup.) -->
			<div class="pack__artwork-scroll" role="region" aria-label={`Full-year top ${topItems.length} ${kind === 'champion' ? 'champions' : 'games'}; scroll horizontally`} tabindex="0">
				<ul class="pack__artwork-list">
				{#each topItems as item, index (item.id)}
					<li class="pack__artwork-item">
						<div class="pack__artwork-frame">
							{#if artwork[kind][item.id]}
								<img class="pack__artwork-image" src={artwork[kind][item.id]} alt="" loading="lazy" decoding="async" />
							{:else}
								<p class="pack__artwork-unavailable">Artwork unavailable</p>
							{/if}
							<span class="pack__artwork-rank" aria-hidden="true">0{index + 1}</span>
						</div>
						<p class="pack__artwork-name">{item.name}</p>
						<p class="type-label">{item.count} {recordUnit(item.count)}</p>
					</li>
				{/each}
				</ul>
			</div>
		</div>
	{/if}

	{#if items.length > 0 && selected}
		<div class="pack__summary">
			<p>
				<strong>{items.length}</strong>
				{kind === 'champion' ? 'champions in recorded matches' : 'games in recorded sessions'}
			</p>
			<p>
				<strong>{share(topShare)}</strong>
				of {kind === 'champion' ? 'match appearances' : 'recorded sessions'} belong to the top {topCount}.
			</p>
		</div>

		<div class="pack__composition">
			<div class="pack__visual">
				<p class="interaction-hint">Select a circle · swipe to explore</p>
				<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable chart.) -->
				<div
					class="pack__scroll"
					bind:this={chartScroll}
					role="region"
					aria-label={`${kind === 'champion' ? 'Champion' : 'Game'} constellation; scroll horizontally`}
					tabindex="0"
				>
					<svg
						class="pack__chart"
						viewBox={`0 0 ${width} ${height}`}
						role="group"
						aria-label={`${kind === 'champion' ? 'Champion appearances' : 'Game sessions'} constellation. Use arrow keys to select nodes.`}
					>
						<g class="pack__key" aria-hidden="true">
							<circle cx="40" cy="40" r={nodes[nodes.length - 1].radius} />
							<circle cx="130" cy="40" r={nodes[0].radius} />
							<text x="40" y="83" text-anchor="middle">{nodes[nodes.length - 1].item.count}</text>
							<text x="130" y="83" text-anchor="middle">{nodes[0].item.count}</text>
						</g>
						<circle class="pack__guide" cx={width / 2} cy={height / 2} r={height > 700 ? 260 : 200} />
						{#each nodes as node, index (node.item.id)}
							<g
								class="pack__node"
								class:pack__node--selected={selected.id === node.item.id}
								class:pack__node--dragging={dragging?.id === node.item.id}
								style:transform={`translate(${dragging?.id === node.item.id ? dragging.x : node.x}px, ${dragging?.id === node.item.id ? dragging.y : node.y}px)`}
								role="button"
								tabindex={selected.id === node.item.id ? 0 : -1}
								data-node-index={index}
								aria-label={nodeLabel(node.item)}
								aria-pressed={selected.id === node.item.id}
								onclick={() => selectItem(node.item.id)}
								onkeydown={(event) => handleNodeKey(event, index, event.currentTarget.ownerSVGElement)}
								onpointerdown={(event) => startDrag(event, node)}
								onpointermove={(event) => moveDrag(event, node)}
								onpointerup={endDrag}
								onpointercancel={endDrag}
								onlostpointercapture={endDrag}
							>
								<title>{nodeLabel(node.item)}</title>
								<circle r={node.radius} />
								{#if node.radius >= 21}
									<text text-anchor="middle" dominant-baseline="middle">
										{visibleName(node.item.name, node.radius)}
									</text>
								{/if}
								{#if layout === 'ranked'}
									<text class="pack__rank" y={node.radius + 13} text-anchor="middle">{index + 1}</text>
								{/if}
							</g>
						{/each}
					</svg>
				</div>
				<p class="pack__quick-selection" aria-hidden="true">
					<strong>{selected.name}</strong> · {selected.count} {recordUnit(selected.count)} · {share(selected.count)}
				</p>
			</div>

			<div class="pack__inspector">
				<label class="type-eyebrow pack__select">
					Arrange both lineups
					<select bind:value={layout}>
						<option value="clustered">Clustered</option>
						<option value="ranked">Ranked</option>
						<option value="circular">Circular</option>
					</select>
				</label>
				<p class="type-label">
					{#if layout === 'ranked'}Most recorded first, left to right.
					{:else if layout === 'circular'}Most recorded closest to the center.
					{:else}Circles gather together for a closer look.{/if}
				</p>
				<div class="pack__select">
					<label class="type-eyebrow" for={`${kind}-selection`}>
						{kind === 'champion' ? 'Pick a champion' : 'Select a game'}
					</label>
					<select id={`${kind}-selection`} value={selected.id} onchange={(event) => selectItemFromControl(Number(event.currentTarget.value))}>
						{#each items as item (item.id)}
							<option value={item.id}>{item.name} ({item.count})</option>
						{/each}
					</select>
				</div>

				<div class="pack__detail" aria-live="polite">
					{#key `${selected.id}-${selected.count}`}
						<span class="selection-accent" aria-hidden="true"></span>
					{/key}
					<p class="type-eyebrow">Selected {kind}</p>
					<p class="pack__name">{selected.name}</p>
					<p>
						{selected.count} {recordUnit(selected.count)}
						/ {share(selected.count)} of {total} recorded {kind === 'champion' ? 'matches' : 'sessions'}.
					</p>
				</div>
			</div>
		</div>

		<details class="pack__table">
			<summary>View all {kind === 'champion' ? 'champions' : 'games'} as a table</summary>
			<div class="pack__table-scroll">
				<table>
					<caption>Counts and shares in your selection.</caption>
					<thead>
						<tr>
							<th scope="col">{kind === 'champion' ? 'Champion' : 'Game'}</th>
							<th scope="col">Records</th>
							<th scope="col">Share</th>
						</tr>
					</thead>
					<tbody>
						{#each items as item (item.id)}
							<tr>
								<th scope="row">{item.name}</th>
								<td>{item.count}</td>
								<td>{share(item.count)}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		</details>
	{:else}
		<p>No recorded {kind === 'champion' ? 'champion appearances' : 'game sessions'} are available.</p>
	{/if}
</section>

<style>
	.pack {
		--pack-color: var(--color-lol);
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		align-content: start;
		gap: var(--space-6);
		min-width: 0;
		padding-block-start: var(--space-6);
		border-block-start: var(--border-width) solid var(--color-border);
	}

	.pack--steam {
		--pack-color: var(--color-steam);
	}

	.pack__artwork {
		display: grid;
		gap: var(--space-3);
		min-width: 0;
	}

	.pack__artwork-scroll {
		min-width: 0;
		overflow-x: auto;
		scrollbar-color: var(--color-muted) transparent;
	}

	.pack__artwork-list {
		display: grid;
		grid-template-columns: repeat(5, minmax(9rem, 1fr));
		gap: var(--space-3);
		margin: 0;
		padding: 0 0 var(--space-2);
		list-style: none;
	}

	.pack__artwork-item { min-width: 0; }

	.pack__artwork-frame {
		position: relative;
		overflow: hidden;
		aspect-ratio: 16 / 9;
		background: var(--color-ink);
	}

	.pack--steam .pack__artwork-frame { aspect-ratio: 460 / 215; }

	.pack__artwork-image {
		display: block;
		width: 100%;
		height: 100%;
		object-fit: cover;
		transition: transform 450ms var(--ease-editorial);
	}

	.pack__artwork-rank {
		position: absolute;
		inset-block-start: var(--space-2);
		inset-inline-start: var(--space-2);
		padding: 0.15rem 0.35rem;
		background: var(--color-ink);
		color: var(--color-paper);
		font-family: var(--font-family-mono);
		font-size: var(--font-size-label);
	}

	.pack__artwork-unavailable {
		display: grid;
		height: 100%;
		place-items: center;
		color: var(--color-paper);
		font-size: var(--font-size-label);
	}

	.pack__artwork-item:hover .pack__artwork-image { transform: scale(1.05); }

	.pack__artwork-name {
		margin-block-start: var(--space-2);
		font-weight: var(--font-weight-bold);
		overflow-wrap: anywhere;
	}

	.pack__heading,
	.pack__summary,
	.pack__select,
	.pack__visual,
	.pack__inspector {
		display: grid;
		align-content: start;
		gap: var(--space-2);
	}

	.pack__platform {
		color: var(--pack-color);
	}

	.pack__summary strong {
		color: var(--pack-color);
		font-family: var(--font-family-mono);
		font-size: var(--font-size-subheading);
		font-variant-numeric: tabular-nums;
	}

	.pack__composition {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: var(--space-6);
	}

	.pack__inspector {
		gap: var(--space-6);
		grid-row: 1;
	}

	.pack__select select {
		width: 100%;
		min-width: 0;
		padding: var(--space-3);
		border: var(--border-width) solid var(--color-muted);
		background: var(--color-surface);
		color: var(--color-text);
	}

	.pack__scroll {
		min-width: 0;
		max-width: 100%;
		overflow-x: auto;
		scrollbar-color: var(--color-muted) transparent;
		overscroll-behavior-inline: contain;
	}
	.pack__quick-selection {
		position: sticky;
		bottom: 0;
		z-index: 1;
		padding: var(--space-3);
		background: var(--color-background);
		border-block: var(--border-width) solid var(--color-border);
		font-size: var(--font-size-label);
		overflow-wrap: anywhere;
	}

	.pack__chart {
		display: block;
		width: 100%;
		min-width: 35rem;
		max-width: none;
	}

	.pack__guide {
		fill: none;
		stroke: var(--color-border);
		stroke-dasharray: 2 9;
		pointer-events: none;
	}

	.pack__key circle {
		fill: var(--pack-color);
		fill-opacity: 0.22;
		stroke: var(--pack-color);
		stroke-width: 1.5px;
	}

	.pack__key text {
		fill: var(--color-text);
		font-family: var(--font-family-mono);
		font-size: 13px;
	}

	.pack__node {
		cursor: grab;
		touch-action: pan-x pan-y;
		transition: transform 800ms var(--ease-editorial);
	}

	.pack__node--dragging {
		cursor: grabbing;
		transition: none;
	}

	.pack__node circle {
		fill: var(--pack-color);
		fill-opacity: 0.22;
		stroke: var(--pack-color);
		stroke-width: 1.5px;
		transition: fill-opacity var(--duration-fast) var(--ease-editorial),
			stroke-width var(--duration-fast) var(--ease-editorial);
	}

	.pack__node:hover circle,
	.pack__node--selected circle {
		fill-opacity: 0.6;
		stroke-width: 3px;
	}

	.pack__node:focus-visible {
		outline: none;
	}

	.pack__node:focus-visible circle {
		stroke: var(--color-text);
		stroke-width: 4px;
	}

	.pack__node text {
		fill: var(--color-text);
		font-family: var(--font-family-sans);
		font-size: 13px;
		font-weight: var(--font-weight-semibold);
		pointer-events: none;
	}

	.pack__node .pack__rank {
		font-family: var(--font-family-mono);
		font-size: 10px;
		font-weight: var(--font-weight-regular);
	}

	.pack__detail {
		display: grid;
		gap: var(--space-2);
		min-height: 9rem;
		padding-block: var(--space-6);
		padding-inline-start: var(--space-4);
		border-block: var(--border-width) solid var(--color-border);
		border-inline-start: 2px solid var(--pack-color);
	}

	.pack__name {
		font-family: var(--font-family-display);
		font-size: var(--font-size-subheading);
		font-weight: var(--font-weight-bold);
		line-height: var(--line-height-heading);
		overflow-wrap: anywhere;
	}

	.pack__table summary {
		width: fit-content;
		cursor: pointer;
		font-weight: var(--font-weight-semibold);
	}

	.pack__table-scroll {
		max-width: 100%;
		overflow-x: auto;
	}

	table {
		width: 100%;
		margin-block-start: var(--space-4);
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}

	caption {
		margin-block-end: var(--space-3);
		color: var(--color-muted);
		text-align: start;
	}

	th,
	td {
		padding: var(--space-3);
		border-block-end: var(--border-width) solid var(--color-border);
		text-align: start;
	}

	@media (min-width: 64rem) {
		.pack__quick-selection { display: none; }
		.pack__composition {
			grid-template-columns: minmax(0, 2fr) minmax(16rem, 1fr);
		}

		.pack__inspector {
			position: sticky;
			top: var(--space-6);
			grid-column: 2;
			grid-row: 1;
			align-self: start;
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.pack__artwork-image,
		.pack__node,
		.pack__node circle {
			transition: none;
		}

		.pack__artwork-item:hover .pack__artwork-image { transform: none; }
	}

	@media (hover: none), (pointer: coarse) {
		.pack__node { cursor: pointer; transition: none; }
	}
</style>
