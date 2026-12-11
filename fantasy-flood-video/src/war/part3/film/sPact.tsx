import React from 'react';
import {mulberry32} from '../../../lib/rng';
import {BOW_AIM, BOW_DOWN, HURT, THRUST, THRUST_WIND} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import type {Flight} from '../../film/fx';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {HOLD, PINNED} from '../../part2/sStorm';
import {chestAt, headAt} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {ANCHOR_AT, HILL_TOP, SLOPE_DIR, slopeAt} from '../world3';
import {BL3, CALM3, FTS, Glowstone, HWS, KIS3, ME3, handAt, onGround, run3} from './common3';
import {slot, slotFace} from './sBreak';
import {BL_NEXT} from './sLast';

// 13. Сделка есть сделка (8:15–8:50). Вершина холма, кольцо обсидиана. 1DEX1
// выбирается наверх: охранника рубит сам, второго снимает стрела Bloodu снизу.
// Кислота догоняет его у самого якоря — короткий жёсткий бой. Кинжал Дедлонели
// входит 1DEX1 в бок (слоу-мо, звук пропадает). 1DEX1 не падает: заламывает
// Кислоту — в третий раз за трилогию — и свободной рукой вставляет светокамень
// в якорь: загорается одно деление. «Ещё одна жизнь?» Вокруг вершины уже вся
// армия FunTime. 1DEX1 смотрит вниз, на Bloodu у ПК: «Прости.» Потом Кислоте в
// лицо: «Сделка есть сделка.» Смех обрывается. Клик по якорю — музыка обрывается.

const LEN = 25.25;
const F_ANG = Math.atan2(-SLOPE_DIR.x, -SLOPE_DIR.z); // лицом к площади
const F = v3(Math.sin(F_ANG), 0, Math.cos(F_ANG));
const L = v3(F.z, 0, -F.x); // влево от смотрящего по F
const A = ANCHOR_AT.clone().setY(0);
const M_P = onGround(A.clone().addScaledVector(F, -0.55).addScaledVector(L, -0.85)); // 1DEX1 сзади, якорь слева впереди
const K_P = onGround(M_P.clone().addScaledVector(F, 0.55)); // Кислота в замке
const STAB = 7.6;
const PIN = 9.9;
const INSERT = 12.4;
export const PACT_LIFE = 13.6; // «Ещё одна жизнь?»
export const PACT_SORRY = 18.1; // «Прости.»
export const PACT_DEAL = 21.0; // «Сделка есть сделка.»
const CLICK = 25.0;

