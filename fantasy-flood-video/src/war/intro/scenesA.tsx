import type {FPose} from '../rig';
import {headAt, matsAt} from '../stage';
import {Stage, v3, type Puppet} from '../film/kit';
import {NIGHT, cam, cuts, fixed, fn} from '../film/common';
import {lerp, scene, type SceneDef} from '../film/scene';
import type {TownState} from './TownView';
import {BED_SIT, BITE, EAR, PLATE, SIT, SIT_DESK, SLEEP, atEar, talk} from './kit';
import {SPOTS} from './town';

// Начало фильма, часть 1: ночь в городке. 1DEX1 спит, Зако смотрит ролик,
// Дедлонели ужинает. Нефор звонит всем троим сразу: экран на четыре части.

const N = Math.PI; // лицом на север (-z)

// звонок мобильного: настоящая запись (Freesound «Cellphone ringing», jourblue, CC0),
// одна трель 1.86 с, пауза; на ответе трель обрывается вместе со сценой
export const ringtone = (st: Stage, t0: number, t1: number, v = 0.55) => {
	for (let t = t0; t < t1 - 0.4; t += 3.0) st.sound(t, 'phone/ring', v);
};
// Укус как в Minecraft: еда у самого рта, мелко подрагивает вверх-вниз, каждые 0.2 с —
// хруст и крошки изо рта. base — поза, из которой подносит еду и куда возвращает руку.
const MOUTH = v3(0, 1.5, 4.6);
const bite = (st: Stage, d: Puppet, t: number, base: FPose, i: number, dur = 0.8) => {
	const at = {...base, ...BITE, hp: base.hp + 0.08};
	d.key(t, base);
	d.key(t + 0.3, at, 'out');
	let k = 0;
	for (let u = t + 0.3; u < t + 0.3 + dur - 1e-6; u += 0.1, k++) d.key(u + 0.1, {...at, eR: at.eR + (k % 2 ? -0.06 : 0.1), hp: at.hp + (k % 2 ? 0 : 0.04)}, 'io');
	d.key(t + 0.65 + dur, base, 'io');
	for (let u = t + 0.35, j = 0; u < t + 0.3 + dur; u += 0.2, j++) {
		st.sound(u, `random/eat${((i + j) % 3) + 1}`, 0.6, 0.85 + 0.1 * ((i + j) % 4));
		const tt = u;
		st.burst(() => ({
			t: tt,
			pos: MOUTH.clone().applyMatrix4(matsAt(d.a, tt).head),
			dir: v3(0, -0.3, 1)
				.applyMatrix4(matsAt(d.a, tt).body)
				.sub(v3(0, 0, 0).applyMatrix4(matsAt(d.a, tt).body)),
			kind: 'crumbs',
			seed: 900 + i * 10 + j,
		}));
	}
};

const ME_POS = v3(SPOTS.bed.head.x, 0, 12.03);
const ZAKO_POS = SPOTS.zakoChair.clone().add(v3(0, 0, -0.08));
const DEAD_POS = SPOTS.deadChair.clone().add(v3(0, 0, 0.08));
const ROOMS: TownState = {night: 0.35, snow: 0};

// дыхание спящего
const sleepBreath = (p: Puppet, t0: number, t1: number) => {
	for (let t = t0 + 0.8, i = 0; t < t1; t += 1.6, i++) p.key(t, {...SLEEP, lean: i % 2 ? 0.03 : 0, hp: SLEEP.hp + (i % 2 ? 0.03 : 0)});
};

// ------------------------------------------------------------------ 1. Ночь над городком (7 с)
const sTown = (() => {
	const LEN = 7;
	const st = new Stage();
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind1', 0.3);
	st.sound(3.5, 'ambient/nether/soulsand_valley/wind3', 0.25);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [[0, fixed(v3(10, 30, 44), v3(-24.2, 2.7, 0.8), v3(-6, 2, -2), v3(-24.4, 1.6, 6.5), 50)]]);
	return scene('town-night', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: () => ({snow: 0.8})});
})();

// ------------------------------------------------------------------ 2. 1DEX1 спит (6.5 с)
const sSleep = (() => {
	const LEN = 6.5;
	const st = new Stage();
	const me = st.add('me_home', ME_POS, N, SLEEP);
	sleepBreath(me, 0, LEN);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(-23.6, 2.9, 7.6), v3(-24.6, 2.5, 8.6), v3(-29, 0.7, 12.2), v3(-29.1, 0.8, 12.5), 44)],
		[3.4, fn((s, k) => cam(v3(lerp(-27.9, -28.1, k), 2.35, lerp(11.6, 11.9, k)), headAt(me.a, s), 34))],
	]);
	return scene('me-sleep', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: () => ({...ROOMS, phones: {me: 0}, lights: ['me_moon', 'street', 'bar_a', 'bar_b', 'bar_c']})});
})();

