import * as THREE from 'three';
import {PLAYER_SCALE} from '../scene/Player';

// Риг бойца Minecraft. Вся «кинематика» считается здесь матрицами: по позе
// получаем мировые матрицы каждой части тела и оружия. Те же матрицы рисуют
// модель и дают положение клинка для следов, искр и звуков — всё совпадает.
//
// Размеры внутри — в пикселях скина (рост 32), персонаж смотрит в +z.
// Углы: aRf/aLf — рука вперёд-вверх (PI — вверх), aRo/aLo — в сторону (минус —
// поперёк тела), lRf/lLf — нога вперёд, lRo/lLo — в сторону.
// У рук и ног есть сгиб посередине (локоть, колено): eR/eL — предплечье
// вперёд-вверх, kR/kL — голень назад. Сам сгиб плавно рисует шейдер (Fighter).

export type FPose = {
	// смещение корня в локальной системе бойца (z — вперёд), в блоках
	x: number;
	y: number;
	z: number;
	yaw: number;
	pitch: number; // сальто: всё тело вокруг центра (плюс — вперёд)
	bank: number; // колесо: всё тело вбок (плюс — к своей правой руке)
	air: number; // 0 — ноги стоят на земле (корпус опускается при сгибе ног), 1 — в воздухе
	lean: number;
	twist: number;
	roll: number;
	hp: number;
	hy: number;
	hr: number;
	aRf: number;
	aRo: number;
	aLf: number;
	aLo: number;
	eR: number;
	eL: number;
	lRf: number;
	lRo: number;
	lLf: number;
	lLo: number;
	kR: number;
	kL: number;
	// оружие в правой/левой руке: наклон относительно предплечья и поворот кисти
	wpR: number;
	wrR: number;
	wpL: number;
	wrL: number;
};

export const POSE_KEYS = [
	'x',
	'y',
	'z',
	'yaw',
	'pitch',
	'bank',
	'air',
	'lean',
	'twist',
	'roll',
	'hp',
	'hy',
	'hr',
	'aRf',
	'aRo',
	'aLf',
	'aLo',
	'eR',
	'eL',
	'lRf',
	'lRo',
	'lLf',
	'lLo',
	'kR',
	'kL',
	'wpR',
	'wrR',
	'wpL',
	'wrL',
] as const satisfies readonly (keyof FPose)[];

// Спокойная стойка: руки чуть согнуты, оружие в кулаке смотрит вверх-вперёд.
// Угол клинка от вертикали (вид сбоку) = wp - aRf - eR: 0 — вверх, PI/2 — вперёд.
export const REST: FPose = {
	x: 0,
	y: 0,
	z: 0,
	yaw: 0,
	pitch: 0,
	bank: 0,
	air: 0,
	lean: 0,
	twist: 0,
	roll: 0,
	hp: 0,
	hy: 0,
	hr: 0,
	aRf: 0.08,
	aRo: 0.07,
	aLf: 0.06,
	aLo: 0.07,
	eR: 0.3,
	eL: 0.25,
	lRf: 0,
	lRo: 0,
	lLf: 0,
	lLo: 0,
	kR: 0,
	kL: 0,
	wpR: 1.0,
	wrR: 0,
	wpL: 0.95,
	wrL: 0,
};

export const P = (p: Partial<FPose>): FPose => ({...REST, ...p});

export const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

// Смешивание поз. Углы сальто/колеса не заворачиваем: 0 -> 2PI — это полный оборот.
export const mixP = (a: FPose, b: FPose, k: number): FPose => {
	if (k <= 0) return a;
	if (k >= 1) return b;
	const o = {} as FPose;
	for (const key of POSE_KEYS) {
		if (key === 'yaw') o.yaw = a.yaw + wrap(b.yaw - a.yaw) * k;
		else o[key] = a[key] + (b[key] - a[key]) * k;
	}
	return o;
};

export const mirrorP = (p: FPose): FPose => ({
	...p,
	x: -p.x,
	yaw: -p.yaw,
	bank: -p.bank,
	roll: -p.roll,
	twist: -p.twist,
	hy: -p.hy,
	hr: -p.hr,
	aRf: p.aLf,
	aRo: p.aLo,
	aLf: p.aRf,
	aLo: p.aRo,
	eR: p.eL,
	eL: p.eR,
	lRf: p.lLf,
	lRo: p.lLo,
	lLf: p.lRf,
	lLo: p.lRo,
	kR: p.kL,
	kL: p.kR,
	wpR: p.wpL,
	wrR: -p.wrL,
	wpL: p.wpR,
	wrL: -p.wrR,
});

// ------------------------------------------------------------------ матрицы
export const K = PLAYER_SCALE; // блоков в пикселе скина
const PIVOT = 14; // центр сальто/колеса (пиксели от пола)
export const HAND_Y = -9.6; // хват относительно плеча
export const ELBOW_Y = -4; // локоть: середина руки (рука от +2 до -10)
export const KNEE_Y = -6; // колено: середина ноги (нога от 0 до -12)
const HIP = 12;
const HALF = 2; // половина толщины ноги

