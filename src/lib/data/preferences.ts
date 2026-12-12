import type { RiotMatch, SteamProcessSession } from './types';

export interface Preference {
	id: number;
	name: string;
	count: number;
}

function sortedPreferences(preferences: Map<number, Preference>): Preference[] {
	return [...preferences.values()].sort(
		(a, b) => b.count - a.count || a.name.localeCompare(b.name, 'en') || a.id - b.id
	);
}

export function preferencesForRecords(preferences: Preference[], ids: number[]): Preference[] {
	const byId = new Map(preferences.map((item) => [item.id, item]));
	const result = new Map<number, Preference>();
	for (const id of ids) {
		const item = byId.get(id);
		if (!item) throw new Error(`Missing preference for recorded category ${id}.`);
		const current = result.get(id);
		if (current) current.count += 1;
		else result.set(id, { ...item, count: 1 });
	}
	return sortedPreferences(result);
}

export function championPreferences(matches: RiotMatch[]): Preference[] {
	const preferences = new Map<number, Preference>();
	for (const match of matches) {
		const existing = preferences.get(match.championId);
		if (existing) {
			existing.count += 1;
		} else {
			preferences.set(match.championId, {
				id: match.championId,
				name: match.championName,
				count: 1
			});
		}
	}
	return sortedPreferences(preferences);
}

export function gamePreferences(sessions: SteamProcessSession[]): Preference[] {
	const preferences = new Map<number, Preference>();
	for (const session of sessions) {
		const existing = preferences.get(session.appId);
		if (existing) {
			existing.count += 1;
		} else {
			preferences.set(session.appId, {
				id: session.appId,
				name: session.gameName,
				count: 1
			});
		}
	}
	return sortedPreferences(preferences);
}
