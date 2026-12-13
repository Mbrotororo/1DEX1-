import type {InsertId} from '../script';
import {BUYER_T0, CASE_OPEN, GAVEL_HIT, GAVEL_PERIOD, GAVEL_T0, KISS_T, SWINGS, WAVE_T0, WIPE_HERO_X, buyerPeriod, cheaterBeats, waveAt} from './timing';

// Звуки вставок-сценок: что и когда звучит (dt — секунд от начала вставки).
// Имена — файлы из public/sounds без расширения; если файла нет, звук просто пропускается.

export type Sfx = {dt: number; s: string; v: number; pitch: number};

export const insertSfx = (id: InsertId, len: number): Sfx[] => {
	const out: Sfx[] = [];
	const add = (dt: number, s: string, v: number, pitch = 1) => out.push({dt, s, v, pitch});
	switch (id) {
		case 'case':
			for (let k = 0; k < 3; k++) add(0.38 + 0.26 * k, `step/wood${2 + k}`, 0.2, 1.2);
			add(CASE_OPEN - 0.03, 'block/chest/open', 0.6);
			add(CASE_OPEN + 0.08, 'random/levelup', 0.4, 1.1);
			for (let k = 0; k < 4; k++) add(CASE_OPEN + 0.12 + 0.11 * k, 'random/orb', 0.2, 1.0 + 0.15 * k);
			break;
		case 'buyer': {
			const p = buyerPeriod(len);
			for (let r = 0; r < 3; r++) {
				add(BUYER_T0 + r * p + 0.42, 'random/pop', 0.28, 0.9);
				for (let j = 0; j < 3; j++) add(BUYER_T0 + r * p + 1.5 + 0.07 * j, 'random/orb', 0.2, 1.2 + 0.12 * j);
			}
			add(len - 0.7, 'note/pling', 0.25, 1.4);
			break;
		}
		case 'clones':
			for (let k = 0; k < 13; k++) add(0.5 + (k * (len - 1.6)) / 12, 'random/pop', 0.17, 0.9 + 0.06 * k);
			break;
		case 'youtuber':
			add(0.05, 'block/beacon/activate', 0.35);
			for (let k = 0; k * 0.582 < len - 0.2; k++) add(0.1 + k * 0.582, 'note/bass', 0.4, k % 2 ? 0.75 : 0.6);
			break;
		case 'rilliki':
			for (let k = 0; k < 9; k++) add(0.15 + 0.27 * k, 'random/orb', 0.15, 1.1 + 0.4 * ((k * 0.37) % 1));
			for (let k = 0; GAVEL_T0 + (k + GAVEL_HIT) * GAVEL_PERIOD < len; k++) add(GAVEL_T0 + (k + GAVEL_HIT) * GAVEL_PERIOD, 'block/wooden_door/close1', 0.4, 1.35);
			break;
		case 'wedding':
			add(0.2, 'block/bell/bell_use01', 0.35);
			add(KISS_T, 'random/levelup', 0.3, 1.25);
			add(KISS_T + 0.1, 'block/bell/bell_use01', 0.35, 1.12);
			for (let k = 0; k < 5; k++) add(KISS_T - 0.1 + 0.24 * k, 'random/pop', 0.15, 1.3 + 0.08 * k);
			break;
		case 'wipe': {
			add(WAVE_T0 - 0.15, 'block/beacon/deactivate', 0.5);
			for (let k = 0; k < 10; k++) add(WAVE_T0 + 0.3 + 0.25 * k, `block/amethyst/break${1 + (k % 4)}`, 0.2, 0.8 + 0.1 * (k % 4));
			const hit = waveAt(WIPE_HERO_X);
			add(hit + 0.05, 'random/break', 0.4);
			add(hit + 1.95, 'note/bass', 0.4, 0.5);
			break;
		}
		case 'cheater': {
			const [b1, b2] = cheaterBeats(len);
			add(0.25, 'entity/wind_charge/wind_burst1', 0.3, 0.8);
			add(1.0, 'mob/phantom/flap1', 0.3);
			add(1.9, 'mob/phantom/flap2', 0.3);
			SWINGS.forEach((s, k) => {
				const t = b1 + s * (b2 - b1);
				add(t - 0.02, `entity/player/attack/sweep${1 + k}`, 0.4);
				add(t + 0.07, `damage/hit${1 + k}`, 0.45);
			});
			add(b1 + SWINGS[2] * (b2 - b1) + 0.5, 'damage/fallbig', 0.4);
			add(b2 + 0.35, 'mob/horse/breathe1', 0.3, 0.7);
			add(b2 + 0.25 * (len - b2) + 0.45, 'entity/wind_charge/wind_burst2', 0.28, 0.9);
			add(b2 + 2.1, 'mob/horse/breathe2', 0.3, 0.7);
			break;
		}
		default:
			break;
	}
	return out.filter((e) => e.dt >= 0 && e.dt < len - 0.05);
};
