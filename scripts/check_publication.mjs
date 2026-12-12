import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { parseEnv } from 'node:util';

const output = 'build';
const raw = join('data', 'raw');
const credentialNames = ['RIOT_API_KEY', 'RIOT_PUUID'];
const localEnv = existsSync('.env') ? parseEnv(readFileSync('.env', 'utf8')) : {};
const configuredCredentials = credentialNames
	.flatMap((name) => [process.env[name], localEnv[name]])
	.filter((value) => value);
if (configuredCredentials.some((value) => value.length < 16)) {
	throw new Error('Configured Riot credentials are too short to scan safely.');
}
const credentials = configuredCredentials.map((value) => Buffer.from(value));
const sensitiveMarkers = /RGAPI-[0-9a-f-]{20,}|(?:["']|\b)(?:puuid|matchId|accountId|summonerId|transactionId)(?:["']|\b)\s*:/i;
const errors = [];

function filesIn(directory) {
	return readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
		const path = join(directory, entry.name);
		if (entry.isSymbolicLink()) {
			throw new Error(`Symbolic link is not allowed in publication inputs: ${path}`);
		}
		if (entry.isDirectory()) return filesIn(path);
		if (entry.isFile()) return [path];
		throw new Error(`Unsupported publication input: ${path}`);
	});
}

if (!existsSync(join(output, 'index.html'))) {
	throw new Error('Build output is missing; run npm run build first.');
}

const files = filesIn(output);
const hashesBySize = new Map();
for (const path of files) {
	const parts = relative(output, path).split(sep);
	const name = parts.at(-1);
	const data = readFileSync(path);
	if (parts.some((part) => part.toLowerCase() === 'raw') || /^\.env(?:\.|$)/i.test(name) || name.toLowerCase().endsWith('.map')) {
		errors.push(`Private path or source map in output: ${path}`);
	}
	if (credentials.some((credential) => data.includes(credential)) || sensitiveMarkers.test(data.toString('utf8'))) {
		errors.push(`Possible credential or private identifier in output: ${path}`);
	}
	const hashes = hashesBySize.get(data.length) ?? new Set();
	hashes.add(createHash('sha256').update(data).digest('hex'));
	hashesBySize.set(data.length, hashes);
}

if (existsSync(raw)) {
	for (const path of filesIn(raw)) {
		const hashes = hashesBySize.get(statSync(path).size);
		if (hashes && hashes.has(createHash('sha256').update(readFileSync(path)).digest('hex'))) {
			errors.push('An output file is byte-identical to a private raw file.');
			break;
		}
	}
}

if (errors.length) {
	for (const error of errors) console.error(error);
	process.exitCode = 1;
} else {
	console.log('Publication checks passed. Review the curated personal data before publishing.');
}
