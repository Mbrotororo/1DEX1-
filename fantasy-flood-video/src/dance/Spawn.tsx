import React, {useMemo} from 'react';
import * as THREE from 'three';
import {hash3} from '../lib/rng';
import {Aurora, SPAWN_CURTAINS} from './Aurora';
import {radialTexture} from './textures';
import {Voxels} from './voxels';

// Новогодний спавн HolyWorld 2026 (по скринам): заснеженная площадь с
// деревянной тропой, домики с заснеженными крышами, большая лиса на постаменте,
// надпись HOLY WORLD и огромные снежинки в небе, наряженная ёлка, ели,
// замёрзший пруд с бирюзовыми берегами, фонари и пиксель-арт логотип HW.
// Танцоры стоят в центре площади (0, 0, 0), камера смотрит в сторону -z.

export const pick = (arr: string[], h: number) => arr[Math.min(arr.length - 1, Math.floor(h * arr.length))];

// гладкий шум на сетке (для пятен снега на тропе)
export const vnoise = (x: number, z: number, cell: number, seed: number) => {
	const gx = Math.floor(x / cell);
	const gz = Math.floor(z / cell);
	const fx = x / cell - gx;
	const fz = z / cell - gz;
	const s = (v: number) => v * v * (3 - 2 * v);
	const a = hash3(gx, 0, gz, seed);
	const b = hash3(gx + 1, 0, gz, seed);
	const c = hash3(gx, 0, gz + 1, seed);
	const d = hash3(gx + 1, 0, gz + 1, seed);
	const u = s(fx);
	const w = s(fz);
	return a + (b - a) * u + (c - a) * w + (a - b - c + d) * u * w;
};

// ---------------------------------------------------------------- земля
const GROUND = {x0: -48, z0: -72, w: 96, d: 104};
const PX = 8; // пикселей текстуры на блок

export const SNOW = ['#e6edf4', '#eef3f8', '#f3f7fa', '#f3f7fa', '#f8fafc'];
export const DIRT = ['#4c3526', '#5e4230', '#6f4f37', '#7d5a3e'];
export const PACKED = ['#c9d8e4', '#d3e0ea', '#dce7ef'];
export const PLANK = ['#5f4029', '#6e4b2f', '#7a5535'];

type Ground = 'snow' | 'dirt' | 'plank' | 'packed';

const groundAt = (bx: number, bz: number): Ground => {
	const snowy = vnoise(bx, bz, 2.6, 41);
	// тропа к лисе
	if (bx >= -2 && bx <= 2 && bz >= -30 && bz <= 30) {
		if (snowy > 0.68) return 'snow';
		return hash3(bx, 1, bz, 3) < 0.3 ? 'dirt' : 'plank';
	}
	// утоптанная площадь вокруг танцоров
	const r = Math.hypot(bx + 0.5, bz + 1.5);
	if (r < 10.5) {
		const n = vnoise(bx, bz, 2.2, 77) + (r / 10.5) * 0.35;
		if (n < 0.42) return 'dirt';
		if (n < 0.7) return 'packed';
		return 'snow';
	}
	return hash3(bx, 2, bz, 5) < 0.04 ? 'packed' : 'snow';
};