export const sPact = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);
	const rnd = mulberry32(1301);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 11;
	const ft = () => FTS[j++ % FTS.length];
	const flights: Flight[] = [];

	// ================= герои
	const ME0 = slopeAt(0.84);
	const me = st.add(ME3, ME0, F_ANG, {...CALM3, lean: 0.3});
	me.a.blood = [{t: 0, level: 0.55}];
	const KS = slopeAt(0.58, -0.8);
	const kis = st.add(KIS3, KS, F_ANG);
	kis.a.blood = [{t: 0, level: 0.65}];
	kis.a.wakeAt = -5;

	// ================= охрана у якоря
	const G0 = onGround(
		HILL_TOP.clone()
			.add(v3(1.8, 0, 1.4))
			.addScaledVector(SLOPE_DIR, -3),
	);
	const G1 = onGround(
		HILL_TOP.clone()
			.add(v3(-1.6, 0, 1.9))
			.addScaledVector(SLOPE_DIR, -3),
	);
	const ga = st.add(ft(), G0, faceTo(G0, ME0));
	const gb = st.add(ft(), G1, faceTo(G1, ME0));
	st.watch(ga, 0, me).watch(gb, 0, me);
	// 1DEX1 выбирается наверх и рубит первого
	run3(me, 0.2, [[1.3, G0.clone().addScaledVector(SLOPE_DIR, -1.4)]], {per: 0.2});
	st.watch(me, 0, ga);
	st.face(me, 1.3, ga).face(ga, 1.0, me);
	st.clash(ga, me, 1.7, {style: 'h'});
	st.kill(me, ga, 2.4, {style: 'o', fall: 'back', crit: true});
	// второго — стрела Bloodu снизу
	const ARROW0 = 2.0;
	const ARROW1 = 3.1;
	st.sound(ARROW1, 'random/bowhit3', 1);
	st.die(gb, ARROW1, 'side');
	gb.hit(ARROW1);
	st.bleed(gb, ARROW1, 0.5);
	st.burst(() => {
		flights.push({kind: 'arrow', t0: ARROW0, t1: ARROW1, from: v3(BL_NEXT.x, 1.8, BL_NEXT.z), to: chestAt(gb.a, ARROW1), arc: 6, stay: 20});
		return [];
	});

	// ================= Кислота догоняет: короткий жёсткий бой
	run3(kis, 0.3, [[3.4, M_P.clone().addScaledVector(F, 1.6)]], {per: 0.2});
	st.watch(kis, 0, me);
	st.face(me, 3.0, kis).face(kis, 3.4, me);
	st.watch(me, 2.7, kis);
	st.clash(kis, me, 4.4, {style: 'h', big: true});
	st.clash(me, kis, 5.2, {style: 'o'});
	st.clash(kis, me, 6.0, {style: 'thrust'});
	st.hit(kis, me, 6.6, {style: 'h', knock: 0.2});
	// кинжал в бок: слоу-мо, звук пропадает
	kis
		.key(STAB - 0.3, THRUST_WIND, 'io')
		.key(STAB, THRUST, 'in')
		.key(STAB + 0.9, {...THRUST, lean: 0.4}, 'io');
	me.key(STAB, me.guard)
		.key(STAB + 0.2, {...HURT, lean: 0.35, hp: 0.35}, 'out')
		.key(STAB + 1.2, {...HURT, lean: 0.4, hp: 0.3}, 'io');
	me.hit(STAB);
	st.bleed(me, STAB, 0.25);
	st.burst(() => [{t: STAB, pos: chestAt(me.a, STAB).add(v3(0, -0.25, 0)), dir: F.clone().add(v3(0, 0.3, 0)), kind: 'armor', power: 1.2, seed: 13100}]);
	st.slow(STAB - 0.15, 3.0, 0.15);
	st.sound(STAB, 'item/trident/pierce1', 0.5);
	st.sound(STAB + 0.15, 'mob/warden/heartbeat_1', 0.9);
	st.sound(STAB + 0.75, 'mob/warden/heartbeat_2', 0.8);
	// не падает — заламывает Кислоту
	st.face(me, STAB + 1.4, null).face(kis, STAB + 1.4, null);
	run3(me, PIN - 0.6, [[PIN - 0.1, M_P]], {per: 0.3, face: F_ANG, end: HOLD});
	run3(kis, PIN - 0.55, [[PIN - 0.1, K_P]], {per: 0.3, face: F_ANG, end: PINNED});
	st.watch(me, PIN, kis);
	st.watch(kis, PIN, v3(0, 2, 0));
	st.sound(PIN, 'damage/hit2', 0.8);
	st.sound(PIN + 0.05, 'item/armor/equip_netherite2', 0.7);
	// левая рука — к якорю: светокамень
	const REACH = {...HOLD, aLf: 0.55, aLo: 0.55, eL: 0.15, wpL: 1.1, twist: 0.25};
	me.hold(INSERT - 1.0)
		.key(INSERT - 0.3, REACH, 'io')
		.key(INSERT + 0.5, REACH, 'io')
		.key(INSERT + 1.2, HOLD, 'io');
	st.watch(me, INSERT - 1.1, ANCHOR_AT);
	st.sound(INSERT, 'block/respawn_anchor/charge1', 1);
	st.sound(INSERT + 0.1, 'block/respawn_anchor/ambient2', 0.5);
	// Кислота вырывается — и смеётся
	let s = 1;
	for (let t = PIN + 0.7; t < PACT_LIFE - 0.4; t += 0.7, s = -s) kis.key(t, {...PINNED, twist: s * 0.2, hy: s * 0.2}, 'io');
	st.watch(kis, INSERT + 0.1, ANCHOR_AT);
	st.watch(kis, PACT_LIFE - 0.4, v3(0, 2, 0));
	kis
		.key(PACT_LIFE, {...PINNED, hp: -0.3, lean: -0.15}, 'io')
		.key(PACT_LIFE + 0.5, {...PINNED, hp: -0.1, lean: -0.05}, 'io')
		.key(PACT_LIFE + 1.0, {...PINNED, hp: -0.3, lean: -0.15}, 'io')
		.key(PACT_LIFE + 1.5, {...PINNED, hp: -0.12}, 'io')
		.hold(PACT_DEAL + 1.4);
	// «Прости.» — вниз, на Bloodu у ПК
	st.watch(me, PACT_SORRY - 0.9, v3(BL_NEXT.x, 1.6, BL_NEXT.z));
	// «Сделка есть сделка.» — Кислоте в лицо
	st.watch(me, PACT_DEAL - 0.7, kis);
	st.watch(kis, PACT_DEAL - 0.4, me);
	me.key(PACT_DEAL - 0.5, {...HOLD, hy: -0.3, hp: 0.15}, 'io').hold(PACT_DEAL + 1.8);
	// смех обрывается: вспомнил, что бывает с якорем
	kis.key(PACT_DEAL + 2.0, {...PINNED, hp: 0.15, lean: 0.05, hy: -0.2}, 'out').hold(CLICK);
	st.watch(kis, PACT_DEAL + 2.4, ANCHOR_AT);
	// клик
	me.key(CLICK - 0.5, {...REACH, aLf: 0.8, eL: 0.05}, 'io').key(CLICK, {...REACH, aLf: 0.65, eL: 0.25}, 'in');
	st.watch(me, CLICK - 0.6, ANCHOR_AT);

	// ================= армия FunTime лезет на вершину и окружает её
	for (let i = 0; i < 46; i++) {
		const a = (i / 46) * Math.PI * 2 + rnd() * 0.1;
		const r = 6.4 + (i % 4) * 1.8 + rnd() * 0.8;
		const end = onGround(HILL_TOP.clone().add(v3(Math.sin(a) * r, 0, Math.cos(a) * r)));
		const from = onGround(HILL_TOP.clone().add(v3(Math.sin(a) * (r + 9), 0, Math.cos(a) * (r + 9))));
		const p = st.add(ft(), from, faceTo(from, HILL_TOP));
		const t0 = 1.0 + rnd() * 6;
		run3(p, t0, [[t0 + 4.5 + rnd() * 2, end]], {per: 0.21, face: faceTo(end, HILL_TOP)});
		st.watch(p, 0, HILL_TOP.clone().setY(HILL_TOP.y + 1.5));
	}
	// ================= внизу, у ПК: Bloodu с луком SMYRF и кольцо
	const bl = st.add(BL3, BL_NEXT.clone(), faceTo(BL_NEXT, HILL_TOP), BOW_DOWN);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.6}];
	st.watch(bl, 0, HILL_TOP.clone().setY(HILL_TOP.y + 1.5));
	bl.key(ARROW0 - 0.6, BOW_AIM, 'io')
		.key(ARROW0, {...BOW_AIM, aRf: 1.35, eR: 0.3}, 'out')
		.key(ARROW0 + 0.6, BOW_DOWN, 'io');
	st.sound(ARROW0, 'random/bow', 0.6);
	bl.key(PACT_SORRY - 0.2, {...BOW_DOWN, hp: -0.1}, 'io');
	const ring: Puppet[] = [];
	for (let i = 0; i < 15; i++) {
		if (i === 6) continue;
		const p = st.add(hw(), slot(i), slotFace(i));
		st.watch(p, 0, HILL_TOP);
		ring.push(p);
	}

	// звук: ветер, шаги армии; в слоу-мо удара — тишина
	st.sound(0.05, 'ambient/nether/soulsand_valley/wind3', 0.35);
	for (let t = 1.2, i = 0; t < STAB - 0.3; t += 0.14, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.1);
	for (let t = PIN + 0.5, i = 0; t < CLICK; t += 0.2, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.06);
	st.sound(CLICK, 'random/click', 1);
	st.sound(CLICK + 0.02, 'block/respawn_anchor/set_spawn3', 0.6);

	const b = st.build(LEN + 4);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;
	const fS0 = b.clock.F(STAB - 0.05);
	const fS1 = b.clock.F(STAB + 0.45);

	const meH = (t: number) => headAt(me.a, t);
	const handL = (t: number) => handAt(me.a, t, 'L');
	const side = onGround(K_P.clone().addScaledVector(L, -3.2).addScaledVector(F, 0.6));
	const shots = cuts(b, LENF, [
		// с вершины: 1DEX1 выбирается наверх
		[
			0,
			fn((ss) =>
				cam(
					HILL_TOP.clone()
						.addScaledVector(SLOPE_DIR, 2.5)
						.add(v3(0, 2.4, 0)),
					smooth(meH, ss, 0.3),
					46,
				),
			),
		],
		// рубит охранника
		[1.4, calmPair(me.a, ga.a, {from: [0.3, 2.8, 0.4], to: [0.4, 2.6, 0.35], fov: 40})],
		// стрела Bloodu снимает второго
		[2.6, fixed(G1.clone().add(v3(3.2, 1.6, 2.8)), G1.clone().add(v3(3.0, 1.5, 2.6)), G1.clone().add(v3(0, 1.0, 0)), G1.clone().add(v3(0, 0.6, 0)), 40)],
		// Кислота догоняет
		[3.4, calmActor(kis.a, [-1.6, 0.6, 0.2], [-1.5, 0.55, 0.15], 40)],
		[4.2, calmPair(me.a, kis.a, {from: [0.2, 3.0, 0.4], to: [0.3, 2.8, 0.35], fov: 40})],
		[5.6, calmPair(kis.a, me.a, {from: [0.3, -3.2, 0.5], to: [0.2, -3.0, 0.45], fov: 40, lookK: 0.5})],
		// кинжал в бок — слоу-мо, тишина
		[
			STAB - 0.45,
			fn((ss) =>
				cam(
					smooth((t) => chestAt(me.a, t), ss, 0.2)
						.addScaledVector(L, 2.7)
						.add(v3(0, 0.35, 0)),
					smooth((t) => chestAt(me.a, t), ss, 0.2).add(v3(0, -0.15, 0)),
					36,
				),
			),
		],
		// не падает
		[STAB + 0.9, calmActor(me.a, [1.2, 0.3, 0.05], [1.1, 0.25, 0.04], 32)],
		// заламывает — в третий раз
		[
			PIN - 0.3,
			fixed(
				side.clone().setY(side.y + 1.5),
				side
					.clone()
					.addScaledVector(F, 0.3)
					.setY(side.y + 1.5),
				K_P.clone().setY(K_P.y + 1.4),
				K_P.clone().setY(K_P.y + 1.45),
				40,
			),
		],
		// светокамень — в якорь
		[
			INSERT - 1.0,
			fn((ss) =>
				cam(
					ANCHOR_AT.clone()
						.addScaledVector(F, 1.3)
						.addScaledVector(L, 0.6)
						.add(v3(0, 0.9, 0)),
					smooth(handL, ss, 0.25).lerp(ANCHOR_AT, 0.4),
					36,
				),
			),
		],
		// одно деление загорается
		[
			INSERT + 0.3,
			fixed(
				ANCHOR_AT.clone()
					.addScaledVector(F, 1.9)
					.add(v3(0, 1.0, 0)),
				ANCHOR_AT.clone()
					.addScaledVector(F, 1.7)
					.add(v3(0, 0.9, 0)),
				ANCHOR_AT.clone(),
				ANCHOR_AT.clone(),
				32,
			),
		],
		// «Ещё одна жизнь?» — смеётся
		[PACT_LIFE - 0.4, calmActor(kis.a, [1.2, 0.25, 0.05], [1.1, 0.2, 0.04], 32)],
		// вокруг вершины — вся армия
		[15.6, fn((_ss, kk) => cam(HILL_TOP.clone().add(v3(-10 + 4 * kk, 9 + kk, 10)), HILL_TOP.clone().add(v3(0, 1, 0)), 50))],
		// смотрит вниз, на ПК
		[PACT_SORRY - 1.1, calmActor(me.a, [1.3, -0.3, 0.05], [1.2, -0.25, 0.04], 34)],
		// внизу: Bloodu у ПК смотрит на холм
		[
			PACT_SORRY - 0.4,
			fixed(
				// повыше, чтобы взгляд с вершины шёл над крышами домиков
				HILL_TOP.clone()
					.addScaledVector(SLOPE_DIR, -5)
					.add(v3(0, 15, 0)),
				HILL_TOP.clone()
					.addScaledVector(SLOPE_DIR, -5)
					.add(v3(0, 15, 0)),
				v3(BL_NEXT.x, 1.5, BL_NEXT.z),
				v3(BL_NEXT.x, 1.6, BL_NEXT.z),
				6,
			),
		],
		// «Прости.»
		[PACT_SORRY + 0.4, calmActor(me.a, [1.2, -0.25, 0.04], [1.1, -0.2, 0.03], 30)],
		// «Сделка есть сделка.» — Кислоте в лицо
		[PACT_DEAL - 0.8, calmPair(me.a, kis.a, {from: [-0.6, 1.1, 0.35], to: [-0.5, 1.0, 0.3], fov: 32, lookK: 0.55})],
		// смех обрывается
		[PACT_DEAL + 1.8, calmActor(kis.a, [1.1, 0.2, 0.03], [1.0, 0.18, 0.02], 28)],
		// клик
		[
			CLICK - 0.9,
			fn((ss) =>
				cam(
					ANCHOR_AT.clone()
						.addScaledVector(F, 1.1)
						.addScaledVector(L, -0.4)
						.add(v3(0, 0.8, 0)),
					smooth(handL, ss, 0.2).lerp(ANCHOR_AT, 0.6),
					34,
				),
			),
		],
	]);
	const Fx: React.FC<FxProps> = ({t}) => (t >= PIN - 0.2 && t < INSERT ? <Glowstone pos={handL(t)} t={t} k={Math.min(1, (t - PIN + 0.2) / 0.3)} /> : null);
	return scene('p3-deal', LENF, b, {
		shots,
		mood: () => DAY(),
		world: 'spawn3',
		spawn3: (t) => ({pc: 1, blast: 60, rift: 1, dark: 0.45, red: 0.4, snow: 0.35, anchor: t < INSERT ? 0 : 1, crack: 1}),
		flights,
		fx: Fx,
		// удар кинжалом: музыка пропадает
		audio: (ft) => ({muffle: 0, gain: ft > fS0 - 0.3 && ft < fS1 + 0.8 ? Math.max(0.05, Math.min(1, Math.abs(ft - (fS0 + fS1) / 2) - (fS1 - fS0) / 2)) : 1}),
	});
})();
