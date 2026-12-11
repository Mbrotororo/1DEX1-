import {FALL_BACK, FALL_FWD, KNEEL, PIERCED, RECOIL, THRUST, THRUST_WIND} from '../anim';
import {headAt, hitBurst, placeAt, poseAt, weaponSeg, type Actor} from '../stage';
import {Stage, faceTo, v3, who, type Puppet} from '../film/kit';
import {cam, cuts, fixed, fn} from '../film/common';
import {scene} from '../film/scene';
import {NIGHT2, hideSet, memorial, turn} from './common';
import {BL_END, D_PIN, HOLD, K_PIN, LOW, ME_END, PANT, PINNED, sStorm} from './sStorm';

// 10. Предательство (6:20–6:50). Метель. Дедлонели держит Кислоту, 1DEX1 с горящим
// мечом перед ними. Слоу-мо: один выпад — клинок проходит сквозь Кислоту в
// Дедлонели. Дедлонели падает навзничь. Кислота на коленях поднимает голову:
// «Мы же договорились…» — и падает лицом в снег. 1DEX1 оборачивается: на него смотрит Bloodu.

const EAST = Math.PI / 2;
const WEST = -Math.PI / 2;

export const STRIKE = 4.0;
export const sBetray = (() => {
	const st = new Stage();
	const LEN = 30;
	const mem = memorial(st);

	// тела FunTime лежат, где упали в штурме
	for (const a of sStorm.actors)
		if (['samurai', 'wolf', 'ronin', 'reaper', 'assassin', 'psycho'].includes(a.def.id)) {
			const end = sStorm.len + 5;
			const pl = placeAt(a, end);
			const body: Actor = {...a, pos: pl.pos.clone(), facing: pl.facing, path: undefined, keys: [{t: 0, p: poseAt(a, end)}], hits: [], drop: {t: -10}, deadAt: -10};
			st.extra.push(body);
		}

	const me = st.add('me', ME_END.clone(), EAST, THRUST_WIND);
	const KIS = {...who('kislota'), id: 'kislota_p2', right: 'dagger' as const};
	const kis = st.add(KIS, K_PIN.clone(), WEST, PINNED);
	kis.a.blood = [
		{t: 0, level: 0.85},
		{t: STRIKE, level: 1},
	];
	const dead = st.add('deadlonely', D_PIN.clone(), WEST, {...HOLD, hy: 0.38, hp: -0.1});
	dead.a.blood = [
		{t: 0, level: 0.97},
		{t: STRIKE, level: 1},
	];
	const bl = st.add({...who('bloodu'), left: 'bow'}, BL_END.clone(), faceTo(BL_END, K_PIN), PANT);
	bl.a.blood = [{t: 0, level: 0.4}];

	// ---- меч горит; Кислота и Дедлонели смотрят на него
	me.key(1.2, {...THRUST_WIND, lean: 0.08}, 'io')
		.key(2.6, {...THRUST_WIND, lean: 0.12, hp: 0.05}, 'io')
		.key(3.55, THRUST_WIND, 'io');
	kis
		.key(1.0, {...PINNED, hy: 0.1, hp: -0.05, twist: 0.12}, 'io')
		.key(2.0, {...PINNED, hy: 0.12, hp: -0.08, twist: -0.1}, 'io')
		.key(3.0, {...PINNED, hy: 0.0, hp: -0.12}, 'io')
		.key(3.6, {...PINNED, hy: 0.0, hp: -0.15, lean: -0.1}, 'io');
	dead
		.key(1.4, {...HOLD, hy: 0.3, hp: 0.0}, 'io')
		.key(2.8, {...HOLD, hy: 0.12, hp: 0.05}, 'io')
		.key(3.6, {...HOLD, hy: 0.05, hp: 0.1}, 'io');
	const tip = (t: number) => weaponSeg(me.a, t)[1];
	st.burst(() => [0.3, 0.8, 1.3, 1.8, 2.3, 2.8, 3.3].map((t, i) => ({t, pos: tip(t), dir: v3(0, 1, 0), kind: 'magic' as const, power: 0.25, seed: 9300 + i})));

	// ---- выпад: сквозь обоих (сильное замедление)
	me.step(0.45);
	me.key(STRIKE, THRUST, 'in');
	st.slow(STRIKE - 0.12, 3.2, 0.12);
	kis.hit(STRIKE);
	dead.hit(STRIKE + 0.03);
	kis.key(STRIKE + 0.12, {...PIERCED, hy: 0, hp: -0.25}, 'out');
	dead.key(STRIKE + 0.12, {...HOLD, lean: -0.1, hp: -0.2, hy: 0.05, aRf: 1.1, aLf: 0.9}, 'out');
	st.burst(() => [...hitBurst(me.a, kis.a, STRIKE, 'armor', 0.55, undefined, 1.5), ...hitBurst(me.a, dead.a, STRIKE + 0.03, 'armor', 0.95, undefined, 1.3)]);
	st.burst(() => [STRIKE + 0.05, STRIKE + 0.2].map((t, i) => ({t, pos: tip(t), dir: v3(1, 0.3, 0), kind: 'magic' as const, power: 0.5, seed: 9320 + i})));
	st.sound(STRIKE - 0.05, 'entity/player/attack/sweep3', 0.7);
	st.sound(STRIKE, 'entity/player/attack/crit1', 1);
	st.sound(STRIKE + 0.02, 'damage/hit1', 1);
	st.sound(STRIKE + 0.04, 'damage/hit3', 0.9);
	st.shake(STRIKE, 1.1, 0.6);

	// ---- вынимает меч
	me.hold(4.9);
	me.step(-0.45);
	me.key(5.5, {...RECOIL, z: -0.1}, 'out').key(6.2, {...LOW, hp: 0.3}, 'io');
	st.sound(5.3, 'entity/player/attack/sweep5', 0.5);
	// Дедлонели отпускает его и падает навзничь
	dead.key(5.2, {...PIERCED, hp: -0.3}, 'io').key(6.1, FALL_BACK, 'in');
	dead.a.drop = {t: 5.4};
	dead.a.deadAt = 5.4;
	st.sound(6.1, 'damage/fallbig', 0.9);
	st.sound(6.1, 'dig/snow3', 0.9);
	// Кислота оседает на колени
	kis.key(5.4, {...PIERCED, hp: 0.2, lean: 0.2}, 'io').key(6.3, {...KNEEL, hp: 0.45, lean: 0.3, aRf: 0.4, eR: 1.2, aLf: 0.5, eL: 1.3}, 'io');
	st.sound(6.3, 'step/snow2', 0.7);
	// «Мы же договорились…» — поднимает голову к нему
	kis
		.hold(9.0)
		.key(9.9, {...KNEEL, hp: -0.35, lean: 0.12, aRf: 0.4, eR: 1.2, aLf: 0.5, eL: 1.3}, 'io')
		.hold(12.6)
		.key(13.2, {...KNEEL, hp: 0.2, lean: 0.35, aRf: 0.3, eR: 0.9, aLf: 0.3, eL: 0.9}, 'io')
		.key(14.0, {...FALL_FWD, z: 0.05}, 'in');
	kis.a.drop = {t: 13.5};
	kis.a.deadAt = 13.3;
	st.sound(14.0, 'damage/fallbig', 0.8);
	st.sound(14.0, 'dig/snow2', 0.9);
	me.hold(9.4)
		.key(10.2, {...LOW, hp: 0.4}, 'io')
		.hold(14.0)
		.key(14.6, {...LOW, hp: 0.15}, 'io');

	// ---- 1DEX1 оборачивается: Bloodu видел всё
	bl.key(STRIKE + 0.1, {...PANT, lean: -0.05, hp: -0.1}, 'out');
	bl.key(6.4, {...PANT, lean: 0.05, hp: 0.0}, 'io').hold(16.0);
	const ME2 = v3(0.0, 0, -7.75);
	turn(me, 15.4, 16.4, faceTo(ME2, BL_END));
	me.key(16.6, LOW, 'io');
	// Bloodu выпрямляется; лук в левой руке
	bl.key(17.6, {...LOW, aLf: 0.55, aLo: 0.12, eL: 0.6, wpL: 1.2}, 'io').hold(26.0);

	// ветер
	st.sound(0.1, 'ambient/nether/soulsand_valley/wind4', 0.5);
	st.sound(9.0, 'ambient/nether/soulsand_valley/wind2', 0.45);
	st.sound(19.0, 'ambient/nether/soulsand_valley/wind3', 0.5);

	const b = st.build(LEN);
	const hd = (p: Puppet) => (t: number) => headAt(p.a, t);
	const hMe = hd(me);
	const hBl = hd(bl);
	const hDead = hd(dead);
	const hKis = hd(kis);
	const shots = cuts(b, LEN, [
		// меч поднят и горит
		[0, fn((t) => cam(v3(-0.6, 2.4, -9.6), hMe(t), 36))],
		// Кислота смотрит на 1DEX1
		[1.4, fn((t) => cam(v3(-0.2, 1.8, -9.0), hKis(t), 30))],
		// Дедлонели: «бей!»
		[2.4, fn((t) => cam(v3(0.4, 2.1, -5.9), hDead(t), 30))],
		// сбоку: все трое
		[3.2, fixed(v3(1.4, 1.7, -4.2), v3(1.35, 1.65, -4.4), v3(0.9, 1.6, -7.8), v3(0.9, 1.55, -7.8), 40)],
		// слоу-мо: клинок входит
		[STRIKE - 0.12, fixed(v3(0.9, 1.05, -5.9), v3(0.95, 1.05, -6.0), v3(1.3, 1.45, -7.8), v3(1.4, 1.45, -7.8), 36)],
		// острие выходит из спины Дедлонели
		[STRIKE + 0.04, fixed(v3(3.7, 1.7, -7.0), v3(3.6, 1.65, -7.05), v3(2.0, 1.5, -7.8), v3(2.0, 1.5, -7.8), 38)],
		// лицо Дедлонели
		[STRIKE + 0.12, fn((t) => cam(v3(0.9, 2.1, -6.4), hDead(t), 30))],
		// Bloodu видит
		[STRIKE + 0.2, fn((t) => cam(v3(0.6, 2.2, -4.6), hBl(t), 30))],
		// лицо 1DEX1
		[STRIKE + 0.28, fn((t) => cam(v3(1.1, 2.0, -6.4), hMe(t), 32))],
		// вынимает меч
		[4.7, fixed(v3(-1.6, 1.6, -4.4), v3(-1.5, 1.6, -4.5), v3(1.2, 1.4, -7.8), v3(1.2, 1.2, -7.8), 42)],
		// Дедлонели падает навзничь
		[5.6, fixed(v3(3.4, 0.7, -5.2), v3(3.3, 0.7, -5.3), v3(2.4, 0.9, -8.0), v3(2.6, 0.5, -8.0), 42)],
		// сверху: Кислота на коленях перед ним
		[7.0, fixed(v3(-0.8, 3.2, -5.8), v3(-0.7, 3.1, -5.9), v3(1.2, 1.0, -7.8), v3(1.2, 1.0, -7.8), 40)],
		// поднимает голову
		[8.6, fn((t) => cam(v3(0.9, 1.1, -6.5), hKis(t), 34))],
		// «Мы же договорились…»
		[10.4, fn((t) => cam(v3(0.6, 1.25, -9.0), hKis(t), 30))],
		// снизу, его глазами: 1DEX1
		[12.2, fn((t) => cam(v3(2.2, 1.25, -8.5), hMe(t), 32))],
		// падает лицом в снег
		[13.2, fixed(v3(-1.4, 2.0, -10.2), v3(-1.3, 2.0, -10.1), v3(1.0, 0.6, -7.8), v3(1.1, 0.5, -7.8), 40)],
		// стоит между телами — оборачивается
		[14.8, fixed(v3(3.2, 1.6, -9.6), v3(3.0, 1.6, -9.4), v3(0.4, 1.9, -7.6), v3(0.3, 1.9, -7.4), 38)],
		// Bloodu
		[16.6, fn((t) => cam(v3(-0.2, 2.1, -4.8), hBl(t), 28))],
		// 1DEX1 смотрит на него
		[18.4, fn((t) => cam(v3(0.1, 2.0, -5.7), hMe(t), 30))],
		// сбоку: друг напротив друга
		[20.0, fixed(v3(5.2, 1.8, -5.2), v3(5.0, 1.8, -5.0), v3(-0.3, 1.5, -5.4), v3(-0.3, 1.5, -5.4), 40)],
		[22.6, fixed(v3(-0.8, 2.1, -5.4), v3(-0.75, 2.1, -5.0), v3(-0.6, 2.0, -3.0), v3(-0.6, 2.0, -3.0), 30)],
		// кран: метель, два тела, они друг напротив друга
		[24.6, fixed(v3(-6, 3, 2), v3(-8, 9, 6), v3(0, 1.5, -6), v3(0, 2, -8), 44)],
	]);
	return scene('p2-betray', LEN, b, {shots, mood: () => NIGHT2({snow: 1.6, aurora: 0.1, fog: 9}), hide: hideSet(mem)});
})();
