import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig, loadEnv } from 'vite';

function getBasePath(env: Record<string, string>): '' | `/${string}` {
	const gitLabPagesUrl = env.CI_PAGES_URL;
	const configuredBase = env.BASE_PATH;
	const candidate =
		configuredBase ?? (gitLabPagesUrl ? new URL(gitLabPagesUrl).pathname : '');
	const base = candidate.replace(/\/+$/, '');

	if (!base) return '';
	if (
		!base.startsWith('/') ||
		base.startsWith('//') ||
		base.includes('\\') ||
		base.includes('?') ||
		base.includes('#')
	) {
		throw new Error('BASE_PATH must be an absolute path without a trailing slash.');
	}

	return base as `/${string}`;
}

export default defineConfig(({ mode }) => {
	const env = loadEnv(mode, '.', ['BASE_PATH', 'CI_PAGES_URL']);

	return {
		plugins: [
			sveltekit({
				paths: {
					base: getBasePath(env)
				},
				compilerOptions: {
					// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
					runes: ({ filename }) =>
						filename.split(/[/\\]/).includes('node_modules') ? undefined : true
				},

				// See https://svelte.dev/docs/kit/adapters for more information about adapters.
				adapter: adapter()
			})
		]
	};
});
