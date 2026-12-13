import * as THREE from 'three';
import {hash3} from '../lib/rng';
import type {Shot} from './Cam';
import {BOARD, TRAY, WALL_Z, cellPos, mirX, sheetX} from './layout';
import type {ShotId} from './script';
import type {ShotNow} from './timeline';

// Планы камеры. Каждый план — где стоит камера, куда смотрит, объектив, как медленно
// движется (наезд, облёт) и на чём фокус. Планы у доски зеркалятся для третьего листа.

const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export type Focus = 'head' | 'look';
export type ShotDef = {
	pos: THREE.Vector3;
	look: THREE.Vector3;
	fov: number;
	push?: number; // наезд: доля пути к цели за 10 секунд
	orbit?: number; // облёт вокруг цели, радиан за 10 секунд
	rise?: number; // подъём, метров за 10 секунд
	focus: Focus;
	range?: number; // глубина резкости (метры в фокусе)
	bokeh?: number;
	follow?: number; // насколько цель взгляда следует за головой ведущего (0..1)
	drop?: number; // на сколько ниже центра головы целиться (чтобы в кадре были плечи)
};

const def = (shot: ShotId, s: number, cell: number): ShotDef => {
	const mir = s === 2;
	const mx = (x: number) => mirX(x, mir);
	switch (shot) {
		case 'dark':
			return {pos: v(0.75, 1.24, 3.0), look: v(0.15, 1.16, 0.3), fov: 29, push: 0.07, focus: 'head', range: 1.4, bokeh: 3};
		case 'med':
			return {pos: v(0.3, 1.16, 3.1), look: v(0.2, 1.22, 0), fov: 27, push: 0.035, focus: 'head', range: 1.1, follow: 0.35};
		case 'close':
			return {pos: v(1.0, 1.25, 2.45), look: v(0, 1.2, 0.25), fov: 24, push: 0.03, orbit: 0.03, focus: 'head', range: 0.7, bokeh: 4, follow: 0.6, drop: 0.13};
		case 'side':
			return {pos: v(2.25, 1.27, 1.55), look: v(0.0, 1.24, 0.3), fov: 23, orbit: 0.04, focus: 'head', range: 0.9, bokeh: 4, follow: 0.5};
		case 'wide':
			return {pos: v(0.85, 1.55, 4.5), look: v(0.6, 1.2, -0.6), fov: 34, push: 0.03, focus: 'head', range: 3.6, bokeh: 2};
		case 'low':
			return {pos: v(0.9, 0.95, 2.4), look: v(0, 1.3, 0.1), fov: 26, push: 0.03, rise: 0.03, focus: 'head', range: 0.9, follow: 0.5};
		case 'ots':
			return {pos: v(-0.42, 1.56, 1.62), look: v(2.0, 1.64, -2.65), fov: 31, push: 0.03, focus: 'look', range: 2.2, bokeh: 3.5};
		case 'board':
			return {pos: v(2.3, 1.7, 1.6), look: v(BOARD.x - 0.2, BOARD.y - 0.04, WALL_Z), fov: 34, push: 0.04, focus: 'look', range: 3.2, bokeh: 2};
		case 'cells': {
			if (cell < 0) return {pos: v(0.95, 1.43, -1.75), look: v(2.3, 1.4, -2.62), fov: 30, orbit: 0.05, focus: 'look', range: 0.9, bokeh: 3.5};
			const c = cellPos(s, cell);
			return {pos: v(c.x - 0.52, c.y + 0.07, WALL_Z + 0.62), look: v(c.x + 0.06, c.y + 0.01, c.z), fov: 30, push: 0.12, focus: 'look', range: 0.3, bokeh: 4};
		}
		case 'sheet':
			return {pos: v(sheetX(s) - 0.3, 1.9, -1.45), look: v(sheetX(s), 2.0, WALL_Z), fov: 26, push: 0.05, focus: 'look', range: 0.8};
		case 'desk':
			return {pos: v(0.75, 1.3, 1.4), look: v(TRAY.x, TRAY.y + 0.03, TRAY.z), fov: 28, orbit: 0.05, focus: 'look', range: 0.4, bokeh: 4};
		case 'bmed':
			return {pos: v(mx(0.75), 1.5, 0.75), look: v(mx(0.9), 1.55, -2.2), fov: 30, push: 0.03, focus: 'head', range: 1.6, bokeh: 3};
		case 'bclose':
			return {pos: v(mx(0.05), 1.52, -0.15), look: v(mx(0.42), 1.48, -1.75), fov: 31, push: 0.03, orbit: mir ? 0.03 : -0.03, focus: 'head', range: 0.8, bokeh: 4, follow: 0.5, drop: 0.16};
		case 'bwide':
			return {pos: v(mx(1.9), 1.6, 2.7), look: v(mx(1.45), 1.5, -2.2), fov: 34, push: 0.035, focus: 'head', range: 3.0, bokeh: 2};
		case 'top':
			return {pos: v(0.3, 3.0, 1.6), look: v(0.2, 0.8, 0.5), fov: 34, focus: 'look', range: 2};
	}
};

const noise = (t: number, seed: number) => {
	const i = Math.floor(t);
	const f = t - i;
	const a = hash3(i, seed, 13) * 2 - 1;
	const b = hash3(i + 1, seed, 13) * 2 - 1;
	return a + (b - a) * (f * f * (3 - 2 * f));
};

// Где стоит камера плана — туда ведущий смотрит, когда говорит «в камеру». Для планов сбоку и общих
// (side, wide, ots…) — null: там он смотрит в основную камеру, а эта снимает его со стороны.
const EYE: ShotId[] = ['dark', 'med', 'close', 'low', 'bmed', 'bclose'];
export const eyeCam = (shot: ShotId, s: number): THREE.Vector3 | null => (EYE.includes(shot) ? def(shot, s, -1).pos : null);

export type CamNow = {shot: Shot; focus: number; range: number; bokeh: number};

// камера в момент t: now — какой план идёт, head — где голова ведущего
export const cameraAt = (t: number, now: ShotNow, head: THREE.Vector3): CamNow => {
	const d = def(now.shot, now.s, now.cell);
	const age = Math.max(0, t - now.t0);
	const k = age / 10;
	const pos = d.pos.clone();
	const look = d.look.clone();
	if (d.follow) look.lerp(v(head.x, head.y - (d.drop ?? 0.06), head.z), d.follow);
	// наезд — к цели, облёт — вокруг неё
	if (d.push) pos.lerp(look, Math.min(0.5, d.push * k));
	if (d.orbit) {
		const a = d.orbit * k;
		const dx = pos.x - look.x;
		const dz = pos.z - look.z;
		pos.x = look.x + dx * Math.cos(a) + dz * Math.sin(a);
		pos.z = look.z - dx * Math.sin(a) + dz * Math.cos(a);
	}
	if (d.rise) pos.y += d.rise * k;
	// живая камера: еле заметно «дышит» в руках оператора
	const seed = now.id * 3 + 1;
	pos.x += 0.006 * noise(t * 0.5, seed);
	pos.y += 0.005 * noise(t * 0.6, seed + 1);
	look.x += 0.008 * noise(t * 0.4, seed + 2);
	look.y += 0.006 * noise(t * 0.45, seed + 3);
	const focusAt = d.focus === 'head' ? head : look;
	return {shot: {pos, look, fov: d.fov, roll: 0.004 * noise(t * 0.3, seed + 4)}, focus: pos.distanceTo(focusAt), range: d.range ?? 1.2, bokeh: d.bokeh ?? 3.5};
};
