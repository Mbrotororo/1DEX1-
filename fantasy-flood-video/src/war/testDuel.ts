import * as THREE from 'three';
import {CHOP, FALL_FWD, GUARD, GUARD_HEAVY, GUARD_SHIELD, HURT, KNEEL, MACE_SLAM, MACE_UP, PIERCED, RECOIL, SHIELD_BLOCK, SLASH_H, WIND_H, WIND_O, at, type Key} from './anim';
import {mixP} from './rig';
import {ALL_FIGHTERS} from './roster';
import {clashBurst, hitBurst, shieldFace, type Actor} from './stage';
import type {Burst} from './Sparks';

// Проверочный поединок (6 с): 1DEX1 против Аквыча, на фоне BAIN держит щитом
// удары Самурая из FunTime и рубит его в ответ — тот падает на колени и лицом
// в снег. Здесь проверяются хват оружия, броня, искры и смерть «как в кино».

const def = (id: string) => ALL_FIGHTERS.find((f) => f.id === id)!;

// доля горизонтального удара, на которой клинки встречаются
export const CLASH_F = 0.68;
const MID_H = mixP(WIND_H, SLASH_H, CLASH_F);
const CUT_H = mixP(WIND_H, SLASH_H, 0.66);

export const DUR = 6;
export const T_CLASH = 1.0;
export const T_SLAM = 2.3;
export const T_CUT = 3.32;
export const T_SHIELD = [1.45, 2.85];
export const T_KILL = 3.45;

const k = (t: number, p: Key['p'], e?: Key['e']): Key => ({t, p, e});

export const ME: Actor = {
	def: def('me'),
	pos: new THREE.Vector3(-2.85, 0, 0.3),
	facing: Math.PI / 2,
	hits: [T_SLAM],
	keys: [
		k(0, GUARD),
		k(0.35, GUARD),
		k(0.72, WIND_H),
		k(T_CLASH, MID_H, 'in'),
		k(1.3, at(RECOIL, {z: -0.15}), 'out'),
		k(1.75, at(GUARD, {z: -0.1})),
		k(2.12, at(GUARD, {z: -0.05})),
		k(T_SLAM + 0.02, at(GUARD, {z: -0.05})),
		k(T_SLAM + 0.3, at(HURT, {z: -0.75}), 'out'),
		k(2.85, at(GUARD, {z: -0.7})),
		k(3.0, at(WIND_H, {z: -0.6})),
		k(T_CUT, at(CUT_H, {z: 0.15}), 'in'),
		k(3.55, at(SLASH_H, {z: 0.25}), 'out'),
		k(4.1, at(GUARD, {z: 0.15})),
		k(DUR, at(GUARD, {z: 0.15})),
	],
};

export const AKVYCH: Actor = {
	def: def('akvych'),
	pos: new THREE.Vector3(-0.35, 0, 0.3),
	facing: -Math.PI / 2,
	hits: [T_CUT],
	keys: [
		k(0, GUARD_HEAVY),
		k(0.35, GUARD_HEAVY),
		k(0.72, WIND_H),
		k(T_CLASH, MID_H, 'in'),
		k(1.3, at(RECOIL, {z: -0.15}), 'out'),
		k(1.62, at(GUARD_HEAVY, {z: -0.1})),
		k(1.98, at(MACE_UP, {y: 0.45, z: 0.25}), 'out'),
		k(T_SLAM, at(MACE_SLAM, {y: 0, z: 0.6}), 'in'),
		k(2.6, at(MACE_SLAM, {z: 0.62}), 'out'),
		k(3.0, at(GUARD_HEAVY, {z: 0.55})),
		k(T_CUT + 0.02, at(GUARD_HEAVY, {z: 0.55})),
		k(T_CUT + 0.3, at(HURT, {z: -0.1}), 'out'),
		k(3.9, at(GUARD_HEAVY, {z: -0.05})),
		k(DUR, at(GUARD_HEAVY, {z: -0.05})),
	],
};

export const BAIN: Actor = {
	def: def('bain'),
	pos: new THREE.Vector3(1.6, 0, -2.0),
	facing: Math.PI / 2,
	keys: [
		k(0, GUARD_SHIELD),
		k(1.0, GUARD_SHIELD),
		k(1.25, SHIELD_BLOCK),
		k(T_SHIELD[0] + 0.12, at(SHIELD_BLOCK, {z: -0.18}), 'out'),
		k(1.9, GUARD_SHIELD),
		k(2.6, SHIELD_BLOCK),
		k(T_SHIELD[1] + 0.12, at(SHIELD_BLOCK, {z: -0.12}), 'out'),
		// ответный удар топором
		k(3.15, at(WIND_O, {z: 0.05})),
		k(T_KILL, at(CHOP, {z: 0.9}), 'in'),
		k(3.8, at(CHOP, {z: 0.95}), 'out'),
		k(4.5, at(GUARD_SHIELD, {z: 0.8})),
		k(DUR, at(GUARD_SHIELD, {z: 0.8})),
	],
};

export const RAIDER: Actor = {
	def: def('samurai'),
	pos: new THREE.Vector3(4.15, 0, -2.0),
	facing: -Math.PI / 2,
	hits: [T_KILL],
	drop: {t: T_KILL + 0.2},
	keys: [
		k(0, GUARD),
		k(1.05, WIND_O),
		k(T_SHIELD[0], CHOP, 'in'),
		k(1.75, at(RECOIL, {z: -0.2}), 'out'),
		k(2.15, at(GUARD, {z: -0.1})),
		k(2.5, at(WIND_O, {z: 0})),
		k(T_SHIELD[1], CHOP, 'in'),
		k(3.15, at(RECOIL, {z: -0.2}), 'out'),
		k(T_KILL, at(RECOIL, {z: -0.2})),
		// смерть: замер, выгнулся — на колени — лицом в снег
		k(T_KILL + 0.2, at(PIERCED, {z: -0.3}), 'out'),
		k(4.15, at(KNEEL, {z: -0.3})),
		k(4.55, at(KNEEL, {z: -0.3})),
		k(5.1, at(FALL_FWD, {z: 0.05}), 'in'),
		k(DUR, at(FALL_FWD, {z: 0.05})),
	],
};

export const ACTORS = [ME, AKVYCH, BAIN, RAIDER];

const shieldHit = (t: number): Burst[] => {
	const p = shieldFace(BAIN, t);
	return [{t, pos: p, dir: new THREE.Vector3(1, 0.7, 0.3).normalize(), kind: 'shield', power: 1, seed: Math.round(t * 1000)}];
};

export const BURSTS: Burst[] = [
	...clashBurst(ME, AKVYCH, T_CLASH, 1.25),
	...hitBurst(AKVYCH, ME, T_SLAM, 'armor', 0.82, undefined, 1.2),
	...hitBurst(ME, AKVYCH, T_CUT, 'armor', 0.7),
	...T_SHIELD.flatMap(shieldHit),
	...hitBurst(BAIN, RAIDER, T_KILL, 'armor', 0.85, undefined, 1.1),
];
