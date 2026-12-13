import * as THREE from 'three';
import {hash3} from '../lib/rng';
import {P, mixP, wrap, type FPose, type RigMats} from '../war/rig';
import {headCenter, heroMats, type HeroFace} from './Hero';
import {reach} from './ik';
import {BOARD, DESK, HIP, LAMP_HEAD, LAPTOP, MIC, SEAT, SHEET_Y, SWITCH, TRAY, TRAY_COAL, TRAY_EMERALD, WALL_Z, cellPos, sheetX} from './layout';
import {winner, type GestId, type LookId, type Mark} from './script';
import {loudness} from './speech';
import {SCORE_IN, clipAt, gestsAt, locAt, lookAt, scoreAt, squintAt, type GestEv, type Loc, type ScoreEv} from './timeline';

// Игра ведущего. По времени ролика получаем позу, лицо, где стоит кресло и что в руке.
// Всё — чистая функция времени: ни пружин, ни накопленного состояния (кадры рендерятся
// не по порядку). Слои:
//   1) место: сидит за столом / стоит у доски / идёт / кладёт предмет в ячейку;
//   2) жизнь: дыхание, покачивание, моргание;
//   3) речь: рот по громкости, кивки и руки на ударных слогах;
//   4) взгляд: голова, корпус и кресло поворачиваются к цели;
//   5) жесты из сценария: цели для кистей (их находит обратная кинематика) и поправки позы.

const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sm = (x: number) => {
	const k = cl(x);
	return k * k * (3 - 2 * k);
};
const up = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (x: number) => Math.exp(-x * x);
// плавный шум −1..1
const noise = (t: number, seed: number) => {
	const i = Math.floor(t);
	const f = t - i;
	const a = hash3(i, seed, 7) * 2 - 1;
	const b = hash3(i + 1, seed, 7) * 2 - 1;
	return a + (b - a) * (f * f * (3 - 2 * f));
};

// ------------------------------------------------------------------ места
export const SHOULDER_SIT = HIP + 0.5625;
export const SHOULDER_STAND = 1.2375;
export const seatPos = () => new THREE.Vector3(SEAT.x, HIP - 0.675, SEAT.z);
export const seatedBase = (): FPose => P({air: 1, lean: 0.16, lRf: 1.5, lLf: 1.5, lRo: 0.14, lLo: 0.14, kR: 1.45, kL: 1.45, aRf: 0.5, aLf: 0.5, aRo: 0.1, aLo: 0.1, eR: 1.2, eL: 1.2, hp: 0.02});
const standBase = (): FPose => P({lean: 0.02, aRf: 0.05, aRo: 0.09, eR: 0.3, aLf: 0.05, aLo: 0.09, eL: 0.28, lRo: 0.05, lLo: 0.05});

// Где стоит ведущий у доски. У первого и второго листа — слева от доски (доска по левую
// руку), у третьего — зеркально, справа.
export type Spot = {pos: THREE.Vector3; facing: number; side: number; mir: boolean};
export const spotOf = (s: number): Spot => {
	const mir = s === 2;
	const x0 = sheetX(0) - 0.9;
	return {pos: v(mir ? 2 * BOARD.x - x0 : x0, 0, WALL_Z + 0.95), facing: mir ? -0.55 : 0.55, side: mir ? -1 : 1, mir};
};
export const mirX = (x: number, mir: boolean) => (mir ? 2 * BOARD.x - x : x);
// куда он смотрит, когда говорит «в камеру»
export const MAIN_CAM = v(0.25, 1.22, 3.2);
export const boardCam = (s: number) => v(mirX(0.75, s === 2), 1.5, 0.75);
// где стоит, когда кладёт предмет в ячейку (лицом к стене)
export const placeSpot = (server: number, cell: number) => {
	const c = cellPos(server, cell);
	return v(c.x + 0.26, 0, WALL_Z + 0.56);
};
// куда повёрнуто кресло, когда ведущий ушёл к доске
const yawOut = (s: number) => {
	const sp = spotOf(s);
	return Math.atan2(sp.pos.x - SEAT.x, sp.pos.z - SEAT.z);
};

