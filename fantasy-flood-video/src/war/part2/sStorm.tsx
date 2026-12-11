import {DODGE, FALL_BACK, HURT, KNEEL, LAND, LAUNCH, SLASH_H, THROW_UP, THRUST_WIND, WIND_H} from '../anim';
import {P, type FPose} from '../rig';
import {chestAt, headAt, weaponSeg} from '../stage';
import {Stage, faceTo, v3, who, type Puppet} from '../film/kit';
import {actor, cam, cuts, fixed, fn, goTo, pair} from '../film/common';
import {scene} from '../film/scene';
import {CALM, NIGHT2, hideSet, memorial, slide, turn, walkPath} from './common';
import {SIT_AT, SIT_TIRED} from './sNight';

// 9. Штурм в метели (5:10–6:20). Ночь, метель. Из снежной мглы выходят остатки
// FunTime во главе с Кислотой. Дедлонели спрыгивает с постамента. Bloodu (с луком
// SMYRF в левой руке) рубит толпу одного за другим; 1DEX1 убивает двоих — и отходит
// в сторону: смотрит, как Дедлонели бьётся с Кислотой, и не помогает.
// Кислота ранит Дедлонели и рвётся по ступеням к ПК — Дедлонели сбивает его вниз,
// а когда тот бежит, хватает сзади и заламывает. «1DEX1, бей его!» — и 1DEX1 идёт к ним.

const SOUTH = 0;
const NORTH = Math.PI;
const EAST = Math.PI / 2;
const WEST = -Math.PI / 2;

export const LOW: FPose = {...CALM, wpR: 2.95};
// тяжело дышит после боя, меч опущен
export const PANT: FPose = P({lRo: 0.08, lLo: 0.08, lean: 0.28, hp: 0.18, aRf: 0.1, aRo: 0.16, eR: 0.3, wpR: 2.6, aLf: 0.2, aLo: 0.14, eL: 0.5, wpL: 1.2});
// Дедлонели сзади: обхватил Кислоту, серп у горла
export const HOLD: FPose = P({lRo: 0.1, lLo: 0.1, lRf: 0.25, kR: 0.3, lLf: -0.15, kL: 0.2, lean: 0.14, hp: 0.22, aRf: 1.35, aRo: -0.5, eR: 0.95, wpR: 1.5, aLf: 1.15, aLo: -0.2, eL: 1.05, wpL: 1.3});
// Кислота: руки заломлены назад
export const PINNED: FPose = P({
	lRo: 0.14,
	lLo: 0.14,
	lRf: 0.2,
	kR: 0.25,
	lLf: -0.1,
	kL: 0.2,
	lean: -0.06,
	hp: -0.12,
	aRf: -0.55,
	aRo: 0.22,
	eR: 0.45,
	wpR: 1.0,
	aLf: -0.5,
	aLo: 0.22,
	eL: 0.45,
	wpL: 1.0,
});

const ME0 = v3(-1.2, 0, -8.8);
const BL0 = v3(-3.6, 0, -6.6);
const ME_WATCH = v3(-3.6, 0, -7.2); // отошёл в сторону и смотрит
export const K_PIN = v3(1.4, 0, -7.8); // где Дедлонели держит Кислоту (лицом на запад, к 1DEX1)
export const D_PIN = v3(1.95, 0, -7.8);
export const ME_END = v3(0.0, 0, -7.75); // подошёл на удар
export const BL_END = v3(-0.6, 0, -3.0);

