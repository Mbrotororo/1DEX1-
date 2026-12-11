import React from 'react';
import * as THREE from 'three';
import {RUN_A, RUN_B} from '../../anim';
import {WALK_A, WALK_B, cam, fn, type Mk} from '../../film/common';
import {v3, who, type Puppet} from '../../film/kit';
import type {OverlayProps} from '../../film/scene';
import {PovOverlay, povFilter, type PovPlan} from '../../film/pov';
import {P, type FPose} from '../../rig';
import type {FighterDef} from '../../roster';
import {headAt, matsAt, placeAt, type Actor, type PathKey} from '../../stage';
import {walkPath} from '../../part2/common';
import {P3_FUNTIME, P3_HOLYWORLD} from '../army';
import {smooth} from '../calm';
import {solidOf} from '../live';
import {blockTop3} from '../solid3';
import {p3tex} from '../p3tex';
import {footY3, groundY3} from '../world3';

// Общее для сцен третьей части: герои, армии, бег по рельефу, вид глазами.

export const NORTH = Math.PI;
export const SOUTH = 0;
export const EAST = Math.PI / 2;
export const WEST = -Math.PI / 2;

export const ME3: FighterDef = who('me');
export const KIS3: FighterDef = {...who('kislota'), id: 'kislota_p2', right: 'dagger'};
export const BL3: FighterDef = {...who('bloodu'), left: 'bow'};

// лучники в рукопашной — с мечом
export const melee = (d: FighterDef): FighterDef => (d.left === 'bow' ? {...d, right: d.right ?? 'netherite_sword', left: undefined} : d);
export const HWS = P3_HOLYWORLD.slice(1).map(melee); // без Bloodu
export const FTS = P3_FUNTIME.map(melee);

// спокойно стоит с оружием в опущенной руке
export const CALM3: FPose = P({lRo: 0.05, lLo: 0.05, lean: 0.05, aRf: 0.18, aRo: 0.12, eR: 0.35, wpR: 1.15, aLf: 0.12, aLo: 0.12, eL: 0.3, wpL: 1.1});

// высота земли под ногами: верх блока (на холме — без сглаживания между блоками)
export const onGround = (p: THREE.Vector3, crater = false) => p.setY(footY3(p.x, p.z, crater));

// ---------------------------------------------------------------- шаги по блокам
// Как в Майнкрафте: на блок выше — прыжок (оттолкнулся, ноги поджаты, приземлился
// на согнутые), с блока ниже — шаг с края и приземление; снег и полублоки — просто шаг.
// Каждый блок — свой прыжок: в воздухе герой пролетает не дальше следующего края,
// а на крутом склоне идёт медленнее (опоздание добирает бегом по ровному).
const G3 = 32; // м/с²: гравитация игрока в Майнкрафте
const VMAX = 7.5; // быстрее этого по ровному не догоняет
const VCAP = 10; // быстрее не бегает вообще (спринт с прыжками и зельем скорости)
const PUSH = P({lRf: 0.55, kR: 1.0, lLf: 0.5, kL: 0.95, lean: 0.5, hp: -0.15, aRf: -0.5, aRo: 0.15, eR: 0.4, wpR: 1.3, aLf: -0.5, aLo: 0.15, eL: 0.4, wpL: 1.3});
const TUCK = P({lRf: 1.25, kR: 1.7, lLf: 0.85, kL: 1.45, lean: 0.25, hp: -0.1, air: 1, aRf: 0.7, aRo: 0.25, eR: 0.5, wpR: 1.3, aLf: 0.6, aLo: 0.25, eL: 0.5, wpL: 1.3});
const OFF = P({lRf: 0.75, kR: 0.2, lLf: -0.35, kL: 0.7, lean: 0.12, hp: 0.15, air: 1, aRf: 0.3, aRo: 0.45, eR: 0.4, wpR: 1.3, aLf: 0.25, aLo: 0.45, eL: 0.4, wpL: 1.3});
const LAND = P({lRf: 0.75, kR: 1.25, lLf: 0.45, kL: 1.0, lean: 0.45, hp: 0.05, aRf: 0.2, aRo: 0.3, eR: 0.6, wpR: 1.3, aLf: 0.15, aLo: 0.3, eL: 0.6, wpL: 1.3});
// шаг на ступеньку: нога поднята на блок (правая или левая)
const UP_R = P({lRf: 0.95, kR: 1.2, lLf: -0.25, kL: 0.35, lean: 0.3, hp: 0.05, aRf: -0.35, aLf: 0.35, eR: 0.4, eL: 0.4});
const UP_L = P({lLf: 0.95, kL: 1.2, lRf: -0.25, kR: 0.35, lean: 0.3, hp: 0.05, aLf: -0.35, aRf: 0.35, eR: 0.4, eL: 0.4});
type Move = {ts: number; tl: number; y0: number; y1: number; v0: number; kind: 'hop' | 'drop' | 'step'};
// для проверки: какие прыжки получились и на сколько опоздал (смотрит скрипт проверки)
export const climbLog: {id: string; t0: number; late: number; moves: Move[]}[] = [];
type ClimbOpts = {arms?: FPose; per?: number; face?: number; end?: FPose; crater?: boolean; walk?: boolean; ground?: (x: number, z: number) => number};

