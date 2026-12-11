import React, {useMemo} from 'react';
import * as THREE from 'three';
import {hash3} from '../../lib/rng';
import {Aurora, SPAWN_CURTAINS} from '../../dance/Aurora';
import {FONT, PLANK, SNOW, STONE, bigTree, fox, house, lamp, pick, pile, skyFragment, skyVertex, spruce, vnoise, type House} from '../../dance/Spawn';
import {radialTexture} from '../../dance/textures';
import {Voxels} from '../../dance/voxels';
import type {Atlas, TexName} from '../blocks';
import {TexVoxels, buildDetail, type Detail} from './texvox';
import {BLAST, CRATER, GATE, HILL, RING, WALLS, columnTop, hillH, inPond} from './world3';
import {P3Extras, type Spawn3State} from './extras3';
import type {WarAssets} from '../assets';

// Спавн HolyWorld для третьей части. Тот же спавн, что в ролике с танцем
// (лиса на постаменте, ели, фонари, вечернее небо с сиянием), но:
//  • большая площадь для сражения — каменная, с утоптанным снегом, ~60×54 блока;
//  • вокруг неё — новогодние домики: гирлянды под крышей, светящиеся окна,
//    трубы, ёлочки с огоньками, подарки;
//  • огромная надпись HOLY WORLD далеко на севере, над горами, в дымке:
//    объёмные буквы с обводкой, фаской, внутренней светлой линией, лампочками
//    по контуру, снегом сверху и сосульками снизу.
// Площадь — вокруг (0, 0, 0), север — −z (лиса, надпись), тропа идёт вдоль z.

export const SPAWN3_FOG = '#dfe7ee';
const FOGC = new THREE.Color(SPAWN3_FOG);

// ---------------------------------------------------------------- земля
const G = {x0: -64, z0: -76, w: 128, d: 132};
const PLAZA = {hx: 30, hz: 27, r: 9}; // половины сторон и скругление углов

const inPlaza = (x: number, z: number, grow = 0) => {
	const qx = Math.abs(x + 0.5) - (PLAZA.hx + grow - PLAZA.r);
	const qz = Math.abs(z + 0.5) - (PLAZA.hz + grow - PLAZA.r);
	return Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qz), 0) <= PLAZA.r;
};

export type Ground = 'snow' | 'packed' | 'brick' | 'dark' | 'plank' | 'gold' | 'ice';

export const groundAt = (x: number, z: number): Ground => {
	if (inPond(x + 0.5, z + 0.5)) return 'ice';
	const r = Math.hypot(x + 0.5, z + 0.5);
	// круг в центре: золотое кольцо, тёмный камень, светлый центр
	if (r < 2.2) return 'gold';
	if (r < 5.5) return (Math.floor(Math.atan2(z + 0.5, x + 0.5) / (Math.PI / 8)) & 1) === 0 ? 'dark' : 'brick';
	if (r >= 5.5 && r < 6.6) return 'gold';
	// тропа на север к лисе и на юг
	if (Math.abs(x + 0.5) <= 3 && (z < -PLAZA.hz + 1 || z > PLAZA.hz - 1)) return vnoise(x, z, 2.4, 41) > 0.7 ? 'snow' : 'plank';
	if (inPlaza(x, z)) {
		if (!inPlaza(x, z, -1.2)) return 'dark'; // бордюр
		const n = vnoise(x, z, 3.1, 77);
		if (n > 0.74) return 'snow';
		if (n > 0.6) return 'packed';
		return 'brick';
	}
	if (inPlaza(x, z, 3)) return vnoise(x, z, 2.2, 15) > 0.55 ? 'packed' : 'snow';
	return hash3(x, 2, z, 5) < 0.04 ? 'packed' : 'snow';
};

