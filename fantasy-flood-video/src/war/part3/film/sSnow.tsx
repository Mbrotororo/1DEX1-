import React from 'react';
import * as THREE from 'three';
import {FALL_FWD, KNEEL, LAND} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3} from '../../film/kit';
import {scene, sm, type FxProps} from '../../film/scene';
import {STAND} from '../../intro/kit';
import {NIGHT2, bodiesFrom, hideSet, memorial, walkPath} from '../../part2/common';
import {sBetray} from '../../part2/sBetray';
import {SnowHeap, sEnd, snowField} from '../../part2/sEnd';
import {sRevenge} from '../../part2/sRevenge';
import {sStorm} from '../../part2/sStorm';
import {chestAt, headAt, matsAt, placeAt, poseAt} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {LiveStage} from '../live';
import {CALM3, KIS3, ME3, handAt} from './common3';
import {SparkStream} from './p3kit';

// 1. Двое из снега (0:00–0:40). Ровно с последнего кадра второй части: снег над
// Кислотой вспучивается, он встаёт с кинжалом, стряхивает снег, оглядывается —
// пустой постамент, сугробы над телами. Идёт к сугробу, где лежит 1DEX1, садится
// рядом и смахивает снег с его головы. Пауза, только ветер. Глаз 1DEX1
// открывается в фиолетовых искрах — вдох, он поднимается. Кислота протягивает
// руку тем же жестом, что при сделке; между ладонями вспыхивает фиолетовая искра.
// «Сделка есть сделка.»

const LEN = 40;
const RISE = 3.3; // Кислота поднимается из-под снега
const WAKE = 25.4; // глаз 1DEX1 открывается
const GASP = 26.4; // вдох — поднимается
const HAND = 29.6; // протягивает руку
const GRASP = 34.6; // 1DEX1 берёт руку, Кислота тянет его вверх

// рука вперёд, как при сделке во второй части
const OFFER = {...CALM3, aRf: 1.0, aRo: 0.0, eR: 0.15, wpR: 1.0};
// смахивает снег: рука вперёд и вниз, ладонью по сугробу
const BRUSH_A = {...KNEEL, lean: 0.55, hp: 0.45, aRf: 1.0, aRo: -0.35, eR: 0.2, wpR: 1.2, aLf: 0.25, aLo: 0.3, eL: 0.5};
const BRUSH_B = {...BRUSH_A, aRo: 0.35, aRf: 0.9};
// стоит на коленях и тянет руку вверх (берёт протянутую)
const REACH = {...KNEEL, lean: 0.1, hp: -0.35, aRf: 1.6, aRo: 0.05, eR: 0.1, wpR: 1.1};

