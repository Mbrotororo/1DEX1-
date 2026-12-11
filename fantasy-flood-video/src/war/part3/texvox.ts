import * as THREE from 'three';
import {hash3} from '../../lib/rng';
import {Voxels, type VoxelKind} from '../../dance/voxels';
import type {Atlas, TexName} from '../blocks';

// Воксели спавна третьей части с рисунком настоящих блоков Minecraft.
// Цвет блока задаёт постройка (дома, ёлки, лиса), а рисунок — текстура игры
// того же материала: доски, кирпич, листва ели, снег, лёд, шерсть.
// Текстура хранится как «деталь» (яркость относительно средней), поэтому
// красный дом остаётся красным, но у стены видны доски и щели между ними.
// Плюс мягкие тени в углах — как «плавное освещение» в игре.

export type Mat =
	| 'stone'
	| 'cobble'
	| 'bricks'
	| 'redbricks'
	| 'planks'
	| 'log'
	| 'leaves'
	| 'snow'
	| 'ice'
	| 'wool'
	| 'roof'
	| 'door'
	| 'window'
	| 'glow'
	| 'gold'
	| 'dirt'
	| 'rockfar'
	| 'snowfar'
	| 'obsidian';

// источник рисунка: бок, верх (если другой), сила рисунка, яркость дыр (листва)
type Src = {side: TexName; top?: TexName; k: number; hole?: number};
const SRC: Record<Mat, Src> = {
	stone: {side: 'stone', k: 1},
	cobble: {side: 'cobblestone', k: 1},
	bricks: {side: 'stone_bricks', k: 1},
	redbricks: {side: 'bricks', k: 1},
	planks: {side: 'oak_planks', k: 1.15},
	log: {side: 'spruce_log', top: 'spruce_log_top', k: 1},
	leaves: {side: 'spruce_leaves', k: 1.1, hole: 0.42},
	snow: {side: 'snow', k: 0.55},
	ice: {side: 'packed_ice', k: 1},
	wool: {side: 'white_wool', k: 1.4},
	roof: {side: 'deepslate_bricks', k: 0.85},
	door: {side: 'spruce_door_bottom', top: 'spruce_planks', k: 0.9, hole: 1.6},
	window: {side: 'window_lit', k: 0.7},
	glow: {side: 'glowstone', k: 0.45},
	gold: {side: 'gold_block', k: 1},
	dirt: {side: 'dirt', k: 1},
	rockfar: {side: 'stone', k: 0.45},
	snowfar: {side: 'snow', k: 0.25},
	obsidian: {side: 'obsidian', k: 1},
};
const MATS = Object.keys(SRC) as Mat[];
// насыщенность цвета построек (снег и лёд не трогаем)
const PLAIN = new Set<Mat>(['snow', 'snowfar', 'ice', 'glow', 'window']);

const COLS = 8;
const T = 16;
const DMAX = 2.5; // в текстуре деталь хранится как d / DMAX

export type Detail = {tex: THREE.Texture; tile: Record<Mat, {side: [number, number]; top: [number, number]}>; size: number};

// атлас деталей из атласа блоков игры: на каждый материал бок и верх
export const buildDetail = (atlas: Atlas): Detail => {
	const src = atlas.tex.image as HTMLCanvasElement;
	const sg = src.getContext('2d')!;
	const c = document.createElement('canvas');
	c.width = COLS * T;
	c.height = COLS * T;
	const g = c.getContext('2d')!;
	const out = g.createImageData(c.width, c.height);
	const tile = {} as Detail['tile'];
	let n = 0;
	const put = (name: TexName, k: number, hole: number | undefined): [number, number] => {
		const [ax, ay] = atlas.tile[name];
		const px = sg.getImageData(ax, ay, T, T).data;
		const L: number[] = [];
		let sum = 0;
		let cnt = 0;
		for (let i = 0; i < T * T; i++) {
			const l = 0.299 * px[i * 4] + 0.587 * px[i * 4 + 1] + 0.114 * px[i * 4 + 2];
			L.push(px[i * 4 + 3] < 128 ? -1 : l);
			if (px[i * 4 + 3] >= 128) {
				sum += l;
				cnt++;
			}
		}
		const mean = sum / Math.max(1, cnt);
		// яркость относительно средней — в линейном цвете (как считает рендер)
		const d = L.map((l) => {
			const r = l < 0 ? (hole ?? 0.5) : l / mean;
			return Math.max(0.2, Math.min(DMAX, 1 + (r ** 2.2 - 1) * k));
		});
		const dm = d.reduce((s, x) => s + x, 0) / d.length;
		const tx = (n % COLS) * T;
		const ty = Math.floor(n / COLS) * T;
		n++;
		for (let i = 0; i < T * T; i++) {
			const v = Math.round((d[i] / dm / DMAX) * 255);
			const o = ((ty + Math.floor(i / T)) * c.width + tx + (i % T)) * 4;
			out.data[o] = v;
			out.data[o + 1] = v;
			out.data[o + 2] = v;
			out.data[o + 3] = 255;
		}
		return [tx, ty];
	};
	for (const m of MATS) {
		const s = SRC[m];
		const side = put(s.side, s.k, s.hole);
		tile[m] = {side, top: s.top ? put(s.top, s.k, s.hole) : side};
	}
	g.putImageData(out, 0, 0);
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.NoColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.LinearMipmapLinearFilter;
	tex.anisotropy = 8;
	tex.generateMipmaps = true;
	return {tex, tile, size: c.width};
};

