import * as THREE from 'three';
import {ease, sample, sampleSmooth, type Ease, type Key} from './anim';
import {life} from './life';
import {POSE_KEYS, rigMatrices, rootMatrix, type FPose, type RigMats} from './rig';
import {WEAPONS, spinFor, type FighterDef, type WeaponId} from './roster';
import type {Burst, BurstKind} from './Sparks';
import type {Chute} from './moves';
import type {Sever} from './sever';
import {aliveK, gaze, jolt, type Jolt, type LookKey, type LookTarget} from './vivid';

// Актёр сцены: кто, где стоит, куда смотрит и его ключевые позы.
// По этим данным в любой момент можно получить матрицы всех частей тела и
// положение оружия — ими пользуются и отрисовка, и искры, и звук.
// drop — в момент t оружие выпадает из правой руки (stick — втыкается в снег)
// path — путь по полю (место и направление во времени), если боец ходит;
// swaps — смена оружия (подобрал чужое), until у drop — когда выпавшее оружие подняли;
// chute — когда раскрыт парашют (вылет из разлома).
export type PathKey = {t: number; p: THREE.Vector3; f: number; e?: Ease};
export type Swap = {t: number; right?: WeaponId | null; left?: WeaponId | null};
export type Actor = {
	def: FighterDef;
	pos: THREE.Vector3;
	facing: number;
	keys: Key[];
	hits?: number[];
	// to/up/spin — выбили из руки: летит высоко, крутясь, и падает в точку to (третья часть)
	drop?: {t: number; stick?: boolean; until?: number; to?: THREE.Vector3; up?: number; spin?: number};
	path?: PathKey[];
	swaps?: Swap[];
	chute?: Chute; // прилетел из разлома на парашюте
	blood?: {t: number; level: number}[]; // кровь на скине: с момента t уровень level (0..1)
	alive?: boolean; // «живой» герой: плавные переходы поз, дыхание, моргание (вторая часть)
	deadAt?: number; // когда погиб (дыхание замирает, глаза закрыты)
	wakeAt?: number; // когда ожил снова (Кислота возрождается): дыхание возвращается, глаза открываются
	// третья часть: куда смотрит (голова следит за целью), толчки от ударов, отрубленные части
	look?: LookKey[];
	jolts?: Jolt[];
	sever?: Sever[];
	// третья часть: корпус доворачивается к цели (к противнику) — бойцы всегда лицом друг к другу
	track?: LookKey[];
	// третья часть: позы мягко сглажены по времени (без рывков)
	soft?: boolean;
};

const wrapA = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));

// Сглаживание позы по времени: средневзвешенное соседних мгновений (±0.07 с,
// по Гауссу, симметрично — движение не запаздывает), убирает рывки на стыках ключей
const SOFT: [number, number][] = [
	[-0.07, 0.08],
	[-0.035, 0.24],
	[0, 0.36],
	[0.035, 0.24],
	[0.07, 0.08],
];
const softPose = (keys: Key[], t: number): FPose => {
	const c = sampleSmooth(keys, t);
	const o = {} as FPose;
	for (const k of POSE_KEYS) o[k] = 0;
	for (const [dt, w] of SOFT) {
		const p = dt === 0 ? c : sampleSmooth(keys, t + dt);
		for (const k of POSE_KEYS) o[k] += w * (k === 'yaw' ? c.yaw + wrapA(p.yaw - c.yaw) : p[k]);
	}
	return o;
};
const rawPose = (a: Actor, t: number): FPose => (!a.alive ? sample(a.keys, t) : a.soft ? softPose(a.keys, t) : sampleSmooth(a.keys, t));

// где на самом деле стоит корень бойца (с шагами и отскоками из поз)
export const rootAt = (a: Actor, t: number): THREE.Vector3 => {
	const pl = placeAt(a, t);
	const p = rawPose(a, t);
	const c = Math.cos(pl.facing + p.yaw);
	const s = Math.sin(pl.facing + p.yaw);
	return new THREE.Vector3(pl.pos.x + p.x * c + p.z * s, pl.pos.y, pl.pos.z - p.x * s + p.z * c);
};

