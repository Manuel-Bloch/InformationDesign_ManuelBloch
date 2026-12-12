<script lang="ts">
	import { arc, curveCatmullRomClosed, lineRadial, pie } from 'd3';
	import type { CompetitiveMatch } from '../../data/competitive';
	import { formatMonth } from '../../data/format';
	import type { Preference } from '../../data/preferences';
	import type { SpendingMonth } from '../../data/price-of-play';
	import type { MonthRange, Platform } from '../../data/story-selection';
	import type { MonthlyActivity } from '../../data/time-investment';
	import { kineticText } from '../../motion';

	interface Props {
		champions: Preference[];
		games: Preference[];
		fingerprintChampions: Preference[];
		fingerprintGames: Preference[];
		platform: Platform;
		championId: number | null;
		gameId: number | null;
		riotRange: MonthRange | null;
		steamRange: MonthRange | null;
		selectChampion: (id: number | null) => void;
		selectGame: (id: number | null) => void;
		riotCoverage: { firstMatchDateLocal: string; lastMatchDateLocal: string };
		steamCoverage: {
			firstSessionDate: string;
			lastSessionDate: string;
			incompleteSessionCount: number;
			longProcessCount: number;
			longProcessThresholdSeconds: number;
		};
		rhythm: { riot: number[][]; steam: number[][] };
		matches: CompetitiveMatch[];
		spending: SpendingMonth[];
		steamMonths: MonthlyActivity[];
	}

	interface FingerprintItem {
		key: string;
		id: number | null;
		name: string;
		count: number;
		categories: number;
	}

	let { champions, games, fingerprintChampions, fingerprintGames, platform, championId, gameId,
		riotRange, steamRange, selectChampion, selectGame, riotCoverage, steamCoverage, rhythm, matches, spending,
		steamMonths }: Props = $props();
	let selection = $state<{ platform: Platform; key: string } | null>(null);
	let preview = $state<{ platform: Platform; key: string } | null>(null);

	const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
	const percent = new Intl.NumberFormat('en', { style: 'percent', maximumFractionDigits: 1 });
	const band = arc();
	const ridges = [0, 1, 2, 3, 4, 5, 6, 7];
	const segmentColors = ['#f45632', '#c5ed70', '#b6aced', '#80cbe9', '#f7cb75', '#ede9df'];

	function leadingPreferences(items: Preference[]) {
		if (items.length === 0) return null;
		const highest = Math.max(...items.map((item) => item.count));
		const leaders = items.filter((item) => item.count === highest);
		return {
			names: leaders.map((item) => item.name).join(', '),
			tied: leaders.length > 1,
			count: highest,
			total: items.reduce((sum, item) => sum + item.count, 0)
		};
	}

	function fingerprint(items: Preference[]) {
		const ranked = [...items].filter((item) => item.count > 0).sort(
			(a, b) => b.count - a.count || a.name.localeCompare(b.name, 'en') || a.id - b.id
		);
		const parts: FingerprintItem[] = ranked.slice(0, 5).map((item) => ({
			key: `item-${item.id}`, id: item.id, name: item.name, count: item.count, categories: 1
		}));
		const rest = ranked.slice(5);
		if (rest.length) {
			parts.push({
				key: 'other', id: null, name: 'Other', count: rest.reduce((sum, item) => sum + item.count, 0),
				categories: rest.length
			});
		}
		const total = parts.reduce((sum, item) => sum + item.count, 0);
		const segments = pie<FingerprintItem>().sort(null).value((item) => item.count)(parts);
		const outline = total === 0 ? null : lineRadial<{ angle: number; radius: number }>()
			.angle((point) => point.angle)
			.radius((point) => point.radius)
			.curve(curveCatmullRomClosed.alpha(0.5))(
				Array.from({ length: 120 }, (_, index) => {
					const angle = index * 2 * Math.PI / 120;
					const segment = segments.find((part) => angle >= part.startAngle && angle < part.endAngle);
					return { angle, radius: 185 + 40 * ((segment?.data.count ?? 0) / total) };
				})
			);
		return { total, segments, outline };
	}

	function busiestWeekdays(counts: number[][]) {
		const totals = counts.map((hours) => hours.reduce((sum, count) => sum + count, 0));
		const highest = Math.max(0, ...totals);
		if (highest === 0) return null;
		const leaders = totals.flatMap((count, index) => (count === highest ? [weekdays[index]] : []));
		return { names: leaders.join(', '), tied: leaders.length > 1, count: highest };
	}

	let topChampion = $derived(leadingPreferences(champions));
	let topGame = $derived(leadingPreferences(games));
	let prints = $derived([
		{
			platform: 'riot' as const, label: 'League of Legends', noun: 'match',
			plural: 'matches', period: riotRange ? `${riotRange.start} to ${riotRange.end} Europe/Berlin (selected start months)`
				: `${riotCoverage.firstMatchDateLocal} to ${riotCoverage.lastMatchDateLocal} Europe/Berlin`,
			...fingerprint(fingerprintChampions)
		},
		{
			platform: 'steam' as const, label: 'Steam', noun: 'session',
			plural: 'sessions', period: steamRange ? `${steamRange.start} to ${steamRange.end} (selected months) / Europe/Berlin`
				: `${steamCoverage.firstSessionDate} to ${steamCoverage.lastSessionDate} / Europe/Berlin`,
			...fingerprint(fingerprintGames)
		}
	]);
	let selectedPrint = $derived(prints.find((print) => print.platform === selection?.platform));
	let selectedSegment = $derived(selectedPrint?.segments.find((segment) => segment.data.key === selection?.key));
	$effect(() => {
		const id = platform === 'riot' ? championId : gameId;
		const print = prints.find((entry) => entry.platform === platform);
		const items = platform === 'riot' ? fingerprintChampions : fingerprintGames;
		const key = print?.segments.some((segment) => segment.data.id === id) ? `item-${id}` : 'other';
		selection = id !== null && items.some((item) => item.id === id) ? { platform, key } : null;
	});
	let riotDay = $derived(busiestWeekdays(rhythm.riot));
	let steamDay = $derived(busiestWeekdays(rhythm.steam));
	let peakMatchMonth = $derived.by(() => {
		const months = new Map<string, { month: string; count: number; arurf: number }>();
		for (const match of matches) {
			const month = match.dateLocal.slice(0, 7);
			const entry = months.get(month) ?? { month, count: 0, arurf: 0 };
			entry.count += 1;
			if (match.queueId === 900) entry.arurf += 1;
			months.set(month, entry);
		}
		return [...months.values()].sort((a, b) => b.count - a.count || a.month.localeCompare(b.month))[0];
	});
	let modes = $derived.by(() => {
		const counts = new Map<string, number>();
		for (const match of matches) counts.set(match.mode, (counts.get(match.mode) ?? 0) + 1);
		return [...counts].map(([name, count]) => ({ name, count })).sort(
			(a, b) => b.count - a.count || a.name.localeCompare(b.name, 'en')
		);
	});
	let leadingChampionMode = $derived.by(() => {
		if (!topChampion || topChampion.tied) return null;
		const champion = champions.find((item) => item.count === topChampion.count);
		if (!champion) return null;
		const counts = new Map<string, number>();
		for (const match of matches) {
			if (match.championId === champion.id) counts.set(match.mode, (counts.get(match.mode) ?? 0) + 1);
		}
		return [...counts].map(([name, count]) => ({ name, count })).sort(
			(a, b) => b.count - a.count || a.name.localeCompare(b.name, 'en')
		)[0];
	});
	let returningGames = $derived.by(() => {
		const leaders = [...games].sort((a, b) => b.count - a.count || a.name.localeCompare(b.name, 'en')).slice(0, 3);
		return leaders.length === 3
			? { names: leaders.map((game) => game.name).join(', '), count: leaders.reduce((sum, game) => sum + game.count, 0) }
			: null;
	});
	let peakPurchaseMonth = $derived.by(() => {
		return spending.map((month) => ({
			month: month.month,
			count: month.entries.reduce((sum, entry) => sum + entry.transactionCount, 0)
		})).filter((month) => month.count > 0).sort(
			(a, b) => b.count - a.count || a.month.localeCompare(b.month)
		)[0];
	});
	let sessionsInPurchaseMonth = $derived(
		steamMonths.find((month) => month.month === peakPurchaseMonth?.month)?.recordCount
	);
	let frequentQueue = $derived.by(() => {
		const queues = new Map<string, { mode: string; queueId: number; count: number; wins: number }>();
		for (const match of matches) {
			const key = `${match.mode}:${match.queueId}`;
			const queue = queues.get(key);
			if (queue) {
				queue.count += 1;
				if (match.won) queue.wins += 1;
			} else {
				queues.set(key, {
					mode: match.mode, queueId: match.queueId, count: 1, wins: match.won ? 1 : 0
				});
			}
		}
		return [...queues.values()].sort(
			(a, b) => b.count - a.count || a.mode.localeCompare(b.mode, 'en') || a.queueId - b.queueId
		)[0];
	});
	let currencyTotals = $derived.by(() => {
		const totals = new Map<string, { currency: string; minorUnits: number; count: number }>();
		for (const month of spending) {
			for (const entry of month.entries) {
				const total = totals.get(entry.currency);
				if (total) {
					total.minorUnits += entry.totalMinorUnits;
					total.count += entry.transactionCount;
				} else {
					totals.set(entry.currency, {
						currency: entry.currency, minorUnits: entry.totalMinorUnits, count: entry.transactionCount
					});
				}
			}
		}
		return [...totals.values()].sort(
			(a, b) => b.count - a.count || a.currency.localeCompare(b.currency, 'en')
		);
	});

	function money(minorUnits: number, currency: string): string {
		return new Intl.NumberFormat('en', { style: 'currency', currency, currencyDisplay: 'code' })
			.format(minorUnits / 100);
	}

	function selectSegment(platform: Platform, key: string) {
		selection = { platform, key };
		const item = prints.find((print) => print.platform === platform)?.segments.find((segment) => segment.data.key === key)?.data;
		if (item?.id !== null && item?.id !== undefined) {
			if (platform === 'riot') selectChampion(item.id);
			else selectGame(item.id);
		}
	}

	function selectWithKeyboard(event: KeyboardEvent, platform: Platform, key: string) {
		if (event.key === 'Enter' || event.key === ' ') {
			event.preventDefault();
			selectSegment(platform, key);
		}
	}