// ------------------------------------------------------------------ 3. Зако смотрит ролик (7 с)
const sZako = (() => {
	const LEN = 7;
	const st = new Stage();
	const z = st.add('zako_home', ZAKO_POS, 0, SIT_DESK);
	z.key(1.2, {...SIT_DESK, hp: 0.08});
	// смеётся над роликом: откинулся, плечи трясутся
	z.key(3.4, {...SIT_DESK, lean: -0.05, hp: -0.25, aLf: 0.5, eL: 0.9});
	for (let t = 3.6, i = 0; t < 4.6; t += 0.12, i++) z.key(t, {...SIT_DESK, lean: i % 2 ? -0.12 : -0.02, hp: -0.3, aLf: 0.5, eL: 0.9});
	z.key(5.2, SIT_DESK);
	st.sound(1.0, 'random/click', 0.4);
	st.sound(2.6, 'random/click', 0.35);
	const b = st.build(LEN);
	const za = z.a;
	const shots = cuts(b, LEN, [
		[0, fixed(v3(23.0, 2.75, 10.2), v3(23.3, 2.55, 10.9), v3(24.5, 1.7, 13.75), v3(24.5, 1.7, 13.75), 44)],
		[3.3, fn((s, k) => cam(v3(lerp(25.9, 25.6, k), 1.95, lerp(13.4, 13.3, k)), headAt(za, s).add(v3(0, -0.1, 0)), 40))],
	]);
	return scene('zako-pc', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: () => ({...ROOMS, phones: {zako: 0}, video: true})});
})();

// ------------------------------------------------------------------ 4. Дедлонели ужинает (7 с)
const sDinner = (() => {
	const LEN = 7;
	const st = new Stage();
	const d = st.add('deadlonely_home', DEAD_POS, N, {...SIT, ...PLATE});
	d.a.swaps = [{t: 0, right: 'bread'}];
	[0.4, 2.2, 4.0, 5.6].forEach((t, i) => bite(st, d, t, {...SIT, ...PLATE}, i));
	const b = st.build(LEN);
	const da = d.a;
	const shots = cuts(b, LEN, [
		[0, fixed(v3(-30.9, 2.6, -12.3), v3(-30.4, 2.45, -12.0), v3(-28.5, 1.3, -8.8), v3(-28.5, 1.35, -8.7), 42)],
		[3.6, fn((s, k) => cam(v3(lerp(-27.0, -27.2, k), 1.85, lerp(-11.3, -11.1, k)), headAt(da, s).add(v3(0, -0.15, 0)), 38))],
	]);
	return scene('dead-dinner', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: () => ({...ROOMS, phones: {dead: 0}})});
})();

