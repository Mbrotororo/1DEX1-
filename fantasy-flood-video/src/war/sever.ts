import * as THREE from 'three';
import {matsAt, rightAt, leftAt, type Actor} from './stage';
import type {RigMats} from './rig';
import type {WeaponId} from './roster';

// Отрубленные голова и руки (третья часть). В момент удара часть тела
// отделяется и дальше живёт своей жизнью: летит с той скоростью, с какой
// двигалась, плюс толчок от удара, кувыркается, бьётся углами о снег,
// подпрыгивает, катится и ложится на грань. Это честный расчёт твёрдого
// кубика (импульсы в точках касания, трение), шаг 1/240 с; от начала до
// нужного кадра — поэтому любой кадр рендерится одинаково.

export type SeverPart = 'head' | 'armR' | 'armL';
// push — толчок от удара (м/с, мировые оси), spin — закрутка (рад/с, мировые оси)
export type Sever = {t: number; part: SeverPart; push?: THREE.Vector3; spin?: THREE.Vector3};

const DT = 1 / 240;
const GRAV = 15;
const BOUNCE = 0.32;
const MU = 0.55;
const GROUND = 0.005;
const MAX_T = 30;

// коробка части в пикселях скина (в осях части), чуть шире — с вторым слоем скина
const boxOf = (part: SeverPart, slim: boolean): [THREE.Vector3, THREE.Vector3] => {
	if (part === 'head') return [new THREE.Vector3(-4.4, -0.3, -4.4), new THREE.Vector3(4.4, 8.4, 4.4)];
	const w = (slim ? 3 : 4) / 2 + 0.4;
	return [new THREE.Vector3(-w, -10.4, -2.4), new THREE.Vector3(w, 2.2, 2.4)];
};

type State = {x: THREE.Vector3; q: THREE.Quaternion};
type Track = {
	s: number; // масштаб (блоков в пикселе)
	c: THREE.Vector3; // центр масс в осях части (пиксели)
	states: State[]; // по шагам DT от момента отсечения; после того как улеглась — последний
	hand?: THREE.Matrix4; // кисть относительно руки (оружие едет вместе с рукой)
	bend: number; // сгиб локтя в момент удара
	item?: WeaponId; // что было в руке
};

const tracks = new WeakMap<Sever, Track>();

const simulate = (a: Actor, sv: Sever): Track => {
	const t0 = sv.t;
	const m0 = matsAt(a, t0);
	const mp = matsAt(a, t0 - 0.03);
	const M0 = m0[sv.part];
	const pos0 = new THREE.Vector3();
	const q0 = new THREE.Quaternion();
	const sc = new THREE.Vector3();
	M0.decompose(pos0, q0, sc);
	const s = sc.x;
	const [lo, hi] = boxOf(sv.part, Boolean(a.def.slim));
	const c = lo.clone().add(hi).multiplyScalar(0.5);
	const half = hi
		.clone()
		.sub(lo)
		.multiplyScalar(0.5 * s);
	// углы коробки относительно центра масс (мировой масштаб, оси части)
	const corners: THREE.Vector3[] = [];
	for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) corners.push(new THREE.Vector3(sx * half.x, sy * half.y, sz * half.z));
	// момент инерции коробки (масса 1)
	const W = half.x * 2;
	const H = half.y * 2;
	const D = half.z * 2;
	const Ib = new THREE.Vector3((H * H + D * D) / 12, (W * W + D * D) / 12, (W * W + H * H) / 12);
	const IbInv = new THREE.Vector3(1 / Ib.x, 1 / Ib.y, 1 / Ib.z);

	const x = c.clone().applyMatrix4(M0);
	const xPrev = c.clone().applyMatrix4(mp[sv.part]);
	const v = x.clone().sub(xPrev).divideScalar(0.03);
	if (v.length() > 6) v.setLength(6);
	v.add(sv.push ?? new THREE.Vector3(0, 2.5, 0));
	const w = sv.spin?.clone() ?? new THREE.Vector3(4, 1.5, 2.5);
	const q = q0.clone();

	const R = new THREE.Matrix3();
	const Rt = new THREE.Matrix3();
	const tmp = new THREE.Vector3();
	// I⁻¹ мира · u
	const iInv = (u: THREE.Vector3, out: THREE.Vector3) => {
		out.copy(u).applyMatrix3(Rt);
		out.set(out.x * IbInv.x, out.y * IbInv.y, out.z * IbInv.z);
		return out.applyMatrix3(R);
	};
	const r = new THREE.Vector3();
	const vel = new THREE.Vector3();
	const rxn = new THREE.Vector3();
	const n = new THREE.Vector3(0, 1, 0);
	const states: State[] = [{x: x.clone(), q: q.clone()}];
	let still = 0;
	const steps = Math.round(MAX_T / DT);
	for (let i = 0; i < steps; i++) {
		v.y -= GRAV * DT;
		x.addScaledVector(v, DT);
		// поворот: dq = ½·(0, w)·q
		const dq = new THREE.Quaternion(w.x, w.y, w.z, 0).multiply(q);
		q.set(q.x + 0.5 * dq.x * DT, q.y + 0.5 * dq.y * DT, q.z + 0.5 * dq.z * DT, q.w + 0.5 * dq.w * DT).normalize();
		R.setFromMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(q));
		Rt.copy(R).transpose();
		// касания со снегом: углы ниже земли
		let deepest = 0;
		const touching: THREE.Vector3[] = [];
		for (const cn of corners) {
			const wc = cn.clone().applyMatrix3(R);
			const y = x.y + wc.y;
			if (y < GROUND + 0.002) touching.push(wc);
			deepest = Math.min(deepest, y - GROUND);
		}
		if (deepest < 0) x.y -= deepest;
		for (let it = 0; it < 3; it++)
			for (const rc of touching) {
				r.copy(rc);
				vel.copy(w).cross(r).add(v);
				const vn = vel.dot(n);
				if (vn >= 0) continue;
				rxn.copy(r).cross(n);
				const kn = 1 + iInv(rxn, tmp).cross(r).dot(n);
				const e = vn < -1.2 ? BOUNCE : 0;
				const j = (-(1 + e) * vn) / kn;
				v.addScaledVector(n, j);
				w.add(iInv(rxn.multiplyScalar(j), tmp));
				// трение вдоль снега
				vel.copy(w).cross(r).add(v);
				const vt = vel.clone().addScaledVector(n, -vel.dot(n));
				const sp = vt.length();
				if (sp > 1e-5) {
					const tdir = vt.divideScalar(sp);
					const rxt = r.clone().cross(tdir);
					const kt = 1 + iInv(rxt, tmp).cross(r).dot(tdir);
					const jt = Math.min(sp / kt, MU * j);
					v.addScaledVector(tdir, -jt);
					w.add(iInv(rxt.multiplyScalar(-jt), tmp));
				}
			}
		if (touching.length) {
			w.multiplyScalar(0.992);
			if (touching.length >= 4) w.multiplyScalar(0.96);
		}
		states.push({x: x.clone(), q: q.clone()});
		// улеглась: дальше лежит неподвижно
		if (touching.length >= 4 && v.length() < 0.06 && w.length() < 0.25) {
			if (++still > 30) break;
		} else still = 0;
	}

	const tr: Track = {s, c, states, bend: 0};
	if (sv.part !== 'head') {
		const R0 = sv.part === 'armR';
		tr.hand = M0.clone()
			.invert()
			.multiply(R0 ? m0.handR : m0.handL);
		tr.bend = R0 ? m0.bend.armR : m0.bend.armL;
		const held = R0 ? (a.drop && a.drop.t <= t0 ? undefined : rightAt(a, t0 - 0.01)) : leftAt(a, t0 - 0.01);
		tr.item = held;
	}
	return tr;
};