// пол: каждый блок — клетка 16×16 настоящей текстуры игры
const GT = 16;
const groundTexture = (atlas: Atlas) => {
	const src = atlas.tex.image as HTMLCanvasElement;
	const c = document.createElement('canvas');
	c.width = G.w * GT;
	c.height = G.d * GT;
	const g = c.getContext('2d')!;
	g.imageSmoothingEnabled = false;
	for (let bz = 0; bz < G.d; bz++)
		for (let bx = 0; bx < G.w; bx++) {
			const wx = G.x0 + bx;
			const wz = G.z0 + bz;
			const type = groundAt(wx, wz);
			const h = hash3(wx, 3, wz, 21);
			let name: TexName;
			if (type === 'gold') name = 'gold_block';
			else if (type === 'brick') name = h < 0.08 ? 'cracked_stone_bricks' : h > 0.97 ? 'chiseled_stone_bricks' : 'stone_bricks';
			else if (type === 'dark') name = 'deepslate_bricks';
			else if (type === 'plank') name = 'spruce_planks';
			else if (type === 'packed') name = 'powder_snow';
			else if (type === 'ice') name = 'packed_ice';
			else name = 'snow';
			const [sx, sy] = atlas.tile[name];
			// снег без швов: клетки повёрнуты случайно
			const rot = type === 'snow' || type === 'packed' ? Math.floor(hash3(wx, 7, wz, 22) * 4) : 0;
			if (rot) {
				g.save();
				g.translate(bx * GT + GT / 2, bz * GT + GT / 2);
				g.rotate((rot * Math.PI) / 2);
				g.drawImage(src, sx, sy, GT, GT, -GT / 2, -GT / 2, GT, GT);
				g.restore();
			} else g.drawImage(src, sx, sy, GT, GT, bx * GT, bz * GT, GT, GT);
		}
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.LinearMipmapLinearFilter;
	tex.anisotropy = 8;
	tex.colorSpace = THREE.SRGBColorSpace;
	return tex;
};

const BULBS = ['#ff4a4a', '#ffd23a', '#4adf6a', '#4aa8ff', '#ff7ad8'];
const GLASS = 0x26313d;

type XHouse = House & {chimney?: boolean};
const HOUSES: XHouse[] = [
	// запад (двери на площадь, +x)
	{x: -46, z: -22, sx: 10, sz: 11, h: 7, ridge: 'z', wall: ['#b8322e', '#c43a34', '#a92c28'], trim: '#f1efe8', roof: ['#2c3a2e', '#334436', '#263228'], door: 'px', seed: 11, chimney: true},
	{x: -46, z: -6, sx: 11, sz: 10, h: 6, ridge: 'z', wall: ['#e8dcc2', '#efe4cc', '#dfd2b6'], trim: '#5a3a22', roof: ['#7f222d', '#8e2834', '#6e1c26'], door: 'px', seed: 12},
	{x: -46, z: 9, sx: 10, sz: 11, h: 8, ridge: 'z', wall: ['#2f6b4a', '#367855', '#295e41'], trim: '#f1efe8', roof: ['#6e1c26', '#7f222d', '#5e1820'], door: 'px', seed: 13, chimney: true},
	// восток (двери на площадь, −x)
	{x: 36, z: -22, sx: 10, sz: 11, h: 8, ridge: 'z', wall: ['#3b6fb0', '#4579bb', '#3466a3'], trim: '#f1efe8', roof: ['#b55e28', '#c46a30', '#a65424'], door: 'nx', seed: 14, chimney: true},
	{x: 36, z: -6, sx: 11, sz: 10, h: 6, ridge: 'z', wall: ['#e2b93a', '#e8c444', '#d9ad32'], trim: '#5a3a22', roof: ['#6e1c26', '#7f222d', '#8e2834'], door: 'nx', seed: 15},
	{x: 36, z: 9, sx: 10, sz: 11, h: 7, ridge: 'z', wall: ['#7a2a52', '#86305c', '#6d2549'], trim: '#f1efe8', roof: ['#2f2f3a', '#383845', '#272731'], door: 'nx', seed: 16, chimney: true},
	// юг (двери на площадь, −z)
	{x: -27, z: 33, sx: 12, sz: 9, h: 7, ridge: 'x', wall: ['#5a3d26', '#664530', '#4e3520'], trim: '#e2b93a', roof: ['#1f6f6a', '#257a74', '#1a625e'], door: 'nz', seed: 17, chimney: true},
	{x: 12, z: 33, sx: 12, sz: 9, h: 7, ridge: 'x', wall: ['#c4542a', '#d0602f', '#b64c26'], trim: '#f1efe8', roof: ['#2c3a2e', '#334436', '#263228'], door: 'nz', seed: 18},
	// север, по бокам от лисы (двери на юг)
	{x: -34, z: -56, sx: 12, sz: 10, h: 10, ridge: 'x', wall: ['#5d7a3a', '#688642', '#536e33'], trim: '#f1efe8', roof: ['#6e1c26', '#7f222d', '#5e1820'], door: 'pz', seed: 19, chimney: true},
	{x: 22, z: -56, sx: 12, sz: 10, h: 10, ridge: 'x', wall: ['#b8322e', '#c43a34', '#a92c28'], trim: '#f1efe8', roof: ['#2f4a63', '#36546e', '#294157'], door: 'pz', seed: 20, chimney: true},
];

