import type {
	EventRecord,
	IndividualMatchRecord,
	MatchResult,
	SetRecord
} from './types';

export interface ResultSummary {
	total: number;
	played: number;
	wins: number;
	losses: number;
	unrecorded: number;
	winRate: number | null;
}

export function sum(values: readonly (number | null | undefined)[]): number | null {
	let total = 0;
	let count = 0;

	for (const value of values) {
		if (value === null || value === undefined || !Number.isFinite(value)) continue;
		total += value;
		count += 1;
	}

	return count === 0 ? null : total;
}

export function mean(values: readonly (number | null | undefined)[]): number | null {
	const total = sum(values);
	if (total === null) return null;

	const count = values.filter(
		(value): value is number =>
			value !== null && value !== undefined && Number.isFinite(value)
	).length;
	return total / count;
}

export function summarizeResults(
	records: readonly { result: MatchResult | null }[]
): ResultSummary {
	let wins = 0;
	let losses = 0;

	for (const record of records) {
		if (record.result === 'win') wins += 1;
		if (record.result === 'loss') losses += 1;
	}

	const played = wins + losses;
	return {
		total: records.length,
		played,
		wins,
		losses,
		unrecorded: records.length - played,
		winRate: played === 0 ? null : wins / played
	};
}

export function calculateTtrChange(events: readonly EventRecord[]): number | null {
	return sum(events.map((event) => event.ttrDelta));
}

export function calculateAverageOpponentRating(
	matches: readonly IndividualMatchRecord[]
): number | null {
	return mean(matches.map((match) => match.opponentTtr));
}

export function calculateSetPointDifference(sets: readonly SetRecord[]): number | null {
	return sum(
		sets.map((set) =>
			set.personalPoints === null || set.opponentPoints === null
				? null
				: set.personalPoints - set.opponentPoints
		)
	);
}
