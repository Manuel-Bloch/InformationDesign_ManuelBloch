import { asset } from '$app/paths';
import { csvParse, type DSVRowString } from 'd3';
import type {
	DoublesMatchRecord,
	EventRecord,
	IndividualMatchRecord,
	MatchLocation,
	MatchResult,
	ProcessedData,
	SetRecord
} from './types';

const COLUMNS = {
	events: [
		'event_key',
		'date',
		'event_type',
		'match_location',
		'ttr_before',
		'ttr_after',
		'ttr_delta',
		'matches_reported',
		'matches_won',
		'matches_lost',
		'detailed_matches'
	],
	individualMatches: [
		'match_key',
		'event_key',
		'date',
		'opponent_alias',
		'opponent_ttr',
		'expected_result',
		'personal_sets',
		'opponent_sets',
		'result'
	],
	doublesMatches: [
		'match_key',
		'event_key',
		'date',
		'match_type',
		'personal_side',
		'partner_alias',
		'opponent_1_alias',
		'opponent_2_alias',
		'personal_sets',
		'opponent_sets',
		'result'
	],
	sets: [
		'match_key',
		'event_key',
		'date',
		'set_number',
		'personal_points',
		'opponent_points',
		'result'
	]
} as const;

const FILES = {
	events: 'data/processed/events.csv',
	individualMatches: 'data/processed/individual_matches.csv',
	doublesMatches: 'data/processed/doubles_matches.csv',
	sets: 'data/processed/sets.csv'
} as const;

function rowError(fileName: string, rowNumber: number, message: string): never {
	throw new Error(`${fileName}, row ${rowNumber}: ${message}`);
}

function requiredText(
	row: DSVRowString<string>,
	field: string,
	fileName: string,
	rowNumber: number
): string {
	const value = row[field]?.trim();
	if (!value) rowError(fileName, rowNumber, `Missing required value for "${field}".`);
	return value;
}

function optionalText(
	row: DSVRowString<string>,
	field: string,
	fileName: string,
	rowNumber: number
): string | null {
	const value = row[field]?.trim();
	return value ? value : null;
}

function optionalNumber(
	row: DSVRowString<string>,
	field: string,
	fileName: string,
	rowNumber: number,
	integer = false
): number | null {
	const value = optionalText(row, field, fileName, rowNumber);
	if (value === null) return null;

	const number = Number(value);
	if (!Number.isFinite(number) || (integer && !Number.isInteger(number))) {
		rowError(fileName, rowNumber, `Invalid ${integer ? 'integer' : 'number'} for "${field}".`);
	}
	return number;
}

function requiredDate(
	row: DSVRowString<string>,
	field: string,
	fileName: string,
	rowNumber: number
): string {
	const value = requiredText(row, field, fileName, rowNumber);
	const parsed = new Date(`${value}T00:00:00.000Z`);
	if (
		!/^\d{4}-\d{2}-\d{2}$/.test(value) ||
		Number.isNaN(parsed.getTime()) ||
		parsed.toISOString().slice(0, 10) !== value
	) {
		rowError(fileName, rowNumber, `Invalid ISO date for "${field}".`);
	}
	return value;
}

function optionalResult(
	row: DSVRowString<string>,
	field: string,
	fileName: string,
	rowNumber: number
): MatchResult | null {
	const value = optionalText(row, field, fileName, rowNumber)?.toLowerCase();
	if (value === null || value === undefined) return null;
	if (value !== 'win' && value !== 'loss') {
		rowError(fileName, rowNumber, `Invalid result for "${field}".`);
	}
	return value;
}

function optionalLocation(
	row: DSVRowString<string>,
	field: string,
	fileName: string,
	rowNumber: number
): MatchLocation | null {
	const value = optionalText(row, field, fileName, rowNumber)?.toLowerCase();
	if (value === null || value === undefined) return null;
	if (value !== 'home' && value !== 'away') {
		rowError(fileName, rowNumber, `Invalid location for "${field}".`);
	}
	return value;
}

function parseCsv<T>(
	text: string,
	fileName: string,
	expectedColumns: readonly string[],
	mapRow: (row: DSVRowString<string>, rowNumber: number) => T
): T[] {
	if (!text.trim()) return [];

	const parsed = csvParse(text);
	const missingColumns = expectedColumns.filter((column) => !parsed.columns.includes(column));
	if (missingColumns.length > 0) {
		throw new Error(`${fileName}: missing expected columns: ${missingColumns.join(', ')}.`);
	}

	return parsed.map((row, index) => mapRow(row, index + 2));
}

async function fetchCsv(
	fetcher: typeof fetch,
	filePath: (typeof FILES)[keyof typeof FILES]
): Promise<string> {
	const response = await fetcher(asset(filePath));
	if (!response.ok) {
		throw new Error(`Could not load ${filePath}: HTTP ${response.status}.`);
	}
	return response.text();
}

function parseEvents(text: string): EventRecord[] {
	return parseCsv(text, 'events.csv', COLUMNS.events, (row, rowNumber) => ({
		eventKey: requiredText(row, 'event_key', 'events.csv', rowNumber),
		date: requiredDate(row, 'date', 'events.csv', rowNumber),
		eventType: requiredText(row, 'event_type', 'events.csv', rowNumber),
		matchLocation: optionalLocation(row, 'match_location', 'events.csv', rowNumber),
		ttrBefore: optionalNumber(row, 'ttr_before', 'events.csv', rowNumber),
		ttrAfter: optionalNumber(row, 'ttr_after', 'events.csv', rowNumber),
		ttrDelta: optionalNumber(row, 'ttr_delta', 'events.csv', rowNumber),
		matchesReported: optionalNumber(row, 'matches_reported', 'events.csv', rowNumber, true),
		matchesWon: optionalNumber(row, 'matches_won', 'events.csv', rowNumber, true),
		matchesLost: optionalNumber(row, 'matches_lost', 'events.csv', rowNumber, true),
		detailedMatches: optionalNumber(row, 'detailed_matches', 'events.csv', rowNumber, true)
	}));
}