const xmasHouse = (v: Voxels, o: XHouse) => {
	house(v, o);
	const W = o.ridge === 'z' ? o.sx : o.sz;
	const D = o.ridge === 'z' ? o.sz : o.sx;
	const at = (a: number, y: number, b: number): [number, number, number] => (o.ridge === 'z' ? [o.x + a, y, o.z + b] : [o.x + b, y, o.z + a]);
	// окна светятся тёплым светом
	for (let a = 0; a < W; a++)
		for (let b = 0; b < D; b++)
			for (let y = 1; y < o.h; y++) {
				const [x, yy, z] = at(a, y, b);
				const c = v.get(x, yy, z);
				if (c && c.color === GLASS) v.set(x, yy, z, hash3(x, y, z, o.seed) < 0.75 ? '#ffd27a' : '#ffb24e', 'glow');
			}
	// гирлянда под свесом крыши по обоим скатам
	for (let b = -1; b <= D; b++) {
		const col = BULBS[(b + 50 + o.seed) % BULBS.length];
		for (const a of [-1, W]) {
			const [x, y, z] = at(a, o.h - 1, b);
			if ((b & 1) === 0) v.set(x, y, z, col, 'glow');
		}
	}
	// гирлянда по фронтонам (по краю крыши)
	for (let k = 0; ; k++) {
		const left = -1 + k;
		const right = W - k;
		if (left > right) break;
		if (k % 2 === 1) continue;
		for (const b of [-2, D + 1]) {
			for (const a of [left, right]) {
				const [x, y, z] = at(a, o.h + k, b);
				v.set(x, y, z, BULBS[(k + a + o.seed) % BULBS.length], 'glow');
			}
		}
	}
	// труба
	if (o.chimney) {
		const a = Math.floor(W / 4);
		const b = Math.floor(D / 3);
		const top = o.h + Math.floor(W / 2) + 2;
		for (let y = o.h; y < top; y++) {
			const [x, yy, z] = at(a, y, b);
			v.set(x, yy, z, pick(['#7a3a2a', '#8a4432', '#6c3224'], hash3(x, y, z, 3)));
		}
	}
	// венок у двери и ёлочки с огоньками по углам фасада
	const mid = (n: number) => Math.floor((n - 1) / 2);
	const door: [number, number] =
		o.door === 'nx' ? [o.x - 1, o.z + mid(o.sz)] : o.door === 'px' ? [o.x + o.sx, o.z + mid(o.sz)] : o.door === 'nz' ? [o.x + mid(o.sx), o.z - 1] : [o.x + mid(o.sx), o.z + o.sz];
	const along: [number, number] = o.door === 'nx' || o.door === 'px' ? [0, 1] : [1, 0];
	for (const s of [-3, 3]) {
		const tx = door[0] + along[0] * s + (o.door === 'nx' ? -1 : o.door === 'px' ? 1 : 0);
		const tz = door[1] + along[1] * s + (o.door === 'nz' ? -1 : o.door === 'pz' ? 1 : 0);
		lightTree(v, tx, tz, 5, o.seed + s);
	}
	// подарки у двери
	gift(v, door[0] + along[0] * 1 + (o.door === 'px' ? 1 : o.door === 'nx' ? -1 : 0), door[1] + along[1] * 1 + (o.door === 'pz' ? 1 : o.door === 'nz' ? -1 : 0), o.seed);
};

// ёлочка с огоньками
const lightTree = (v: Voxels, x: number, z: number, h: number, seed: number) => {
	spruce(v, x, z, h, seed, ['#1f5a3a', '#256843', '#2b744b']);
	for (let y = 2; y <= h; y++)
		for (let dx = -2; dx <= 2; dx++)
			for (let dz = -2; dz <= 2; dz++) {
				const c = v.get(x + dx, y, z + dz);
				if (!c || c.kind !== 'solid') continue;
				const out = !v.has(x + dx + 1, y, z + dz) || !v.has(x + dx - 1, y, z + dz) || !v.has(x + dx, y, z + dz + 1) || !v.has(x + dx, y, z + dz - 1);
				if (out && hash3(x + dx, y, z + dz, seed) < 0.22) v.set(x + dx, y, z + dz, BULBS[Math.floor(hash3(dx, y, dz, seed + 1) * BULBS.length)], 'glow');
			}
	v.set(x, h + 2, z, '#ffd34a', 'glow');
};

// подарок: куб с лентой крест-накрест
const gift = (v: Voxels, x: number, z: number, seed: number) => {
	const boxes = ['#c92a2a', '#2a7ac9', '#2fa35a', '#e9b23a', '#a03ac9'];
	const c = boxes[seed % boxes.length];
	const ribbon = seed % 2 ? '#ffe36a' : '#f4f4f4';
	v.set(x, 0, z, c);
	v.set(x, 1, z, ribbon);
	const c2 = boxes[(seed + 2) % boxes.length];
	v.set(x + 1, 0, z, c2);
};

