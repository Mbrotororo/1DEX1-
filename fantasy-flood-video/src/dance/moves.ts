// Хореография. Каждое движение — функция от доли b (с начала движения) -> поза.
// Углы в радианах, сдвиги в блоках. Персонаж смотрит на камеру (+z).
//   aRf/aLf — рука вперёд-вверх (PI = прямо вверх), aRo/aLo — рука в сторону от тела
//   (минус — поперёк тела), lRf/lLf — нога вперёд, lRo/lLo — нога в сторону.
import {BEAT, DROP_BEAT, END_BEAT} from './config';

export type Pose = {
	x: number;
	y: number;
	z: number;
	yaw: number;
	lean: number; // наклон корпуса вперёд
	roll: number; // наклон корпуса вбок (плюс — к своей правой руке)
	twist: number; // поворот плеч относительно ног
	hp: number; // голова: кивок
	hy: number; // голова: поворот
	hr: number; // голова: наклон
	aRf: number;
	aRo: number;
	aLf: number;
	aLo: number;
	lRf: number;
	lRo: number;
	lLf: number;
	lLo: number;
};

const KEYS = Object.keys({
	x: 0, y: 0, z: 0, yaw: 0, lean: 0, roll: 0, twist: 0, hp: 0, hy: 0, hr: 0,
	aRf: 0, aRo: 0, aLf: 0, aLo: 0, lRf: 0, lRo: 0, lLf: 0, lLo: 0,
}) as (keyof Pose)[];

export const NEUTRAL: Pose = {
	x: 0, y: 0, z: 0, yaw: 0, lean: 0, roll: 0, twist: 0, hp: 0, hy: 0, hr: 0,
	aRf: 0, aRo: 0.07, aLf: 0, aLo: 0.07, lRf: 0, lRo: 0, lLf: 0, lLo: 0,
};

const P = (p: Partial<Pose>): Pose => ({...NEUTRAL, ...p});
const PI = Math.PI;
const clamp01 = (v: number) => Math.min(1, Math.max(0, v));
const smooth = (v: number) => {
	const k = clamp01(v);
	return k * k * (3 - 2 * k);
};
const frac = (v: number) => v - Math.floor(v);
const wrapAngle = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

export const mixPose = (a: Pose, b: Pose, k: number): Pose => {
	const out = {} as Pose;
	for (const key of KEYS) {
		if (key === 'yaw') {
			const ya = wrapAngle(a.yaw);
			const yb = wrapAngle(b.yaw);
			out.yaw = ya + wrapAngle(yb - ya) * k;
		} else {
			out[key] = a[key] + (b[key] - a[key]) * k;
		}
	}
	return out;
};

export const mirrorPose = (p: Pose): Pose => ({
	...p,
	x: -p.x,
	yaw: -p.yaw,
	roll: -p.roll,
	twist: -p.twist,
	hy: -p.hy,
	hr: -p.hr,
	aRf: p.aLf,
	aRo: p.aLo,
	aLf: p.aRf,
	aLo: p.aRo,
	lRf: p.lLf,
	lRo: p.lLo,
	lLf: p.lRf,
	lLo: p.lRo,
});

// Прыжок: на долю стоит на полу, между долями — в воздухе
const hop = (b: number, h: number) => Math.pow(Math.sin(PI * frac(b)), 2) * h;

// Ключевые позы с «попаданием» в долю: держит позу, а в конце шага быстро
// переходит в следующую и встаёт в неё ровно на долю.
const keyed = (b: number, step: number, keys: Pose[], snap = 0.42) => {
	const i = Math.floor(b / step);
	const f = frac(b / step);
	const a = keys[((i % keys.length) + keys.length) % keys.length];
	const c = keys[(((i + 1) % keys.length) + keys.length) % keys.length];
	return mixPose(a, c, smooth((f - (1 - snap)) / snap));
};

// ------------------------------------------------------------------ движения

// Вступление до дропа: покачивание, в конце — «зарядка» перед прыжком
const groove = (b: number): Pose => {
	const s = Math.sin(PI * b);
	const base = P({
		y: hop(b, 0.035),
		roll: 0.05 * s,
		hp: 0.1 * Math.pow(Math.sin(PI * frac(b)), 2),
		hr: -0.05 * s,
		aRf: 0.22 * s,
		aLf: -0.22 * s,
		aRo: 0.12,
		aLo: 0.12,
		x: 0.05 * s,
	});
	const charge = P({
		lean: 0.35,
		hp: 0.3,
		aRf: -0.75,
		aLf: -0.75,
		aRo: 0.25,
		aLo: 0.25,
		lRf: 0.15,
		lLf: -0.15,
		y: -0.02,
	});
	return mixPose(base, charge, smooth((b - 6) / 1.6));
};