// Обход препятствий площади (дома, ёлки, фонари, подарки, сугробы, ПК): если прямо
// не пройти — точки поворота по пути в обход; время до каждой точки плана — прежнее.
const detour3 = (p: Puppet, pts: [number, THREE.Vector3][], t0: number) => {
	const S = solidOf(p);
	if (!S) return pts;
	const last = p.a.path?.[p.a.path.length - 1];
	let a = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), last ? last.f : p.a.facing).add(last ? last.p : p.a.pos);
	let ta = t0;
	const out: [number, THREE.Vector3][] = [];
	for (const [t, q0] of pts) {
		const q = S.nudge(q0.clone(), 0.8);
		const way = S.route(a, q);
		if (way.length) {
			const all = [a, ...way, q];
			const cum = [0];
			for (let i = 1; i < all.length; i++) cum.push(cum[i - 1] + Math.hypot(all[i].x - all[i - 1].x, all[i].z - all[i - 1].z));
			const L = cum[cum.length - 1] || 1;
			way.forEach((w, i) => out.push([ta + ((t - ta) * cum[i + 1]) / L, w.clone().setY(q.y)]));
		}
		out.push([t, q]);
		a = q;
		ta = t;
	}
	return out;
};

// Шагом по площади, как во второй части, но в обход домов, ёлок, фонарей, ПК и столбов колокола
export const walk3 = (p: Puppet, t0: number, pts: [number, THREE.Vector3][], o: {face?: number; arms?: FPose} = {}) => walkPath(p, t0, detour3(p, pts, t0), o);

