import React from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {RUN_A, RUN_B} from '../anim';
import type {Mood} from '../Battlefield';
import type {CamState, Shot} from '../camera';
import {rigMatrices, rootMatrix, type FPose} from '../rig';
import type {FighterDef} from '../roster';
import {chestAt, headAt, type Actor} from '../stage';
import {Stage, v3, type Puppet} from './kit';
import {sm, type FxProps, type OverlayProps} from './scene';
import {flightPos, type Flight} from './fx';

// Общее для всех актов: стороны света, настроение, наша линия, дыхание,
// камеры (проезд, камера от пары бойцов), бег с продвижением, фоновые бои.

export const SOUTH = 0; // лицом к разлому
export const NORTH = Math.PI; // лицом к постаменту
export const NIGHT: Mood = {dawn: 0, rift: 0, snow: 0.6, aurora: 1, red: 0, scar: 0};
// война: красное сияние, разлом раскрыт, поле выжжено
export const WAR = (t: number, o: Partial<Mood> = {}): Mood => ({...NIGHT, red: 1, rift: 1, scar: 1, snow: 0.5, aurora: 0.6, pulse: 0.5 + 0.5 * Math.sin(t * 2.4), ...o});

// наша линия перед постаментом: слева направо (если смотреть с поля)
export const HW_ORDER = ['new4', 'new3', 'new2', 'drevchik', 'bloodu', 'smyrf', 'me', 'nefor', 'zako', 'bain', 'deadlonely', 'vasabi', 'new1'];
export const hwLine = (st: Stage, z: number, pose: (id: string, def: FighterDef) => FPose) => {
	const out: Record<string, Puppet> = {};
	HW_ORDER.forEach((id, i) => {
		const x = (i - 6) * 2.05;
		const p = st.add(id, v3(x, 0, z - Math.abs(x) * 0.07), SOUTH);
		p.a.keys[0].p = pose(id, p.a.def);
		out[id] = p;
	});
	return out;
};

// дыхание: еле заметно качается, чтобы стоящие не были статуями
export const breathe = (p: Puppet, t0: number, t1: number, seed: number) => {
	const base = p.last.p;
	for (let t = t0 + 0.4 + (seed % 5) * 0.13, i = 0; t < t1; t += 1.05, i++) p.key(t, {...base, lean: base.lean + (i % 2 ? 0.035 : -0.01), hp: base.hp + (i % 2 ? 0.03 : -0.02)});
};

export const cam = (pos: THREE.Vector3, look: THREE.Vector3, fov = 40, roll = 0): CamState => ({pos, look, fov, roll});
export const glide = (t0: number, t1: number, a: THREE.Vector3, b: THREE.Vector3, la: THREE.Vector3, lb: THREE.Vector3, fov = 40): Shot => ({
	kind: 'fn',
	t0,
	t1,
	f: (_ft, _st, k) => cam(a.clone().lerp(b, sm(0, 1, k)), la.clone().lerp(lb, sm(0, 1, k)), fov),
});

// Камера от пары: ось a→b, бок (вправо от a), высота; [вдоль, вбок, вверх] от середины
// пары в начале и в конце плана; смотрит в середину (или ближе к b при lookK > 0.5)
export type PairCam = {from: [number, number, number]; to: [number, number, number]; fov?: number; lookK?: number; lookY?: number; roll?: number};
export const pairShot = (t0: number, t1: number, a: Actor, b: Actor, o: PairCam): Shot => ({
	kind: 'fn',
	t0,
	t1,
	f: (_ft, s, k) => {
		const ca = chestAt(a, s);
		const cb = chestAt(b, s);
		const d = cb.clone().sub(ca).setY(0);
		if (d.lengthSq() < 1e-4) d.set(0, 0, 1);
		d.normalize();
		const n = new THREE.Vector3(-d.z, 0, d.x);
		const mid = ca.clone().lerp(cb, 0.5);
		const e = sm(0, 1, k);
		const [al, si, up] = o.from.map((v, i) => v + (o.to[i] - v) * e);
		const pos = mid.clone().addScaledVector(d, al).addScaledVector(n, si);
		pos.y = Math.max(0.25, mid.y + up);
		const look = ca
			.clone()
			.lerp(cb, o.lookK ?? 0.5)
			.add(v3(0, o.lookY ?? 0, 0));
		return cam(pos, look, o.fov ?? 40, o.roll ?? 0);
	},
});