export const sStorm = (() => {
	const st = new Stage();
	const LEN = 70;
	const mem = memorial(st);

	const dead = st.add('deadlonely', SIT_AT.clone(), SOUTH, SIT_TIRED);
	dead.a.blood = [
		{t: 0, level: 0.75},
		{t: 14.5, level: 0.8},
		{t: 20.9, level: 0.85},
		{t: 26.2, level: 0.9},
		{t: 44.3, level: 0.95},
		{t: 52.0, level: 0.97},
	];
	const me = st.add('me', ME0, SOUTH, LOW);
	const bl = st.add({...who('bloodu'), left: 'bow'}, BL0, SOUTH, LOW);
	bl.a.blood = [
		{t: 0, level: 0},
		{t: 19.7, level: 0.2},
		{t: 24.8, level: 0.3},
		{t: 31.0, level: 0.4},
	];
	const KIS = {...who('kislota'), id: 'kislota_p2', right: 'dagger' as const};
	const K0 = v3(23.4, 0, -6.8);
	const kis = st.add(KIS, K0, faceTo(K0, v3(10.4, 0, -6.9)));
	kis.a.blood = [
		{t: 0, level: 0.5},
		{t: 16.3, level: 0.6},
		{t: 24.4, level: 0.7},
		{t: 32.0, level: 0.75},
		{t: 38.8, level: 0.85},
	];

	// толпа FunTime: [id, откуда, где встаёт из метели, где ждёт своей очереди]
	const crew: [string, [number, number], [number, number], [number, number]][] = [
		['samurai', [25.5, -4.0], [12.0, -4.0], [1.8, -3.0]],
		['wolf', [25.8, -9.6], [12.4, -9.4], [2.1, -6.2]],
		['ronin', [27.0, -1.6], [13.6, -1.8], [6.6, -1.2]],
		['reaper', [27.4, -8.6], [13.9, -8.4], [7.0, -4.4]],
		['assassin', [28.6, -5.0], [15.0, -5.2], [8.2, -6.6]],
		['psycho', [28.4, -10.4], [14.8, -10.2], [6.2, -7.6]],
	];
	const ft: Record<string, Puppet> = {};
	crew.forEach(([id, [x0, z0], [x1, z1], [x2, z2]], i) => {
		const from = v3(x0, 0, z0);
		const stop = v3(x1, 0, z1);
		const p = st.add(id, from, faceTo(from, stop));
		walkPath(p, 0.5 + i * 0.25, [[9.2 + i * 0.15, stop]]);
		goTo(p, 10.0 + i * 0.12, i < 2 ? 12.0 + i * 0.2 : 12.4 + i * 0.15, v3(x2, 0, z2), {face: WEST});
		ft[id] = p;
	});
	const {samurai: sam, wolf, ronin, reaper: rea, assassin: asn, psycho: psy} = ft;

	// ---- метель; Кислота ведёт их из снежной мглы
	walkPath(kis, 0.3, [[9.0, v3(10.4, 0, -6.9)]]);
	for (let t = 0.6, i = 0; t < 9.2; t += 0.34, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.12 + 0.25 * (t / 9.2));
	// кинжал вверх — вперёд!
	kis.key(9.35, {...THROW_UP, aLf: 0.3, aLo: 0.2, eL: 0.4}, 'out').key(9.85, kis.guard, 'io');
	goTo(kis, 10.0, 12.0, v3(4.8, 0, -9.0), {face: WEST});
	for (let t = 10.1, i = 0; t < 12.3; t += 0.19, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.5);

	// ---- наши: смотрят в метель, оборачиваются на шаги
	me.key(5.6, {...LOW, hy: -0.5}, 'io');
	bl.key(6.0, {...LOW, hy: -0.55}, 'io');
	turn(me, 6.8, 7.5, EAST);
	me.key(7.5, LOW, 'io');
	turn(bl, 7.2, 7.9, EAST);
	bl.key(7.9, LOW, 'io');
	me.key(9.6, me.guard, 'io');
	bl.key(9.4, bl.guard, 'io');
	goTo(bl, 10.2, 11.8, v3(-0.8, 0, -3.0), {face: EAST});
	goTo(me, 10.4, 11.8, v3(-0.5, 0, -6.2), {face: EAST});

	// ---- Дедлонели поднимает голову, встаёт и спрыгивает с яруса
	dead.key(6.6, {...SIT_TIRED, hp: -0.05, lean: 0.08}, 'io').key(7.6, {...SIT_TIRED, hp: -0.05, lean: 0.08, hy: -0.6}, 'io');
	slide(dead, 8.9, 9.5, v3(1.8, 1.0, -12.3), {e: 'io'});
	dead.key(9.4, dead.guard, 'io');
	slide(dead, 9.7, 10.2, v3(2.0, 0, -10.4), {e: 'in'});
	dead
		.key(9.85, {...LAUNCH, air: 1, aRf: 1.4, aLf: 1.4}, 'out')
		.key(10.2, LAND, 'in')
		.key(10.45, dead.guard, 'out');
	st.sound(10.2, 'step/snow2', 0.9);
	goTo(dead, 10.7, 11.5, v3(2.3, 0, -9.0), {face: EAST});

	// ================= первая волна =================
	st.clash(sam, bl, 12.9, {style: 'o'});
	st.clash(bl, sam, 13.75, {style: 'h'});
	st.hit(bl, sam, 14.6, {style: 'o'});
	st.kill(bl, sam, 15.6, {style: 'h', fall: 'back'});

	st.clash(wolf, me, 13.1, {style: 'o'});
	st.hit(wolf, me, 14.0, {style: 'h', knock: 0.3});
	st.clash(me, wolf, 15.0, {style: 'o'});
	st.kill(me, wolf, 16.0, {style: 'h', fall: 'fwd'});

	st.clash(kis, dead, 12.8, {style: 'thrust'});
	st.clash(dead, kis, 13.65, {style: 'h'});
	st.hit(kis, dead, 14.5, {style: 'o', knock: 0.3});
	st.clash(dead, kis, 15.45, {style: 'o'});
	st.hit(dead, kis, 16.3, {style: 'h', knock: 0.45});

	// ================= вторая волна =================
	goTo(bl, 16.7, 17.2, v3(-0.6, 0, -2.0), {face: EAST});
	goTo(ronin, 15.9, 17.3, v3(2.0, 0, -2.0), {face: WEST});
	st.clash(ronin, bl, 18.0, {style: 'h'});
	st.clash(bl, ronin, 18.85, {style: 'o'});
	st.hit(ronin, bl, 19.7, {style: 'h', knock: 0.35});
	st.kill(bl, ronin, 20.8, {style: 'o', fall: 'side'});

	goTo(me, 16.9, 17.4, v3(-0.4, 0, -6.6), {face: EAST});
	goTo(psy, 16.2, 17.6, v3(2.2, 0, -6.6), {face: WEST});
	st.clash(psy, me, 18.3, {style: 'o'});
	st.clash(me, psy, 19.15, {style: 'h'});
	st.hit(me, psy, 20.0, {style: 'o'});
	st.kill(me, psy, 21.2, {style: 'thrust', fall: 'fwd'});

	goTo(dead, 17.1, 17.5, v3(2.3, 0, -9.3), {face: EAST});
	goTo(kis, 17.1, 17.5, v3(4.9, 0, -9.3), {face: WEST});
	st.clash(kis, dead, 18.2, {style: 'h', big: true});
	st.hit(dead, kis, 19.0, {style: 'o', knock: 0.5});
	st.clash(kis, dead, 20.0, {style: 'thrust'});
	st.hit(kis, dead, 20.9, {style: 'thrust', knock: 0.35});

	// ---- 1DEX1 отходит в сторону — и смотрит, не помогая
	walkPath(me, 22.4, [[24.6, ME_WATCH]], {arms: LOW, face: faceTo(ME_WATCH, v3(3.6, 0, -9.0))});
	me.key(25.3, {...LOW, hp: 0.06}, 'io');

	// ================= третья волна: Bloodu и Жнец =================
	goTo(bl, 21.9, 22.4, v3(-0.4, 0, -3.4), {face: EAST});
	goTo(rea, 21.0, 22.5, v3(2.2, 0, -3.4), {face: WEST});
	st.clash(rea, bl, 23.1, {style: 'o', big: true});
	st.clash(bl, rea, 23.95, {style: 'h'});
	st.hit(rea, bl, 24.8, {style: 'o', heavy: true, knock: 0.5});
	st.clash(rea, bl, 25.8, {style: 'o', big: true});
	st.kill(bl, rea, 26.9, {style: 'h', crit: true, fall: 'back', slow: 0.5});

	// ---- Дедлонели и Кислота
	goTo(dead, 21.8, 22.1, v3(2.4, 0, -9.0), {face: EAST});
	goTo(kis, 21.8, 22.1, v3(5.0, 0, -9.0), {face: WEST});
	st.clash(dead, kis, 22.75, {style: 'h'});
	st.clash(kis, dead, 23.6, {style: 'o'});
	st.hit(dead, kis, 24.4, {style: 'h'});
	st.clash(kis, dead, 25.35, {style: 'h', big: true});
	st.hit(kis, dead, 26.2, {style: 'thrust', crit: true, knock: 0.4});
	// Дедлонели на колено; Кислота обходит его к ступеням
	dead.key(27.2, KNEEL, 'io').hold(28.6).key(29.2, dead.guard, 'io');
	const D2 = v3(2.25, 0, -9.0);
	const K3 = v3(3.9, 0, -10.6);
	walkPath(
		kis,
		27.0,
		[
			[27.9, v3(5.0, 0, -10.2)],
			[28.7, K3],
		],
		{face: faceTo(K3, D2)},
	);
	turn(dead, 28.8, 29.3, faceTo(D2, K3));
	st.clash(dead, kis, 30.3, {style: 'o', big: true});
	st.clash(kis, dead, 31.15, {style: 'h'});
	st.hit(dead, kis, 32.0, {style: 'h', knock: 0.5});
	// расходятся, ходят по кругу
	goTo(dead, 33.6, 34.4, v3(2.6, 0, -8.6), {face: EAST, walk: true});
	goTo(kis, 33.4, 34.4, v3(5.2, 0, -8.6), {face: WEST, walk: true});
	st.clash(kis, dead, 35.3, {style: 'h'});
	st.clash(dead, kis, 36.15, {style: 'o'});
	st.hit(kis, dead, 37.0, {style: 'h', knock: 0.3});
	st.dodge(kis, dead, 37.9, DODGE);
	// серпом наотмашь — Кислота летит в снег (замедление)
	dead.key(38.45, WIND_H, 'out').key(38.8, SLASH_H, 'in').key(39.3, dead.guard, 'io');
	kis.hit(38.8);
	const KF = v3(6.6, 0, -8.4);
	slide(kis, 38.8, 39.4, KF, {e: 'in', face: WEST});
	kis.key(38.95, {...HURT, air: 1}, 'out').key(39.4, FALL_BACK, 'in');
	st.slow(38.65, 0.6, 0.35);
	st.shake(39.4, 0.5);
	st.sound(38.8, 'damage/hit3', 1);
	st.sound(39.4, 'damage/fallbig', 0.9);
	st.burst(() => [{t: 38.8, pos: chestAt(kis.a, 38.8), dir: v3(1, 0.5, 0), kind: 'clash', power: 1, seed: 9101}]);
	kis.hold(40.4).key(40.9, KNEEL, 'io').key(41.4, kis.guard, 'out');
	goTo(dead, 40.2, 41.0, v3(4.0, 0, -8.4), {face: EAST});
	st.clash(kis, dead, 42.4, {style: 'h', big: true});
	st.clash(dead, kis, 43.3, {style: 'o'});
	st.hit(kis, dead, 44.3, {style: 'thrust', crit: true, knock: 0.35, slow: 0.5});
	dead.key(44.9, KNEEL, 'io').hold(47.3);
	// Кислота ухмыляется, обходит его — и рвётся по ступеням к ПК
	const K4 = v3(4.4, 0, -10.3);
	walkPath(
		kis,
		45.3,
		[
			[46.2, v3(5.4, 0, -9.6)],
			[47.1, K4],
		],
		{face: faceTo(K4, v3(3.65, 0, -8.4))},
	);
	goTo(kis, 47.3, 48.0, v3(1.5, 0, -10.5));
	slide(kis, 48.05, 48.4, v3(1.4, 1.0, -11.7), {e: 'out', face: NORTH});
	kis.key(48.1, {...LAUNCH, air: 1}, 'out').key(48.4, kis.guard, 'in');
	// Дедлонели вскакивает, прыгает следом и сдёргивает его вниз
	dead.key(47.6, dead.guard, 'io');
	goTo(dead, 47.7, 48.4, v3(2.2, 0, -10.0));
	slide(dead, 48.45, 48.8, v3(1.6, 1.0, -11.2), {e: 'out'});
	dead.key(48.5, {...LAUNCH, air: 1, aRf: 1.4, aLf: 1.4}, 'out');
	const KF2 = v3(3.6, 0, -8.8);
	const DF2 = v3(2.3, 0, -10.0);
	slide(kis, 48.8, 49.4, KF2, {e: 'in', face: faceTo(KF2, DF2)});
	kis.hit(48.8);
	kis.key(48.95, {...HURT, air: 1}, 'out').key(49.4, FALL_BACK, 'in');
	slide(dead, 48.8, 49.4, DF2, {e: 'in', face: faceTo(DF2, KF2)});
	dead
		.key(49.0, {...HURT, air: 1}, 'out')
		.key(49.4, LAND, 'in')
		.key(49.9, KNEEL, 'io');
	st.slow(48.7, 0.7, 0.3);
	st.shake(49.4, 0.8);
	st.sound(48.8, 'damage/hit1', 1);
	st.sound(49.4, 'damage/fallbig', 1);
	st.sound(49.4, 'dig/snow2', 0.9);
	// оба встают; Кислота режет его ещё раз
	kis.hold(50.1).key(50.6, KNEEL, 'io').key(51.1, kis.guard, 'out');
	dead.hold(50.4).key(50.9, dead.guard, 'io');
	st.hit(kis, dead, 52.0, {style: 'h', knock: 0.3});
	// ---- Кислота бежит — Дедлонели хватает его сзади
	goTo(kis, 52.8, 53.6, K_PIN, {face: WEST});
	goTo(dead, 52.95, 53.7, D_PIN, {face: WEST});
	const GRAB = 53.8;
	dead.key(GRAB + 0.1, HOLD, 'out');
	kis.key(GRAB + 0.15, PINNED, 'out');
	st.shake(GRAB, 0.45);
	st.sound(GRAB, 'damage/hit2', 0.8);
	st.sound(GRAB + 0.05, 'item/armor/equip_netherite1', 0.6);
	// вырывается, Дедлонели держит. Ключи собираем списком и ставим по порядку
	// (key не умеет вставлять в прошлое).
	// «1DEX1, бей его!» — 64 с от начала сцены, по её часам это 61.8 (замедления раньше).
	const dk: [number, FPose][] = [];
	const kk: [number, FPose][] = [];
	let s = 1;
	for (let t = GRAB + 0.8; t < LEN - 0.4; t += 0.75, s = -s) {
		const hard = t > 55.6 && t < 57.0;
		const looks = t > 59.0 && t < 60.6; // Кислота смотрит на 1DEX1 — уговор
		kk.push([t, {...PINNED, twist: s * (hard ? 0.42 : looks ? 0.06 : 0.2), lean: hard ? 0.16 : -0.06 + 0.06 * s, hy: looks ? 0.15 : s * 0.25, hp: looks ? -0.05 : PINNED.hp}]);
		if (t < 59.4) dk.push([t + 0.08, {...HOLD, twist: -s * (hard ? 0.24 : 0.1), lean: hard ? 0.24 : 0.14}]);
		else if (t > 62.6) dk.push([t + 0.08, {...HOLD, twist: -s * 0.08, hy: 0.3, hp: 0.02}]);
	}
	// Дедлонели поворачивает голову к 1DEX1 и кричит
	dk.push([59.8, {...HOLD, hy: 0.35, hp: 0.05}], [61.4, {...HOLD, hy: 0.4, hp: -0.12, lean: 0.2}], [62.2, {...HOLD, hy: 0.38, hp: -0.18, lean: 0.22}]);
	for (const [t, p] of dk.sort((x, y) => x[0] - y[0])) dead.key(t, p, 'io');
	for (const [t, p] of kk) kis.key(t, p, 'io');
	for (const t of [55.8, 56.5, 58.6]) st.sound(t, 'step/snow3', 0.5);

	// ================= Bloodu и Ассасин =================
	goTo(asn, 26.6, 27.6, v3(4.0, 0, -0.6));
	goTo(asn, 27.6, 28.5, v3(0.0, 0, -0.4), {face: NORTH});
	goTo(bl, 27.9, 28.5, v3(0.0, 0, -3.0), {face: SOUTH});
	st.clash(asn, bl, 29.3, {style: 'thrust'});
	st.clash(bl, asn, 30.15, {style: 'h'});
	st.hit(asn, bl, 31.0, {style: 'h', knock: 0.35});
	st.clash(bl, asn, 32.0, {style: 'o', big: true});
	st.clash(asn, bl, 32.9, {style: 'h'});
	st.hit(bl, asn, 33.8, {style: 'h'});
	st.clash(asn, bl, 34.8, {style: 'thrust'});
	st.kill(bl, asn, 35.9, {style: 'h', crit: true, slow: 0.5, fall: 'side'});
	// дышит; смотрит на 1DEX1, который стоит в стороне
	bl.key(37.3, PANT, 'io');
	const BLs = v3(0.0, 0, -2.5);
	turn(bl, 38.2, 38.8, faceTo(BLs, ME_WATCH));
	bl.key(39.2, {...PANT, hp: 0.05}, 'io');
	turn(bl, 41.6, 42.2, faceTo(BLs, v3(4.5, 0, -8.6)));
	walkPath(bl, 55.0, [[57.4, BL_END]], {arms: PANT, face: faceTo(BL_END, K_PIN)});
	bl.key(58.0, {...PANT, lean: 0.12, hp: 0.0}, 'io');
	bl.key(63.2, {...PANT, lean: 0.12, hp: 0.0, hy: -0.35}, 'io');

	// ---- 1DEX1 идёт к ним, меч загорается
	me.key(54.2, {...LOW, hp: 0.12}, 'io').hold(62.2);
	walkPath(me, 62.4, [[66.0, ME_END]], {arms: LOW, face: EAST});
	for (let t = 62.6, i = 0; t < 66.0; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.4);
	me.key(67.1, THRUST_WIND, 'io');
	const tip = (t: number) => weaponSeg(me.a, t)[1];
	st.burst(() => [66.4, 66.8, 67.2, 67.6].map((t, i) => ({t, pos: tip(t), dir: v3(0, 1, 0), kind: 'magic' as const, power: 0.22, seed: 9200 + i})));

	// ветер
	for (const [t, n, v] of [
		[0.1, 2, 0.6],
		[11, 3, 0.45],
		[22, 4, 0.45],
		[33, 2, 0.45],
		[44, 3, 0.5],
		[55, 4, 0.55],
		[63, 2, 0.6],
	] as const)
		st.sound(t, `ambient/nether/soulsand_valley/wind${n}`, v);

	const b = st.build(LEN);
	const hd = (p: Puppet) => (t: number) => headAt(p.a, t);
	const hMe = hd(me);
	const hBl = hd(bl);
	const hDead = hd(dead);
	const hKis = hd(kis);
	const shots = cuts(b, LEN, [
		// метель: постамент, на краю яруса Дедлонели, внизу 1DEX1 и Bloodu
		[0, fixed(v3(6, 2.2, 6), v3(5.2, 2.0, 4.6), v3(0.8, 2.2, -12.6), v3(0.8, 2.1, -13.0), 44)],
		// лицо Дедлонели в крови
		[3.2, actor(dead.a, [2.2, -0.9, -0.3], [1.9, -0.8, -0.35], 34, 'head')],
		// силуэты в метели
		[5.4, fixed(v3(7.0, 1.3, 1.5), v3(7.6, 1.3, 1.0), v3(18.5, 1.6, -6.0), v3(15.0, 1.6, -6.5), 40)],
		// Кислота впереди
		[7.4, actor(kis.a, [2.6, 0.5, -0.2], [2.3, 0.45, -0.2], 34, 'head')],
		// наши оборачиваются
		[8.8, fixed(v3(2.6, 1.9, -6.2), v3(2.3, 1.85, -6.3), v3(-2.4, 1.8, -7.6), v3(-2.4, 1.8, -7.6), 40)],
		// Дедлонели спрыгивает
		[9.6, fixed(v3(4.6, 1.5, -4.4), v3(4.3, 1.4, -4.8), v3(1.9, 1.4, -11.5), v3(2.1, 0.9, -9.8), 44)],
		// толпа бежит на нас
		[10.8, fixed(v3(-3.4, 0.55, -0.6), v3(-2.9, 0.6, -0.9), v3(9, 1.5, -5.6), v3(5, 1.4, -5.4), 48)],
		[12.4, pair(bl.a, sam.a, {from: [0.3, 3.4, 0.6], to: [-0.2, 3.1, 0.5], fov: 42})],
		[14.0, pair(me.a, wolf.a, {from: [-0.6, -3.0, 0.4], to: [-0.4, -2.8, 0.35], fov: 40})],
		[15.2, pair(dead.a, kis.a, {from: [0.3, -3.0, 0.6], to: [-0.3, -2.8, 0.55], fov: 40})],
		// сверху: бой в метели
		[16.6, fixed(v3(4.5, 4.6, 3.0), v3(3.8, 4.4, 2.4), v3(1.0, 0.8, -6), v3(1.0, 0.8, -6), 46)],
		[17.8, pair(bl.a, ronin.a, {from: [-0.4, -3.2, 0.5], to: [0.2, -3.0, 0.4], fov: 40})],
		[19.4, pair(dead.a, kis.a, {from: [-2.5, 1.3, 0.6], to: [-2.3, 1.2, 0.55], lookK: 0.85, fov: 36})],
		[20.4, pair(bl.a, ronin.a, {from: [0.6, 2.6, 0.2], to: [0.4, 2.4, 0.15], fov: 38})],
		[21.0, pair(me.a, psy.a, {from: [0.2, 3.0, 0.3], to: [0.0, 2.8, 0.3], fov: 40})],
		[22.3, pair(dead.a, kis.a, {from: [0.4, 3.4, 0.6], to: [0.0, 3.2, 0.5], fov: 42})],
		// 1DEX1 отходит
		[23.9, fn((t) => cam(v3(-6.4, 2.0, -4.6), hMe(t), 34))],
		[24.6, pair(bl.a, rea.a, {from: [0.2, 3.4, 0.5], to: [-0.2, 3.2, 0.5], fov: 42})],
		[26.0, pair(dead.a, kis.a, {from: [-0.4, -2.8, 0.3], to: [-0.3, -2.6, 0.3], fov: 40})],
		[26.7, pair(bl.a, rea.a, {from: [0.8, -2.6, 0.1], to: [0.6, -2.4, 0.1], fov: 38})],
		// Дедлонели на колене, Кислота обходит
		[27.6, fixed(v3(-0.2, 1.0, -6.4), v3(0.0, 1.0, -6.5), v3(3.4, 1.0, -9.6), v3(3.6, 1.1, -9.8), 40)],
		[29.0, pair(bl.a, asn.a, {from: [0.2, 3.2, 0.5], to: [-0.2, 3.0, 0.45], fov: 42})],
		[30.1, pair(dead.a, kis.a, {from: [0.3, 3.0, 0.5], to: [0.0, 2.8, 0.45], fov: 40})],
		// 1DEX1 смотрит
		[31.6, fn((t) => cam(v3(-1.6, 2.1, -7.4), hMe(t), 32))],
		[32.6, pair(bl.a, asn.a, {from: [-0.3, -3.0, 0.4], to: [0.1, -2.8, 0.4], fov: 40})],
		[33.6, fixed(v3(8.6, 2.6, -3.0), v3(8.2, 2.5, -3.4), v3(3.6, 1.2, -9.0), v3(3.8, 1.2, -9.0), 40)],
		[35.0, pair(dead.a, kis.a, {from: [0.3, 3.2, 0.5], to: [-0.2, 3.0, 0.45], fov: 40})],
		[35.6, pair(bl.a, asn.a, {from: [0.4, 2.6, 0.2], to: [0.3, 2.4, 0.15], fov: 38})],
		[36.8, pair(dead.a, kis.a, {from: [-2.4, 1.4, 0.6], to: [-2.2, 1.3, 0.5], lookK: 0.85, fov: 36})],
		// наотмашь — Кислота в снег
		[38.4, fixed(v3(9.6, 0.8, -9.0), v3(9.4, 0.8, -8.9), v3(4.2, 1.0, -8.6), v3(6.2, 0.5, -8.4), 42)],
		// Bloodu переводит дух и смотрит на 1DEX1
		[39.6, fn((t) => cam(v3(1.6, 2.0, -5.0), hBl(t), 32))],
		[40.8, fn((t) => cam(v3(-1.4, 2.1, -6.0), hMe(t), 30))],
		[41.6, pair(dead.a, kis.a, {from: [0.2, -3.2, 0.5], to: [0.0, -3.0, 0.5], fov: 42})],
		[42.2, pair(dead.a, kis.a, {from: [0.0, 2.8, 0.1], to: [0.0, 2.6, 0.1], fov: 40})],
		[44.0, pair(dead.a, kis.a, {from: [-0.6, 2.4, -0.4], to: [-0.5, 2.3, -0.4], lookK: 0.3, fov: 38})],
		// на колене, в крови
		[45.0, fn((t) => cam(v3(5.4, 1.35, -6.7), hDead(t), 34))],
		// Кислота ухмыляется над ним
		[46.2, fn((t) => cam(v3(6.2, 1.9, -6.4), hKis(t), 34))],
		// рывок к ступеням
		[47.3, fixed(v3(0.2, 1.6, -4.0), v3(0.4, 1.7, -4.3), v3(2.6, 0.9, -9.8), v3(1.6, 1.6, -11.4), 44)],
		[48.6, fixed(v3(5.8, 2.0, -7.0), v3(5.6, 2.0, -7.1), v3(1.8, 1.2, -10.8), v3(2.6, 0.6, -9.6), 42)],
		[49.6, fixed(v3(3.4, 4.2, -5.6), v3(3.3, 4.0, -5.8), v3(3.2, 0.3, -9.4), v3(3.1, 0.4, -9.5), 46)],
		[50.8, pair(kis.a, dead.a, {from: [0.2, 2.8, 0.4], to: [0.0, 2.6, 0.4], fov: 40})],
		// бежит — схватил
		[52.6, fixed(v3(-1.4, 1.6, -4.6), v3(-1.2, 1.6, -4.8), v3(2.8, 1.3, -8.6), v3(1.7, 1.3, -7.8), 40)],
		[53.9, fixed(v3(-0.9, 1.75, -7.3), v3(-0.8, 1.75, -7.35), v3(1.5, 1.9, -7.8), v3(1.5, 1.9, -7.8), 36)],
		[55.4, fn((t) => cam(v3(0.2, 2.2, -5.6), hDead(t), 30))],
		// вырывается; за ними постамент и ПК
		[56.6, fixed(v3(-3.4, 2.4, -3.6), v3(-3.1, 2.35, -3.9), v3(1.6, 1.8, -8.4), v3(1.6, 1.8, -8.6), 40)],
		// из-за плеча 1DEX1
		[57.8, fixed(v3(-6.4, 2.6, -5.6), v3(-6.2, 2.6, -5.7), v3(1.6, 1.9, -7.8), v3(1.6, 1.9, -7.8), 30)],
		[58.8, fn((t) => cam(v3(0.8, 2.1, -4.6), hBl(t), 32))],
		// Кислота смотрит на 1DEX1
		[59.8, fn((t) => cam(v3(-0.4, 1.9, -8.6), hKis(t), 30))],
		[60.6, fixed(v3(-2.4, 2.2, -7.1), v3(-2.3, 2.2, -7.15), v3(1.6, 1.95, -7.8), v3(1.6, 1.95, -7.8), 26)],
		// «1DEX1, бей его!»
		[61.4, fn((t) => cam(v3(0.4, 2.1, -5.9), hDead(t), 28))],
		// идёт к ним
		[63.0, fn((t) => cam(hMe(t).add(v3(1.3, 0.05, 1.8)), hMe(t), 34))],
		[64.8, fn((t) => cam(v3(0.8, 2.1, -4.6), hBl(t), 34))],
		// снизу: меч поднимается, загорается
		[65.6, fixed(v3(0.3, 1.2, -10.4), v3(0.25, 1.15, -10.5), v3(0.0, 2.0, -7.75), v3(0.0, 2.3, -7.75), 40)],
	]);
	return scene('p2-storm', LEN, b, {shots, mood: () => NIGHT2({snow: 1.8, aurora: 0.1, fog: 10}), hide: hideSet(mem)});
})();
