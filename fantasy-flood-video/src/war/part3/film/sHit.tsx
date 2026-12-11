import {BOW_AIM, BOW_DOWN, FALL_BACK, HURT, KNEEL, PIERCED, SLASH_H, THRUST, THRUST_WIND, WIND_H} from '../../anim';
import {cam, cuts, fixed, fn, goTo} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type SceneDef} from '../../film/scene';
import {DAY} from '../../part2/common';
import {sBetray} from '../../part2/sBetray';
import {sSmyrf} from '../../part2/sSmyrf';
import {HOLD, LOW, PINNED, sStorm} from '../../part2/sStorm';
import {headAt, hitBurst, weaponSeg} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {PC3} from '../world3';
import {BL3, CALM3, FTS, HWS, KIS3, ME3, run3} from './common3';
import {MEMORY, excerpt} from './p3kit';
import {BL_END, KIS_END, slot, slotFace} from './sBreak';

// 10. «Бей его!» (6:30–7:05). Зеркало второй части. Кислота прорубается сквозь
// кольцо к раненому Bloodu и заламывает его прямо перед ПК — так же, как
// Дедлонели заламывал Кислоту. «1DEX1, бей его!» 1DEX1 медленно идёт и поднимает
// меч (слоу-мо, сердцебиение), между шагами — короткие вспышки из второй части
// со звуком оттуда же: SMYRF «1DEX1! Помоги!», Дедлонели «1DEX1, бей его!»,
// удар, который убил двоих. Удар: клинок проходит над плечом Bloodu и входит
// только в Кислоту. «Опять?..» — Кислота падает.

const LEN = 22;
const B_PIN = BL_END.clone();
const ME10 = v3(0.4, 0, -4.4);
const FACE = faceTo(B_PIN, ME10); // пара смотрит на 1DEX1
const FWD = v3(Math.sin(FACE), 0, Math.cos(FACE));
const SIDE = v3(FWD.z, 0, -FWD.x); // вправо от Bloodu
const K_HOLD = B_PIN.clone().addScaledVector(FWD, -0.55);
const ME_STRIKE = B_PIN.clone().addScaledVector(FWD, 1.55).addScaledVector(SIDE, 0.32);
const WALK_TO = ME_STRIKE.clone().addScaledVector(FWD, 0.45);
// где кто остаётся после удара (для следующей сцены)
export const HIT_FACE = FACE;
export const HIT_KIS = K_HOLD.clone();
export const HIT_ME = WALK_TO.clone();
export const HIT_BL = B_PIN.clone().addScaledVector(FWD, 0.5).addScaledVector(SIDE, 0.25);
const GRAB = 3.7;
const WALK = 7.0;
const STRIKE = 13.2;
// где сцена режется вспышками из второй части (время сцены)
export const HIT_CUTS = [8.0, 10.6, 12.6];
export const HIT_SHOUT = 5.0;
export const HIT_AGAIN = STRIKE + 1.9; // «Опять?..»