// ---------------------------------------------------------------- мир
const LAMPS: [number, number, 1 | -1][] = [];
for (const z of [-20, -8, 4, 16]) {
	LAMPS.push([-32, z, 1]);
	LAMPS.push([31, z, -1]);
}

// материалы построек по цветам
const paintWorld = (v: TexVoxels) => {
	v.paint(['#4a3322', '#5a3d26'], 'log');
	v.paint(['#1d3a28', '#244731', '#2b5539', '#25705f', '#2a7a68', '#2f8a76', '#34947f', '#1f5a3a', '#256843', '#2b744b'], 'leaves');
	v.paint(STONE, 'cobble');
	v.paint(PLANK, 'planks');
	v.paint(SNOW, 'snow');
	for (const h of HOUSES) {
		v.paint([h.trim], 'planks');
		v.paint(h.roof, 'roof');
	}
	for (const h of HOUSES) v.paint(h.wall, h.wall[0] === '#b8322e' ? 'redbricks' : 'planks');
	v.paint(['#3d2a1c'], 'door');
	v.paint(['#ffd27a', '#ffb24e'], 'window');
	v.paint(['#7a3a2a', '#8a4432', '#6c3224'], 'redbricks');
	v.paint(['#c92a2a', '#2a7ac9', '#2fa35a', '#e9b23a', '#a03ac9', '#ffe36a', '#f4f4f4', '#f0a030', '#e94b8a', '#ffffff'], 'wool');
};

// лиса зеркально по z: стоит на юге площади мордой на север (к площади и надписи)
const mirrorZ = (v: Voxels, oz: number): Voxels => {
	const m = Object.create(v) as Voxels;
	m.set = (x, y, z, c, kind, thin) => v.set(x, y, 2 * oz - z - 1, c, kind, thin);
	return m;
};

const fillWorld = (v: TexVoxels) => {
	paintWorld(v);
	for (const h of HOUSES) if (h !== BLAST_HOUSE) xmasHouse(v, h);
	// постамент и лиса — на юге площади, между домами, смотрит на площадь;
	// север свободен — там над горами видна надпись HOLY WORLD
	v.with('bricks', () => v.box(-7, 0, 35, 6, 2, 46, (x, y, z) => pick(STONE, hash3(x, y, z, 8))));
	v.with('wool', () => fox(mirrorZ(v, 40), 0, 3, 40, 1));
	// большая наряженная ёлка у северо-восточного угла и поменьше — у северо-западного
	bigTree(v, 23, -33, 26);
	bigTree(v, -23, -33, 18);
	for (let i = 0; i < 7; i++) gift(v, 16 + i * 2, -23 - (i % 2), i + 3);
	// фонари вокруг площади
	v.with('log', () => {
		for (const [x, z, d] of LAMPS) lamp(v, x, z, d);
		for (const x of [-20, -8, 8, 20]) lamp(v, x, 29, 1);
	});
	// ели позади домов
	const spr: [number, number, number][] = [
		[-54, -30, 14],
		[-56, -12, 15],
		[-55, 6, 13],
		[-54, 24, 15],
		[52, -30, 15],
		[54, -12, 13],
		[53, 6, 16],
		[52, 24, 14],
		[-40, 46, 14],
		[-12, 48, 15],
		[24, 46, 13],
		[44, 44, 15],
		[-46, -58, 16],
		[-12, -60, 15],
		[10, -62, 14],
		[40, -58, 16],
	];
	for (const [x, z, h] of spr) if (Math.hypot(x - HILL.x, z - HILL.z) > HILL.r + 2) spruce(v, x, z, h, x * 7 + z);
	// сугробы по углам площади
	const piles: [number, number, number, number, number][] = [
		[-29, -25, 3, 2, 2.4],
		[29, -25, 3, 2, 2.4],
		[-29, 25, 3, 2, 2.4],
		[29, 25, 3, 2, 2.4],
		[-8, -33, 2.2, 2, 1.6],
		[8, -33, 2.2, 2, 1.6],
	];
	piles.forEach(([x, z, rx, h, rz], i) => pile(v, x, z, rx, h, rz, 40 + i));
	v.snowCap(0.88, 3);
	return v;
};
const buildWorld = (detail: Detail) => fillWorld(new TexVoxels()).buildTex(detail, 1, {noise: 0.04, seed: 3});

