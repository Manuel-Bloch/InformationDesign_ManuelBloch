<script lang="ts">
	import { arc, max, scaleLinear } from 'd3';
	import { tick } from 'svelte';
	import type { RhythmRecord } from '../../data/gaming-rhythm';
	import type { MonthRange, Platform } from '../../data/story-selection';
	import { kineticText, magneticButton } from '../../motion';
	import { revealInline } from '../../scroll-reveal';

	interface Props {
		riot: number[][];
		steam: number[][];
		records: { riot: RhythmRecord[]; steam: RhythmRecord[] };
		platform: Platform;
		championName: string | undefined;
		gameName: string | undefined;
		riotRange: MonthRange | null;
		steamRange: MonthRange | null;
		riotCoverage: { firstMatchDateLocal: string; lastMatchDateLocal: string };
		steamCoverage: { firstSessionDate: string; lastSessionDate: string };
	}

	interface Cell {
		weekday: number;
		hour: number;
		count: number;
	}

	let { riot, steam, records, riotCoverage, steamCoverage, platform = $bindable(),
		championName, gameName, riotRange, steamRange }: Props = $props();
	let weekday = $state(0);
	let hour = $state(0);
	let hovered = $state<Cell | null>(null);
	let chartScroll = $state<HTMLDivElement>();

	const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
	const hours = Array.from({ length: 24 }, (_, index) => index);
	const anglePerHour = (2 * Math.PI) / 24;
	const ringStart = 132;
	const ringStep = 29;
	const sector = arc<unknown, { innerRadius: number; outerRadius: number; startAngle: number; endAngle: number }>();

	let grid = $derived(platform === 'riot' ? riot : steam);
	let cells = $derived(
		grid.flatMap((row, day) => row.map((count, startHour) => ({
			weekday: day,
			hour: startHour,
			count
		})))
	);
	let maximum = $derived(max(cells, (cell) => cell.count) ?? 0);
	let peakCells = $derived(cells.filter((cell) => maximum > 0 && cell.count === maximum));
	let intensity = $derived(
		scaleLinear().domain([0, Math.max(maximum, 1)]).range([0.1, 1]).clamp(true)
	);
	let selected = $derived(cells[weekday * 24 + hour]);
	let matchingRecords = $derived(
		records[platform]
			.filter((record) => record.weekday === weekday && record.hour === hour)
			.sort((a, b) => b.date.localeCompare(a.date) || a.name.localeCompare(b.name))
	);
	let currentRange = $derived(platform === 'riot' ? riotRange : steamRange);

	$effect(() => {
		platform;
		weekday = 0;
		hour = 0;
		hovered = null;
	});

	function arcPath(innerRadius: number, outerRadius: number, startAngle: number, endAngle: number): string {
		const path = sector({ innerRadius, outerRadius, startAngle, endAngle });
		if (!path) throw new Error('Unable to generate a rhythm clock segment.');
		return path;
	}

	function cellPath(cell: Cell): string {
		const inner = ringStart + cell.weekday * ringStep;
		return arcPath(inner, inner + 27, cell.hour * anglePerHour + 0.008, (cell.hour + 1) * anglePerHour - 0.008);
	}

	function hourX(value: number): number {
		return Math.sin((value + 0.5) * anglePerHour) * 370;
	}

	function hourY(value: number): number {
		return -Math.cos((value + 0.5) * anglePerHour) * 370;
	}

	function hourRange(value: number): string {
		const label = String(value).padStart(2, '0');
		return `${label}:00–${label}:59`;
	}

	function recordLabel(count: number): string {
		const unit = platform === 'riot' ? 'recorded match start' : 'recorded session start';
		return `${count} ${unit}${count === 1 ? '' : 's'}`;
	}

	function cellLabel(cell: Cell): string {
		const zone = 'Europe/Berlin';
		return `${weekdays[cell.weekday]}, ${hourRange(cell.hour)}, ${zone}: ${recordLabel(cell.count)}`;
	}

	function selectPlatform(next: 'riot' | 'steam') {
		if (platform === next) return;
		platform = next;
		weekday = 0;
		hour = 0;
		hovered = null;
	}

	function selectCell(cell: Cell) {
		weekday = cell.weekday;
		hour = cell.hour;
	}

	async function revealSelectedCell() {
		await tick();
		revealInline(chartScroll, chartScroll?.querySelector('.clock__cell--selected'));
	}

	function activate(event: KeyboardEvent, action: () => void) {
		if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			action();
		}
	}

	async function navigateCell(event: KeyboardEvent, cell: Cell, svg: SVGSVGElement | null) {
		let nextDay = cell.weekday;
		let nextHour = cell.hour;
		switch (event.key) {
			case 'ArrowRight':
				nextHour = Math.min(23, nextHour + 1);
				break;
			case 'ArrowLeft':
				nextHour = Math.max(0, nextHour - 1);
				break;
			case 'ArrowDown':
				nextDay = Math.min(6, nextDay + 1);
				break;
			case 'ArrowUp':
				nextDay = Math.max(0, nextDay - 1);
				break;
			case 'Home':
				nextHour = 0;
				break;
			case 'End':
				nextHour = 23;
				break;
			case 'Enter':
			case ' ':
				event.preventDefault();
				selectCell(cell);
				return;
			default:
				return;
		}

		event.preventDefault();
		weekday = nextDay;
		hour = nextHour;
		await tick();
		svg?.querySelector<SVGGElement>(`[data-cell-index="${nextDay * 24 + nextHour}"]`)?.focus();
	}