function parseIndividualMatches(text: string): IndividualMatchRecord[] {
	return parseCsv(
		text,
		'individual_matches.csv',
		COLUMNS.individualMatches,
		(row, rowNumber) => ({
			matchKey: requiredText(row, 'match_key', 'individual_matches.csv', rowNumber),
			eventKey: requiredText(row, 'event_key', 'individual_matches.csv', rowNumber),
			date: requiredDate(row, 'date', 'individual_matches.csv', rowNumber),
			opponentAlias: requiredText(row, 'opponent_alias', 'individual_matches.csv', rowNumber),
			opponentTtr: optionalNumber(row, 'opponent_ttr', 'individual_matches.csv', rowNumber),
			expectedResult: optionalNumber(row, 'expected_result', 'individual_matches.csv', rowNumber),
			personalSets: optionalNumber(row, 'personal_sets', 'individual_matches.csv', rowNumber, true),
			opponentSets: optionalNumber(row, 'opponent_sets', 'individual_matches.csv', rowNumber, true),
			result: optionalResult(row, 'result', 'individual_matches.csv', rowNumber)
		})
	);
}

function parseDoublesMatches(text: string): DoublesMatchRecord[] {
	return parseCsv(text, 'doubles_matches.csv', COLUMNS.doublesMatches, (row, rowNumber) => ({
		matchKey: requiredText(row, 'match_key', 'doubles_matches.csv', rowNumber),
		eventKey: requiredText(row, 'event_key', 'doubles_matches.csv', rowNumber),
		date: requiredDate(row, 'date', 'doubles_matches.csv', rowNumber),
		matchType: requiredText(row, 'match_type', 'doubles_matches.csv', rowNumber),
		personalSide: optionalLocation(row, 'personal_side', 'doubles_matches.csv', rowNumber),
		partnerAlias: requiredText(row, 'partner_alias', 'doubles_matches.csv', rowNumber),
		opponent1Alias: requiredText(row, 'opponent_1_alias', 'doubles_matches.csv', rowNumber),
		opponent2Alias: requiredText(row, 'opponent_2_alias', 'doubles_matches.csv', rowNumber),
		personalSets: optionalNumber(row, 'personal_sets', 'doubles_matches.csv', rowNumber, true),
		opponentSets: optionalNumber(row, 'opponent_sets', 'doubles_matches.csv', rowNumber, true),
		result: optionalResult(row, 'result', 'doubles_matches.csv', rowNumber)
	}));
}

function parseSets(text: string): SetRecord[] {
	return parseCsv(text, 'sets.csv', COLUMNS.sets, (row, rowNumber) => ({
		matchKey: requiredText(row, 'match_key', 'sets.csv', rowNumber),
		eventKey: requiredText(row, 'event_key', 'sets.csv', rowNumber),
		date: requiredDate(row, 'date', 'sets.csv', rowNumber),
		setNumber: optionalNumber(row, 'set_number', 'sets.csv', rowNumber, true),
		personalPoints: optionalNumber(row, 'personal_points', 'sets.csv', rowNumber, true),
		opponentPoints: optionalNumber(row, 'opponent_points', 'sets.csv', rowNumber, true),
		result: optionalResult(row, 'result', 'sets.csv', rowNumber)
	}));
}

function validateRelationships(data: ProcessedData): void {
	const events = new Map<string, EventRecord>();
	for (const event of data.events) {
		if (events.has(event.eventKey)) {
			throw new Error(`Duplicate event key "${event.eventKey}" in events.csv.`);
		}
		events.set(event.eventKey, event);
	}

	const doublesMatches = new Map<string, DoublesMatchRecord>();
	for (const match of data.doublesMatches) {
		if (doublesMatches.has(match.matchKey)) {
			throw new Error(`Duplicate match key "${match.matchKey}" in doubles_matches.csv.`);
		}
		doublesMatches.set(match.matchKey, match);
	}

	for (const match of [...data.individualMatches, ...data.doublesMatches]) {
		const event = events.get(match.eventKey);
		if (!event || event.date !== match.date) {
			throw new Error(`Match "${match.matchKey}" has no matching event and date.`);
		}
	}

	for (const set of data.sets) {
		const match = doublesMatches.get(set.matchKey);
		if (!match || match.eventKey !== set.eventKey || match.date !== set.date) {
			throw new Error(`Set "${set.matchKey}" has no matching doubles match and date.`);
		}
	}
}

export async function loadData(fetcher: typeof fetch): Promise<ProcessedData> {
	const [eventsCsv, individualMatchesCsv, doublesMatchesCsv, setsCsv] = await Promise.all([
		fetchCsv(fetcher, FILES.events),
		fetchCsv(fetcher, FILES.individualMatches),
		fetchCsv(fetcher, FILES.doublesMatches),
		fetchCsv(fetcher, FILES.sets)
	]);

	const data: ProcessedData = {
		events: parseEvents(eventsCsv),
		individualMatches: parseIndividualMatches(individualMatchesCsv),
		doublesMatches: parseDoublesMatches(doublesMatchesCsv),
		sets: parseSets(setsCsv)
	};

	validateRelationships(data);
	return data;
}