const lookPoint = (to: LookId, loc: Loc): THREE.Vector3 => {
	switch (to) {
		case 'cam':
			return loc.kind === 'desk' ? MAIN_CAM.clone() : boardCam(loc.s);
		case 'board':
			return v(BOARD.x, BOARD.y, BOARD.z);
		case 'sheet0':
			return v(sheetX(0), SHEET_Y, BOARD.z);
		case 'sheet1':
			return v(sheetX(1), SHEET_Y, BOARD.z);
		case 'sheet2':
			return v(sheetX(2), SHEET_Y, BOARD.z);
		case 'laptop':
			return v(LAPTOP.x, LAPTOP.y + 0.14, LAPTOP.z);
		case 'lamp':
			return v(LAMP_HEAD.x, LAMP_HEAD.y - 0.25, LAMP_HEAD.z);
		case 'tray':
			return v(TRAY.x, TRAY.y, TRAY.z);
		case 'down':
			return v(0, DESK.top, 0.8);
		case 'left':
			return v(-3, 1.3, 1.5);
		case 'right':
			return v(3, 1.3, 1.5);
		case 'up':
			return v(0.3, 3, 2);
	}
};

// ------------------------------------------------------------------ речь
type Talk = {mouth: number; wide: number; beat: number; side: number; on: number};
const talkAt = (t: number): Talk => {
	const c = clipAt(t);
	const ts = t - c.s0;
	const loud = loudness(c.sp, ts);
	let beat = 0;
	let side = 1;
	const syl = c.sp.syl;
	for (let i = 0; i < syl.length; i++) {
		if (!syl[i].stress) continue;
		const x = (ts - syl[i].t - 0.03) / 0.17;
		if (x < -2.5 || x > 2.5) continue;
		const p = pulse(x);
		if (p > beat) {
			beat = p;
			side = hash3(i, c.i, 5) > 0.5 ? 1 : -1;
		}
	}
	const on = sm((ts + 0.3) / 0.35) * sm((c.d + 0.35 - ts) / 0.4);
	return {mouth: Math.pow(cl(loud * 1.2), 0.85), wide: 0.75 * noise(ts * 4.3, c.i + 20), beat, side, on};
};

const blinkAt = (t: number) => {
	const period = 3.3;
	const i = Math.floor(t / period);
	for (const j of [i - 1, i]) {
		const bt = (j + 0.15 + 0.7 * hash3(j, 11, 2)) * period;
		for (const off of hash3(j, 5, 9) > 0.75 ? [0, 0.32] : [0]) {
			const x = t - bt - off;
			if (x >= 0 && x < 0.2) return x < 0.04 || x > 0.15 ? 1 : 2;
		}
	}
	return 0;
};

// ------------------------------------------------------------------ жесты
type Held = {kind: Mark; grab: number; scale: number; hand: 'R' | 'L'}; // grab — 0..1, насколько предмет уже в руке
type GOut = {
	w: number; // сила жеста 0..1
	R?: THREE.Vector3; // цель правой кисти: в системе ведущего, от линии плеч (x — к его левой руке, z — вперёд)
	L?: THREE.Vector3;
	RW?: THREE.Vector3; // цель в мире
	LW?: THREE.Vector3;
	wR?: number;
	wL?: number;
	aim?: {hand: 'R' | 'L'; at: THREE.Vector3; len: number}; // показать рукой на точку
	d?: Partial<FPose>; // поправки позы (умножаются на w)
	yaw?: number; // поворот кресла / корпуса
	mouth?: number;
	wide?: number;
	eyes?: number;
	held?: Held;
};
type Ctx = {seated: boolean; side: number; loc: Loc};

const env = (tl: number, dur: number, a = 0.3, r = 0.4) => up(tl / a) * sm((dur - tl) / r);

