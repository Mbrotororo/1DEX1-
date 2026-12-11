import * as THREE from 'three';
import {hash3} from '../../lib/rng';
import {VoxelWorld, type BlockId, type Faces, type TexName} from '../blocks';
import {spruce} from '../Battlefield';

// Городок HolyWorld для начала фильма: заснеженная улица, дома 1DEX1, Зако и
// Дедлонели (с комнатами внутри) и бар, где Нефор собирает всех. Всё из блоков
// игры; мебель — из кусков блоков (кровать, столы, стулья), как в Minecraft.
// Блок (x, y, z) занимает [x, x+1] × [y, y+1] × [z, z+1]; земля — верх на y = 0.

export const TOWN_EXT = {x0: -64, x1: 64, z0: -48, z1: 48};
const FLAT = {x0: -46, x1: 46, z0: -30, z1: 30};

const vnoise = (x: number, z: number, cell: number, seed: number) => {
	const gx = Math.floor(x / cell);
	const gz = Math.floor(z / cell);
	const fx = x / cell - gx;
	const fz = z / cell - gz;
	const s = (a: number) => a * a * (3 - 2 * a);
	const h = (i: number, j: number) => hash3(gx + i, gz + j, seed, 3);
	const a = h(0, 0) + (h(1, 0) - h(0, 0)) * s(fx);
	const b = h(0, 1) + (h(1, 1) - h(0, 1)) * s(fx);
	return a + (b - a) * s(fz);
};
const flatDist = (x: number, z: number) => Math.hypot(Math.max(FLAT.x0 - x, 0, x - FLAT.x1), Math.max(FLAT.z0 - z, 0, z - FLAT.z1));
export const townGround = (x: number, z: number) => {
	const d = flatDist(x, z);
	if (d <= 0) return 0;
	return Math.max(0, Math.min(18, Math.floor(d * 0.55 + vnoise(x, z, 8, 81) * 5 - 1)));
};

// ------------------------------------------------------------------ дома
export type Room = {id: string; x0: number; z0: number; x1: number; z1: number; H: number};
type HouseOpt = Room & {
	door: {x: number; z: number; w: number};
	wall: BlockId;
	base: BlockId;
	corner: BlockId;
	floor: BlockId;
	ceil: BlockId;
	roof: BlockId;
	windows: [number, number][]; // клетки стены (x, z), окно на высоте 1–2
	chimney?: [number, number];
};

export const BAR: Room = {id: 'bar', x0: -10, z0: -18, x1: 10, z1: -4, H: 6};
export const ME_HOUSE: Room = {id: 'me', x0: -31, z0: 6, x1: -22, z1: 14, H: 4};
export const ZAKO_HOUSE: Room = {id: 'zako', x0: 20, z0: 6, x1: 29, z1: 14, H: 4};
export const DEAD_HOUSE: Room = {id: 'dead', x0: -33, z0: -14, x1: -24, z1: -6, H: 4};

const house = (w: VoxelWorld, o: HouseOpt) => {
	const {x0, z0, x1, z1, H} = o;
	for (let x = x0; x <= x1; x++)
		for (let z = z0; z <= z1; z++) {
			const edgeX = x === x0 || x === x1;
			const edgeZ = z === z0 || z === z1;
			// пол и потолок
			w.set(x, -1, z, edgeX || edgeZ ? o.base : o.floor);
			w.set(x, H, z, o.ceil);
			for (let y = 0; y < H; y++) w.set(x, y, z, null);
			if (!edgeX && !edgeZ) continue;
			for (let y = 0; y < H; y++) w.set(x, y, z, edgeX && edgeZ ? o.corner : y === 0 ? o.base : o.wall);
		}
	for (const [x, z] of o.windows) for (let y = 1; y <= 2; y++) w.set(x, y, z, 'pane');
	// проём двери: 3 блока в высоту (бойцы выше игрока игры)
	for (let i = 0; i < o.door.w; i++) for (let y = 0; y < 3; y++) w.set(o.door.x + i, y, o.door.z, null);
	// двускатная крыша, конёк вдоль длинной стороны, на скатах снег
	const alongX = x1 - x0 >= z1 - z0;
	const [a0, a1, b0, b1] = alongX ? [x0, x1, z0, z1] : [z0, z1, x0, x1];
	for (let k = 0; ; k++) {
		const lo = b0 - 1 + k;
		const hi = b1 + 1 - k;
		if (lo > hi) break;
		const y = H + k;
		for (let a = a0 - 1; a <= a1 + 1; a++) {
			for (const b of lo === hi ? [lo] : [lo, hi]) {
				const [x, z] = alongX ? [a, b] : [b, a];
				w.set(x, y, z, o.roof);
			}
			// фронтоны
			if (a === a0 || a === a1)
				for (let b = lo + 1; b < hi; b++) {
					const [x, z] = alongX ? [a, b] : [b, a];
					w.set(x, y, z, o.wall);
				}
		}
	}
	if (o.chimney) {
		const [cx, cz] = o.chimney;
		const top = H + Math.ceil((alongX ? z1 - z0 : x1 - x0) / 2) + 2;
		for (let y = 0; y <= top; y++) w.set(cx, y, cz, 'redbricks');
	}
};

