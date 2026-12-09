export type MatchResult = 'win' | 'loss';
export type MatchLocation = 'home' | 'away';

export interface EventRecord {
	eventKey: string;
	date: string;
	eventType: string;
	matchLocation: MatchLocation | null;
	ttrBefore: number | null;
	ttrAfter: number | null;
	ttrDelta: number | null;
	matchesReported: number | null;
	matchesWon: number | null;
	matchesLost: number | null;
	detailedMatches: number | null;
}

export interface IndividualMatchRecord {
	matchKey: string;
	eventKey: string;
	date: string;
	opponentAlias: string;
	opponentTtr: number | null;
	expectedResult: number | null;
	personalSets: number | null;
	opponentSets: number | null;
	result: MatchResult | null;
}

export interface DoublesMatchRecord {
	matchKey: string;
	eventKey: string;
	date: string;
	matchType: string;
	personalSide: MatchLocation | null;
	partnerAlias: string;
	opponent1Alias: string;
	opponent2Alias: string;
	personalSets: number | null;
	opponentSets: number | null;
	result: MatchResult | null;
}

export interface SetRecord {
	matchKey: string;
	eventKey: string;
	date: string;
	setNumber: number | null;
	personalPoints: number | null;
	opponentPoints: number | null;
	result: MatchResult | null;
}

export interface ProcessedData {
	events: EventRecord[];
	individualMatches: IndividualMatchRecord[];
	doublesMatches: DoublesMatchRecord[];
	sets: SetRecord[];
}