const gesture = (g: GestEv, tl: number, c: Ctx): GOut | null => {
	const dur = g.dur;
	const w = env(tl, dur);
	const main: 'R' | 'L' = c.side > 0 ? 'L' : 'R'; // рука со стороны доски
	const id: GestId | 'fetch' = g.g;
	switch (id) {
		case 'open':
			return {w, R: v(-0.46, 0.05, 0.38), L: v(0.46, 0.05, 0.38), d: {lean: -0.04, hp: -0.05}};
		case 'openSmall':
			return {w, R: v(-0.34, -0.03, 0.44), L: v(0.34, -0.03, 0.44)};
		case 'shrug':
			return {w, R: v(-0.42, 0.08, 0.3), L: v(0.42, 0.08, 0.3), d: {hr: 0.1, hp: -0.03}, wide: -0.4};
		case 'point':
			if (!c.seated) return {w, aim: {hand: main, at: v(sheetX(g.s), SHEET_Y - 0.2, BOARD.z), len: 0.5}, yaw: c.side * 0.3, d: {hy: c.side * 0.35}};
			return {w, aim: {hand: 'L', at: v(BOARD.x, BOARD.y, BOARD.z), len: 0.5}, yaw: 0.3, d: {twist: 0.15, hy: 0.1}};
		case 'self':
			return {w, L: v(0.05, -0.04, 0.25), d: {hp: 0.03}};
		case 'count': {
			const ph = (tl - 0.35) / 0.42;
			let dip = 0;
			for (let k = 0; k < g.n; k++) dip = Math.max(dip, pulse((ph - k - 0.3) / 0.24));
			return {w, L: v(0.13, 0.0, 0.42), R: v(-0.03, 0.1 - 0.075 * dip, 0.43), d: {hp: 0.05 * dip}};
		}
		case 'headHold':
			return {w, R: v(-0.2, 0.4, 0.16), L: v(0.2, 0.4, 0.16), d: {hp: 0.2, lean: 0.07, hy: 0.12 * Math.sin(tl * 7)}, eyes: 2};
		case 'laugh':
			return {w, R: v(-0.3, -0.06, 0.4), L: v(0.3, -0.06, 0.4), wR: w * 0.6, wL: w * 0.6, d: {lean: -0.13, hp: -0.2, y: 0.012 * Math.abs(Math.sin(tl * 13))}, mouth: 0.7, wide: 0.9, eyes: 1};
		case 'leanIn':
			return {w: env(tl, dur, 0.45, 0.6), d: {lean: 0.13, hp: -0.1}};
		case 'leanBack':
			return {w: env(tl, dur, 0.45, 0.5), R: v(-0.3, -0.22, 0.24), L: v(0.3, -0.22, 0.24), d: {lean: -0.22, hp: 0.14}};
		case 'whistle':
			return {w, R: v(-0.33, -0.05, 0.42), L: v(0.33, -0.05, 0.42), wR: w * 0.7, wL: w * 0.7, d: {hp: -0.2, lean: -0.08}, mouth: 0.3, wide: -1};
		case 'wave':
			return {w, R: v(-0.36 + 0.1 * Math.sin(tl * 8.5), 0.42, 0.24), d: {hr: -0.06}, wide: 0.6};
		case 'lamp': {
			// рука идёт к выключателю, на 0.95 с нажимает
			const press = pulse((tl - 0.95) / 0.07);
			return {w: up(tl / 0.6) * sm((dur - tl) / 0.4), RW: v(SWITCH.x, SWITCH.y + 0.085 - 0.04 * press, SWITCH.z), d: {lean: 0.1, twist: -0.18}};
		}
		case 'mic':
			return {w, RW: v(MIC.x - 0.05 + 0.02 * Math.sin(tl * 6), MIC.y - 0.05, MIC.z + 0.03), d: {lean: 0.05}};
		case 'showE':
		case 'showC': {
			const tray = id === 'showE' ? TRAY_EMERALD : TRAY_COAL;
			const a = sm(tl / 0.45);
			const b = sm((tl - 0.5) / 0.45);
			const back = sm((tl - (dur - 0.85)) / 0.45);
			const e = sm((tl - (dur - 0.3)) / 0.3);
			const p0 = v(tray.x, tray.y + 0.05, tray.z);
			const p1 = v(0.34, 1.3, 0.74);
			const held = tl > 0.42 && tl < dur - 0.32;
			return {w: a * (1 - e), LW: p0.lerp(p1, b * (1 - back)), held: held ? {kind: id === 'showE' ? 'emerald' : 'coal', grab: 1, scale: 1 + 0.5 * b * (1 - back), hand: 'L'} : undefined};
		}
		case 'nod':
			return {w, d: {hp: 0.15 * Math.sin(tl * 14)}};
		case 'no':
			return {w, d: {hy: 0.22 * Math.sin(tl * 17)}};
		case 'think':
			return {w, R: v(-0.05, 0.1, 0.31), d: {hr: -0.1, hy: 0.12, hp: -0.08}};
		case 'chop': {
			const k = Math.pow(cl((tl - 0.32) / 0.1), 2);
			return {w: env(tl, dur, 0.25, 0.35), R: v(-0.2, 0.1, 0.4).lerp(v(-0.2, c.seated ? -0.135 : -0.22, 0.47), k), d: {hp: 0.06 * k, lean: 0.03 * k}};
		}
		case 'fist': {
			if (!c.seated) return {w, R: v(-0.3, 0.36 + 0.05 * Math.sin(tl * 11), 0.22), d: {hp: -0.05}};
			const k = Math.pow(cl((tl - 0.36) / 0.1), 2);
			return {w: env(tl, dur, 0.28, 0.35), R: v(-0.24, 0.2, 0.3).lerp(v(-0.24, -0.135, 0.47), k), d: {hp: 0.07 * k, lean: 0.05 * k}};
		}
		case 'lookAround':
			return {w, d: {hy: 0.6 * Math.sin((2 * Math.PI * tl) / dur), lean: 0.06, hp: 0.04}, eyes: 1};
		case 'down': {
			const jab = Math.max(pulse((tl - 0.45) / 0.09), pulse((tl - 0.8) / 0.09));
			return {w, R: v(-0.12, 0.03 - 0.1 * jab, 0.5), d: {hp: 0.05 * jab}};
		}
		case 'present':
			return {w, aim: {hand: main, at: v(sheetX(g.s), SHEET_Y - 0.2, BOARD.z), len: 0.5}, yaw: c.side * 0.35, d: {hy: c.side * 0.45, twist: c.side * 0.15}};
		case 'tap': {
			const jab = Math.max(pulse((tl - 0.45) / 0.09), pulse((tl - 0.8) / 0.09));
			return {w, aim: {hand: main, at: v(sheetX(g.s), SHEET_Y, BOARD.z), len: 0.42 + 0.09 * jab}, yaw: c.side * 0.45, d: {hy: c.side * 0.6}};
		}
		case 'sweep': {
			const k = sm((tl - 0.3) / Math.max(0.3, dur - 0.7));
			const a = cellPos(g.s, 0);
			return {w, aim: {hand: main, at: a.lerp(cellPos(g.s, 4), k), len: 0.5}, yaw: c.side * 0.45, d: {hy: c.side * 0.65, twist: c.side * 0.2}};
		}
		case 'winner': {
			const pump = v(-c.side * 0.3, 0.35 + 0.06 * Math.sin(tl * 10), 0.2);
			return {
				w,
				aim: {hand: main, at: v(sheetX(winner()), SHEET_Y, BOARD.z), len: 0.52},
				R: main === 'L' ? pump : undefined,
				L: main === 'R' ? pump : undefined,
				yaw: c.side * 0.3,
				d: {y: 0.03 * Math.abs(Math.sin(tl * 5)), hp: -0.1},
				mouth: 0.5,
				wide: 1,
			};
		}
		case 'fetch': {
			// рука идёт за предметом (за столом — в лоток, у доски — в карман) и поднимает его перед собой
			const a = sm(tl / 0.5);
			const b = sm((tl - 0.55) / 0.45);
			const held: Held | undefined = tl > 0.5 ? {kind: g.kind, grab: 1, scale: 1, hand: 'L'} : undefined;
			if (c.seated) {
				const tray = g.kind === 'emerald' ? TRAY_EMERALD : TRAY_COAL;
				return {w: a, LW: v(tray.x, tray.y + 0.05, tray.z).lerp(v(0.3, 1.14, 0.62), b), held};
			}
			return {w: a, L: v(0.2, -0.42, 0.08).lerp(v(0.24, 0.0, 0.34), b), held};
		}
		default:
			return null;
	}
};