// ------------------------------------------------------------------ 5. Звонок: у всех троих сразу (8 с)
const sRing = (() => {
	const LEN = 8;
	const st = new Stage();
	const me = st.add('me_home', ME_POS, N, SLEEP);
	const z = st.add('zako_home', ZAKO_POS, 0, SIT_DESK);
	const d = st.add('deadlonely_home', DEAD_POS, N, {...SIT, ...PLATE});
	d.a.swaps = [{t: 0, right: 'bread'}];
	// 1DEX1 просыпается, поворачивает голову к тумбочке и берёт телефон
	sleepBreath(me, 0, 0.9);
	me.key(1.0, {...SLEEP, hy: -0.4, hp: 0.25});
	me.key(1.5, {...SLEEP, hy: -0.85, hp: 0.35}, 'out');
	me.key(1.9, {...SLEEP, hy: -0.85, hp: 0.35, aRo: 1.35, aRf: 0.35, eR: 0.2}, 'io');
	me.key(2.3, {...SLEEP, hy: -0.85, hp: 0.35, aRo: 1.45, aRf: 0.42, eR: 0.1});
	me.a.swaps = [{t: 2.3, right: 'phone'}];
	me.key(2.7, {...SLEEP, hy: -0.4, hp: 0.4, aRo: 0.8, aRf: 1.2, eR: 1.4}, 'io');
	// Зако оборачивается на телефон слева, берёт его
	z.key(3.0, SIT_DESK);
	z.key(3.4, {...SIT_DESK, hy: 0.55, hp: 0.3}, 'out');
	z.key(4.1, {...SIT_DESK, hy: 0.55, hp: 0.35, aRf: 1.1, aRo: -0.2, eR: 0.3}, 'io');
	z.key(4.6, {...SIT_DESK, hy: 0.6, hp: 0.38, aRf: 1.05, aRo: -0.28, eR: 0.25});
	z.a.swaps = [{t: 4.6, right: 'phone'}];
	z.key(5.1, {...SIT, ...EAR}, 'io');
	// Дедлонели застыл с курицей, косится на телефон, берёт левой
	d.key(5.4, {...SIT, ...BITE, hp: 0.12});
	d.key(5.8, {...SIT, ...BITE, hp: 0.4, hy: 0.45}, 'out');
	d.key(6.6, {...SIT, ...BITE, hp: 0.45, hy: 0.5, aLf: 1.05, aLo: 0.25, eL: 0.25}, 'io');
	d.key(7.0, {...SIT, ...BITE, hp: 0.45, hy: 0.5, aLf: 1.0, aLo: 0.3, eL: 0.2});
	d.a.swaps.push({t: 7.0, left: 'phone'});
	d.key(7.6, {...SIT, ...PLATE, aLf: 0.75, aLo: 0.55, eL: 2.35, wpL: 0, wrL: 0.4, hy: 0.12, hr: 0.08}, 'io');
	ringtone(st, 0.15, 7.0);
	st.sound(2.3, 'item/armor/equip_generic1', 0.5);
	st.sound(4.6, 'item/armor/equip_generic2', 0.5);
	st.sound(7.0, 'item/armor/equip_generic3', 0.5);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(-27.05, 1.25, 12.75), v3(-27.1, 1.2, 12.85), SPOTS.nightstand, SPOTS.nightstand.clone().add(v3(0, 0.05, 0)), 36)],
		[1.2, fn((s, k) => cam(v3(lerp(-27.4, -27.6, k), 1.75, lerp(11.8, 12.0, k)), headAt(me.a, s).add(v3(0.15, -0.05, 0)), 40))],
		[2.85, fixed(v3(22.4, 1.6, 12.4), v3(22.45, 1.55, 12.5), SPOTS.zakoPhone, SPOTS.zakoPhone.clone().add(v3(0, 0.05, 0)), 38)],
		[3.8, fn((s, k) => cam(v3(lerp(25.8, 25.6, k), 1.9, lerp(13.2, 13.1, k)), headAt(z.a, s).add(v3(-0.25, -0.15, 0)), 42))],
		[5.3, fixed(v3(-30.4, 1.6, -10.6), v3(-30.35, 1.55, -10.5), SPOTS.deadPhone, SPOTS.deadPhone.clone().add(v3(0, 0.05, 0)), 36)],
		[6.4, fn((s, k) => cam(v3(lerp(-30.6, -30.4, k), 1.85, lerp(-11.4, -11.6, k)), headAt(d.a, s).add(v3(-0.2, -0.2, 0)), 40))],
	]);
	const town = (t: number): TownState => ({...ROOMS, phones: {...(t < 2.3 ? {me: 1} : {}), ...(t < 4.6 ? {zako: 1} : {}), ...(t < 7.0 ? {dead: 1} : {})}});
	return scene('ring', LEN, b, {shots, mood: () => NIGHT, world: 'town', town});
})();

// ------------------------------------------------------------------ 6. Нефор звонит у бара (4 с), потом экран на четыре части (12 с)
const NEF_POS = SPOTS.neforCall.clone();
const NEF_STAND = atEar({...SIT, air: 0, y: 0, lRf: 0, kR: 0, lLf: 0, kL: 0, lRo: 0.03, lLo: 0.03, lean: 0.06, aLf: 0.25, aLo: 0.12, eL: 0.5});

// реплики звонка (время сцены «на четыре части»)
export const CALL_LINES = {nefor1: [-3.4, 6.2], me: [3.2, 2.2], zako: [5.8, 1.8], nefor2: [8.0, 1.6], dead: [10.0, 2.0]} as const;