// ---------------------------------------------------------------- горы за площадью
// Хребты на севере — крупные блоки (4 м), в дымке: чем дальше, тем ближе к цвету тумана.
const MZ0 = -37; // первый ряд гор (в блоках по 4 м): за надписью
const MZ1 = -72;
const buildMountains = (detail: Detail) => {
	const v = new TexVoxels();
	const S = 4;
	const ridge = (x: number, z: number) => {
		const n = vnoise(x, z, 9, 301) * 0.65 + vnoise(x, z, 3.5, 302) * 0.35;
		const zf = Math.min(1, Math.max(0, (MZ0 - z) / 18)); // от подножия к дальним хребтам
		const side = Math.min(1, Math.abs(x) / 50); // по бокам горы выше — надпись в «седловине»
		return Math.max(1, Math.round(1 + n * 11 * (0.25 + zf) + zf * 3 + side * 4));
	};
	const rock = new THREE.Color('#6f7f96');
	const snow = new THREE.Color('#f1f5fa');
	const c = new THREE.Color();
	const hs = new Map<string, number>();
	const hAt = (x: number, z: number) => {
		const k = `${x},${z}`;
		let h = hs.get(k);
		if (h === undefined) hs.set(k, (h = ridge(x, z)));
		return h;
	};
	for (let x = -90; x <= 90; x++)
		for (let z = MZ1; z <= MZ0; z++) {
			const h = hAt(x, z);
			// только видимые блоки: от самого низкого соседа до вершины (первый ряд — с земли)
			const lo = z === MZ0 ? 0 : Math.max(0, Math.min(hAt(x + 1, z), hAt(x - 1, z), hAt(x, z + 1), hAt(x, z - 1)) - 1);
			const haze = 0.4 + 0.45 * Math.min(1, (MZ0 - z) / (MZ0 - MZ1));
			for (let y = lo; y < h; y++) {
				const top = y >= h - 2 - Math.round(vnoise(x, z, 2, 9) * 2) && h > 4;
				c.copy(top ? snow : rock)
					.multiplyScalar(0.92 + 0.16 * hash3(x, y, z, 4))
					.lerp(FOGC, haze);
				const hex = c.getHex();
				v.with(top ? 'snowfar' : 'rockfar', () => v.set(x, y, z, hex));
			}
		}
	return v.buildTex(detail, S, {noise: 0.02, seed: 7, sat: 1});
};

// ---------------------------------------------------------------- надпись HOLY WORLD
// Буквы шрифта 5×7, увеличенные вчетверо со сглаживанием углов (Scale2x дважды)
const scale2x = (m: boolean[][]) => {
	const h = m.length;
	const w = m[0].length;
	const at = (y: number, x: number) => (y >= 0 && y < h && x >= 0 && x < w ? m[y][x] : false);
	const out: boolean[][] = Array.from({length: h * 2}, () => Array<boolean>(w * 2).fill(false));
	for (let y = 0; y < h; y++)
		for (let x = 0; x < w; x++) {
			const P = at(y, x);
			const A = at(y - 1, x);
			const B = at(y, x + 1);
			const C = at(y, x - 1);
			const D = at(y + 1, x);
			out[y * 2][x * 2] = C === A && C !== D && A !== B ? A : P;
			out[y * 2][x * 2 + 1] = A === B && A !== C && B !== D ? B : P;
			out[y * 2 + 1][x * 2] = D === C && D !== B && C !== A ? C : P;
			out[y * 2 + 1][x * 2 + 1] = B === D && B !== A && D !== C ? D : P;
		}
	return out;
};

export const SIGN = {z: -132, y: 10, size: 0.85};

const buildSign = (detail: Detail) => {
	const v = new TexVoxels();
	return v.with('ice', () => signInto(v, detail));
};