const groundTexture = () => {
	const c = document.createElement('canvas');
	c.width = GROUND.w * PX;
	c.height = GROUND.d * PX;
	const g = c.getContext('2d')!;
	const img = g.createImageData(c.width, c.height);
	// цвета пишем как есть (sRGB), текстура помечена как sRGB
	for (let bz = 0; bz < GROUND.d; bz++) {
		for (let bx = 0; bx < GROUND.w; bx++) {
			const wx = GROUND.x0 + bx;
			const wz = GROUND.z0 + bz;
			const type = groundAt(wx, wz);
			for (let py = 0; py < PX; py++) {
				for (let px = 0; px < PX; px++) {
					const h = hash3(wx * PX + px, wz * PX + py, 9, 13);
					let hex: string;
					if (type === 'snow') hex = pick(SNOW, h);
					else if (type === 'dirt') hex = pick(DIRT, h);
					else if (type === 'packed') hex = pick(PACKED, h);
					else {
						// еловые доски: полосы по 4 пикселя со швами
						const row = py % 4;
						const plank = Math.floor(py / 4) + (wz & 1) * 2;
						hex = row === 3 || (px === ((plank * 3 + wx) & 7) && row !== 3) ? '#3f2b1b' : pick(PLANK, hash3(wx, plank, wz, 4) * 0.7 + h * 0.3);
					}
					const n = parseInt(hex.slice(1), 16);
					const i = ((bz * PX + py) * c.width + bx * PX + px) * 4;
					img.data[i] = (n >> 16) & 255;
					img.data[i + 1] = (n >> 8) & 255;
					img.data[i + 2] = n & 255;
					img.data[i + 3] = 255;
				}
			}
		}
	}
	g.putImageData(img, 0, 0);
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.LinearMipmapLinearFilter;
	tex.anisotropy = 8;
	return tex;
};

// ---------------------------------------------------------------- постройки
export type House = {x: number; z: number; sx: number; sz: number; h: number; ridge: 'x' | 'z'; wall: string[]; trim: string; roof: string[]; door: 'nx' | 'px' | 'nz' | 'pz'; seed: number};

export const STONE = ['#7c7d81', '#8a8b8f', '#96979b'];
const GLASS = '#26313d';

export const house = (v: Voxels, o: House) => {
	// локальные оси: a — поперёк конька (скат), b — вдоль конька
	const W = o.ridge === 'z' ? o.sx : o.sz;
	const D = o.ridge === 'z' ? o.sz : o.sx;
	const at = (a: number, y: number, b: number, c: string, kind: 'solid' | 'glow' = 'solid') => {
		if (o.ridge === 'z') v.set(o.x + a, y, o.z + b, c, kind);
		else v.set(o.x + b, y, o.z + a, c, kind);
	};
	const wallC = (a: number, y: number, b: number) => pick(o.wall, hash3(a, y, b, o.seed));
	for (let y = 0; y < o.h; y++) {
		for (let a = 0; a < W; a++) {
			for (let b = 0; b < D; b++) {
				const edgeA = a === 0 || a === W - 1;
				const edgeB = b === 0 || b === D - 1;
				if (!edgeA && !edgeB) continue;
				const corner = edgeA && edgeB;
				let c: string;
				if (y === 0) c = pick(STONE, hash3(a, y, b, 2));
				else if (corner || y === o.h - 1) c = o.trim;
				else {
					const u = edgeA ? b : a; // координата вдоль стены
					const win = (y === 2 || y === 3 || (o.h >= 8 && (y === o.h - 3 || y === o.h - 4))) && u % 3 === 2 && u < (edgeA ? D : W) - 1;
					c = win ? GLASS : wallC(a, y, b);
				}
				at(a, y, b, c);
			}
		}
	}
	// дверь и фонарик над ней — посередине стены со стороны площади
	const doorSide = o.door;
	const mid = (n: number) => Math.floor((n - 1) / 2);
	const doorAt = (y: number, c: string, kind: 'solid' | 'glow' = 'solid') => {
		if (doorSide === 'nx') v.set(o.x, y, o.z + mid(o.sz), c, kind);
		if (doorSide === 'px') v.set(o.x + o.sx - 1, y, o.z + mid(o.sz), c, kind);
		if (doorSide === 'nz') v.set(o.x + mid(o.sx), y, o.z, c, kind);
		if (doorSide === 'pz') v.set(o.x + mid(o.sx), y, o.z + o.sz - 1, c, kind);
	};
	doorAt(1, '#3d2a1c');
	doorAt(2, '#3d2a1c');
	doorAt(3, '#ffcf6a', 'glow');
	// двускатная крыша со свесом
	for (let k = 0; ; k++) {
		const left = -1 + k;
		const right = W - k;
		if (left > right) break;
		const y = o.h + k;
		for (let b = -1; b <= D; b++) {
			at(left, y, b, pick(o.roof, hash3(left, y, b, o.seed + 1)));
			if (right !== left) at(right, y, b, pick(o.roof, hash3(right, y, b, o.seed + 1)));
		}
		// фронтоны
		for (let a = left + 1; a < right; a++) {
			at(a, y, 0, wallC(a, y, 0));
			at(a, y, D - 1, wallC(a, y, D - 1));
		}
	}
};

