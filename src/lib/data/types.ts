export interface RiotMatch {
	dateLocal: string;
	hourLocal: number;
	mode: string;
	queueId: number;
	durationSeconds: number;
	championId: number;
	championName: string;
	position: string | null;
	won: boolean;
	kills: number;
	deaths: number;
	assists: number;
	goldEarned: number;
	damageToChampions: number;
	visionScore: number;
}

export interface SteamProcessSession {
	date: string;
	hour: number;
	appId: number;
	gameName: string;
	processDurationSeconds: number | null;
	processCount: number;
	status: string;
	longProcess: boolean;
}

export interface MonthlySpending {
	month: string;
	currency: string;
	transactionType: string;
	totalMinorUnits: number;
	transactionCount: number;
}

export interface GamingData {
	schemaVersion: number;
	observationPeriod: { start: string; end: string; timezone: string };
	riot: {
		matches: RiotMatch[];
		coverage: {
			firstMatchDateLocal: string;
			lastMatchDateLocal: string;
			matchCount: number;
		};
	};
	steam: {
		processSessions: SteamProcessSession[];
		monthlySpending: MonthlySpending[];
		coverage: {
			firstSessionDate: string;
			lastSessionDate: string;
			sessionCount: number;
			incompleteSessionCount: number;
			longProcessCount: number;
			longProcessThresholdSeconds: number;
			sessionTimezone: string;
			processDurationIsActivePlaytime: boolean;
			purchaseCount: number;
			firstPurchaseMonth: string | null;
			lastPurchaseMonth: string | null;
			purchaseGameAppIdsAvailable: boolean;
		};
	};
	comparison: {
		calendarDateBoundariesMatch: boolean;
		timestampsShareKnownTimezone: boolean;
		absoluteDurationComparable: boolean;
	};
}
