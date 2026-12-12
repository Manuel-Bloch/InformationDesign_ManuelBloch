<script lang="ts">
	import { brush, format, max, scaleLinear, select } from 'd3';
	import type { D3BrushEvent, ScaleLinear } from 'd3';
	import { tick } from 'svelte';
	import type { CompetitiveMatch } from '../../data/competitive';
	import { withinMonthRange } from '../../data/story-selection';
	import type { MonthRange } from '../../data/story-selection';
	import { kineticText, magneticButton } from '../../motion';
	import { revealInline } from '../../scroll-reveal';

	interface Props {
		matches: CompetitiveMatch[];
		championId: number | null;
		championName: string | undefined;
		riotRange: MonthRange | null;
		selectChampion: (id: number | null) => void;
		riotCoverage: { firstMatchDateLocal: string; lastMatchDateLocal: string };
	}

	type XMetric = 'duration' | 'kills' | 'deaths' | 'assists';
	type YMetric = 'kda' | 'kills' | 'deaths' | 'assists';
	interface Bounds {
		x0: number;
		x1: number;
		y0: number;
		y1: number;
	}

	let { matches, riotCoverage, championId, championName, riotRange, selectChampion }: Props = $props();
	let roleFilter = $state('all');
	let queueFilter = $state<string | undefined>(undefined);
	let selectedId = $state<number | undefined>(undefined);
	let hoveredId = $state<number | undefined>(undefined);
	let showTooltip = $state(false);
	let xMetric = $state<XMetric>('duration');
	let yMetric = $state<YMetric>('kda');
	let view = $state<Bounds | null>(null);
	let brushedBounds = $state<Bounds | null>(null);
	let interaction = $state<'inspect' | 'brush'>('inspect');
	let optionsOpen = $state(false);
	let optionsSummary = $state<HTMLElement>();
	let chartScroll = $state<HTMLDivElement>();
	let brushX0 = $state<number | undefined>(undefined);
	let brushX1 = $state<number | undefined>(undefined);
	let brushY0 = $state<number | undefined>(undefined);
	let brushY1 = $state<number | undefined>(undefined);
	let brushError = $state('');

	const width = 1100;
	const height = 570;
	const left = 80;
	const right = 25;
	const top = 38;
	const zeroLane = 440;
	const axisY = 485;
	const tooltipWidth = 270;
	const tooltipHeight = 140;
	const ratioFormat = format('.2f');
	const tickFormat = format('~g');
	const metricNames = {
		duration: 'Match duration (minutes)',
		kda: 'KDA ratio',
		kills: 'Kills',
		deaths: 'Deaths',
		assists: 'Assists'
	};

	async function revealSelectedMatch() {
		await tick();
		revealInline(chartScroll, chartScroll?.querySelector('.scatter__point--selected'));
	}

	let queues = $derived.by(() => {
		const groups = new Map<string, { key: string; mode: string; queueId: number; count: number }>();
		for (const match of matches) {
			const key = `${match.mode}:${match.queueId}`;
			const group = groups.get(key);
			if (group) group.count += 1;
			else groups.set(key, { key, mode: match.mode, queueId: match.queueId, count: 1 });
		}
		return [...groups.values()].sort(
			(a, b) => b.count - a.count || a.mode.localeCompare(b.mode, 'en') || a.queueId - b.queueId
		);
	});
	let champions = $derived.by(() => {
		const names = new Map<number, string>();
		for (const match of matches) names.set(match.championId, match.championName);
		return [...names].map(([id, name]) => ({ id, name })).sort((a, b) => a.name.localeCompare(b.name, 'en'));
	});
	let roles = $derived(
		[...new Set(matches.flatMap((match) => (match.position === null ? [] : [match.position])))].sort()
	);
	let hasUnspecifiedRole = $derived(matches.some((match) => match.position === null));
	let activeQueue = $derived(queueFilter ?? queues[0]?.key ?? 'all');
	let filtered = $derived(
		matches.filter((match) => {
			const championMatches = championId === null || match.championId === championId;
			const roleMatches =
				roleFilter === 'all' ||
				(roleFilter === 'unspecified' && match.position === null) ||
				(match.position !== null && roleFilter === `role:${match.position}`);
			const queueMatches = activeQueue === 'all' || `${match.mode}:${match.queueId}` === activeQueue;
			return championMatches && roleMatches && queueMatches && withinMonthRange(match.dateLocal, riotRange);
		})
	);
	let selected = $derived(filtered.find((match) => match.id === selectedId) ?? filtered[0]);
	let wins = $derived(filtered.filter((match) => match.won).length);
	let zeroDeaths = $derived(filtered.filter((match) => match.deaths === 0).length);
	let plotBottom = $derived(yMetric === 'kda' ? 350 : 450);
	let baseX = $derived(
		scaleLinear().domain([0, Math.max(max(filtered, (match) => xValue(match)) ?? 0, 1)]).nice(5)
	);
	let baseY = $derived(
		scaleLinear().domain([0, Math.max(max(filtered, (match) => yValue(match) ?? undefined) ?? 0, 1)]).nice(5)
	);
	let fullBounds = $derived({
		x0: baseX.domain()[0], x1: baseX.domain()[1],
		y0: baseY.domain()[0], y1: baseY.domain()[1]
	});
	let x = $derived(scaleLinear().domain(view ? [view.x0, view.x1] : baseX.domain()).range([left, width - right]));
	let y = $derived(scaleLinear().domain(view ? [view.y0, view.y1] : baseY.domain()).range([plotBottom, top]));
	let visible = $derived(filtered.filter((match) => withinView(match)));
	let keyboardId = $derived(visible.find((match) => match.id === selected?.id)?.id ?? visible[0]?.id);
	let brushed = $derived.by(() => {
		const bounds = brushedBounds;
		return bounds ? filtered.filter((match) => withinBounds(match, bounds)) : [];
	});
	let brushedIds = $derived(new Set(brushed.map((match) => match.id)));
	let hovered = $derived(visible.find((match) => match.id === hoveredId));
	let tooltip = $derived(hovered ?? (showTooltip ? visible.find((match) => match.id === selected?.id) : undefined));
	let tooltipX = $derived(tooltip ? Math.min(x(xValue(tooltip)) + 10, width - tooltipWidth - 8) : 0);
	let tooltipY = $derived(tooltip ? Math.max(6, pointY(tooltip) - tooltipHeight - 10) : 0);

	$effect(() => {
		championId;
		riotRange;
		roleFilter;
		activeQueue;
		xMetric;
		yMetric;
		const bounds = fullBounds;
		view = null;
		brushedBounds = null;
		brushX0 = bounds.x0;
		brushX1 = bounds.x1;
		brushY0 = bounds.y0;
		brushY1 = bounds.y1;
		brushError = '';
		interaction = 'inspect';
		hoveredId = undefined;
		showTooltip = false;
	});

	$effect(() => {
		if (selectedId !== undefined && !filtered.some((match) => match.id === selectedId)) {
			selectedId = filtered[0]?.id;
		}
	});

	function kda(match: CompetitiveMatch): number {
		return (match.kills + match.assists) / match.deaths;
	}

	function kdaLabel(match: CompetitiveMatch): string {
		return match.deaths === 0 ? 'Not defined (no deaths)' : ratioFormat(kda(match));
	}

	function xValue(match: CompetitiveMatch): number {
		return xMetric === 'duration' ? match.durationSeconds / 60 : match[xMetric];
	}

	function yValue(match: CompetitiveMatch): number | null {
		return yMetric === 'kda' ? (match.deaths === 0 ? null : kda(match)) : match[yMetric];
	}

	function durationLabel(seconds: number): string {
		return `${Math.floor(seconds / 60)}m ${String(seconds % 60).padStart(2, '0')}s`;
	}

	function outcome(match: CompetitiveMatch): string {
		return match.won ? 'Win' : 'Loss';
	}

	function pointY(match: CompetitiveMatch): number {
		const value = yValue(match);
		return value === null ? zeroLane : y(value);
	}

	function withinBounds(match: CompetitiveMatch, bounds: Bounds): boolean {
		const horizontal = xValue(match);
		const vertical = yValue(match);
		return vertical !== null && horizontal >= bounds.x0 && horizontal <= bounds.x1 &&
			vertical >= bounds.y0 && vertical <= bounds.y1;
	}

	function withinView(match: CompetitiveMatch): boolean {
		if (!view) return true;
		const horizontal = xValue(match);
		const vertical = yValue(match);
		return horizontal >= view.x0 && horizontal <= view.x1 &&
			(vertical === null || (vertical >= view.y0 && vertical <= view.y1));
	}

	function recordLabel(match: CompetitiveMatch): string {
		return `Match ${match.id + 1}: ${match.championName}, ${outcome(match)}, ${durationLabel(match.durationSeconds)}, KDA ${kdaLabel(match)}, ${match.position ?? 'unspecified role'}, ${match.mode} queue ${match.queueId}`;
	}

	function resetFilters() {
		selectChampion(null);
		roleFilter = 'all';
		queueFilter = queues[0]?.key ?? 'all';
		selectedId = undefined;
		hoveredId = undefined;
		showTooltip = false;
	}

	function selectMatch(match: CompetitiveMatch) {
		selectedId = match.id;
		showTooltip = true;
	}

	async function navigatePoint(event: KeyboardEvent, index: number, svg: SVGSVGElement | null) {
		let next: number;
		if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % visible.length;
		else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + visible.length) % visible.length;
		else if (event.key === 'Home') next = 0;
		else if (event.key === 'End') next = visible.length - 1;
		else if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			selectMatch(visible[index]);
			return;
		} else return;

		event.preventDefault();
		selectMatch(visible[next]);
		await tick();
		svg?.querySelector<SVGGElement>(`[data-record-index="${visible[next].id}"]`)?.focus();
	}

	function resizedAxis(start: number, end: number, min: number, max: number, factor: number, center: number): [number, number] {
		const size = Math.max((max - min) * 0.000001, Math.min(max - min, (end - start) * factor));
		const first = Math.max(min, Math.min(max - size, center - size / 2));
		return [first, first + size];
	}

	function resizeView(factor: number) {
		const current = view ?? fullBounds;
		const anchor = selected && withinView(selected) ? selected : undefined;
		const centerX = anchor ? xValue(anchor) : (current.x0 + current.x1) / 2;
		const centerY = (anchor ? yValue(anchor) : null) ?? (current.y0 + current.y1) / 2;
		const [x0, x1] = resizedAxis(current.x0, current.x1, fullBounds.x0, fullBounds.x1, factor, centerX);
		const [y0, y1] = resizedAxis(current.y0, current.y1, fullBounds.y0, fullBounds.y1, factor, centerY);
		view = { x0, x1, y0, y1 };
		interaction = 'inspect';
		hoveredId = undefined;
		showTooltip = false;
	}

	function setBrush(bounds: Bounds | null) {
		brushedBounds = bounds;
		brushError = '';
		if (bounds) {
			brushX0 = bounds.x0;
			brushX1 = bounds.x1;
			brushY0 = bounds.y0;
			brushY1 = bounds.y1;
		}
	}

	function zoomToBrush() {
		if (!brushedBounds) return;
		const bounds = brushedBounds;
		const [x0, x1] = resizedAxis(bounds.x0, bounds.x1, fullBounds.x0, fullBounds.x1, 1, (bounds.x0 + bounds.x1) / 2);
		const [y0, y1] = resizedAxis(bounds.y0, bounds.y1, fullBounds.y0, fullBounds.y1, 1, (bounds.y0 + bounds.y1) / 2);
		view = { x0, x1, y0, y1 };
		interaction = 'inspect';
		hoveredId = undefined;
		showTooltip = false;
	}

	function applyBrushInputs() {
		if (
			brushX0 === undefined || brushX1 === undefined || brushY0 === undefined || brushY1 === undefined ||
			![brushX0, brushX1, brushY0, brushY1].every(Number.isFinite) ||
			brushX0 >= brushX1 || brushY0 >= brushY1 ||
			brushX0 < fullBounds.x0 || brushX1 > fullBounds.x1 ||
			brushY0 < fullBounds.y0 || brushY1 > fullBounds.y1
		) {
			brushError = 'Choose a minimum and maximum within the ranges below.';
			return;
		}
		setBrush({ x0: brushX0, x1: brushX1, y0: brushY0, y1: brushY1 });
		interaction = 'inspect';
	}

	interface BrushOptions {
		x: ScaleLinear<number, number>;
		y: ScaleLinear<number, number>;
		bottom: number;
		bounds: Bounds | null;
		onChange: (bounds: Bounds | null) => void;
	}

	function regionBrush(node: SVGGElement, initial: BrushOptions) {
		let options = initial;
		const group = select(node);
		const behavior = brush<unknown>()
			.extent([[left, top], [width - right, initial.bottom]])
			.on('end', (event: D3BrushEvent<unknown>) => {
				if (!event.sourceEvent) return;
				if (!event.selection) {
					options.onChange(null);
					return;
				}
				const selection = event.selection;
				if (typeof selection[0] === 'number' || typeof selection[1] === 'number') return;
				const [[x0, y0], [x1, y1]] = selection;
				options.onChange({
					x0: options.x.invert(x0), x1: options.x.invert(x1),
					y0: options.y.invert(y1), y1: options.y.invert(y0)
				});
			});
		group.call(behavior);

		function update(next: BrushOptions) {
			options = next;
			behavior.extent([[left, top], [width - right, options.bottom]]);
			group.call(behavior);
			const bounds = options.bounds;
			if (bounds) {
				const clampX = (value: number) => Math.max(left, Math.min(width - right, options.x(value)));
				const clampY = (value: number) => Math.max(top, Math.min(options.bottom, options.y(value)));
				group.call(behavior.move, [[clampX(bounds.x0), clampY(bounds.y1)], [clampX(bounds.x1), clampY(bounds.y0)]]);
			} else {
				group.call(behavior.move, null);
			}
		}
		update(initial);
		return {
			update,
			destroy() {
				group.on('.brush', null);
				group.selectAll('*').remove();
			}
		};
	}