// Доворот корпуса к цели: насколько повернуть тело (сверх facing + yaw позы).
// Направление берётся с небольшим запаздыванием (как человек поворачивается за
// движущимся противником), смена цели — плавно за BODY_TURN.
const BODY_TURN = 0.45;
const LAG: [number, number][] = [
	[0, 0.4],
	[0.08, 0.3],
	[0.16, 0.2],
	[0.24, 0.1],
];
const towards = (a: Actor, at: LookTarget, t: number): number => {
	let sum = 0;
	for (const [lag, w] of LAG) {
		const tt = t - lag;
		const me = rootAt(a, tt);
		const tp = at instanceof THREE.Vector3 ? at : at(tt);
		const dx = tp.x - me.x;
		const dz = tp.z - me.z;
		if (dx * dx + dz * dz < 0.04) continue;
		const p = rawPose(a, tt);
		sum += w * wrapA(Math.atan2(dx, dz) - placeAt(a, tt).facing - p.yaw);
	}
	return sum;
};
const trackDelta = (a: Actor, t: number): number => {
	const keys = a.track!;
	// мёртвый больше не поворачивается: доворот замирает в момент смерти
	const tt = a.deadAt !== undefined && t > a.deadAt && (a.wakeAt === undefined || t < a.wakeAt) ? a.deadAt : t;
	let i = -1;
	for (let k = 0; k < keys.length && keys[k].t <= tt; k++) i = k;
	if (i < 0) return 0;
	const d = (k: number) => (keys[k].at ? towards(a, keys[k].at!, tt) : 0);
	const cur = d(i);
	const prev = i > 0 ? d(i - 1) : 0;
	const k = ease('io', Math.min(1, (tt - keys[i].t) / BODY_TURN));
	return prev + wrapA(cur - prev) * k;
};
// повернуть тело на d, не сдвигая его с места (шаги позы поворачиваются обратно)
const turnBody = (p: FPose, d: number): FPose => {
	if (Math.abs(d) < 1e-5) return p;
	const c = Math.cos(d);
	const s = Math.sin(d);
	return {...p, yaw: p.yaw + d, x: p.x * c - p.z * s, z: p.x * s + p.z * c};
};

export const poseAt = (a: Actor, t: number): FPose => {
	if (!a.alive) return sample(a.keys, t);
	let p = rawPose(a, t);
	if (a.track?.length) p = turnBody(p, trackDelta(a, t));
	if (a.look || a.jolts) {
		const pl = placeAt(a, t);
		// глаза — оттуда, где боец стоит на самом деле
		if (a.look) p = gaze(p, a.look, t, a.track ? {pos: rootAt(a, t), facing: pl.facing} : pl, aliveK(t, a.deadAt, a.wakeAt));
		if (a.jolts) p = jolt(p, a.jolts, t, pl.facing);
	}
	return life(p, a.def.id, t, a.deadAt, a.wakeAt);
};

// где стоит и куда смотрит боец в момент t
export const placeAt = (a: Actor, t: number): {pos: THREE.Vector3; facing: number} => {
	const ps = a.path;
	if (!ps || ps.length === 0) return {pos: a.pos, facing: a.facing};
	if (t <= ps[0].t) return {pos: ps[0].p, facing: ps[0].f};
	for (let i = 1; i < ps.length; i++) {
		const b = ps[i];
		if (t <= b.t) {
			const pa = ps[i - 1];
			const k = ease(b.e ?? 'io', (t - pa.t) / Math.max(1e-6, b.t - pa.t));
			return {pos: pa.p.clone().lerp(b.p, k), facing: pa.f + wrapA(b.f - pa.f) * k};
		}
	}
	const l = ps[ps.length - 1];
	return {pos: l.p, facing: l.f};
};

// оружие в руках в момент t (с учётом подобранного)
export const rightAt = (a: Actor, t: number): WeaponId | undefined => {
	let w: WeaponId | null | undefined = a.def.right;
	for (const s of a.swaps ?? []) if (t >= s.t && s.right !== undefined) w = s.right;
	return w ?? undefined;
};
export const leftAt = (a: Actor, t: number): WeaponId | undefined => {
	let w: WeaponId | null | undefined = a.def.left;
	for (const s of a.swaps ?? []) if (t >= s.t && s.left !== undefined) w = s.left;
	return w ?? undefined;
};

export const matsAt = (a: Actor, t: number): RigMats => {
	const p = poseAt(a, t);
	const pl = placeAt(a, t);
	return rigMatrices(rootMatrix(pl.pos, pl.facing, p, a.def.scale ?? 1), p, a.def.slim ? 3 : 4);
};