// камера за одним бойцом: [вперёд, вбок, вверх] в его осях, смотрит в голову/грудь
export const actorShot = (t0: number, t1: number, a: Actor, from: [number, number, number], to: [number, number, number], fov = 40, look: 'head' | 'chest' = 'head', lookY = 0): Shot => ({
	kind: 'fn',
	t0,
	t1,
	f: (_ft, s, k) => {
		const h = look === 'head' ? headAt(a, s) : chestAt(a, s);
		const f = new THREE.Vector3(Math.sin(a.facing), 0, Math.cos(a.facing));
		const n = new THREE.Vector3(-f.z, 0, f.x);
		const e = sm(0, 1, k);
		const [fw, si, up] = from.map((v, i) => v + (to[i] - v) * e);
		const pos = h.clone().addScaledVector(f, fw).addScaledVector(n, si);
		pos.y = Math.max(0.2, h.y + up);
		return cam(pos, h.clone().add(v3(0, lookY, 0)), fov);
	},
});

// вспышка молнии в небе: белый заполняющий свет на миг
export const skyFlash = (at: number[]) => {
	const Flash: React.FC<FxProps> = ({t}) => {
		let k = 0;
		for (const a of at) if (t >= a && t < a + 0.5) k = Math.max(k, (1 - (t - a) / 0.5) ** 2 * (0.6 + 0.4 * Math.sin((t - a) * 60)));
		return k > 0.01 ? <ambientLight color="#dfe8ff" intensity={k * 4} /> : null;
	};
	return Flash;
};

// Шаги/бег с продвижением: speed блоков в секунду вперёд, смена ноги каждые period
export const advance = (p: Puppet, t0: number, t1: number, speed: number, period: number, arms?: FPose, legs: [FPose, FPose] = [RUN_A, RUN_B]) => {
	let i = 0;
	for (let t = t0; t < t1 - 1e-6; t += period, i++) {
		p.step(speed * Math.min(period, t1 - t));
		const leg = legs[i % 2];
		p.key(t + period, arms ? {...leg, aRf: arms.aRf, aRo: arms.aRo, eR: arms.eR, wpR: arms.wpR, aLf: arms.aLf, aLo: arms.aLo, eL: arms.eL, wpL: arms.wpL} : leg, 'lin');
	}
};

// Ход без проскальзывания: dist(t) — сколько пройдено к моменту t (метры).
// Частота шагов берётся из скорости, а размах ног подбирается по скелету так, чтобы
// опорная стопа за шаг уходила назад ровно на пройденное — стопа стоит на снегу,
// а не едет. Шагом при малой скорости, бегом при большой.
// Возвращает моменты постановки стоп (для звуков шагов).
// длиннее 1.25 м шаг не бывает (предел размаха ног) — на скорости чаще перебирает ногами
export const gaitPeriod = (v: number) => Math.min(v < 1.6 ? 0.58 - 0.1 * Math.min(1, Math.max(0, (v - 0.7) / 0.9)) : 0.38 - 0.13 * Math.min(1, (v - 1.6) / 3.6), 1.15 / Math.max(v, 0.1));
export const gaitSteps = (t0: number, t1: number, dist: (t: number) => number) => {
	const out: number[] = [];
	for (let t = t0; t < t1 - 1e-6; ) {
		const v = (dist(Math.min(t + 0.05, t1)) - dist(t)) / Math.max(1e-3, Math.min(0.05, t1 - t));
		const T = Math.min(gaitPeriod(v), t1 - t);
		t += T < 0.1 ? t1 - t : T;
		out.push(t);
	}
	return out;
};
const gaitLeg = (i: number, k: number, v: number): FPose => {
	const run = v >= 1.6;
	const kk = run ? Math.max(k, 0.6) : k;
	const base = i % 2 ? RUN_B : RUN_A;
	const lean = run ? 0.22 + 0.24 * Math.min(1, (v - 1.6) / 3.6) : 0.1;
	return {...base, lRf: base.lRf * k, lLf: base.lLf * k, kR: base.kR * kk, kL: base.kL * kk, lean, hp: run ? base.hp : -0.05};
};
// стопы в системе бойца (вперёд = +z), в блоках
const feetZ = (p: FPose, scale: number) => {
	const m = rigMatrices(rootMatrix(new THREE.Vector3(), 0, p, scale), p, 4);
	return [m.footR.z, m.footL.z];
};
export const gait = (p: Puppet, t0: number, t1: number, dist: (t: number) => number, arms?: FPose) => {
	const steps = gaitSteps(t0, t1, dist);
	const scale = p.a.def.scale ?? 1;
	let prev = t0;
	steps.forEach((t, i) => {
		const s = dist(t) - dist(prev);
		const v = s / (t - prev);
		prev = t;
		// опорная нога за шаг уходит назад на s (между позами A и B одного размаха); k — бисекцией
		const back = (k: number) => {
			const a = feetZ(gaitLeg(i + 1, k, v), scale);
			const b = feetZ(gaitLeg(i, k, v), scale);
			return Math.max(a[0] - b[0], a[1] - b[1]);
		};
		let lo = 0.02;
		let hi = 1.15;
		for (let n = 0; n < 30; n++) {
			const mid = (lo + hi) / 2;
			if (back(mid) < s) lo = mid;
			else hi = mid;
		}
		const leg = gaitLeg(i, lo, v);
		p.step(s);
		p.key(t, arms ? {...leg, aRf: arms.aRf, aRo: arms.aRo, eR: arms.eR, wpR: arms.wpR, aLf: arms.aLf, aLo: arms.aLo, eL: arms.eL, wpL: arms.wpL} : leg, 'lin');
	});
	return steps;
};

