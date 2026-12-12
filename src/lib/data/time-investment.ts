import type { RiotMatch, SteamProcessSession } from './types';

export interface MonthlyActivity {
	month: string;
	recordCount: number;
	durationSeconds: number | null;
	incompleteCount: number;
	longCount: number;
	durationBuckets: number[];
}

function monthsBetween(firstDate: string, lastDate: string): Map<string, MonthlyActivity> {
	const firstMonth = firstDate.slice(0, 7);
	const lastMonth = lastDate.slice(0, 7);
	// UTC advances calendar labels only; it does not interpret Steam timestamps.
	const cursor = new Date(`${firstMonth}-01T00:00:00Z`);
	const months = new Map<string, MonthlyActivity>();

	while (cursor.toISOString().slice(0, 7) <= lastMonth) {
		const month = cursor.toISOString().slice(0, 7);
		months.set(month, {
			month,
			recordCount: 0,
			durationSeconds: null,
			incompleteCount: 0,
			longCount: 0,
			durationBuckets: [0, 0, 0, 0, 0]
		});
		cursor.setUTCMonth(cursor.getUTCMonth() + 1);
	}

	return months;
}

function getMonth(months: Map<string, MonthlyActivity>, date: string): MonthlyActivity {
	const month = months.get(date.slice(0, 7));
	if (!month) throw new Error('An activity record falls outside its reported coverage.');
	return month;
}

export function monthlyMatches(
	matches: Pick<RiotMatch, 'dateLocal' | 'durationSeconds'>[],
	firstDate: string,
	lastDate: string
): MonthlyActivity[] {
	const months = monthsBetween(firstDate, lastDate);
	for (const match of matches) {
		const month = getMonth(months, match.dateLocal);
		month.recordCount += 1;
		month.durationSeconds = (month.durationSeconds ?? 0) + match.durationSeconds;
	}
	return [...months.values()];
}

export function monthlySessions(
	sessions: SteamProcessSession[],
	firstDate: string,
	lastDate: string
): MonthlyActivity[] {
	const months = monthsBetween(firstDate, lastDate);
	for (const session of sessions) {
		const month = getMonth(months, session.date);
		month.recordCount += 1;
		if (session.processDurationSeconds === null) {
			month.incompleteCount += 1;
			continue;
		}

		const seconds = session.processDurationSeconds;
		month.durationSeconds = (month.durationSeconds ?? 0) + seconds;
		if (session.longProcess) month.longCount += 1;
		const bucket =
			seconds <= 3600 ? 0 : seconds <= 10800 ? 1 : seconds <= 21600 ? 2 : seconds <= 43200 ? 3 : 4;
		month.durationBuckets[bucket] += 1;
	}
	return [...months.values()];
}
