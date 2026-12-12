export type Platform = 'riot' | 'steam';
export interface MonthRange {
	start: string;
	end: string;
}

export function withinMonthRange(date: string, range: MonthRange | null): boolean {
	const month = date.slice(0, 7);
	return range === null || (month >= range.start && month <= range.end);
}