// Уличные фонари: тонкий чёрный столб на каменном основании, кронштейн к середине
// улицы и фонарь на цепи (центр столба x, z; d — куда смотрит кронштейн по z)
export type StreetLamp = {x: number; z: number; d: 1 | -1};
export const STREET_LAMPS: StreetLamp[] = [
	...[-34, -20, 15, 30].flatMap((x): StreetLamp[] => [
		{x: x + 0.5, z: -2.5, d: 1},
		{x: x + 4.5, z: 3.5, d: -1},
	]),
	{x: 4.5, z: -2.5, d: 1},
];
const LAMP_ARM = 0.7;
// середина фонаря (для света и ореола)
export const lampLantern = (l: StreetLamp) => new THREE.Vector3(l.x, 3.28, l.z + l.d * LAMP_ARM);
// фонарь Minecraft в его пропорциях (корпус 6×7 px, крышка 4×2, ручка, цепь); y0 — низ корпуса
export const lanternBoxes = (cx: number, y0: number, cz: number, chainTop: number): PropBox[] => {
	const P = 1 / 16;
	const iron: TexName = 'blackstone';
	const out: PropBox[] = [
		box([cx - 3 * P, y0, cz - 3 * P], [cx + 3 * P, y0 + 7 * P, cz + 3 * P], {top: 'lantern_top', side: 'lantern_side', bottom: 'lantern_top'}, true),
		box([cx - 2 * P, y0 + 7 * P, cz - 2 * P], [cx + 2 * P, y0 + 9 * P, cz + 2 * P], {top: 'lantern_top', side: 'lantern_lid', bottom: 'lantern_top'}),
		// ручка-дужка над крышкой
		box([cx - 1.5 * P, y0 + 9 * P, cz - 0.4 * P], [cx - 0.9 * P, y0 + 11 * P, cz + 0.4 * P], iron),
		box([cx + 0.9 * P, y0 + 9 * P, cz - 0.4 * P], [cx + 1.5 * P, y0 + 11 * P, cz + 0.4 * P], iron),
		box([cx - 1.5 * P, y0 + 11 * P, cz - 0.4 * P], [cx + 1.5 * P, y0 + 11.6 * P, cz + 0.4 * P], iron),
	];
	// цепь: звенья поперёк друг другу
	for (let y = y0 + 11.6 * P, i = 0; y < chainTop - 1e-3; y += 1.6 * P, i++) {
		const t = Math.min(chainTop, y + 1.6 * P);
		out.push(i % 2 ? box([cx - 0.35 * P, y, cz - 0.9 * P], [cx + 0.35 * P, t, cz + 0.9 * P], iron) : box([cx - 0.9 * P, y, cz - 0.35 * P], [cx + 0.9 * P, t, cz + 0.35 * P], iron));
	}
	return out;
};
const lampBoxes = (l: StreetLamp): PropBox[] => {
	const {x, z, d} = l;
	const c = lampLantern(l);
	const iron: TexName = 'blackstone';
	const sq = (r: number, y0: number, y1: number, tex: TexName) => box([x - r, y0, z - r], [x + r, y1, z + r], tex);
	// отрезок кронштейна вдоль улицы (от z+d*a до z+d*b)
	const arm = (a: number, b: number, y0: number, y1: number, r = 0.04) => box([x - r, y0, Math.min(z + d * a, z + d * b)], [x + r, y1, Math.max(z + d * a, z + d * b)], iron);
	return [
		// постамент: камень, обод, цоколь
		sq(0.3, 0, 0.4, 'stone_bricks'),
		sq(0.34, 0.4, 0.48, 'polished_blackstone_bricks'),
		sq(0.19, 0.48, 0.72, 'polished_blackstone_bricks'),
		// кованый столб с кольцами
		sq(0.08, 0.72, 4.18, iron),
		sq(0.12, 1.3, 1.37, iron),
		sq(0.12, 2.9, 2.97, iron),
		sq(0.13, 4.18, 4.26, iron),
		// навершие
		sq(0.08, 4.26, 4.38, iron),
		sq(0.04, 4.38, 4.5, iron),
		// кронштейн и подкос лесенкой, на конце — крюк
		arm(0.08, LAMP_ARM + 0.1, 3.94, 4.03),
		arm(0.08, 0.2, 3.56, 3.66, 0.035),
		arm(0.2, 0.32, 3.66, 3.76, 0.035),
		arm(0.32, 0.44, 3.76, 3.86, 0.035),
		arm(0.44, 0.56, 3.86, 3.94, 0.035),
		arm(LAMP_ARM + 0.02, LAMP_ARM + 0.1, 4.03, 4.1, 0.03),
		...lanternBoxes(c.x, c.y - 3.5 / 16, c.z, 3.94),
	];
};