// ------------------------------------------------------------------ кадр
export type HeldItem = {kind: Mark; pos: THREE.Vector3; rotY: number; scale: number};
export type HeroFrame = {pos: THREE.Vector3; facing: number; pose: FPose; face: HeroFace; chairYaw: number; held: HeldItem | null; mats: RigMats; head: THREE.Vector3};

type Body = {
	pos: THREE.Vector3;
	facing: number;
	pose: FPose;
	chairYaw: number;
	seated: boolean;
	side: number;
	restR?: THREE.Vector3;
	restL?: THREE.Vector3;
	restW: number;
	talkBox: number;
	gestures: boolean;
};

// поворот к цели взгляда: сколько достаётся корпусу/креслу и сколько голове
const aimHead = (b: Body, target: THREE.Vector3, bodyShare: number, twistShare: number) => {
	const head = v(b.pos.x, b.pos.y + 1.57, b.pos.z);
	const dy = wrap(Math.atan2(target.x - head.x, target.z - head.z) - b.facing);
	const pitch = -Math.atan2(target.y - head.y, Math.hypot(target.x - head.x, target.z - head.z));
	return {body: dy * bodyShare, twist: cl(dy * twistShare, -0.5, 0.5), head: cl(dy * (1 - bodyShare - twistShare), -1.05, 1.05), pitch: cl(pitch, -0.5, 0.6)};
};