</script>

<section id="gaming-rhythm" class="editorial-chapter gaming-rhythm" aria-labelledby="rhythm-heading">
	<div class="layout-shell gaming-rhythm__inner">
		<header class="editorial-header rhythm-intro">
			<div>
				<p class="type-eyebrow chapter-kicker">Chapter 04 / When We Play</p>
				<h2 id="rhythm-heading" use:kineticText>Every hour has a story.</h2>
			</div>
			<p>
				Competitive League and casual Steam, each with its own rhythm.
				{#if peakCells.length}
					Most recorded starts: {weekdays[peakCells[0].weekday]}, {hourRange(peakCells[0].hour)}
					({maximum} {maximum === 1 ? 'start' : 'starts'}{peakCells.length > 1 ? `, tied with ${peakCells.length - 1} other ${peakCells.length === 2 ? 'time' : 'times'}` : ''}).
				{:else}
					No recorded starts in your current view.
				{/if}
			</p>
		</header>

		<div class="rhythm" class:rhythm--steam={platform === 'steam'}>
			<div class="rhythm__heading">
				<div>
					<p class="type-eyebrow rhythm__platform">
						{platform === 'riot' ? 'League of Legends' : 'Steam'} / 24-hour clock
					</p>
					<h3>{platform === 'riot' ? 'Match starts' : 'Session starts'}</h3>
					{#if platform === 'riot'}
						<p class="type-label">
							All recorded match starts: {riotCoverage.firstMatchDateLocal} — {riotCoverage.lastMatchDateLocal}.
						</p>
					{:else}
						<p class="type-label">
							All recorded session starts: {steamCoverage.firstSessionDate} — {steamCoverage.lastSessionDate}.
						</p>
					{/if}
				</div>
				<div class="rhythm-controls">
					<div>
						<p class="type-eyebrow" id="rhythm-platform-label">Choose a world</p>
						<div class="platform-controls" role="group" aria-labelledby="rhythm-platform-label">
							<button type="button" class:active={platform === 'riot'} aria-pressed={platform === 'riot'} use:magneticButton
								onclick={() => selectPlatform('riot')}><span data-magnetic-label>League of Legends</span></button>
							<button type="button" class:active={platform === 'steam'} aria-pressed={platform === 'steam'} use:magneticButton
								onclick={() => selectPlatform('steam')}><span data-magnetic-label>Steam</span></button>
						</div>
					</div>
				</div>
				<div class="rhythm__selectors">
					<label class="type-eyebrow">
						Weekday
						<select bind:value={weekday} onchange={revealSelectedCell}>
							{#each weekdays as name, index (name)}
								<option value={index}>{name}</option>
							{/each}
						</select>
					</label>
					<label class="type-eyebrow">
						Hour
						<select bind:value={hour} onchange={revealSelectedCell}>
							{#each hours as value (value)}
								<option value={value}>{hourRange(value)}</option>
							{/each}
						</select>
					</label>
				</div>
			</div>
			<p class="type-label">
				{platform === 'riot' ? 'Champion' : 'Game'}: {(platform === 'riot' ? championName : gameName) ?? 'all'} /
				months: {currentRange ? `${currentRange.start}–${currentRange.end}` : 'all'} /
				{records[platform].length} recorded starts.
				<a href="#story-selection">Your view</a>
			</p>

			<div class="rhythm__composition">
				<div class="rhythm__visual">
					<p class="interaction-hint">Select a day and hour · swipe to explore</p>
					<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable clock.) -->
					<div class="rhythm__scroll" bind:this={chartScroll} role="region" aria-label="Radial clock; scroll horizontally" tabindex="0">
						<svg viewBox="-410 -410 820 880" role="group" aria-label="Weekday and hour radial clock">
							<circle class="clock__orbit" r="345" aria-hidden="true" />
							<circle class="clock__orbit clock__orbit--outer" r="397" aria-hidden="true" />

							{#each cells as cell (cell.weekday * 24 + cell.hour)}
								<g
									class="clock__cell"
									class:clock__cell--selected={weekday === cell.weekday && hour === cell.hour}
									role="button"
									tabindex={weekday === cell.weekday && hour === cell.hour ? 0 : -1}
									data-cell-index={cell.weekday * 24 + cell.hour}
									aria-label={cellLabel(cell)}
									aria-pressed={weekday === cell.weekday && hour === cell.hour}
									onpointerenter={(event) => {
										if (event.pointerType === 'mouse') hovered = cell;
									}}
									onpointerleave={() => (hovered = null)}
									onfocus={() => {
										hovered = null;
										selectCell(cell);
									}}
									onclick={() => selectCell(cell)}
									onkeydown={(event) => navigateCell(event, cell, event.currentTarget.ownerSVGElement)}
								>
									<title>{cellLabel(cell)}</title>
									<path d={cellPath(cell)} fill-opacity={intensity(cell.count)} />
								</g>
							{/each}

							<g class="clock__hours" aria-label="Select an hour">
								{#each hours as value (value)}
									<g
										class="clock__hour"
										class:clock__hour--selected={hour === value}
										transform={`translate(${hourX(value)}, ${hourY(value)})`}
										role="button"
										tabindex="0"
										aria-label={`Select ${hourRange(value)}`}
										aria-pressed={hour === value}
										onclick={() => (hour = value)}
										onkeydown={(event) => activate(event, () => (hour = value))}
									>
										<circle r="16" />
										<text text-anchor="middle" dominant-baseline="central">{String(value).padStart(2, '0')}</text>
									</g>
								{/each}
							</g>

							<g class="clock__platforms" aria-label="Select a platform">
								<g class="clock__platform clock__platform--riot" class:clock__platform--active={platform === 'riot'}
									role="button" tabindex="0" aria-label="Select League of Legends"
									aria-pressed={platform === 'riot'} onclick={() => selectPlatform('riot')}
									onkeydown={(event) => activate(event, () => selectPlatform('riot'))}>
									<path d={arcPath(0, 110, Math.PI, 2 * Math.PI)} />
									<text x="-46" y="-3" text-anchor="middle">LOL</text>
									<text class="clock__platform-caption" x="-46" y="18" text-anchor="middle">MATCHES</text>
								</g>
								<g class="clock__platform clock__platform--steam" class:clock__platform--active={platform === 'steam'}
									role="button" tabindex="0" aria-label="Select Steam"
									aria-pressed={platform === 'steam'} onclick={() => selectPlatform('steam')}
									onkeydown={(event) => activate(event, () => selectPlatform('steam'))}>
									<path d={arcPath(0, 110, 0, Math.PI)} />
									<text x="46" y="-3" text-anchor="middle">STEAM</text>
									<text class="clock__platform-caption" x="46" y="18" text-anchor="middle">SESSIONS</text>
								</g>
							</g>

							<g class="clock__days" aria-label="Select a weekday">
								{#each weekdays as name, index (name)}
									<g
										class="clock__day"
										class:clock__day--selected={weekday === index}
										transform={`translate(${-399 + index * 114}, 412)`}
										role="button"
										tabindex="0"
										aria-label={`Select ${name}, ring ${index + 1} from the center`}
										aria-pressed={weekday === index}
										onclick={() => (weekday = index)}
										onkeydown={(event) => activate(event, () => (weekday = index))}
									>
										<rect width="108" height="42" />
										<text x="54" y="26" text-anchor="middle">{index + 1} / {name.slice(0, 3).toUpperCase()}</text>
									</g>
								{/each}
							</g>
						</svg>
					</div>
					<p class="rhythm__quick-selection" aria-hidden="true">
						<strong>{weekdays[weekday]} · {hourRange(hour)}</strong> / {recordLabel(selected.count)}
					</p>
					<p class="rhythm__hover type-label">
						{hovered ? cellLabel(hovered) : 'Ring 1 is Monday; ring 7 is Sunday. 00 begins at the top, then hours run clockwise.'}
					</p>
				</div>

				<aside class="rhythm__inspector">
					<div class="rhythm__detail" aria-live="polite">
						{#key `${platform}-${weekday}-${hour}-${selected.count}`}
							<span class="selection-accent" aria-hidden="true"></span>
						{/key}
						<p class="type-eyebrow">Selected weekday and hour</p>
						<p class="rhythm__detail-title">{weekdays[weekday]}<br />{hourRange(hour)}</p>
						<p class="rhythm__count">{selected.count}</p>
						<p>{recordLabel(selected.count)} (Europe/Berlin).</p>
					</div>
					<div class="rhythm__legend">
						<p class="type-eyebrow">Reading the clock</p>
						<p>Deeper color means more recorded starts. Each ring is a day.</p>
						<div class="rhythm__scale" aria-label={`Intensity scale from 0 to ${maximum} recorded starts`}>
							<span>0</span>
							<span class="rhythm__swatch" style:opacity="0.1"></span>
							<span class="rhythm__swatch" style:opacity="0.35"></span>
							<span class="rhythm__swatch" style:opacity="0.65"></span>
							<span class="rhythm__swatch" style:opacity="1"></span>
							<span>{maximum} max</span>
						</div>
					</div>
					<div class="rhythm__records" aria-labelledby="rhythm-records-heading">
						<h4 id="rhythm-records-heading">
							{platform === 'riot' ? 'Matching matches' : 'Matching sessions'}
						</h4>
						<p class="type-label">Starts are shown by day and hour.</p>
						{#if matchingRecords.length}
							<ol>
								{#each matchingRecords as record}
									<li>
										<time datetime={record.date}>{record.date}</time>
										<span>{record.mode ? `${record.name} / ${record.mode}` : record.name}</span>
									</li>
								{/each}
							</ol>
						{:else}
							<p>No recorded starts in this selection.</p>
						{/if}
					</div>
				</aside>
			</div>

			<details class="rhythm__table">
				<summary>View all weekday and hour counts as a table</summary>
				<div class="rhythm__table-scroll">
					<table>
						<caption>
							{platform === 'riot' ? 'Match starts' : 'Session starts'}, Europe/Berlin.
						</caption>
						<thead>
							<tr>
								<th scope="col">Weekday / hour</th>
								{#each hours as value (value)}
									<th scope="col">{String(value).padStart(2, '0')}</th>
								{/each}
							</tr>
						</thead>
						<tbody>
							{#each weekdays as name, day (name)}
								<tr>
									<th scope="row">{name}</th>
									{#each hours as value (value)}
										<td>{grid[day][value]}</td>
									{/each}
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
	.gaming-rhythm {
		border-block-end: var(--border-width) solid var(--color-border);
	}

	.rhythm-intro h2 {
		max-width: 9ch;
		font-size: clamp(2.8rem, 6.6vw, 7.5rem);
		overflow-wrap: anywhere;
	}

	.gaming-rhythm__inner,
	.rhythm {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: clamp(var(--space-12), 6vw, var(--space-16));
	}

	.rhythm {
		--clock-color: var(--color-lol);
		gap: var(--space-8);
		padding-block-start: var(--space-8);
		border-block-start: var(--border-width) solid var(--color-border);
	}

	.rhythm--steam {
		--clock-color: var(--color-steam);
	}

	.rhythm-controls,
	.rhythm__heading {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: var(--space-6);
	}

	.platform-controls {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-2);
		margin-block-start: var(--space-3);
	}

	.platform-controls button {
		padding: var(--space-3) var(--space-4);
		border: var(--border-width) solid var(--color-border);
		background: transparent;
		color: var(--color-text);
		font-weight: var(--font-weight-semibold);
	}

	.platform-controls button.active {
		border-color: var(--color-text);
		background: var(--color-text);
		color: var(--color-background);
	}

	.rhythm__platform {
		color: var(--clock-color);
	}

	.rhythm__heading h3 {
		margin-block: var(--space-2) var(--space-3);
		font-size: clamp(1.7rem, 3vw, 3.25rem);
		line-height: 1.05;
	}

	.rhythm__selectors {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-4);
	}

	.rhythm__selectors label {
		display: grid;
		gap: var(--space-2);
		min-width: 0;
		max-width: 100%;
	}

	.rhythm__selectors select {
		min-width: min(9rem, 100%);
		max-width: 100%;
		padding: var(--space-3);
		border: var(--border-width) solid var(--color-muted);
		background: var(--color-surface);
	}

	.rhythm__composition {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: var(--space-8);
	}

	.rhythm__visual,
	.rhythm__inspector,
	.rhythm__legend,
	.rhythm__records,
	.rhythm__detail {
		display: grid;
		align-content: start;
		gap: var(--space-3);
		min-width: 0;
	}

	.rhythm__inspector {
		gap: var(--space-8);
	}

	.rhythm__scroll,
	.rhythm__table-scroll {
		min-width: 0;
		max-width: 100%;
		overflow-x: auto;
		scrollbar-color: var(--color-muted) transparent;
		overscroll-behavior-inline: contain;
	}

	.rhythm__scroll svg {
		display: block;
		width: 100%;
		min-width: 44rem;
		max-width: none;
	}
	.rhythm__quick-selection {
		position: sticky;
		bottom: 0;
		z-index: 1;
		padding: var(--space-3);
		background: var(--color-background);
		border-block: var(--border-width) solid var(--color-border);
		font-size: var(--font-size-label);
	}

	.clock__orbit {
		fill: none;
		stroke: var(--color-border);
		stroke-width: 1;
		pointer-events: none;
	}

	.clock__orbit--outer {
		stroke-dasharray: 1 8;
	}

	.clock__cell,
	.clock__hour,
	.clock__day,
	.clock__platform {
		cursor: pointer;
	}

	.clock__cell path {
		fill: var(--clock-color);
		stroke: var(--color-background);
		stroke-width: 1;
		transition: stroke var(--duration-fast) var(--ease-editorial);
	}

	.clock__cell--selected path,
	.clock__cell:focus-visible path,
	.clock__cell:hover path {
		stroke: var(--color-text);
		stroke-width: 3;
	}

	.clock__cell:focus-visible,
	.clock__hour:focus-visible,
	.clock__day:focus-visible,
	.clock__platform:focus-visible {
		outline: none;
	}

	.clock__hour circle,
	.clock__day rect {
		fill: transparent;
		stroke: transparent;
	}

	.clock__hour text,
	.clock__day text {
		fill: var(--color-text);
		font-family: var(--font-family-mono);
		font-size: 15px;
		pointer-events: none;
	}

	.clock__hour--selected circle,
	.clock__day--selected rect {
		fill: var(--color-text);
	}

	.clock__hour--selected text,
	.clock__day--selected text {
		fill: var(--color-background);
	}

	.clock__hour:focus-visible circle,
	.clock__day:focus-visible rect,
	.clock__platform:focus-visible path {
		stroke: var(--color-text);
		stroke-width: 3;
	}

	.clock__platform path {
		fill: var(--color-surface);
		stroke: var(--color-border);
		stroke-width: 1;
	}

	.clock__platform--riot.clock__platform--active path {
		fill: var(--color-lol);
	}

	.clock__platform--steam.clock__platform--active path {
		fill: var(--color-steam);
	}

	.clock__platform text {
		fill: var(--color-text);
		font-family: var(--font-family-display);
		font-size: 19px;
		font-weight: var(--font-weight-bold);
		pointer-events: none;
	}

	.clock__platform--active text {
		fill: var(--color-surface);
	}

	.clock__platform .clock__platform-caption {
		font-family: var(--font-family-mono);
		font-size: 10px;
		font-weight: var(--font-weight-regular);
	}

	.rhythm__hover {
		min-height: 2.8em;
	}

	.rhythm__scale {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--space-2);
		font-family: var(--font-family-mono);
		font-size: var(--font-size-label);
	}

	.rhythm__swatch {
		width: 1.25rem;
		height: 1.25rem;
		background: var(--clock-color);
	}

	.rhythm__detail {
		padding-block: var(--space-6);
		border-block: var(--border-width) solid var(--color-border);
	}

	.rhythm__detail-title {
		font-family: var(--font-family-display);
		font-size: var(--font-size-subheading);
		font-weight: var(--font-weight-bold);
		line-height: var(--line-height-heading);
	}

	.rhythm__count {
		color: var(--clock-color);
		font-family: var(--font-family-mono);
		font-size: var(--font-size-stat);
		line-height: 1;
	}

	.rhythm__records ol {
		display: grid;
		gap: var(--space-3);
		max-height: 24rem;
		margin: 0;
		padding: 0;
		overflow-y: auto;
		list-style: none;
	}

	.rhythm__records li {
		display: grid;
		gap: var(--space-1);
		padding-block-end: var(--space-3);
		border-block-end: var(--border-width) solid var(--color-border);
		overflow-wrap: anywhere;
	}

	.rhythm__records time {
		font-family: var(--font-family-mono);
		font-size: var(--font-size-label);
	}

	.rhythm__table summary {
		width: fit-content;
		cursor: pointer;
		font-weight: var(--font-weight-semibold);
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
		white-space: nowrap;
	}

	@media (min-width: 64rem) {
		.rhythm__quick-selection { display: none; }
		.rhythm__composition {
			grid-template-columns: minmax(0, 2fr) minmax(16rem, 1fr);
			align-items: start;
		}
		.rhythm__inspector {
			position: sticky;
			top: var(--space-6);
		}
	}
	@media (max-width: 48rem) {
		.rhythm__selectors { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); width: 100%; }
		.rhythm__selectors select { min-width: 0; width: 100%; }
		.rhythm__scroll svg { min-width: 32rem; }
	}
</style>