</script>

<section id="one-player" class="editorial-chapter conclusion" aria-labelledby="conclusion-heading">
	<div class="layout-shell conclusion__inner">
		<header class="conclusion__header">
			<p class="type-eyebrow chapter-kicker">Chapter 07 / Your Fingerprint</p>
			<h2 id="conclusion-heading" use:kineticText>One year. Your fingerprint.</h2>
			<p class="conclusion__intro">Competitive and casual. Two sides, one player.</p>
		</header>

		<div class="fingerprint">
			<div class="fingerprint__heading">
				<div>
					<p class="type-eyebrow">The gaming fingerprint / 01—02</p>
					<h3>Two worlds.<br />Your signature.</h3>
				</div>
				<p>
					Each segment shows a share of your recorded matches or sessions. The top five appear
					by name; the rest are grouped as Other.
					<a href="#story-selection">Your view</a>
				</p>
			</div>

			<div class="fingerprint__prints">
				{#each prints as print (print.platform)}
					<section class:print--riot={print.platform === 'riot'} class:print--steam={print.platform === 'steam'} class="print" aria-labelledby={`print-${print.platform}`}>
						<div class="print__heading">
							<div>
								<p class="type-eyebrow">{print.platform === 'riot' ? '01 / Champions' : '02 / Games'}</p>
								<h4 id={`print-${print.platform}`}>{print.label}</h4>
							</div>
							<p class="type-label">{print.period}</p>
						</div>
						{#if print.total > 0}
							<p class="interaction-hint">Select a segment or matching name</p>
							<div class="print__body">
							<svg class="print__svg" viewBox="-230 -230 460 460" role="group" aria-label={`${print.label} fingerprint. Select a segment for details.`}>
								<path class="print__outline" d={print.outline ?? undefined} aria-hidden="true" />
								{#each print.segments as segment, index (segment.data.key)}
									{@const active = selection?.platform === print.platform && selection.key === segment.data.key}
									{@const highlighted = preview?.platform === print.platform && preview.key === segment.data.key}
									<g class="print__segment" class:print__segment--active={active} class:print__segment--highlighted={highlighted} style={`--segment-color: ${segmentColors[index]}`}>
										{#each ridges as ridge (ridge)}
											<path class="print__ridge"
												d={band({ innerRadius: 86 + ridge * 10, outerRadius: 90 + ridge * 10, startAngle: segment.startAngle, endAngle: segment.endAngle }) ?? undefined}
												aria-hidden="true" />
										{/each}
										<path class="print__hit"
											d={band({ innerRadius: 80, outerRadius: 165, startAngle: segment.startAngle, endAngle: segment.endAngle }) ?? undefined}
											role="button" tabindex="0" aria-pressed={active}
											aria-label={`${segment.data.name}: ${segment.data.count} ${segment.data.count === 1 ? print.noun : print.plural}, ${percent.format(segment.data.count / print.total)}`}
											onclick={() => selectSegment(print.platform, segment.data.key)}
											onpointerenter={() => preview = { platform: print.platform, key: segment.data.key }}
											onpointerleave={() => preview = null}
											onfocus={() => preview = { platform: print.platform, key: segment.data.key }}
											onblur={() => preview = null}
											onkeydown={(event) => selectWithKeyboard(event, print.platform, segment.data.key)} />
									</g>
								{/each}
								{#if print.segments.length > 1}
									{#each print.segments as segment (segment.data.key)}
										<line class="print__separator" aria-hidden="true"
											x1={Math.sin(segment.startAngle) * 84} y1={-Math.cos(segment.startAngle) * 84}
											x2={Math.sin(segment.startAngle) * 162} y2={-Math.cos(segment.startAngle) * 162} />
									{/each}
								{/if}
								{#each print.segments as segment, index (segment.data.key)}
									{#if segment.endAngle - segment.startAngle >= 0.26}
										{@const angle = (segment.startAngle + segment.endAngle) / 2}
										<g class="print__number" aria-hidden="true"
											transform={`translate(${Math.sin(angle) * 125}, ${-Math.cos(angle) * 125})`}>
											<circle r="11" />
											<text text-anchor="middle" dominant-baseline="central">{index + 1}</text>
										</g>
									{/if}
								{/each}
								<text class="print__center-number" text-anchor="middle" y="-2" aria-hidden="true">{print.total}</text>
								<text class="print__center-label" text-anchor="middle" y="19" aria-hidden="true">{print.platform === 'riot' ? 'MATCHES' : 'SESSIONS'}</text>
							</svg>
							<div class="print__aside">
							<div class="fingerprint__selection" aria-live="polite">
								{#key `${selection?.platform === print.platform ? selection.key : ''}-${print.platform === 'riot' ? championId : gameId}-${print.total}`}
									<span class="selection-accent" aria-hidden="true"></span>
								{/key}
								<p class="type-label">
									Your {print.platform === 'riot' ? 'champion' : 'game'}:
									{(print.platform === 'riot'
										? champions.find((item) => item.id === championId)?.name
										: games.find((item) => item.id === gameId)?.name) ?? 'all'}.
								</p>
								{#if selectedPrint?.platform === print.platform && selectedSegment}
									<p class="type-eyebrow">Selected / {print.label}</p>
									<h5>{selectedSegment.data.name}</h5>
									<p>
										<strong>{selectedSegment.data.count}</strong> {selectedSegment.data.count === 1 ? print.noun : print.plural}
										/ {percent.format(selectedSegment.data.count / print.total)} of {print.total} recorded
										{print.total === 1 ? print.noun : print.plural}.
										{#if selectedSegment.data.key === 'other'}
											Combined across {selectedSegment.data.categories}
											{print.platform === 'riot'
												? (selectedSegment.data.categories === 1 ? 'other champion' : 'other champions')
												: (selectedSegment.data.categories === 1 ? 'other game' : 'other games')}.
											This group won't change your other selections.
										{/if}
									</p>
								{:else}
									<p class="type-eyebrow">Take a closer look</p>
									{#if (print.platform === 'riot' ? championId : gameId) !== null &&
										!(print.platform === 'riot' ? fingerprintChampions : fingerprintGames).some((item) =>
											item.id === (print.platform === 'riot' ? championId : gameId))}
										<p>No records for your choice in these months.</p>
									{:else}
										<p>Choose a segment or name to see more.</p>
									{/if}
								{/if}
							</div>
							<ul class="print__legend" aria-label={`${print.label} segment values`}>
								{#each print.segments as segment, index (segment.data.key)}
									{@const active = selection?.platform === print.platform && selection.key === segment.data.key}
									{@const highlighted = preview?.platform === print.platform && preview.key === segment.data.key}
									<li>
										<button type="button" aria-pressed={active} class:print__legend-highlighted={highlighted}
											style={`--segment-color: ${segmentColors[index]}`} onclick={() => selectSegment(print.platform, segment.data.key)}
											onpointerenter={() => preview = { platform: print.platform, key: segment.data.key }}
											onpointerleave={() => preview = null}
											onfocus={() => preview = { platform: print.platform, key: segment.data.key }}
											onblur={() => preview = null}>
											<span class="print__swatch" aria-hidden="true">{index + 1}</span>
											<span>{segment.data.name}</span>
											<span class="print__legend-value">{segment.data.count} / {percent.format(segment.data.count / print.total)}</span>
										</button>
									</li>
								{/each}
							</ul>
							</div>
							</div>
						{:else}
							<p class="print__empty">No records for this fingerprint yet.</p>
						{/if}
					</section>
				{/each}
			</div>

			<p class="type-label fingerprint__caveat">Colors and numbers identify segments within each fingerprint. Each fingerprint has its own scale.</p>
			<a href="#mastery-variety">Meet the full lineup</a>
		</div>

		<section class="conclusion__closing" aria-labelledby="conclusion-recap">
			<div class="conclusion__recap-heading">
				<p class="type-eyebrow">The full-year conclusion</p>
				<h3 id="conclusion-recap">So many ways<br /><span>to play.</span></h3>
				{#if topChampion && topGame}
					<p class="conclusion__answer">
						{champions.length} champions in {topChampion.total} recorded League matches.
						{games.length} games across {topGame.total} recorded Steam sessions.
						From competitive League to casual Steam, here's what stood out.
					</p>
				{:else}
					<p class="conclusion__answer">There aren't enough recorded matches and sessions for a full recap yet.</p>
				{/if}
				<p class="conclusion__answer">These sides aren't strict categories: League has different modes, and Steam has all kinds of games.</p>
			</div>

			<div class="conclusion__evidence">
				<section aria-labelledby="conclusion-peak">
					<p class="type-eyebrow">01 / A moment in the year</p>
					<h4 id="conclusion-peak">A League peak, with a twist.</h4>
					{#if peakMatchMonth}
						<p>
							{formatMonth(peakMatchMonth.month)} was one of your busiest recorded League months, with
							<strong>{peakMatchMonth.count} {peakMatchMonth.count === 1 ? 'match' : 'matches'}</strong>.
							{#if peakMatchMonth.arurf > 0}
								{peakMatchMonth.arurf} of them were in queue 900, which Riot labels ARURF.
								That mode assigns champions randomly, so appearances there aren't necessarily deliberate picks.
							{/if}
						</p>
					{/if}
					{#if frequentQueue}
						<p>
							Across the full period, your most recorded individual queue was
							{frequentQueue.mode} / {frequentQueue.queueId}:
							{frequentQueue.count} matches, {frequentQueue.wins} wins and
							{frequentQueue.count - frequentQueue.wins} losses.
						</p>
					{/if}
					<div class="conclusion__links"><a href="#time-investment">Explore the timeline</a><a href="#competitive-mind">Explore your matches</a></div>
				</section>

				<section aria-labelledby="conclusion-lineup">
					<p class="type-eyebrow">02 / The League lineup</p>
					<h4 id="conclusion-lineup">A familiar face, many modes.</h4>
					{#if topChampion && !topChampion.tied && leadingChampionMode}
						<p>
							<strong>{topChampion.names}</strong> appeared in {topChampion.count} matches
							({percent.format(topChampion.count / topChampion.total)} of your recorded matches);
							{leadingChampionMode.count} were in {leadingChampionMode.name}.
							Your lineup spans {champions.length} champions in total.
						</p>
					{:else if topChampion}
						<p>Your most recorded champions: {topChampion.names}, with {topChampion.count} {topChampion.count === 1 ? 'match' : 'matches'}{topChampion.tied ? ' each' : ''}.</p>
					{/if}
					{#if modes.length >= 2}
						<p>
							Across all champions, {modes[0].name} accounted for {modes[0].count} matches and
							{modes[1].name} for {modes[1].count}. These are modes, each of which can include different queues.
						</p>
					{/if}
					<div class="conclusion__links"><a href="#mastery-variety">Meet the lineup</a></div>
				</section>

				<section aria-labelledby="conclusion-time">
					<p class="type-eyebrow">03 / Your rhythm</p>
					<h4 id="conclusion-time">Two rhythms in the week.</h4>
					{#if riotDay && steamDay}
						<p>
							League starts peaked on <strong>{riotDay.names}</strong>, with
							{riotDay.count} recorded {riotDay.count === 1 ? 'match' : 'matches'}{riotDay.tied ? ' each' : ''}.
							Steam starts peaked on <strong>{steamDay.names}</strong>, with
							{steamDay.count} recorded {steamDay.count === 1 ? 'session' : 'sessions'}{steamDay.tied ? ' each' : ''}.
						</p>
						<p>Matches and sessions are different kinds of records, so their counts don't measure the same thing.</p>
					{:else}
						<p>There aren't enough recorded starts to describe both rhythms yet.</p>
					{/if}
					<div class="conclusion__links"><a href="#gaming-rhythm">Explore the clock</a></div>
				</section>

				<section aria-labelledby="conclusion-steam">
					<p class="type-eyebrow">04 / Back on Steam</p>
					<h4 id="conclusion-steam">Returns, and a month of purchases.</h4>
					{#if returningGames && topGame}
						<p>
							<strong>{returningGames.names}</strong> were three of your most recorded games,
							together accounting for {returningGames.count} of {topGame.total} Steam sessions.
							These sessions show games running, not necessarily active play or your full library.
						</p>
					{:else if topGame}
						<p>Most recorded: {topGame.names}, with {topGame.count} {topGame.count === 1 ? 'session' : 'sessions'}{topGame.tied ? ' each' : ''}.</p>
					{/if}
					{#if peakPurchaseMonth}
						<p>
							{formatMonth(peakPurchaseMonth.month)} had {peakPurchaseMonth.count} recorded
							{peakPurchaseMonth.count === 1 ? 'transaction' : 'transactions'}{#if sessionsInPurchaseMonth},
							alongside {sessionsInPurchaseMonth} recorded Steam {sessionsInPurchaseMonth === 1 ? 'session' : 'sessions'}{/if}.
							The records don't link purchases to specific games.
						</p>
					{/if}
					{#if currencyTotals.length > 0}
						<p>
							Recorded spending:
							{#each currencyTotals as total, index (total.currency)}{index > 0 ? ' / ' : ' '}{money(total.minorUnits, total.currency)} ({total.count} {total.count === 1 ? 'transaction' : 'transactions'}){/each}.
						</p>
					{/if}
					<div class="conclusion__links"><a href="#price-of-play">Explore your spending</a></div>
				</section>
			</div>
		</section>
	</div>
</section>

<style>
	.conclusion { background-color: var(--color-ink); color: var(--color-paper); border-block-end: 1px solid var(--color-border); }
	.conclusion__inner { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(var(--space-12), 9vw, var(--space-24)); }
	.conclusion__header { display: grid; grid-template-columns: minmax(0, 1fr); gap: var(--space-8); }
	.conclusion__header h2 { max-width: 13ch; font-size: clamp(3.5rem, 9.5vw, 10rem); line-height: 1.08; }
	.conclusion__intro { max-width: 24ch; margin-inline-start: auto; font-size: var(--font-size-subheading); overflow-wrap: anywhere; }
	.fingerprint { display: grid; gap: var(--space-8); }
	.fingerprint__heading { display: grid; gap: var(--space-8); align-items: end; }
	.fingerprint__heading h3, .conclusion__closing h3 { font-size: clamp(2.6rem, 5.7vw, 6rem); line-height: 1.08; letter-spacing: -.05em; }
	.fingerprint__heading > p { max-width: 48ch; }
	.fingerprint__prints { display: grid; gap: var(--space-12); }
	.print { --print-color: var(--color-orange); min-width: 0; border-block-start: 1px solid var(--color-border); padding-block-start: var(--space-6); }
	.print--steam { --print-color: var(--color-lime); }
	.print__heading { display: flex; flex-wrap: wrap; justify-content: space-between; gap: var(--space-3); align-items: end; }
	.print__heading h4 { font-size: var(--font-size-subheading); }
	.print__heading > p { max-width: 24ch; }
	.print__body { display: grid; grid-template-columns: minmax(0, 1fr); align-items: start; gap: var(--space-4); }
	.print__aside { min-width: 0; }
	.print__svg { display: block; width: min(100%, 34rem); height: auto; margin-inline: auto; overflow: hidden; }
	.print__outline { fill: none; stroke: var(--print-color); stroke-width: 1; opacity: .5; pointer-events: none; }
	.print__ridge { fill: var(--segment-color); pointer-events: none; transition: filter var(--duration-fast) ease; }
	.print__segment:hover .print__ridge, .print__segment:focus-within .print__ridge { filter: brightness(1.15); }
	.print__hit { fill: transparent; cursor: pointer; }
	.print__segment--active .print__hit, .print__segment--highlighted .print__hit { stroke: var(--color-paper); stroke-width: 2; }
	.print__hit:focus-visible { outline: none; stroke: var(--color-paper); stroke-width: 2; }
	.print__separator { stroke: var(--color-ink); stroke-width: 4; pointer-events: none; }
	.print__number { pointer-events: none; }
	.print__number circle { fill: var(--color-ink); stroke: var(--color-paper); stroke-width: 1; }
	.print__number text { fill: var(--color-paper); font: 600 12px var(--font-family-mono); }
	.print__center-number { fill: var(--color-paper); font: 600 42px var(--font-family-mono); }
	.print__center-label { fill: var(--color-muted); font: 10px var(--font-family-mono); letter-spacing: .12em; }
	.print__legend { list-style: none; padding: 0; margin: var(--space-4) 0 0; }
	.print__legend li { border-block-start: 1px solid var(--color-border); }
	.print__legend button { display: grid; grid-template-columns: 1.75rem minmax(0, 1fr) auto; gap: var(--space-3); align-items: center; width: 100%; min-height: 2.75rem; padding: var(--space-3) 0; border: 0; background: transparent; text-align: left; overflow-wrap: anywhere; }
	.print__legend button:hover, .print__legend button[aria-pressed='true'], .print__legend-highlighted { color: var(--segment-color); }
	.print__legend button[aria-pressed='true'] { font-weight: var(--font-weight-semibold); }
	.print__swatch { display: grid; place-items: center; width: 1.75rem; height: 1.75rem; background: var(--segment-color); color: var(--color-ink); font: 700 .75rem var(--font-family-mono); }
	.print__legend-value { font-family: var(--font-family-mono); font-size: var(--font-size-label); font-variant-numeric: tabular-nums; white-space: nowrap; }
	.print__empty { padding-block: var(--space-12); }
	.fingerprint__selection { display: grid; gap: var(--space-3); padding: var(--space-6) 0; border-block: 1px solid var(--color-border); }
	.fingerprint__selection h5 { font-size: var(--font-size-subheading); }
	.fingerprint__selection strong { font-family: var(--font-family-mono); }
	.fingerprint__caveat { max-width: 75ch; }
	.conclusion__closing { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(var(--space-12), 7vw, var(--space-24)); }
	.conclusion__recap-heading { display: grid; gap: var(--space-6); }
	.conclusion__closing h3 span { color: var(--color-lavender); }
	.conclusion__answer { max-width: 55ch; padding-inline-start: var(--space-4); border-inline-start: 3px solid var(--color-lavender); font-size: var(--font-size-subheading); font-weight: var(--font-weight-semibold); line-height: var(--line-height-heading); overflow-wrap: anywhere; }
	.conclusion__evidence { display: grid; gap: var(--space-12); }
	.conclusion__evidence section { display: grid; align-content: start; gap: var(--space-4); min-width: 0; padding-block-start: var(--space-6); border-block-start: 1px solid var(--color-border); overflow-wrap: anywhere; }
	.conclusion__evidence h4 { max-width: 18ch; font-size: clamp(1.75rem, 3vw, 3rem); line-height: 1.12; letter-spacing: -.035em; }
	.conclusion__evidence p:not(.type-eyebrow) { max-width: 54ch; }
	.conclusion__evidence strong { color: var(--color-lavender); }
	.conclusion__links { display: flex; flex-wrap: wrap; gap: var(--space-4) var(--space-6); }
	.conclusion a { width: fit-content; font-size: var(--font-size-label); font-weight: var(--font-weight-semibold); }
	@media (max-width: 48rem) {
		.conclusion__header h2 { font-size: clamp(2.5rem, 10vw, 4.5rem); overflow-wrap: anywhere; }
		.fingerprint__heading h3, .conclusion__closing h3 { font-size: clamp(2.2rem, 8vw, 3.5rem); overflow-wrap: anywhere; }
		.conclusion__intro { margin-inline-start: 0; }
	}
	@media (min-width: 64rem) {
		.fingerprint__heading { grid-template-columns: 1fr 1fr; }
		.fingerprint__heading > p { margin-inline-start: auto; }
		.conclusion__evidence { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-12); }
		.print__body { grid-template-columns: minmax(0, 1fr) minmax(18rem, .8fr); gap: var(--space-8); }
		.conclusion__answer { margin-inline-start: auto; }
	}
	@media (prefers-reduced-motion: reduce) {
		.print__ridge { transition: none; }
	}
</style>