const sCallNefor = (() => {
	const LEN = 4;
	const st = new Stage();
	const n = st.add('nefor_home', NEF_POS, 0.25, NEF_STAND);
	n.a.swaps = [{t: 0, right: 'phone'}];
	n.key(0.4, NEF_STAND);
	talk(n, 0.6, LEN, 1);
	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.3);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [[0, fn((s, k) => cam(v3(lerp(4.6, 4.3, k), 2.0, lerp(3.4, 2.4, k)), headAt(n.a, s).add(v3(0, -0.2, 0)), 38))]]);
	return scene('call-nefor', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: () => ({snow: 1.0})});
})();

const sCallSplit = (() => {
	const LEN = 13;
	const st = new Stage();
	const n = st.add('nefor_home', NEF_POS, 0.25, NEF_STAND);
	n.a.swaps = [{t: 0, right: 'phone'}];
	const meSit = atEar(BED_SIT);
	const me = st.add('me_home', v3(ME_POS.x, 0, 12.75), N, meSit);
	me.a.swaps = [{t: 0, right: 'phone'}];
	const z = st.add('zako_home', ZAKO_POS, 0, {...SIT, ...EAR});
	z.a.swaps = [{t: 0, right: 'phone'}];
	const dEar = {...SIT, ...PLATE, aLf: 0.75, aLo: 0.55, eL: 2.35, wpL: 0, wrL: 0.4, hy: 0.12, hr: 0.08};
	const d = st.add('deadlonely_home', DEAD_POS, N, dEar);
	d.a.swaps = [{t: 0, right: 'bread', left: 'phone'}];
	// Нефор: «...очень срочный» — потом слушает; 1DEX1 сонно трёт глаза; Зако косится на монитор
	talk(n, 0, CALL_LINES.nefor1[0] + CALL_LINES.nefor1[1], 2);
	n.hold(CALL_LINES.nefor2[0]);
	talk(n, CALL_LINES.nefor2[0], CALL_LINES.nefor2[0] + CALL_LINES.nefor2[1] + 0.2, 3);
	me.key(0.6, {...meSit, hp: 0.3});
	me.key(1.6, {...meSit, hp: 0.1, aLf: 1.6, aLo: 0.1, eL: 2.2}, 'io');
	me.key(2.8, {...meSit, hp: 0.15}, 'io');
	talk(me, CALL_LINES.me[0], CALL_LINES.me[0] + CALL_LINES.me[1], 4, false);
	z.key(1.5, {...SIT, ...EAR, hy: 0.1});
	z.key(4.6, {...SIT, ...EAR, hy: -0.35, hp: 0.25}, 'io');
	talk(z, CALL_LINES.zako[0], CALL_LINES.zako[0] + CALL_LINES.zako[1], 5);
	// Дедлонели жуёт, слушает
	[1.0, 4.5, 7.4].forEach((t, i) => bite(st, d, t, dEar, i, 0.6));
	talk(d, CALL_LINES.dead[0], CALL_LINES.dead[0] + CALL_LINES.dead[1], 6, false);
	const b = st.build(LEN);
	const nef = fn((s, k) => cam(v3(lerp(4.3, 4.1, k), 2.0, lerp(2.4, 2.0, k)), headAt(n.a, s).add(v3(0, -0.25, 0)), 40));
	const meV = fn((s, k) => cam(v3(lerp(-27.2, -27.4, k), 1.95, lerp(10.6, 10.9, k)), headAt(me.a, s).add(v3(0, -0.2, 0)), 42));
	const zaV = fn((s, k) => cam(v3(lerp(25.9, 25.7, k), 1.9, lerp(13.3, 13.2, k)), headAt(z.a, s).add(v3(-0.1, -0.2, 0)), 42));
	const deV = fn((s, k) => cam(v3(lerp(-30.6, -30.5, k), 1.9, lerp(-11.5, -11.6, k)), headAt(d.a, s).add(v3(0, -0.2, 0)), 42));
	const one = (mk: typeof nef) => cuts(b, LEN, [[0, mk]]);
	const g = 0.003;
	const h = 0.5 - g;
	return scene('call-split', LEN, b, {
		shots: one(nef),
		mood: () => NIGHT,
		world: 'town',
		town: () => ({snow: 1.0, night: 0.6, phones: {}}),
		split: [
			{rect: [0, 0, h, h], shots: one(nef)},
			{rect: [0.5 + g, 0, h, h], shots: one(meV)},
			{rect: [0, 0.5 + g, h, h], shots: one(zaV)},
			{rect: [0.5 + g, 0.5 + g, h, h], shots: one(deV)},
		],
	});
})();

export const INTRO_A: SceneDef[] = [sTown, sSleep, sZako, sDinner, sRing, sCallNefor, sCallSplit];
