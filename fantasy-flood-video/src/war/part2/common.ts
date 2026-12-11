import * as THREE from 'three';
import {P, type FPose} from '../rig';
import type {Mood} from '../Battlefield';
import {MOVIE_LEN} from '../film/Movie';
import {Stage, v3, type Puppet} from '../film/kit';
import {SOUTH, WALK_A, WALK_B} from '../film/common';
import {placeAt, poseAt, type Actor, type PathKey} from '../stage';
import type {Ease} from '../anim';

// Вторая часть «Предатель»: всё в мире первой части — поле с ПК на постаменте,
// городок и бар. Поле — как после битвы: разлом закрыт, трещина выжжена,
// логотип HW собран, на экране ПК снова HW (время первой части — её конец).

export const END_T = MOVIE_LEN;

// после битвы: сияние бледное, разлома нет, трещина осталась
export const AFTER: Mood = {dawn: 0, rift: 0, red: 0, scar: 1, snow: 0.45, aurora: 0.45};
export const DAY = (o: Partial<Mood> = {}): Mood => ({...AFTER, dawn: 1, aurora: 0, ...o});
export const NIGHT2 = (o: Partial<Mood> = {}): Mood => ({...AFTER, ...o});

// Оружие павших в первой части воткнуто в снег по всему полю (бойцов не видно).
// skip — чьё оружие уже убрали. Возвращает актёров, которых надо прятать.
const STUCK: [string, number, number, number][] = [
	['zako', -9, 2, 0.4],
	['vasabi', -5, 11.5, 1.2],
	['new2', -4.2, -1.2, -0.6],
	['new3', 5.6, 0.4, 2.0],
	['new4', 9, 6, -1.4],
	['new1', 12, 14, 0.9],
	['bain', 4.4, -3.5, 2.6],
	['grin', 13, 24, -2.2],
	['plaid', -12, 20, 1.6],
	['leopard', 2, 17, -0.3],
	['chef', -7, 26, 2.9],
	['pioner', -3, 37, 0.7],
	['akvych', 0.5, -5.2, 3.0],
	['zombie', 7, 30, -1.0],
];
// коса Нефора у ступеней — память о нём
export const SCYTHE_AT = v3(-0.4, 0, -11.3);
export const memorial = (st: Stage, skip: string[] = []): Set<Actor> => {
	const out = new Set<Actor>();
	for (const [id, x, z, f] of STUCK) {
		if (skip.includes(id)) continue;
		const p = st.add(id, v3(x, 0, z), f);
		p.a.drop = {t: -10, stick: true};
		out.add(p.a);
	}
	if (!skip.includes('nefor')) {
		const s = st.add('nefor', SCYTHE_AT.clone(), SOUTH);
		s.a.drop = {t: -10, stick: true};
		out.add(s.a);
	}
	return out;
};

export const hideSet =
	(...sets: (Set<Actor> | Actor[])[]) =>
	(_id: string, _t: number, a: Actor) =>
		sets.some((s) => (s instanceof Set ? s.has(a) : s.includes(a)));

// на ступенях постамента (нижний ярус — высота 1)
export const STEP_Y = 1;
export const tmp = new THREE.Vector3();

// спокойно стоит с оружием в опущенной руке (не боевая стойка)
export const CALM: FPose = P({lRo: 0.05, lLo: 0.05, lean: 0.05, aRf: 0.18, aRo: 0.12, eR: 0.35, wpR: 1.15, aLf: 0.12, aLo: 0.12, eL: 0.3, wpL: 1.1});
// поставить спокойную позу с самого начала
export const calm = (...ps: {a: {keys: {p: FPose}[]}}[]) => ps.forEach((p) => (p.a.keys[0].p = CALM));

// Перенести бойца по пути в точку to (с высотой) с t0 до t1, позу задаёт вызывающий.
// Сдвиги позы обнуляются: дальше боец стоит в точке пути (как goTo, но без бега).
export const slide = (p: Puppet, t0: number, t1: number, to: THREE.Vector3, o: {face?: number; e?: Ease} = {}) => {
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const here = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	const path: PathKey[] = p.a.path ?? [{t: 0, p: base.clone(), f: f0, e: 'lin'}];
	p.hold(t0);
	path.push({t: t0, p: base.clone(), f: f0, e: 'lin'});
	p.x = 0;
	p.z = 0;
	p.key(t0 + 0.02, {...p.last.p, x: 0, z: 0});
	path.push({t: t0 + 0.02, p: here.clone(), f: f0, e: 'lin'});
	path.push({t: t1, p: to.clone(), f: o.face ?? f0, e: o.e ?? 'io'});
	p.a.path = path;
	return p;
};
// повернуться на месте к углу face
export const turn = (p: Puppet, t0: number, t1: number, face: number) => {
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const here = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	return slide(p, t0, t1, here, {face});
};