const gazePoint = (t: number, loc: Loc) => {
	const lk = lookAt(t);
	return lookPoint(lk.from, loc).lerp(lookPoint(lk.to, loc), sm(lk.k));
};

const finish = (t: number, b: Body, loc: Loc): HeroFrame => {
	const talk = talkAt(t);
	const pose = b.pose;
	let chairYaw = b.chairYaw;
	let facing = b.facing;
	const face: HeroFace = {eyes: blinkAt(t), mouth: talk.mouth, wide: talk.wide};
	if (squintAt(t)) face.eyes = Math.max(face.eyes, 1);

	// жизнь
	pose.lean += 0.01 * Math.sin(t * 1.35) + 0.018 * noise(t * 0.37, 1) + 0.015 * talk.on;
	pose.roll += 0.014 * noise(t * 0.31, 2);
	pose.hr += 0.04 * noise(t * 0.43, 6) + 0.03 * talk.beat * talk.side * talk.on;
	pose.hy += 0.05 * noise(t * 0.52, 4);
	pose.hp += 0.025 * noise(t * 0.61, 5) + 0.06 * talk.beat * talk.on;
	pose.lean -= 0.012 * talk.beat * talk.on;
	if (!b.seated) {
		pose.x += 0.012 * noise(t * 0.22, 8);
		pose.twist += 0.03 * noise(t * 0.27, 9);
	}

	// жесты: сначала поправки позы и поворот, потом цели для кистей
	const ctx: Ctx = {seated: b.seated, side: b.side, loc};
	const outs: GOut[] = [];
	if (b.gestures)
		for (const g of gestsAt(t)) {
			const o = gesture(g, t - g.t, ctx);
			if (o && o.w > 0.001) outs.push(o);
		}
	let held: Held | undefined;
	for (const o of outs) {
		if (o.d) for (const k of Object.keys(o.d) as (keyof FPose)[]) (pose[k] as number) += (o.d[k] as number) * o.w;
		if (o.yaw) {
			if (b.seated) chairYaw += o.yaw * o.w;
			facing += o.yaw * o.w;
		}
		if (o.mouth !== undefined) face.mouth = Math.max(face.mouth, o.mouth * o.w);
		if (o.wide !== undefined) face.wide = lerp(face.wide ?? 0, o.wide, o.w);
		if (o.eyes !== undefined && o.w > 0.5) face.eyes = Math.max(face.eyes, o.eyes);
		if (o.held) held = o.held;
	}

	const sy = b.seated ? SHOULDER_SIT : SHOULDER_STAND;
	const cs = Math.cos(facing);
	const sn = Math.sin(facing);
	const toWorld = (p: THREE.Vector3) => v(b.pos.x + p.x * cs + p.z * sn, sy + p.y, b.pos.z - p.x * sn + p.z * cs);

	let m = heroMats(b.pos, facing, pose);
	const hand = (side: 'R' | 'L') => v(0, 0, 0).applyMatrix4(side === 'R' ? m.handR : m.handL);
	const shoulder = (side: 'R' | 'L') => v(0, 0, 0).applyMatrix4(side === 'R' ? m.armR : m.armL);
	const tgt = {R: b.restR ? b.restR.clone() : hand('R'), L: b.restL ? b.restL.clone() : hand('L')};
	const wt = {R: b.restW, L: b.restW};
	// руки «говорят»: на ударном слоге кисть приподнимается
	const beatR = talk.beat * talk.on * (talk.side < 0 ? 1 : 0.35);
	const beatL = talk.beat * talk.on * (talk.side > 0 ? 1 : 0.35);
	if (b.talkBox > 0) {
		const k = b.talkBox * talk.on;
		tgt.R.lerp(toWorld(v(-0.19, -0.3 + 0.05 * beatR, 0.27)), k);
		tgt.L.lerp(toWorld(v(0.19, -0.3 + 0.05 * beatL, 0.27)), k);
		wt.R = Math.max(wt.R, k);
		wt.L = Math.max(wt.L, k);
	} else {
		// за столом: кисти отрываются от стола на ударных слогах и чуть «плавают», пока он говорит
		const on = talk.on;
		tgt.R.y += 0.075 * beatR + on * (0.02 + 0.02 * noise(t * 0.9, 21));
		tgt.L.y += 0.075 * beatL + on * (0.02 + 0.02 * noise(t * 0.8, 22));
		tgt.R.x -= 0.035 * beatR + on * 0.025 * noise(t * 0.7, 23);
		tgt.L.x += 0.035 * beatL + on * 0.025 * noise(t * 0.75, 24);
		tgt.R.z -= 0.03 * beatR;
		tgt.L.z -= 0.03 * beatL;
	}
	for (const o of outs) {
		for (const side of ['R', 'L'] as const) {
			let p: THREE.Vector3 | undefined = side === 'R' ? o.RW : o.LW;
			const loc2 = side === 'R' ? o.R : o.L;
			if (!p && loc2) p = toWorld(loc2);
			if (!p && o.aim && o.aim.hand === side) {
				const s = shoulder(side);
				p = s.clone().add(o.aim.at.clone().sub(s).normalize().multiplyScalar(o.aim.len));
			}
			if (!p) continue;
			const w = (side === 'R' ? o.wR : o.wL) ?? o.w;
			p.y += 0.02 * (side === 'R' ? beatR : beatL);
			tgt[side].lerp(p, w);
			wt[side] = Math.max(wt[side], w);
		}
	}
	let out = pose;
	out = reach(out, 'R', tgt.R, b.pos, facing, cl(wt.R));
	out = reach(out, 'L', tgt.L, b.pos, facing, cl(wt.L));
	m = heroMats(b.pos, facing, out);
	let item: HeldItem | null = null;
	if (held) {
		const h = hand(held.hand);
		item = {kind: held.kind, pos: v(h.x, h.y + 0.05 * held.scale, h.z), rotY: facing + 0.25 * Math.sin(t * 1.7), scale: held.scale};
	}
	return {pos: b.pos, facing, pose: out, face, chairYaw, held: item, mats: m, head: headCenter(m)};
};