// Ход по ломаной pts ([время, точка]) по блокам: высота — по верху блока под ногами
// (или o.ground), на каждом крае — прыжок вверх, шаг вниз или шаг на ступеньку.
// Возвращает время, когда дошёл (на крутом склоне — позже последней точки).
export const climb3 = (p: Puppet, t0: number, pts0: [number, THREE.Vector3][], o: ClimbOpts = {}) => {
	const pts = o.ground ? pts0 : detour3(p, pts0, t0);
	const g = o.ground ?? ((x: number, z: number) => footY3(x, z, o.crater));
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const path: PathKey[] = p.a.path ?? [{t: 0, p: base.clone(), f: f0, e: 'lin'}];
	const start = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	p.hold(t0);
	path.push({t: t0, p: base.clone(), f: f0, e: 'lin'});
	p.x = 0;
	p.z = 0;
	p.key(t0 + 0.02, {...p.last.p, x: 0, z: 0});
	const ta = t0 + 0.02;
	const knots: [number, THREE.Vector3][] = [[ta, start.setY(0)], ...pts.map(([t, q]): [number, THREE.Vector3] => [Math.max(t, ta), q.clone().setY(0)])];
	const n = knots.length;
	// длина пути до каждой точки и куда лицом на каждом отрезке
	const S = [0];
	const heads = [f0];
	for (let i = 1; i < n; i++) {
		const a = knots[i - 1][1];
		const b = knots[i][1];
		S.push(S[i - 1] + a.distanceTo(b));
		heads.push(a.distanceTo(b) > 1e-3 ? Math.atan2(b.x - a.x, b.z - a.z) : heads[i - 1]);
	}
	const L = S[n - 1];
	const segOf = (s: number) => {
		for (let i = 1; i < n; i++) if (S[i] - S[i - 1] > 1e-6 && s <= S[i] + 1e-9) return i;
		return n - 1;
	};
	const posAt = (s: number) => {
		const i = segOf(s);
		const len = S[i] - S[i - 1];
		const k = len > 1e-6 ? Math.min(1, Math.max(0, (s - S[i - 1]) / len)) : 1;
		return {q: knots[i - 1][1].clone().lerp(knots[i][1], k), f: heads[i]};
	};
	const vPlan = (s: number) => {
		const i = segOf(s);
		return Math.min(VCAP, (S[i] - S[i - 1]) / Math.max(0.05, knots[i][0] - knots[i - 1][0]));
	};
	// края блоков по пути (два края у угла блока — один)
	const DS = 0.02;
	const edges: {s: number; e: number; y0: number; y1: number}[] = [];
	const q0 = posAt(0).q;
	const h0 = g(q0.x, q0.z);
	let hp = h0;
	for (let s = DS; s <= L + 1e-9; s += DS) {
		const q = posAt(s).q;
		const h = g(q.x, q.z);
		if (Math.abs(h - hp) > 0.02) {
			const e = edges[edges.length - 1];
			if (e && s - DS / 2 - e.e < 0.12) {
				e.y1 = h;
				e.e = s - DS / 2;
			} else edges.push({s: s - DS / 2, e: s - DS / 2, y0: hp, y1: h});
		}
		hp = h;
	}
	// прыжки (по длине пути): толчок до края, край — когда ноги уже выше блока,
	// приземление — до следующего края
	type Air = {s0: number; s1: number; T: number; y0: number; y1: number; v0: number; kind: 'hop' | 'drop'};
	const airs: Air[] = [];
	const steps: {s: number; y0: number; y1: number}[] = [];
	let floor = 0;
	edges.forEach((e, k) => {
		const dh = e.y1 - e.y0;
		const sE = (e.s + e.e) / 2;
		if (Math.abs(dh) < 0.05) return;
		if (Math.abs(dh) <= 0.55) {
			steps.push({s: sE, y0: e.y0, y1: e.y1});
			floor = sE + 0.05;
			return;
		}
		let v0: number;
		let T: number;
		let fc: number;
		if (dh > 0) {
			v0 = Math.sqrt(2 * G3 * (dh + 0.3));
			T = (v0 + Math.sqrt(2 * G3 * 0.3)) / G3;
			const t1 = (v0 - Math.sqrt(Math.max(0, v0 * v0 - 2 * G3 * dh))) / G3;
			fc = (t1 + T) / 2 / T;
		} else {
			v0 = 1.2;
			T = (v0 + Math.sqrt(v0 * v0 - 2 * G3 * dh)) / G3;
			fc = 0.15;
		}
		const next = k + 1 < edges.length ? edges[k + 1].s - 0.12 : L;
		const span = Math.max(0, Math.min(vPlan(sE) * T, (sE - floor) / fc, (Math.min(next, L) - sE) / (1 - fc)));
		airs.push({s0: sE - fc * span, s1: sE + (1 - fc) * span, T, y0: e.y0, y1: e.y1, v0, kind: dh > 0 ? 'hop' : 'drop'});
		floor = sE + (1 - fc) * span + 0.02;
	});
	// время: в воздухе — сколько длится прыжок, по ровному — со скоростью по плану;
	// опоздание добирается бегом быстрее (до VMAX) и укороченными остановками
	const airIn = (a: number, b: number) => {
		let A = 0;
		let len = 0;
		for (const r of airs) {
			const lo = Math.max(a, r.s0);
			const hi = Math.min(b, r.s1);
			if (r.s1 - r.s0 < 1e-4) {
				if (r.s0 >= a && r.s0 < b) A += r.T;
			} else if (hi > lo) {
				A += ((hi - lo) / (r.s1 - r.s0)) * r.T;
				len += hi - lo;
			}
		}
		return {A, len};
	};
	const speed: number[] = [0];
	const waits: number[] = [0];
	let lag = 0;
	for (let i = 1; i < n; i++) {
		const P = knots[i][0] - knots[i - 1][0];
		const len = S[i] - S[i - 1];
		if (len < 1e-6) {
			const w = Math.max(0, P - lag);
			lag += w - P;
			speed.push(0);
			waits.push(w);
			continue;
		}
		const {A, len: la} = airIn(S[i - 1], S[i]);
		const G = len - la;
		const vp = Math.min(VCAP, len / Math.max(1e-3, P));
		const room = P - lag - A;
		const v = G < 1e-6 ? vp : room > 1e-3 ? Math.min(Math.max(vp, VMAX), Math.max(vp, G / room)) : Math.max(vp, VMAX);
		lag += A + (G > 1e-6 ? G / v : 0) - P;
		speed.push(v);
		waits.push(0);
	}
	// узлы (время, длина пути): переломы скорости, прыжки, остановки
	const cuts = new Set<number>([0, L, ...S]);
	for (const r of airs) cuts.add(r.s0).add(r.s1);
	const cs = [...cuts].sort((x, y) => x - y);
	const nodes: {t: number; s: number}[] = [{t: ta, s: 0}];
	const tOff = new Map<Air, number>();
	let t = ta;
	const pend: number[] = []; // остановки, отложенные до приземления
	const inAir = (s: number) => airs.find((r) => r.s0 < s - 1e-6 && r.s1 > s + 1e-6);
	const stopAt = (s: number) => {
		for (let i = 1; i < n; i++) if (S[i] - S[i - 1] < 1e-6 && Math.abs(S[i] - s) < 1e-6 && waits[i] > 0) pend.push(waits[i]);
	};
	const flush = (s: number) => {
		if (inAir(s)) return;
		for (const w of pend.splice(0)) {
			t += w;
			nodes.push({t, s});
		}
	};
	stopAt(0);
	flush(0);
	for (let j = 0; j < cs.length; j++) {
		const s = cs[j];
		for (const r of airs)
			if (r.s1 - r.s0 < 1e-4 && Math.abs(r.s0 - s) < 1e-6 && !tOff.has(r)) {
				tOff.set(r, t);
				t += r.T;
				nodes.push({t, s});
			} else if (Math.abs(r.s0 - s) < 1e-6 && !tOff.has(r)) tOff.set(r, t);
		if (j + 1 === cs.length) break;
		const sB = cs[j + 1];
		if (sB - s < 1e-7) continue;
		const r = airs.find((x) => x.s0 <= s + 1e-7 && x.s1 >= sB - 1e-7 && x.s1 - x.s0 >= 1e-4);
		const v = speed[segOf((s + sB) / 2)] || 1;
		t += r ? ((sB - s) / (r.s1 - r.s0)) * r.T : (sB - s) / v;
		nodes.push({t, s: sB});
		stopAt(sB);
		flush(sB);
	}
	let tFin = t;
	const sAt = (tt: number) => {
		if (tt <= nodes[0].t) return 0;
		for (let i = 1; i < nodes.length; i++)
			if (tt <= nodes[i].t) {
				const a = nodes[i - 1];
				const b = nodes[i];
				return b.t - a.t < 1e-9 ? b.s : a.s + ((b.s - a.s) * (tt - a.t)) / (b.t - a.t);
			}
		return L;
	};
	const tAtS = (s: number) => {
		for (let i = 1; i < nodes.length; i++)
			if (nodes[i].s >= s - 1e-9) return nodes[i].s - nodes[i - 1].s < 1e-9 ? nodes[i - 1].t : nodes[i - 1].t + ((nodes[i].t - nodes[i - 1].t) * (s - nodes[i - 1].s)) / (nodes[i].s - nodes[i - 1].s);
		return tFin;
	};
	const moves: Move[] = [
		...airs.map((r): Move => ({ts: tOff.get(r) ?? tAtS(r.s0), tl: (tOff.get(r) ?? tAtS(r.s0)) + r.T, y0: r.y0, y1: r.y1, v0: r.v0, kind: r.kind})),
		...steps.map((st): Move => {
			const tc = tAtS(st.s);
			return {ts: tc - 0.08, tl: tc + 0.08, y0: st.y0, y1: st.y1, v0: 0, kind: 'step'};
		}),
	].sort((x, y) => x.ts - y.ts);
	// шаг на снег вплотную к прыжку — короче, чтобы не наложился на прыжок
	moves.forEach((m, i) => {
		if (m.kind !== 'step') return;
		const tc = (m.ts + m.tl) / 2;
		if (i > 0) m.ts = Math.min(tc, Math.max(m.ts, moves[i - 1].tl));
		if (i + 1 < moves.length) m.tl = Math.max(tc, Math.min(m.tl, moves[i + 1].ts));
		if (m.tl - m.ts < 0.02) m.ts = m.tl - 0.02;
	});
	// дошёл — когда приземлился после последнего прыжка или шага
	tFin = Math.max(tFin, ...moves.map((m) => m.tl));
	// стоял не на верху блока (сгладили раньше) — съезжает на него за 0.25 с
	const dy0 = base.y - h0;
	const yAt = (tt: number) => {
		let y = h0;
		const fix = dy0 * Math.max(0, 1 - (tt - ta) / 0.25);
		for (const m of moves) {
			if (tt >= m.tl) {
				y = m.y1;
				continue;
			}
			if (tt <= m.ts) break;
			const tau = tt - m.ts;
			if (m.kind === 'step') {
				const k = tau / (m.tl - m.ts);
				return m.y0 + (m.y1 - m.y0) * k * k * (3 - 2 * k) + fix;
			}
			return m.y0 + m.v0 * tau - 0.5 * G3 * tau * tau + fix;
		}
		return y + fix;
	};
	const tEnd = knots[n - 1][0];
	climbLog.push({id: p.a.def.id, t0, late: tFin - tEnd, moves});
	for (let tt = ta + 1 / 30; tt < tFin - 1e-6; tt += 1 / 30) {
		const {q, f} = posAt(sAt(tt));
		path.push({t: tt, p: q.setY(yAt(tt)), f, e: 'lin'});
	}
	const endP = posAt(L).q.setY(yAt(tFin + 1));
	path.push({t: Math.max(tFin, ta + 0.02), p: endP.clone(), f: posAt(L).f, e: 'lin'});
	p.a.path = path;
	// ноги: шаги/бег, на ступеньке — нога на блок, на прыжках — толчок, поджатые ноги,
	// приземление; на остановках — стоит
	const a = o.arms;
	const withArms = (q: FPose): FPose => (a ? {...q, aRf: a.aRf, aRo: a.aRo, eR: a.eR, wpR: a.wpR, aLf: a.aLf, aLo: a.aLo, eL: a.eL, wpL: a.wpL} : q);
	const [A, B] = o.walk ? [WALK_A, WALK_B] : [RUN_A, RUN_B];
	const air = moves.filter((m) => m.kind !== 'step');
	const ups = moves.filter((m) => m.kind === 'step' && m.y1 - m.y0 > 0.2);
	const still: [number, number][] = [];
	for (let i = 1; i < nodes.length; i++)
		if (nodes[i].s - nodes[i - 1].s < 1e-6 && nodes[i].t - nodes[i - 1].t > 0.3 && !air.some((m) => Math.abs(m.tl - nodes[i].t) < 1e-6)) still.push([nodes[i - 1].t, nodes[i].t]);
	const keys: [number, FPose, 'lin' | 'io' | 'in' | 'out'][] = [];
	const per = o.per ?? (o.walk ? 0.32 : 0.19);
	let k = 0;
	for (let tt = t0 + 0.06; tt < tFin; tt += per, k++) {
		if (air.some((m) => tt > m.ts - 0.08 && tt < m.tl + 0.1)) continue;
		if (ups.some((m) => Math.abs(tt - (m.ts + m.tl) / 2) < per * 0.6)) continue;
		if (still.some(([w0, w1]) => tt > w0 + 0.1 && tt < w1 - 0.1)) continue;
		keys.push([tt, withArms(k % 2 ? B : A), 'lin']);
	}
	ups.forEach((m, i) => keys.push([(m.ts + m.tl) / 2 - 0.04, withArms(i % 2 ? UP_L : UP_R), 'io']));
	for (const [w0, w1] of still) keys.push([w0 + 0.2, o.end ?? p.guard, 'io'], [w1 - 0.05, o.end ?? p.guard, 'io']);
	for (const m of air)
		if (m.kind === 'hop') keys.push([m.ts - 0.05, withArms(PUSH), 'io'], [m.ts + 0.3 * (m.tl - m.ts), withArms(TUCK), 'out'], [m.tl, withArms(LAND), 'in']);
		else keys.push([m.ts + 0.02, withArms(OFF), 'io'], [m.tl, withArms(LAND), 'in']);
	keys.sort((x, y) => x[0] - y[0]);
	for (const [tt, q, e] of keys) p.key(tt, q, e);
	p.key(tFin + 0.2, o.end ?? p.guard, 'io');
	if (o.face !== undefined) path.push({t: tFin + 0.5, p: endP.clone(), f: o.face, e: 'io'});
	return tFin;
};

