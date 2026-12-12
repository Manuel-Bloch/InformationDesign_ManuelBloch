<script lang="ts">
	import type { Preference } from '../../data/preferences';
	import type { MonthRange } from '../../data/story-selection';
	import PreferencePack from '../ui/PreferencePack.svelte';

	interface Props {
		champions: Preference[];
		games: Preference[];
		topChampions: Preference[];
		topGames: Preference[];
		championId: number | null;
		gameId: number | null;
		riotRange: MonthRange | null;
		steamRange: MonthRange | null;
		selectChampion: (id: number | null) => void;
		selectGame: (id: number | null) => void;
		riotCoverage: { firstMatchDateLocal: string; lastMatchDateLocal: string };
		steamCoverage: { firstSessionDate: string; lastSessionDate: string };
	}

	let { champions, games, topChampions, topGames, riotCoverage, steamCoverage, championId, gameId, riotRange, steamRange,
		selectChampion, selectGame }: Props = $props();
	let layout = $state<'clustered' | 'ranked' | 'circular'>('clustered');
</script>

<section id="mastery-variety" class="editorial-chapter mastery-variety" aria-labelledby="mastery-heading">
	<div class="layout-shell mastery-variety__inner">
		<header class="editorial-header">
			<div>
				<p class="type-eyebrow chapter-kicker">Chapter 03 / The Lineup</p>
				<h2 id="mastery-heading">Meet the<br />lineup.</h2>
			</div>
			<p>
				From the competitive arena to the casual side:
				Your League months: {champions.length} champions. Your Steam months: {games.length} games.
				{#if champions[0] && games[0]}
					{champions[0].name} appeared in {champions[0].count} matches; {games[0].name} had {games[0].count} recorded sessions.
				{/if}
			</p>
		</header>

		<p class="type-label mastery-variety__context">
			Bigger circles mean more recorded matches or sessions. Each lineup has its own scale.
			<a href="#story-selection">Your view</a>
		</p>

		<div class="mastery-variety__packs">
			<PreferencePack
				kind="champion"
				items={champions}
				topItems={topChampions}
				bind:layout
				sharedId={championId}
				onSelect={selectChampion}
				firstDate={riotCoverage.firstMatchDateLocal}
				lastDate={riotCoverage.lastMatchDateLocal}
			/>
			<PreferencePack
				kind="game"
				items={games}
				topItems={topGames}
				bind:layout
				sharedId={gameId}
				onSelect={selectGame}
				firstDate={steamCoverage.firstSessionDate}
				lastDate={steamCoverage.lastSessionDate}
			/>
		</div>

	</div>
</section>

<style>
	.mastery-variety {
		border-block-end: var(--border-width) solid var(--color-border);
	}

	.mastery-variety__inner {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: clamp(var(--space-12), 6vw, var(--space-16));
	}

	.mastery-variety .editorial-header h2 {
		max-width: 11ch;
		font-size: clamp(2.7rem, 5.8vw, 6.5rem);
		overflow-wrap: anywhere;
	}

	.mastery-variety__context {
		max-width: var(--measure-copy);
	}

	.mastery-variety__packs {
		display: grid;
		gap: var(--space-12);
	}

	@media (min-width: 64rem) {
		.mastery-variety__context {
			max-width: 48ch;
			margin-inline-start: auto;
		}

	}
</style>