const sHitFull = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 3;
	const ft = () => FTS[j++ % FTS.length];

	// ================= герои
	const me = st.add(ME3, ME10.clone(), faceTo(ME10, B_PIN), CALM3);
	me.a.blood = [{t: 0, level: 0.45}];
	const bl = st.add(BL3, B_PIN.clone(), FACE, BOW_DOWN);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.6}];
	const kis = st.add(KIS3, KIS_END.clone(), FACE);
	kis.a.blood = [{t: 0, level: 0.5}];

	// ================= кольцо у ПК и толпа FunTime: все замирают и смотрят
	const ring: Puppet[] = [];
	for (let i = 0; i < 15; i++) {
		const p = st.add(hw(), slot(i), slotFace(i));
		st.watch(p, 0, slot(i).multiplyScalar(2.4).setY(1.4));
		ring.push(p);
	}
	const mass: Puppet[] = [];
	for (let i = 0; i < 24; i++) {
		const a = (i / 24) * Math.PI * 2 + 0.11;
		if (Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.3) continue;
		const pos = PC3.clone().addScaledVector(v3(Math.sin(a), 0, Math.cos(a)), 9.8 + (i % 3) * 1.4);
		const p = st.add(ft(), pos, a + Math.PI);
		st.watch(p, 0, PC3.clone().setY(1.2));
		mass.push(p);
	}

	// ================= Кислота прорубается к Bloodu
	const victim = ring[6]; // на его пути — с северо-востока
	const vAt = slot(6);
	st.face(kis, 0, victim);
	st.face(victim, 0, kis);
	run3(kis, 0.2, [[1.0, vAt.clone().addScaledVector(vAt.clone().normalize(), 1.35)]], {per: 0.19});
	st.kill(kis, victim, 1.3, {fall: 'side', crit: true, slow: 0.8});
	st.face(kis, 1.6, null);
	run3(kis, 1.75, [
		[2.6, v3(5.8, 0, -1.4)],
		[3.3, K_HOLD.clone()],
	]);
	// Bloodu видит его и вскидывает лук — не успевает
	st.watch(bl, 0, kis);
	st.track(bl, 1.4, kis);
	bl.hold(2.0).key(2.5, BOW_AIM, 'io');
	// выбивает лук в сторону
	kis.key(3.45, WIND_H, 'io').key(3.6, SLASH_H, 'in');
	bl.hit(3.6);
	bl.key(3.62, BOW_AIM).key(3.68, HURT, 'out');
	st.sound(3.6, 'damage/hit1', 0.9);
	st.sound(3.6, 'entity/player/attack/strong2', 0.8);
	// захват сзади: оба лицом к 1DEX1
	st.track(bl, GRAB - 0.1, ME10);
	st.track(kis, GRAB - 0.1, ME10);
	st.watch(kis, GRAB, me);
	st.watch(bl, GRAB + 0.3, me);
	bl.key(GRAB + 0.15, PINNED, 'out');
	kis.key(GRAB + 0.1, HOLD, 'out');
	st.sound(GRAB, 'damage/hit2', 0.8);
	st.sound(GRAB + 0.05, 'item/armor/equip_netherite1', 0.6);
	// вырывается; Кислота держит, кричит
	let s = 1;
	for (let t = GRAB + 0.7; t < STRIKE - 0.3; t += 0.75, s = -s) {
		const shout = t > HIT_SHOUT - 0.4 && t < HIT_SHOUT + 1.6;
		bl.key(t, {...PINNED, twist: s * 0.22, hy: s * 0.2, lean: -0.04 + 0.05 * s}, 'io');
		kis.key(t + 0.08, shout ? {...HOLD, hy: 0.12, hp: -0.15, lean: 0.2} : {...HOLD, twist: -s * 0.1, hy: 0.05}, 'io');
	}

	// ================= 1DEX1: «бей его!» — медленно идёт, меч поднимается
	st.watch(me, 0, kis);
	st.watch(me, GRAB, bl);
	st.watch(me, HIT_SHOUT + 0.3, kis);
	me.hold(WALK - 0.5).key(WALK, {...LOW, hp: 0.1}, 'io');
	goTo(me, WALK + 0.1, STRIKE - 0.75, WALK_TO, {walk: true, period: 0.62, arms: {...LOW, aRf: 0.45, hp: 0.1}});
	for (let t = WALK + 0.4, i = 0; t < STRIKE - 0.75; t += 0.62, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.45);
	me.key(STRIKE - 0.35, THRUST_WIND, 'io');
	st.watch(me, STRIKE - 2.0, kis);
	// меч загорается, как тогда
	const tip = (t: number) => weaponSeg(me.a, t)[1];
	st.burst(() => [9.5, 10.2, 11.0, 11.8, 12.4, 12.9].map((t, i) => ({t, pos: tip(t), dir: v3(0, 1, 0), kind: 'magic' as const, power: 0.22, seed: 9500 + i})));
	// сердце и тишина
	for (let t = WALK + 0.2, i = 0; t < STRIKE; t += 0.62, i++) st.sound(t, `mob/warden/heartbeat_${(i % 4) + 1}`, 0.7);
	st.slow(WALK, 9.5, 0.55);

	// ================= удар: над плечом Bloodu — только в Кислоту
	me.step(0.45);
	me.key(STRIKE, {...THRUST, aRf: THRUST.aRf + 0.22, hp: -0.12}, 'in');
	st.slow(STRIKE - 0.12, 2.6, 0.14);
	kis.hit(STRIKE);
	kis.key(STRIKE + 0.12, {...PIERCED, hy: 0, hp: -0.2}, 'out');
	bl.key(STRIKE + 0.1, {...PINNED, hy: -0.45, twist: -0.2, lean: 0.1}, 'out');
	st.burst(() => [...hitBurst(me.a, kis.a, STRIKE, 'armor', 0.95, undefined, 1.5)]);
	st.burst(() =>
		[STRIKE + 0.05, STRIKE + 0.2].map((t, i) => ({
			t,
			pos: tip(t),
			dir: FWD.clone()
				.negate()
				.add(v3(0, 0.3, 0)),
			kind: 'magic' as const,
			power: 0.5,
			seed: 9520 + i,
		})),
	);
	st.bleed(kis, STRIKE, 0.3);
	st.sound(STRIKE - 0.05, 'entity/player/attack/sweep3', 0.7);
	st.sound(STRIKE, 'entity/player/attack/crit1', 1);
	st.sound(STRIKE + 0.02, 'damage/hit1', 1);
	// Bloodu вырывается из рук и падает на колено
	bl.key(STRIKE + 0.7, HURT, 'out');
	bl.step(0.5, 0.25).key(STRIKE + 1.3, KNEEL, 'io');
	st.watch(bl, STRIKE + 1.4, me);
	// «Опять?..» — и падает навзничь
	kis.key(HIT_AGAIN, {...PIERCED, hy: 0, hp: 0.15}, 'io').key(HIT_AGAIN + 1.4, {...PIERCED, hp: -0.1}, 'io');
	st.watch(kis, STRIKE + 0.3, me);
	me.hold(HIT_AGAIN + 1.6);
	me.step(-0.45);
	me.key(HIT_AGAIN + 2.0, THRUST_WIND, 'io').key(HIT_AGAIN + 2.8, LOW, 'io');
	kis.key(HIT_AGAIN + 2.1, {...HURT, lean: -0.2}, 'out');
	kis.a.deadAt = HIT_AGAIN + 2.7;
	kis.key(HIT_AGAIN + 2.7, FALL_BACK, 'in');
	st.sound(HIT_AGAIN + 2.7, 'damage/fallbig', 0.8);
	st.sound(HIT_AGAIN + 2.72, 'dig/snow2', 0.7);
	st.watch(me, HIT_AGAIN + 3.0, bl);

	st.sound(0.05, 'ambient/nether/soulsand_valley/wind3', 0.35);
	for (let t = 0.3, i = 0; t < WALK; t += 0.9, i++) st.sound(t, `item/armor/equip_netherite${(i % 4) + 1}`, 0.07);

	const b = st.build(LEN + 4);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;
	const fWalk0 = b.clock.F(WALK);
	const fWalk1 = b.clock.F(STRIKE + 0.4);

	const meH = (t: number) => headAt(me.a, t);
	const front = B_PIN.clone().addScaledVector(FWD, 2.4).addScaledVector(SIDE, -0.5);
	const prof = B_PIN.clone().addScaledVector(FWD, 0.8).addScaledVector(SIDE, -3.4);
	const shots = cuts(b, LENF, [
		// с севера: Кислота врубается в кольцо
		[0, fixed(v3(-6, 2.2, -12.5), v3(-5.4, 2.1, -12.0), v3(1, 1.2, -5), v3(2, 1.2, -4), 44)],
		[1.0, calmPair(kis.a, victim.a, {from: [0.2, 3.0, 0.4], to: [0.3, 2.8, 0.35], fov: 40})],
		// Bloodu вскидывает лук
		[1.9, calmActor(bl.a, [1.5, -0.5, 0.1], [1.35, -0.45, 0.08], 38)],
		// Кислота сзади — заламывает
		[2.9, fixed(prof.clone().setY(1.5), prof.clone().addScaledVector(SIDE, 0.3).setY(1.5), B_PIN.clone().setY(1.3), B_PIN.clone().setY(1.4), 40)],
		// спереди: Bloodu в замке, за плечом — Кислота, рядом ПК
		[4.1, fixed(front.clone().setY(1.55), front.clone().addScaledVector(FWD, -0.2).setY(1.55), B_PIN.clone().setY(1.55), B_PIN.clone().setY(1.6), 38)],
		// «1DEX1, бей его!»
		[HIT_SHOUT - 0.2, calmActor(kis.a, [1.4, 0.35, 0.08], [1.25, 0.3, 0.06], 34)],
		// 1DEX1 слышит
		[6.2, calmActor(me.a, [1.3, 0.25, 0.05], [1.15, 0.2, 0.03], 34)],
		// из-за плеча 1DEX1: шаг
		[WALK, calmPair(me.a, bl.a, {from: [-2.4, 0.6, 0.5], to: [-2.0, 0.55, 0.45], fov: 36, lookK: 0.8})],
		// низко спереди: идёт на камеру
		[HIT_CUTS[0], fn((ss) => cam(ME_STRIKE.clone().addScaledVector(SIDE, 0.6).setY(0.9), smooth(meH, ss, 0.3), 40))],
		// меч поднимается, горит
		[
			9.3,
			fn((ss) =>
				cam(
					smooth(tip, ss, 0.3)
						.add(SIDE.clone().multiplyScalar(0.9))
						.add(v3(0, 0.25, 0)),
					smooth(tip, ss, 0.3),
					36,
				),
			),
		],
		// из-за плеча: ближе
		[HIT_CUTS[1], calmPair(me.a, kis.a, {from: [-1.9, 0.5, 0.35], to: [-1.6, 0.45, 0.3], fov: 34, lookK: 0.85})],
		// Кислота ухмыляется
		[11.6, calmActor(kis.a, [1.3, -0.3, 0.06], [1.2, -0.25, 0.05], 32)],
		// в профиль: выпад над плечом Bloodu — в Кислоту
		[HIT_CUTS[2], fixed(prof.clone().setY(1.6), prof.clone().addScaledVector(FWD, 0.2).setY(1.6), B_PIN.clone().addScaledVector(FWD, 0.5).setY(1.5), B_PIN.clone().setY(1.55), 40)],
		// «Опять?..»
		[STRIKE + 1.4, calmActor(kis.a, [1.2, 0.3, 0.06], [1.1, 0.28, 0.05], 30)],
		// Bloodu на колене смотрит на 1DEX1
		[HIT_AGAIN + 1.6, calmActor(bl.a, [1.4, -0.4, 0.0], [1.25, -0.35, 0.0], 36)],
		// Кислота падает
		[
			HIT_AGAIN + 2.4,
			fixed(front.clone().addScaledVector(SIDE, 2.2).setY(1.0), front.clone().addScaledVector(SIDE, 2.0).setY(1.1), K_HOLD.clone().setY(0.8), K_HOLD.clone().addScaledVector(FWD, -1).setY(0.4), 42),
		],
		// 1DEX1 стоит над ним
		[HIT_AGAIN + 3.6, calmActor(me.a, [1.4, -0.3, 0.1], [1.3, -0.25, 0.08], 36)],
		// сверху: кольцо и толпа замерли
		[HIT_AGAIN + 5.0, fn((_ss, kk) => cam(v3(-3, 13 + 3 * kk, 15 + 2 * kk), v3(1.5, 0, -1), 46))],
	]);
	return scene('p3-hit', LENF, b, {
		shots,
		mood: () => DAY(),
		world: 'spawn3',
		spawn3: () => ({pc: 1, blast: 60, rift: 1, dark: 0.5, red: 0.4, snow: 0.35, anchor: 1, crack: 1}),
		// во время шага — глухо, как под водой
		audio: (ft) => ({muffle: ft > fWalk0 && ft < fWalk1 ? 0.7 : 0, gain: 1}),
	});
})();

