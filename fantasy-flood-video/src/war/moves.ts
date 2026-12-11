import * as THREE from 'three';
import {CHUTE, CROUCH, DIVE, GUARD, GUARD_HEAVY, LAND, LAUNCH, MACE_SLAM, MACE_UP, SKYDIVE, THROW_DOWN, THROW_UP, TUCK, at, ease, sample, type Key} from './anim';
import {handPoint, mixP, rigMatrices, rootMatrix, type FPose} from './rig';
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

// ------------------------------------------------------------------ вылет из разлома
// Как прыжок из самолёта в Free Fire: вылетел из разлома головой вперёд,
// пике, потом «звездой» на животе, у земли хлопок купола, под куполом
// разворот к месту посадки, приземление героя на колено и встал в стойку.
export type Chute = {t0: number; t1: number}; // купол раскрыт с t0 до t1 (посадка)
export type Skydive = {keys: Key[]; chute: Chute; tLand: number; land: THREE.Vector3};

export type SkydiveOpts = {
	t0: number; // момент вылета
	exit: THREE.Vector3; // точка вылета (мировая, у разлома)
	fall?: number; // свободное падение, с
	glide?: number; // под куполом, с
	hOpen?: number; // высота раскрытия, блоков
	after?: FPose; // стойка после приземления
	wobble?: number; // зерно покачиваний
};

export const skydive = (def: FighterDef, pos: THREE.Vector3, facing: number, o: SkydiveOpts): Skydive => {
	const tf = o.fall ?? 2.6;
	const tc = o.glide ?? 1.5;
	const hC = o.hOpen ?? 5.5;
	const after = o.after ?? GUARD;
	const w = o.wobble ?? 0;
	// точка вылета в осях бойца (z — вперёд, к месту посадки он смотрит в конце)
	const E = o.exit.clone().sub(pos).applyAxisAngle(Y, -facing);
	// куда летит: от точки вылета к месту посадки
	const travel = Math.atan2(-E.x, -E.z);
	const keys: Key[] = [];
	const place = (s: number) => {
		if (s <= tf) {
			const k = s / tf;
			const hk = 1 - Math.pow(1 - k, 1.6);
			const f = 1 - 0.9 * hk;
			// вылетает с подскоком, потом всё круче вниз
			const pop = 1.6 * Math.sin(Math.PI * Math.min(1, k * 2.2)) * (1 - k);
			return new THREE.Vector3(E.x * f, E.y + (hC - E.y) * Math.pow(k, 1.45) + pop, E.z * f);
		}
		const k = Math.min(1, (s - tf) / tc);
		const f = 0.1 * (1 - k);
		// под куполом: быстро гасит скорость, дальше ровно вниз
		const y = hC * (1 - (0.25 * (1 - Math.exp(-k * 6)) + 0.75 * k));
		return new THREE.Vector3(E.x * f, Math.max(0, y), E.z * f);
	};
	// поза и наклон тела в полёте
	const pose = (s: number): FPose => {
		const p0 = place(s);
		const p1 = place(s + STEP);
		const vh = Math.hypot(p1.x - p0.x, p1.z - p0.z) / STEP;
		const vy = (p1.y - p0.y) / STEP;
		let base: FPose;
		let pitch: number;
		let yaw = travel;
		let bank = 0;
		if (s <= tf) {
			const k = s / tf;
			const toStar = ease('io', Math.min(1, Math.max(0, (k - 0.28) / 0.25)));
			base = mixP(DIVE, SKYDIVE, toStar);
			// в пике тело вдоль полёта, «звездой» — почти горизонтально
			const along = Math.min(2.5, Math.max(1.3, Math.atan2(vh, vy)));
			pitch = along + (Math.PI / 2 + 0.08 - along) * toStar;
			bank = toStar * 0.14 * Math.sin(s * 2.7 + w);
			yaw += toStar * 0.12 * Math.sin(s * 1.9 + w * 2);
		} else {
			const u = s - tf;
			const k = Math.min(1, u / 0.38);
			base = mixP(SKYDIVE, CHUTE, ease('out', k));
			// рывок купола: тело маятником проходит вертикаль и успокаивается
			pitch = (Math.PI / 2) * (1 - ease('out', k)) - 0.42 * Math.exp(-u * 3.2) * Math.sin(Math.min(u, 3) * 5.5) * Math.min(1, u * 4);
			// разворот к месту посадки за время спуска
			yaw = travel * (1 - ease('io', Math.min(1, u / (tc * 0.8))));
			bank = 0.08 * Math.sin(u * 3 + w) * Math.exp(-u);
		}
		// смещение корня задаётся в осях с учётом yaw
		const loc = p0.clone().applyAxisAngle(Y, -yaw);
		return {...base, x: loc.x, y: p0.y, z: loc.z, yaw, pitch, bank};
	};
	const T = tf + tc;
	keys.push({t: o.t0 - 0.01, p: pose(0)});
	for (let s = 0; s < T - 1e-6; s += STEP) keys.push({t: o.t0 + s, p: pose(s), e: 'lin'});
	// приземление: удар в снег, пауза, встал
	keys.push({t: o.t0 + T, p: LAND, e: 'in'});
	keys.push({t: o.t0 + T + 0.5, p: at(LAND, {z: 0.03}), e: 'out'});
	keys.push({t: o.t0 + T + 1.05, p: after});
	return {keys, chute: {t0: o.t0 + tf, t1: o.t0 + T}, tLand: o.t0 + T, land: pos.clone()};
};