export const buildTown = () => {
	const w = new VoxelWorld();
	const E = TOWN_EXT;
	for (let x = E.x0; x < E.x1; x++)
		for (let z = E.z0; z < E.z1; z++) {
			const h = townGround(x + 0.5, z + 0.5);
			let top: BlockId = 'snow';
			// улица вдоль x и площадь у бара: утоптанный снег с гравием
			const street = Math.abs(z + 0.5) < 2.6 + vnoise(x, z, 4, 83) * 0.8 && Math.abs(x) < 44;
			const square = Math.abs(x + 0.5) < 6 && z > -4 && z < 3;
			if (h === 0 && (street || square)) {
				const r = hash3(x, z, 84, 1);
				top = r > 0.72 ? 'gravel' : r > 0.3 ? 'coarse' : 'powder';
			} else if (h === 0 && hash3(x, z, 85, 1) > 0.86) top = 'powder';
			for (let y = Math.min(-3, h - 3); y < h; y++) w.set(x, y, z, y === h - 1 ? top : y >= h - 3 ? 'dirt' : 'stone');
		}

	// бар: тёмное дерево, двустворчатая дверь на площадь, камин в западной стене
	house(w, {
		...BAR,
		door: {x: -1, z: -4, w: 2},
		wall: 'planks',
		base: 'cobble',
		corner: 'darklog',
		floor: 'darkplanks',
		ceil: 'darkplanks',
		roof: 'roofdark',
		windows: [
			[-7, -4],
			[-6, -4],
			[-4, -4],
			[4, -4],
			[6, -4],
			[7, -4],
			[-10, -8],
			[-10, -7],
			[10, -8],
			[10, -7],
			[10, -13],
			[10, -12],
		],
		chimney: [-10, -11],
	});
	// столбы-балки по стенам бара и балки под потолком
	for (const x of [-5, 5]) for (const z of [-4, -18]) for (let y = 0; y < BAR.H; y++) w.set(x, y, z, 'darklog');
	for (const z of [-15, -11, -7]) for (let x = -9; x <= 9; x++) w.set(x, BAR.H - 1, z, 'darklog');
	// стойка: ряд обтёсанных брёвен, за ней бочки на боку и полки
	for (let x = -6; x <= 6; x++) w.set(x, 0, -14, 'oakstrip');
	for (let x = -8; x <= 8; x++) {
		if (Math.abs(x) <= 7) w.set(x, 0, -17, 'keg');
		if (Math.abs(x) <= 7 && x % 3 !== 0) w.set(x, 1, -17, 'keg');
		if (x % 3 === 0) {
			w.set(x, 1, -17, 'books');
			w.set(x, 2, -17, 'books');
		}
	}
	// камин: кирпичный выступ с топкой
	for (let z = -13; z <= -9; z++) for (let y = 0; y < BAR.H; y++) if (!(y < 2 && z >= -12 && z <= -10)) w.set(-9, y, z, 'redbricks');
	w.set(-9, -1, -11, 'netherrack');
	// бочки у входа снаружи и сено для коней
	for (const [x, z] of [
		[-8, -3],
		[-9, -3],
		[8, -3],
	])
		w.set(x, 0, z, 'barrel');
	for (const [x, z] of [
		[12, -6],
		[12, -7],
		[13, -6],
	])
		w.set(x, 0, z, 'hay');
	w.set(12, 1, -6, 'hay');

	// дом 1DEX1: камень и ель, дверь на улицу (север)
	house(w, {
		...ME_HOUSE,
		door: {x: -27, z: 6, w: 1},
		wall: 'planks',
		base: 'cobble',
		corner: 'log',
		floor: 'oakplanks',
		ceil: 'planks',
		roof: 'roofspruce',
		windows: [
			[-29, 14],
			[-28, 14],
			[-24, 6],
			[-22, 10],
			[-22, 11],
		],
	});
	// дом Зако: светлое дерево
	house(w, {
		...ZAKO_HOUSE,
		door: {x: 23, z: 6, w: 1},
		wall: 'oakplanks',
		base: 'cobble',
		corner: 'oaklog',
		floor: 'planks',
		ceil: 'oakplanks',
		roof: 'roofoak',
		windows: [
			[26, 6],
			[27, 6],
			[20, 10],
			[20, 11],
		],
	});
	// дом Дедлонели: каменный низ, кирпич
	house(w, {
		...DEAD_HOUSE,
		door: {x: -28, z: -6, w: 1},
		wall: 'redbricks',
		base: 'bricks',
		corner: 'stripped',
		floor: 'oakplanks',
		ceil: 'darkplanks',
		roof: 'roofdark',
		windows: [
			[-31, -6],
			[-30, -6],
			[-25, -6],
			[-33, -10],
			[-33, -9],
			[-24, -11],
		],
		chimney: [-24, -8],
	});
	// мебель из целых блоков: верстак и печь на кухне Дедлонели, полки у Зако, шкаф у 1DEX1
	w.set(-32, 0, -13, 'crafting');
	w.set(-31, 0, -13, 'furnace');
	w.set(-30, 0, -13, 'furnaceside');
	w.set(-25, 0, -13, 'barrel');
	w.set(-25, 1, -13, 'barrel');
	for (let z = 8; z <= 11; z++) for (let y = 0; y < 3; y++) w.set(28, y, z, 'books');
	w.set(21, 0, 13, 'crafting');
	w.set(-23, 0, 13, 'books');
	w.set(-23, 1, 13, 'books');
	w.set(-24, 0, 13, 'craftside');
	w.set(-23, 0, 7, 'barrel');

	// соседние дома без комнат — для улицы
	const extra: [number, number, number, number, BlockId, BlockId, BlockId][] = [
		[-46, -14, -38, -6, 'planks', 'log', 'roofspruce'],
		[16, -16, 26, -7, 'oakplanks', 'oaklog', 'roofoak'],
		[32, -14, 40, -6, 'redbricks', 'stripped', 'roofdark'],
		[-16, 6, -8, 13, 'oakplanks', 'oaklog', 'roofoak'],
		[4, 6, 12, 13, 'planks', 'darklog', 'roofspruce'],
		[34, 6, 42, 14, 'planks', 'log', 'roofdark'],
		[-44, 6, -36, 13, 'redbricks', 'stripped', 'roofspruce'],
	];
	extra.forEach(([x0, z0, x1, z1, wall, corner, roof], i) => {
		const front = z0 > 0 ? z0 : z1;
		const mid = Math.floor((x0 + x1) / 2);
		house(w, {
			id: `h${i}`,
			x0,
			z0,
			x1,
			z1,
			H: 4,
			door: {x: mid, z: front, w: 1},
			wall,
			base: 'cobble',
			corner,
			floor: 'planks',
			ceil: 'planks',
			roof,
			windows: [
				[mid - 2, front],
				[mid + 2, front],
			],
			chimney: i % 2 ? [x1, z0 + 2] : undefined,
		});
		// окна соседей светятся (там тоже не спят)
		for (const x of [mid - 2, mid + 2]) for (let y = 1; y <= 2; y++) w.set(x, y, front, 'window');
		// закрытая дверь
		for (let y = 0; y < 3; y++) w.set(mid, y, front, y === 0 ? 'doorbot' : 'doortop');
	});

	// ели на холмах и по краям
	const CELL = 6;
	for (let cx = Math.floor(E.x0 / CELL); cx < E.x1 / CELL; cx++)
		for (let cz = Math.floor(E.z0 / CELL); cz < E.z1 / CELL; cz++) {
			const x = cx * CELL + Math.floor(hash3(cx, cz, 86, 1) * (CELL - 2)) + 1;
			const z = cz * CELL + Math.floor(hash3(cx, cz, 87, 1) * (CELL - 2)) + 1;
			const d = flatDist(x, z);
			const p = d > 0 ? 0.75 : Math.abs(z) > 20 && hash3(cx, cz, 88, 1) > 0.4 ? 0.5 : 0;
			if (hash3(cx, cz, 89, 1) > p) continue;
			spruce(w, x, townGround(x + 0.5, z + 0.5), z, hash3(cx, cz, 90, 1));
		}
	return w;
};

