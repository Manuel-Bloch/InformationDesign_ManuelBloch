import kled from '../assets/artwork/riot-240.webp';
import fiora from '../assets/artwork/riot-114.webp';
import katarina from '../assets/artwork/riot-55.webp';
import mundo from '../assets/artwork/riot-36.webp';
import lucian from '../assets/artwork/riot-236.webp';
import expedition33 from '../assets/artwork/steam-1903340.webp';
import deadByDaylight from '../assets/artwork/steam-381210.webp';
import callOfDuty from '../assets/artwork/steam-1938090.webp';
import deadCells from '../assets/artwork/steam-588650.webp';
import mecchaChameleon from '../assets/artwork/steam-4704690.webp';

export const artwork: Record<'champion' | 'game', Partial<Record<number, string>>> = {
	champion: {
		240: kled,
		114: fiora,
		55: katarina,
		36: mundo,
		236: lucian
	},
	game: {
		1903340: expedition33,
		381210: deadByDaylight,
		1938090: callOfDuty,
		588650: deadCells,
		4704690: mecchaChameleon
	}
};
