import React from 'react';
import {mulberry32} from '../../../lib/rng';
import {BOW_DOWN, FALL_BACK, KNEEL} from '../../anim';
import type {FPose} from '../../rig';
import {cam, cuts, fixed, fn, goTo} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {headAt} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {RIFT3} from '../extras3';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {ANCHOR_AT, PC3} from '../world3';
import {BL3, CALM3, FTS, HWS, KIS3, ME3, run3} from './common3';
import {PurpleEyes} from './p3kit';
import {slot, slotFace} from './sBreak';
import {HIT_BL, HIT_FACE, HIT_KIS, HIT_ME} from './sHit';

// 11. Последний заряд (7:05–7:30). Холм: последнее деление якоря гаснет, якорь
// тёмный. Над телом Кислоты — слабые мерцающие фиолетовые искры; он встаёт
// с фиолетовыми глазами. Заряда больше нет ни у кого, и оба это понимают.
// «Теперь — по-настоящему.» Кислота вскидывает кинжал, ревёт рог FunTime —
// все оставшиеся воины FunTime бросаются на ПК со всех сторон: сверху это
// чёрно-красная лавина вокруг маленького бирюзового кольца.

const LEN = 22.5;
const FADE0 = 1.4;
const FADE1 = 4.4;
const WAKE = 8.6;
export const LAST_SAY = 13.4; // «Теперь — по-настоящему.»
const RAISE = 15.4;
const HORN = 16.0;
// где стоят в начале «Рывка»
const ME_NEXT = v3(2.0, 0, -2.2);
export const BL_NEXT = v3(3.6, 0, 1.4);
const KIS_NEXT = v3(0, 0, -7.4);
const dirOf = (a: number) => v3(Math.sin(a), 0, Math.cos(a));

