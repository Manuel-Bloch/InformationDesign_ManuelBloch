<script lang="ts">
	import TwoWorlds from '#lib/components/sections/TwoWorlds.svelte';
	import TimeInvestment from '#lib/components/sections/TimeInvestment.svelte';
	import MasteryVariety from '#lib/components/sections/MasteryVariety.svelte';
	import GamingRhythm from '#lib/components/sections/GamingRhythm.svelte';
	import CompetitiveMind from '#lib/components/sections/CompetitiveMind.svelte';
	import PriceOfPlay from '#lib/components/sections/PriceOfPlay.svelte';
	import OnePlayer from '#lib/components/sections/OnePlayer.svelte';
	import ChapterTransition from '#lib/components/ui/ChapterTransition.svelte';
	import { magneticButton } from '../lib/motion';
	import { weekdayHourCounts } from '../lib/data/gaming-rhythm';
	import { preferencesForRecords } from '../lib/data/preferences';
	import { monthlyMatches } from '../lib/data/time-investment';
	import { withinMonthRange } from '../lib/data/story-selection';
	import type { MonthRange, Platform } from '../lib/data/story-selection';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	let platform = $state<Platform>('riot');
	let championId = $state<number | null>(null);
	let gameId = $state<number | null>(null);
	let riotRange = $state<MonthRange | null>(null);
	let steamRange = $state<MonthRange | null>(null);
	let riotDated = $derived(data.rhythmRecords.riot.filter((record) => withinMonthRange(record.date, riotRange)));
	let steamDated = $derived(data.rhythmRecords.steam.filter((record) => withinMonthRange(record.date, steamRange)));
	let riotRecords = $derived(riotDated.filter((record) => championId === null || record.id === championId));
	let steamRecords = $derived(steamDated.filter((record) => gameId === null || record.id === gameId));
	let datedChampions = $derived(preferencesForRecords(data.preferences.champions, riotDated.map((record) => record.id)));
	let datedGames = $derived(preferencesForRecords(data.preferences.games, steamDated.map((record) => record.id)));
	let riotTimeline = $derived(monthlyMatches(
		data.competitive.filter((match) => championId === null || match.championId === championId),
		data.observationPeriod.start, data.observationPeriod.end
	));
	let steamTimeline = $derived.by(() => {
		if (gameId === null) return data.timeInvestment.steam;
		const timeline = data.steamTimelines[String(gameId)];
		if (!timeline) throw new Error(`Missing monthly timeline for recorded game ${gameId}.`);
		return timeline;
	});
	let championName = $derived(data.preferences.champions.find((item) => item.id === championId)?.name);
	let gameName = $derived(data.preferences.games.find((item) => item.id === gameId)?.name);

	function selectChampion(id: number | null) {
		championId = id;
		platform = 'riot';
	}

	function selectGame(id: number | null) {
		gameId = id;
		platform = 'steam';
	}

	function resetSelections() {
		platform = 'riot';
		championId = gameId = null;
		riotRange = steamRange = null;
	}

	const chapters = [
		{ id: 'two-worlds', number: '01', title: 'Two Worlds' },
		{ id: 'time-investment', number: '02', title: 'Time in Motion' },
		{ id: 'mastery-variety', number: '03', title: 'The Lineup' },
		{ id: 'gaming-rhythm', number: '04', title: 'When We Play' },
		{ id: 'competitive-mind', number: '05', title: 'Match by Match' },
		{ id: 'price-of-play', number: '06', title: 'The Price of Play' },
		{ id: 'one-player', number: '07', title: 'Your Fingerprint' }
	];
</script>

<svelte:head>
	<title>Two Sides of Play</title>
	<meta
		name="description"
		content="A year of gaming, from League of Legends matches to Steam sessions."
	/>
</svelte:head>

<a class="skip-link" href="#main-content">Skip to content</a>

