interface RecordedStart {
	date: string;
	hour: number;
}

export interface RhythmRecord extends RecordedStart {
	weekday: number;
	id: number;
	name: string;
	mode?: string;
}

export function recordedWeekday(value: string): number {
	if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
		throw new Error('A recorded start has an invalid date.');
	}
	// UTC is used only to calculate the weekday of the recorded calendar date.
	const date = new Date(`${value}T00:00:00Z`);
	if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== value) {
		throw new Error('A recorded start has an invalid calendar date.');
	}
	return (date.getUTCDay() + 6) % 7;
}

export function weekdayHourCounts(records: RecordedStart[]): number[][] {
	const counts = Array.from({ length: 7 }, () => Array<number>(24).fill(0));

	for (const record of records) {
		const weekday = recordedWeekday(record.date);
		if (!Number.isInteger(record.hour) || record.hour < 0 || record.hour > 23) {
			throw new Error('A recorded start has an invalid hour.');
		}
		counts[weekday][record.hour] += 1;
	}

	return counts;
}