// Длина оружия в пикселях скина (у моделей из кубиков — своя)
const reachOf = (id: WeaponId | undefined, tip: number | undefined) => {
	if (tip !== undefined) return tip;
	if (!id) return 10;
	const w = WEAPONS[id];
	return w.reach ?? w.length * (1 - w.grip);
};

// Отрезок оружия в правой руке: от кулака до острия (мировые координаты)
export const weaponSeg = (a: Actor, t: number, tip?: number) => {
	const m = matsAt(a, t).handR;
	return [new THREE.Vector3(0, 0, 0).applyMatrix4(m), new THREE.Vector3(0, reachOf(rightAt(a, t), tip), 0).applyMatrix4(m)] as const;
};

// Точка на оружии: along — доля от кулака к острию
export const weaponPoint = (a: Actor, t: number, along = 0.75, tip?: number) => {
	const [h, e] = weaponSeg(a, t, tip);
	return h.lerp(e, along);
};

// Центр головы (глаза чуть впереди)
export const headAt = (a: Actor, t: number) => new THREE.Vector3(0, 4, 0).applyMatrix4(matsAt(a, t).head);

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
// какое оружие выпало
export const droppedId = (a: Actor) => (a.drop ? rightAt(a, a.drop.t - 0.01) : undefined);

export const droppedAt = (a: Actor, t: number): THREE.Matrix4 | null => {
	if (!a.drop || t < a.drop.t || (a.drop.until !== undefined && t >= a.drop.until)) return null;
	const td = a.drop.t;
	const held = rightAt(a, td - 0.01);
	if (!held) return null;
	const w = WEAPONS[held];
	const spin = new THREE.Matrix4().makeRotationY(spinFor(w));
	const m0 = matsAt(a, td).handR.clone().multiply(spin);
	const p0 = new THREE.Vector3().setFromMatrixPosition(m0);
	const pPrev = new THREE.Vector3().setFromMatrixPosition(matsAt(a, td - 0.04).handR);
	const s = new THREE.Vector3();
	const q0 = new THREE.Quaternion();
	m0.decompose(new THREE.Vector3(), q0, s);
	const stick = Boolean(a.drop.stick);
	// воткнутое оружие стоит рукоятью вверх: кулак на этой высоте
	const stuckY = stick ? (w.reach ?? w.length * (1 - w.grip)) * s.x * 0.62 : GROUND;
	const h = Math.max(0, p0.y - stuckY);
	const to = a.drop.to;
	const up = a.drop.up ?? 4;
	// первое касание снега; выбитое — ровно в точку to
	const tl = to ? (up + Math.sqrt(up * up + 2 * GRAV * h)) / GRAV : 0;
	const v0 = to
		? new THREE.Vector3((to.x - p0.x) / tl, up, (to.z - p0.z) / tl)
		: p0
				.clone()
				.sub(pPrev)
				.multiplyScalar(0.4 / 0.04)
				.add(new THREE.Vector3(0, 1.1, 0));
	const tLand = to ? tl : (v0.y + Math.sqrt(v0.y * v0.y + 2 * GRAV * h)) / GRAV;
	const rate = a.drop.spin ?? 7.5;
	const fly = (dt: number) => {
		const p = p0.clone().addScaledVector(v0, dt);
		p.y -= 0.5 * GRAV * dt * dt;
		return p;
	};
	const tumble = (dt: number) => q0.clone().multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), rate * dt));
	const qLand = tumble(tLand);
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
	if (age <= tLand) {
		// полёт; воткнуться оружие успевает развернуться остриём вниз
		const q = tumble(age);
		if (stick) q.slerp(rest, smooth((age - (tLand - 0.25)) / 0.25));
		return new THREE.Matrix4().compose(fly(age), q, s);
	}
	const land = fly(tLand);
	if (stick) return new THREE.Matrix4().compose(land.setY(stuckY), rest, s);
	// отскок: чуть вверх и вперёд, кувырок гаснет, предмет ложится
	const vy = Math.max(0.7, 0.22 * Math.abs(v0.y - GRAV * tLand));
	const tb = (2 * vy) / GRAV;
	const b = Math.min(age - tLand, tb);
	const pos = land.clone().add(new THREE.Vector3(v0.x * 0.35 * b, vy * b - 0.5 * GRAV * b * b, v0.z * 0.35 * b));
	pos.y = Math.max(GROUND, pos.y);
	const q = qLand.clone().slerp(rest, smooth(b / tb));
	return new THREE.Matrix4().compose(pos, q, s);
};