// Крадётся (присед, как шифт в Minecraft): короткие шаги, корпус наклонён
const SNEAK_A: FPose = P({lRf: 0.5, kR: 0.95, lLf: -0.1, kL: 0.8, lean: 0.5, hp: -0.35, aRf: 0.45, aRo: 0.15, eR: 0.9, wpR: 1.4, aLf: 0.35, aLo: 0.15, eL: 0.7, wpL: 1.3});
const SNEAK_B: FPose = {...SNEAK_A, lRf: -0.1, kR: 0.8, lLf: 0.5, kL: 0.95};
export const SNEAK = {...SNEAK_A, lRf: 0.2, lLf: 0.2, kR: 0.9, kL: 0.9};
export const sneak = (p: Puppet, t0: number, t1: number, to: THREE.Vector3, o: {face?: number} = {}) => {
	const dir = Math.atan2(to.x - (p.a.path?.at(-1)?.p ?? p.a.pos).x, to.z - (p.a.path?.at(-1)?.p ?? p.a.pos).z);
	slide(p, t0, t1, to, {face: dir, e: 'lin'});
	let i = 0;
	for (let t = t0 + 0.05; t < t1; t += 0.42, i++) p.key(t, i % 2 ? SNEAK_B : SNEAK_A, 'io');
	p.key(t1 + 0.15, SNEAK, 'io');
	if (o.face !== undefined) turn(p, t1 + 0.15, t1 + 0.6, o.face);
	return p;
};

// Идёт пешком по ломаной (с высотой — ступени): с t0 от того места, где стоит, через точки pts [время, точка]
export const walkPath = (p: Puppet, t0: number, pts: [number, THREE.Vector3][], o: {face?: number; arms?: FPose} = {}) => {
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const path: PathKey[] = p.a.path ?? [{t: 0, p: base.clone(), f: f0, e: 'lin'}];
	let from = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	p.hold(t0);
	path.push({t: t0, p: base.clone(), f: f0, e: 'lin'});
	p.x = 0;
	p.z = 0;
	p.key(t0 + 0.02, {...p.last.p, x: 0, z: 0});
	path.push({t: t0 + 0.02, p: from.clone(), f: f0, e: 'lin'});
	for (const [t, q] of pts) {
		path.push({t, p: q.clone(), f: Math.atan2(q.x - from.x, q.z - from.z), e: 'lin'});
		from = q;
	}
	p.a.path = path;
	const a = o.arms;
	const tEnd = pts[pts.length - 1][0];
	let k = 0;
	for (let t = t0 + 0.05; t < tEnd; t += 0.32, k++) {
		const leg = k % 2 ? WALK_B : WALK_A;
		p.key(t, a ? {...leg, aRf: a.aRf, aRo: a.aRo, eR: a.eR, wpR: a.wpR, aLf: a.aLf, aLo: a.aLo, eL: a.eL, wpL: a.wpL} : leg, 'lin');
	}
	p.key(tEnd + 0.2, a ?? p.guard, 'io');
	if (o.face !== undefined) turn(p, tEnd + 0.2, tEnd + 0.65, o.face);
	return p;
};

// Тела из предыдущей сцены: те же бойцы в той позе, в которой сцена их оставила
// (лежат, оружие рядом). ids — кого переносить.
export const bodiesFrom = (st: Stage, sc: {actors: Actor[]; len: number}, ids: string[]) => {
	const end = sc.len + 30;
	for (const a of sc.actors)
		if (ids.includes(a.def.id)) {
			const pl = placeAt(a, end);
			st.extra.push({...a, pos: pl.pos.clone(), facing: pl.facing, path: undefined, keys: [{t: 0, p: poseAt(a, end)}], hits: [], drop: {t: -10, stick: a.drop?.stick}, deadAt: -10, swaps: undefined});
		}
};
