import * as THREE from 'three';
import {hash3, mulberry32} from '../lib/rng';

// Сферы с картинки (I–V) — головы-«сферы» в стиле 3D Skin Layers: ядро 8×8×8
// пикселей и внешний слой, где каждый пиксель — отдельный кубик, торчащий
// наружу. Всё собирается из вокселей: видно все грани, рёбра и сколы.
//
// Сетка 10×10×10: ядро — индексы 1..8, внешний слой — 0 и 9.
// В единицах сцены ядро — куб 1×1×1, с внешним слоем — 1.25.

const N = 10;
const PX = 1 / 8;

type Style = {
	seed: number;
	core: string[]; // ядро там, где нет жилы и не налеплен внешний слой
	shell: string[]; // внешний слой, от тёмного к светлому
	vein?: string[]; // жилы: цвет ядра, который светится сквозь щели
	veins?: number; // сколько трещин-жил
	veinWidth?: number; // полуширина жилы в пикселях
	coverage: number; // доля граней ядра, закрытых внешним слоем
	chunk: number; // размер «плит» внешнего слоя
	ribbon?: {teal: string[]; white: string};
	glow: string; // цвет ореола и свечения жил
	glowI: number;
};

const STONE = ['#3c3c40', '#4c4c50', '#5c5c60', '#6e6e72', '#808084', '#949498', '#a8a8ac'];

export const SPHERE_STYLES: Style[] = [
	// I — белая, облачная, со скруглёнными сколами
	{
		seed: 11,
		core: ['#7b7b82', '#8a8a90', '#9a9aa0'],
		shell: ['#b3b3b8', '#c2c2c6', '#cfcfd2', '#dbdbdd', '#e6e6e8', '#f0f0f1'],
		coverage: 0.7,
		chunk: 0.4,
		glow: '#ffffff',
		glowI: 0,
	},
	// II — серый камень с пурпурными жилами
	{
		seed: 23,
		core: ['#55555a', '#606064', '#6b6b6f'],
		shell: STONE,
		vein: ['#d714d6', '#e81ee8', '#f23cf2'],
		veins: 3,
		veinWidth: 0.72,
		coverage: 0.93,
		chunk: 0.38,
		glow: '#ff2cf6',
		glowI: 0.55,
	},
	// III — серый камень с белыми жилами
	{
		seed: 37,
		core: ['#4c4c50', '#57575b', '#636367'],
		shell: ['#2f2f33', '#3f3f43', '#515155', '#636367', '#76767a', '#8a8a8e', '#a2a2a6'],
		vein: ['#e9e9eb', '#f4f4f5', '#ffffff'],
		veins: 3,
		veinWidth: 0.8,
		coverage: 0.92,
		chunk: 0.38,
		glow: '#dff4ff',
		glowI: 0.28,
	},
	// IV — серый камень с лавовыми оранжевыми жилами
	{
		seed: 53,
		core: ['#55555a', '#606064', '#6b6b6f'],
		shell: STONE,
		vein: ['#d8380f', '#ea4616', '#ff5a1f'],
		veins: 3,
		veinWidth: 0.9,
		coverage: 0.92,
		chunk: 0.38,
		glow: '#ff5a1f',
		glowI: 0.6,
	},
	// V — розовая «подарочная» с бирюзовыми лентами
	{
		seed: 71,
		core: ['#cf4f80', '#d8608d', '#e0709a'],
		shell: ['#dc5f90', '#e3719d', '#ea83aa', '#f096b8', '#f4aac6', '#fbd6e4'],
		coverage: 0.8,
		chunk: 0.42,
		ribbon: {teal: ['#0b5269', '#0e6078', '#126d86'], white: '#fbeef3'},
		glow: '#ff9ccc',
		glowI: 0,
	},
];

export const SPHERE_COUNT = SPHERE_STYLES.length;

// Гладкий трёхмерный value-noise поверх целочисленного хэша
const noise3 = (x: number, y: number, z: number, seed: number) => {
	const xi = Math.floor(x);
	const yi = Math.floor(y);
	const zi = Math.floor(z);
	const s = (t: number) => t * t * (3 - 2 * t);
	const fx = s(x - xi);
	const fy = s(y - yi);
	const fz = s(z - zi);
	const l = (a: number, b: number, t: number) => a + (b - a) * t;
	const h = (dx: number, dy: number, dz: number) => hash3(xi + dx, yi + dy, zi + dz, seed);
	return l(
		l(l(h(0, 0, 0), h(1, 0, 0), fx), l(h(0, 1, 0), h(1, 1, 0), fx), fy),
		l(l(h(0, 0, 1), h(1, 0, 1), fx), l(h(0, 1, 1), h(1, 1, 1), fx), fy),
		fz,
	);
};

