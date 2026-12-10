import * as THREE from 'three';
import {CROUCH, GUARD_HEAVY, LAUNCH, MACE_SLAM, MACE_UP, THROW_DOWN, THROW_UP, TUCK, at, ease, sample, type Key} from './anim';
import {handPoint, rigMatrices, rootMatrix, type FPose} from './rig';
import type {FighterDef} from './roster';

// Вихрь заряда ветра (частицы gust из игры) и сам летящий заряд
export type Gust = {t: number; pos: THREE.Vector3; size: number; small?: boolean; seed: number};
export type Charge = {t0: number; t1: number; from: THREE.Vector3; to: THREE.Vector3};

export type MaceJump = {keys: Key[]; charge: Charge | null; gusts: Gust[]; tBurst: number; tSmash: number};

export type MaceJumpOpts = {
	t0: number; // начало броска заряда (или взлёта, если throwCharge: false)
	z0: number; // откуда прыгает (сдвиг вперёд от pos)
	z1: number; // куда приземляется
	x?: number;
	height?: number; // высота прыжка, блоков
	up?: number; // время подъёма, с
	down?: number; // время падения, с
	flips?: number; // сальто вперёд за подъём
	throwCharge?: boolean; // false — второй взлёт сразу после удара (зачарование «Порыв»)
	from?: FPose; // поза перед броском
};

const Y = new THREE.Vector3(0, 1, 0);
const STEP = 1 / 30;

// Удар булавой как в Minecraft: бросил заряд ветра себе под ноги, вихрь
// подбросил вверх, сальто, падение и удар сверху. Возвращает ключи позы
// (продолжить их можно своими), заряд, вихри и момент удара.
export const maceJump = (def: FighterDef, pos: THREE.Vector3, facing: number, o: MaceJumpOpts): MaceJump => {
	const H = o.height ?? 3.4;
	const up = o.up ?? 0.62;
	const down = o.down ?? 0.34;
	const flips = o.flips ?? 1;
	const thr = o.throwCharge ?? true;
	const x = o.x ?? 0;
	const world = (lx: number, ly: number, lz: number) => new THREE.Vector3(lx, ly, lz).applyAxisAngle(Y, facing).add(pos);
	const keys: Key[] = [];
	let tb = o.t0;
	let charge: Charge | null = null;
	if (thr) {
		keys.push({t: o.t0, p: at(o.from ?? GUARD_HEAVY, {x, z: o.z0})});
		keys.push({t: o.t0 + 0.16, p: at(THROW_UP, {x, z: o.z0})});
		keys.push({t: o.t0 + 0.27, p: at(THROW_DOWN, {x, z: o.z0}), e: 'in'});
		tb = o.t0 + 0.4;
		// заряд вылетает из левой руки и бьёт в снег перед носками
		const tr = o.t0 + 0.25;
		const pr = sample(keys, tr);
		const hand = rigMatrices(rootMatrix(pos, facing, pr, def.scale ?? 1), pr, def.slim ? 3 : 4).handL;
		charge = {t0: tr, t1: tb, from: handPoint(hand, 0), to: world(x, 0.12, o.z0 + 0.45)};
	}
	const burst = charge ? charge.to.clone() : world(x, 0.2, o.z0);

	// поза в воздухе: присед — струна — группировка — булава над головой — удар
	const T = up + down;
	const start = thr ? CROUCH : (o.from ?? MACE_SLAM);
	const pk: Key[] = [
		{t: 0, p: start},
		{t: 0.09, p: LAUNCH, e: 'out'},
		{t: 0.22, p: TUCK},
		{t: up - 0.1, p: TUCK},
		{t: up + 0.04, p: MACE_UP},
		{t: T - 0.08, p: MACE_UP},
		{t: T, p: MACE_SLAM, e: 'in'},
	];
	const push = (s: number) => {
		const base = sample(pk, s);
		const y = s < up ? H * (1 - Math.pow(1 - s / up, 2)) : H * (1 - Math.pow((s - up) / down, 2));
		const z = o.z0 + (o.z1 - o.z0) * (s / T);
		// сальто вперёд за время подъёма (угол не заворачивается: это полный оборот)
		const fk = Math.min(1, Math.max(0, (s - 0.06) / (up - 0.14)));
		const pitch = base.pitch + flips * Math.PI * 2 * ease('io', fk);
		keys.push({t: tb + s, p: {...base, x, y: Math.max(0, y), z, pitch}, e: 'lin'});
	};
	keys.push({t: tb, p: at(start, {x, z: o.z0}), e: thr ? 'io' : 'out'});
	for (let s = STEP; s < T - 1e-6; s += STEP) push(s);
	push(T);
	// после приземления — тот же угол без полных оборотов (два ключа в один миг)
	keys.push({t: tb + T, p: at(MACE_SLAM, {x, z: o.z1})});
	keys.push({t: tb + T + 0.28, p: at(MACE_SLAM, {x, z: o.z1 + 0.04}), e: 'out'});
	keys.push({t: tb + T + 0.7, p: at(GUARD_HEAVY, {x, z: o.z1})});

	// вихрь: большой в точке взрыва и малые вокруг
	const seed = Math.round(tb * 1000);
	const gusts: Gust[] = [{t: tb, pos: burst.clone().add(new THREE.Vector3(0, 0.35, 0)), size: 2.6, seed}];
	for (let i = 0; i < 6; i++) {
		const a = (i / 6) * Math.PI * 2 + seed * 0.37;
		const r = 0.55 + (0.45 * ((i * 7) % 5)) / 5;
		gusts.push({t: tb + 0.03 + 0.025 * i, pos: burst.clone().add(new THREE.Vector3(Math.cos(a) * r, 0.25 + 0.2 * (i % 3), Math.sin(a) * r)), size: 0.95, small: true, seed: seed + i + 1});
	}
	return {keys, charge, gusts, tBurst: tb, tSmash: tb + T};
};