const signInto = (v: TexVoxels, detail: Detail) => {
	const mask = new Set<string>();
	const has = (x: number, y: number) => mask.has(`${x},${y}`);
	const rows: [string, number][] = [
		['HOLY', 36],
		['WORLD', 0],
	];
	const GW = 20;
	const GAP = 6;
	for (const [word, baseY] of rows) {
		const width = word.length * (GW + GAP) - GAP;
		word.split('').forEach((ch, i) => {
			const g = scale2x(scale2x(FONT[ch].map((r) => r.split('').map((c) => c === '1'))));
			for (let r = 0; r < g.length; r++) for (let c = 0; c < g[0].length; c++) if (g[r][c]) mask.add(`${-Math.floor(width / 2) + i * (GW + GAP) + c},${baseY + g.length - 1 - r}`);
		});
	}
	// расстояние до края буквы (внутри) — для фаски и внутренней линии
	const depth = new Map<string, number>();
	for (const k of mask) {
		const [x, y] = k.split(',').map(Number);
		let d = 0;
		while (d < 4) {
			let ok = true;
			for (let dx = -(d + 1); dx <= d + 1 && ok; dx++) for (let dy = -(d + 1); dy <= d + 1 && ok; dy++) if (!has(x + dx, y + dy)) ok = false;
			if (!ok) break;
			d++;
		}
		depth.set(k, d);
	}
	const mix = (hex: string, k: number) => new THREE.Color(hex).lerp(FOGC, k).getHex();
	const H = 0.3; // дымка на буквах
	// задняя плита-обводка: на 2 блока шире букв, тёмно-синяя; лампочки по внешнему краю
	const plate = new Set<string>();
	for (const k of mask) {
		const [x, y] = k.split(',').map(Number);
		for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) if (Math.abs(dx) + Math.abs(dy) <= 3) plate.add(`${x + dx},${y + dy}`);
	}
	let n = 0;
	for (const k of plate) {
		const [x, y] = k.split(',').map(Number);
		v.set(x, y, 0, mix('#1c3d70', H));
		v.set(x, y, 1, mix('#24508f', H));
		const edge = !plate.has(`${x + 1},${y}`) || !plate.has(`${x - 1},${y}`) || !plate.has(`${x},${y + 1}`) || !plate.has(`${x},${y - 1}`);
		if (edge && hash3(x, y, 0, 55) < 0.42) v.set(x, y, 2, mix(n++ % 3 === 0 ? '#ffd86a' : '#fff1c4', 0.12), 'glow');
	}
	// тело букв: голубой лёд с переходом по высоте, фаска, светлая внутренняя линия
	for (const k of mask) {
		const [x, y] = k.split(',').map(Number);
		const d = depth.get(k)!;
		const row = y >= 36 ? y - 36 : y;
		const kY = row / 27;
		const base = new THREE.Color('#4f97d4').lerp(new THREE.Color('#c6ecfc'), kY);
		for (let z = 2; z <= 4; z++) v.set(x, y, z, base.clone().lerp(FOGC, H).getHex());
		if (d >= 1) {
			let c: THREE.Color;
			if (d === 2)
				c = new THREE.Color('#effaff'); // внутренняя светлая линия
			else c = base.clone().multiplyScalar(1.08);
			v.set(x, y, 5, c.lerp(FOGC, H).getHex());
			if (d >= 3) v.set(x, y, 6, base.clone().lerp(new THREE.Color('#ffffff'), 0.25).lerp(FOGC, H).getHex());
		} else {
			// фаска: верх и левый край светлее, низ и правый — темнее
			const lit = !has(x, y + 1) || !has(x - 1, y);
			v.set(x, y, 5, mix(lit ? '#e8f8ff' : '#2f6fae', H));
		}
		// сосульки под нижними краями
		if (!has(x, y - 1) && hash3(x, y, 1, 77) < 0.55) {
			const len = 1 + Math.floor(hash3(x, y, 2, 78) * 4);
			for (let i = 1; i <= len; i++) v.set(x, y - i, 3, mix(i === len ? '#ffffff' : '#d6eef9', H));
		}
	}
	v.snowCap(0.95, 9, new THREE.Color('#f7fbff').lerp(FOGC, 0.2).getHexString().replace(/^/, '#'), 0.5);
	return v.buildTex(detail, SIGN.size, {noise: 0.03, seed: 9, sat: 1.1});
};

// Снег за краем площади: квадрат 1200 м с дырой под картой земли G (края
// заходят под неё на полметра, там тоже снег — шва не видно)
const snowRingGeometry = () => {
	const v = (x: number, y: number) => new THREE.Vector2(x, y);
	const outer = new THREE.Shape([v(-600, -600), v(600, -600), v(600, 600), v(-600, 600)]);
	const i = 0.5;
	// после поворота на -90° по x мировая z = -y фигуры
	const [x0, x1, z0, z1] = [G.x0 + i, G.x0 + G.w - i, G.z0 + i, G.z0 + G.d - i];
	outer.holes.push(new THREE.Path([v(x0, -z1), v(x0, -z0), v(x1, -z0), v(x1, -z1)]));
	return new THREE.ShapeGeometry(outer);
};