const pick = (palette: string[], v: number) => palette[Math.max(0, Math.min(palette.length - 1, Math.floor(v * palette.length)))];

const DIRS: [number, number, number][] = [
	[1, 0, 0],
	[-1, 0, 0],
	[0, 1, 0],
	[0, -1, 0],
	[0, 0, 1],
	[0, 0, -1],
];

type Cell = {color: string; glow: boolean};

const buildVoxels = (st: Style) => {
	const cells = new Map<number, Cell>();
	const key = (x: number, y: number, z: number) => (x * N + y) * N + z;
	const onEdge = (v: number) => v === 0 || v === N - 1;

	// координаты центра вокселя в пикселях относительно центра сферы
	const P = (i: number) => i - 4.5;

	// жилы — несколько изогнутых «трещин»: плоскости под случайным углом,
	// размытые шумом; там, где плоскость пересекает поверхность, — светящаяся жила
	const rnd = mulberry32(st.seed * 97);
	const planes = Array.from({length: st.veins ?? 0}, () => {
		// наклон по всем трём осям, чтобы трещина шла по диагонали через несколько граней
		const c = () => (0.35 + rnd() * 0.65) * (rnd() < 0.5 ? -1 : 1);
		const nrm = new THREE.Vector3(c(), c(), c()).normalize();
		return {nrm, d: (rnd() - 0.5) * 3};
	});
	const isVein = (x: number, y: number, z: number) => {
		if (!st.vein) return false;
		const px = P(x);
		const py = P(y);
		const pz = P(z);
		const wob = (noise3(px * 0.3 + 4.2, py * 0.3 + 1.7, pz * 0.3 + 6.3, st.seed + 1) - 0.5) * 2.2;
		const w = st.veinWidth ?? 1;
		return planes.some((pl) => Math.abs(pl.nrm.x * px + pl.nrm.y * py + pl.nrm.z * pz - pl.d + wob) < w);
	};

	// ленты подарка: три пояса по осям
	const ribbonAt = (x: number, y: number, z: number): 'teal' | 'white' | null => {
		if (!st.ribbon) return null;
		const band = (v: number) => (v === 4 ? 'teal' : v === 5 ? 'white' : null);
		const bx = band(x);
		const bz = band(z);
		const by = band(y);
		// пояс по X и по Z обходят верх/низ, пояс по Y — бока
		const sideY = !onEdge(y) && (x === 1 || x === 8 || z === 1 || z === 8 || x === 0 || x === 9 || z === 0 || z === 9);
		const r = bx ?? bz ?? (sideY ? by : null);
		return r;
	};

	const jitter = (x: number, y: number, z: number, salt: number) => (hash3(x, y, z, st.seed * 31 + salt) - 0.5) * 0.28;

	// ядро
	for (let x = 1; x <= 8; x++) {
		for (let y = 1; y <= 8; y++) {
			for (let z = 1; z <= 8; z++) {
				const surface = x === 1 || x === 8 || y === 1 || y === 8 || z === 1 || z === 8;
				if (!surface) {
					cells.set(key(x, y, z), {color: st.core[0], glow: false});
					continue;
				}
				const rib = ribbonAt(x, y, z);
				if (rib === 'teal') {
					cells.set(key(x, y, z), {color: pick(st.ribbon!.teal, hash3(x, y, z, st.seed)), glow: false});
					continue;
				}
				if (rib === 'white') {
					cells.set(key(x, y, z), {color: st.ribbon!.white, glow: false});
					continue;
				}
				if (isVein(x, y, z)) {
					cells.set(key(x, y, z), {color: pick(st.vein!, hash3(x, y, z, st.seed + 5)), glow: true});
					continue;
				}
				const m = noise3(P(x) * 0.5, P(y) * 0.5, P(z) * 0.5, st.seed + 9) + jitter(x, y, z, 2);
				cells.set(key(x, y, z), {color: pick(st.core, m), glow: false});
			}
		}
	}

	// внешний слой: плиты-сколы, торчащие на пиксель над ядром
	for (let x = 0; x < N; x++) {
		for (let y = 0; y < N; y++) {
			for (let z = 0; z < N; z++) {
				const edges = (onEdge(x) ? 1 : 0) + (onEdge(y) ? 1 : 0) + (onEdge(z) ? 1 : 0);
				if (edges === 0 || edges === 3) continue; // ядро или угол (углы скруглены)
				// ячейка ядра под этим пикселем внешнего слоя
				const cx = Math.min(8, Math.max(1, x));
				const cy = Math.min(8, Math.max(1, y));
				const cz = Math.min(8, Math.max(1, z));
				if (isVein(cx, cy, cz)) continue;
				const rib = ribbonAt(x, y, z);
				if (rib === 'teal') continue;
				const c = st.chunk;
				const n = noise3(P(x) * c + 11.3, P(y) * c + 4.9, P(z) * c + 8.1, st.seed + 3);
				let thr = 1 - st.coverage;
				if (edges === 2) thr += 0.12; // рёбра реже — форма скругляется
				if (rib === 'white') continue; // белая окантовка ленты — в «канавке» рядом с бирюзой
				if (n + jitter(x, y, z, 7) * 0.5 < thr) continue;
				const tone = noise3(P(x) * 0.42 + 2.7, P(y) * 0.42 + 6.1, P(z) * 0.42 + 0.4, st.seed + 4) * 1.25 - 0.12;
				cells.set(key(x, y, z), {color: rib === 'white' ? st.ribbon!.white : pick(st.shell, tone + jitter(x, y, z, 9)), glow: false});
			}
		}
	}
	return {cells, key};
};

