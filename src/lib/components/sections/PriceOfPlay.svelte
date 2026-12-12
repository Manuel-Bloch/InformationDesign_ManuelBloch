<script lang="ts">
	import { format, max, scaleBand, scaleLinear } from 'd3';
	import { tick } from 'svelte';
	import type { SpendingMonth } from '../../data/price-of-play';
	import { formatMonth } from '../../data/format';
	import { kineticText } from '../../motion';
	import { revealInline } from '../../scroll-reveal';

	interface Props {
		months: SpendingMonth[];
	}

	type Metric = 'spending' | 'transactions';
	let { months }: Props = $props();
	let currencyFilter = $state<string | undefined>(undefined);
	let typeFilter = $state('all');
	let selectedMonth = $state<string | undefined>(undefined);
	let metric = $state<Metric>('spending');
	let yearFilter = $state('all');
	let chartScroll = $state<HTMLDivElement>();

	const left = 75;
	const right = 25;
	const primaryTop = 42;
	const primaryBottom = 235;
	const secondaryTop = 285;
	const secondaryBottom = 375;
	const height = 425;
	const axisFormat = format(',.2~f');

	let entries = $derived(months.flatMap((month) => month.entries));
	let currencies = $derived.by(() => {
		const counts = new Map<string, number>();
		for (const entry of entries) {
			counts.set(entry.currency, (counts.get(entry.currency) ?? 0) + entry.transactionCount);
		}
		return [...counts].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'en'));
	});
	let types = $derived([...new Set(entries.map((entry) => entry.transactionType))].sort());
	let years = $derived([...new Set(months.map((month) => month.month.slice(0, 4)))]);
	let currency = $derived(currencyFilter ?? currencies[0]?.[0]);
	let series = $derived(
		months.map((month) => {
			const breakdown = month.entries.filter((entry) => entry.currency === currency);
			const selectedEntries = breakdown.filter(
				(entry) => typeFilter === 'all' || entry.transactionType === typeFilter
			);
			return {
				month: month.month,
				breakdown,
				minorUnits: selectedEntries.length ? selectedEntries.reduce((sum, entry) => sum + entry.totalMinorUnits, 0) : null,
				count: selectedEntries.length ? selectedEntries.reduce((sum, entry) => sum + entry.transactionCount, 0) : null
			};
		})
	);
	let selected = $derived(series.find((month) => month.month === selectedMonth) ?? series[0]);
	let visible = $derived(yearFilter === 'all' ? series : series.filter((month) => month.month.startsWith(`${yearFilter}-`)));
	let totalMinorUnits = $derived(series.reduce((sum, month) => sum + (month.minorUnits ?? 0), 0));
	let totalCount = $derived(series.reduce((sum, month) => sum + (month.count ?? 0), 0));
	let chartWidth = $derived(Math.max(900, left + right + visible.length * 32));
	let x = $derived(
		scaleBand<string>()
			.domain(visible.map((month) => month.month))
			.range([left, chartWidth - right])
			.padding(0.25)
	);
	let spendingY = $derived(
		scaleLinear()
			.domain([0, Math.max((max(visible, (month) => month.minorUnits ?? 0) ?? 0) / 100, 1)])
			.nice(4)
			.range(metric === 'spending' ? [primaryBottom, primaryTop] : [secondaryBottom, secondaryTop])
	);
	let countY = $derived(
		scaleLinear()
			.domain([0, Math.max(max(visible, (month) => month.count ?? 0) ?? 0, 1)])
			.nice(4)
			.range(metric === 'transactions' ? [primaryBottom, primaryTop] : [secondaryBottom, secondaryTop])
	);
	let primaryY = $derived(metric === 'spending' ? spendingY : countY);
	let secondaryY = $derived(metric === 'spending' ? countY : spendingY);

	function typeLabel(type: string): string {
		if (type === 'purchase') return 'Purchase';
		if (type === 'in_game_purchase') return 'In-game purchase';
		return type;
	}

	function money(minorUnits: number): string {
		if (!currency) throw new Error('Cannot format spending without a selected currency.');
		return new Intl.NumberFormat('en', {
			style: 'currency',
			currency,
			currencyDisplay: 'code'
		}).format(minorUnits / 100);
	}

	function monthLabel(month: (typeof series)[number]): string {
		if (month.minorUnits === null || month.count === null) return `${formatMonth(month.month)}: no matching purchases recorded`;
		return `${formatMonth(month.month)}: ${money(month.minorUnits)}, ${month.count} recorded ${month.count === 1 ? 'transaction' : 'transactions'}`;
	}

	function selectMonth(month: string) {
		selectedMonth = month;
		if (yearFilter !== 'all' && !month.startsWith(`${yearFilter}-`)) yearFilter = month.slice(0, 4);
	}

	function selectYear(year: string) {
		yearFilter = year;
		if (year !== 'all' && selected && !selected.month.startsWith(`${year}-`)) {
			selectedMonth = series.find((month) => month.month.startsWith(`${year}-`))?.month;
		}
	}

	async function revealSelectedMonth() {
		await tick();
		revealInline(chartScroll, chartScroll?.querySelector('.price__month[aria-pressed="true"]'));
	}

	async function navigateMonth(event: KeyboardEvent, index: number, svg: SVGSVGElement | null) {
		let next: number;
		if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % visible.length;
		else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + visible.length) % visible.length;
		else if (event.key === 'Home') next = 0;
		else if (event.key === 'End') next = visible.length - 1;
		else if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			selectMonth(visible[index].month);
			return;
		} else return;
		event.preventDefault();
		selectMonth(visible[next].month);
		await tick();
		svg?.querySelector<SVGGElement>(`[data-month="${visible[next].month}"]`)?.focus();
	}