// ---------------------------------------------------------------- третья часть
// северо-восточный домик и ворота со стенами — отдельно: их разносит ТНТ
const BLAST_HOUSE = HOUSES[9];
const fillBlast = (v: TexVoxels, ruined: boolean) => {
	paintWorld(v);
	xmasHouse(v, BLAST_HOUSE);
	// арка над тропой: столбы из каменного кирпича, балка из ели, наверху зубцы
	v.with('bricks', () => {
		for (const x of [GATE.x0, GATE.x0 + 1, GATE.x1 - 1, GATE.x1]) for (let y = 0; y < GATE.h; y++) for (const z of [GATE.z, GATE.z + 1]) v.set(x, y, z, pick(STONE, hash3(x, y, z, 61)));
		for (let x = GATE.x0 - 1; x <= GATE.x1 + 1; x += 2) for (const z of [GATE.z, GATE.z + 1]) v.set(x, GATE.h + 1, z, pick(STONE, hash3(x, 9, z, 62)));
	});
	v.with('log', () => {
		for (let x = GATE.x0; x <= GATE.x1; x++) for (const z of [GATE.z, GATE.z + 1]) v.set(x, GATE.h, z, '#4a3322');
	});
	// стены из булыжника до северных домов, по краю — фонари
	v.with('cobble', () => {
		for (const [a, b] of WALLS) for (let x = a; x <= b; x++) for (let y = 0; y < 3; y++) v.set(x, y, GATE.z, pick(STONE, hash3(x, y, 5, 63)));
	});
	if (ruined) {
		// воронка от ТНТ: блоки ближе неровного радиуса пропадают, дальше — висят, как в игре
		for (const [x, y, z] of [...v.coords()]) {
			const d = Math.hypot(x + 0.5 - BLAST.x, (y + 0.5 - BLAST.y) * 1.2, z + 0.5 - BLAST.z);
			if (d < 6.5 + 2.2 * hash3(x, y, z, 64)) v.delete(x, y, z);
		}
	}
	v.snowCap(0.88, 4);
	return v;
};
const buildBlast = (detail: Detail, ruined: boolean) => fillBlast(new TexVoxels(), ruined).buildTex(detail, 1, {noise: 0.04, seed: 5});

// твёрдые блоки площади (дома, ёлки, фонари, ворота, стены) — для проверки, что бойцы не проходят сквозь них
export const solids3 = (ruined: boolean) => {
	const a = fillWorld(new TexVoxels());
	const b = fillBlast(new TexVoxels(), ruined);
	return (x: number, y: number, z: number) => {
		const c = a.get(x, y, z) ?? b.get(x, y, z);
		return Boolean(c && c.kind !== 'thin');
	};
};

// холм: земля и камень, сверху слой снега; на вершине кольцо обсидиана
const buildHill = (detail: Detail, crater: boolean) => {
	const v = new TexVoxels();
	v.paint(['#6b4a2f', '#74512f', '#5f4128'], 'dirt');
	v.paint(['#7c7d81', '#8a8b8f'], 'stone');
	v.paint(['#2a1d3f', '#24183a'], 'obsidian');
	for (let x = HILL.x - HILL.r; x <= HILL.x + HILL.r; x++)
		for (let z = HILL.z - HILL.r; z <= HILL.z + HILL.r; z++) {
			const h = hillH(x + 0.5, z + 0.5, crater);
			if (h < 0.06) continue;
			const f = Math.floor(h);
			const d = Math.hypot(x + 0.5 - HILL.x, z + 0.5 - HILL.z);
			const burnt = crater && d < CRATER.r + 1;
			for (let y = 0; y < f; y++) v.set(x, y, z, y >= f - 2 ? pick(['#6b4a2f', '#74512f', '#5f4128'], hash3(x, y, z, 71)) : pick(['#7c7d81', '#8a8b8f'], hash3(x, y, z, 72)));
			const top = columnTop(x, z, crater);
			if (!burnt || hash3(x, 1, z, 73) < 0.35) v.set(x, f, z, '#f4f8fb', 'thin', top - f);
			if (!crater && d >= RING.r0 && d <= RING.r1) v.with('obsidian', () => v.set(x, f, z, pick(['#2a1d3f', '#24183a'], hash3(x, f, z, 74))));
		}
	return v.buildTex(detail, 1, {noise: 0.05, seed: 7});
};

