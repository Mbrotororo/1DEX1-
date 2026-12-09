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

// Take the L (Fortnite): «L» из пальцев у лба, прыжки с ноги на ногу,
// свободная нога выбрасывается вбок и возвращается
const takeTheL = (b: number): Pose => {
	const side = Math.floor(b) % 2 === 0 ? 1 : -1; // какой ногой бьёт эта доля
	const f = frac(b);
	const kick = Math.sin(PI * f); // нога: наружу в середине доли, обратно к доле
	const pose = P({
		// правая рука — «L» у виска (почти вертикально, чтобы не закрывать лицо),
		// левая качается внизу
		aRf: 2.8,
		aRo: -0.2,
		aLf: 0.35 + 0.25 * kick,
		aLo: 0.55,
		lean: -0.08,
		roll: 0.1 * side * kick,
		x: -0.08 * side * kick,
		hr: 0.12 + 0.06 * side * kick,
		hp: -0.1,
		hy: 0.12,
		y: hop(b, 0.16),
	});
	if (side > 0) {
		pose.lRo = 0.62 * kick;
		pose.lRf = 0.12 * kick;
		pose.lLf = -0.08 * kick;
	} else {
		pose.lLo = 0.62 * kick;
		pose.lLf = 0.12 * kick;
		pose.lRf = -0.08 * kick;
	}
	return pose;
};

// Orange Justice (Fortnite): согнутые руки широко гребут через тело из
// стороны в сторону, корпус пружинит, нога выставляется вперёд-вбок
const orangeJustice = (b: number): Pose => {
	const left = P({
		aRf: 0.95,
		aRo: -0.55,
		aLf: 0.3,
		aLo: 0.95,
		twist: 0.32,
		roll: -0.1,
		lean: 0.2,
		lRf: 0.45,
		lRo: 0.28,
		lLf: -0.12,
		x: -0.1,
		hy: 0.25,
		hp: 0.12,
	});
	const right = mirrorPose(left);
	const p = keyed(b, 1, [left, right], 0.55);
	// пружинка: присед на долю, вверх между долями; руки чуть подкачивают
	const bounce = Math.cos(2 * PI * b);
	p.y = hop(b, 0.1) - 0.03;
	p.lean += 0.08 * (bounce + 1) * 0.5;
	p.aRf += 0.18 * bounce;
	p.aLf += 0.18 * bounce;
	return p;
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

// На каждую пару — свой танец: смена пары = смена танца
const PLAN: Segment[] = [
	{from: 0, move: groove, mirror: true}, // вступление до дропа
	{from: DROP_BEAT, move: floss, mirror: true}, // пара 1: Флосс (Fortnite)
	{from: 20, move: griddy}, // пара 2: Гридди (TikTok)
	{from: 40, move: takeTheL, mirror: true}, // пара 3: Take the L (Fortnite)
	{from: 60, move: orangeJustice, mirror: true}, // пара 4: Orange Justice (Fortnite)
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