const OFF = 2048;
const keyOf = (x: number, y: number, z: number) => ((x + OFF) * 4096 + (y + OFF)) * 4096 + (z + OFF);
const SHADE: Record<string, number> = {px: 0.72, nx: 0.72, py: 1, ny: 0.55, pz: 0.86, nz: 0.86};
const AO = [1, 0.8, 0.66, 0.54];
const FACES: {n: [number, number, number]; dir: string; c: [number, number, number][]}[] = [
	{
		n: [1, 0, 0],
		dir: 'px',
		c: [
			[1, 0, 1],
			[1, 0, 0],
			[1, 1, 0],
			[1, 1, 1],
		],
	},
	{
		n: [-1, 0, 0],
		dir: 'nx',
		c: [
			[0, 0, 0],
			[0, 0, 1],
			[0, 1, 1],
			[0, 1, 0],
		],
	},
	{
		n: [0, 1, 0],
		dir: 'py',
		c: [
			[0, 1, 1],
			[1, 1, 1],
			[1, 1, 0],
			[0, 1, 0],
		],
	},
	{
		n: [0, -1, 0],
		dir: 'ny',
		c: [
			[0, 0, 0],
			[1, 0, 0],
			[1, 0, 1],
			[0, 0, 1],
		],
	},
	{
		n: [0, 0, 1],
		dir: 'pz',
		c: [
			[0, 0, 1],
			[1, 0, 1],
			[1, 1, 1],
			[0, 1, 1],
		],
	},
	{
		n: [0, 0, -1],
		dir: 'nz',
		c: [
			[1, 0, 0],
			[0, 0, 0],
			[0, 1, 0],
			[1, 1, 0],
		],
	},
];
// UV боковых граней: низ-лево, низ-право, верх-право, верх-лево
const SIDE_UV: [number, number][] = [
	[0, 1],
	[1, 1],
	[1, 0],
	[0, 0],
];

const tmp = new THREE.Color();
const toInt = (c: string | number) => (typeof c === 'number' ? c : tmp.set(c).getHex());

export class TexVoxels extends Voxels {
	private mat = new Map<number, Mat>();
	private xyz = new Map<number, [number, number, number]>();
	private byColor = new Map<number, Mat>();
	private hint: Mat | null = null;

	// цвета построек → материал
	paint(colors: (string | number)[], m: Mat) {
		for (const c of colors) this.byColor.set(toInt(c), m);
		return this;
	}

	// всё, что ставит f, — из материала m
	with<R>(m: Mat, f: () => R): R {
		const h = this.hint;
		this.hint = m;
		try {
			return f();
		} finally {
			this.hint = h;
		}
	}

	override set(x: number, y: number, z: number, color: string | number, kind: VoxelKind = 'solid', thin = 0.2) {
		super.set(x, y, z, color, kind, thin);
		const k = keyOf(x, y, z);
		const ci = toInt(color);
		let m: Mat;
		if (kind === 'thin') m = this.hint === 'ice' ? 'ice' : this.hint === 'snowfar' ? 'snowfar' : 'snow';
		else if (kind === 'glow') m = this.byColor.get(ci) === 'window' ? 'window' : 'glow';
		else m = this.hint ?? this.byColor.get(ci) ?? this.guess(ci);
		this.mat.set(k, m);
		this.xyz.set(k, [x, y, z]);
	}

	override delete(x: number, y: number, z: number) {
		super.delete(x, y, z);
		const k = keyOf(x, y, z);
		this.mat.delete(k);
		this.xyz.delete(k);
	}

	private guess(c: number): Mat {
		const hsl = {h: 0, s: 0, l: 0};
		tmp.setHex(c).getHSL(hsl, THREE.SRGBColorSpace);
		if (hsl.l > 0.8 && hsl.s < 0.45) return 'snow';
		return 'wool';
	}