export const sSnow = (() => {
	const st = new LiveStage();
	const mem = memorial(st);
	bodiesFrom(st, sStorm, ['samurai', 'wolf', 'ronin', 'reaper', 'assassin', 'psycho']);
	bodiesFrom(st, sBetray, ['deadlonely']);
	const covered = st.extra.filter((a) => a.def.id === 'deadlonely');

	// ---- Кислота: как его оставила вторая часть (лицом в снег, голова повёрнута)
	const kb = sEnd.actors.find((a) => a.def.id === 'kislota_p2' && a.wakeAt !== undefined)!;
	const kEnd = sEnd.len;
	const kpl = placeAt(kb, kEnd);
	const K0 = poseAt(kb, kEnd);
	const kis = st.add(KIS3, kpl.pos.clone(), kpl.facing, K0);
	kis.a.blood = [{t: 0, level: 1}];
	kis.a.deadAt = -10;
	kis.a.wakeAt = -2;

	// ---- 1DEX1: где его убил Bloodu (лицом в снег)
	const mb = sRevenge.actors.find((a) => a.def.id === 'me')!;
	const mEnd = sRevenge.len + 30;
	const mpl = placeAt(mb, mEnd);
	const M0 = poseAt(mb, mEnd);
	const me = st.add(ME3, mpl.pos.clone(), mpl.facing, M0);
	me.a.blood = [{t: 0, level: 0.9}];
	me.a.deadAt = -10;
	me.a.wakeAt = WAKE;
	me.a.drop = {t: -10, until: GRASP + 1.2};

	const ME_HEAD0 = headAt(me.a, 0);
	const fwdMe = v3(Math.sin(mpl.facing), 0, Math.cos(mpl.facing));
	const sideMe = v3(-fwdMe.z, 0, fwdMe.x);
	// где Кислота садится: сбоку от головы 1DEX1
	const KNEEL_AT = ME_HEAD0.clone().setY(0).addScaledVector(sideMe, 0.85).addScaledVector(fwdMe, -0.35);
	const KNEEL_F = faceTo(KNEEL_AT, ME_HEAD0.clone().setY(0));

	// ================= Кислота встаёт
	const kHead = (t: number) => headAt(kis.a, t);
	kis
		.hold(RISE)
		.key(RISE + 0.7, {...LAND, lean: 0.7}, 'out')
		.key(RISE + 1.6, {...KNEEL, aRf: 0.3, aRo: 0.2, eR: 0.5, wpR: 1.4}, 'io')
		.key(RISE + 2.7, {...STAND, aRf: 0.25, aRo: 0.15, eR: 0.45, wpR: 1.3}, 'io');
	// шатается и стряхивает снег
	kis
		.key(7.0, {...CALM3, lean: 0.18, twist: 0.25, hp: 0.25}, 'io')
		.key(7.4, {...CALM3, lean: 0.05, twist: -0.3, hp: 0.1}, 'io')
		.key(7.75, {...CALM3, lean: 0.12, twist: 0.2, hp: 0.2}, 'io')
		.key(8.3, CALM3, 'io');
	// оглядывается: пустой постамент, сугробы над телами
	const PED = v3(0, 3.9, -17.6);
	st.watch(kis, 8.6, PED);
	st.track(kis, 8.6, PED.clone().setY(0));
	st.watch(kis, 11.0, covered[0] ? chestAt(covered[0], 0) : PED);
	st.watch(kis, 12.3, ME_HEAD0);
	st.track(kis, 12.3, null);
	// идёт к сугробу 1DEX1 и садится рядом
	walkPath(kis, 13.2, [[17.6, KNEEL_AT]], {face: KNEEL_F, arms: {...CALM3}});
	for (let t = 13.4, i = 0; t < 17.6; t += 0.36, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.45);
	kis.hold(18.2).key(18.9, {...KNEEL, hp: 0.4, lean: 0.25}, 'io');
	st.sound(18.9, 'dig/snow2', 0.5);
	// смахивает снег с головы — раз, другой, третий
	for (const [i, t] of [19.4, 20.0, 20.6].entries()) {
		kis.key(t, BRUSH_A, 'io').key(t + 0.3, BRUSH_B, 'io');
		st.sound(t + 0.15, `dig/snow${(i % 4) + 1}`, 0.55);
	}
	kis.key(21.4, {...KNEEL, hp: 0.45, lean: 0.3}, 'io').hold(HAND - 1.4);
	// ================= 1DEX1 оживает
	st.sound(23.2, 'block/respawn_anchor/charge1', 0.55);
	st.sound(24.3, 'block/respawn_anchor/charge2', 0.7);
	st.sound(WAKE - 0.05, 'block/respawn_anchor/charge3', 0.85);
	st.sound(WAKE, 'mob/endermen/portal', 0.7, 0.8);
	st.sound(GASP, 'damage/hit2', 0.45, 0.7);
	st.burst(() => {
		const out = [];
		for (let i = 0; i < 5; i++) {
			const tt = 23.2 + i * 0.55;
			out.push({t: tt, pos: headAt(me.a, tt).add(v3(0, 0.15, 0)), dir: v3(0, 1, 0), kind: 'portal' as const, power: 0.35 + 0.1 * i, seed: 3100 + i});
		}
		out.push({t: WAKE, pos: headAt(me.a, WAKE).add(v3(0, 0.1, 0)), dir: v3(0, 1, 0), kind: 'portal' as const, power: 1.2, seed: 3110});
		out.push({t: GASP, pos: chestAt(me.a, GASP), dir: v3(0, 1, 0), kind: 'smash' as const, power: 0.6, seed: 3111});
		out.push({t: RISE + 0.4, pos: chestAt(kis.a, RISE + 0.4).add(v3(0, 0.15, 0)), dir: v3(0, 1, 0), kind: 'smash' as const, power: 0.8, seed: 3112});
		for (const [i, t] of [7.0, 7.4, 7.75].entries()) out.push({t, pos: chestAt(kis.a, t).add(v3(0, 0.35, 0)), dir: v3(0, 1, 0), kind: 'smash' as const, power: 0.25, seed: 3120 + i});
		for (const [i, t] of [19.55, 20.15, 20.75].entries()) out.push({t, pos: ME_HEAD0.clone().add(v3(0, 0.1, 0)), dir: v3(0, 1, 0), kind: 'smash' as const, power: 0.2, seed: 3130 + i});
		return out;
	});
	st.sound(RISE + 0.3, 'dig/snow1', 0.8);
	st.sound(RISE + 0.6, 'block/powder_snow/break2', 0.6);
	st.sound(7.0, 'dig/snow3', 0.4);
	st.sound(7.6, 'dig/snow4', 0.35);
	// вдох: рывком на руки, на колено
	me.hold(GASP - 0.05)
		.key(GASP + 0.35, {...FALL_FWD, lean: FALL_FWD.lean - 0.25}, 'out')
		.key(GASP + 1.0, {...LAND, lean: 0.65, hp: -0.2}, 'io')
		.key(GASP + 2.0, {...KNEEL, hp: -0.1}, 'io');
	st.watch(me, GASP + 1.0, kis);
	// ================= рука
	kis.key(HAND - 0.6, {...STAND, aRf: 0.25, aRo: 0.15, eR: 0.45, wpR: 1.3}, 'io');
	kis.a.swaps = [{t: HAND - 0.35, right: null, left: 'dagger'}];
	kis.key(HAND, OFFER, 'io').hold(GRASP);
	st.watch(kis, HAND - 0.8, me);
	st.sound(HAND - 0.35, 'item/armor/equip_netherite2', 0.35);
	me.hold(GRASP - 1.0).key(GRASP - 0.2, REACH, 'io');
	// берёт руку — Кислота тянет его вверх
	kis.key(GRASP + 0.5, {...OFFER, lean: -0.15, aRf: 0.6, eR: 0.5}, 'io').key(GRASP + 1.3, CALM3, 'io');
	me.key(GRASP + 0.6, {...LAND, lean: 0.25, hp: -0.25, aRf: 1.3, wpR: 1.1}, 'io')
		.key(GRASP + 1.4, {...STAND, aRf: 0.6}, 'io')
		.key(GRASP + 2.2, CALM3, 'io');
	st.sound(GRASP + 0.1, 'step/cloth2', 0.6);
	st.sound(GRASP + 0.5, 'dig/snow1', 0.4);
	st.sound(GRASP + 1.3, 'item/armor/equip_netherite1', 0.5);
	// фиолетовая вспышка между ладонями
	const SPARK = 31.0;
	st.burst(() => [{t: SPARK, pos: handAt(kis.a, SPARK, 'R').lerp(handAt(me.a, SPARK, 'R'), 0.5), dir: v3(0, 1, 0), kind: 'portal', power: 0.7, seed: 3140}]);
	st.sound(SPARK, 'block/respawn_anchor/set_spawn1', 0.6);
	st.sound(GRASP, 'block/respawn_anchor/ambient1', 0.5);

	// ветер всю сцену
	st.sound(0.05, 'ambient/nether/soulsand_valley/wind2', 0.5);
	st.sound(11, 'ambient/nether/soulsand_valley/wind1', 0.5);
	st.sound(21.5, 'ambient/nether/soulsand_valley/wind3', 0.6);
	st.sound(33, 'ambient/nether/soulsand_valley/wind4', 0.5);

	const b = st.build(LEN);

	// ---- сугробы
	const kCells = snowField(kis.a, 100);
	const mCells = snowField(me.a, 210);
	const bodyCells = covered.map((a, i) => snowField(a, 220 + i));
	const bump = (t: number, t0: number) => Math.max(0, Math.sin(Math.PI * Math.min(1, Math.max(0, (t - t0) / 0.6))));
	const kHeave = (t: number) => bump(t, 1.2) * 0.05 + bump(t, 2.4) * 0.08;
	const mHeave = (t: number) => bump(t, 24.6) * 0.04;
	const Fx: React.FC<FxProps> = ({t, assets}) => (
		<group>
			<SnowHeap cells={kCells} t={t} tex={assets.snowTex} heave={kHeave} gone={{armR: -1, head: -1, body: RISE + 0.3, armL: RISE + 0.3, legR: RISE + 0.5, legL: RISE + 0.5}} />
			<SnowHeap cells={mCells} t={t} tex={assets.snowTex} heave={mHeave} gone={{head: 20.1, armR: 20.7, body: GASP + 0.2, armL: GASP + 0.2, legR: GASP + 0.6, legL: GASP + 0.6}} />
			{bodyCells.map((cs, i) => (
				<SnowHeap key={i} cells={cs} t={t} tex={assets.snowTex} />
			))}
			<SparkStream t={t} t0={SPARK - 0.4} t1={GRASP + 1.6} from={(x) => handAt(kis.a, x, 'R')} to={(x) => handAt(me.a, x, 'R')} n={70} />
		</group>
	);

	// ---- камера
	const kEye = (t: number) => new THREE.Vector3(0, 4, 4.2).applyMatrix4(matsAt(kis.a, t).head);
	const mEye = (t: number) => new THREE.Vector3(0, 4, 4.2).applyMatrix4(matsAt(me.a, t).head);
	const mid = kpl.pos.clone().lerp(mpl.pos, 0.5);
	const kf = v3(Math.sin(kpl.facing), 0, Math.cos(kpl.facing));
	const shots = cuts(b, LEN, [
		// тот же кадр, что в конце второй части: глаза Кислоты над снегом
		[0, fn((s) => cam(v3(-0.75, 0.42, -6.75), kEye(s), 36))],
		// снег вспучивается — он встаёт
		[RISE - 0.2, fixed(kpl.pos.clone().add(v3(3.4, 0.7, 2.2)), kpl.pos.clone().add(v3(3.1, 0.9, 2.0)), kpl.pos.clone().add(v3(0, 0.6, 0)), kpl.pos.clone().add(v3(0, 1.4, 0)), 42)],
		// шатается, стряхивает снег
		[
			6.6,
			fn((s) =>
				cam(
					kpl.pos
						.clone()
						.addScaledVector(kf, 2.6)
						.add(v3(0.6, 1.5, 0)),
					smooth(kHead, s, 0.3),
					40,
				),
			),
		],
		// из-за спины: постамент пуст
		[8.7, fn((s, k) => cam(smooth(kHead, s, 0.4).add(v3(0.5 - 0.3 * k, 0.35, 1.6)), PED.clone().add(v3(0, 0.3 - 0.6 * k, 0)), 38))],
		// сугробы над телами, из снега торчит оружие
		[11.0, fixed(mid.clone().add(v3(-6, 2.2, 5)), mid.clone().add(v3(-5, 2.0, 4.4)), mid.clone().add(v3(0, 0.2, -2)), mid.clone().add(v3(0, 0.3, -1.5)), 44)],
		// идёт к сугробу 1DEX1
		[
			13.6,
			fn((s) =>
				cam(
					ME_HEAD0.clone()
						.add(sideMe.clone().multiplyScalar(-3.2))
						.add(v3(0, 1.0, 0))
						.addScaledVector(fwdMe, 1.6),
					smooth(kHead, s, 0.5),
					40,
				),
			),
		],
		// смахивает снег с его головы
		[
			18.6,
			fixed(
				ME_HEAD0.clone()
					.addScaledVector(sideMe, -1.4)
					.add(v3(0, 0.9, 0))
					.addScaledVector(fwdMe, 0.9),
				ME_HEAD0.clone()
					.addScaledVector(sideMe, -1.3)
					.add(v3(0, 0.8, 0))
					.addScaledVector(fwdMe, 0.8),
				ME_HEAD0,
				ME_HEAD0,
				36,
			),
		],
		// пауза: двое в метели
		[21.8, fixed(mid.clone().add(v3(7, 3.2, 6)), mid.clone().add(v3(7.4, 3.6, 6.4)), mid.clone().add(v3(0, 0.6, 0)), mid.clone().add(v3(0, 0.6, 0)), 34)],
		// глаз открывается в фиолетовых искрах
		[
			24.4,
			fn((s) =>
				cam(
					mEye(s)
						.addScaledVector(sideMe, -0.55)
						.add(v3(0, 0.08, 0))
						.addScaledVector(fwdMe, 0.25),
					mEye(s),
					32,
				),
			),
		],
		// вдох — рывком на руки
		[GASP - 0.1, calmActor(me.a, [2.0, -1.2, 0.3], [1.8, -1.0, 0.45], 42, -0.1, 0.4)],
		// Кислота протягивает руку
		[HAND - 0.9, calmPair(me.a, kis.a, {from: [-1.9, 0.7, 0.55], to: [-1.75, 0.6, 0.6], fov: 36, lookK: 0.8})],
		// ладони и искра между ними
		[
			SPARK - 0.3,
			fn((s) => {
				const h = smooth((x) => handAt(kis.a, x, 'R').lerp(handAt(me.a, x, 'R'), 0.5), s, 0.3);
				return cam(
					h
						.clone()
						.addScaledVector(kf.clone().cross(v3(0, 1, 0)), 0.9)
						.add(v3(0, 0.15, 0)),
					h,
					34,
				);
			}),
		],
		// «Сделка есть сделка.»
		[31.9, calmPair(me.a, kis.a, {from: [-1.4, -0.55, 0.5], to: [-1.3, -0.5, 0.48], fov: 30, lookK: 0.95})],
		// тянет его вверх
		[GRASP - 0.2, calmPair(me.a, kis.a, {from: [0, 3.2, 0.3], to: [0, 3.6, 0.4], fov: 40})],
		// кран: двое посреди поля в метели
		[37.4, fn((s, k) => cam(mid.clone().add(v3(4 + 3 * k, 2 + 6 * sm(0, 1, k), 5 + 4 * k)), mid.clone().add(v3(0, 1.0, 0)), 40))],
	]);
	const mood = (t: number) => NIGHT2({snow: 2.2 - 0.5 * sm(20, 30, t), aurora: 0.1 + 0.15 * sm(24, 34, t), fog: 18 - 4 * sm(20, 30, t), pcGone: 1});
	return scene('p3-snow', LEN, b, {shots, mood, fx: Fx, hide: hideSet(mem)});
})();