</script>

<section id="competitive-mind" class="editorial-chapter competitive" aria-labelledby="competitive-heading">
	<div class="layout-shell competitive__inner">
		<header class="editorial-header competitive__intro">
			<div>
				<p class="type-eyebrow chapter-kicker">Chapter 05 / Match by Match</p>
				<h2 id="competitive-heading" use:kineticText>Every match counts.</h2>
			</div>
			<p>
				A closer look at League's competitive side.
				{#if queues[0]}
					{queues[0].mode} was among the most recorded queues, with {queues[0].count} matches in the full year.
				{/if}
				Choose a match and see how it played out.
			</p>
		</header>

		<div class="scatter">
			<div class="scatter__heading">
				<div>
					<p class="type-eyebrow scatter__platform">League of Legends / Your matches</p>
					<h3>{metricNames[xMetric]} <span>/</span> {metricNames[yMetric]}</h3>
					<p class="type-label">
						All recorded match starts: {riotCoverage.firstMatchDateLocal} — {riotCoverage.lastMatchDateLocal}.
					</p>
				</div>
				{#if filtered.length > 0}
					<label class="type-eyebrow scatter__record-select">
						Choose a match
						<select bind:value={selectedId} onchange={revealSelectedMatch}>
							{#each filtered as match (match.id)}
								<option value={match.id}>Match {match.id + 1} / {match.championName} / {outcome(match)}</option>
							{/each}
						</select>
					</label>
				{/if}
			</div>

			<p class="scatter__sample" aria-live="polite">
				{filtered.length} recorded matches / {wins} wins / {filtered.length - wins} losses /
				{zeroDeaths} with zero deaths
			</p>
			{#if activeQueue === 'all'}<p class="type-label">Showing all modes together.</p>{/if}

			<details class="scatter__options" bind:open={optionsOpen}>
				<summary bind:this={optionsSummary}>Filters, metrics and chart tools</summary>
				<div class="scatter__options-panel">
				<div class="competitive__filters">
					<label class="type-eyebrow">
						Mode and queue
						<select bind:value={queueFilter}>
							{#each queues as queue, index (queue.key)}
								<option value={queue.key}>
									{queue.mode} / queue {queue.queueId} ({queue.count}){index === 0 ? ' — most recorded' : ''}
								</option>
							{/each}
							<option value="all">All modes and queues (mixed)</option>
						</select>
					</label>
					<label class="type-eyebrow">
						Champion
						<select value={championId === null ? 'all' : String(championId)}
							onchange={(event) => selectChampion(event.currentTarget.value === 'all' ? null : Number(event.currentTarget.value))}>
							<option value="all">All champions</option>
							{#each champions as champion (champion.id)}
								<option value={String(champion.id)}>{champion.name}</option>
							{/each}
						</select>
					</label>
					<label class="type-eyebrow">
						Role
						<select bind:value={roleFilter}>
							<option value="all">All roles</option>
							{#if hasUnspecifiedRole}<option value="unspecified">Unspecified</option>{/if}
							{#each roles as role (role)}<option value={`role:${role}`}>{role}</option>{/each}
						</select>
					</label>
					<button type="button" class="competitive__reset" use:magneticButton onclick={resetFilters}><span data-magnetic-label>Reset filters</span></button>
				</div>
				<p class="type-label">
					Champion: {championName ?? 'all'} / months:
					{riotRange ? `${riotRange.start}–${riotRange.end}` : 'all'}.
					Mode and role filters apply here only. <a href="#story-selection">Your view</a>
				</p>
			<div class="scatter__tools">
				<label class="type-eyebrow">
					Horizontal metric
					<select bind:value={xMetric}>
						<option value="duration">Match duration (minutes)</option>
						<option value="kills">Kills</option>
						<option value="deaths">Deaths</option>
						<option value="assists">Assists</option>
					</select>
				</label>
				<label class="type-eyebrow">
					Vertical metric
					<select bind:value={yMetric}>
						<option value="kda">KDA ratio</option>
						<option value="kills">Kills</option>
						<option value="deaths">Deaths</option>
						<option value="assists">Assists</option>
					</select>
				</label>
				<div class="scatter__actions" role="group" aria-label="Chart navigation">
					<button type="button" onclick={() => resizeView(0.5)} disabled={!filtered.length}>Zoom in</button>
					<button type="button" onclick={() => resizeView(2)} disabled={!view}>Zoom out</button>
					<button type="button" onclick={() => { view = null; interaction = 'inspect'; }} disabled={!view}>Reset zoom</button>
					<button type="button" class:active={interaction === 'brush'} aria-pressed={interaction === 'brush'}
						onclick={async (event) => {
							interaction = interaction === 'brush' ? 'inspect' : 'brush';
							optionsOpen = false;
							if (event.detail === 0) {
								await tick();
								optionsSummary?.focus();
							}
						}} disabled={!filtered.length}>
						Select an area
					</button>
					<button type="button" onclick={zoomToBrush} disabled={!brushedBounds}>Zoom to area</button>
					<button type="button" onclick={() => setBrush(null)} disabled={!brushedBounds}>Clear area</button>
				</div>
			</div>

			<details class="scatter__bounds">
				<summary>Choose an area without dragging</summary>
				<p class="type-label">
					Full ranges: {metricNames[xMetric]} {tickFormat(fullBounds.x0)}–{tickFormat(fullBounds.x1)};
					{metricNames[yMetric]} {tickFormat(fullBounds.y0)}–{tickFormat(fullBounds.y1)}.
				</p>
				<div class="scatter__bounds-inputs">
					<label class="type-eyebrow">Horizontal minimum: {metricNames[xMetric]} <input type="number" step="any" bind:value={brushX0} /></label>
					<label class="type-eyebrow">Horizontal maximum: {metricNames[xMetric]} <input type="number" step="any" bind:value={brushX1} /></label>
					<label class="type-eyebrow">Vertical minimum: {metricNames[yMetric]} <input type="number" step="any" bind:value={brushY0} /></label>
					<label class="type-eyebrow">Vertical maximum: {metricNames[yMetric]} <input type="number" step="any" bind:value={brushY1} /></label>
					<button type="button" onclick={applyBrushInputs} disabled={!filtered.length}>Select area</button>
				</div>
				{#if brushError}<p role="alert">{brushError}</p>{/if}
			</details>
			<button type="button" class="scatter__close-tools" onclick={async () => { optionsOpen = false; await tick(); optionsSummary?.focus(); }}>Show chart</button>
			</div>
			</details>

			<p class="interaction-hint">
				{#if interaction === 'brush'}
					Drag to select matches · open chart tools to finish
				{:else}
					Select a match · open chart tools to select an area
				{/if}
			</p>
			<p class="type-label">
				{#if yMetric === 'kda'}
					No-death matches appear in their own lane, outside area selections.
				{/if}
				Overlapping points? Use the match selector or table. Changing filters resets the view.
			</p>

			<div class="scatter__legend">
				<span><span class="scatter__win-symbol" aria-hidden="true">●</span> Win</span>
				<span><span class="scatter__loss-symbol" aria-hidden="true">■</span> Loss</span>
			</div>

			{#if filtered.length > 0 && selected}
				{#if yMetric === 'kda' && filtered.length === zeroDeaths}
					<p class="type-label">None of these matches have a defined KDA.</p>
				{/if}
				<p class="type-label" aria-live="polite">
					{visible.length} of {filtered.length} matches in view.
					{#if brushedBounds}{brushed.length} in your selected area.{/if}
				</p>
				<div class="scatter__visual">
				<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable scatterplot.) -->
				<div class="scatter__scroll" bind:this={chartScroll} role="region" aria-label="Match scatterplot; scroll horizontally" tabindex="0">
					<svg viewBox={`0 0 ${width} ${height}`} role="group"
						aria-label={`${metricNames[xMetric]} and ${metricNames[yMetric]} scatterplot. Use arrow keys to navigate visible records.`}>
						<g class="scatter__axis" aria-hidden="true">
							{#each y.ticks(5) as value (value)}
								<line x1={left} x2={width - right} y1={y(value)} y2={y(value)} />
								<text x={left - 10} y={y(value)} text-anchor="end" dominant-baseline="middle">{tickFormat(value)}</text>
							{/each}
							<text x={left} y="20">{metricNames[yMetric]}</text>
							<line x1={left} x2={width - right} y1={axisY} y2={axisY} />
							{#each x.ticks(5) as value (value)}
								<line x1={x(value)} x2={x(value)} y1={axisY} y2={axisY + 6} />
								<text x={x(value)} y={axisY + 23} text-anchor="middle">{tickFormat(value)}</text>
							{/each}
							<text x={(left + width - right) / 2} y="545" text-anchor="middle">{metricNames[xMetric]}</text>
							{#if yMetric === 'kda'}
								<line class="scatter__lane-line" x1={left} x2={width - right} y1={zeroLane} y2={zeroLane} />
								<text x={left} y="405">No deaths / KDA not defined</text>
							{/if}
						</g>

						{#key `${xMetric}-${yMetric}`}
							<g class="scatter__marks">
								{#each visible as match, index (match.id)}
									{@const cx = x(xValue(match))}
									{@const cy = pointY(match)}
									<g class="scatter__point"
										class:scatter__point--selected={selected.id === match.id}
										class:scatter__point--brushed={brushedIds.has(match.id)}
										class:scatter__point--dimmed={brushedBounds !== null && !brushedIds.has(match.id)}
										role="button" tabindex={keyboardId === match.id ? 0 : -1}
										data-record-index={match.id} aria-label={recordLabel(match)}
										aria-pressed={selected.id === match.id}
										onpointerenter={(event) => { if (event.pointerType === 'mouse') hoveredId = match.id; }}
										onpointerleave={() => (hoveredId = undefined)}
										onfocus={() => { hoveredId = undefined; selectMatch(match); }}
										onblur={() => (showTooltip = false)}
										onclick={() => selectMatch(match)}
										onkeydown={(event) => navigatePoint(event, index, event.currentTarget.ownerSVGElement)}>
										<title>{recordLabel(match)}</title>
										<circle class="scatter__point-ring" {cx} {cy} r="11" />
										{#if match.won}
											<circle class="scatter__point-win" {cx} {cy} r="6" />
										{:else}
											<rect class="scatter__point-loss" x={cx - 6} y={cy - 6} width="12" height="12" />
										{/if}
									</g>
								{/each}
							</g>
						{/key}

						{#if interaction === 'brush'}
							<g class="scatter__brush" use:regionBrush={{ x, y, bottom: plotBottom, bounds: brushedBounds, onChange: setBrush }} />
						{/if}

						{#if tooltip && interaction === 'inspect'}
							<g class="scatter__tooltip" aria-hidden="true">
								<rect x={tooltipX} y={tooltipY} width={tooltipWidth} height={tooltipHeight} />
								<text x={tooltipX + 12} y={tooltipY + 21}>Match {tooltip.id + 1} / {tooltip.championName} / {outcome(tooltip)}</text>
								<text x={tooltipX + 12} y={tooltipY + 43}>Duration: {durationLabel(tooltip.durationSeconds)}</text>
								<text x={tooltipX + 12} y={tooltipY + 65}>KDA: {kdaLabel(tooltip)}</text>
								<text x={tooltipX + 12} y={tooltipY + 87}>K / D / A: {tooltip.kills} / {tooltip.deaths} / {tooltip.assists}</text>
								<text x={tooltipX + 12} y={tooltipY + 109}>Role: {tooltip.position ?? 'Unspecified'}</text>
								<text x={tooltipX + 12} y={tooltipY + 130}>{tooltip.mode} / queue {tooltip.queueId}</text>
							</g>
						{/if}
					</svg>
				</div>
				<p class="scatter__quick-selection" aria-hidden="true">
					<strong>Match {selected.id + 1} · {selected.championName} / {outcome(selected)}</strong> · {durationLabel(selected.durationSeconds)} · KDA {kdaLabel(selected)}
					{#if brushedBounds} · {brushed.length} in selected area{/if}
				</p>
				</div>

				<div class="scatter__context">
					<div class="scatter__detail" aria-live="polite">
						{#key selected.id}
							<span class="selection-accent" aria-hidden="true"></span>
						{/key}
						<p class="type-eyebrow">Selected / match {selected.id + 1}</p>
						<p class="scatter__detail-title">{selected.championName} / {outcome(selected)}</p>
						<p>
							{durationLabel(selected.durationSeconds)} / KDA {kdaLabel(selected)} /
							{selected.kills} kills, {selected.deaths} deaths, {selected.assists} assists
						</p>
						<p class="type-label">
							{selected.mode} / queue {selected.queueId} / role {selected.position ?? 'Unspecified'}
						</p>
						{#if !withinView(selected)}<p class="type-label">This match is outside the current view.</p>{/if}
					</div>
					{#if brushedBounds}
						<details class="scatter__brushed">
							<summary>Explore {brushed.length} selected {brushed.length === 1 ? 'match' : 'matches'}</summary>
							<ul>
								{#each brushed as match (match.id)}
									<li><button type="button" onclick={() => selectMatch(match)}>
										Match {match.id + 1} / {match.championName} / {outcome(match)}
									</button></li>
								{/each}
							</ul>
						</details>
					{/if}
				</div>

				<details class="scatter__table">
					<summary>View matches as a table</summary>
					<div class="scatter__table-scroll">
						<table>
							<caption>Recorded matches in the current selection. KDA values are rounded.</caption>
							<thead><tr>
								<th scope="col">Record</th><th scope="col">Champion</th><th scope="col">Outcome</th>
								<th scope="col">Duration</th><th scope="col">K / D / A</th><th scope="col">KDA</th>
								<th scope="col">Role</th><th scope="col">Mode / queue</th>
							</tr></thead>
							<tbody>
								{#each filtered as match (match.id)}
									<tr>
										<th scope="row">{match.id + 1}</th><td>{match.championName}</td>
										<td>{outcome(match)}</td><td>{durationLabel(match.durationSeconds)}</td>
										<td>{match.kills} / {match.deaths} / {match.assists}</td><td>{kdaLabel(match)}</td>
										<td>{match.position ?? 'Unspecified'}</td><td>{match.mode} / {match.queueId}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				</details>
			{:else}
				<p>No recorded matches match these filters. Change a filter or reset the selection.</p>
			{/if}
		</div>
	</div>
</section>

<style>
	.competitive {
		border-block-end: var(--border-width) solid var(--color-border);
	}

	.competitive__intro h2 {
		max-width: 12ch;
		font-size: clamp(2.7rem, 5.9vw, 6.75rem);
		overflow-wrap: anywhere;
	}

	.competitive__inner,
	.scatter {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: clamp(var(--space-12), 6vw, var(--space-16));
	}

	.scatter {
		gap: var(--space-6);
		padding-block-start: var(--space-8);
		border-block-start: var(--border-width) solid var(--color-border);
	}

	.competitive__filters,
	.scatter__tools,
	.scatter__bounds-inputs {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		gap: var(--space-4);
	}

	.competitive__filters label,
	.scatter__record-select,
	.scatter__tools label,
	.scatter__bounds label {
		display: grid;
		gap: var(--space-2);
		min-width: 0;
		max-width: 100%;
	}

	.competitive__filters select,
	.scatter__record-select select,
	.scatter__tools select,
	.scatter__bounds input {
		min-width: min(11rem, 100%);
		max-width: 100%;
		padding: var(--space-3);
		border: var(--border-width) solid var(--color-muted);
		background: var(--color-surface);
	}

	.competitive__reset,
	.scatter__actions button,
	.scatter__bounds button,
	.scatter__close-tools {
		padding: var(--space-3) var(--space-4);
		border: var(--border-width) solid var(--color-muted);
		background: transparent;
		font-weight: var(--font-weight-semibold);
	}

	.scatter__actions {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-2);
	}

	.scatter__actions button.active {
		background: var(--color-text);
		color: var(--color-background);
	}

	.scatter__actions button:disabled {
		opacity: 0.45;
	}

	.scatter__options summary,
	.scatter__bounds summary {
		width: fit-content;
		cursor: pointer;
		font-weight: var(--font-weight-semibold);
	}

	.scatter__options { position: relative; }
	.scatter__options-panel {
		position: absolute;
		z-index: 3;
		inset-block-start: calc(100% + var(--space-2));
		inset-inline-start: 0;
		width: min(100%, 52rem);
		max-height: min(60vh, 35rem);
		overflow-y: auto;
		padding: var(--space-4);
		border: var(--border-width) solid var(--color-border);
		background: var(--color-background);
		box-shadow: 0 1rem 2rem rgb(0 0 0 / .25);
	}
	.scatter__options-panel > * + * { margin-block-start: var(--space-4); }
	.scatter__bounds > p,
	.scatter__bounds-inputs {
		margin-block-start: var(--space-4);
	}

	.scatter__bounds input {
		width: 11rem;
	}

	.scatter__heading {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: var(--space-6);
	}

	.scatter__heading h3 {
		margin-block: var(--space-2) var(--space-3);
		font-size: clamp(2rem, 3.8vw, 4.5rem);
		letter-spacing: -0.045em;
		overflow-wrap: anywhere;
	}

	.scatter__heading h3 span,
	.scatter__platform {
		color: var(--color-lol);
	}

	.scatter__sample {
		font-family: var(--font-family-mono);
		font-weight: var(--font-weight-semibold);
		font-variant-numeric: tabular-nums;
	}

	.scatter__legend {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--space-4);
	}

	.scatter__win-symbol { color: var(--color-positive); }
	.scatter__loss-symbol { color: var(--color-negative); }

	.scatter__scroll,
	.scatter__table-scroll {
		min-width: 0;
		max-width: 100%;
		overflow-x: auto;
		scrollbar-color: var(--color-muted) transparent;
		overscroll-behavior-inline: contain;
	}

	.scatter__scroll svg {
		display: block;
		width: 100%;
		min-width: 60rem;
		max-width: none;
	}
	.scatter__visual { min-width: 0; }
	.scatter__quick-selection {
		position: sticky;
		bottom: 0;
		z-index: 1;
		padding: var(--space-3);
		background: var(--color-background);
		border-block: var(--border-width) solid var(--color-border);
		font-size: var(--font-size-label);
		overflow-wrap: anywhere;
	}

	.scatter__axis line { stroke: var(--color-border); }
	.scatter__axis .scatter__lane-line { stroke-dasharray: 4 5; }
	.scatter__axis text {
		fill: var(--color-muted);
		font-family: var(--font-family-mono);
		font-size: 13px;
	}

	.scatter__point { cursor: pointer; }
	.scatter__point--dimmed { opacity: 0.3; }
	.scatter__point-win { fill: var(--color-positive); }
	.scatter__point-loss { fill: var(--color-negative); }
	.scatter__point-ring {
		fill: transparent;
		stroke: transparent;
		stroke-width: 2px;
		transition: stroke var(--duration-fast) var(--ease-editorial);
	}

	.scatter__point--brushed .scatter__point-ring { stroke: var(--color-lime); }
	.scatter__point--selected .scatter__point-ring,
	.scatter__point:hover .scatter__point-ring,
	.scatter__point:focus-visible .scatter__point-ring { stroke: var(--color-text); }
	.scatter__point:focus-visible { outline: none; }

	.scatter__brush :global(.selection) {
		fill: var(--color-lime);
		fill-opacity: 0.16;
		stroke: var(--color-lime);
	}

	.scatter__tooltip { pointer-events: none; }
	.scatter__tooltip rect { fill: var(--color-surface); stroke: var(--color-muted); }
	.scatter__tooltip text {
		fill: var(--color-text);
		font-family: var(--font-family-sans);
		font-size: 12px;
	}

	.scatter__context {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: var(--space-6);
	}

	.scatter__detail {
		display: grid;
		gap: var(--space-2);
		padding-block: var(--space-6);
		padding-inline-start: var(--space-4);
		border-block: var(--border-width) solid var(--color-border);
		border-inline-start: 2px solid var(--color-lol);
	}

	.scatter__detail-title {
		font-family: var(--font-family-display);
		font-size: var(--font-size-subheading);
		font-weight: var(--font-weight-bold);
		line-height: var(--line-height-heading);
	}

	.scatter__table summary,
	.scatter__brushed summary {
		width: fit-content;
		cursor: pointer;
		font-weight: var(--font-weight-semibold);
	}

	.scatter__brushed ul {
		display: grid;
		gap: var(--space-2);
		max-height: 20rem;
		padding: var(--space-4) 0;
		overflow-y: auto;
		list-style: none;
	}

	.scatter__brushed button {
		padding: var(--space-2);
		border: 0;
		background: transparent;
		text-align: start;
		text-decoration: underline;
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

	th, td {
		padding: var(--space-3);
		border-block-end: var(--border-width) solid var(--color-border);
		text-align: start;
		white-space: nowrap;
	}

	@media (min-width: 64rem) {
		.scatter__context { grid-template-columns: minmax(0, 2fr) minmax(15rem, 1fr); }
	}

</style>