// ------------------------------------------------------------------ мебель из кусков блоков
// Коробка с текстурами блока (развёртка как у блоков игры: каждая грань берёт
// свой кусок текстуры), координаты — в блоках.
export type PropBox = {a: [number, number, number]; b: [number, number, number]; tex: Faces | TexName; glow?: boolean};
const F = (t: TexName): Faces => ({top: t, side: t, bottom: t});
const box = (a: [number, number, number], b: [number, number, number], tex: Faces | TexName, glow = false): PropBox => ({a, b, tex, glow});

// стол: столешница и ножки; стул: сиденье, ножки и спинка (back — сторона спинки)
const table = (x0: number, z0: number, x1: number, z1: number, h: number, wood: TexName): PropBox[] => [
	box([x0, h - 0.12, z0], [x1, h, z1], wood),
	...[
		[x0 + 0.06, z0 + 0.06],
		[x1 - 0.2, z0 + 0.06],
		[x0 + 0.06, z1 - 0.2],
		[x1 - 0.2, z1 - 0.2],
	].map(([x, z]) => box([x, 0, z], [x + 0.14, h - 0.12, z + 0.14], wood)),
];
const chair = (x: number, z: number, back: 'n' | 's' | 'e' | 'w', wood: TexName): PropBox[] => {
	const s = 0.36;
	const out = [box([x - s, 0.36, z - s], [x + s, 0.46, z + s], wood)];
	for (const [dx, dz] of [
		[-1, -1],
		[1, -1],
		[-1, 1],
		[1, 1],
	])
		out.push(box([x + dx * (s - 0.04) - 0.05, 0, z + dz * (s - 0.04) - 0.05], [x + dx * (s - 0.04) + 0.05, 0.36, z + dz * (s - 0.04) + 0.05], wood));
	const t = 0.08;
	const B: Record<typeof back, PropBox> = {
		n: box([x - s, 0.46, z - s], [x + s, 1.25, z - s + t], wood),
		s: box([x - s, 0.46, z + s - t], [x + s, 1.25, z + s], wood),
		w: box([x - s, 0.46, z - s], [x - s + t, 1.25, z + s], wood),
		e: box([x + s - t, 0.46, z - s], [x + s, 1.25, z + s], wood),
	};
	out.push(B[back]);
	return out;
};

