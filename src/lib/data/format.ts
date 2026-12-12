const monthFormat = new Intl.DateTimeFormat('en', {
	month: 'short',
	year: 'numeric',
	timeZone: 'UTC'
});

export function formatMonth(month: string): string {
	return monthFormat.format(new Date(`${month}-01T00:00:00Z`));
}
