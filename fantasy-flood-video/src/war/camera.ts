import * as THREE from 'three';
import {chestAt, type Actor} from './stage';

// Камера фильма: список планов. Большая часть — дуэли крупно: камера
// обходит пару по дуге и смотрит в середину между ними. Общие планы —
// неподвижные или с медленным наездом. Время плана — секунды фильма,
// бойцы двигаются во времени сцены (с учётом слоу-мо), поэтому в план
// передаётся и время сцены.

export type Shot =
	// дуэль: дуга вокруг пары. angle — откуда смотрим (0 — сбоку от линии боя), dist — расстояние, h — высота
	| {kind: 'duel'; t0: number; t1: number; a: Actor; b: Actor; angle: [number, number]; dist: [number, number]; h?: [number, number]; fov?: number}
	// за одним бойцом: камера в осях бойца (x — вправо, z — вперёд)
	| {kind: 'follow'; t0: number; t1: number; a: Actor; offset: THREE.Vector3; look?: THREE.Vector3; fov?: number}
	// общий план: из точки в точку, смотрит из цели в цель
	| {kind: 'wide'; t0: number; t1: number; from: [THREE.Vector3, THREE.Vector3]; look: [THREE.Vector3, THREE.Vector3]; fov?: number}
	// свой план: функция от времени фильма, сцены и доли плана k (0..1)
	| {kind: 'fn'; t0: number; t1: number; f: (ft: number, st: number, k: number) => CamState};

export type Shake = {t: number; power: number; len?: number};

export type CamState = {pos: THREE.Vector3; look: THREE.Vector3; fov: number; roll?: number; up?: THREE.Vector3};

const sm = (k: number) => {
	const x = Math.min(1, Math.max(0, k));
	return x * x * (3 - 2 * x);
};
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// положение камеры в плане: ft — время фильма, st — время сцены
const inShot = (s: Shot, ft: number, st: number): CamState => {
	if (s.kind === 'fn') return s.f(ft, st, Math.min(1, Math.max(0, (ft - s.t0) / Math.max(1e-6, s.t1 - s.t0))));
	const k = sm((ft - s.t0) / Math.max(1e-6, s.t1 - s.t0));
	if (s.kind === 'wide') return {pos: s.from[0].clone().lerp(s.from[1], k), look: s.look[0].clone().lerp(s.look[1], k), fov: s.fov ?? 50};
	if (s.kind === 'follow') {
		const c = chestAt(s.a, st);
		const f = s.a.facing;
		const off = s.offset.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), f);
		return {pos: c.clone().add(off), look: c.clone().add(s.look ?? new THREE.Vector3()), fov: s.fov ?? 42};
	}
	// дуэль: середина между грудью бойцов, камера сбоку от линии боя
	const ca = chestAt(s.a, st);
	const cb = chestAt(s.b, st);
	const mid = ca.clone().lerp(cb, 0.5);
	const line = cb.clone().sub(ca).setY(0);
	const base = Math.atan2(line.x, line.z) + Math.PI / 2;
	const ang = base + lerp(s.angle[0], s.angle[1], k);
	const d = lerp(s.dist[0], s.dist[1], k);
	const h = s.h ? lerp(s.h[0], s.h[1], k) : 0.1;
	const pos = new THREE.Vector3(mid.x + Math.sin(ang) * d, Math.max(0.35, mid.y + h), mid.z + Math.cos(ang) * d);
	return {pos, look: mid, fov: s.fov ?? 40};
};

// встряска: затухающие колебания после удара
const shakeAt = (shakes: Shake[], ft: number) => {
	const o = new THREE.Vector3();
	for (const s of shakes) {
		const u = ft - s.t;
		const len = s.len ?? 0.4;
		if (u < 0 || u > len) continue;
		const a = s.power * (1 - u / len) ** 2 * 0.12;
		o.x += Math.sin(u * 83 + s.t) * a;
		o.y += Math.sin(u * 71 + s.t * 2) * a;
		o.z += Math.sin(u * 59 + s.t * 3) * a * 0.5;
	}
	return o;
};

export const cameraAt = (shots: Shot[], shakes: Shake[], ft: number, st: number): CamState => {
	const s = shots.find((x) => ft >= x.t0 && ft < x.t1) ?? shots[shots.length - 1];
	const c = inShot(s, ft, st);
	c.pos.add(shakeAt(shakes, ft));
	return c;
};