const HOUSES: House[] = [
	// жёлтый дом с бордовой крышей (справа от площади)
	{x: 13, z: -12, sx: 8, sz: 9, h: 6, ridge: 'z', wall: ['#e2b93a', '#e8c444', '#d9ad32'], trim: '#5a3a22', roof: ['#6e1c26', '#7f222d', '#8e2834'], door: 'nx', seed: 1},
	// пурпурный дом (слева)
	{x: -23, z: -11, sx: 8, sz: 9, h: 6, ridge: 'z', wall: ['#7a2a52', '#86305c', '#6d2549'], trim: '#3e2a1c', roof: ['#3b2c2a', '#47332e', '#2f2422'], door: 'px', seed: 2},
	// синий дом с рыжей крышей (слева сзади)
	{x: -26, z: -29, sx: 11, sz: 8, h: 7, ridge: 'x', wall: ['#3b86c8', '#4592d2', '#3279ba'], trim: '#5a3a22', roof: ['#b55e28', '#c46a30', '#a65424'], door: 'pz', seed: 3},
	// высокий зелёный дом за лисой
	{x: -16, z: -50, sx: 7, sz: 8, h: 10, ridge: 'z', wall: ['#5d7a3a', '#688642', '#536e33'], trim: '#3e2a1c', roof: ['#2f4a63', '#36546e', '#294157'], door: 'pz', seed: 4},
	// оранжевый дом справа сзади
	{x: 12, z: -52, sx: 9, sz: 8, h: 7, ridge: 'x', wall: ['#c4542a', '#d0602f', '#b64c26'], trim: '#4a3020', roof: ['#2f2f3a', '#383845', '#272731'], door: 'pz', seed: 5},
	// тёмный еловый дом справа
	{x: 25, z: -26, sx: 8, sz: 10, h: 6, ridge: 'z', wall: ['#5a3d26', '#664530', '#4e3520'], trim: '#e2b93a', roof: ['#1f6f6a', '#257a74', '#1a625e'], door: 'nx', seed: 6},
];

export const spruce = (v: Voxels, x: number, z: number, height: number, seed: number, leaves = ['#1d3a28', '#244731', '#2b5539']) => {
	for (let y = 0; y < height - 1; y++) v.set(x, y, z, '#4a3322');
	const maxR = height * 0.3;
	for (let y = 2; y <= height; y++) {
		const k = (y - 2) / (height - 2);
		const ring = (y + seed) % 2 === 0 ? 1 : 0.62;
		const r = Math.max(0.6, maxR * (1 - k) * ring + 0.4);
		const ri = Math.ceil(r);
		for (let dx = -ri; dx <= ri; dx++)
			for (let dz = -ri; dz <= ri; dz++) {
				if (dx * dx + dz * dz > r * r + 0.3) continue;
				if (dx === 0 && dz === 0 && y < height - 1) continue;
				v.set(x + dx, y, z + dz, pick(leaves, hash3(x + dx, y, z + dz, seed)));
			}
	}
	v.set(x, height + 1, z, leaves[1]);
};

