import preparedData from './gaming.json';
import type { GamingData } from './types';

export const gamingData: GamingData = preparedData;

export type {
	GamingData,
	MonthlySpending,
	RiotMatch,
	SteamProcessSession
} from './types';
