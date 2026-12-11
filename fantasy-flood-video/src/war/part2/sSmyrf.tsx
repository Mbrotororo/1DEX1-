import {BOW_AIM, BOW_DOWN, CROUCH, DODGE, KNEEL} from '../anim';
import {groundHeight} from '../Battlefield';
import {P, type FPose} from '../rig';
import {chestAt, headAt, weaponSeg} from '../stage';
import {Stage, faceTo, v3, who} from '../film/kit';
import {actor, cam, chase, cuts, fixed, fn, goTo, pair} from '../film/common';
import type {Flight} from '../film/fx';
import {scene} from '../film/scene';
import {CALM, NIGHT2, slide, turn, walkPath} from './common';

// 6. Смерть SMYRF (3:25–4:15): ночь, вдоль кромки леса. SMYRF бежит от Кислоты,
// оборачивается и стреляет — Кислота уходит от стрелы. SMYRF спотыкается, бежит
// дальше. Из-за ели выходит 1DEX1 — SMYRF бросается к нему: «1DEX1! Помоги!»,
// встаёт рядом и показывает на Кислоту. 1DEX1 бьёт его в спину. Кислота подходит
// и смеётся. 1DEX1 смотрит на тело — с меча сыплются фиолетовые искры.

const g = (x: number, z: number) => v3(x, groundHeight(x, z), z);
const NORTH = Math.PI;
const SOUTH = 0;

const PANT: FPose = P({lRo: 0.06, lLo: 0.06, lean: 0.35, hp: 0.1, aRf: 0.15, aRo: 0.14, eR: 0.4, wpR: 1.2, aLf: 0.2, aLo: 0.12, eL: 0.6, wpL: 1.3});
// показывает правой рукой назад, на Кислоту
const POINT: FPose = P({lRo: 0.06, lLo: 0.06, lean: 0.1, hp: -0.05, aRf: 1.65, aRo: 0.05, eR: 0.05, wpR: 1.0, aLf: 0.25, aLo: 0.12, eL: 0.6, wpL: 1.3});
// смеётся: откинулся, руки в стороны
const LAUGH: FPose = P({lRo: 0.08, lLo: 0.08, lean: -0.22, hp: -0.32, aRf: 0.45, aRo: 0.55, eR: 0.9, wpR: 1.2, aLf: 0.45, aLo: 0.55, eL: 0.9, wpL: 1.2});
const LAUGH_B: FPose = {...LAUGH, lean: -0.12, hp: -0.2};
// хлопает по плечу правой рукой
const PAT: FPose = {...CALM, aRf: 1.5, aRo: -0.25, eR: 0.35, wpR: 1.0};