// наряженная ёлка: бирюзовая, с шарами и звездой
export const bigTree = (v: Voxels, x: number, z: number, height: number) => {
	const leaves = ['#25705f', '#2a7a68', '#2f8a76', '#34947f'];
	for (let y = 0; y < 3; y++) v.set(x, y, z, '#4a3322');
	const maxR = height * 0.32;
	const rAt = (y: number) => {
		const k = (y - 2) / (height - 2);
		const tier = 0.72 + 0.28 * (((y + 1) % 4) / 3);
		return Math.max(0.6, maxR * (1 - k) * tier + 0.5);
	};
	for (let y = 2; y <= height; y++) {
		const r = rAt(y);
		const ri = Math.ceil(r);
		for (let dx = -ri; dx <= ri; dx++) for (let dz = -ri; dz <= ri; dz++) if (dx * dx + dz * dz <= r * r + 0.3) v.set(x + dx, y, z + dz, pick(leaves, hash3(dx, y, dz, 31)));
	}
	// шары
	const balls: [number, number, string, string][] = [];
	for (let i = 0; i < 16; i++) {
		const y = 4 + Math.floor(hash3(i, 1, 2, 5) * (height - 9));
		const a = i * 2.39996 + hash3(i, 2, 3, 6) * 0.6;
		const kind = i % 3;
		balls.push([y, a, kind === 0 ? '#c92a2a' : kind === 1 ? '#f0a030' : '#e94b8a', kind === 1 ? '#ffe36a' : '#ffffff']);
	}
	for (const [y, a, c, stripe] of balls) {
		const r = rAt(y) + 0.4;
		const cx = x + Math.cos(a) * r;
		const cz = z + Math.sin(a) * r;
		for (let dx = -2; dx <= 2; dx++)
			for (let dy = -2; dy <= 2; dy++)
				for (let dz = -2; dz <= 2; dz++) {
					const px = Math.round(cx) + dx;
					const pz = Math.round(cz) + dz;
					if ((px - cx) ** 2 + dy * dy + (pz - cz) ** 2 > 1.7) continue;
					v.set(px, y + dy, pz, dy === 0 ? stripe : c);
				}
	}
	// звезда
	const top = height + 1;
	for (const [dx, dy] of [
		[0, 0],
		[0, 1],
		[0, 2],
		[-1, 1],
		[1, 1],
		[0, 3],
	])
		v.set(x + dx, top + dy, z, '#ffd34a', 'glow');
};

// лиса из эллипсоидов: сидит, смотрит на площадь (+z)
export const fox = (v: Voxels, ox: number, oy: number, oz: number, s: number) => {
	const ORANGE = ['#cc6a28', '#d8742c', '#e0823a'];
	const WHITE = ['#ece8e0', '#f3f0ea', '#faf8f4'];
	const DARK = '#2d211b';
	const ell = (x: number, y: number, z: number, cx: number, cy: number, cz: number, rx: number, ry: number, rz: number) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1;
	const TAIL: [number, number, number, number][] = [
		[0, 1.6, -4.2, 1.6],
		[2.2, 1.4, -4.6, 1.9],
		[4.0, 1.3, -3.4, 2.0],
		[5.0, 1.3, -1.2, 1.9],
		[5.0, 1.3, 1.2, 1.7],
		[4.0, 1.4, 3.0, 1.4],
	];
	const inTail = (x: number, y: number, z: number) => {
		for (let i = 0; i < TAIL.length - 1; i++) {
			const [ax, ay, az, ar] = TAIL[i];
			const [bx, by, bz, br] = TAIL[i + 1];
			const dx = bx - ax;
			const dy = by - ay;
			const dz = bz - az;
			const u = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy + (z - az) * dz) / (dx * dx + dy * dy + dz * dz)));
			const r = ar + (br - ar) * u;
			if ((x - ax - dx * u) ** 2 + (y - ay - dy * u) ** 2 + (z - az - dz * u) ** 2 <= r * r) return i + u;
		}
		return -1;
	};
	const R = Math.ceil(8 * s);
	for (let ix = -R; ix <= R; ix++)
		for (let iy = 0; iy <= Math.ceil(19 * s); iy++)
			for (let iz = -R; iz <= R; iz++) {
				const x = (ix + 0.5) / s;
				const y = (iy + 0.5) / s;
				const z = (iz + 0.5) / s;
				const body = ell(x, y, z, 0, 5.2, -0.8, 4.2, 5.2, 3.8) || ell(x, y, z, 3.0, 2.6, -1.2, 2.0, 2.6, 3.0) || ell(x, y, z, -3.0, 2.6, -1.2, 2.0, 2.6, 3.0);
				const neck = ell(x, y, z, 0, 8.5, 0.8, 3.0, 3.0, 2.8);
				const head = ell(x, y, z, 0, 11.6, 1.2, 3.6, 3.1, 3.0);
				const snout = ell(x, y, z, 0, 10.7, 4.2, 1.7, 1.3, 1.9);
				const leg = Math.abs(Math.abs(x) - 1.5) <= 0.9 && y >= 0 && y <= 6 && z >= 1.2 && z <= 2.9;
				let ear = false;
				if (y >= 13.6 && y <= 17.8) {
					const hw = (17.8 - y) * 0.5;
					ear = Math.abs(Math.abs(x) - 2.1) <= hw && Math.abs(z - 0.6) <= 0.75;
				}
				const tail = inTail(x, y, z);
				if (!body && !neck && !head && !snout && !leg && !ear && tail < 0) continue;
				const h = hash3(ix, iy, iz, 71);
				let c = pick(ORANGE, h);
				if (snout) c = z > 5.6 && y > 10.4 ? DARK : pick(WHITE, h);
				else if (head && y < 11.0 && Math.abs(x) > 1.2) c = pick(WHITE, h);
				else if ((body || neck) && z > 1.6 && y > 3.2 && y < 10.5 && Math.abs(x) < 2.4) c = pick(WHITE, h);
				else if (leg && y < 1.6) c = DARK;
				else if (ear && y > 16.4) c = DARK;
				else if (tail >= 3.9) c = pick(WHITE, h);
				v.set(ox + ix, oy + iy, oz + iz, c);
			}
	// глаза
	for (const side of [-1, 1]) {
		const ix = Math.round(side * 1.6 * s - 0.5 * (side < 0 ? 1 : 0));
		const iy = Math.floor(12.3 * s);
		for (let iz = R; iz >= -R; iz--) {
			if (v.has(ox + ix, oy + iy, oz + iz)) {
				v.set(ox + ix, oy + iy, oz + iz, DARK);
				break;
			}
		}
	}
};