export type RigMats = {
	legR: THREE.Matrix4;
	legL: THREE.Matrix4;
	body: THREE.Matrix4;
	head: THREE.Matrix4;
	armR: THREE.Matrix4;
	armL: THREE.Matrix4;
	handR: THREE.Matrix4; // точка хвата, ось Y оружия — вдоль клинка
	handL: THREE.Matrix4;
	footR: THREE.Vector3; // подошвы (мировые) — для следов и снега
	footL: THREE.Vector3;
	bend: {armR: number; armL: number; legR: number; legL: number}; // сгибы для шейдера
};

const e = new THREE.Euler();
const q = new THREE.Quaternion();
const v = new THREE.Vector3();
const one = new THREE.Vector3(1, 1, 1);

const tr = (m: THREE.Matrix4, x: number, y: number, z: number) => m.multiply(new THREE.Matrix4().makeTranslation(x, y, z));
const rot = (m: THREE.Matrix4, x: number, y: number, z: number, order: THREE.EulerOrder = 'XYZ') => {
	e.set(x, y, z, order);
	return m.multiply(new THREE.Matrix4().makeRotationFromEuler(e));
};

// Насколько опустить корпус, чтобы нижняя точка ног (ступня, колено или
// лежащая голень) стояла на земле. В воздухе (air = 1) не опускаем.
const legDepth = (f: number, o: number, k: number) => {
	const thigh = 6 * Math.cos(f) * Math.cos(o);
	const shin = f - k; // угол голени от вертикали
	const side = HALF * Math.abs(Math.sin(shin));
	const foot = thigh + 6 * Math.cos(shin) * Math.cos(o);
	return Math.max(foot, thigh) + side;
};
export const legDrop = (p: FPose) => {
	const d = Math.max(legDepth(p.lRf, p.lRo, p.kR), legDepth(p.lLf, p.lLo, p.kL));
	return (HIP - d) * K * (1 - Math.min(1, Math.max(0, p.air)));
};

// Корень: мировое положение бойца + поворот + масштаб, затем сальто/колесо вокруг центра
export const rootMatrix = (pos: THREE.Vector3, facing: number, p: FPose, scale = 1) => {
	const m = new THREE.Matrix4();
	q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), facing + p.yaw);
	v.set(p.x, p.y - legDrop(p) * scale, p.z)
		.applyQuaternion(q)
		.add(pos);
	m.compose(v, q, one.clone().multiplyScalar(K * scale));
	if (p.pitch !== 0 || p.bank !== 0) {
		tr(m, 0, PIVOT, 0);
		rot(m, p.pitch, 0, -p.bank, 'XZY');
		tr(m, 0, -PIVOT, 0);
	}
	return m;
};

export const rigMatrices = (root: THREE.Matrix4, p: FPose, armW: number): RigMats => {
	const armX = 4 + armW / 2;
	const legR = rot(tr(root.clone(), -1.99, 12, 0), -p.lRf, 0, -p.lRo);
	const legL = rot(tr(root.clone(), 1.99, 12, 0), -p.lLf, 0, p.lLo);
	const torso = rot(tr(root.clone(), 0, 12, 0), p.lean, p.twist, p.roll, 'YXZ');
	const head = rot(tr(torso.clone(), 0, 12, 0), p.hp, p.hy, p.hr, 'YXZ');
	const armR = rot(tr(torso.clone(), -armX, 10, 0), -p.aRf, 0, -p.aRo);
	const armL = rot(tr(torso.clone(), armX, 10, 0), -p.aLf, 0, p.aLo);
	// кисть: локоть, предплечье, хват
	const handR = rot(tr(rot(tr(armR.clone(), 0, ELBOW_Y, 0), -p.eR, 0, 0), 0, HAND_Y - ELBOW_Y, 0), p.wpR, p.wrR, 0, 'YXZ');
	const handL = rot(tr(rot(tr(armL.clone(), 0, ELBOW_Y, 0), -p.eL, 0, 0), 0, HAND_Y - ELBOW_Y, 0), p.wpL, -p.wrL, 0, 'YXZ');
	const foot = (leg: THREE.Matrix4, k: number) => new THREE.Vector3(0, -6, 0).applyMatrix4(rot(tr(leg.clone(), 0, KNEE_Y, 0), k, 0, 0));
	return {
		legR,
		legL,
		body: torso,
		head,
		armR,
		armL,
		handR,
		handL,
		footR: foot(legR, p.kR),
		footL: foot(legL, p.kL),
		// поворот нижней половины вокруг оси X: колено — назад, локоть — вперёд
		bend: {armR: -p.eR, armL: -p.eL, legR: p.kR, legL: p.kL},
	};
};

// Точка на оружии (в пикселях скина вдоль клинка) в мировых координатах
export const handPoint = (hand: THREE.Matrix4, along: number, out = new THREE.Vector3()) => out.set(0, along, 0).applyMatrix4(hand);

// Разложение матрицы в позицию/поворот/масштаб для R3F
export type TRS = {position: THREE.Vector3; quaternion: THREE.Quaternion; scale: THREE.Vector3};
export const trs = (m: THREE.Matrix4): TRS => {
	const position = new THREE.Vector3();
	const quaternion = new THREE.Quaternion();
	const scale = new THREE.Vector3();
	m.decompose(position, quaternion, scale);
	return {position, quaternion, scale};
};