// «Хайп»: прыжки и удары кулаком вверх по очереди
const hype = (b: number): Pose => {
	const up = P({aRf: 2.9, aRo: 0.15, aLf: -0.45, aLo: 0.35, lRf: 0.45, lLf: -0.1, twist: 0.25, roll: -0.08, hy: 0.15, hp: -0.12});
	return {...keyed(b, 1, [up, mirrorPose(up)], 0.38), y: hop(b, 0.32)};
};

// Флосс: руки маятником через тело, бёдра в другую сторону
const floss = (b: number): Pose => {
	const s = Math.sin(2 * PI * b);
	const a = Math.abs(s);
	return P({
		aRo: 0.62 * s,
		aLo: -0.62 * s,
		aRf: s < 0 ? 0.5 * a : -0.3 * a,
		aLf: s > 0 ? 0.5 * a : -0.3 * a,
		x: -0.12 * s,
		roll: 0.12 * s,
		twist: -0.12 * s,
		lRo: 0.12 * Math.max(0, -s),
		lLo: 0.12 * Math.max(0, s),
		hr: -0.08 * s,
		hp: 0.05,
	});
};

// Гридди: шаги с пятки и «бинокль» у глаз во второй половине такта
const griddy = (b: number): Pose => {
	const w = Math.sin(2 * PI * b);
	const bar = frac(b / 4) * 4;
	const walk = P({
		lRf: 0.55 * w,
		lLf: -0.55 * w,
		aRf: -0.75 * w + 0.2,
		aLf: 0.75 * w + 0.2,
		aRo: 0.2,
		aLo: 0.2,
		lean: 0.22,
		z: 0.14 * Math.sin(PI * b * 0.5),
		y: hop(b * 2, 0.07),
		hp: 0.12,
	});
	const eyes = {
		...walk,
		aRf: 2.35,
		aRo: -0.5,
		aLf: 2.35,
		aLo: -0.5,
		lean: 0.1,
		hp: -0.05,
		hy: 0.18 * Math.sin(PI * b),
	};
	const k = smooth((bar - 1.7) / 0.3) * (1 - smooth((bar - 3.7) / 0.3));
	return mixPose(walk, eyes, k);
};

// Шаффл: «бегущий человек» с выбросом ноги вбок
const shuffle = (b: number): Pose => {
	const w = Math.sin(2 * PI * b);
	const side = Math.sin(PI * b);
	return P({
		lRf: 0.5 * Math.max(0, w) - 0.25 * Math.max(0, -w),
		lLf: 0.5 * Math.max(0, -w) - 0.25 * Math.max(0, w),
		lRo: 0.32 * Math.max(0, side) * Math.abs(w),
		lLo: 0.32 * Math.max(0, -side) * Math.abs(w),
		y: hop(b * 2, 0.1),
		x: 0.16 * side,
		aRf: 1.0 + 0.35 * w,
		aLf: 1.0 - 0.35 * w,
		aRo: 0.35,
		aLo: 0.35,
		lean: 0.12,
		roll: -0.06 * side,
		hp: 0.08,
	});
};

// Качание: корпус из стороны в сторону, руки большими дугами, колено вбок
const swing = (b: number): Pose => {
	const s = Math.sin(PI * b);
	const c = Math.cos(PI * b);
	return P({
		x: 0.2 * s,
		roll: -0.16 * s,
		lean: -0.05,
		aRf: 0.75 + 0.5 * c,
		aLf: 0.75 - 0.5 * c,
		aRo: 0.5 + 0.55 * s,
		aLo: 0.5 - 0.55 * s,
		lRo: 0.42 * Math.max(0, s) * Math.abs(Math.sin(2 * PI * b)),
		lLo: 0.42 * Math.max(0, -s) * Math.abs(Math.sin(2 * PI * b)),
		y: hop(b, 0.06),
		hr: 0.12 * s,
		hy: 0.1 * s,
	});
};

// Шаг с указанием пальцем вверх и хлопком
const pointStep = (b: number): Pose => {
	const point = P({aRf: 2.3, aRo: 0.55, aLf: -0.15, aLo: 0.55, lRo: 0.38, roll: 0.1, hy: -0.2, hp: -0.18, x: -0.08});
	const clap = P({aRf: 1.25, aRo: -0.32, aLf: 1.25, aLo: -0.32, lean: 0.08, hp: 0.12});
	const low = P({aRf: 0.5, aRo: 0.7, aLf: 0.5, aLo: 0.7, lean: 0.2, hp: 0.2, lRf: 0.25, lLf: -0.2});
	return {...keyed(b, 1, [point, clap, mirrorPose(point), low], 0.36), y: hop(b, 0.12)};
};

