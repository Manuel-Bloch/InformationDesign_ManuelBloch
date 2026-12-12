<script lang="ts">
	import { brushX, format, max, scaleBand, scaleLinear, select, zoom, zoomIdentity } from 'd3';
	import type { D3BrushEvent, D3ZoomEvent } from 'd3';
	import { onMount, tick, untrack } from 'svelte';
	import { fade } from 'svelte/transition';
	import type { MonthlyActivity } from '../../data/time-investment';
	import type { MonthRange, Platform } from '../../data/story-selection';
	import { formatMonth } from '../../data/format';
	import { revealInline } from '../../scroll-reveal';

	interface Props {
		riot: MonthlyActivity[];
		steam: MonthlyActivity[];
		platform: Platform;
		riotRange: MonthRange | null;
		steamRange: MonthRange | null;
		championName: string | undefined;
		gameName: string | undefined;
		riotCoverage: { firstMatchDateLocal: string; lastMatchDateLocal: string };
		steamCoverage: {
			firstSessionDate: string;
			lastSessionDate: string;
			longProcessThresholdSeconds: number;
		};
	}

	type Metric = 'duration' | 'records';

	let { riot, steam, riotCoverage, steamCoverage, platform = $bindable(),
		riotRange = $bindable(), steamRange = $bindable(), championName, gameName }: Props = $props();
	let metric = $state<Metric>('duration');
	let settingsOpen = $state(false);
	let settingsSummary = $state<HTMLElement>();
	let chartScroll = $state<HTMLDivElement>();
	const initialFirstMonth = untrack(() => riot[0]?.month ?? '');
	const initialLastMonth = untrack(() => riot.at(-1)?.month ?? '');
	let selectedMonth = $state(initialFirstMonth);
	let viewStart = $state(initialFirstMonth);
	let viewEnd = $state(initialLastMonth);
	let reducedMotion = $state(true);

	const chartWidth = 1000;
	const chartHeight = 280;
	const left = 64;
	const right = 20;
	const top = 25;
	const bottom = 40;
	const overviewHeight = 52;
	const bucketLabels = ['0–1 h', '>1–3 h', '>3–6 h', '>6–12 h', '>12 h'];
	const numberFormat = format(',.2f');
	const axisFormat = format('~s');

	let series = $derived(platform === 'riot' ? riot : steam);
	let currentRange = $derived(platform === 'riot' ? riotRange : steamRange);
	let rangeStart = $derived(currentRange?.start ?? series[0]?.month ?? '');
	let rangeEnd = $derived(currentRange?.end ?? series.at(-1)?.month ?? '');
	let firstRangeIndex = $derived(Math.max(0, series.findIndex((month) => month.month === rangeStart)));
	let lastRangeIndex = $derived(Math.max(firstRangeIndex, series.findIndex((month) => month.month === rangeEnd)));
	let firstViewIndex = $derived(Math.max(0, series.findIndex((month) => month.month === viewStart)));
	let lastViewIndex = $derived(Math.max(firstViewIndex, series.findIndex((month) => month.month === viewEnd)));
	let selected = $derived(series.find((month) => month.month === selectedMonth));
	let rangeMonths = $derived(series.slice(firstRangeIndex, lastRangeIndex + 1));
	let visibleMonths = $derived(series.slice(firstViewIndex, lastViewIndex + 1));
	let rangeRecords = $derived(rangeMonths.reduce((total, month) => total + month.recordCount, 0));
	let rangeIncomplete = $derived(rangeMonths.reduce((total, month) => total + month.incompleteCount, 0));
	let rangeLong = $derived(rangeMonths.reduce((total, month) => total + month.longCount, 0));
	let rangeDurations = $derived(rangeMonths.filter((month) => month.durationSeconds !== null));
	let rangeSeconds = $derived(
		rangeDurations.length ? rangeDurations.reduce((total, month) => total + (month.durationSeconds ?? 0), 0) : null
	);
	let x = $derived(
		scaleBand<string>()
			.domain(visibleMonths.map((month) => month.month))
			.range([left, chartWidth - right])
			.padding(0.2)
	);
	let y = $derived(
		scaleLinear()
			.domain([0, Math.max(max(visibleMonths, (month) => metricValue(month) ?? 0) ?? 0, 1)])
			.nice(4)
			.range([chartHeight - bottom, top])
	);
	let labelInterval = $derived(Math.max(1, Math.ceil(visibleMonths.length / 9)));
	let bucketX = scaleBand<string>()
		.domain(bucketLabels)
		.range([left, chartWidth - right])
		.padding(0.4);
	let bucketY = $derived(
		scaleLinear()
			.domain([0, Math.max(max(selected?.durationBuckets ?? []) ?? 0, 1)])
			.nice()
			.range([145, 20])
	);

	onMount(() => {
		const media = window.matchMedia('(prefers-reduced-motion: reduce)');
		function updateMotion() {
			reducedMotion = media.matches;
		}
		updateMotion();
		media.addEventListener('change', updateMotion);
		return () => media.removeEventListener('change', updateMotion);
	});

	$effect(() => {
		const current = platform;
		untrack(() => {
			const nextSeries = current === 'riot' ? riot : steam;
			selectedMonth = viewStart = nextSeries[0]?.month ?? '';
			viewEnd = nextSeries.at(-1)?.month ?? '';
		});
	});

	function metricValue(month: MonthlyActivity): number | null {
		if (month.recordCount === 0) return null;
		return metric === 'records'
			? month.recordCount
			: month.durationSeconds === null ? null : month.durationSeconds / 3600;
	}

	function duration(seconds: number | null): string {
		if (seconds === null) return 'No duration available';
		if (seconds > 0 && seconds < 18) return 'Less than 0.01 hours';
		return `${numberFormat(seconds / 3600)} hours`;
	}

	function monthLabel(month: MonthlyActivity): string {
		const records = platform === 'riot' ? 'matches' : 'sessions';
		if (!month.recordCount) return `${formatMonth(month.month)}: no recorded ${records}`;
		return `${formatMonth(month.month)}: ${month.recordCount} recorded ${records}, ${duration(month.durationSeconds)}`;
	}

	function selectPlatform(next: Platform) {
		platform = next;
	}

	function setRange(first: number, last: number) {
		if (!series.length) return;
		const start = Math.max(0, Math.min(series.length - 1, first));
		const end = Math.max(start, Math.min(series.length - 1, last));
		const range = start === 0 && end === series.length - 1
			? null : { start: series[start].month, end: series[end].month };
		if (platform === 'riot') riotRange = range;
		else steamRange = range;
	}

	function setView(first: number, last: number) {
		if (!series.length) return;
		const start = Math.max(0, Math.min(series.length - 1, first));
		const end = Math.max(start, Math.min(series.length - 1, last));
		viewStart = series[start].month;
		viewEnd = series[end].month;
	}

	function changeRangeStart(month: string) {
		const index = series.findIndex((item) => item.month === month);
		if (index >= 0) setRange(index, Math.max(index, lastRangeIndex));
	}

	function changeRangeEnd(month: string) {
		const index = series.findIndex((item) => item.month === month);
		if (index >= 0) setRange(Math.min(firstRangeIndex, index), index);
	}

	function resizeView(zoomIn: boolean) {
		const currentSize = lastViewIndex - firstViewIndex + 1;
		const nextSize = zoomIn ? Math.max(1, Math.ceil(currentSize / 2)) : Math.min(series.length, currentSize * 2);
		const center = (firstViewIndex + lastViewIndex) / 2;
		const start = Math.max(0, Math.min(series.length - nextSize, Math.round(center - (nextSize - 1) / 2)));
		setView(start, start + nextSize - 1);
	}

	function selectMonth(month: string) {
		const index = series.findIndex((item) => item.month === month);
		if (index < 0) return;
		selectedMonth = month;
		if (index < firstViewIndex || index > lastViewIndex) {
			const size = lastViewIndex - firstViewIndex + 1;
			const start = Math.max(0, Math.min(series.length - size, index - Math.floor(size / 2)));
			setView(start, start + size - 1);
		}
	}

	async function selectMonthFromControl(month: string) {
		selectMonth(month);
		await tick();
		revealInline(chartScroll, chartScroll?.querySelector('.chart__month[aria-pressed="true"]'));
	}

	async function selectWithKeyboard(event: KeyboardEvent, index: number, svg: SVGSVGElement | null) {
		if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			selectMonth(visibleMonths[index].month);
			return;
		}
		let next: number;
		if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % visibleMonths.length;
		else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + visibleMonths.length) % visibleMonths.length;
		else if (event.key === 'Home') next = 0;
		else if (event.key === 'End') next = visibleMonths.length - 1;
		else return;
		event.preventDefault();
		selectMonth(visibleMonths[next].month);
		await tick();
		svg?.querySelector<SVGGElement>(`[data-month-index="${next}"]`)?.focus();
	}

	interface RangeActionOptions {
		count: number;
		first: number;
		last: number;
		onChange: (first: number, last: number) => void;
	}

	function rangeBrush(node: SVGGElement, initial: RangeActionOptions) {
		let options = initial;
		const group = select(node);
		function moveBrush(first: number, last: number) {
			const step = (chartWidth - right - left) / Math.max(options.count, 1);
			group.call(brush.move, options.count ? [left + first * step, left + (last + 1) * step] : null);
		}
		const brush = brushX<unknown>()
			.extent([[left, 0], [chartWidth - right, overviewHeight]])
			.handleSize(14)
			.on('end', (event: D3BrushEvent<unknown>) => {
				if (!event.sourceEvent || !options.count) return;
				if (!event.selection) {
					options.onChange(0, options.count - 1);
					moveBrush(0, options.count - 1);
					return;
				}
				const [start, end] = event.selection;
				if (typeof start !== 'number' || typeof end !== 'number') return;
				const step = (chartWidth - right - left) / options.count;
				const first = Math.max(0, Math.min(options.count - 1, Math.floor((start - left) / step)));
				const last = Math.max(first, Math.min(options.count - 1, Math.ceil((end - left) / step) - 1));
				options.onChange(first, last);
				moveBrush(first, last);
			});
		group.call(brush);

		function update(next: RangeActionOptions) {
			options = next;
			moveBrush(options.first, options.last);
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

	function chartZoom(node: SVGSVGElement, initial: RangeActionOptions) {
		let options = initial;
		const svg = select(node);
		function syncTransform(first: number, last: number) {
			if (!options.count) return;
			const scale = scaleLinear().domain([0, options.count]).range([left, chartWidth - right]);
			const factor = options.count / (last - first + 1);
			const transform = zoomIdentity.translate(left - factor * scale(first), 0).scale(factor);
			svg.call(behavior.transform, transform);
		}
		const behavior = zoom<SVGSVGElement, unknown>()
			.extent([[left, top], [chartWidth - right, chartHeight - bottom]])
			.translateExtent([[left, top], [chartWidth - right, chartHeight - bottom]])
			.filter((event: Event) => event instanceof WheelEvent && (event.ctrlKey || event.metaKey))
			.wheelDelta((event: WheelEvent) => -event.deltaY * (event.deltaMode === 1 ? 0.05 : event.deltaMode ? 1 : 0.002))
			.on('end', (event: D3ZoomEvent<SVGSVGElement, unknown>) => {
				if (!event.sourceEvent || !options.count) return;
				const scale = scaleLinear().domain([0, options.count]).range([left, chartWidth - right]);
				const [start, end] = event.transform.rescaleX(scale).domain();
				const first = Math.max(0, Math.min(options.count - 1, Math.round(start)));
				const last = Math.max(first, Math.min(options.count - 1, Math.round(end) - 1));
				if (first !== options.first || last !== options.last) options.onChange(first, last);
			});
		svg.call(behavior);

		function update(next: RangeActionOptions) {
			options = next;
			behavior.scaleExtent([1, Math.max(1, options.count)]);
			syncTransform(options.first, options.last);
		}
		update(initial);
		return {
			update,
			destroy() {
				svg.on('.zoom', null);
				svg.interrupt();
			}
		};
	}
</script>

<section id="time-investment" class="editorial-chapter time-investment" aria-labelledby="time-heading">
	<div class="layout-shell time-investment__opening">
		<header class="editorial-header">
			<div>
				<p class="type-eyebrow chapter-kicker">Chapter 02 / Time in Motion</p>
				<h2 id="time-heading">A year,<br />month by month.</h2>
			</div>
			<p>
				Lifesteal? More like time steal. Follow the year from competitive League to casual Steam.
				Your selected months include {rangeRecords} recorded {platform === 'riot' ? 'matches' : 'sessions'}.
			</p>
		</header>

	</div>

	<div class="timeline" class:timeline--steam={platform === 'steam'}>
		<div class="timeline__stage">
			<div class="timeline__stage-heading">
				<div>
					<p class="type-eyebrow timeline__platform">{platform === 'riot' ? 'League of Legends' : 'Steam'}</p>
					<h3>
						{#if metric === 'duration'}
							{platform === 'riot' ? 'Recorded match time' : 'Recorded time with games running'}
						{:else}
							{platform === 'riot' ? 'Recorded matches' : 'Recorded sessions'}
						{/if}
					</h3>
				</div>
				{#if visibleMonths.length}
					<p class="timeline__window">Viewing {formatMonth(visibleMonths[0].month)} — {formatMonth(visibleMonths[visibleMonths.length - 1].month)}</p>
				{/if}
			</div>

			{#if series.length}
				<div class="timeline-controls">
					<label class="type-eyebrow">Timeline
						<select value={platform} onchange={(event) => selectPlatform(event.currentTarget.value === 'steam' ? 'steam' : 'riot')}>
							<option value="riot">League of Legends</option>
							<option value="steam">Steam</option>
						</select>
					</label>
					<label class="type-eyebrow">View
						<select bind:value={metric}>
							<option value="duration">Recorded duration</option>
							<option value="records">Matches or sessions</option>
						</select>
					</label>
					<label class="type-eyebrow" for="activity-month">Inspect a month
						<select id="activity-month" value={selectedMonth} onchange={(event) => selectMonthFromControl(event.currentTarget.value)}>
							{#each series as month (month.month)}<option value={month.month}>{formatMonth(month.month)}</option>{/each}
						</select>
					</label>
				</div>
				<p class="type-label">Your {platform === 'riot' ? 'champion' : 'game'}: {(platform === 'riot' ? championName : gameName) ?? 'all'}.
					<a href="#story-selection">Your view</a></p>
				<details class="timeline__settings" bind:open={settingsOpen}>
					<summary bind:this={settingsSummary}>Adjust period and zoom</summary>
					<div class="timeline__settings-panel">
						<p class="type-label">Select a range or drag the overview. Your months carry over to related chapters.</p>
						<div class="overview-scroll" aria-hidden="true">
							<svg viewBox={`0 0 ${chartWidth} ${overviewHeight + 20}`}>
								<line class="overview__baseline" x1={left} x2={chartWidth - right} y1={overviewHeight / 2} y2={overviewHeight / 2} />
								{#each series as month, index (month.month)}
									<line class="overview__tick" x1={left + (index + 0.5) * (chartWidth - right - left) / series.length}
										x2={left + (index + 0.5) * (chartWidth - right - left) / series.length} y1="17" y2="35" />
								{/each}
								<g class="overview__brush" use:rangeBrush={{ count: series.length, first: firstRangeIndex, last: lastRangeIndex, onChange: setRange }}></g>
							</svg>
						</div>
						<div class="range-controls">
							<label>From
								<select value={rangeStart} onchange={(event) => changeRangeStart(event.currentTarget.value)}>
									{#each series as month (month.month)}<option value={month.month}>{formatMonth(month.month)}</option>{/each}
								</select>
							</label>
							<label>Through
								<select value={rangeEnd} onchange={(event) => changeRangeEnd(event.currentTarget.value)}>
									{#each series as month (month.month)}<option value={month.month}>{formatMonth(month.month)}</option>{/each}
								</select>
							</label>
							<button type="button" onclick={() => setRange(0, series.length - 1)}>Reset selection</button>
						</div>
						<p class="type-label" aria-live="polite">
							{formatMonth(rangeStart)} — {formatMonth(rangeEnd)} · {rangeRecords} recorded {platform === 'riot' ? 'matches' : 'sessions'} · {duration(rangeSeconds)}
						</p>
						<div class="zoom-controls" role="group" aria-label="Timeline zoom">
							<button type="button" onclick={() => setView(firstRangeIndex, lastRangeIndex)}>Zoom to selection</button>
							<button type="button" onclick={() => resizeView(true)} disabled={firstViewIndex === lastViewIndex}>Zoom in</button>
							<button type="button" onclick={() => resizeView(false)} disabled={firstViewIndex === 0 && lastViewIndex === series.length - 1}>Zoom out</button>
							<button type="button" onclick={() => setView(0, series.length - 1)} disabled={firstViewIndex === 0 && lastViewIndex === series.length - 1}>Show all months</button>
						</div>
						<button type="button" onclick={async () => { settingsOpen = false; await tick(); settingsSummary?.focus(); }}>Show chart</button>
					</div>
				</details>
				<p class="interaction-hint">Select a month · swipe to explore</p>
				<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable chart.) -->
				<div class="chart-scroll" bind:this={chartScroll} role="region" aria-label="Monthly timeline; scroll horizontally" tabindex="0">
					<svg
						viewBox={`0 0 ${chartWidth} ${chartHeight}`}
						role="group"
						aria-label={`Monthly ${metric === 'duration' ? 'recorded duration in hours' : 'record count'}. Use arrow keys to navigate, or use the month selector.`}
						use:chartZoom={{ count: series.length, first: firstViewIndex, last: lastViewIndex, onChange: setView }}
					>
						{#key `${platform}-${metric}-${viewStart}-${viewEnd}`}
							<g in:fade={{ duration: reducedMotion ? 0 : 240 }}>
								<g aria-hidden="true" class="chart__axes">
									{#each y.ticks(4).filter((value) => metric === 'duration' || Number.isInteger(value)) as value (value)}
										<line x1={left} x2={chartWidth - right} y1={y(value)} y2={y(value)} />
										<text x={left - 10} y={y(value)} text-anchor="end" dominant-baseline="middle">
											{axisFormat(value)}
										</text>
									{/each}
									<text x={left} y="14">{metric === 'duration' ? 'hours' : platform === 'riot' ? 'matches' : 'sessions'}</text>
								</g>
								{#each visibleMonths as month, index (month.month)}
									{@const position = x(month.month)}
									{@const value = metricValue(month)}
									{#if position !== undefined}
										<g
											class="chart__month"
											role="button"
											tabindex={selected?.month === month.month || (!visibleMonths.some((item) => item.month === selectedMonth) && index === 0) ? 0 : -1}
											data-month-index={index}
											aria-label={monthLabel(month)}
											aria-pressed={selected?.month === month.month}
											onclick={() => selectMonth(month.month)}
											onkeydown={(event) => selectWithKeyboard(event, index, event.currentTarget.ownerSVGElement)}
										>
											<rect class="chart__hit" x={position} y={top} width={x.bandwidth()} height={chartHeight - bottom - top} />
											{#if value !== null}
												<rect
													class="chart__bar"
													class:active={selected?.month === month.month}
													class:outside={month.month < rangeStart || month.month > rangeEnd}
													x={position} y={y(value)} width={x.bandwidth()} height={y(0) - y(value)}
												/>
											{/if}
											{#if selected?.month === month.month}
												<line class="chart__selected" x1={position} x2={position + x.bandwidth()}
													y1={chartHeight - bottom + 4} y2={chartHeight - bottom + 4} />
											{/if}
										</g>
										{#if index % labelInterval === 0}
											<text class="chart__month-label" aria-hidden="true" x={position + x.bandwidth() / 2}
												y={chartHeight - bottom + 22} text-anchor="middle">{formatMonth(month.month)}</text>
										{/if}
									{/if}
								{/each}
							</g>
						{/key}
					</svg>
				</div>
				{#if selected}
					<p class="timeline__selection type-label" aria-live="polite">
						<strong>Selected: {formatMonth(selected.month)}</strong>
						{#if selected.month < rangeStart || selected.month > rangeEnd}(outside your range){/if}
						· {selected.recordCount} recorded {platform === 'riot' ? 'matches' : 'sessions'} · {duration(selected.durationSeconds)}
					</p>
				{/if}
			{:else}
				<p>No records to show here yet.</p>
			{/if}
		</div>

		<div class="layout-shell timeline__explore">
			{#if platform === 'riot'}
				<p class="type-label">All recorded match starts: {riotCoverage.firstMatchDateLocal} — {riotCoverage.lastMatchDateLocal}.</p>
			{:else}
				<p class="type-label">All recorded session starts: {steamCoverage.firstSessionDate} — {steamCoverage.lastSessionDate}.</p>
			{/if}

			{#if series.length}
				<div class="range-summary" aria-live="polite">
					<div>
						<p class="type-eyebrow">Your months / {formatMonth(rangeStart)} — {formatMonth(rangeEnd)}</p>
						<p class="range-summary__figure">{rangeRecords}</p>
						<p>{platform === 'riot' ? 'recorded matches' : 'recorded sessions'}</p>
					</div>
					<div>
						<p class="type-eyebrow">{platform === 'riot' ? 'Recorded match time' : 'Recorded time with games running'}</p>
						<p class="range-summary__duration">{duration(rangeSeconds)}</p>
					</div>
				</div>

			{/if}

			{#if selected}
				<div class="month-detail" aria-live="polite">
					<div>
						{#key `${platform}-${selected.month}-${selected.recordCount}`}
							<span class="selection-accent" aria-hidden="true"></span>
						{/key}
						<p class="type-eyebrow">Selected month / {formatMonth(selected.month)}</p>
						<p class="month-detail__value">{duration(selected.durationSeconds)}</p>
						<p>{selected.recordCount ? `${selected.recordCount} ${platform === 'riot' ? 'recorded matches' : 'recorded sessions'}` : 'No recorded starts this month.'}</p>
					</div>
				</div>
			{/if}

			{#if platform === 'steam'}
				{#if selected && selected.recordCount > selected.incompleteCount}
					<div class="distribution">
						<h4>How long were sessions? / {selected.month}</h4>
						<p class="type-label">Completed sessions, grouped by length. Swipe sideways to see more.</p>
						<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable chart.) -->
						<div class="chart-scroll" role="region" aria-label="Session distribution; scroll horizontally" tabindex="0">
							<svg viewBox={`0 0 ${chartWidth} 190`} role="img" aria-labelledby="distribution-title distribution-description">
								<title id="distribution-title">Completed Steam sessions by duration</title>
								<desc id="distribution-description">{bucketLabels.map((label, index) => `${label}: ${selected.durationBuckets[index]} sessions`).join('; ')}</desc>
								<line class="distribution__baseline" x1={left} x2={chartWidth - right} y1="145" y2="145" />
								{#each bucketLabels as label, index (label)}
									{@const position = bucketX(label)}
									{#if position !== undefined}
										<rect class="distribution__bar" x={position} y={bucketY(selected.durationBuckets[index])}
											width={bucketX.bandwidth()} height={bucketY(0) - bucketY(selected.durationBuckets[index])} />
										<text class="distribution__count" x={position + bucketX.bandwidth() / 2}
											y={bucketY(selected.durationBuckets[index]) - 7} text-anchor="middle">{selected.durationBuckets[index]}</text>
										<text class="chart__month-label" x={position + bucketX.bandwidth() / 2}
											y="168" text-anchor="middle">{label}</text>
									{/if}
								{/each}
							</svg>
						</div>
					</div>
				{/if}
			{/if}

			<details class="timeline__table">
				<summary>View monthly values as a table</summary>
				<div class="table-scroll">
					<table>
						<caption>{platform === 'riot' ? 'Recorded match time' : 'Recorded time with games running'} by start month.</caption>
						<thead><tr><th scope="col">Month</th><th scope="col">Records</th><th scope="col">Duration</th>
							{#if platform === 'steam'}<th scope="col">Missing end</th><th scope="col">Over {steamCoverage.longProcessThresholdSeconds / 3600} h</th>{/if}
						</tr></thead>
						<tbody>
							{#each series as month (month.month)}
								<tr><th scope="row">{month.month}</th><td>{month.recordCount || 'No records'}</td><td>{duration(month.durationSeconds)}</td>
									{#if platform === 'steam'}<td>{month.incompleteCount}</td><td>{month.longCount}</td>{/if}
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
			</details>
		</div>
	</div>
</section>

<style>
	.time-investment {
		padding-block: var(--space-chapter);
		border-block-end: var(--border-width) solid var(--color-border);
	}
	.time-investment__opening, .timeline__explore {
		display: grid;
		gap: var(--space-12);
	}
	.time-investment__opening h2 {
		max-width: 10ch;
		font-size: clamp(2.8rem, 6.4vw, 7.5rem);
		overflow-wrap: anywhere;
	}
	.time-investment__opening { margin-block-end: var(--space-12); }
	.timeline-controls, .range-controls, .zoom-controls {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		gap: var(--space-3);
	}
	.timeline-controls label { display: grid; gap: var(--space-2); min-width: 0; }
	button, select {
		max-width: 100%;
		min-height: 44px;
		padding: var(--space-3) var(--space-4);
		border: 1px solid var(--color-muted);
		background: transparent;
		color: var(--color-text);
		font: inherit;
	}
	button { overflow-wrap: anywhere; }
	select { background: var(--color-surface); }
	button:disabled { opacity: 0.5; }
	.timeline { --timeline-color: var(--color-lol); }
	.timeline--steam { --timeline-color: var(--color-steam); }
	.timeline__stage {
		position: relative;
		z-index: 1;
		display: grid;
		gap: var(--space-4);
		width: 100%;
		padding: var(--space-6) var(--page-gutter);
		background: var(--color-background);
		border-block: 1px solid var(--color-border);
	}
	.timeline__stage-heading {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		align-items: end;
		gap: var(--space-4);
	}
	.timeline__platform { color: var(--timeline-color); }
	.timeline__stage-heading h3 {
		margin-block-start: var(--space-2);
		font-size: clamp(1.6rem, 2.7vw, 3rem);
		line-height: 1.05;
	}
	.timeline__window, .chart__axes text, .chart__month-label, .distribution__count {
		font-family: var(--font-family-mono);
		font-size: 13px;
	}
	.timeline__window { color: var(--color-muted); }
	.timeline__selection strong { color: var(--color-text); }
	.timeline__explore { padding-block-start: var(--space-12); }
	.timeline__explore > * { min-width: 0; }
	.timeline__settings { position: relative; }
	.timeline__settings summary { width: fit-content; cursor: pointer; font-weight: var(--font-weight-semibold); }
	.timeline__settings-panel {
		position: absolute;
		z-index: 3;
		inset-block-start: calc(100% + var(--space-2));
		inset-inline-start: 0;
		width: min(100%, 52rem);
		max-height: min(60vh, 35rem);
		overflow-y: auto;
		padding: var(--space-4);
		border: 1px solid var(--color-border);
		background: var(--color-background);
		box-shadow: 0 1rem 2rem rgb(0 0 0 / .25);
	}
	.timeline__settings-panel > * + * { margin-block-start: var(--space-4); }
	.chart-scroll, .table-scroll, .overview-scroll {
		min-width: 0;
		max-width: 100%;
		overflow-x: auto;
		scrollbar-color: var(--color-muted) transparent;
		overscroll-behavior-inline: contain;
	}
	.chart-scroll svg, .overview-scroll svg {
		display: block;
		width: 100%;
		min-width: 56.25rem;
		max-width: none;
	}
	.chart__axes line, .distribution__baseline, .overview__baseline { stroke: var(--color-border); }
	.chart__axes text, .chart__month-label { fill: var(--color-muted); }
	.chart__month { cursor: pointer; }
	.chart__hit { fill: transparent; }
	.chart__month:focus-visible .chart__hit { stroke: var(--color-text); stroke-width: 2px; }
	.chart__bar, .distribution__bar { fill: var(--timeline-color); }
	.chart__bar { opacity: 0.9; pointer-events: none; transition: opacity var(--duration-fast) var(--ease-editorial); }
	.chart__bar.outside { opacity: 0.7; }
	.chart__bar.active, .chart__month:hover .chart__bar, .chart__month:focus-visible .chart__bar { opacity: 1; }
	.chart__selected { stroke: var(--color-text); stroke-width: 3px; }
	.overview__tick { stroke: var(--color-muted); stroke-width: 1; }
	.overview__brush :global(.selection) { fill: var(--timeline-color); fill-opacity: 0.25; stroke: var(--timeline-color); }
	.overview__brush :global(.handle) { fill: var(--timeline-color); fill-opacity: 1; }
	.range-controls label { display: grid; gap: var(--space-2); }
	.range-controls label { font-size: var(--font-size-label); font-weight: var(--font-weight-semibold); }
	.range-summary, .month-detail {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: var(--space-6);
		padding-block: var(--space-6);
		border-block: 1px solid var(--color-border);
	}
	.range-summary > div, .month-detail > * { max-width: 42ch; }
	.range-summary__figure, .range-summary__duration, .month-detail__value {
		margin-block: var(--space-2);
		font-family: var(--font-family-mono);
		font-variant-numeric: tabular-nums;
	}
	.range-summary__figure { color: var(--timeline-color); font-size: clamp(3rem, 6vw, 6rem); line-height: 1; }
	.range-summary__duration, .month-detail__value { font-size: var(--font-size-subheading); }
	.month-detail { padding-inline-start: var(--space-4); border-inline-start: 2px solid var(--timeline-color); }
	.distribution { display: grid; gap: var(--space-4); }
	.distribution h4 { font-size: var(--font-size-body); }
	.distribution__count { fill: var(--color-text); }
	.timeline__table summary { width: fit-content; cursor: pointer; font-weight: var(--font-weight-semibold); }
	table { width: 100%; margin-block-start: var(--space-4); border-collapse: collapse; text-align: start; font-variant-numeric: tabular-nums; }
	caption { margin-block-end: var(--space-3); color: var(--color-muted); text-align: start; }
	th, td { padding: var(--space-3); border-block-end: 1px solid var(--color-border); text-align: start; white-space: nowrap; }
	@media (hover: none), (pointer: coarse) {
		.overview-scroll { display: none; }
	}
	@media (max-width: 48rem) {
		.timeline-controls { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }
		.timeline-controls select { width: 100%; min-width: 0; padding-inline: var(--space-2); }
	}
</style>