<header class="site-header">
	<div class="layout-shell">
		<div class="site-header__identity">
			<a class="site-header__brand" href="#two-worlds">Two Sides of Play</a>
			<span class="type-eyebrow">A year in play</span>
		</div>
		<p class="type-label">{data.observationPeriod.start} — {data.observationPeriod.end}</p>

		<nav class="chapter-nav" aria-label="Story chapters">
			<ol>
				{#each chapters as chapter (chapter.id)}
					<li>
						<a href={`#${chapter.id}`}>
							<span class="chapter-nav__number">{chapter.number}</span>
							<span>{chapter.title}</span>
						</a>
					</li>
				{/each}
			</ol>
		</nav>
	</div>
</header>

<main id="main-content" tabindex="-1">
	<TwoWorlds riotCoverage={data.riotCoverage} steamCoverage={data.steamCoverage} />
	<ChapterTransition from="paper" to="ink" number="02" title="Time in Motion" variant="fold" />

	<section id="story-selection" class="story-selection layout-shell" aria-labelledby="story-selection-heading">
		<div>
			<p class="type-eyebrow">Make it yours</p>
			<h2 id="story-selection-heading">Your view</h2>
			<div aria-live="polite">
				<p>Platform: {platform === 'riot' ? 'League of Legends' : 'Steam'}.
					Champion: {championName ?? 'all'}. Game: {gameName ?? 'all'}.</p>
				<p class="type-label">
					League: {riotRange ? `${riotRange.start} — ${riotRange.end}` : 'all months'} /
					Steam: {steamRange ? `${steamRange.start} — ${steamRange.end}` : 'all months'}.
					Selections follow you through related chapters. Purchases and the final recap stay on the full year.
				</p>
			</div>
		</div>
		<button type="button" use:magneticButton onclick={resetSelections}><span data-magnetic-label>Reset your view</span></button>
	</section>

	<TimeInvestment
		riot={riotTimeline}
		steam={steamTimeline}
		bind:platform bind:riotRange bind:steamRange
		{championName} {gameName}
		riotCoverage={data.riotCoverage}
		steamCoverage={data.steamCoverage}
	/>

	<ChapterTransition from="ink" to="paper" number="03" title="The Lineup" variant="orbit" />
	<MasteryVariety
		champions={datedChampions}
		games={datedGames}
		topChampions={data.preferences.champions.slice(0, 5)}
		topGames={data.preferences.games.slice(0, 5)}
		{championId} {gameId} {riotRange} {steamRange} {selectChampion} {selectGame}
		riotCoverage={data.riotCoverage}
		steamCoverage={data.steamCoverage}
	/>

	<ChapterTransition from="paper" to="lavender" number="04" title="When We Play" variant="slash" />
	<GamingRhythm
		riot={weekdayHourCounts(riotRecords)}
		steam={weekdayHourCounts(steamRecords)}
		records={{ riot: riotRecords, steam: steamRecords }}
		bind:platform {championName} {gameName} {riotRange} {steamRange}
		riotCoverage={data.riotCoverage}
		steamCoverage={data.steamCoverage}
	/>

	<ChapterTransition from="lavender" to="ink" number="05" title="Match by Match" variant="orbit" pin />
	<CompetitiveMind matches={data.competitive} riotCoverage={data.riotCoverage}
		{championId} {championName} {riotRange} {selectChampion} />

	<ChapterTransition from="ink" to="paper" number="06" title="The Price of Play" variant="slash" />
	<PriceOfPlay months={data.spending} />

	<ChapterTransition from="paper" to="ink" number="07" title="Your Fingerprint" variant="fold" />
	<OnePlayer
		champions={data.preferences.champions}
		games={data.preferences.games}
		fingerprintChampions={datedChampions}
		fingerprintGames={datedGames}
		{platform} {championId} {gameId} {riotRange} {steamRange} {selectChampion} {selectGame}
		riotCoverage={data.riotCoverage}
		steamCoverage={data.steamCoverage}
		rhythm={data.rhythm}
		matches={data.competitive}
		spending={data.spending}
		steamMonths={data.timeInvestment.steam}
	/>
</main>

<footer class="site-footer">
	<div class="site-footer__inner layout-shell">
		<div>
			<p class="site-footer__title">Two Sides of Play</p>
			<p class="type-label">One year. Lots of stories.</p>
			<p class="type-label">Artwork adapted from <a href="https://github.com/koji014/interactive-droplets">Interactive Droplet-like Metaballs</a> by Yuki Kojima / Codrops.</p>
			<p class="type-label">Two Sides of Play was created under Riot Games' <a href="https://www.riotgames.com/en/legal">Legal Jibber Jabber</a> policy using assets owned by Riot Games. Riot Games does not endorse or sponsor this project.</p>
			<p class="type-label">Two Sides of Play is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.</p>
			<p class="type-label">Steam game artwork belongs to the respective rights holders.</p>
			<details class="about-data">
				<summary>About the data</summary>
				<p>This story covers {data.observationPeriod.start} through {data.observationPeriod.end}, inclusive, in {data.observationPeriod.timezone}. The first and last months show only dates within that window.</p>
				<p>League matches and Steam sessions are grouped by their start date, with their full recorded duration. Steam sessions measure when a game was running, not necessarily active play; sessions without an end are left out of duration totals. Sessions can overlap, and long sessions remain included.</p>
				<p>These records may not capture every match, session or purchase. An empty month means no matching records, not necessarily no activity. League and Steam measure different things, so their totals and circle sizes should not be compared directly. Some League modes assign champions randomly.</p>
				<p>Purchases are grouped by month, type and currency; individual products and dates aren't shown, and purchases can't be linked reliably to game sessions. Currencies aren't combined. Activity filters don't change purchase totals or the final full-period recap.</p>
				<p>KDA is kills plus assists divided by deaths. Matches with no deaths have no defined KDA and appear in a separate lane. The hero sculpture is illustrative, not a chart.</p>
				<p>Competitive League and casual Steam are the story's personal framing, not classifications of every match or game. The records do not measure intent or how competitively a game was played.</p>
			</details>
		</div>
		<a href="#two-worlds">Back to top</a>
	</div>
</footer>

<style>
	.story-selection {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: var(--space-6);
		padding-block: var(--space-8);
		border-block-end: 1px solid var(--color-border);
	}
	.story-selection > div { display: grid; gap: var(--space-3); max-width: 75ch; }
	.story-selection h2 { font-size: var(--font-size-subheading); }
	.story-selection button { padding: var(--space-3) var(--space-4); border: 1px solid var(--color-muted); background: transparent; }
	.skip-link {
		position: absolute;
		z-index: 1;
		inset-block-start: var(--space-4);
		inset-inline-start: var(--space-4);
		padding: var(--space-3) var(--space-4);
		background: var(--color-surface);
		transform: translateY(-200%);
	}

	.skip-link:focus {
		transform: translateY(0);
	}

	.site-header {
		border-block-end: var(--border-width) solid var(--color-border);
	}

	.site-header__identity {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-2) var(--space-6);
		padding-block: var(--space-4);
	}

	.site-header__brand {
		font-size: var(--font-size-label);
		font-weight: var(--font-weight-extrabold);
		letter-spacing: -0.02em;
		text-decoration: none;
	}

	.site-header__brand:hover {
		text-decoration: underline;
	}

	.chapter-nav {
		overflow-x: auto;
		border-block-start: var(--border-width) solid var(--color-border);
		scrollbar-color: var(--color-muted) transparent;
	}

	.chapter-nav ol {
		display: flex;
		gap: var(--space-8);
		width: max-content;
		margin: 0;
		padding: 0;
		list-style: none;
	}

	.chapter-nav a {
		display: inline-flex;
		gap: var(--space-2);
		align-items: baseline;
		padding-block: var(--space-4);
		color: var(--color-muted);
		font-size: var(--font-size-label);
		font-weight: var(--font-weight-semibold);
		text-decoration: none;
		white-space: nowrap;
	}

	.chapter-nav a:hover,
	.chapter-nav a:focus-visible {
		color: var(--color-text);
		text-decoration: underline;
	}

	.chapter-nav a:focus-visible {
		outline-offset: -3px;
	}

	.chapter-nav__number {
		display: inline-block;
		font-family: var(--font-family-mono);
		font-variant-numeric: tabular-nums;
		transition: transform var(--duration-standard) var(--ease-editorial);
	}

	@media (prefers-reduced-motion: no-preference) {
		.chapter-nav a:is(:hover, :focus-visible) .chapter-nav__number { transform: translateY(-3px); }
	}
	.site-footer {
		padding-block: var(--space-12);
	}

	.site-footer__inner {
		display: flex;
		flex-wrap: wrap;
		align-items: end;
		justify-content: space-between;
		gap: var(--space-6);
	}

	.site-footer__title {
		margin-block-end: var(--space-2);
		font-weight: var(--font-weight-bold);
	}
	.about-data { margin-block-start: var(--space-4); max-width: 65ch; }
	.about-data summary { cursor: pointer; font-weight: var(--font-weight-semibold); }
	.about-data p { margin-block-start: var(--space-3); font-size: var(--font-size-label); }

</style>