export const lamp = (v: Voxels, x: number, z: number, dir: 1 | -1) => {
	for (let y = 0; y < 5; y++) v.set(x, y, z, '#5a3d26');
	v.set(x + dir, 4, z, '#5a3d26');
	v.set(x + dir, 3, z, '#ffbe5c', 'glow');
};

export const pile = (v: Voxels, cx: number, cz: number, rx: number, h: number, rz: number, seed: number) => {
	for (let x = Math.floor(cx - rx); x <= Math.ceil(cx + rx); x++)
		for (let z = Math.floor(cz - rz); z <= Math.ceil(cz + rz); z++)
			for (let y = 0; y < h; y++) {
				if (((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5) / h) ** 2 + ((z + 0.5 - cz) / rz) ** 2 > 1) continue;
				v.set(x, y, z, pick(SNOW, hash3(x, y, z, seed)));
			}
};

// пруд: бирюзовые берега, вода — отдельная плоскость
const POND = {x0: -17, x1: -9, z0: -6, z1: 6};
const TEAL = ['#257a72', '#2f8c80', '#3a9d90'];

const LAMPS: [number, number, 1 | -1][] = [
	[-5, -9, 1],
	[5, -9, -1],
	[-5, -21, 1],
	[5, -21, -1],
	[-11, 9, 1],
	[11, 8, -1],
];

const SPRUCES: [number, number, number][] = [
	[-11, -16, 13],
	[-30, -14, 15],
	[-31, -38, 16],
	[-24, -50, 14],
	[-5, -58, 15],
	[5, -62, 13],
	[24, -40, 15],
	[34, -12, 14],
	[33, -44, 16],
	[-36, -24, 13],
	[-16, 13, 12],
	[17, 12, 12],
	[-28, 4, 13],
	[29, 2, 13],
	[22, -62, 14],
	[-38, -54, 15],
];

