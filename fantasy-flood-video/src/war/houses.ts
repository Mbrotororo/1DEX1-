import {hash3} from '../lib/rng';
import type {BlockId, VoxelWorld} from './blocks';

// Большие дома на опушке леса вокруг поля, как постройки на спавне сервера:
//  terem — двухэтажный терем: каменный низ, деревянный верх, крыльцо с фонарями, труба
//  manor — каменная усадьба с пристройкой, верхний этаж фахверком
//  tower — сторожевая башня в три этажа с шатровой крышей и домиком сбоку
//  lodge — длинный бревенчатый дом с крыльцом во всю длину и двумя трубами
// Окна светятся тёплым светом, крыши под снегом, дверь смотрит на поле.

export type HouseKind = 'terem' | 'manor' | 'tower' | 'lodge';
export type House = {x: number; z: number; kind: HouseKind; rot: number; r: number};
type Put = (x: number, y: number, z: number, id: BlockId | null) => void;

// полуразмер участка (для выравнивания земли и чтобы ели не росли сквозь дом)
const PLOT: Record<HouseKind, number> = {terem: 8, manor: 9, tower: 8, lodge: 9};

export type Terrain = {
	ext: {x0: number; x1: number; z0: number; z1: number};
	field: {x0: number; x1: number; z0: number; z1: number};
	fieldDist: (x: number, z: number) => number;
	groundHeight: (x: number, z: number) => number;
	nearRift: (x: number, z: number) => number;
};

const KINDS: HouseKind[] = ['terem', 'lodge', 'manor', 'tower'];

// Места под дома: на опушке, на ровной земле, далеко друг от друга
export const planHouses = (T: Terrain): House[] => {
	const out: House[] = [];
	let i = 0;
	const {ext, field} = T;
	// сперва опушка у самого поля (склон потом подровняем террасой), потом плато на гребне
	for (const pass of [
		{dMax: 16, slope: 7, max: 6},
		{dMax: 60, slope: 6, max: 12},
	])
		for (let n = 0; n < 900 && out.length < pass.max; n++) {
			const x = Math.floor(ext.x0 + 14 + hash3(n, 91, pass.dMax, 1) * (ext.x1 - ext.x0 - 28));
			const z = Math.floor(ext.z0 + 14 + hash3(n, 92, pass.dMax, 1) * (ext.z1 - ext.z0 - 28));
			const kind = KINDS[i % KINDS.length];
			const R = PLOT[kind];
			const d = T.fieldDist(x, z);
			if (d < R - 3 || d > pass.dMax || T.nearRift(x, z) < 30 || out.some((h) => Math.hypot(h.x - x, h.z - z) < 26)) continue;
			// за постаментом (север) — только по бокам
			if (z < field.z0 && Math.abs(x) < 24) continue;
			const hs: number[] = [];
			for (let a = -R; a <= R; a += R / 2) for (let b = -R; b <= R; b += R / 2) hs.push(T.groundHeight(x + a + 0.5, z + b + 0.5));
			if (Math.max(...hs) - Math.min(...hs) > pass.slope) continue;
			// дверью к полю
			const dx = Math.max(field.x0 + 10, Math.min(field.x1 - 10, x)) - x;
			const dz = Math.max(field.z0 + 10, Math.min(field.z1 - 10, z)) - z;
			const rot = Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? 1 : 3) : dz > 0 ? 0 : 2;
			out.push({x, z, kind, rot, r: hash3(x, z, 93, 1)});
			i++;
		}
	return out;
};

// насколько близко к краю участка ближайшего дома (< 0 — на участке)
export const nearHouse = (hs: House[], x: number, z: number) => Math.min(...hs.map((h) => Math.hypot(h.x - x, h.z - z) - PLOT[h.kind]));