</script>

<section id="price-of-play" class="editorial-chapter price" aria-labelledby="price-heading">
	<div class="layout-shell price__inner">
		<header class="editorial-header price__intro">
			<div>
				<p class="type-eyebrow chapter-kicker">Chapter 06 / The Price of Play</p>
				<h2 id="price-heading" use:kineticText>The Steam spend.</h2>
			</div>
			<p>
				On the casual side, follow recorded Steam purchases through the year, month by month.
			</p>
		</header>

		{#if months.length > 0 && currency && selected}
			<div class="price__summary">
				<div class="price__headline-stat">
					<p class="type-eyebrow price__steam">Recorded Steam spending / {currency}</p>
					<p class="price__total" aria-live="polite">
						{#key `${currency}-${typeFilter}`}
							<span class="price__metric-reveal">{money(totalMinorUnits)}</span>
						{/key}
					</p>
					<p>{totalCount} {totalCount === 1 ? 'transaction' : 'transactions'} / {typeFilter === 'all' ? 'all types combined' : typeLabel(typeFilter)}</p>
				</div>
				<p class="type-label price__coverage">{formatMonth(months[0].month)} — {formatMonth(months[months.length - 1].month)} / {currency}</p>
			</div>

			<div class="price__chart">
				<div class="price__chart-heading">
					<div>
						<p class="type-eyebrow price__steam">The purchase timeline / {currency}</p>
						<h3>The year<br />in purchases.</h3>
					</div>
					<p class="type-label">
						Each mark shows a month's total.
					</p>
				</div>

				<div class="price__controls">
					<label class="type-eyebrow">
						Currency
						<select bind:value={currencyFilter}>
							{#each currencies as [code, count] (code)}
								<option value={code}>{code} / {count} {count === 1 ? 'transaction' : 'transactions'}</option>
							{/each}
						</select>
					</label>
					<label class="type-eyebrow">
						Purchase type
						<select bind:value={typeFilter}>
							<option value="all">All types combined</option>
							{#each types as type (type)}<option value={type}>{typeLabel(type)}</option>{/each}
						</select>
					</label>
					<label class="type-eyebrow">
						Inspect a month
						<select value={selected.month} onchange={(event) => { selectMonth(event.currentTarget.value); revealSelectedMonth(); }}>
							{#each series as month (month.month)}<option value={month.month}>{formatMonth(month.month)}</option>{/each}
						</select>
					</label>
					<label class="type-eyebrow">
						Year
						<select value={yearFilter} onchange={(event) => { selectYear(event.currentTarget.value); revealSelectedMonth(); }}>
							<option value="all">All recorded months</option>
							{#each years as year (year)}<option value={year}>{year}</option>{/each}
						</select>
					</label>
					<label class="type-eyebrow">Show me
						<select bind:value={metric}>
							<option value="spending">Spending</option>
							<option value="transactions">Transactions</option>
						</select>
					</label>
				</div>
				<p class="type-label" aria-live="polite">Full-year selection: {money(totalMinorUnits)} · {totalCount} {totalCount === 1 ? 'transaction' : 'transactions'}.</p>
				<p class="interaction-hint">Select a month · swipe to explore</p>
				<p class="type-label">The smaller track shows the other measure. The headline covers the full year.</p>

				<div class="price__visual">
				<!-- svelte-ignore a11y_no_noninteractive_tabindex (Keyboard access to the scrollable chart.) -->
				<div class="price__scroll" bind:this={chartScroll} role="region" aria-label="Monthly purchase timeline; scroll horizontally" tabindex="0">
					<svg
						viewBox={`0 0 ${chartWidth} ${height}`}
						style={`min-width: ${chartWidth}px`}
						role="group"
						aria-label={`Monthly ${metric === 'spending' ? 'spending and transaction counts' : 'transaction counts and spending'}. Use arrow keys to navigate months.`}
					>
						{#key `${currency}-${typeFilter}-${metric}-${yearFilter}`}
							<g class="price__plot">
								<g class="price__axes" aria-hidden="true">
									<text x={left} y="19">{metric === 'spending' ? `Spending / ${currency}` : 'Transactions'}</text>
									{#each primaryY.ticks(4).filter((value) => metric === 'spending' || Number.isInteger(value)) as value (value)}
										<line x1={left} x2={chartWidth - right} y1={primaryY(value)} y2={primaryY(value)} />
										<text x={left - 10} y={primaryY(value)} text-anchor="end" dominant-baseline="middle">
											{metric === 'spending' ? axisFormat(value) : value}
										</text>
									{/each}
									<text x={left} y="270">{metric === 'spending' ? 'Transactions' : `Spending / ${currency}`}</text>
									{#each secondaryY.ticks(3).filter((value) => metric !== 'spending' || Number.isInteger(value)) as value (value)}
										<line x1={left} x2={chartWidth - right} y1={secondaryY(value)} y2={secondaryY(value)} />
										<text x={left - 10} y={secondaryY(value)} text-anchor="end" dominant-baseline="middle">
											{metric === 'spending' ? value : axisFormat(value)}
										</text>
									{/each}
								</g>
								{#each visible as month, index (month.month)}
									{@const position = x(month.month)}
									{#if position !== undefined}
										{@const center = position + x.bandwidth() / 2}
										{@const primaryValue = metric === 'spending' ? (month.minorUnits === null ? null : month.minorUnits / 100) : month.count}
										{@const secondaryValue = metric === 'spending' ? month.count : (month.minorUnits === null ? null : month.minorUnits / 100)}
										<g
											class="price__month"
											class:price__month--selected={selected.month === month.month}
											role="button"
											tabindex={selected.month === month.month ? 0 : -1}
											aria-label={monthLabel(month)}
											aria-pressed={selected.month === month.month}
											data-month={month.month}
											onclick={() => selectMonth(month.month)}
											onfocus={() => selectMonth(month.month)}
											onkeydown={(event) => navigateMonth(event, index, event.currentTarget.ownerSVGElement)}
										>
											<title>{monthLabel(month)}</title>
											<rect class="price__hit" x={position - (x.step() - x.bandwidth()) / 2} y={primaryTop}
												width={x.step()} height={secondaryBottom - primaryTop} />
											{#if primaryValue !== null && secondaryValue !== null}
												<line class="price__stem" x1={center} x2={center} y1={primaryBottom} y2={primaryY(primaryValue)} />
												<circle class="price__dot" cx={center} cy={primaryY(primaryValue)} r={primaryValue === 0 ? 2 : 5} />
												<line class="price__stem price__stem--secondary" x1={center} x2={center}
													y1={secondaryBottom} y2={secondaryY(secondaryValue)} />
												<circle class="price__dot price__dot--secondary" cx={center} cy={secondaryY(secondaryValue)}
													r={secondaryValue === 0 ? 2 : 4} />
											{/if}
											{#if selected.month === month.month}
												<line class="price__selected" x1={position} x2={position + x.bandwidth()}
													y1={secondaryBottom + 6} y2={secondaryBottom + 6} />
											{/if}
										</g>
										{#if index === 0 || (yearFilter === 'all' ? month.month.endsWith('-01') : index % 2 === 0)}
											<text class="price__month-label" aria-hidden="true" x={position} y={secondaryBottom + 27}>{formatMonth(month.month)}</text>
										{/if}
									{/if}
								{/each}
							</g>
						{/key}
					</svg>
				</div>
				<p class="price__quick-selection" aria-hidden="true">
					<strong>{formatMonth(selected.month)}</strong> ·
					{#if selected.minorUnits !== null && selected.count !== null}
						{money(selected.minorUnits)} · {selected.count} {selected.count === 1 ? 'transaction' : 'transactions'}
					{:else}
						No matching purchases recorded.
					{/if}
				</p>
				</div>

			<div class="price__detail" aria-live="polite">
				<div>
					{#key `${selected.month}-${currency}-${typeFilter}`}
						<span class="selection-accent" aria-hidden="true"></span>
					{/key}
					<p class="type-eyebrow">Selected / {formatMonth(selected.month)} / {currency}</p>
					{#if selected.minorUnits !== null && selected.count !== null}
					<p class="price__detail-title">
						{#key `${selected.month}-${currency}-${typeFilter}`}
							<span class="price__metric-reveal">{money(selected.minorUnits)}</span>
						{/key}
					</p>
					<p>{selected.count} {selected.count === 1 ? 'transaction' : 'transactions'} / {typeFilter === 'all' ? 'all types combined' : typeLabel(typeFilter)}</p>
					{:else}
					<p>No matching purchases recorded this month.</p>
					{/if}
				</div>
				</div>
				<div class="price__groups">
					<p class="type-eyebrow">By purchase type / {currency}</p>
					<p class="type-label">All types for this month:</p>
					{#if selected.breakdown.length > 0}
						<ul>
							{#each selected.breakdown as entry (entry.transactionType)}
								<li>
									<strong>{typeLabel(entry.transactionType)}</strong>
									{#if entry.transactionCount === 1}
										<span>One recorded transaction / {money(entry.totalMinorUnits)}</span>
									{:else}
										<span>{entry.transactionCount} transactions / {money(entry.totalMinorUnits)} combined</span>
									{/if}
								</li>
							{/each}
						</ul>
					{:else}
						<p class="type-label">No transactions recorded for this currency in this month.</p>
					{/if}
				</div>
			</div>

			<details class="price__table">
				<summary>View monthly values as a table</summary>
				<div class="price__scroll">
					<table>
						<caption>Monthly values for {currency} and {typeFilter === 'all' ? 'all types combined' : typeLabel(typeFilter)}.</caption>
						<thead><tr><th scope="col">Month</th><th scope="col">Spending</th><th scope="col">Transactions</th></tr></thead>
						<tbody>
							{#each series as month (month.month)}
								<tr><th scope="row">{month.month}</th><td>{month.minorUnits === null ? 'No matching records' : money(month.minorUnits)}</td><td>{month.count ?? 'No matching records'}</td></tr>
							{/each}
						</tbody>
					</table>
				</div>
			</details>
		{:else}
			<p>No Steam purchases recorded for this period.</p>
		{/if}

		<p class="type-label price__caveat">Purchase totals stay on the full year, even when you change your activity view.</p>
	</div>
</section>

<style>
	.price {
		border-block-end: var(--border-width) solid var(--color-border);
	}

	.price__intro h2 {
		max-width: 10ch;
		font-size: clamp(2.8rem, 6vw, 7rem);
		overflow-wrap: anywhere;
	}

	.price__inner,
	.price__chart {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: clamp(var(--space-12), 6vw, var(--space-16));
	}

	.price__chart {
		gap: var(--space-6);
		padding-block-start: var(--space-8);
		border-block-start: var(--border-width) solid var(--color-border);
	}

	.price__controls {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		gap: var(--space-4);
	}

	.price__controls label {
		display: grid;
		gap: var(--space-2);
		min-width: 0;
		max-width: 100%;
	}

	.price__controls select {
		min-width: min(11rem, 100%);
		max-width: 100%;
		padding: var(--space-3);
		border: var(--border-width) solid var(--color-muted);
		background: var(--color-surface);
	}

	.price__summary {
		display: grid;
		gap: var(--space-8);
		align-items: end;
	}

	.price__headline-stat,
	.price__groups {
		display: grid;
		gap: var(--space-3);
		min-width: 0;
	}

	.price__total {
		color: var(--color-steam);
		font-family: var(--font-family-mono);
		font-size: clamp(2.5rem, 7.5vw, 8rem);
		font-weight: var(--font-weight-medium);
		font-variant-numeric: tabular-nums;
		letter-spacing: -0.07em;
		line-height: 1;
		overflow-wrap: anywhere;
	}

	.price__steam { color: var(--color-steam); }
	.price__coverage { max-width: 39ch; }

	.price__chart-heading {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: var(--space-6);
		align-items: end;
	}

	.price__chart-heading h3 {
		margin-block-start: var(--space-3);
		font-size: clamp(2.5rem, 5vw, 5.5rem);
		letter-spacing: -0.05em;
		line-height: var(--line-height-tight);
		overflow-wrap: anywhere;
	}

	.price__chart-heading > p { max-width: 46ch; }

	.price__scroll {
		min-width: 0;
		max-width: 100%;
		overflow-x: auto;
		scrollbar-color: var(--color-muted) transparent;
		overscroll-behavior-inline: contain;
	}

	.price__scroll svg { display: block; width: 100%; max-width: none; }
	.price__visual { min-width: 0; }
	.price__quick-selection {
		position: sticky;
		bottom: 0;
		z-index: 1;
		padding: var(--space-3);
		background: var(--color-background);
		border-block: var(--border-width) solid var(--color-border);
		font-size: var(--font-size-label);
	}
	.price__axes line { stroke: var(--color-border); }
	.price__axes text,
	.price__month-label {
		fill: var(--color-muted);
		font-family: var(--font-family-mono);
		font-size: 13px;
	}

	.price__month { cursor: pointer; }
	.price__hit { fill: transparent; }
	.price__stem {
		stroke: var(--color-steam);
		stroke-width: 3px;
		opacity: 0.9;
	}
	.price__dot { fill: var(--color-steam); opacity: 0.9; }
	.price__stem--secondary { stroke-width: 2px; opacity: 0.75; }
	.price__dot--secondary { opacity: 0.75; }
	.price__month--selected .price__stem,
	.price__month--selected .price__dot,
	.price__month:hover .price__stem,
	.price__month:hover .price__dot,
	.price__month:focus-visible .price__stem,
	.price__month:focus-visible .price__dot { opacity: 1; }
	.price__selected { stroke: var(--color-text); stroke-width: 3px; }
	.price__month:focus-visible { outline: none; }
	.price__month:focus-visible .price__hit { stroke: var(--color-text); stroke-width: 2px; }

	.price__metric-reveal {
		animation: reveal-metric 400ms var(--ease-editorial);
	}

	.price__metric-reveal { display: inline-block; }

	@keyframes reveal-metric {
		from { clip-path: inset(0 100% 0 0); }
		to { clip-path: inset(0 0 0 0); }
	}

	.price__detail {
		display: grid;
		gap: var(--space-8);
		padding-block: var(--space-8);
		border-block: var(--border-width) solid var(--color-border);
	}

	.price__detail > div:first-child {
		display: grid;
		align-content: start;
		gap: var(--space-3);
	}

	.price__detail-title {
		font-family: var(--font-family-mono);
		font-size: clamp(2rem, 5vw, 4.5rem);
		font-weight: var(--font-weight-medium);
		font-variant-numeric: tabular-nums;
		letter-spacing: -0.06em;
		line-height: 1;
		overflow-wrap: anywhere;
	}

	.price__groups ul {
		display: grid;
		gap: var(--space-4);
		margin: 0;
		padding: 0;
		list-style: none;
	}

	.price__groups li {
		display: grid;
		gap: var(--space-1);
		padding-block-start: var(--space-4);
		border-block-start: var(--border-width) solid var(--color-border);
	}

	.price__table summary { width: fit-content; cursor: pointer; font-weight: var(--font-weight-semibold); }
	table { width: 100%; margin-block-start: var(--space-4); border-collapse: collapse; font-variant-numeric: tabular-nums; }
	caption { margin-block-end: var(--space-3); color: var(--color-muted); text-align: start; }
	th, td { padding: var(--space-3); border-block-end: var(--border-width) solid var(--color-border); text-align: start; white-space: nowrap; }
	.price__caveat { max-width: var(--measure-copy); }

	@media (min-width: 64rem) {
		.price__summary { grid-template-columns: minmax(0, 1.7fr) minmax(0, 0.65fr); }
		.price__chart-heading { grid-template-columns: minmax(0, 1.4fr) minmax(0, 0.65fr); }
		.price__detail { grid-template-columns: minmax(0, 1fr) minmax(0, 0.9fr); }
	}
	@media (max-width: 48rem) {
		.price__controls { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }
		.price__controls select { min-width: 0; width: 100%; }
	}

	@media (prefers-reduced-motion: reduce) {
		.price__metric-reveal { animation: none; }
	}
</style>