const buildWorld = () => {
	const v = new Voxels();
	for (const h of HOUSES) house(v, h);
	for (const [x, z, h] of SPRUCES) spruce(v, x, z, h, x * 7 + z);
	bigTree(v, 16, -30, 24);
	// постамент и большая лиса, рядом лисёнок
	v.box(-6, 0, -42, 5, 2, -31, (x, y, z) => pick(STONE, hash3(x, y, z, 8)));
	fox(v, 0, 3, -37, 1);
	v.box(-12, 0, -36, -7, 0, -31, (x, y, z) => pick(STONE, hash3(x, y, z, 9)));
	fox(v, -10, 1, -34, 0.55);
	// каменные стенки, обрамляющие площадь
	for (let x = 7; x <= 12; x++) for (let y = 0; y < 2; y++) v.set(x, y, -14, pick(STONE, hash3(x, y, 1, 10)));
	for (let x = -12; x <= -7; x++) for (let y = 0; y < 2; y++) v.set(x, y, -14, pick(STONE, hash3(x, y, 2, 10)));
	// пруд
	for (let x = POND.x0; x <= POND.x1; x++)
		for (let z = POND.z0; z <= POND.z1; z++) {
			const edge = x === POND.x0 || x === POND.x1 || z === POND.z0 || z === POND.z1;
			if (edge) {
				v.set(x, 0, z, pick(TEAL, hash3(x, 0, z, 11)));
				if (hash3(x, 1, z, 12) < 0.45) v.set(x, 1, z, pick(TEAL, hash3(x, 1, z, 13)));
			}
		}
	// бирюзовые кусты у пруда
	for (const [x, z] of [
		[-18, 2],
		[-18, -3],
		[-12, 7],
		[-8, -5],
		[-15, -7],
	] as [number, number][])
		v.box(x - 1, 0, z - 1, x, 1, z, (bx, by, bz) => (hash3(bx, by, bz, 14) < 0.75 ? pick(['#1f8f78', '#28a088', '#33b096'], hash3(bx, by, bz, 15)) : null));
	for (const [x, z, d] of LAMPS) lamp(v, x, z, d);
	// сугробы
	const piles: [number, number, number, number, number][] = [
		[-9, 3, 2.6, 2, 2],
		[9, 4, 3, 2, 2.2],
		[-7, -12, 2.2, 2, 1.6],
		[8, -12, 2.4, 2, 1.6],
		[19, -16, 3, 3, 2.4],
		[-19, -15, 3, 2, 2.4],
		[-20, 8, 3.4, 2, 2.6],
		[20, 6, 3.6, 2, 2.6],
		[4, -27, 2, 2, 2],
		[-4, -27, 2, 2, 2],
	];
	piles.forEach(([x, z, rx, h, rz], i) => pile(v, x, z, rx, h, rz, 20 + i));
	v.snowCap(0.85, 3);
	return v.build(1, 0.05, 3);
};

// ---------------------------------------------------------------- HOLY WORLD
export const FONT: Record<string, string[]> = {
	H: ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
	O: ['01110', '10001', '10001', '10001', '10001', '10001', '01110'],
	L: ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
	Y: ['10001', '10001', '01010', '00100', '00100', '00100', '00100'],
	W: ['10001', '10001', '10001', '10101', '10101', '11011', '10001'],
	R: ['11110', '10001', '10001', '11110', '10100', '10010', '10001'],
	D: ['11110', '10001', '10001', '10001', '10001', '10001', '11110'],
};

export const LETTER_SIZE = 1.15;

const buildLetters = () => {
	const v = new Voxels();
	const mask = new Set<string>();
	const rows: [string, number][] = [
		['HOLY', 10],
		['WORLD', 0],
	];
	for (const [word, baseY] of rows) {
		const width = word.length * 7 - 2;
		word.split('').forEach((ch, i) => {
			const g = FONT[ch];
			for (let r = 0; r < 7; r++)
				for (let c = 0; c < 5; c++) {
					if (g[r][c] !== '1') continue;
					const x = -Math.floor(width / 2) + i * 7 + c;
					const y = baseY + 6 - r;
					mask.add(`${x},${y}`);
				}
		});
	}
	for (const k of mask) {
		const [x, y] = k.split(',').map(Number);
		const tone = ['#8fcbeb', '#9fd5f0', '#afdff5', '#bfe6f7'];
		for (let z = 0; z < 2; z++) v.set(x, y, z, pick(tone, ((y % 10) + 3) / 13));
		// тёмная обводка сзади, на блок шире
		for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) if (!mask.has(`${x + dx},${y + dy}`)) v.set(x + dx, y + dy, -1, '#3a6fae');
	}
	v.snowCap(1, 5, '#f6f9fc', 0.45);
	return v.build(LETTER_SIZE, 0.04, 5);
};