// ------------------------------------------------------------------ детали
// стены коробкой: углы и столбы — брус, между ними — стена, внутри пусто
const walls = (put: Put, W: number, D: number, y0: number, y1: number, wall: BlockId, frame: BlockId, cols: number[] = []) => {
	for (let x = -W; x <= W; x++)
		for (let z = -D; z <= D; z++) {
			const rim = Math.abs(x) === W || Math.abs(z) === D;
			for (let y = y0; y <= y1; y++) {
				if (!rim) {
					put(x, y, z, null);
					continue;
				}
				const corner = Math.abs(x) === W && Math.abs(z) === D;
				const col = Math.abs(z) === D && cols.includes(x);
				put(x, y, z, corner || col ? frame : wall);
			}
		}
};
const floor = (put: Put, W: number, D: number, y: number, id: BlockId) => {
	for (let x = -W; x <= W; x++) for (let z = -D; z <= D; z++) put(x, y, z, id);
};
// пояс из бруса между этажами (чуть выступает)
const band = (put: Put, W: number, D: number, y: number, id: BlockId) => {
	for (let x = -W; x <= W; x++)
		for (let z = -D; z <= D; z++) {
			const rim = Math.abs(x) === W || Math.abs(z) === D;
			put(x, y, z, rim ? id : 'planks');
		}
};
// двускатная крыша с коньком вдоль x: слои сужаются по z, свес на 1 блок
const gableX = (put: Put, x0: number, x1: number, halfZ: number, y0: number, roof: BlockId, fill: BlockId) => {
	for (let k = 0; k <= halfZ; k++) {
		const r = halfZ - k;
		for (let x = x0; x <= x1; x++) for (let z = -r; z <= r; z++) put(x, y0 + k, z, Math.abs(z) === r || k === halfZ ? roof : fill);
	}
};
// то же с коньком вдоль z
const gableZ = (put: Put, z0: number, z1: number, halfX: number, y0: number, roof: BlockId, fill: BlockId, cx = 0) => {
	for (let k = 0; k <= halfX; k++) {
		const r = halfX - k;
		for (let z = z0; z <= z1; z++) for (let x = -r; x <= r; x++) put(cx + x, y0 + k, z, Math.abs(x) === r || k === halfX ? roof : fill);
	}
};
// шатёр: слои сужаются со всех сторон
const pyramid = (put: Put, half: number, y0: number, roof: BlockId, fill: BlockId) => {
	for (let k = 0; k <= half; k++) {
		const r = half - k;
		for (let x = -r; x <= r; x++) for (let z = -r; z <= r; z++) put(x, y0 + k, z, Math.abs(x) === r || Math.abs(z) === r ? roof : fill);
	}
};
const door = (put: Put, x: number, z: number) => {
	put(x, 1, z, 'doorbot');
	put(x, 2, z, 'doortop');
};
const chimney = (put: Put, x: number, z: number, top: number) => {
	for (let y = 1; y <= top; y++) put(x, y, z, 'redbricks');
};
// крыльцо: настил, два столба, навес под снегом, фонари по бокам двери
const porch = (put: Put, x0: number, x1: number, z: number, depth: number, h: number) => {
	for (let x = x0; x <= x1; x++)
		for (let dz = 1; dz <= depth; dz++) {
			put(x, 0, z + dz, 'planks');
			put(x, h + 1, z + dz, 'roofspruce');
		}
	for (const x of [x0, x1]) for (let y = 1; y <= h; y++) put(x, y, z + depth, 'log');
	put(-1, h, z + 1, 'lantern');
	put(1, h, z + 1, 'lantern');
};
// окна в ряд по стене: вдоль x на стене z = ±D или вдоль z на стене x = ±W
const winX = (put: Put, xs: number[], z: number, y: number) => xs.forEach((x) => put(x, y, z, 'window'));
const winZ = (put: Put, zs: number[], x: number, y: number) => zs.forEach((z) => put(x, y, z, 'window'));