// Марш на месте под бит: колени по очереди вверх, стопа опускается на долю
export const marchInPlace = (p: Puppet, t0: number, t1: number, period: number, arms?: FPose) => {
	const withArms = (l: FPose): FPose => (arms ? {...l, aRf: arms.aRf, aRo: arms.aRo, eR: arms.eR, wpR: arms.wpR, aLf: arms.aLf, aLo: arms.aLo, eL: arms.eL, wpL: arms.wpL} : l);
	const down: FPose = {...RUN_A, lRf: 0, lLf: 0, kR: 0.05, kL: 0.05, lean: 0.06, hp: -0.04};
	p.key(t0, withArms(down), 'io');
	let i = 0;
	for (let t = t0; t + period <= t1 + 1e-6; t += period, i++) {
		const up: FPose = i % 2 ? {...down, lLf: 0.62, kL: 1.15} : {...down, lRf: 0.62, kR: 1.15};
		p.key(t + period * 0.45, withArms(up), 'out');
		p.key(t + period, withArms(down), 'in');
	}
};

// Шаг марша: ноги как у бега, но короче и прямее
const walkLeg = (a: FPose, k: number): FPose => ({...a, lRf: a.lRf * k, lLf: a.lLf * k, kR: a.kR * k, kL: a.kL * k, lean: 0.12});
export const WALK_A = walkLeg(RUN_A, 0.45);
export const WALK_B = walkLeg(RUN_B, 0.45);

// Фоновый бой двух бойцов без звука: обмен ударами до t1, затем (если loser) — смерть
export const skirmish = (st: Stage, a: Puppet, b: Puppet, t0: number, t1: number, seed: number, loser?: 'a' | 'b') => {
	st.quiet(() => {
		let t = t0 + 0.35 + (seed % 7) * 0.09;
		let i = seed;
		while (t < t1 - 0.6) {
			const r = i % 5;
			if (r === 0 || r === 3) st.clash(a, b, t, {style: i % 2 ? 'o' : 'h', power: 0.6});
			else if (r === 1 && b.a.def.left === 'shield') st.block(a, b, t);
			else if (r === 2) st.clash(b, a, t, {style: 'h', power: 0.6});
			else st.hit(i % 2 ? a : b, i % 2 ? b : a, t, {knock: 0.25});
			t += 0.85 + ((i * 37) % 11) * 0.05;
			i++;
		}
		if (loser) st.kill(loser === 'a' ? b : a, loser === 'a' ? a : b, Math.max(t, t1 - 0.5), {fall: seed % 2 ? 'fwd' : 'side'});
	});
};

// ------------------------------------------------------------------ монтаж планов
export type Mk = (t0: number, t1: number) => Shot;
export type Built = ReturnType<Stage['build']>;

// планы по времени сцены: начало каждого плана — момент действия, конец — начало следующего
export const cuts = (b: Built, len: number, list: [number, Mk][]): Shot[] => list.map(([s, mk], i) => mk(i === 0 ? 0 : b.clock.F(s), i + 1 < list.length ? b.clock.F(list[i + 1][0]) : len));
export const pair =
	(a: Actor, b: Actor, o: PairCam): Mk =>
	(t0, t1) =>
		pairShot(t0, t1, a, b, o);