// сидит за столом
const DESK_R = v(-0.27, DESK.top + 0.115, 0.66);
const DESK_L = v(0.27, DESK.top + 0.115, 0.64);
const seatedBody = (t: number): Body => {
	const b: Body = {pos: seatPos(), facing: 0, pose: seatedBase(), chairYaw: 0, seated: true, side: 1, restW: 1, talkBox: 0, gestures: true};
	const a = aimHead(b, gazePoint(t, {kind: 'desk'}), 0.42, 0.18);
	const yaw = a.body + 0.04 * noise(t * 0.21, 3);
	b.chairYaw = yaw;
	b.facing = yaw;
	b.pose.twist += a.twist;
	b.pose.hy += a.head;
	b.pose.hp = a.pitch - b.pose.lean;
	// руки лежат на столе, пока кресло не отвернулось далеко
	b.restW = 1 - sm((Math.abs(yaw) - 0.45) / 0.4);
	b.restR = DESK_R.clone();
	b.restL = DESK_L.clone();
	return b;
};

// стоит у доски
const standBody = (t: number, s: number): Body => {
	const sp = spotOf(s);
	const b: Body = {pos: sp.pos.clone(), facing: sp.facing, pose: standBase(), chairYaw: yawOut(s), seated: false, side: sp.side, restW: 0, talkBox: 0.85, gestures: true};
	const a = aimHead(b, gazePoint(t, {kind: 'board', s}), 0.22, 0.2);
	b.facing += a.body;
	b.pose.twist += a.twist;
	b.pose.hy += a.head;
	b.pose.hp = a.pitch - b.pose.lean;
	return b;
};

