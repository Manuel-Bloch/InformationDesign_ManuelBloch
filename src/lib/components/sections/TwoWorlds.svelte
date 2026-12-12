<script lang="ts">
	import type { GamingData } from '../../data/types';
	import { kineticText } from '../../motion/index';
	import HeroMetaballs from '../ui/HeroMetaballs.svelte';

	interface Props {
		riotCoverage: Pick<
			GamingData['riot']['coverage'],
			'matchCount' | 'firstMatchDateLocal' | 'lastMatchDateLocal'
		>;
		steamCoverage: Pick<
			GamingData['steam']['coverage'],
			| 'sessionCount'
			| 'firstSessionDate'
			| 'lastSessionDate'
			| 'incompleteSessionCount'
			| 'longProcessCount'
			| 'longProcessThresholdSeconds'
		>;
	}

	let { riotCoverage, steamCoverage }: Props = $props();
</script>

<section id="two-worlds" class="hero" aria-labelledby="hero-title">
	<div class="hero__stage layout-shell">
		<div class="hero__topline">
			<p class="type-eyebrow chapter-kicker">Chapter 01 / Two Worlds</p>
			<p class="hero__index" aria-hidden="true">01 / 07</p>
		</div>

		<div class="hero__composition">
			<h1 id="hero-title" aria-label="Two sides of play">
				<span aria-hidden="true" use:kineticText={{ unit: 'words', stagger: 0.08 }}>Two sides</span>
				<span aria-hidden="true" use:kineticText={{ unit: 'words', stagger: 0.08 }}>of play</span>
			</h1>

			<div class="hero__figure">
				<HeroMetaballs />
			</div>

			<div class="hero__introduction">
				<p class="hero__subtitle" use:kineticText>One player. Two worlds.</p>
				<p class="hero__sides">
					<span class="hero__side--league">Competitive gaming · League of Legends</span>
					<span class="hero__side--steam">Casual gaming · Steam</span>
				</p>
				<p>
					One year of League matches, Steam sessions and everything in between.
				</p>
				<a class="hero__next" href="#time-investment">
					Explore the chapters <span aria-hidden="true">↘</span>
				</a>
			</div>
		</div>
	</div>

	<div class="hero__evidence">
		<div class="hero__evidence-inner layout-shell">
			<div class="hero__evidence-heading">
				<p class="type-eyebrow chapter-kicker">The year at a glance</p>
				<h2>Two worlds.<br />One story.</h2>
				<p>From the Rift to the rest of the library, here's where the story begins.</p>
			</div>

			<div class="hero__ledger">
				<dl>
					<div class="hero__record">
						<dt><span class="hero__dot hero__dot--league"></span> League of Legends</dt>
						<dd class="hero__record-count"><strong>{riotCoverage.matchCount}</strong> recorded matches</dd>
						<dd class="hero__record-dates">
							<time datetime={riotCoverage.firstMatchDateLocal}>{riotCoverage.firstMatchDateLocal}</time>
							—
							<time datetime={riotCoverage.lastMatchDateLocal}>{riotCoverage.lastMatchDateLocal}</time>
							Europe/Berlin
						</dd>
					</div>
					<div class="hero__record">
						<dt><span class="hero__dot hero__dot--steam"></span> Steam</dt>
						<dd class="hero__record-count">
							<strong>{steamCoverage.sessionCount}</strong> recorded sessions
						</dd>
						<dd class="hero__record-dates">
							<time datetime={steamCoverage.firstSessionDate}>{steamCoverage.firstSessionDate}</time>
							—
							<time datetime={steamCoverage.lastSessionDate}>{steamCoverage.lastSessionDate}</time>
							Europe/Berlin
						</dd>
					</div>
				</dl>
			</div>
		</div>
	</div>
</section>

