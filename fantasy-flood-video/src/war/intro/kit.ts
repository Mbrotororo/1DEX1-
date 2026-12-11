import * as THREE from 'three';
import {FALL_BACK} from '../anim';
import {K, P, type FPose} from '../rig';
import type {PathKey} from '../stage';
import type {Puppet} from '../film/kit';
import {horseAt, saddleAt, type Mount} from './horse';

// Позы и приёмы начала фильма: сидит на стуле, спит, сидит в кровати, говорит
// по телефону, ест, верхом на коне; реплики для озвучки (места под голос).

// сидит на стуле (сиденье на высоте 0.46): бёдра вперёд, голени вниз
export const SIT = P({air: 1, y: 0.46 + 2 * K - 12 * K, lRf: 1.45, kR: 1.3, lLf: 1.45, kL: 1.3, lRo: 0.08, lLo: 0.08, lean: 0.05, aRf: 0.35, aRo: 0.12, eR: 0.55, aLf: 0.35, aLo: 0.12, eL: 0.55});
// просто стоит, руки вниз (не боевая стойка)
export const STAND = P({lRo: 0.04, lLo: 0.04, lean: 0.04, aRf: 0.08, aRo: 0.1, eR: 0.18, aLf: 0.08, aLo: 0.1, eL: 0.18});
// руки на клавиатуре / на столе
export const SIT_DESK = {...SIT, lean: 0.12, aRf: 0.95, aRo: 0.12, eR: 0.45, aLf: 0.95, aLo: 0.12, eL: 0.45, wpR: 1.2, wpL: 1.2};
// спит на спине на кровати (матрас на высоте 0.62), голова к стене
export const SLEEP = {
	...FALL_BACK,
	y: -12 * K + 0.62,
	z: 0,
	hp: 0.05,
	hy: 0.35,
	aRf: 0.1,
	aRo: 0.18,
	eR: 0.15,
	aLf: 0.12,
	aLo: 0.2,
	eL: 0.2,
	lRf: 0.05,
	kR: 0.1,
	lLf: 0.02,
	kL: 0.08,
	lRo: 0.06,
	lLo: 0.06,
};
// сидит в кровати: ноги вдоль кровати
export const BED_SIT = P({air: 1, y: 0.62 + 2 * K - 12 * K, lRf: 1.5, kR: 0.15, lLf: 1.5, kL: 0.1, lRo: 0.06, lLo: 0.06, lean: 0.1, aRf: 0.3, aRo: 0.15, eR: 0.4, aLf: 0.3, aLo: 0.15, eL: 0.4});
// правая рука с телефоном у уха
export const EAR = {aRf: 0.75, aRo: 0.55, eR: 2.35, wpR: 0.0, wrR: 0.4, hy: -0.12, hr: -0.08};
export const atEar = (p: FPose): FPose => ({...p, ...EAR});
// еда: курица у рта / над тарелкой
// укус: кулак с едой прямо перед ртом (подобрано по скелету), а не у щеки
export const BITE = {aRf: 1.35, aRo: -0.5, eR: 0.85, wpR: 0.4};
export const PLATE = {aRf: 0.7, aRo: 0.15, eR: 1.0, wpR: 1.2};
// верхом: ноги вперёд и в стороны, как в игре, руки держат поводья
export const RIDE = P({air: 1, lRf: 1.25, lRo: 0.42, kR: 0.35, lLf: 1.25, lLo: 0.42, kL: 0.35, lean: 0.08, aRf: 0.6, aRo: 0.12, eR: 0.55, aLf: 0.6, aLo: 0.12, eL: 0.55});
export const RIDE_SWORD = {...RIDE, aRf: 0.75, aRo: 0.2, eR: 0.7, wpR: 1.25};

// Разговор: голова кивает, рука жестикулирует (для озвучки — видно, кто говорит)
export const talk = (p: Puppet, t0: number, t1: number, seed: number, hand = true) => {
	const base = p.last.p;
	let i = seed;
	for (let t = t0; t < t1 - 0.2; t += 0.32 + (i % 3) * 0.07, i++) {
		const g = hand && i % 4 === 1;
		p.key(t, {
			...base,
			hp: base.hp + (i % 2 ? 0.1 : -0.04),
			hy: base.hy + ((i % 3) - 1) * 0.09,
			lean: base.lean + (i % 2 ? 0.03 : 0),
			...(g ? {aLf: base.aLf + 0.55, aLo: base.aLo + 0.15, eL: base.eL + 0.6} : {}),
		});
	}
	p.key(t1, base);
};

