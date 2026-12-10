import * as THREE from 'three';
import {hash3} from '../lib/rng';

// Воксельный конструктор для построек спавна: блоки с цветом, грани между
// соседними блоками не строятся. Освещение «как в Майнкрафте» запекается в
// цвет граней: верх светлее, бока темнее, низ темнее всего.
//
// Блок (x, y, z) занимает [x, x+1] × [y, y+1] × [z, z+1] (в размерах блока).
// Тонкий блок (снежный слой) — нижние `thin` высоты блока.

export type VoxelKind = 'solid' | 'glow' | 'thin';

type Cell = {color: number; kind: VoxelKind; thin: number};

const OFF = 2048;
const key = (x: number, y: number, z: number) => ((x + OFF) * 4096 + (y + OFF)) * 4096 + (z + OFF);

// затенение граней по оси, как в Майнкрафте
const SHADE: Record<string, number> = {px: 0.7, nx: 0.7, py: 1, ny: 0.55, pz: 0.85, nz: 0.85};

const DIRS: [number, number, number, string][] = [
	[1, 0, 0, 'px'],
	[-1, 0, 0, 'nx'],
	[0, 1, 0, 'py'],
	[0, -1, 0, 'ny'],
	[0, 0, 1, 'pz'],
	[0, 0, -1, 'nz'],
];

const tmp = new THREE.Color();
const toInt = (c: string | number) => (typeof c === 'number' ? c : tmp.set(c).getHex());

export class Voxels {
	cells = new Map<number, Cell>();
	private xs = new Map<number, [number, number, number]>();

	set(x: number, y: number, z: number, color: string | number, kind: VoxelKind = 'solid', thin = 0.2) {
		const k = key(x, y, z);
		this.cells.set(k, {color: toInt(color), kind, thin});
		this.xs.set(k, [x, y, z]);
	}

	has(x: number, y: number, z: number) {
		return this.cells.has(key(x, y, z));
	}

	get(x: number, y: number, z: number) {
		return this.cells.get(key(x, y, z));
	}

	delete(x: number, y: number, z: number) {
		const k = key(x, y, z);
		this.cells.delete(k);
		this.xs.delete(k);
	}

	box(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, color: string | number | ((x: number, y: number, z: number) => string | number | null)) {
		for (let x = Math.min(x0, x1); x <= Math.max(x0, x1); x++)
			for (let y = Math.min(y0, y1); y <= Math.max(y0, y1); y++)
				for (let z = Math.min(z0, z1); z <= Math.max(z0, z1); z++) {
					const c = typeof color === 'function' ? color(x, y, z) : color;
					if (c !== null) this.set(x, y, z, c);
				}
	}

	// Снег: тонкий слой на всех открытых сверху блоках (с вероятностью p)
	snowCap(p = 1, seed = 1, color = '#f4f8fb', thin = 0.22) {
		const tops: [number, number, number][] = [];
		for (const [k, c] of this.cells) {
			if (c.kind !== 'solid') continue;
			const [x, y, z] = this.xs.get(k)!;
			if (this.has(x, y + 1, z)) continue;
			if (hash3(x, y, z, seed) < p) tops.push([x, y + 1, z]);
		}
		for (const [x, y, z] of tops) this.set(x, y, z, color, 'thin', thin);
	}

	coords() {
		return this.xs.values();
	}

	// Геометрия: позиции и цвета (для MeshBasicMaterial с vertexColors).
	// Группа 0 — обычные блоки, группа 1 — светящиеся.
	build(size = 1, noise = 0.06, seed = 7): THREE.BufferGeometry {
		const out = [
			{pos: [] as number[], col: [] as number[], idx: [] as number[]},
			{pos: [] as number[], col: [] as number[], idx: [] as number[]},
		];
		const c = new THREE.Color();
		const occludes = (n: Cell | undefined, self: Cell, dir: string) => {
			if (!n) return false;
			if (self.kind === 'thin') {
				// снежный слой закрыт только полным блоком (или таким же слоем сбоку)
				if (dir === 'py') return false;
				return n.kind !== 'thin' || dir !== 'ny';
			}
			if (n.kind === 'thin') return dir === 'py';
			return true;
		};
		for (const [k, cell] of this.cells) {
			const [x, y, z] = this.xs.get(k)!;
			const top = cell.kind === 'thin' ? cell.thin : 1;
			const jitter = 1 + (hash3(x, y, z, seed) - 0.5) * 2 * noise;
			for (const [dx, dy, dz, dir] of DIRS) {
				if (occludes(this.get(x + dx, y + dy, z + dz), cell, dir)) continue;
				const o = out[cell.kind === 'glow' ? 1 : 0];
				const shade = cell.kind === 'glow' ? 1 : SHADE[dir];
				c.setHex(cell.color);
				c.multiplyScalar(shade * jitter);
				// углы грани
				const x0 = x * size;
				const x1 = (x + 1) * size;
				const y0 = y * size;
				const y1 = (y + top) * size;
				const z0 = z * size;
				const z1 = (z + 1) * size;
				let quad: number[][];
				if (dir === 'px')
					quad = [
						[x1, y0, z1],
						[x1, y0, z0],
						[x1, y1, z0],
						[x1, y1, z1],
					];
				else if (dir === 'nx')
					quad = [
						[x0, y0, z0],
						[x0, y0, z1],
						[x0, y1, z1],
						[x0, y1, z0],
					];
				else if (dir === 'py')
					quad = [
						[x0, y1, z1],
						[x1, y1, z1],
						[x1, y1, z0],
						[x0, y1, z0],
					];
				else if (dir === 'ny')
					quad = [
						[x0, y0, z0],
						[x1, y0, z0],
						[x1, y0, z1],
						[x0, y0, z1],
					];
				else if (dir === 'pz')
					quad = [
						[x0, y0, z1],
						[x1, y0, z1],
						[x1, y1, z1],
						[x0, y1, z1],
					];
				else
					quad = [
						[x1, y0, z0],
						[x0, y0, z0],
						[x0, y1, z0],
						[x1, y1, z0],
					];
				const base = o.pos.length / 3;
				for (const p of quad) {
					o.pos.push(p[0], p[1], p[2]);
					o.col.push(c.r, c.g, c.b);
				}
				o.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
			}
		}
		const g = new THREE.BufferGeometry();
		const n0 = out[0].pos.length / 3;
		g.setAttribute('position', new THREE.Float32BufferAttribute([...out[0].pos, ...out[1].pos], 3));
		g.setAttribute('color', new THREE.Float32BufferAttribute([...out[0].col, ...out[1].col], 3));
		const idx = [...out[0].idx, ...out[1].idx.map((i) => i + n0)];
		g.setIndex(idx);
		g.addGroup(0, out[0].idx.length, 0);
		if (out[1].idx.length) g.addGroup(out[0].idx.length, out[1].idx.length, 1);
		g.computeBoundingSphere();
		return g;
	}
}
