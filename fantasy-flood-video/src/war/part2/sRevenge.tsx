import {BOW_AIM, BOW_DOWN, DODGE, FALL_BACK, HURT, KNEEL, SLASH_H, WIND_H} from '../anim';
import {chestAt, headAt} from '../stage';
import {Stage, faceTo, v3, who, type Puppet} from '../film/kit';
import {cam, chase, cuts, fixed, fn, goTo, pair} from '../film/common';
import type {Flight} from '../film/fx';
import {scene} from '../film/scene';
import {NIGHT2, bodiesFrom, hideSet, memorial, slide, walkPath} from './common';
import {sBetray} from './sBetray';
import {BL_END, LOW, PANT, sStorm} from './sStorm';

// 11. Месть (6:50–7:35). Bloodu поднимает лук SMYRF: «За Дедлонели.» — стрела.
// 1DEX1 разрубает её в воздухе. Дуэль в метели: зачарованный меч против красного.
// 1DEX1 сбивает Bloodu с ног, но тот встаёт; последний выпад — Bloodu уходит в
// сторону и бьёт. 1DEX1 падает. Bloodu подходит к телу Дедлонели и опускается рядом на колено.

const SOUTH = 0;
const NORTH = Math.PI;
const EAST = Math.PI / 2;
const WEST = -Math.PI / 2;

const ME0 = v3(0.0, 0, -7.75);