// Места героев (мировые координаты, куда ставить бойца и куда он смотрит)
export const SPOTS = {
	// 1DEX1 спит: голова у северной стены... кровать вдоль z у западной стены
	bed: {head: new THREE.Vector3(-29.2, 0, 13.5), foot: new THREE.Vector3(-29.2, 0, 10.9)},
	nightstand: new THREE.Vector3(-27.85, 0.8, 13.5),
	// Зако за столом с монитором (смотрит на юг, +z)
	zakoChair: new THREE.Vector3(24.5, 0, 11.9),
	monitor: new THREE.Vector3(24.5, 1.75, 13.75),
	zakoPhone: new THREE.Vector3(23.15, 1.02, 13.3),
	// Дедлонели ужинает (смотрит на север, -z)
	deadChair: new THREE.Vector3(-28.5, 0, -8.5),
	deadPlate: new THREE.Vector3(-28.5, 1.02, -9.75),
	deadPhone: new THREE.Vector3(-29.55, 1.02, -9.75),
	// бар: стол героев и стулья (по сторонам света)
	barTable: new THREE.Vector3(0.5, 0, -10.5),
	barSeats: {n: new THREE.Vector3(0.5, 0, -12.1), s: new THREE.Vector3(0.5, 0, -8.9), w: new THREE.Vector3(-1.2, 0, -10.5), e: new THREE.Vector3(2.2, 0, -10.5)},
	barDoor: new THREE.Vector3(0, 0, -4),
	fire: new THREE.Vector3(-8.5, 0, -10.5),
	// Нефор звонит у фонаря на площади перед баром
	neforCall: new THREE.Vector3(3.5, 0, -1.0),
};