// по ровной площади (земля всюду 0) — бег как раньше; на холме — по блокам (climb3)
const flatPath = (p: Puppet, pts: [number, THREE.Vector3][], crater?: boolean) => {
	const last = p.a.path?.[p.a.path.length - 1];
	let from = (last ? last.p : p.a.pos).clone();
	if (groundY3(from.x, from.z, crater) !== 0) return false;
	for (const [, q] of pts) {
		const n = Math.max(1, Math.ceil(from.distanceTo(q) / 0.1));
		for (let i = 1; i <= n; i++) {
			const w = from.clone().lerp(q, i / n);
			if (groundY3(w.x, w.z, crater) !== 0) return false;
		}
		from = q;
	}
	return true;
};

// Бег по ломаной с высотой по рельефу: pts — [время, точка]. По ровному — отрезками
// по ~1.5 м, как раньше; на холме — по блокам, прыжками (climb3).
export const run3 = (p: Puppet, t0: number, pts0: [number, THREE.Vector3][], o: {arms?: FPose; per?: number; face?: number; end?: FPose; crater?: boolean} = {}) => {
	const pts = detour3(p, pts0, t0);
	if (!flatPath(p, pts, o.crater)) {
		climb3(p, t0, pts, o);
		return p;
	}
	const ground = (w: THREE.Vector3) => w.setY(groundY3(w.x, w.z, o.crater));
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const path: PathKey[] = p.a.path ?? [{t: 0, p: base.clone(), f: f0, e: 'lin'}];
	let from = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	ground(from);
	p.hold(t0);
	path.push({t: t0, p: base.clone(), f: f0, e: 'lin'});
	p.x = 0;
	p.z = 0;
	p.key(t0 + 0.02, {...p.last.p, x: 0, z: 0});
	path.push({t: t0 + 0.02, p: from.clone(), f: f0, e: 'lin'});
	let tPrev = t0 + 0.02;
	for (const [t, q] of pts) {
		const to = q.clone();
		const f = Math.atan2(to.x - from.x, to.z - from.z);
		const n = Math.max(1, Math.ceil(from.distanceTo(to) / 1.5));
		for (let i = 1; i <= n; i++) {
			const w = from.clone().lerp(to, i / n);
			ground(w);
			path.push({t: tPrev + ((t - tPrev) * i) / n, p: w, f: i === 1 && path.length < 4 ? f : f, e: 'lin'});
		}
		from = ground(to);
		tPrev = t;
	}
	p.a.path = path;
	const tEnd = pts[pts.length - 1][0];
	const a = o.arms;
	let k = 0;
	for (let t = t0 + 0.06; t < tEnd; t += o.per ?? 0.19, k++) {
		const leg = k % 2 ? RUN_B : RUN_A;
		p.key(t, a ? {...leg, aRf: a.aRf, aRo: a.aRo, eR: a.eR, wpR: a.wpR, aLf: a.aLf, aLo: a.aLo, eL: a.eL, wpL: a.wpL} : leg, 'lin');
	}
	p.key(tEnd + 0.2, o.end ?? p.guard, 'io');
	if (o.face !== undefined) path.push({t: tEnd + 0.5, p: from.clone(), f: o.face, e: 'io'});
	return p;
};