// ---------------------------------------------------------------- снежинка
export const buildFlake = () => {
	const v = new Voxels();
	const put = (x: number, y: number, c: string) => v.set(Math.round(x), Math.round(y), 0, c);
	for (let a = 0; a < 6; a++) {
		const th = (a * Math.PI) / 3 + Math.PI / 2;
		for (let r = 0; r <= 6.5; r += 0.5) put(Math.cos(th) * r, Math.sin(th) * r, r > 5.5 ? '#e4f7f4' : '#8fd3cc');
		for (const sgn of [-1, 1]) {
			const bx = Math.cos(th) * 3.6;
			const by = Math.sin(th) * 3.6;
			const bth = th + (sgn * Math.PI) / 3;
			for (let r = 0.5; r <= 2.2; r += 0.5) put(bx + Math.cos(bth) * r, by + Math.sin(bth) * r, '#bfe9e6');
		}
	}
	for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) put(x, y, '#67c0b8');
	const g = v.build(0.9, 0.03, 9);
	g.translate(-0.45, -0.45, -0.45);
	return g;
};

export const FLAKES: {p: [number, number, number]; s: number; ph: number}[] = [
	{p: [-40, 26, -60], s: 1.2, ph: 0},
	{p: [41, 30, -60], s: 1.3, ph: 1.7},
	{p: [-31, 46, -66], s: 1, ph: 3.1},
	{p: [33, 47, -66], s: 1, ph: 4.4},
	{p: [-46, 12, -54], s: 1.1, ph: 2.2},
	{p: [48, 14, -54], s: 1.1, ph: 5.3},
	{p: [-27, 15, -40], s: 0.6, ph: 0.9},
	{p: [28, 17, -42], s: 0.7, ph: 3.8},
];

// ---------------------------------------------------------------- пиксель-арт HW
export const buildLogoArt = (image: CanvasImageSource & {width: number; height: number}) => {
	const W = 44;
	const H = Math.round((image.height / image.width) * W);
	const c = document.createElement('canvas');
	c.width = W;
	c.height = H;
	const g = c.getContext('2d')!;
	g.drawImage(image, 0, 0, W, H);
	const d = g.getImageData(0, 0, W, H).data;
	const v = new Voxels();
	const q = (n: number) => Math.round(n / 24) * 24;
	for (let y = 0; y < H; y++)
		for (let x = 0; x < W; x++) {
			const i = (y * W + x) * 4;
			if (d[i + 3] < 140) continue;
			const col = (Math.min(255, q(d[i])) << 16) | (Math.min(255, q(d[i + 1])) << 8) | Math.min(255, q(d[i + 2]));
			for (let z = 0; z < 2; z++) v.set(x - W / 2, H - 1 - y, z, col);
		}
	v.snowCap(0.7, 6);
	return v.build(1, 0.03, 6);
};

// ---------------------------------------------------------------- вода и небо
const waterTexture = () => {
	const w = (POND.x1 - POND.x0 - 1) * PX;
	const h = (POND.z1 - POND.z0 - 1) * PX;
	const c = document.createElement('canvas');
	c.width = w;
	c.height = h;
	const g = c.getContext('2d')!;
	for (let y = 0; y < h; y++)
		for (let x = 0; x < w; x++) {
			const ice = vnoise(x / PX, y / PX, 1.7, 90) > 0.68;
			g.fillStyle = ice ? pick(['#9edbe0', '#b6e6ea'], hash3(x, y, 1, 3)) : pick(['#1f8494', '#2a93a3', '#3aa5b3'], hash3(x, y, 2, 3));
			g.fillRect(x, y, 1, 1);
		}
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.colorSpace = THREE.SRGBColorSpace;
	return tex;
};