<style>
	.hero {
		overflow: clip;
	}

	.hero__stage {
		display: grid;
		min-height: 100svh;
		align-content: space-between;
		gap: var(--space-8);
		padding-block: var(--space-8) var(--space-16);
	}

	.hero__topline {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		align-items: center;
		gap: var(--space-4);
	}

	.hero__index {
		font-family: var(--font-family-mono);
		font-size: var(--font-size-label);
	}

	.hero__composition {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		align-items: center;
		gap: var(--space-6);
	}

	.hero h1 {
		position: relative;
		z-index: 1;
		margin: 0;
		font-size: clamp(4rem, 11vw, 11.5rem);
		line-height: 1.08;
		letter-spacing: -0.05em;
		overflow-wrap: anywhere;
		pointer-events: none;
	}

	.hero h1 > span {
		display: block;
		width: fit-content;
		max-width: 100%;
		padding-inline-end: 0.06em;
	}

	.hero h1 > span:last-child {
		color: var(--color-lol);
	}

	.hero__figure {
		min-width: 0;
		margin: 0;
	}

	.hero__dot {
		display: inline-block;
		width: 0.7rem;
		height: 0.7rem;
		border-radius: 50%;
		flex: none;
	}

	.hero__dot--league {
		background: var(--color-orange);
	}

	.hero__dot--steam {
		background: var(--color-lime);
		border: 1px solid var(--color-ink);
	}

	.hero__introduction {
		display: grid;
		gap: var(--space-4);
		max-width: 31rem;
	}

	.hero__sides {
		display: grid;
		gap: var(--space-2);
		font-weight: var(--font-weight-bold);
	}

	.hero__side--league { color: var(--color-lol); }
	.hero__side--steam { color: var(--color-steam); }

	.hero__subtitle {
		font-family: var(--font-family-display);
		font-size: var(--font-size-subheading);
		font-weight: var(--font-weight-bold);
		line-height: var(--line-height-heading);
		letter-spacing: -0.035em;
	}

	.hero__next {
		display: inline-flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-6);
		width: fit-content;
		min-height: 44px;
		margin-block-start: var(--space-2);
		font-weight: var(--font-weight-semibold);
		text-decoration-thickness: 1px;
	}

	.hero__next span {
		font-size: 1.5rem;
	}

	.hero__evidence {
		--color-muted: #c4bfb4;
		--color-text: var(--color-paper);
		padding-block: var(--space-16);
		background: var(--color-ink);
		color: var(--color-text);
	}

	.hero__evidence-inner {
		display: grid;
		gap: var(--space-12);
	}

	.hero__evidence-heading {
		display: grid;
		align-content: start;
		gap: var(--space-6);
	}

	.hero__evidence-heading h2 {
		font-size: clamp(2.5rem, 4vw, 4.5rem);
	}

	.hero__evidence-heading > p:last-child,
	.hero__record-dates {
		color: var(--color-muted);
	}

	.hero__ledger dl {
		margin: 0;
	}

	.hero__record {
		display: grid;
		gap: var(--space-2);
		padding-block: var(--space-6);
		border-block-start: 1px solid #655f57;
	}

	.hero__record dt {
		display: flex;
		align-items: center;
		gap: var(--space-3);
		font-weight: var(--font-weight-semibold);
	}

	.hero__record dd {
		margin: 0;
	}

	.hero__record-count strong {
		margin-inline-end: var(--space-2);
		font-family: var(--font-family-mono);
		font-size: clamp(2.25rem, 3vw, 3.5rem);
		font-weight: var(--font-weight-medium);
		letter-spacing: -0.06em;
	}

	.hero__record:first-child .hero__record-count strong { color: var(--color-orange); }
	.hero__record:nth-child(2) .hero__record-count strong { color: var(--color-lime); }

	.hero__record-dates {
		font-size: var(--font-size-label);
	}

	@media (max-width: 64rem) {
		.hero__stage { min-height: auto; gap: var(--space-6); padding-block: var(--space-6) var(--space-12); }
	}

	@media (max-width: 48rem) {
		.hero h1 { font-size: clamp(2.8rem, 12vw, 4.5rem); }
		.hero__figure {
			max-width: 34rem;
			margin-block-start: calc(-1 * clamp(9rem, 42vw, 14rem));
		}
	}

	@media (min-width: 48.001rem) {
		.hero__composition {
			grid-template-columns: repeat(12, minmax(0, 1fr));
			column-gap: var(--space-4);
		}

		.hero h1 {
			grid-column: 1 / 9;
			grid-row: 1;
		}

		.hero__figure {
			grid-column: 1 / -1;
			grid-row: 1 / 3;
		}

		.hero__introduction {
			position: relative;
			z-index: 1;
			grid-column: 1 / 6;
			grid-row: 2;
			align-self: start;
		}
	}

	@media (min-width: 64rem) {
		.hero__evidence-inner {
			grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr);
			gap: var(--space-24);
		}

		.hero__record {
			grid-template-columns: minmax(11rem, 0.7fr) minmax(0, 1.3fr);
			column-gap: var(--space-6);
			align-items: baseline;
		}

		.hero__record-dates {
			grid-column: 2;
		}
	}

</style>