// ---------------------------------------------------------------- вид глазами
// Глаза — чуть впереди лица (голову в этих планах не рисуем). Камера сглажена,
// горизонт не заваливается: голова бегущего качается, но «глаз» её гасит.
export const eyeAt = (a: Actor, t: number) => v3(0, 4.3, 5.2).applyMatrix4(matsAt(a, t).head);
const fwdAt = (a: Actor, t: number) => v3(0, 0, 1).transformDirection(matsAt(a, t).head);
export const pov = (a: Actor, o: {fov?: number; pitch?: number; look?: (t: number) => THREE.Vector3 | null; mix?: number} = {}): Mk =>
	fn((s) => {
		const eye = smooth((x) => eyeAt(a, x), s, 0.07);
		const f = smooth((x) => fwdAt(a, x), s, 0.14);
		f.y = Math.max(-0.3, Math.min(0.3, f.y + (o.pitch ?? 0)));
		f.normalize();
		const tgt = o.look?.(s);
		const ahead = eye.clone().addScaledVector(f, 6);
		const look = tgt ? ahead.lerp(tgt.clone().sub(eye).normalize().multiplyScalar(6).add(eye), o.mix ?? 0.5) : ahead;
		return cam(eye, look, o.fov ?? 72);
	});

// Окна вида глазами (время сцены): накладка и фильтр только в них
export type PovWin = [number, number];
export const inWin = (wins: PovWin[], t: number) => wins.some(([a, b]) => t >= a && t < b);
export const povOverlay = (wins: PovWin[], plan: PovPlan): React.FC<OverlayProps> => {
	const Over: React.FC<OverlayProps> = ({t}) => (inWin(wins, t) ? <PovOverlay plan={plan} t={t} /> : null);
	return Over;
};
export const povFilterIn = (wins: PovWin[], plan: PovPlan) => (t: number) => (inWin(wins, t) ? povFilter(plan, t) : undefined);