// ------------------------------------------------------------------ дома
const terem = (put: Put, r: number) => {
	const W = 4;
	const D = 3;
	floor(put, W, D, 0, 'pandesite');
	// первый этаж каменный, второй — доски в брусе
	walls(put, W, D, 1, 3, r > 0.5 ? 'bricks' : 'cobble', 'stripped', [-2, 2]);
	band(put, W, D, 4, 'stripped');
	walls(put, W, D, 5, 7, 'planks', 'log', [-2, 2]);
	door(put, 0, D);
	winX(put, [-3, 3], D, 2);
	winX(put, [-3, -1, 1, 3], -D, 2);
	winZ(put, [-1, 1], W, 2);
	winZ(put, [-1, 1], -W, 2);
	winX(put, [-3, -1, 0, 1, 3], D, 6);
	winX(put, [-3, -1, 1, 3], -D, 6);
	winZ(put, [-1, 0, 1], W, 6);
	winZ(put, [-1, 0, 1], -W, 6);
	gableX(put, -W - 1, W + 1, D + 1, 8, 'roofdark', 'darkplanks');
	porch(put, -2, 2, D, 2, 3);
	chimney(put, W - 1, -1, 14);
};

const manor = (put: Put, r: number) => {
	const W = 5;
	const D = 4;
	floor(put, W, D, 0, 'bricks');
	walls(put, W, D, 1, 4, 'bricks', 'chiseled', [-3, 0, 3]);
	band(put, W, D, 5, 'darkplanks');
	walls(put, W, D, 6, 8, 'oakplanks', 'darkplanks', [-3, -1, 1, 3]);
	door(put, 0, D);
	put(0, 3, D, 'chiseled');
	winX(put, [-4, -2, 2, 4], D, 2);
	winX(put, [-4, -2, 2, 4], D, 3);
	winX(put, [-4, -2, 0, 2, 4], -D, 3);
	winZ(put, [-2, 0, 2], W, 3);
	winZ(put, [-2, 0, 2], -W, 3);
	winX(put, [-4, -2, 0, 2, 4], D, 7);
	winX(put, [-4, -2, 0, 2, 4], -D, 7);
	winZ(put, [-2, 0, 2], W, 7);
	winZ(put, [-2, 0, 2], -W, 7);
	gableZ(put, -D - 1, D + 1, W + 1, 9, 'roofspruce', 'planks');
	// пристройка сбоку: кухня с трубой
	const side = r > 0.5 ? 1 : -1;
	for (let x = W + 1; x <= W + 5; x++)
		for (let z = -2; z <= 2; z++) {
			const ax = side * x;
			put(ax, 0, z, 'cobble');
			const rim = x === W + 5 || Math.abs(z) === 2;
			for (let y = 1; y <= 3; y++) put(ax, y, z, rim ? (Math.abs(z) === 2 && x === W + 5 ? 'stripped' : 'cobble') : null);
			for (let y = 4; y <= 4; y++) put(ax, y, z, 'roofdark');
		}
	put(side * (W + 3), 2, 2, 'window');
	put(side * (W + 5), 2, 0, 'window');
	chimney(put, side * (W + 4), 0, 7);
	porch(put, -2, 2, D, 2, 4);
};

const tower = (put: Put, r: number) => {
	const W = 3;
	floor(put, W, W, 0, 'cobble');
	walls(put, W, W, 1, 12, r > 0.5 ? 'bricks' : 'mossy', 'stripped');
	band(put, W, W, 4, 'stripped');
	band(put, W, W, 8, 'stripped');
	door(put, 0, W);
	for (const y of [6, 10]) {
		winX(put, [-1, 1], W, y);
		winX(put, [-1, 1], -W, y);
		winZ(put, [-1, 1], W, y);
		winZ(put, [-1, 1], -W, y);
	}
	winX(put, [-1, 1], W, 2);
	// зубцы и шатёр
	pyramid(put, W + 1, 13, 'roofdark', 'darkplanks');
	put(0, 18, 0, 'lantern');
	// домик у подножия башни
	for (let x = W + 1; x <= W + 7; x++)
		for (let z = -2; z <= 2; z++) {
			put(x, 0, z, 'planks');
			const rim = x === W + 7 || Math.abs(z) === 2;
			for (let y = 1; y <= 3; y++) put(x, y, z, rim ? (Math.abs(z) === 2 && (x === W + 7 || x === W + 4) ? 'log' : 'planks') : null);
		}
	gableZ(put, -3, 3, 4, 4, 'roofspruce', 'planks', W + 4);
	put(W + 4, 1, 2, 'doorbot');
	put(W + 4, 2, 2, 'doortop');
	winX(put, [W + 2, W + 6], 2, 2);
	put(W + 7, 2, 0, 'window');
};

