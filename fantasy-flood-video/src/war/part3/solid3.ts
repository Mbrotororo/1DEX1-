import * as THREE from 'three';
import {PC_SIZE} from '../../dance/Pc';
import {solids3} from './Spawn3';
import {BELL, PC3, PC3_K} from './world3';

// Препятствия площади третьей части — как в жизни: сквозь дома, ёлки, фонари,
// подарки, сугробы, стены, ПК и столбы колокола не проходят. Бойцы, поставленные
// внутрь, сдвигаются на ближайшее свободное место, бегущие — обходят.

export type Solid3 = {free: (x: number, z: number, r?: number) => boolean; nudge: (p: THREE.Vector3, m?: number) => THREE.Vector3; route: (a: THREE.Vector3, b: THREE.Vector3) => THREE.Vector3[]};

const R = 0.45; // полширины тела с запасом (голова и плечи в наклоне выходят за ступни)

// расстояние от точки до прямоугольника
const distRect = (x: number, z: number, x0: number, z0: number, x1: number, z1: number) => Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(z0 - z, 0, z - z1));

const make = (ruined: boolean, pc: boolean): Solid3 => {
	let vox: ((x: number, y: number, z: number) => boolean) | null = null;
	const cells = new Map<number, boolean>();
	// клетка занята, если в ней твёрдый блок на высоте тела (земля площади — 0)
	const cell = (cx: number, cz: number) => {
		const k = (cx + 4096) * 8192 + (cz + 4096);
		let b = cells.get(k);
		if (b === undefined) {
			vox ??= solids3(ruined);
			b = vox(cx, 0, cz) || vox(cx, 1, cz) || vox(cx, 2, cz);
			cells.set(k, b);
		}
		return b;
	};
	// ПК и столбы колокола — не блоки мира
	const pw = (PC_SIZE[0] * PC3_K) / 2;
	const pd = (PC_SIZE[2] * PC3_K) / 2;
	const rects: [number, number, number, number][] = [
		[BELL.x - 1.3, BELL.z - 0.3, BELL.x - 0.7, BELL.z + 0.3],
		[BELL.x + 0.7, BELL.z - 0.3, BELL.x + 1.3, BELL.z + 0.3],
	];
	if (pc) rects.push([PC3.x - pw, PC3.z - pd, PC3.x + pw, PC3.z + pd]);
	const free = (x: number, z: number, r = R) => {
		for (let cx = Math.floor(x - r); cx <= Math.floor(x + r); cx++)
			for (let cz = Math.floor(z - r); cz <= Math.floor(z + r); cz++) if (cell(cx, cz) && distRect(x, z, cx, cz, cx + 1, cz + 1) < r) return false;
		for (const [x0, z0, x1, z1] of rects) if (distRect(x, z, x0, z0, x1, z1) < r) return false;
		return true;
	};
	const lineFree = (a: THREE.Vector3, b: THREE.Vector3) => {
		const n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 0.1));
		for (let i = 0; i <= n; i++) if (!free(a.x + ((b.x - a.x) * i) / n, a.z + ((b.z - a.z) * i) / n)) return false;
		return true;
	};
	// ближайшее свободное место (по спирали)
	// m — запас: для точек пути берётся побольше, чтобы не попасть в тесный карман, куда не пройти
	const nudge = (p: THREE.Vector3, m = R): THREE.Vector3 => {
		if (free(p.x, p.z, m)) return p;
		for (let r = 0.15; r < 10; r += 0.15)
			for (let i = 0; i < 24; i++) {
				const a = (i / 24) * Math.PI * 2;
				const x = p.x + Math.sin(a) * r;
				const z = p.z + Math.cos(a) * r;
				if (free(x, z, m)) return new THREE.Vector3(x, p.y, z);
			}
		return m > R ? nudge(p) : p;
	};
	// обход: поиск по сетке 0.25 м (A*), потом прямые отрезки там, где видно насквозь
	const route = (a: THREE.Vector3, b: THREE.Vector3): THREE.Vector3[] => {
		if (lineFree(a, b)) return [];
		const G = 0.25;
		const pad = 10;
		const x0 = Math.min(a.x, b.x) - pad;
		const z0 = Math.min(a.z, b.z) - pad;
		const nx = Math.ceil((Math.abs(a.x - b.x) + pad * 2) / G) + 1;
		const nz = Math.ceil((Math.abs(a.z - b.z) + pad * 2) / G) + 1;
		const st = new Int8Array(nx * nz); // 0 — не знаем, 1 — свободно, 2 — занято
		const ok = (i: number, j: number) => {
			if (i < 0 || j < 0 || i >= nx || j >= nz) return false;
			const k = i * nz + j;
			if (!st[k]) st[k] = free(x0 + i * G, z0 + j * G) ? 1 : 2;
			return st[k] === 1;
		};
		const near = (p: THREE.Vector3) => {
			const i0 = Math.round((p.x - x0) / G);
			const j0 = Math.round((p.z - z0) / G);
			for (let r = 0; r < 12; r++) for (let i = i0 - r; i <= i0 + r; i++) for (let j = j0 - r; j <= j0 + r; j++) if (Math.max(Math.abs(i - i0), Math.abs(j - j0)) === r && ok(i, j)) return [i, j];
			return null;
		};
		const s = near(a);
		const e = near(b);
		if (!s || !e) return [];
		const goal = e[0] * nz + e[1];
		const g = new Float32Array(nx * nz).fill(Infinity);
		const from = new Int32Array(nx * nz).fill(-1);
		const h = (k: number) => {
			const dx = Math.abs(Math.floor(k / nz) - e[0]);
			const dz = Math.abs((k % nz) - e[1]);
			return (Math.max(dx, dz) + 0.414 * Math.min(dx, dz)) * G;
		};
		// куча по f
		const heap: number[] = [];
		const f = new Float32Array(nx * nz).fill(Infinity);
		const push = (k: number) => {
			heap.push(k);
			let i = heap.length - 1;
			while (i > 0) {
				const p = (i - 1) >> 1;
				if (f[heap[p]] <= f[heap[i]]) break;
				[heap[p], heap[i]] = [heap[i], heap[p]];
				i = p;
			}
		};
		const pop = () => {
			const top = heap[0];
			const last = heap.pop()!;
			if (heap.length) {
				heap[0] = last;
				let i = 0;
				for (;;) {
					const l = i * 2 + 1;
					const r = l + 1;
					let m = i;
					if (l < heap.length && f[heap[l]] < f[heap[m]]) m = l;
					if (r < heap.length && f[heap[r]] < f[heap[m]]) m = r;
					if (m === i) break;
					[heap[m], heap[i]] = [heap[i], heap[m]];
					i = m;
				}
			}
			return top;
		};
		const k0 = s[0] * nz + s[1];
		g[k0] = 0;
		f[k0] = h(k0);
		push(k0);
		const done = new Uint8Array(nx * nz);
		while (heap.length) {
			const k = pop();
			if (done[k]) continue;
			done[k] = 1;
			if (k === goal) break;
			const i = Math.floor(k / nz);
			const j = k % nz;
			for (let di = -1; di <= 1; di++)
				for (let dj = -1; dj <= 1; dj++) {
					if (!di && !dj) continue;
					if (!ok(i + di, j + dj)) continue;
					if (di && dj && (!ok(i + di, j) || !ok(i, j + dj))) continue; // не срезаем углы
					const kk = (i + di) * nz + j + dj;
					const ng = g[k] + (di && dj ? 1.4142 : 1) * G;
					if (ng < g[kk]) {
						g[kk] = ng;
						f[kk] = ng + h(kk);
						from[kk] = k;
						push(kk);
					}
				}
		}
		if (from[goal] < 0 && goal !== k0) return [];
		const cellsPath: THREE.Vector3[] = [];
		for (let k = goal; k >= 0; k = from[k]) cellsPath.push(new THREE.Vector3(x0 + Math.floor(k / nz) * G, 0, z0 + (k % nz) * G));
		cellsPath.reverse();
		// оставить только повороты: от текущей точки — к самой дальней видимой
		const out: THREE.Vector3[] = [];
		let cur = a;
		let i = 0;
		while (i < cellsPath.length) {
			let j = cellsPath.length - 1;
			if (lineFree(cur, b)) break;
			while (j > i && !lineFree(cur, cellsPath[j])) j--;
			out.push(cellsPath[j]);
			cur = cellsPath[j];
			i = j + 1;
		}
		return out;
	};
	return {free, nudge, route};
};

const made = new Map<string, Solid3>();
// до взрыва ТНТ у ворот — стены и северо-восточный домик целы; после — проход в воронке;
// pc — ПК уже стоит на площади
export const solid3 = (ruined: boolean, pc = true) => {
	const k = `${ruined}${pc}`;
	let s = made.get(k);
	if (!s) made.set(k, (s = make(ruined, pc)));
	return s;
};

// верх самого высокого твёрдого блока в столбце (не выше below) — чтобы камера не цепляла подарки и заборы
let vox0: ((x: number, y: number, z: number) => boolean) | null = null;
export const blockTop3 = (x: number, z: number, below: number) => {
	vox0 ??= solids3(false);
	let top = 0;
	for (let y = 0; y <= Math.floor(below); y++) if (vox0(Math.floor(x), y, Math.floor(z))) top = y + 1;
	// столб сплошной — до его верха
	while (top > 0 && top < 64 && vox0(Math.floor(x), top, Math.floor(z))) top++;
	return top;
};