// ---------------------------------------------------------------- светокамень в руке
// Блок светокамня (маленький, как предмет в руке) у кисти левой руки
const GLOW_GEO = new THREE.BoxGeometry(0.2, 0.2, 0.2);
export const handAt = (a: Actor, t: number, side: 'L' | 'R' = 'L') => v3(0, -10.5, 0.5).applyMatrix4(matsAt(a, t)[side === 'L' ? 'armL' : 'armR']);
export const Glowstone: React.FC<{pos: THREE.Vector3; t: number; k?: number}> = ({pos, t, k = 1}) => {
	const tx = p3tex();
	const mat = React.useMemo(() => new THREE.MeshBasicMaterial({map: tx?.['block/glowstone'] ?? null, color: tx ? '#ffffff' : '#ffd36a'}), [tx]);
	if (k <= 0.001) return null;
	return (
		<group position={pos}>
			<mesh geometry={GLOW_GEO} material={mat} rotation={[0.3, t * 0.4, 0.2]} scale={k} />
			<pointLight color="#ffcf6a" intensity={3.5 * k} distance={3.5} decay={1.6} />
		</group>
	);
};

// ---------------------------------------------------------------- камера за бегущим
// [вперёд, вбок, вверх] в осях его движения (направление сглажено); смотрит на голову
// или на точку впереди него (ahead — метров по ходу)
const dirAt = (a: Actor, t: number) => {
	const p0 = placeAt(a, t - 0.25).pos;
	const p1 = placeAt(a, t + 0.25).pos;
	const d = p1.sub(p0).setY(0);
	if (d.lengthSq() < 1e-4) {
		const f = placeAt(a, t).facing;
		return v3(Math.sin(f), 0, Math.cos(f));
	}
	return d.normalize();
};
export const follow3 = (a: Actor, from: [number, number, number], to: [number, number, number], fov = 45, o: {ahead?: number; lookY?: number; w?: number} = {}): Mk => {
	const raw = (s: number, k: number) => {
		const w = o.w ?? 0.35;
		const h = smooth((x) => headAt(a, x), s, w);
		const d = smooth((x) => dirAt(a, x), s, 0.5)
			.setY(0)
			.normalize();
		const n = v3(-d.z, 0, d.x);
		const e = k * k * (3 - 2 * k);
		const [fw, si, up] = from.map((x, i) => x + (to[i] - x) * e);
		const pos = h.clone().addScaledVector(d, fw).addScaledVector(n, si);
		pos.y = h.y + up;
		const look = h
			.clone()
			.addScaledVector(d, o.ahead ?? 0)
			.add(v3(0, o.lookY ?? 0, 0));
		return {pos, look};
	};
	// насколько поднять камеру, чтобы не задеть склон, подарок или забор под ней
	const need = (p: THREE.Vector3) => {
		let g = 0;
		for (const [dx, dz] of [
			[0, 0],
			[0.25, 0],
			[-0.25, 0],
			[0, 0.25],
			[0, -0.25],
		])
			g = Math.max(g, footY3(p.x + dx, p.z + dz), blockTop3(p.x + dx, p.z + dz, p.y + 0.5));
		return Math.max(0, g + 0.4 - p.y);
	};
	return fn((s, k) => {
		const {pos, look} = raw(s, k);
		// плавно: подъём заранее и спуск после (как оператор с краном)
		let lift = 0;
		for (let j = -4; j <= 4; j++) lift = Math.max(lift, need(j ? raw(s + j * 0.1, k).pos : pos) * (1 - Math.abs(j) / 5));
		pos.y += lift;
		return cam(pos, look, fov);
	});
};