// шаг: ноги и руки по фазе, корпус сам опускается на опорную ногу (legDrop в риге)
const stride = (p: FPose, phase: number, amp: number) => {
	const s = Math.sin(phase);
	p.lRf += 0.52 * s * amp;
	p.lLf -= 0.52 * s * amp;
	p.kR += Math.max(0, -Math.cos(phase)) * 0.75 * amp * (s < 0 ? 1 : 0.35);
	p.kL += Math.max(0, Math.cos(phase)) * 0.75 * amp * (s > 0 ? 1 : 0.35);
	p.aRf -= 0.4 * s * amp;
	p.aLf += 0.4 * s * amp;
	p.eR += 0.15 * amp;
	p.eL += 0.15 * amp;
	p.lean += 0.05 * amp;
	p.twist += 0.06 * s * amp;
};
const lerpAngle = (a: number, b: number, k: number) => a + wrap(b - a) * k;
const STEP = 0.62;

// идёт от стола к доске или обратно: tl — секунд с начала, dur — сколько длится
const walkBody = (t: number, tl: number, dur: number, from: Loc, to: Loc): Body => {
	const s = to.kind === 'board' ? to.s : (from as {s: number}).s;
	const sp = spotOf(s);
	const out = yawOut(s);
	const dir = v(Math.sin(out), 0, Math.cos(out));
	const front = v(SEAT.x, 0, SEAT.z).addScaledVector(dir, 0.36); // куда встаёт с кресла
	const dist = front.distanceTo(sp.pos);
	const b: Body = {pos: seatPos(), facing: 0, pose: seatedBase(), chairYaw: 0, seated: false, side: sp.side, restW: 0, talkBox: 0, gestures: false};
	if (to.kind === 'board') {
		const A = 0.8; // развернулся на кресле и встал
		const C = 0.75; // дошёл, повернулся к камере
		const rise = sm((tl - 0.32) / 0.5);
		const turn = sm(tl / 0.65);
		const k = cl((tl - A) / Math.max(0.5, dur - A - C * 0.5));
		const go = lerp(k, sm(k), 0.6);
		const settle = sm((tl - (dur - C)) / C);
		b.chairYaw = out * turn;
		b.facing = lerpAngle(out * turn, sp.facing, settle);
		b.pose = mixP(seatedBase(), standBase(), rise);
		const sit = seatPos();
		b.pos = sit.lerp(front, rise).lerp(sp.pos, go);
		stride(b.pose, ((go * dist) / STEP) * Math.PI, sm(k / 0.12) * sm((1 - k) / 0.15));
		b.seated = rise < 0.5;
		b.talkBox = 0.85 * settle;
		return b;
	}
	// обратно: повернулся к креслу, дошёл, развернулся и сел, кресло вернулось к столу
	const A = 0.45;
	const B = 0.65;
	const C = 0.7;
	const back = out + Math.PI;
	const k = cl((tl - A * 0.5) / Math.max(0.5, dur - A * 0.5 - B - C));
	const go = lerp(k, sm(k), 0.6);
	const turn0 = sm(tl / A);
	const sitT = sm((tl - (dur - B - C)) / B);
	const swivel = sm((tl - (dur - C)) / C);
	b.facing = lerpAngle(lerpAngle(sp.facing, back, turn0), out, sitT);
	b.facing = lerpAngle(b.facing, 0, swivel);
	b.chairYaw = out * (1 - swivel);
	b.pose = mixP(standBase(), seatedBase(), sitT);
	b.pos = sp.pos.clone().lerp(front, go).lerp(seatPos(), sitT);
	stride(b.pose, ((go * dist) / STEP) * Math.PI, sm(k / 0.12) * sm((1 - k) / 0.15));
	b.seated = sitT > 0.5;
	b.restR = DESK_R.clone();
	b.restL = DESK_L.clone();
	b.restW = swivel;
	return b;
};

