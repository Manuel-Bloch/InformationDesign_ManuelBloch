<script lang="ts">
	import { chapterTransition, pinSection } from '../../motion';

	interface Props {
		from: 'paper' | 'ink' | 'lavender';
		to: 'paper' | 'ink' | 'lavender';
		number: string;
		title: string;
		variant?: 'fold' | 'orbit' | 'slash';
		pin?: boolean;
	}

	let { from, to, number, title, variant = 'fold', pin = false }: Props = $props();
</script>

{#snippet artwork()}
	<div class="chapter-transition" class:chapter-transition--orbit={variant === 'orbit'}
		class:chapter-transition--slash={variant === 'slash'}
		style:--transition-from={`var(--color-${from})`} style:--transition-to={`var(--color-${to})`}
		use:chapterTransition={{ reverse: variant === 'orbit' }}>
		<div class="chapter-transition__surface"></div>
		<div class="chapter-transition__mask"></div>
		<div class="chapter-transition__mark"></div>
		<div class="chapter-transition__type">
			<span class="chapter-transition__number">NEXT / {number}</span>
			<span class="chapter-transition__title">{title}</span>
		</div>
	</div>
{/snippet}

{#if pin}
	<div aria-hidden="true" use:pinSection={{ start: 'center center', end: '+=22%' }}>
		{@render artwork()}
	</div>
{:else}
	<div aria-hidden="true">
		{@render artwork()}
	</div>
{/if}

<style>
	.chapter-transition {
		position: relative;
		isolation: isolate;
		min-height: clamp(8rem, 20vw, 15rem);
		overflow: hidden;
		background: var(--transition-to);
	}
	.chapter-transition__surface,
	.chapter-transition__mask {
		position: absolute;
		inset: 0;
		pointer-events: none;
	}
	.chapter-transition__surface { background: var(--transition-to); }
	.chapter-transition__mask { background: var(--transition-from); clip-path: inset(0 0 50% 0); }
	.chapter-transition__type {
		position: relative;
		display: flex;
		min-height: inherit;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-4);
		padding: var(--space-4) var(--page-gutter);
		color: white;
		mix-blend-mode: difference;
		pointer-events: none;
	}
	.chapter-transition__number {
		align-self: flex-start;
		font: 500 .7rem var(--font-family-mono);
		white-space: nowrap;
	}
	.chapter-transition__title {
		max-width: 13ch;
		min-width: 0;
		font: 600 clamp(2rem, 6vw, 6rem)/1.08 var(--font-family-display);
		letter-spacing: -.04em;
		overflow-wrap: anywhere;
		text-align: right;
	}
	.chapter-transition__mark {
		position: absolute;
		top: -55%;
		left: 28%;
		width: clamp(9rem, 30vw, 28rem);
		aspect-ratio: 1;
		border: 1px solid currentColor;
		border-radius: 50%;
		color: var(--color-orange);
		pointer-events: none;
	}
	.chapter-transition--orbit .chapter-transition__mark {
		left: 54%;
		border-width: clamp(.5rem, 2vw, 1.6rem);
		color: var(--color-lime);
	}
	.chapter-transition--slash .chapter-transition__mark {
		left: 35%;
		border-radius: 0;
		width: clamp(5rem, 16vw, 15rem);
		border-width: 0 1px;
		color: var(--color-lavender);
	}
	@media (max-width: 36rem) {
		.chapter-transition__title { max-width: 9ch; font-size: clamp(1.7rem, 8vw, 3rem); }
	}
</style>