const trackOf = (a: Actor, sv: Sever) => {
	let tr = tracks.get(sv);
	if (!tr) {
		tr = simulate(a, sv);
		tracks.set(sv, tr);
	}
	return tr;
};

// мировая матрица отрубленной части в момент t (null — ещё на месте)
export const looseAt = (a: Actor, sv: Sever, t: number): THREE.Matrix4 | null => {
	if (t < sv.t) return null;
	const tr = trackOf(a, sv);
	const f = (t - sv.t) / DT;
	const i = Math.min(tr.states.length - 1, Math.floor(f));
	const j = Math.min(tr.states.length - 1, i + 1);
	const k = f - i;
	const x = tr.states[i].x.clone().lerp(tr.states[j].x, k);
	const q = tr.states[i].q.clone().slerp(tr.states[j].q, k);
	const off = tr.c.clone().multiplyScalar(tr.s).applyQuaternion(q);
	return new THREE.Matrix4().compose(x.sub(off), q, new THREE.Vector3(tr.s, tr.s, tr.s));
};

// что отрублено у бойца к моменту t
export const severedAt = (a: Actor, t: number) => (a.sever ?? []).filter((s) => t >= s.t);
export const isOff = (a: Actor, t: number, part: SeverPart) => (a.sever ?? []).some((s) => s.part === part && t >= s.t);

// матрицы для второго «бойца», у которого есть только отрубленная часть
// не нулевой масштаб: см. HIDDEN в Gore.tsx
const NONE = new THREE.Matrix4().compose(new THREE.Vector3(0, -60, 0), new THREE.Quaternion(), new THREE.Vector3(1e-4, 1e-4, 1e-4));
export const looseMats = (a: Actor, sv: Sever, t: number): {mats: RigMats; item?: WeaponId} | null => {
	const m = looseAt(a, sv, t);
	if (!m) return null;
	const tr = trackOf(a, sv);
	const hand = tr.hand ? m.clone().multiply(tr.hand) : NONE;
	const mats: RigMats = {
		legR: NONE,
		legL: NONE,
		body: NONE,
		head: sv.part === 'head' ? m : NONE,
		armR: sv.part === 'armR' ? m : NONE,
		armL: sv.part === 'armL' ? m : NONE,
		handR: sv.part === 'armR' ? hand : NONE,
		handL: sv.part === 'armL' ? hand : NONE,
		footR: new THREE.Vector3(),
		footL: new THREE.Vector3(),
		bend: {armR: sv.part === 'armR' ? tr.bend : 0, armL: sv.part === 'armL' ? tr.bend : 0, legR: 0, legL: 0},
	};
	return {mats, item: tr.item};
};

// точка среза: на теле (шея / плечо) и на отрубленной части — для струй крови
export const stumpOnBody = (a: Actor, part: SeverPart, t: number) => {
	const m = matsAt(a, t).body;
	const p = part === 'head' ? new THREE.Vector3(0, 12, 0) : new THREE.Vector3(part === 'armR' ? -4.3 : 4.3, 10.5, 0);
	const d = part === 'head' ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(part === 'armR' ? -1 : 1, 0.6, 0);
	return {pos: p.applyMatrix4(m), dir: d.transformDirection(m)};
};
export const stumpOnPart = (a: Actor, sv: Sever, t: number) => {
	const m = looseAt(a, sv, t);
	if (!m) return null;
	const p = sv.part === 'head' ? new THREE.Vector3(0, -0.2, 0) : new THREE.Vector3(0, 2.2, 0);
	const d = sv.part === 'head' ? new THREE.Vector3(0, -1, 0) : new THREE.Vector3(0, 1, 0);
	return {pos: p.applyMatrix4(m), dir: d.transformDirection(m)};
};
