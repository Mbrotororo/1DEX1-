import * as THREE from 'three';
import {vnoise} from '../../dance/Spawn';
import {hash3} from '../../lib/rng';

// Третья часть: что добавлено к спавну HolyWorld (Spawn3) — места и рельеф.
// Площадь вокруг (0, 0, 0), север — −z.
//  • ПК в центре площади, рядом колокол;
//  • холм за северо-восточным углом площади: на вершине кольцо обсидиана
//    и якорь возрождения; после взрыва — воронка;
//  • замёрзший пруд у северной тропы, к западу от неё;
//  • ворота на северной тропе со стенами до северных домов; ТНТ разносит
//    ворота и соседний (северо-восточный) домик.

export const PC3 = new THREE.Vector3(0, 0, 0); // низ корпуса ПК
export const PC3_K = 0.72;
export const BELL = new THREE.Vector3(4.5, 0, 3.5); // колокол на столбах у ПК

// ---------------------------------------------------------------- холм
export const HILL = {x: 68, z: -58, r: 34, flat: 6, top: 16};
export const CRATER = {r: 15, depth: 10};

const profile = (d: number) => (d <= HILL.flat ? 1 : d >= HILL.r ? 0 : 0.5 * (1 + Math.cos((Math.PI * (d - HILL.flat)) / (HILL.r - HILL.flat))));

// высота холма (непрерывная): бугры по склону, вершина ровная
export const hillH = (x: number, z: number, crater = false) => {
	const d = Math.hypot(x - HILL.x, z - HILL.z);
	if (d >= HILL.r) return 0;
	const lump = d > HILL.flat + 1 ? (vnoise(x, z, 7, 5) - 0.5) * 2.4 * Math.sin((Math.PI * (d - HILL.flat)) / (HILL.r - HILL.flat)) : 0;
	let h = HILL.top * profile(d) + lump;
	if (crater && d < CRATER.r + 6) {
		const k = d / CRATER.r;
		if (k < 1) h -= CRATER.depth * (1 - k * k) * (0.85 + 0.3 * vnoise(x, z, 3, 9));
		h += 1.6 * Math.exp(-(((d - CRATER.r) / 2.6) ** 2));
	}
	return Math.max(0, h);
};

// поверхность столбца блоков (верх снежного слоя): блоки до floor(h), сверху слой снега по 1/8
export const columnTop = (x: number, z: number, crater = false) => {
	const h = hillH(x + 0.5, z + 0.5, crater);
	if (h < 0.06) return 0;
	const f = Math.floor(h);
	const layer = Math.max(1, Math.round((h - f) * 8)) / 8;
	return f + layer;
};

// высота земли под ногами (плавная): по поверхностям соседних столбцов
export const groundY3 = (x: number, z: number, crater = false) => {
	const fx = Math.floor(x - 0.5);
	const fz = Math.floor(z - 0.5);
	const ax = x - 0.5 - fx;
	const az = z - 0.5 - fz;
	const c00 = columnTop(fx, fz, crater);
	const c10 = columnTop(fx + 1, fz, crater);
	const c01 = columnTop(fx, fz + 1, crater);
	const c11 = columnTop(fx + 1, fz + 1, crater);
	return (c00 * (1 - ax) + c10 * ax) * (1 - az) + (c01 * (1 - ax) + c11 * ax) * az;
};

// вершина: кольцо обсидиана и якорь в центре
export const RING = {r0: 3.6, r1: 4.6};

// Высота, на которой стоят ноги: верх блока под точкой — ровно, без сглаживания
// между блоками (на вершине кольцо обсидиана — целый блок над снегом).
export const blockY3 = (x: number, z: number, crater = false) => {
	const cx = Math.floor(x);
	const cz = Math.floor(z);
	const top = columnTop(cx, cz, crater);
	if (top <= 0) return top;
	const d = Math.hypot(cx + 0.5 - HILL.x, cz + 0.5 - HILL.z);
	const f = Math.floor(hillH(cx + 0.5, cz + 0.5, crater));
	if (!crater && d >= RING.r0 && d <= RING.r1) return f + 1;
	// в воронке снег выжжен местами (как в Spawn3)
	if (crater && d < CRATER.r + 1 && hash3(cx, 1, cz, 73) >= 0.35) return f;
	return top;
};
// как хитбокс в Minecraft: стоит на самом высоком блоке под ступнями, а не под одной точкой
export const footY3 = (x: number, z: number, crater = false, r = 0.25) =>
	Math.max(blockY3(x, z, crater), blockY3(x - r, z - r, crater), blockY3(x + r, z - r, crater), blockY3(x - r, z + r, crater), blockY3(x + r, z + r, crater));
export const ANCHOR_BLOCK: [number, number, number] = [HILL.x, Math.floor(hillH(HILL.x + 0.5, HILL.z + 0.5)), HILL.z];
export const ANCHOR_AT = new THREE.Vector3(HILL.x + 0.5, ANCHOR_BLOCK[1] + 0.5, HILL.z + 0.5); // центр блока якоря
export const HILL_TOP = new THREE.Vector3(HILL.x + 0.5, columnTop(HILL.x, HILL.z), HILL.z + 0.5);
// точка на склоне по направлению от площади к вершине: k = 0 — подножие, 1 — вершина
export const SLOPE_DIR = new THREE.Vector3(HILL.x - 26, 0, HILL.z + 22).normalize();
export const slopeAt = (k: number, side = 0) => {
	const foot = new THREE.Vector3(HILL.x, 0, HILL.z).addScaledVector(SLOPE_DIR, -HILL.r);
	const p = foot.addScaledVector(SLOPE_DIR, (HILL.r - HILL.flat * 0.4) * k).add(new THREE.Vector3(-SLOPE_DIR.z, 0, SLOPE_DIR.x).multiplyScalar(side));
	p.y = footY3(p.x, p.z);
	return p;
};

// ---------------------------------------------------------------- пруд
export const POND = {x: -12, z: -40, rx: 7.5, rz: 5.5};
export const inPond = (x: number, z: number, grow = 0) => ((x - POND.x) / (POND.rx + grow)) ** 2 + ((z - POND.z) / (POND.rz + grow)) ** 2 < 1;

// ---------------------------------------------------------------- ворота и стены
export const GATE = {z: -50, x0: -5, x1: 4, h: 7}; // арка над тропой
export const WALLS: [number, number][] = [
	[-21, -6],
	[5, 21],
];
export const BLAST = new THREE.Vector3(19, 1.5, -50.5); // где рвётся ТНТ: у восточной стены, у домика