export const actor =
	(a: Actor, from: [number, number, number], to: [number, number, number], fov = 40, look: 'head' | 'chest' = 'head', lookY = 0): Mk =>
	(t0, t1) =>
		actorShot(t0, t1, a, from, to, fov, look, lookY);
export const fixed =
	(a: THREE.Vector3, b: THREE.Vector3, la: THREE.Vector3, lb: THREE.Vector3, fov = 40): Mk =>
	(t0, t1) =>
		glide(t0, t1, a, b, la, lb, fov);
export const fn =
	(f: (s: number, k: number) => CamState): Mk =>
	(t0, t1) => ({kind: 'fn', t0, t1, f: (_ft, s, k) => f(s, k)});

// камера летит за предметом: чуть сзади и сверху
export const chase = (f: Flight, back = 2.0, up = 0.55, side = 0.45, fov = 50): Mk =>
	fn((s) => {
		const p = flightPos(f, s);
		const q = flightPos(f, s + 0.02);
		const d = q.clone().sub(p).normalize();
		const n = new THREE.Vector3(-d.z, 0, d.x).normalize();
		return cam(
			p
				.clone()
				.addScaledVector(d, -back)
				.addScaledVector(n, side)
				.add(v3(0, up, 0)),
			p.clone().addScaledVector(d, 2.5),
			fov,
		);
	});

// вспышка белым поверх кадра (молния)
export const whiteFlash = (at: number, len = 0.3, peak = 0.85) => {
	const Flash: React.FC<OverlayProps> = ({t}) => {
		const k = t >= at && t < at + len ? (1 - (t - at) / len) ** 1.5 * peak : 0;
		return k > 0.005 ? <AbsoluteFill style={{backgroundColor: '#f4f8ff', opacity: k}} /> : null;
	};
	return Flash;
};

export const guardArms = (p: FPose, g: FPose): FPose => ({...p, aRf: g.aRf, aRo: g.aRo, eR: g.eR, wpR: g.wpR, aLf: g.aLf, aLo: g.aLo, eL: g.eL, wpL: g.wpL});

// фоновые пары: [свой, чужой, центр x, z, угол линии, кто проиграет]
export type Bg = [string, string, number, number, number, ('a' | 'b')?];
export const background = (st: Stage, list: Bg[], t0: number, t1: number) =>
	list.map(([a, b, x, z, ang, loser], i) => {
		const [pa, pb] = st.pair(a, b, v3(x, 0, z), ang, 2.5);
		skirmish(st, pa, pb, t0, t1, i * 3 + 1, loser);
		return [pa, pb] as const;
	});

// Пойти/побежать в точку to с t0 до t1 по пути (лицом по ходу), потом повернуться к face.
// Сдвиги позы обнуляются: дальше боец стоит в точке пути.
export const goTo = (p: Puppet, t0: number, t1: number, to: THREE.Vector3, o: {face?: number; period?: number; arms?: FPose; walk?: boolean} = {}) => {
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const here = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	const dir = Math.atan2(to.x - here.x, to.z - here.z);
	const path = p.a.path ?? [{t: 0, p: base.clone(), f: f0, e: 'lin' as const}];
	p.hold(t0);
	path.push({t: t0, p: base.clone(), f: f0, e: 'lin'});
	p.x = 0;
	p.z = 0;
	p.key(t0 + 0.02, {...p.last.p, x: 0, z: 0});
	path.push({t: t0 + 0.02, p: here.clone(), f: f0, e: 'lin'});
	path.push({t: t0 + 0.22, p: here.clone(), f: dir, e: 'io'});
	path.push({t: t1, p: to.clone(), f: dir, e: 'lin'});
	if (o.face !== undefined) path.push({t: t1 + 0.35, p: to.clone(), f: o.face, e: 'io'});
	p.a.path = path;
	const legs: [FPose, FPose] = o.walk ? [WALK_A, WALK_B] : [RUN_A, RUN_B];
	const per = o.period ?? (o.walk ? 0.32 : 0.19);
	let i = 0;
	for (let t = t0 + 0.22; t < t1; t += per, i++) {
		const leg = legs[i % 2];
		p.key(t, o.arms ? {...leg, aRf: o.arms.aRf, aRo: o.arms.aRo, eR: o.arms.eR, wpR: o.arms.wpR} : leg, 'lin');
	}
	p.key(t1 + 0.2, p.guard);
};