// ---------------------------------------------------------------- компонент
export const Spawn3World: React.FC<{t: number; atlas: Atlas; state?: Spawn3State}> = ({t, atlas, state}) => {
	const detail = useMemo(() => buildDetail(atlas), [atlas]);
	const world = useMemo(() => buildWorld(detail), [detail]);
	const ruined = (state?.blast ?? -1) >= 0;
	const crater = (state?.boom ?? -1) >= 0.35;
	const blast = useMemo(() => buildBlast(detail, ruined), [detail, ruined]);
	const hill = useMemo(() => buildHill(detail, crater), [detail, crater]);
	const mountains = useMemo(() => buildMountains(detail), [detail]);
	const sign = useMemo(() => {
		const g = buildSign(detail);
		g.computeBoundingBox();
		return g;
	}, [detail]);
	const ground = useMemo(() => groundTexture(atlas), [atlas]);
	const snowRing = useMemo(snowRingGeometry, []);
	const halo = useMemo(() => radialTexture('rgba(255,200,110,1)', 'rgba(255,170,60,0)', 64, 0.25), []);
	const mist = useMemo(() => radialTexture('rgba(236,241,247,1)', 'rgba(236,241,247,0)', 128, 0.1), []);
	const mats = useMemo(() => [new THREE.MeshBasicMaterial({vertexColors: true, map: detail.tex}), new THREE.MeshBasicMaterial({vertexColors: true, map: detail.tex, fog: false})], [detail]);
	// третья часть: мир темнеет под разломом, краснеет, светлеет к рассвету
	const lit = state ? 1 - 0.55 * (state.dark ?? 0) + 0.12 * (state.dawn ?? 0) : 1;
	const red = state?.red ?? 0;
	mats[0].color.setRGB(lit * (1 + 0.25 * red), lit * (1 - 0.2 * red), lit * (1 - 0.15 * red));
	// горы и надпись — без тумана сцены (дымка уже в цвете), иначе их не видно совсем
	const farMats = useMemo(
		() => [new THREE.MeshBasicMaterial({vertexColors: true, map: detail.tex, fog: false}), new THREE.MeshBasicMaterial({vertexColors: true, map: detail.tex, fog: false})],
		[detail],
	);
	const skyMat = useMemo(() => new THREE.ShaderMaterial({vertexShader: skyVertex, fragmentShader: skyFragment, side: THREE.BackSide, depthWrite: false, fog: false}), []);
	const bb = sign.boundingBox!;
	return (
		<group>
			<mesh material={skyMat} renderOrder={-10}>
				<sphereGeometry args={[480, 32, 16]} />
			</mesh>
			<Aurora t={t} curtains={SPAWN_CURTAINS} />
			<mesh position={[G.x0 + G.w / 2, 0, G.z0 + G.d / 2]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[G.w, G.d]} />
				<meshBasicMaterial map={ground} />
			</mesh>
			{/* снег вокруг: с дырой под площадью — иначе две плоскости спорят по глубине и площадь мигает белым */}
			<mesh geometry={snowRing} position={[0, -0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
				<meshBasicMaterial color="#eef3f8" />
			</mesh>
			<mesh geometry={mountains} material={farMats} />
			{/* надпись: по центру, низ — на высоте SIGN.y, чуть покачивается */}
			<mesh geometry={sign} material={farMats} position={[-(bb.min.x + bb.max.x) / 2, SIGN.y + Math.sin(t * 0.5) * 0.4, SIGN.z]} />
			{/* полосы тумана перед горами и у подножия надписи */}
			{[
				[-90, 10, -118, 150, 26],
				[70, 8, -120, 170, 22],
				[0, 5, -112, 240, 16],
				[-50, 24, -152, 170, 34],
				[60, 26, -156, 160, 34],
			].map(([x, y, z, w, h], i) => (
				<sprite key={i} position={[x, y, z]} scale={[w, h, 1]}>
					<spriteMaterial map={mist} transparent opacity={0.55} depthWrite={false} fog={false} />
				</sprite>
			))}
			<mesh geometry={world} material={mats} />
			<mesh geometry={blast} material={mats} />
			<mesh geometry={hill} material={mats} />
			{LAMPS.map(([x, z, d], i) => (
				<sprite key={i} position={[x + d + 0.5, 3.5, z + 0.5]} scale={[2.2 + Math.sin(t * 3 + i) * 0.15, 2.2 + Math.sin(t * 3 + i) * 0.15, 1]}>
					<spriteMaterial map={halo} transparent opacity={0.55} depthWrite={false} blending={THREE.AdditiveBlending} />
				</sprite>
			))}
		</group>
	);
};

// state — третья часть: ПК, якорь, лёд, разлом, взрывы, погода (без него — спавн как в пробных роликах)
export const Spawn3Field: React.FC<{t: number; atlas: Atlas; state?: Spawn3State; assets?: WarAssets; cam?: THREE.Vector3}> = ({t, atlas, state, assets, cam}) => {
	const lit = state ? 1 - 0.55 * (state.dark ?? 0) + 0.12 * (state.dawn ?? 0) : 1;
	const fog = useMemo(() => new THREE.FogExp2(SPAWN3_FOG, 0.0095), []);
	fog.density = 0.0095 * (state?.fog ?? 1);
	fog.color.set(SPAWN3_FOG).multiplyScalar(lit);
	if (state?.red) fog.color.lerp(new THREE.Color('#7a3040'), 0.5 * state.red);
	return (
		<>
			<hemisphereLight args={['#ffffff', '#b9c6d3', 1.05 * Math.PI * lit]} />
			<directionalLight position={[-4, 9, 7]} color="#ffffff" intensity={1.25 * Math.PI * lit} />
			<primitive object={fog} attach="fog" />
			<Spawn3World t={t} atlas={atlas} state={state} />
			{state && assets && cam ? <P3Extras t={t} state={state} assets={assets} cam={cam} /> : null}
		</>
	);
};