export const sRevenge = (() => {
	const st = new Stage();
	const LEN = 45;
	const mem = memorial(st);
	bodiesFrom(st, sStorm, ['samurai', 'wolf', 'ronin', 'reaper', 'assassin', 'psycho']);
	bodiesFrom(st, sBetray, ['kislota_p2', 'deadlonely']);

	const me = st.add('me', ME0.clone(), faceTo(ME0, BL_END), LOW);
	me.a.blood = [
		{t: 0, level: 0},
		{t: 14.5, level: 0.25},
		{t: 20.4, level: 0.45},
	];
	const bl = st.add({...who('bloodu'), left: 'bow'}, BL_END.clone(), faceTo(BL_END, ME0), {...LOW, aLf: 0.55, aLo: 0.12, eL: 0.6, wpL: 1.2});
	bl.a.blood = [
		{t: 0, level: 0.4},
		{t: 12.6, level: 0.5},
		{t: 27.2, level: 0.6},
	];

	// ---- лук SMYRF: «За Дедлонели.» (6.0) — выстрел
	const REL = 6.8;
	const HITT = 7.05;
	bl.a.swaps = [
		{t: 2.4, right: null},
		{t: 7.9, right: 'blood_sword'},
	];
	bl.key(1.6, {...BOW_DOWN, hp: 0.05}, 'io')
		.key(3.0, BOW_AIM, 'out')
		.hold(REL)
		.key(REL + 0.3, BOW_DOWN, 'out');
	st.sound(REL, 'random/bow', 0.9);
	// 1DEX1 разрубает стрелу
	me.key(3.4, {...LOW, hp: 0.05}, 'io')
		.key(6.4, me.guard, 'io')
		.key(HITT - 0.25, WIND_H, 'out')
		.key(HITT, SLASH_H, 'in')
		.key(HITT + 0.55, me.guard, 'io');
	st.slow(HITT - 0.3, 0.7, 0.25);
	const cut = () => chestAt(me.a, HITT).add(v3(-0.1, 0.25, 0.75));
	st.burst(() => [{t: HITT, pos: cut(), dir: v3(0.4, 0.5, 1).normalize(), kind: 'clash', power: 1.1, seed: 9401}]);
	st.sound(HITT, 'block/chain/break1', 0.8, 1.3);
	st.sound(HITT, 'entity/player/attack/strong1', 0.7);

	// ================= дуэль =================
	const A = v3(-1.2, 0, -6.3); // 1DEX1
	const B = v3(-1.2, 0, -3.7); // Bloodu
	goTo(me, 8.4, 9.2, A, {face: SOUTH});
	goTo(bl, 8.2, 9.2, B, {face: NORTH});
	for (let t = 8.5, i = 0; t < 9.2; t += 0.19, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.5);
	st.clash(bl, me, 10.0, {style: 'h', big: true});
	st.clash(me, bl, 10.85, {style: 'o'});
	st.clash(bl, me, 11.7, {style: 'thrust'});
	st.hit(me, bl, 12.6, {style: 'h', knock: 0.4});
	st.clash(bl, me, 13.6, {style: 'o', big: true, slow: 0.4});
	st.hit(bl, me, 14.5, {style: 'h', knock: 0.4});
	// ходят по кругу
	const A2 = v3(-2.5, 0, -5.0);
	const B2 = v3(0.1, 0, -5.0);
	goTo(me, 15.4, 16.9, A2, {face: EAST, walk: true});
	goTo(bl, 15.4, 16.9, B2, {face: WEST, walk: true});
	st.clash(me, bl, 17.8, {style: 'h'});
	st.clash(bl, me, 18.65, {style: 'o'});
	st.dodge(me, bl, 19.5, DODGE);
	st.hit(bl, me, 20.4, {style: 'o', knock: 0.35});
	st.clash(me, bl, 21.4, {style: 'h', big: true});
	// 1DEX1 сбивает его с ног (замедление)
	me.key(21.95, WIND_H, 'out').key(22.3, SLASH_H, 'in').key(22.8, me.guard, 'io');
	bl.hit(22.3);
	const BF = v3(1.5, 0, -5.0);
	slide(bl, 22.3, 22.9, BF, {e: 'in', face: WEST});
	bl.key(22.45, {...HURT, air: 1}, 'out').key(22.9, FALL_BACK, 'in');
	st.slow(22.15, 0.6, 0.3);
	st.shake(22.9, 0.6);
	st.sound(22.3, 'damage/hit3', 1);
	st.sound(22.9, 'damage/fallbig', 0.9);
	st.burst(() => [{t: 22.3, pos: chestAt(bl.a, 22.3), dir: v3(1, 0.5, 0), kind: 'clash', power: 1, seed: 9402}]);
	// идёт добить — Bloodu встаёт и принимает удар
	goTo(me, 23.1, 23.9, v3(-1.0, 0, -5.0), {face: EAST, walk: true});
	bl.hold(23.6).key(24.1, KNEEL, 'io').key(24.5, bl.guard, 'out');
	const A3 = v3(-0.9, 0, -5.2);
	const B3 = v3(1.6, 0, -5.2);
	goTo(me, 24.9, 25.3, A3, {face: EAST, walk: true});
	goTo(bl, 24.9, 25.3, B3, {face: WEST, walk: true});
	st.clash(me, bl, 26.0, {style: 'o', big: true});
	st.clash(bl, me, 26.85, {style: 'h'});
	st.hit(me, bl, 27.7, {style: 'h', knock: 0.3});
	st.clash(bl, me, 28.7, {style: 'o', big: true});
	// последний выпад: Bloodu уходит в сторону — и бьёт
	st.dodge(me, bl, 29.7, DODGE, {style: 'thrust', slow: 0.6});
	const KILL = 30.6;
	st.kill(bl, me, KILL, {style: 'h', crit: true, slow: 0.9, fall: 'fwd'});

	// ---- над телом
	bl.key(31.8, PANT, 'io')
		.key(32.6, {...PANT, hp: 0.45, lean: 0.3}, 'io')
		.hold(34.0);
	// Дедлонели лежит навзничь у постамента — подходит и встаёт рядом на колено
	const DK = v3(3.5, 0, -6.8);
	walkPath(bl, 34.4, [[37.0, DK]], {arms: PANT, face: NORTH});
	for (let t = 34.6, i = 0; t < 37.0; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	bl.a.swaps!.push({t: 37.2, right: null});
	bl.key(37.8, {...KNEEL, hp: 0.5, lean: 0.3}, 'io')
		.key(38.8, {...KNEEL, hp: 0.6, lean: 0.38, aRf: 0.95, aRo: -0.1, eR: 0.35}, 'io')
		.hold(LEN);
	st.sound(37.8, 'step/snow2', 0.6);

	// ветер
	st.sound(0.1, 'ambient/nether/soulsand_valley/wind1', 0.45);
	st.sound(15, 'ambient/nether/soulsand_valley/wind3', 0.45);
	st.sound(31, 'ambient/nether/soulsand_valley/wind2', 0.5);

	const b = st.build(LEN);
	const arrowHit = (() => {
		const c = chestAt(me.a, HITT).add(v3(-0.1, 0.25, 0.75));
		return c;
	})();
	const arrow: Flight = {kind: 'arrow', t0: REL, t1: HITT, from: chestAt(bl.a, REL).add(v3(0, 0.15, 0)), to: arrowHit, stay: 0};
	// половинки стрелы падают в снег
	const half1: Flight = {kind: 'arrow', t0: HITT, t1: HITT + 0.45, from: arrowHit, to: v3(1.2, 0.08, -7.0), arc: 0.6, stay: 100};
	const hd = (p: Puppet) => (t: number) => headAt(p.a, t);
	const hMe = hd(me);
	const hBl = hd(bl);
	const shots = cuts(b, LEN, [
		// друг напротив друга; между ними тела
		[0, fixed(v3(5.2, 1.8, -5.2), v3(5.0, 1.8, -5.0), v3(-0.3, 1.5, -5.4), v3(-0.3, 1.5, -5.4), 40)],
		// Bloodu поднимает лук
		[1.6, fn((t) => cam(v3(-0.4, 2.1, -5.5), hBl(t), 36))],
		[3.0, fixed(v3(-3.2, 1.0, -2.6), v3(-3.1, 1.0, -2.7), v3(-0.6, 1.9, -3.2), v3(-0.6, 1.95, -3.2), 38)],
		// 1DEX1 ждёт
		[4.4, fn((t) => cam(v3(-0.25, 2.0, -5.8), hMe(t), 30))],
		// из-за плеча Bloodu: «За Дедлонели.»
		[5.4, fixed(v3(-0.1, 2.3, -2.1), v3(-0.1, 2.3, -2.2), v3(0.0, 2.0, -7.75), v3(0.0, 2.0, -7.75), 30)],
		// стрела
		[REL + 0.02, chase(arrow, 1.1, 0.3, 0.55, 50)],
		// разрубил
		[HITT - 0.12, fixed(v3(1.6, 1.8, -6.4), v3(1.55, 1.8, -6.45), v3(0.0, 1.9, -7.3), v3(0.0, 1.9, -7.3), 36)],
		// сходятся
		[8.0, fixed(v3(-5.6, 0.7, -5.0), v3(-5.2, 0.75, -5.0), v3(-1.2, 1.3, -5.0), v3(-1.2, 1.3, -5.0), 44)],
		[9.6, pair(bl.a, me.a, {from: [0.3, -3.2, 0.5], to: [-0.2, -3.0, 0.45], fov: 42})],
		[11.4, pair(me.a, bl.a, {from: [-2.4, 1.3, 0.6], to: [-2.2, 1.2, 0.5], lookK: 0.85, fov: 36})],
		[12.4, pair(bl.a, me.a, {from: [-2.4, -1.3, 0.6], to: [-2.2, -1.2, 0.5], lookK: 0.85, fov: 36})],
		[13.4, pair(bl.a, me.a, {from: [0.0, -2.8, 0.1], to: [0.0, -2.6, 0.1], fov: 40})],
		[14.3, pair(me.a, bl.a, {from: [0.4, -3.0, 0.4], to: [0.2, -2.8, 0.4], fov: 40})],
		// по кругу, сверху
		[15.3, fixed(v3(-5.0, 4.4, -1.0), v3(-4.6, 4.2, -1.4), v3(-1.2, 0.8, -5.0), v3(-1.2, 0.8, -5.0), 44)],
		[17.4, pair(me.a, bl.a, {from: [0.3, 3.2, 0.5], to: [-0.2, 3.0, 0.45], fov: 42})],
		[19.2, pair(bl.a, me.a, {from: [-2.4, 1.2, 0.6], to: [-2.2, 1.1, 0.5], lookK: 0.8, fov: 36})],
		[20.2, pair(me.a, bl.a, {from: [0.3, -3.0, 0.4], to: [0.1, -2.8, 0.4], fov: 40})],
		// сбил с ног
		[21.2, fixed(v3(-1.0, 0.8, -1.6), v3(-1.0, 0.8, -1.7), v3(-1.0, 1.2, -5.0), v3(0.4, 0.6, -5.0), 42)],
		[23.0, fn((t) => cam(v3(-0.6, 1.4, -2.8), hMe(t), 34))],
		[24.3, pair(me.a, bl.a, {from: [0.2, 2.6, -0.2], to: [0.0, 2.4, -0.2], lookK: 0.6, fov: 40})],
		[25.4, pair(bl.a, me.a, {from: [0.3, -3.2, 0.5], to: [-0.2, -3.0, 0.45], fov: 42})],
		[27.0, pair(me.a, bl.a, {from: [-2.4, 1.3, 0.6], to: [-2.2, 1.2, 0.5], lookK: 0.85, fov: 36})],
		[28.0, pair(bl.a, me.a, {from: [0.2, 3.0, 0.3], to: [0.0, 2.8, 0.3], fov: 40})],
		// уход в сторону и удар
		[29.2, pair(me.a, bl.a, {from: [0.0, -2.6, 0.0], to: [0.0, -2.4, 0.0], fov: 40})],
		[KILL - 0.2, pair(bl.a, me.a, {from: [0.6, 2.4, 0.1], to: [0.4, 2.2, 0.1], fov: 38})],
		// падает
		[31.4, fixed(v3(-2.6, 0.6, -6.8), v3(-2.5, 0.6, -6.7), v3(0.2, 0.6, -5.2), v3(0.0, 0.4, -5.2), 40)],
		// Bloodu над телом
		[33.0, fn((t) => cam(v3(3.4, 2.6, -3.6), hBl(t), 34))],
		// идёт к Дедлонели
		[34.8, fixed(v3(-1.6, 2.2, -1.4), v3(-1.2, 2.2, -1.8), v3(1.6, 1.4, -6.0), v3(2.6, 1.2, -7.0), 40)],
		// на колене рядом с ним
		[37.6, fn((t) => cam(v3(2.2, 1.2, -8.7), hBl(t), 36))],
		// кран вверх: метель, постамент, ПК
		[40.4, fixed(v3(5.5, 2.0, -3.5), v3(7.0, 8.0, 1.0), v3(2.5, 1.0, -7.2), v3(1.5, 3.0, -12.0), 44)],
	]);
	return scene('p2-revenge', LEN, b, {shots, mood: () => NIGHT2({snow: 1.4, aurora: 0.15, fog: 7}), flights: [arrow, half1], hide: hideSet(mem)});
})();