export const sSmyrf = (() => {
	const st = new Stage();
	const LEN = 50;

	const SM0 = g(-35.5, -12);
	const sm = st.add('smyrf', SM0, SOUTH, BOW_DOWN);
	const KIS = {...who('kislota'), id: 'kislota_p2', right: 'dagger' as const};
	const K0 = g(-37, -22);
	const kis = st.add(KIS, K0, SOUTH);
	kis.a.blood = [{t: 0, level: 0.5}];
	const ME0 = g(-39.7, 26.3); // за стволом ели (-39, 25)
	const me = st.add('me', ME0, faceTo(ME0, g(-33, 23.5)), CALM);

	// ---- бежит вдоль кромки леса
	goTo(sm, 0.3, 4.5, g(-34.5, 6), {face: NORTH});
	goTo(kis, 1.5, 6.0, g(-35.5, -2));
	for (let t = 0.5, i = 0; t < 4.5; t += 0.19, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	// оборачивается и стреляет
	const REL = 6.4;
	const HITT = 6.75;
	sm.key(5.2, BOW_AIM, 'out')
		.hold(REL)
		.key(REL + 0.3, BOW_DOWN, 'out');
	st.sound(REL, 'random/bow', 0.9);
	// Кислота уходит от стрелы вбок (замедление)
	kis.key(6.1, kis.guard, 'out');
	slide(kis, 6.5, 6.85, g(-36.6, -2.3), {e: 'out'});
	kis.key(6.6, DODGE, 'out').key(7.2, kis.guard, 'io');
	st.slow(6.45, 0.5, 0.3);
	const arrowTo = g(-36.1, -9).add(v3(0, 0.25, 0));
	// ---- снова бежит; спотыкается, оглядывается
	goTo(sm, 7.2, 11.6, g(-33.5, 16));
	goTo(kis, 7.4, 12.4, g(-34.5, 8.5));
	for (let t = 7.5, i = 0; t < 11.6; t += 0.19, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	sm.key(11.8, {...CROUCH, aRf: 0.9, aLf: 0.9}, 'in')
		.key(12.2, KNEEL, 'io')
		.key(12.7, {...KNEEL, hy: 0.9, hp: -0.1}, 'io')
		.key(13.4, sm.guard, 'out');
	st.sound(11.8, 'dig/snow2', 0.9);
	goTo(sm, 13.6, 16.2, g(-33.0, 23.5));
	sm.key(16.6, PANT, 'io');
	for (let t = 17.0; t < 19.0; t += 0.6) sm.key(t, {...PANT, lean: 0.42}, 'io').key(t + 0.3, PANT, 'io');
	// Кислота уже не бежит — идёт, он знает, что SMYRF никуда не денется
	walkPath(kis, 12.6, [[18.6, g(-34.0, 15.5)]], {face: SOUTH});
	// ---- из-за ели выходит 1DEX1
	walkPath(me, 17.8, [[19.6, g(-37.6, 26.6)]], {face: faceTo(g(-37.6, 26.6), g(-33, 23.5)), arms: CALM});
	me.key(20.3, CALM, 'io');
	turn(sm, 19.2, 19.6, faceTo(g(-33, 23.5), g(-37.6, 26.6)));
	sm.key(19.7, {...sm.guard, lean: 0.05}, 'io')
		.key(20.8, {...sm.guard, hy: -0.9}, 'io')
		.key(21.7, sm.guard, 'io');
	// бежит к нему: «1DEX1! Помоги!» (22.8)
	const SM_AT = g(-36.3, 25.7);
	goTo(sm, 22.0, 23.6, SM_AT, {face: faceTo(SM_AT, g(-37.6, 26.6))});
	sm.key(24.0, PANT, 'io');
	// встаёт рядом и показывает на Кислоту, спиной к 1DEX1
	turn(sm, 24.8, 25.3, faceTo(SM_AT, g(-34.6, 21)));
	sm.key(25.5, POINT, 'io').hold(27.6).key(28.2, PANT, 'io');
	walkPath(kis, 23.0, [[28.6, g(-34.6, 21.0)]], {face: faceTo(g(-34.6, 21), SM_AT)});
	// 1DEX1 подходит сзади вплотную
	walkPath(me, 26.2, [[27.4, g(-37.4, 26.6)]], {face: faceTo(g(-37.4, 26.6), SM_AT), arms: CALM});
	// ---- удар в спину (замедление)
	const KILL = 29.2;
	st.kill(me, sm, KILL, {style: 'thrust', crit: true, slow: 0.9, fall: 'fwd'});
	sm.a.swaps = [{t: KILL + 0.188, left: null, right: 'bow'}]; // лук выпадает в снег
	// Кислота подходит к телу и смеётся
	walkPath(kis, 30.6, [[34.2, g(-35.4, 23.8)]], {face: faceTo(g(-35.4, 23.8), g(-37.4, 26.6))});
	kis.key(34.8, LAUGH, 'out');
	for (let t = 35.1; t < 37.4; t += 0.3) kis.key(t, LAUGH_B, 'io').key(t + 0.15, LAUGH, 'io');
	kis.key(37.8, CALM, 'io');
	// хлопает 1DEX1 по плечу и уходит в темноту
	// обходит тело со стороны головы и встаёт слева от 1DEX1
	const KP = g(-37.55, 25.45);
	walkPath(
		kis,
		37.9,
		[
			[38.6, g(-36.6, 23.9)],
			[39.4, KP],
		],
		{face: faceTo(KP, g(-37.1, 26.3))},
	);
	kis
		.key(39.7, PAT, 'io')
		.key(40.0, {...PAT, aRf: 1.4}, 'io')
		.key(40.3, PAT, 'io')
		.key(40.8, CALM, 'io');
	walkPath(kis, 41.0, [[47.5, g(-33.5, 12)]]);
	// 1DEX1 смотрит на тело; с меча сыплются фиолетовые искры
	me.key(KILL + 1.2, me.guard, 'io')
		.key(KILL + 2.4, {...CALM, hp: 0.45}, 'io')
		.hold(39.0)
		.key(39.4, {...CALM, hy: 0.4}, 'io')
		.key(40.6, {...CALM, hp: 0.5}, 'io');
	const tip = (t: number) => weaponSeg(me.a, t)[1];
	st.burst(() => [42.0, 43.1, 44.3].map((t, i) => ({t, pos: tip(t), dir: v3(0, -1, 0), kind: 'magic' as const, power: 0.5, seed: 6101 + i})));
	// уходит в лес
	walkPath(me, 45.2, [[50, g(-39.2, 34.5)]]);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.4);
	st.sound(20, 'ambient/nether/soulsand_valley/wind1', 0.35);
	st.sound(35, 'ambient/nether/soulsand_valley/wind4', 0.3);

	const b = st.build(LEN);
	const arrow: Flight = {kind: 'arrow', t0: REL, t1: HITT + 0.25, from: chestAt(sm.a, REL).add(v3(0, 0.15, 0)), to: arrowTo, stay: 100};
	const hd = (a: typeof sm.a, s: number) => headAt(a, s);
	const shots = cuts(b, LEN, [
		// SMYRF бежит, спереди
		[0, actor(sm.a, [2.8, 0.6, -0.4], [2.3, 0.5, -0.4], 44, 'head')],
		// за ним — Кислота с кинжалом
		[2.6, actor(kis.a, [3.0, -0.8, -0.3], [2.5, -0.7, -0.3], 42, 'head')],
		// оборачивается и целится: из-за его плеча
		[4.6, fixed(v3(-32.9, 2.1, 8.2), v3(-33.0, 2.05, 8.0), v3(-35.6, 1.5, -2), v3(-35.6, 1.4, -2), 30)],
		[REL + 0.04, chase(arrow, 1.1, 0.3, 0.55, 50)],
		// Кислота уходит от стрелы
		[6.55, fixed(v3(-32.4, 1.3, -0.6), v3(-32.5, 1.3, -0.7), v3(-36.0, 1.2, -2.0), v3(-36.4, 1.1, -2.3), 40)],
		// снова бежит: сбоку, камера рядом
		[7.4, fn((s) => cam(hd(sm.a, s).add(v3(3.8, 0.2, -1.0)), hd(sm.a, s), 42))],
		// спотыкается
		[11.6, fixed(v3(-31.6, 0.6, 18.6), v3(-31.7, 0.6, 18.4), v3(-33.4, 0.7, 16.0), v3(-33.4, 0.8, 16.0), 40)],
		// Кислота идёт следом, не спеша
		[13.6, actor(kis.a, [2.6, 0.6, -0.7], [2.3, 0.5, -0.7], 38, 'head')],
		// SMYRF на поляне, задыхается
		[16.6, actor(sm.a, [2.2, -0.9, -0.2], [2.0, -0.8, -0.2], 36, 'head')],
		// из-за его плеча: из темноты выходит 1DEX1
		[18.2, fixed(v3(-32.3, 2.2, 21.9), v3(-32.4, 2.15, 22.0), v3(-37.6, 1.8, 26.6), v3(-37.6, 1.8, 26.6), 32)],
		// оглядывается на Кислоту
		[20.6, fixed(v3(-38.6, 2.2, 28.6), v3(-38.4, 2.2, 28.4), v3(-33.4, 1.5, 21.0), v3(-33.6, 1.5, 20.0), 38)],
		// «1DEX1! Помоги!»
		[22.0, fn((s) => cam(v3(-38.29, 2.25, 27.8), hd(sm.a, s), 34))],
		// показывает на Кислоту, 1DEX1 у него за спиной
		[24.8, fixed(v3(-38.7, 2.4, 22.8), v3(-38.6, 2.35, 23.0), v3(-36.8, 1.85, 26.0), v3(-36.7, 1.85, 26.0), 38)],
		// удар (замедление): спереди — лицо SMYRF, за его плечом 1DEX1
		[KILL - 0.6, fixed(v3(-35.99, 1.85, 22.81), v3(-36.05, 1.8, 22.95), v3(-36.5, 1.95, 25.7), v3(-36.4, 1.5, 25.6), 34)],
		// падает лицом в снег; лук рядом
		[KILL + 1.6, fixed(v3(-34.4, 3.4, 27.6), v3(-34.6, 3.2, 27.4), v3(-36.2, 0.3, 25.4), v3(-36.2, 0.3, 25.4), 42)],
		// Кислота подходит и смеётся
		[33.2, pair(me.a, kis.a, {from: [0.2, 3.4, 0.5], to: [0.0, 3.1, 0.45], fov: 40})],
		[34.8, actor(kis.a, [2.2, 0.6, 0.1], [2.0, 0.55, 0.1], 34, 'head')],
		// хлопает по плечу и уходит
		[38.2, fixed(v3(-34.5, 2.4, 24.2), v3(-34.6, 2.35, 24.3), v3(-37.3, 1.6, 25.9), v3(-37.3, 1.65, 25.9), 40)],
		// 1DEX1 над телом, искры с меча
		[41.2, fixed(v3(-35.6, 0.7, 28.9), v3(-35.7, 0.7, 28.7), v3(-37.3, 1.6, 26.6), v3(-37.3, 1.7, 26.6), 38)],
		// кран вверх: тело, лук, следы в лес
		[45.0, fixed(v3(-33.8, 2.4, 27.0), v3(-33.0, 10.0, 30.0), v3(-36.2, 0.3, 25.5), v3(-37.0, 0.5, 28.5), 44)],
	]);
	return scene('p2-smyrf', LEN, b, {shots, mood: () => NIGHT2({snow: 0.5, aurora: 0.55}), flights: [arrow], hide: (_id, t, a) => a === me.a && t < 17.6});
})();