export const sLast = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);
	const rnd = mulberry32(1101);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 7;
	const ft = () => FTS[j++ % FTS.length];

	// ================= герои
	const kis = st.add(KIS3, HIT_KIS.clone(), HIT_FACE, FALL_BACK);
	kis.a.blood = [{t: 0, level: 0.65}];
	kis.a.deadAt = -5;
	kis.a.wakeAt = WAKE;
	const me = st.add(ME3, HIT_ME.clone(), faceTo(HIT_ME, HIT_KIS), CALM3);
	me.a.blood = [{t: 0, level: 0.45}];
	const bl = st.add(BL3, HIT_BL.clone(), faceTo(HIT_BL, HIT_ME), KNEEL);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.65}];
	st.watch(me, 0, kis);
	st.watch(bl, 0, kis);

	// ================= кольцо у ПК (одного уже нет) и толпа вокруг
	const ring: Puppet[] = [];
	for (let i = 0; i < 15; i++) {
		if (i === 6) {
			st.corpse(hw(), slot(i).multiplyScalar(1.15), slotFace(i), 'side');
			continue;
		}
		const p = st.add(hw(), slot(i), slotFace(i));
		st.watch(p, 0, kis);
		ring.push(p);
	}
	const mass: Puppet[] = [];
	for (let i = 0; i < 52; i++) {
		const a = (i / 52) * Math.PI * 2 + rnd() * 0.08;
		const r0 = 10 + (i % 4) * 2.6 + rnd() * 2;
		const pos = PC3.clone().addScaledVector(dirOf(a), r0);
		if (Math.abs(pos.x - RIFT3.x) < 4.5 && Math.abs(pos.z - RIFT3.z) < 3.5) continue;
		const p = st.add(ft(), pos, a + Math.PI);
		st.watch(p, 0, kis);
		mass.push(p);
	}

	// ================= над телом — слабые искры; встаёт
	st.burst(() =>
		[5.0, 5.7, 6.5, 7.1, 7.6, 8.0, 8.3, 8.6, 8.9].map((t, i) => ({
			t,
			pos: headAt(kis.a, t).add(v3(0, 0.1 + 0.15 * (i % 3), 0)),
			dir: v3(0, 1, 0),
			kind: 'portal' as const,
			power: i < 7 ? 0.18 + 0.03 * i : 0.6,
			seed: 11100 + i,
		})),
	);
	st.sound(5.0, 'block/respawn_anchor/ambient1', 0.4, 0.7);
	st.sound(6.9, 'block/respawn_anchor/ambient2', 0.35, 0.6);
	st.sound(WAKE, 'mob/endermen/portal', 0.7, 0.7);
	st.sound(WAKE + 0.1, 'block/respawn_anchor/set_spawn1', 0.5, 0.6);
	kis
		.hold(WAKE + 0.3)
		.key(WAKE + 1.1, KNEEL, 'io')
		.key(WAKE + 2.0, CALM3, 'io');
	st.watch(kis, WAKE + 0.5, me);
	// отступают на шаг
	st.watch(me, WAKE + 0.2, kis);
	goTo(me, WAKE + 0.6, WAKE + 2.3, ME_NEXT, {walk: true, period: 0.4, face: faceTo(ME_NEXT, HIT_KIS)});
	bl.hold(WAKE + 0.8).key(WAKE + 1.6, BOW_DOWN, 'io');
	goTo(bl, WAKE + 1.8, WAKE + 2.8, BL_NEXT, {walk: true, period: 0.38, face: faceTo(BL_NEXT, HIT_KIS)});
	// оба смотрят на холм: якорь тёмный — и друг на друга
	st.watch(me, 11.2, ANCHOR_AT);
	st.watch(kis, 11.6, ANCHOR_AT);
	st.watch(me, 12.5, kis);
	st.watch(kis, 12.7, me);
	st.track(kis, 12.7, me);
	kis
		.hold(LAST_SAY - 0.3)
		.key(LAST_SAY + 0.2, {...CALM3, lean: 0.12, hp: 0.12}, 'io')
		.key(LAST_SAY + 1.8, CALM3, 'io');
	// кинжал вверх — рог
	const UP: FPose = {...CALM3, aRf: 2.7, aRo: 0.1, eR: 0.05, wpR: 1.2, hp: -0.25, lean: -0.08};
	kis
		.hold(RAISE - 0.3)
		.key(RAISE + 0.15, UP, 'out')
		.hold(HORN + 0.9);
	st.sound(RAISE, 'entity/player/attack/sweep2', 0.5);
	st.sound(HORN, 'item/goat_horn/call3', 1);
	st.sound(HORN + 0.4, 'item/goat_horn/call0', 0.5, 0.9);
	st.sound(HORN + 0.9, 'mob/enderdragon/growl2', 0.4);
	// Кислота уходит в свою толпу на север
	st.track(kis, HORN + 1.0, null);
	st.watch(kis, HORN + 1.0, null);
	run3(kis, HORN + 1.0, [[HORN + 3.4, KIS_NEXT]], {per: 0.2, face: 0});
	st.watch(kis, HORN + 3.6, me);

	// ================= лавина: со всех сторон на ПК
	mass.forEach((p, i) => {
		const a = Math.atan2(p.a.pos.x, p.a.pos.z);
		const to = PC3.clone().addScaledVector(dirOf(a), 6.6 + (i % 3) * 0.9);
		const t0 = HORN + 0.5 + rnd() * 0.9;
		st.watch(p, t0, PC3.clone().setY(1.2));
		run3(p, t0, [[t0 + Math.max(1.4, (p.a.pos.length() - to.length()) / 5.2), to]], {per: 0.19});
		if (i % 6 === 0) st.sound(t0 + 0.3, `mob/enderdragon/growl${(i % 4) + 1}`, 0.12);
	});
	for (let t = HORN + 0.6, i = 0; t < LEN; t += 0.12, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.12);
	// кольцо: щиты и мечи наготове
	ring.forEach((p, i) => {
		st.watch(
			p,
			HORN + 0.3 + (i % 4) * 0.1,
			PC3.clone()
				.addScaledVector(dirOf(slotFace(i)), 10)
				.setY(1.3),
		);
		p.hold(HORN + 0.4).key(HORN + 0.8, p.guard, 'io');
	});
	// первые сшибки о кольцо
	const firsts = ring.slice(0, 5).map((r) => mass.reduce((a, b) => (b.a.pos.distanceTo(r.a.pos) < a.a.pos.distanceTo(r.a.pos) ? b : a)));
	firsts.forEach((f, i) => st.clash(f, ring[i], HORN + 4.3 + i * 0.35, {style: i % 2 ? 'o' : 'h', power: 0.8}));
	st.watch(me, HORN + 0.5, KIS_NEXT);
	st.watch(bl, HORN + 0.5, KIS_NEXT);

	st.sound(0.05, 'ambient/nether/soulsand_valley/wind2', 0.35);
	st.sound(FADE0 + 0.4, 'block/respawn_anchor/deplete1', 0.8);
	st.sound(FADE1 - 0.2, 'block/respawn_anchor/deplete2', 0.9);

	const b = st.build(LEN + 4);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const kH = (t: number) => headAt(kis.a, t);
	const body = HIT_KIS.clone();
	const shots = cuts(b, LENF, [
		// холм: последнее деление гаснет, мерцая
		[0, fixed(ANCHOR_AT.clone().add(v3(-5.2, 2.2, 5.6)), ANCHOR_AT.clone().add(v3(-4.8, 2.0, 5.1)), ANCHOR_AT.clone(), ANCHOR_AT.clone(), 34)],
		// тело на снегу — слабые искры
		[4.6, fixed(body.clone().add(v3(2.4, 0.9, 1.6)), body.clone().add(v3(2.2, 0.8, 1.4)), body.clone().setY(0.3), body.clone().setY(0.25), 38)],
		// 1DEX1 и Bloodu смотрят
		[6.2, calmActor(me.a, [1.4, 0.3, 0.05], [1.25, 0.25, 0.03], 36)],
		// крупно: открывает глаза — фиолетовые
		[
			7.2,
			fn((s) =>
				cam(
					smooth(kH, s, 0.3)
						.add(v3(0, 1.0, 0))
						.addScaledVector(dirOf(HIT_FACE + Math.PI), 0.6),
					smooth(kH, s, 0.3),
					36,
				),
			),
		],
		// встаёт
		[WAKE + 0.4, fixed(body.clone().add(v3(-3.5, 1.2, 2.6)), body.clone().add(v3(-3.2, 1.3, 2.4)), body.clone().setY(0.9), body.clone().setY(1.5), 40)],
		[10.3, calmActor(kis.a, [2.6, 0.5, 0.1], [2.4, 0.45, 0.08], 30)],
		// 1DEX1 смотрит на холм
		[11.2, calmActor(me.a, [1.3, -0.35, 0.05], [1.2, -0.3, 0.04], 34)],
		// якорь — тёмный
		[11.9, fixed(v3(30, 3.0, -22), v3(30.4, 3.0, -22.3), ANCHOR_AT.clone().add(v3(0, 0.6, 0)), ANCHOR_AT.clone().add(v3(0, 0.5, 0)), 11)],
		// глаза в глаза
		[12.6, calmPair(kis.a, me.a, {from: [-2.2, 0.6, 0.45], to: [-2.0, 0.55, 0.4], fov: 34, lookK: 0.8})],
		// «Теперь — по-настоящему.»
		[LAST_SAY - 0.2, calmActor(kis.a, [1.2, 0.25, 0.05], [1.1, 0.2, 0.04], 30)],
		// снизу: кинжал вверх
		[RAISE - 0.3, fixed(HIT_KIS.clone().add(v3(1.6, 0.4, 2.2)), HIT_KIS.clone().add(v3(1.5, 0.35, 2.0)), HIT_KIS.clone().setY(2.2), HIT_KIS.clone().setY(2.4), 44)],
		// рог: толпа вскидывает оружие
		[HORN, fixed(v3(-13, 2.6, -15), v3(-12.4, 2.7, -14.4), v3(0, 1.2, -2), v3(0, 1.2, -1), 48)],
		// сверху: лавина вокруг маленького кольца
		[HORN + 1.1, fn((_s, kk) => cam(v3(1, 30 - 4 * kk, 9 - 2 * kk), v3(0, 0, -0.5), 50))],
		// изнутри кольца
		[HORN + 4.1, fixed(v3(-0.6, 1.3, 1.6), v3(-0.9, 1.3, 1.4), v3(-6, 1.3, 9), v3(-7, 1.3, 8), 46)],
	]);
	const Fx: React.FC<FxProps> = ({t}) => <PurpleEyes a={kis.a} t={t} k={t < WAKE ? 0 : Math.min(1, (t - WAKE) / 0.3)} />;
	const anchor = (t: number) => (t < FADE0 ? 1 : t > FADE1 ? 0 : 1 - (t - FADE0) / (FADE1 - FADE0));
	return scene('p3-last', LENF, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3: (t) => ({pc: 1, blast: 60, rift: 1, dark: 0.5, red: 0.45, snow: 0.35, anchor: anchor(t), crack: 1}), fx: Fx});
})();