// кладёт предмет в ячейку: крупный план, рука входит в кадр
const placeFrame = (t: number, sc: ScoreEv): HeroFrame => {
	const x = t - sc.t;
	const cell = cellPos(sc.server, sc.cell);
	const pos = placeSpot(sc.server, sc.cell);
	const pose = standBase();
	pose.lean = 0.07;
	pose.hy = 0.35;
	pose.hp = 0.12;
	const facing = Math.PI;
	const inK = up((x + SCORE_IN) / SCORE_IN);
	const outK = sm(x / 0.45);
	const from = v(cell.x + 0.03, cell.y - 0.05, cell.z + 0.36);
	const at = v(cell.x, cell.y - 0.035, cell.z + 0.085);
	const away = v(cell.x + 0.12, cell.y - 0.2, cell.z + 0.4);
	const target = from.lerp(at, inK).lerp(away, outK);
	const out = reach(pose, 'L', target, pos, facing, 1 - sm((x - 0.4) / 0.35));
	const m = heroMats(pos, facing, out);
	let held: HeldItem | null = null;
	if (x < 0) {
		const h = v(0, 0, 0).applyMatrix4(m.handL);
		const k = sm((x + 0.14) / 0.14);
		held = {kind: sc.kind, pos: v(h.x, h.y + 0.04, h.z - 0.03).lerp(cell, k), rotY: 0, scale: 1};
	}
	return {pos, facing, pose: out, face: {eyes: 0, mouth: 0, wide: 0}, chairYaw: 0, held, mats: m, head: headCenter(m)};
};

export const performAt = (t: number): HeroFrame => {
	const sc = scoreAt(t);
	const {ev, u} = locAt(t);
	if (sc) {
		const f = placeFrame(t, sc);
		f.chairYaw = ev.loc.kind === 'board' ? yawOut(ev.loc.s) : 0;
		return f;
	}
	if (ev.from && u < 1) return finish(t, walkBody(t, t - ev.t, ev.dur, ev.from, ev.loc), ev.loc);
	if (ev.loc.kind === 'desk') return finish(t, seatedBody(t), ev.loc);
	return finish(t, standBody(t, ev.loc.s), ev.loc);
};