export const buildProps = (): PropBox[] => {
	const out: PropBox[] = [];
	// --- кровать 1DEX1: рама из досок, красное одеяло, белая подушка
	const [bx0, bx1] = [-29.95, -28.45];
	const [bz0, bz1] = [10.5, 13.95];
	out.push(box([bx0, 0, bz0], [bx1, 0.22, bz1], 'spruce_planks'));
	out.push(box([bx0, 0.22, bz0], [bx1, 0.62, bz1 - 0.75], F('red_wool')));
	out.push(box([bx0 + 0.04, 0.22, bz1 - 0.75], [bx1 - 0.04, 0.66, bz1], F('white_wool')));
	out.push(box([bx0 - 0.05, 0, bz1 - 0.12], [bx1 + 0.05, 1.1, bz1], 'spruce_planks'));
	// тумбочка с телефоном
	out.push(box([-28.3, 0, 13.05], [-27.4, 0.8, 13.95], {top: 'oak_planks', side: 'barrel_side', bottom: 'oak_planks'}));
	// ковёр
	out.push(box([-27.6, 0, 8.2], [-24.4, 0.06, 11.6], F('light_gray_wool')));

	// --- Зако: стол с монитором, стул, ковёр
	out.push(...table(22.6, 12.9, 26.4, 13.98, 1.0, 'oak_planks'));
	out.push(...chair(24.5, 11.9, 'n', 'spruce_planks'));
	out.push(box([22.2, 0, 8.0], [26.8, 0.06, 10.4], F('blue_wool')));
	// кровать Зако у восточной стены
	out.push(box([21.05, 0, 7.05], [22.5, 0.22, 10.4], 'oak_planks'));
	out.push(box([21.05, 0.22, 7.8], [22.5, 0.6, 10.4], F('blue_wool')));
	out.push(box([21.09, 0.22, 7.05], [22.46, 0.64, 7.8], F('white_wool')));

	// --- Дедлонели: обеденный стол, стул, скатерть
	out.push(...table(-29.9, -10.6, -27.1, -9.2, 1.0, 'dark_oak_planks'));
	out.push(box([-29.6, 1.0, -10.5], [-27.4, 1.02, -9.3], F('white_wool')));
	out.push(...chair(-28.5, -8.5, 's', 'dark_oak_planks'));
	out.push(...chair(-28.5, -11.3, 'n', 'dark_oak_planks'));

	// --- бар: стол героев и четыре стула, ещё два стола, столешница стойки
	const T = SPOTS.barTable;
	out.push(...table(T.x - 1.0, T.z - 0.9, T.x + 1.0, T.z + 0.9, 1.0, 'spruce_planks'));
	out.push(...chair(SPOTS.barSeats.n.x, SPOTS.barSeats.n.z, 'n', 'dark_oak_planks'));
	out.push(...chair(SPOTS.barSeats.s.x, SPOTS.barSeats.s.z, 's', 'dark_oak_planks'));
	out.push(...chair(SPOTS.barSeats.w.x, SPOTS.barSeats.w.z, 'w', 'dark_oak_planks'));
	out.push(...chair(SPOTS.barSeats.e.x, SPOTS.barSeats.e.z, 'e', 'dark_oak_planks'));
	for (const [x, z] of [
		[-5.5, -7.5],
		[6.5, -9.5],
	]) {
		out.push(...table(x - 0.8, z - 0.8, x + 0.8, z + 0.8, 1.0, 'spruce_planks'));
		out.push(...chair(x - 1.5, z, 'w', 'dark_oak_planks'));
		out.push(...chair(x + 1.5, z, 'e', 'dark_oak_planks'));
	}
	out.push(box([-6.3, 1.0, -14.25], [7.3, 1.14, -12.7], 'dark_oak_planks'));
	// ковёр у входа
	out.push(box([-2.5, 0, -6.6], [2.5, 0.06, -4.05], F('red_wool')));
	// фонари вдоль улицы
	for (const l of STREET_LAMPS) out.push(...lampBoxes(l));
	return out;
};

