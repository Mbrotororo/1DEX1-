import * as THREE from 'three';
import {sample, type Key} from './anim';
import {rigMatrices, rootMatrix, type FPose, type RigMats} from './rig';
import {WEAPONS, spinFor, type FighterDef} from './roster';
import type {Burst, BurstKind} from './Sparks';

// Актёр сцены: кто, где стоит, куда смотрит и его ключевые позы.
// По этим данным в любой момент можно получить матрицы всех частей тела и
// положение оружия — ими пользуются и отрисовка, и искры, и звук.
// drop — в момент t оружие выпадает из правой руки (stick — втыкается в снег)
export type Actor = {def: FighterDef; pos: THREE.Vector3; facing: number; keys: Key[]; hits?: number[]; drop?: {t: number; stick?: boolean}};

export const poseAt = (a: Actor, t: number): FPose => sample(a.keys, t);

export const matsAt = (a: Actor, t: number): RigMats => {
	const p = poseAt(a, t);
	return rigMatrices(rootMatrix(a.pos, a.facing, p, a.def.scale ?? 1), p, a.def.slim ? 3 : 4);
};

// Длина оружия в пикселях скина (у моделей из кубиков — своя)
const reach = (a: Actor, tip: number | undefined) => {
	const w = WEAPONS[a.def.right!];
	return tip ?? w.reach ?? w.length * (1 - w.grip);
};

// Отрезок оружия в правой руке: от кулака до острия (мировые координаты)
export const weaponSeg = (a: Actor, t: number, tip?: number) => {
	const m = matsAt(a, t).handR;
	return [new THREE.Vector3(0, 0, 0).applyMatrix4(m), new THREE.Vector3(0, reach(a, tip), 0).applyMatrix4(m)] as const;
};

// Точка на оружии: along — доля от кулака к острию
export const weaponPoint = (a: Actor, t: number, along = 0.75, tip?: number) => {
	const [h, e] = weaponSeg(a, t, tip);
	return h.lerp(e, along);
};

// Центр груди
export const chestAt = (a: Actor, t: number) => new THREE.Vector3(0, 6, 0).applyMatrix4(matsAt(a, t).body);

// Ближайшие точки двух отрезков (где клинки встретились)
export const closest = (p1: THREE.Vector3, q1: THREE.Vector3, p2: THREE.Vector3, q2: THREE.Vector3) => {
	const d1 = q1.clone().sub(p1);
	const d2 = q2.clone().sub(p2);
	const r = p1.clone().sub(p2);
	const a = d1.dot(d1);
	const e = d2.dot(d2);
	const f = d2.dot(r);
	const c = d1.dot(r);
	const b = d1.dot(d2);
	const den = a * e - b * b;
	let s = den > 1e-9 ? THREE.MathUtils.clamp((b * f - c * e) / den, 0, 1) : 0;
	let u = (b * s + f) / e;
	if (u < 0) {
		u = 0;
		s = THREE.MathUtils.clamp(-c / a, 0, 1);
	} else if (u > 1) {
		u = 1;
		s = THREE.MathUtils.clamp((b - c) / a, 0, 1);
	}
	const A = p1.clone().addScaledVector(d1, s);
	const B = p2.clone().addScaledVector(d2, u);
	return {a: A, b: B, mid: A.clone().lerp(B, 0.5), dist: A.distanceTo(B)};
};

let seed = 1;
const nextSeed = () => (seed = (seed * 48271) % 2147483647);

// Столкновение оружия двух актёров: искры там, где клинки ближе всего
export const clashBurst = (a: Actor, b: Actor, t: number, power = 1, tipA?: number, tipB?: number): Burst[] => {
	const [ha, ea] = weaponSeg(a, t, tipA);
	const [hb, eb] = weaponSeg(b, t, tipB);
	const c = closest(ha, ea, hb, eb);
	const out: Burst[] = [{t, pos: c.mid, dir: new THREE.Vector3(0, 1, 0), kind: 'clash', power, seed: nextSeed()}];
	if (a.def.enchant || b.def.enchant) out.push({t, pos: c.mid.clone(), dir: new THREE.Vector3(0, 1, 0), kind: 'magic', power: 0.8, seed: nextSeed()});
	return out;
};

// Попадание оружием по броне (или в щит): искры летят от тела наружу
export const hitBurst = (att: Actor, vic: Actor, t: number, kind: BurstKind = 'armor', along = 0.8, tip?: number, power = 1): Burst[] => {
	const p = weaponPoint(att, t, along, tip);
	const dir = p
		.clone()
		.sub(chestAt(vic, t))
		.setY(0)
		.normalize()
		.add(new THREE.Vector3(0, 0.7, 0))
		.normalize();
	const out: Burst[] = [{t, pos: p, dir, kind, power, seed: nextSeed()}];
	if (att.def.enchant) out.push({t, pos: p.clone(), dir, kind: 'magic', power: 1, seed: nextSeed()});
	return out;
};

