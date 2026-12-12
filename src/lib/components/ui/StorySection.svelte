<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		id: string;
		chapter: string;
		title: string;
		summary?: string;
		lead?: boolean;
		children?: Snippet;
	}

	let { id, chapter, title, summary, lead = false, children }: Props = $props();
</script>

<section
	id={id}
	class={lead ? 'editorial-chapter editorial-chapter--lead' : 'editorial-chapter'}
	aria-labelledby={`${id}-heading`}
>
	<div class="editorial-chapter__layout layout-shell">
		<header class="editorial-chapter__heading">
			<p class="type-eyebrow">Chapter {chapter}</p>
			<h2 id={`${id}-heading`}>{title}</h2>
		</header>

		<div class="editorial-chapter__body">
			{#if summary}
				<p class="editorial-chapter__summary">{summary}</p>
			{/if}
			{#if children}
				{@render children()}
			{:else}
				<div class="visualization-placeholder">
					<p class="type-label">Story and visualizations will be added in a later phase.</p>
				</div>
			{/if}
		</div>
	</div>
</section>

<style>
	.editorial-chapter__layout {
		display: grid;
		gap: clamp(var(--space-8), 6vw, var(--space-16));
	}

	section {
		border-block-end: var(--border-width) solid var(--color-border);
	}

	.editorial-chapter__heading {
		display: grid;
		max-width: 42rem;
		gap: var(--space-4);
	}

	.editorial-chapter__summary {
		max-width: var(--measure-copy);
	}

	.editorial-chapter__body {
		min-width: 0;
	}

	.visualization-placeholder {
		min-height: clamp(8rem, 16vw, 12rem);
		padding-block-start: var(--space-4);
		border-block-start: var(--border-width) solid var(--color-border);
		color: var(--color-muted);
	}

	.editorial-chapter__summary + .visualization-placeholder {
		margin-block-start: var(--space-8);
	}

	:global(.editorial-chapter--lead) h2 {
		font-size: clamp(2.5rem, 7vw, 6rem);
	}

	@media (min-width: 64rem) {
		.editorial-chapter__layout {
			grid-template-columns: minmax(0, 1fr) minmax(0, 0.65fr);
		}
	}
</style>
