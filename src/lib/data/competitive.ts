import type { RiotMatch } from './types';

export interface CompetitiveMatch
	extends Pick<
		RiotMatch,
		| 'dateLocal'
		| 'championId'
		| 'championName'
		| 'position'
		| 'mode'
		| 'queueId'
		| 'durationSeconds'
		| 'won'
		| 'kills'
		| 'deaths'
		| 'assists'
	> {
	id: number;
}

export function competitiveMatches(matches: RiotMatch[]): CompetitiveMatch[] {
	return matches.map((match, id) => ({
		id,
		dateLocal: match.dateLocal,
		championId: match.championId,
		championName: match.championName,
		position: match.position,
		mode: match.mode,
		queueId: match.queueId,
		durationSeconds: match.durationSeconds,
		won: match.won,
		kills: match.kills,
		deaths: match.deaths,
		assists: match.assists
	}));
}