// Точка на лицевой стороне щита в левой руке
export const shieldFace = (a: Actor, t: number) => new THREE.Vector3(0, 0, 5).applyMatrix4(matsAt(a, t).handL);

// Красная вспышка урона по списку попаданий
export const hurtAt = (a: Actor, t: number) => {
	let h = 0;
	for (const th of a.hits ?? []) if (t >= th) h = Math.max(h, 1 - (t - th) / 0.35);
	return Math.max(0, h);
};

// ------------------------------------------------------------------ выпавшее оружие
// При смерти из руки выпадает только оружие (броня и вещи остаются на теле).
// Оружие летит по дуге, кувыркаясь, ударяется о снег, чуть подпрыгивает и
// ложится плашмя — или втыкается остриём в снег (stick). Возвращает мировую
// матрицу предмета (с разворотом spinFor).
const GRAV = 14;
const GROUND = 0.06;
const smooth = (k: number) => {
	const x = Math.min(1, Math.max(0, k));
	return x * x * (3 - 2 * x);
};
export const droppedAt = (a: Actor, t: number): THREE.Matrix4 | null => {
	if (!a.drop || !a.def.right || t < a.drop.t) return null;
	const td = a.drop.t;
	const w = WEAPONS[a.def.right];
	const spin = new THREE.Matrix4().makeRotationY(spinFor(w));
	const m0 = matsAt(a, td).handR.clone().multiply(spin);
	const p0 = new THREE.Vector3().setFromMatrixPosition(m0);
	const pPrev = new THREE.Vector3().setFromMatrixPosition(matsAt(a, td - 0.04).handR);
	const v0 = p0
		.clone()
		.sub(pPrev)
		.multiplyScalar(0.4 / 0.04)
		.add(new THREE.Vector3(0, 1.1, 0));
	const s = new THREE.Vector3();
	const q0 = new THREE.Quaternion();
	m0.decompose(new THREE.Vector3(), q0, s);
	const stick = Boolean(a.drop.stick);
	// воткнутое оружие стоит рукоятью вверх: кулак на этой высоте
	const stuckY = stick ? (w.reach ?? w.length * (1 - w.grip)) * s.x * 0.62 : GROUND;
	// первое касание снега
	const h = Math.max(0, p0.y - stuckY);
	const tl = (v0.y + Math.sqrt(v0.y * v0.y + 2 * GRAV * h)) / GRAV;
	const fly = (dt: number) => {
		const p = p0.clone().addScaledVector(v0, dt);
		p.y -= 0.5 * GRAV * dt * dt;
		return p;
	};
	const tumble = (dt: number) => q0.clone().multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), 7.5 * dt));
	const qLand = tumble(tl);
	// поза покоя: клинок вдоль земли по направлению падения, плоскостью вверх
	const yAxis = new THREE.Vector3(0, 1, 0).applyQuaternion(qLand).setY(0);
	if (yAxis.lengthSq() < 1e-4) yAxis.copy(v0).setY(0);
	if (yAxis.lengthSq() < 1e-4) yAxis.set(1, 0, 0);
	yAxis.normalize();
	let rest: THREE.Quaternion;
	if (stick) {
		// остриё (ось +Y предмета) уходит в снег с наклоном, рукоять торчит вверх
		const down = new THREE.Vector3(0, -1, 0).addScaledVector(yAxis, 0.35).normalize();
		const side = new THREE.Vector3().crossVectors(down, new THREE.Vector3(0, 0, 1)).normalize();
		const zAx = new THREE.Vector3().crossVectors(side, down).normalize();
		rest = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(side, down, zAx));
	} else {
		const up = new THREE.Vector3(0, 1, 0);
		const xAx = new THREE.Vector3().crossVectors(yAxis, up).normalize();
		rest = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(xAx, yAxis, up));
	}
	const age = t - td;
	if (age <= tl) {
		// полёт; воткнуться оружие успевает развернуться остриём вниз
		const q = tumble(age);
		if (stick) q.slerp(rest, smooth((age - (tl - 0.25)) / 0.25));
		return new THREE.Matrix4().compose(fly(age), q, s);
	}
	const land = fly(tl);
	if (stick) return new THREE.Matrix4().compose(land.setY(stuckY), rest, s);
	// отскок: чуть вверх и вперёд, кувырок гаснет, предмет ложится
	const vy = Math.max(0.7, 0.22 * Math.abs(v0.y - GRAV * tl));
	const tb = (2 * vy) / GRAV;
	const b = Math.min(age - tl, tb);
	const pos = land.clone().add(new THREE.Vector3(v0.x * 0.35 * b, vy * b - 0.5 * GRAV * b * b, v0.z * 0.35 * b));
	pos.y = Math.max(GROUND, pos.y);
	const q = qLand.clone().slerp(rest, smooth(b / tb));
	return new THREE.Matrix4().compose(pos, q, s);
};
