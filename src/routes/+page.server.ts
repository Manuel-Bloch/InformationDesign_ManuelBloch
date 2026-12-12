import { gamingData } from '../lib/data/index';
import { competitiveMatches } from '../lib/data/competitive';
import { recordedWeekday, weekdayHourCounts } from '../lib/data/gaming-rhythm';
import { championPreferences, gamePreferences } from '../lib/data/preferences';
import { spendingMonths } from '../lib/data/price-of-play';
import { monthlyMatches, monthlySessions } from '../lib/data/time-investment';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = () => ({
	observationPeriod: gamingData.observationPeriod,
	riotCoverage: {
		matchCount: gamingData.riot.coverage.matchCount,
		firstMatchDateLocal: gamingData.riot.coverage.firstMatchDateLocal,
		lastMatchDateLocal: gamingData.riot.coverage.lastMatchDateLocal
	},
	steamCoverage: {
		sessionCount: gamingData.steam.coverage.sessionCount,
		firstSessionDate: gamingData.steam.coverage.firstSessionDate,
		lastSessionDate: gamingData.steam.coverage.lastSessionDate,
		incompleteSessionCount: gamingData.steam.coverage.incompleteSessionCount,
		longProcessCount: gamingData.steam.coverage.longProcessCount,
		longProcessThresholdSeconds: gamingData.steam.coverage.longProcessThresholdSeconds
	},
	timeInvestment: {
		riot: monthlyMatches(
			gamingData.riot.matches,
			gamingData.observationPeriod.start,
			gamingData.observationPeriod.end
		),
		steam: monthlySessions(
			gamingData.steam.processSessions,
			gamingData.observationPeriod.start,
			gamingData.observationPeriod.end
		)
	},
	preferences: {
		champions: championPreferences(gamingData.riot.matches),
		games: gamePreferences(gamingData.steam.processSessions)
	},
	rhythm: {
		riot: weekdayHourCounts(
			gamingData.riot.matches.map((match) => ({ date: match.dateLocal, hour: match.hourLocal }))
		),
		steam: weekdayHourCounts(
			gamingData.steam.processSessions.map((session) => ({
				date: session.date,
				hour: session.hour
			}))
		)
	},
	rhythmRecords: {
		riot: gamingData.riot.matches.map((match) => ({
			date: match.dateLocal,
			hour: match.hourLocal,
			weekday: recordedWeekday(match.dateLocal),
			id: match.championId,
			name: match.championName,
			mode: match.mode
		})),
		steam: gamingData.steam.processSessions.map((session) => ({
			date: session.date,
			hour: session.hour,
			weekday: recordedWeekday(session.date),
			id: session.appId,
			name: session.gameName
		}))
	},
	steamTimelines: Object.fromEntries(
		gamePreferences(gamingData.steam.processSessions).map((game) => [
			game.id,
			monthlySessions(
				gamingData.steam.processSessions.filter((session) => session.appId === game.id),
				gamingData.observationPeriod.start,
				gamingData.observationPeriod.end
			)
		])
	),
	competitive: competitiveMatches(gamingData.riot.matches),
	spending: spendingMonths(
		gamingData.steam.monthlySpending,
		gamingData.observationPeriod.start,
		gamingData.observationPeriod.end
	)
});