export const skyVertex = `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`;
export const skyFragment = `varying vec3 vDir;
void main(){
	float h = clamp(vDir.y, -0.1, 1.0);
	// вечернее небо: тёмно-синее вверху, светлое у горизонта — на нём видно сияние
	vec3 top = vec3(0.005, 0.012, 0.045);
	vec3 hor = vec3(0.46, 0.54, 0.68);
	vec3 c = mix(hor, top, pow(max(h, 0.0), 0.38));
	gl_FragColor = vec4(c, 1.0);
	#include <colorspace_fragment>
}`;

export const SPAWN_FOG = '#e3eaf0';

export const SpawnWorld: React.FC<{t: number; logo: THREE.Texture}> = ({t, logo}) => {
	const world = useMemo(() => buildWorld(), []);
	const letters = useMemo(() => buildLetters(), []);
	const flake = useMemo(() => buildFlake(), []);
	const logoArt = useMemo(() => buildLogoArt(logo.image as HTMLImageElement), [logo]);
	const ground = useMemo(() => {
		const tex = groundTexture();
		tex.colorSpace = THREE.SRGBColorSpace;
		return tex;
	}, []);
	const water = useMemo(() => waterTexture(), []);
	const halo = useMemo(() => radialTexture('rgba(255,200,110,1)', 'rgba(255,170,60,0)', 64, 0.25), []);
	const mats = useMemo(() => [new THREE.MeshBasicMaterial({vertexColors: true}), new THREE.MeshBasicMaterial({vertexColors: true, fog: false})], []);
	const skyMat = useMemo(() => new THREE.ShaderMaterial({vertexShader: skyVertex, fragmentShader: skyFragment, side: THREE.BackSide, depthWrite: false, fog: false}), []);
	return (
		<group>
			<mesh material={skyMat} renderOrder={-10}>
				<sphereGeometry args={[400, 32, 16]} />
			</mesh>
			<Aurora t={t} curtains={SPAWN_CURTAINS} />
			{/* земля: текстура блоков у площади и простой снег до горизонта */}
			<mesh position={[GROUND.x0 + GROUND.w / 2, 0, GROUND.z0 + GROUND.d / 2]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[GROUND.w, GROUND.d]} />
				<meshBasicMaterial map={ground} />
			</mesh>
			<mesh position={[0, -0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[900, 900]} />
				<meshBasicMaterial color="#eef3f8" />
			</mesh>
			{/* вода в пруду */}
			<mesh position={[(POND.x0 + POND.x1 + 1) / 2, 0.72, (POND.z0 + POND.z1 + 1) / 2]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[POND.x1 - POND.x0 - 1, POND.z1 - POND.z0 - 1]} />
				<meshBasicMaterial map={water} />
			</mesh>
			<mesh geometry={world} material={mats} />
			{/* ореолы фонарей */}
			{LAMPS.map(([x, z, d], i) => (
				<sprite key={i} position={[x + d + 0.5, 3.5, z + 0.5]} scale={[2.2 + Math.sin(t * 3 + i) * 0.15, 2.2 + Math.sin(t * 3 + i) * 0.15, 1]}>
					<spriteMaterial map={halo} transparent opacity={0.55} depthWrite={false} blending={THREE.AdditiveBlending} />
				</sprite>
			))}
			{/* надпись в небе за лисой */}
			<mesh geometry={letters} material={mats[1]} position={[0, 21 + Math.sin(t * 0.6) * 0.3, -54]} />
			{FLAKES.map((f, i) => (
				<mesh
					key={i}
					geometry={flake}
					material={mats[1]}
					position={[f.p[0], f.p[1] + Math.sin(t * 0.7 + f.ph) * 0.8, f.p[2]]}
					rotation={[0, Math.sin(t * 0.25 + f.ph) * 0.35, t * 0.12 + f.ph]}
					scale={f.s}
				/>
			))}
			{/* пиксель-арт логотип HW справа за домами */}
			<mesh geometry={logoArt} material={mats[0]} position={[34, 0, -46]} rotation={[0, -0.55, 0]} />
		</group>
	);
};