// Всадник: путь и поза от седла коня (по кадрам), чуть наклоняется по ходу
export const ride = (p: Puppet, m: Mount, t0: number, t1: number, pose: FPose | ((t: number) => FPose) = RIDE, dt = 1 / 15) => {
	const path: PathKey[] = p.a.path ?? [];
	for (let t = t0; t <= t1 + 1e-6; t += dt) {
		const h = horseAt(m, t);
		const s = saddleAt(h);
		const root = s.p.clone().add(new THREE.Vector3(0, -12 * K + 0.12, 0));
		path.push({t, p: root, f: h.face, e: 'lin'});
		const base = typeof pose === 'function' ? pose(t) : pose;
		p.key(t, {...base, pitch: base.pitch + h.pitch * 0.85 - h.gallop * 0.12, lean: base.lean + h.gallop * 0.18}, 'lin');
	}
	p.a.path = path;
};

// Спешиться: с седла на землю слева от коня
export const dismount = (p: Puppet, m: Mount, t0: number, ground: (x: number, z: number) => number, side = 1, standPose?: FPose) => {
	const h = horseAt(m, t0);
	const s = saddleAt(h);
	const left = new THREE.Vector3(Math.cos(h.face), 0, -Math.sin(h.face)).multiplyScalar(side);
	const land = h.pos.clone().addScaledVector(left, 1.15);
	land.y = ground(land.x, land.z);
	const top = s.p.clone().add(new THREE.Vector3(0, -12 * K + 0.12, 0));
	const mid = top
		.clone()
		.lerp(land, 0.5)
		.add(new THREE.Vector3(0, 0.35, 0));
	const path = p.a.path ?? [];
	path.push({t: t0, p: top, f: h.face, e: 'lin'}, {t: t0 + 0.28, p: mid, f: h.face + side * 0.4, e: 'out'}, {t: t0 + 0.55, p: land, f: h.face + side * 0.25, e: 'in'});
	p.a.path = path;
	p.key(t0 + 0.02, {...RIDE});
	p.key(t0 + 0.3, P({air: 1, lRf: 0.5, kR: 0.8, lLf: 0.2, kL: 0.5, lRo: 0.15, lLo: 0.15, aRf: 0.6, aRo: 0.5, eR: 0.4, aLf: 0.6, aLo: 0.5, eL: 0.4}));
	p.key(t0 + 0.55, P({lRf: 0.6, kR: 1.1, lLf: 0.5, kL: 1.0, lean: 0.3, aRf: 0.3, aRo: 0.3, aLf: 0.3, aLo: 0.3}), 'in');
	p.key(t0 + 0.95, standPose ?? p.guard, 'out');
	return land;
};

// Сесть на коня: с земли сбоку — в седло
export const mount = (p: Puppet, m: Mount, t0: number, from: THREE.Vector3) => {
	const h = horseAt(m, t0 + 0.6);
	const s = saddleAt(h);
	const top = s.p.clone().add(new THREE.Vector3(0, -12 * K + 0.12, 0));
	const path = p.a.path ?? [];
	path.push(
		{t: t0, p: from.clone(), f: h.face, e: 'lin'},
		{
			t: t0 + 0.3,
			p: from
				.clone()
				.lerp(top, 0.5)
				.add(new THREE.Vector3(0, 0.5, 0)),
			f: h.face,
			e: 'out',
		},
		{t: t0 + 0.6, p: top, f: h.face, e: 'in'},
	);
	p.a.path = path;
	p.key(t0, P({lRf: 0.5, kR: 1.0, lLf: 0.4, kL: 0.9, lean: 0.3, aRf: 0.9, aRo: 0.2, aLf: 0.9, aLo: 0.2}));
	p.key(t0 + 0.3, P({air: 1, lRf: 1.6, kR: 1.2, lRo: 0.6, lLf: 0.2, kL: 0.4, aRf: 1.4, aRo: 0.2, aLf: 1.2, aLo: 0.2}), 'out');
	p.key(t0 + 0.6, RIDE, 'in');
};

// ------------------------------------------------------------------ озвучка
// Места под голос (время от начала начала фильма, секунды). Подписей на экране нет:
// ютуберы озвучат реплики, их звук ставится в эти окна; музыка в них приглушается.
export type Line = {who: string; t: number; len: number; text: string};
