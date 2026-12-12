import type { MonthlySpending } from './types';

export interface SpendingMonth {
	month: string;
	entries: MonthlySpending[];
}

export function spendingMonths(records: MonthlySpending[], firstDate: string, lastDate: string): SpendingMonth[] {
	if (records.length === 0) return [];

	const ordered = [...records].sort((a, b) => a.month.localeCompare(b.month));
	const cursor = new Date(`${firstDate.slice(0, 7)}-01T00:00:00Z`);
	const lastMonth = lastDate.slice(0, 7);
	const months = new Map<string, SpendingMonth>();

	while (cursor.toISOString().slice(0, 7) <= lastMonth) {
		const month = cursor.toISOString().slice(0, 7);
		months.set(month, { month, entries: [] });
		cursor.setUTCMonth(cursor.getUTCMonth() + 1);
	}

	for (const record of ordered) {
		const month = months.get(record.month);
		if (!month) throw new Error('A purchase record falls outside its reported month range.');
		month.entries.push(record);
	}
	return [...months.values()];
}