// ---------------------------------------------------------------- вспышки из второй части
const flash = (def: SceneDef, id: string, f0: number, f1: number) => excerpt(def, id, def.clock.S(f0), def.clock.S(f1), {filter: MEMORY, gain: 0.8, flash: 0.25});
// SMYRF бежит к нему: «1DEX1! Помоги!» (22.8 с от начала той сцены)
export const sFlashSmyrf = flash(sSmyrf, 'p3-flash-smyrf', 22.3, 24.9);
// Дедлонели: «1DEX1, бей его!» (64.4)
export const sFlashStorm = flash(sStorm, 'p3-flash-storm', 63.9, 66.4);
// удар, который убил двоих
export const sFlashBetray = excerpt(sBetray, 'p3-flash-betray', 3.82, 4.12, {filter: MEMORY, gain: 0.8, flash: 0.25});

// сцена режется вспышками: четыре куска одной сцены
const part = (id: string, s0: number, s1: number) => excerpt(sHitFull, id, s0, s1, {flash: 0});
export const sHit = part('p3-hit', 0, HIT_CUTS[0]);
export const sHit2 = part('p3-hit-2', HIT_CUTS[0], HIT_CUTS[1]);
export const sHit3 = part('p3-hit-3', HIT_CUTS[1], HIT_CUTS[2]);
export const sHit4 = part('p3-hit-4', HIT_CUTS[2], LEN);
// для мест под голос: секунда фильма от начала куска
export const hitFt = (s: number, from = 0) => sHitFull.clock.F(s) - sHitFull.clock.F(from);