const geometryCache = new Map<number, THREE.BufferGeometry>();

// Геометрия сферы: только видимые грани вокселей, цвета в вершинах.
// Группа 0 — камень, группа 1 — светящиеся жилы.
export const sphereGeometry = (kind: number) => {
	const cached = geometryCache.get(kind);
	if (cached) return cached;
	const st = SPHERE_STYLES[kind];
	const {cells, key} = buildVoxels(st);
	const faces: {pos: number[]; nrm: number[]; col: number[]}[] = [
		{pos: [], nrm: [], col: []},
		{pos: [], nrm: [], col: []},
	];
	const col = new THREE.Color();
	const half = PX / 2;
	for (let x = 0; x < N; x++) {
		for (let y = 0; y < N; y++) {
			for (let z = 0; z < N; z++) {
				const cell = cells.get(key(x, y, z));
				if (!cell) continue;
				const cxp = (x - 4.5) * PX;
				const cyp = (y - 4.5) * PX;
				const czp = (z - 4.5) * PX;
				col.set(cell.color);
				for (const [dx, dy, dz] of DIRS) {
					const nx = x + dx;
					const ny = y + dy;
					const nz = z + dz;
					const inside = nx >= 0 && ny >= 0 && nz >= 0 && nx < N && ny < N && nz < N;
					if (inside && cells.has(key(nx, ny, nz))) continue;
					// четыре угла грани
					const axis = dx !== 0 ? 0 : dy !== 0 ? 1 : 2;
					const sgn = dx + dy + dz;
					const u = axis === 0 ? 1 : 0;
					const v = axis === 2 ? 1 : 2;
					const corner = (a: number, b: number) => {
						const p = [cxp, cyp, czp];
						p[axis] += sgn * half;
						p[u] += a * half;
						p[v] += b * half;
						return p;
					};
					const c00 = corner(-1, -1);
					const c10 = corner(1, -1);
					const c11 = corner(1, 1);
					const c01 = corner(-1, 1);
					// порядок обхода — против часовой стрелки снаружи
					const flip = (axis === 1 ? -sgn : sgn) > 0;
					const tri = flip ? [c00, c10, c11, c00, c11, c01] : [c00, c11, c10, c00, c01, c11];
					const out = faces[cell.glow ? 1 : 0];
					// лёгкое затенение граней у ядра — глубина в щелях
					const shade = x >= 1 && x <= 8 && y >= 1 && y <= 8 && z >= 1 && z <= 8 && !cell.glow ? 0.9 : 1;
					for (const p of tri) {
						out.pos.push(p[0], p[1], p[2]);
						out.nrm.push(dx, dy, dz);
						out.col.push(col.r * shade, col.g * shade, col.b * shade);
					}
				}
			}
		}
	}
	const g = new THREE.BufferGeometry();
	const pos = [...faces[0].pos, ...faces[1].pos];
	const nrm = [...faces[0].nrm, ...faces[1].nrm];
	const cl = [...faces[0].col, ...faces[1].col];
	g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
	g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3));
	const n0 = faces[0].pos.length / 3;
	const n1 = faces[1].pos.length / 3;
	g.addGroup(0, n0, 0);
	if (n1 > 0) g.addGroup(n0, n1, 1);
	g.computeBoundingSphere();
	geometryCache.set(kind, g);
	return g;
};

export const sphereMaterials = (kind: number) => {
	const st = SPHERE_STYLES[kind];
	const stone = new THREE.MeshLambertMaterial({vertexColors: true});
	const vein = new THREE.MeshLambertMaterial({vertexColors: true, emissive: new THREE.Color(st.glow), emissiveIntensity: st.glowI});
	return {list: [stone, vein] as THREE.Material[], vein, glow: st.glow, glowI: st.glowI};
};
