import React from 'react';
import * as THREE from 'three';
import {RUN_A, RUN_B} from '../../anim';
import {cam, fn, type Mk} from '../../film/common';
import {v3, who, type Puppet} from '../../film/kit';
import type {OverlayProps} from '../../film/scene';
import {PovOverlay, povFilter, type PovPlan} from '../../film/pov';
import {P, type FPose} from '../../rig';
import type {FighterDef} from '../../roster';
import {headAt, matsAt, placeAt, type Actor, type PathKey} from '../../stage';
import {P3_FUNTIME, P3_HOLYWORLD} from '../army';
import {smooth} from '../calm';
import {p3tex} from '../p3tex';
import {groundY3} from '../world3';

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

// высота земли с холмом
export const onGround = (p: THREE.Vector3, crater = false) => p.setY(groundY3(p.x, p.z, crater));

// Бег по ломаной с высотой по рельефу: pts — [время, точка], между точками
// путь разбит на отрезки по ~1.5 м, чтобы ноги шли по склону.
export const run3 = (p: Puppet, t0: number, pts: [number, THREE.Vector3][], o: {arms?: FPose; per?: number; face?: number; end?: FPose; crater?: boolean} = {}) => {
	const last = p.a.path?.[p.a.path.length - 1];
	const base = last ? last.p : p.a.pos;
	const f0 = last ? last.f : p.a.facing;
	const path: PathKey[] = p.a.path ?? [{t: 0, p: base.clone(), f: f0, e: 'lin'}];
	let from = new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(new THREE.Vector3(0, 1, 0), f0).add(base);
	onGround(from, o.crater);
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
			onGround(w, o.crater);
			path.push({t: tPrev + ((t - tPrev) * i) / n, p: w, f: i === 1 && path.length < 4 ? f : f, e: 'lin'});
		}
		from = onGround(to, o.crater);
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
export const follow3 = (a: Actor, from: [number, number, number], to: [number, number, number], fov = 45, o: {ahead?: number; lookY?: number; w?: number} = {}): Mk =>
	fn((s, k) => {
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
		return cam(pos, look, fov);
	});