const lodge = (put: Put, r: number) => {
	const W = 6;
	const D = 3;
	floor(put, W, D, 0, 'planks');
	walls(put, W, D, 1, 4, r > 0.5 ? 'oaklog' : 'log', 'stripped', [-3, 0, 3]);
	door(put, -1, D);
	door(put, 1, D);
	put(-1, 3, D, 'stripped');
	put(1, 3, D, 'stripped');
	put(0, 1, D, 'stripped');
	put(0, 2, D, 'stripped');
	winX(put, [-5, -4, 4, 5], D, 2);
	winX(put, [-5, -4, -2, 2, 4, 5], D, 3);
	winX(put, [-5, -4, -1, 1, 4, 5], -D, 2);
	winZ(put, [-1, 1], W, 2);
	winZ(put, [-1, 1], -W, 2);
	gableX(put, -W - 1, W + 1, D + 2, 5, 'roofdark', 'darkplanks');
	// крыльцо во всю длину
	for (let x = -W; x <= W; x++) {
		put(x, 0, D + 1, 'planks');
		put(x, 0, D + 2, 'planks');
		put(x, 4, D + 2, 'roofspruce');
	}
	for (const x of [-W, -2, 2, W]) for (let y = 1; y <= 3; y++) put(x, y, D + 2, 'log');
	put(-3, 3, D + 1, 'lantern');
	put(3, 3, D + 1, 'lantern');
	chimney(put, -W + 1, 0, 11);
	chimney(put, W - 1, 0, 11);
};

const BUILD: Record<HouseKind, (put: Put, r: number) => void> = {terem, manor, tower, lodge};

// Поставить дома в мир: выровнять участок (холм срезать, ямы засыпать землёй со снегом)
export const placeHouses = (w: VoxelWorld, hs: House[], groundHeight: (x: number, z: number) => number) => {
	for (const h of hs) {
		const R = PLOT[h.kind];
		// локальное +z (перед, дверь) смотрит к полю
		const tf = (x: number, z: number): [number, number] => (h.rot === 0 ? [x, z] : h.rot === 1 ? [z, -x] : h.rot === 2 ? [-x, -z] : [-z, x]);
		let sum = 0;
		let n = 0;
		for (let x = -R; x <= R; x++)
			for (let z = -R; z <= R; z++) {
				sum += groundHeight(h.x + x + 0.5, h.z + z + 0.5);
				n++;
			}
		const base = Math.round(sum / n);
		for (let x = -R - 1; x <= R + 1; x++)
			for (let z = -R - 1; z <= R + 1; z++) {
				const g = groundHeight(h.x + x + 0.5, h.z + z + 0.5);
				// край участка — мягкий: срезаем не выше чем на блок от соседей
				const edge = Math.abs(x) > R || Math.abs(z) > R;
				const top = edge ? Math.max(base, g - 1) : base;
				for (let y = top; y < g; y++) w.set(h.x + x, y, h.z + z, null);
				if (g > top) w.set(h.x + x, top - 1, h.z + z, 'snow');
				if (!edge && g < base) for (let y = g - 1; y < base; y++) w.set(h.x + x, y, h.z + z, y === base - 1 ? 'snow' : 'dirt');
			}
		const put: Put = (x, y, z, id) => {
			const [a, b] = tf(x, z);
			w.set(h.x + a, base + y - 1, h.z + b, id);
		};
		BUILD[h.kind](put, h.r);
	}
};