	// геометрия с UV в атласе деталей; группа 0 — блоки, 1 — светящиеся
	buildTex(detail: Detail, size = 1, o: {noise?: number; seed?: number; sat?: number} = {}): THREE.BufferGeometry {
		const noise = o.noise ?? 0.03;
		const seed = o.seed ?? 7;
		const sat = o.sat ?? 1.22;
		const out = [
			{pos: [] as number[], col: [] as number[], uv: [] as number[], idx: [] as number[]},
			{pos: [] as number[], col: [] as number[], uv: [] as number[], idx: [] as number[]},
		];
		const solid = (x: number, y: number, z: number) => {
			const c = this.get(x, y, z);
			return Boolean(c && c.kind !== 'thin');
		};
		const occludes = (x: number, y: number, z: number, self: {kind: VoxelKind}, dir: string) => {
			const n = this.get(x, y, z);
			if (!n) return false;
			if (self.kind === 'thin') {
				if (dir === 'py') return false;
				return n.kind !== 'thin' || dir !== 'ny';
			}
			if (n.kind === 'thin') return dir === 'py';
			return true;
		};
		const base = new THREE.Color();
		const c = new THREE.Color();
		const hsl = {h: 0, s: 0, l: 0};
		const A = detail.size;
		for (const [k, cell] of this.cells) {
			const [x, y, z] = this.xyz.get(k)!;
			const m = this.mat.get(k) ?? 'wool';
			const glow = cell.kind === 'glow';
			const top = cell.kind === 'thin' ? cell.thin : 1;
			const jitter = 1 + (hash3(x, y, z, seed) - 0.5) * 2 * noise;
			base.setHex(cell.color);
			if (!PLAIN.has(m)) {
				base.getHSL(hsl, THREE.SRGBColorSpace);
				base.setHSL(hsl.h, Math.min(1, hsl.s * sat), hsl.l, THREE.SRGBColorSpace);
			}
			const t = detail.tile[m];
			for (const f of FACES) {
				const [nx, ny, nz] = f.n;
				if (occludes(x + nx, y + ny, z + nz, cell, f.dir)) continue;
				const g = out[glow ? 1 : 0];
				const sideFace = ny === 0;
				const [tx, ty] = sideFace ? t.side : t.top;
				const b0 = g.pos.length / 3;
				f.c.forEach((cn, ci) => {
					const vx = (x + cn[0]) * size;
					const vy = (y + cn[1] * top) * size;
					const vz = (z + cn[2]) * size;
					g.pos.push(vx, vy, vz);
					let u: number;
					let v: number;
					if (sideFace) {
						[u, v] = SIDE_UV[ci];
						if (v === 0) v = 1 - top;
					} else [u, v] = [cn[0], cn[2]];
					const e = 0.004;
					g.uv.push((tx + (e + u * (1 - 2 * e)) * T) / A, 1 - (ty + (e + v * (1 - 2 * e)) * T) / A);
					let ao = 1;
					if (!glow) {
						const ox = cn[0] * 2 - 1;
						const oy = cn[1] * 2 - 1;
						const oz = cn[2] * 2 - 1;
						const ax: [number, number, number] = nx !== 0 ? [0, oy, 0] : [ox, 0, 0];
						const bx: [number, number, number] = nz !== 0 ? [0, oy, 0] : [0, 0, oz];
						const s1 = solid(x + nx + ax[0], y + ny + ax[1], z + nz + ax[2]) ? 1 : 0;
						const s2 = solid(x + nx + bx[0], y + ny + bx[1], z + nz + bx[2]) ? 1 : 0;
						const cr = solid(x + nx + ax[0] + bx[0], y + ny + ax[1] + bx[1], z + nz + ax[2] + bx[2]) ? 1 : 0;
						ao = AO[s1 && s2 ? 3 : s1 + s2 + cr];
					}
					const sh = (glow ? 1 : SHADE[f.dir] * ao) * jitter * DMAX;
					c.copy(base).multiplyScalar(sh);
					g.col.push(c.r, c.g, c.b);
				});
				g.idx.push(b0, b0 + 1, b0 + 2, b0, b0 + 2, b0 + 3);
			}
		}
		const geo = new THREE.BufferGeometry();
		const n0 = out[0].pos.length / 3;
		geo.setAttribute('position', new THREE.Float32BufferAttribute([...out[0].pos, ...out[1].pos], 3));
		geo.setAttribute('color', new THREE.Float32BufferAttribute([...out[0].col, ...out[1].col], 3));
		geo.setAttribute('uv', new THREE.Float32BufferAttribute([...out[0].uv, ...out[1].uv], 2));
		geo.setIndex([...out[0].idx, ...out[1].idx.map((i) => i + n0)]);
		geo.addGroup(0, out[0].idx.length, 0);
		if (out[1].idx.length) geo.addGroup(out[0].idx.length, out[1].idx.length, 1);
		geo.computeBoundingSphere();
		return geo;
	}
}