// Двери: петля, ширина, высота; dir — куда открывается (поворот вокруг вертикали)
export type DoorDef = {id: string; hinge: THREE.Vector3; w: number; h: number; face: number; dir: 1 | -1};
export const DOORS: DoorDef[] = [
	{id: 'bar_l', hinge: new THREE.Vector3(-1, 0, -3.5), w: 1, h: 3, face: 0, dir: 1},
	{id: 'bar_r', hinge: new THREE.Vector3(1, 0, -3.5), w: 1, h: 3, face: Math.PI, dir: -1},
	{id: 'me', hinge: new THREE.Vector3(-27, 0, 6.5), w: 1, h: 3, face: 0, dir: -1},
	{id: 'zako', hinge: new THREE.Vector3(23, 0, 6.5), w: 1, h: 3, face: 0, dir: -1},
	{id: 'dead', hinge: new THREE.Vector3(-28, 0, -5.5), w: 1, h: 3, face: 0, dir: 1},
];

// Тёплые огни: фонари на улице, лампы в комнатах (позиция, цвет, сила, дальность)
export type Glow = {id: string; p: THREE.Vector3; color: string; i: number; d: number};
export const LIGHTS: Glow[] = [
	{id: 'bar_a', p: new THREE.Vector3(-3.5, 4.3, -10.5), color: '#ffb868', i: 9, d: 11},
	{id: 'bar_b', p: new THREE.Vector3(4.5, 4.3, -10.5), color: '#ffb868', i: 9, d: 11},
	{id: 'bar_c', p: new THREE.Vector3(0.5, 4.0, -15.5), color: '#ffc27a', i: 7, d: 9},
	{id: 'me_moon', p: new THREE.Vector3(-27.6, 2.7, 11.4), color: '#9db8ff', i: 5, d: 8},
	{id: 'zako_lamp', p: new THREE.Vector3(21.5, 3.2, 8.0), color: '#ffcf8a', i: 2.5, d: 8},
	{id: 'dead_lamp', p: new THREE.Vector3(-28.5, 2.4, -9.9), color: '#ffb35a', i: 6, d: 8},
	// фонарь у бара, под которым звонит Нефор
	{id: 'street', p: lampLantern(STREET_LAMPS[STREET_LAMPS.length - 1]).add(new THREE.Vector3(0, -0.15, 0)), color: '#ffb46a', i: 8, d: 12},
];