// Вращение на 360° и поза руками вверх
const spin = (b: number): Pose => {
	const prep = P({lean: 0.25, aRf: 0.6, aRo: 0.9, aLf: 0.6, aLo: 0.9, hp: 0.25});
	const out = P({aRo: 1.45, aLo: 1.45, y: 0.18});
	const v = P({aRo: 2.45, aLo: 2.45, aRf: 0.2, aLf: 0.2, hp: -0.25, lRo: 0.2, lLo: 0.2});
	const k = smooth((b - 0.6) / 0.6);
	const turn = smooth((b - 1) / 2);
	let p = mixPose(prep, out, k);
	p.yaw = turn * 2 * PI;
	p.y = Math.sin(PI * clamp01((b - 1) / 2)) * 0.35;
	p = mixPose(p, v, smooth((b - 3) / 0.35));
	return p;
};

// Связка руками в стиле тикток-танцев: смена позы каждые полдоли
const waves = (b: number): Pose => {
	const keys = [
		P({aRf: 1.4, aRo: -0.65, aLo: 0.3, roll: -0.08, hy: 0.2}),
		P({aLf: 1.4, aLo: -0.65, aRo: 0.3, roll: 0.08, hy: -0.2}),
		P({aRf: 2.85, aRo: 0.35, aLf: 2.85, aLo: 0.35, hp: -0.2, y: 0.1}),
		P({aRf: -0.2, aRo: 0.6, aLf: -0.2, aLo: 0.6, lean: 0.12}),
		P({aRo: 1.3, aLo: 0.25, roll: 0.2, x: -0.12, hr: 0.15}),
		P({aLo: 1.3, aRo: 0.25, roll: -0.2, x: 0.12, hr: -0.15}),
		P({aRf: 0.55, aRo: 0.65, lean: 0.25, hp: 0.25, lRf: 0.3}),
		P({aRf: 1.5, aRo: -0.36, aLf: 1.5, aLo: -0.36, hp: 0.05}),
	];
	return {...keyed(b, 0.5, keys, 0.5), y: hop(b, 0.06)};
};

// Финал: центр — руки вверх, друзья показывают на центр
const finale = (b: number, side: -1 | 0 | 1): Pose => {
	const breathe = Math.sin(b * 1.4) * 0.03;
	if (side === 0) {
		return P({aRo: 2.5, aLo: 2.5, aRf: 0.25, aLf: 0.25, hp: -0.2 + breathe, lRo: 0.18, lLo: 0.18, y: 0});
	}
	// поза левого друга (справа от меня — зеркально, это делает dancerPose)
	return P({aLf: 0.35, aLo: 1.25, aRf: -0.15, aRo: 0.55, roll: -0.12, hy: 0.45, hr: -0.1 + breathe, lLo: 0.15, lRf: 0.1});
};

// ------------------------------------------------------------------ план танца
type Segment = {
	from: number; // доля начала
	move: (b: number, side: -1 | 0 | 1) => Pose;
	// правый друг танцует зеркально
	mirror?: boolean;
	// запаздывание по долям: слева -> центр -> справа («волна»)
	ripple?: number;
};

const PLAN: Segment[] = [
	{from: 0, move: groove, mirror: true},
	{from: DROP_BEAT, move: hype, mirror: true},
	{from: 16, move: floss, mirror: true},
	{from: 24, move: griddy},
	{from: 32, move: shuffle, mirror: true},
	{from: 40, move: swing, mirror: true},
	{from: 48, move: pointStep, mirror: true},
	{from: 56, move: spin, ripple: 0.18},
	{from: 60, move: waves, mirror: true},
	{from: 64, move: griddy},
	{from: 68, move: hype, mirror: true},
	{from: 72, move: floss, mirror: true},
	{from: END_BEAT, move: finale},
];

const BLEND = 0.3; // доли на переход между движениями

const evalSegment = (i: number, beat: number, side: -1 | 0 | 1) => {
	const seg = PLAN[i];
	const b = beat - seg.from;
	const p = seg.move(b, side);
	return seg.mirror && side === 1 ? mirrorPose(p) : p;
};

// side: -1 — друг слева, 0 — я, 1 — друг справа
export const dancerPose = (t: number, side: -1 | 0 | 1): Pose => {
	const raw = t / BEAT;
	let i = 0;
	while (i < PLAN.length - 1 && raw >= PLAN[i + 1].from) i++;
	const ripple = PLAN[i].ripple ?? 0;
	const beat = raw - ripple * (side + 1);
	let j = 0;
	while (j < PLAN.length - 1 && beat >= PLAN[j + 1].from) j++;
	let pose = evalSegment(j, beat, side);
	const into = beat - PLAN[j].from;
	if (j > 0 && into < BLEND) {
		pose = mixPose(evalSegment(j - 1, beat, side), pose, smooth(into / BLEND));
	}
	// в финале правый друг — зеркало левого
	if (j === PLAN.length - 1 && side === 1) pose = mirrorPose(pose);
	return pose;
};
