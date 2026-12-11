import {FALL_BACK, HURT, KNEEL, LAND, LAUNCH, SLASH_H, THROW_DOWN, THROW_UP, WIND_H} from '../anim';
import {K, P, type FPose} from '../rig';
import {chestAt} from '../stage';
import {Stage, faceTo, v3, who} from '../film/kit';
import {actor, chase, cuts, fixed, goTo, pair} from '../film/common';
import type {Flight} from '../film/fx';
import {scene} from '../film/scene';
import {SIT} from '../intro/kit';
import {NIGHT2, hideSet, memorial, slide, sneak, turn, walkPath} from './common';

// 4. Ночь (1:45–2:35): Дедлонели, ещё в крови, сторожит ПК — сидит на краю
// второго яруса постамента. Из леса крадётся Кислота с кинжалом. «Кислота…
// опять ты?» Дедлонели спрыгивает навстречу, бой на серпах. Кислота рвётся к
// ступеням — Дедлонели сдёргивает его вниз. Кислота бросает эндер-жемчуг в лес
// и исчезает за миг до удара. Дедлонели поднимается к ПК и садится у него.

const SOUTH = 0;
const NORTH = Math.PI;
export const SIT_AT = v3(1.8, 1.5, -13.2); // на краю второго яруса (верх — высота 2), ноги свисают
const PC_SIT = v3(1.7, 3, -16.6); // спиной к ПК на верхнем ярусе

// сидит, уронив голову; серпы на коленях
export const SIT_TIRED: FPose = {...SIT, lean: 0.18, hp: 0.38, aRf: 0.55, aRo: 0.1, eR: 0.95, wpR: 1.3, aLf: 0.55, aLo: 0.1, eL: 0.95, wpL: 1.3};
// сидит на полу у ПК: ноги вперёд, руки на коленях
const FLOOR: FPose = P({
	air: 1,
	y: -10 * K,
	lRf: 1.5,
	kR: 0.5,
	lLf: 1.4,
	kL: 0.35,
	lRo: 0.12,
	lLo: 0.1,
	lean: -0.05,
	hp: 0.25,
	aRf: 0.45,
	aRo: 0.2,
	eR: 0.7,
	wpR: 1.3,
	aLf: 0.45,
	aLo: 0.2,
	eL: 0.7,
	wpL: 1.3,
});
// держится за бок, тяжело дышит
const PANT: FPose = P({lRo: 0.06, lLo: 0.06, lean: 0.3, hp: 0.15, aRf: 0.15, aRo: 0.14, eR: 0.4, wpR: 1.2, aLf: 0.6, aLo: -0.15, eL: 1.7, wpL: 1.3});

export const sNight = (() => {
	const st = new Stage();
	const LEN = 50;
	const mem = memorial(st);

	const dead = st.add('deadlonely', SIT_AT.clone(), SOUTH, SIT_TIRED);
	dead.a.blood = [
		{t: 0, level: 0.5},
		{t: 16.4, level: 0.75},
	];
	const KIS = {...who('kislota'), id: 'kislota_p2', right: 'dagger' as const};
	const K0 = v3(19, 0, -4.5);
	const K1 = v3(9.5, 0, -6.8);
	const kis = st.add(KIS, K0, faceTo(K0, K1));
	kis.a.blood = [
		{t: 18.2, level: 0.25},
		{t: 24.45, level: 0.5},
	];

	// ---- сидит, дремлет; дыхание — голова чуть качается
	for (let t = 0.8; t < 8.2; t += 1.6) dead.key(t, {...SIT_TIRED, hp: 0.44}, 'io').key(t + 0.8, SIT_TIRED, 'io');
	// ---- Кислота крадётся из леса
	sneak(kis, 2.5, 10.3, K1);
	for (let t = 2.9, i = 0; t < 10.2; t += 0.84, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.18);
	// Дедлонели поднимает голову и смотрит на него
	dead.key(8.7, {...SIT_TIRED, hp: -0.05, lean: 0.08}, 'io');
	dead.key(9.6, {...SIT_TIRED, hp: -0.05, lean: 0.08, hy: 0.55}, 'io');
	dead.hold(11.8);
	// «Кислота… опять ты?» (11.0) — Кислота выпрямляется
	kis.key(11.6, kis.guard, 'io');
	// встаёт на нижний ярус и спрыгивает
	slide(dead, 11.9, 12.5, v3(1.8, 1.0, -12.3), {e: 'io'});
	dead.key(12.4, dead.guard, 'io');
	slide(dead, 12.7, 13.2, v3(2.0, 0, -10.4), {e: 'in'});
	dead
		.key(12.85, {...LAUNCH, air: 1, aRf: 1.4, aLf: 1.4}, 'out')
		.key(13.2, LAND, 'in')
		.key(13.45, dead.guard, 'out');
	st.sound(13.2, 'step/snow2', 0.9);
	// сходятся: Дедлонели лицом на восток, Кислота — на запад
	const D1 = v3(2.3, 0, -8.4);
	const K2 = v3(4.8, 0, -8.4);
	goTo(dead, 13.5, 14.1, D1, {face: Math.PI / 2});
	goTo(kis, 12.9, 14.1, K2, {face: -Math.PI / 2});

	// ---- бой
	st.clash(kis, dead, 14.8, {style: 'thrust'});
	st.clash(dead, kis, 15.6, {style: 'h'});
	st.hit(kis, dead, 16.35, {style: 'o', knock: 0.3});
	st.clash(dead, kis, 17.3, {style: 'o'});
	st.hit(dead, kis, 18.15, {style: 'h', knock: 0.45});

	// Кислота проскакивает мимо к ступеням, Дедлонели за ним
	const STAIR = v3(1.4, 0, -10.6);
	goTo(kis, 19.0, 19.85, STAIR);
	slide(kis, 19.9, 20.25, v3(1.3, 1.0, -11.7), {e: 'out'});
	kis.key(20.0, {...LAUNCH, air: 1}, 'out').key(20.3, kis.guard, 'in');
	goTo(dead, 19.25, 20.1, v3(2.1, 0, -9.7), {face: NORTH});
	// сдёргивает его серпом за спину и бросает на снег
	dead.key(20.35, WIND_H, 'out').key(20.6, SLASH_H, 'in').key(21.0, dead.guard, 'io');
	kis.hit(20.6);
	const KF = v3(4.4, 0, -9.4);
	slide(kis, 20.6, 21.2, KF, {e: 'in', face: faceTo(KF, v3(2.1, 0, -9.7))});
	kis.key(20.75, {...HURT, air: 1}, 'out').key(21.2, FALL_BACK, 'in');
	st.slow(20.45, 0.6, 0.35);
	st.shake(21.2, 0.5);
	st.sound(20.6, 'damage/hit3', 1);
	st.sound(21.2, 'damage/fallbig', 0.9);
	st.burst(() => [{t: 20.6, pos: chestAt(kis.a, 20.6), dir: v3(1, 0.5, 0), kind: 'clash', power: 1, seed: 4101}]);
	turn(dead, 21.0, 21.4, faceTo(v3(2.1, 0, -9.7), KF));
	// встаёт
	kis.hold(22.1).key(22.6, KNEEL, 'io').key(23.0, kis.guard, 'out');

	st.clash(kis, dead, 23.5, {style: 'h', big: true, slow: 0.4});
	st.hit(dead, kis, 24.4, {style: 'h', crit: true, knock: 0.6, slow: 0.5});
	kis.key(25.2, HURT, 'out').step(-0.8).key(25.7, kis.guard, 'io');
	dead.step(0.6).key(26.2, dead.guard, 'io');

	// ---- эндер-жемчуг: бросает в лес и исчезает за миг до удара
	const REL = 26.8;
	const TP = 28.4;
	const LAND_AT = v3(30, 0, -20);
	kis.key(26.45, THROW_UP, 'out').key(REL, THROW_DOWN, 'in').key(27.3, kis.guard, 'io');
	st.sound(REL, 'random/bow', 0.6, 0.6);
	dead
		.key(27.4, dead.guard)
		.step(1.2)
		.key(27.95, WIND_H, 'out')
		.key(TP + 0.05, SLASH_H, 'in')
		.key(TP + 0.6, {...PANT, lean: 0.4}, 'io');
	const kisB = st.add(KIS, LAND_AT.clone(), faceTo(LAND_AT, v3(2, 0, -10)), {...LAND});
	kisB.a.blood = [{t: 0, level: 0.5}];
	kisB.key(TP + 0.4, kisB.guard, 'out').hold(TP + 1.8);
	walkPath(kisB, TP + 2.2, [[TP + 6.0, v3(41, 0, -24)]]);
	st.burst(() => [
		{t: TP, pos: chestAt(kis.a, TP - 0.02), dir: v3(0, 1, 0), kind: 'portal', power: 1.4, seed: 4102},
		{t: TP, pos: chestAt(kisB.a, TP + 0.02), dir: v3(0, 1, 0), kind: 'portal', power: 1.2, seed: 4103},
	]);
	st.sound(TP, 'mob/endermen/portal', 1);
	st.sound(TP + 0.05, 'damage/hit1', 0.3, 1.4);

	// ---- один: смотрит в лес, держится за бок
	dead
		.hold(29.6)
		.key(30.2, {...PANT, hy: 0.35}, 'io')
		.hold(32.6)
		.key(33.2, PANT, 'io');
	// возвращается к ПК и поднимается по ярусам
	walkPath(
		dead,
		33.5,
		[
			[36.6, v3(1.4, 0, -10.6)],
			[37.3, v3(1.4, 1, -11.6)],
			[37.9, v3(1.5, 1, -12.6)],
			[38.6, v3(1.5, 2, -13.6)],
			[39.2, v3(1.6, 2, -14.6)],
			[39.9, v3(1.6, 3, -15.6)],
			[40.5, PC_SIT],
		],
		{face: SOUTH, arms: PANT},
	);
	// садится спиной к ПК
	dead.key(41.3, {...KNEEL, aRf: 0.3, eR: 0.5, aLf: 0.6, aLo: -0.15, eL: 1.6}, 'io').key(42.3, FLOOR, 'io');
	for (let t = 43.0; t < LEN; t += 1.7) dead.key(t, {...FLOOR, hp: 0.32}, 'io').key(t + 0.85, FLOOR, 'io');

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.35);
	st.sound(0.3, 'fire/fire', 0.35);
	st.sound(16, 'fire/fire', 0.3);
	st.sound(31, 'ambient/nether/soulsand_valley/wind3', 0.4);
	st.sound(42, 'fire/fire', 0.3);

	const b = st.build(LEN);
	const pearl: Flight = {kind: 'pearl', t0: REL, t1: TP, from: chestAt(kis.a, REL).add(v3(0, 0.8, 0)), to: LAND_AT.clone().add(v3(0, 0.15, 0)), arc: 4};
	const shots = cuts(b, LEN, [
		// ночь: постамент, костры, сияние; на краю яруса сидит Дедлонели
		[0, fixed(v3(10, 1.4, 4), v3(8, 1.8, 1), v3(1.6, 2.6, -14), v3(1.6, 2.4, -14), 40)],
		// лицо в крови, голова опущена
		[4.5, actor(dead.a, [2.2, -0.9, -0.3], [1.9, -0.8, -0.35], 34, 'head')],
		// Кислота крадётся из леса
		[7.0, actor(kis.a, [3.0, 1.0, -0.4], [2.6, 0.9, -0.4], 40, 'head')],
		// из-за его спины: далеко на ярусе Дедлонели поднимает голову
		[9.4, fixed(v3(12.4, 1.6, -5.6), v3(12.1, 1.55, -5.8), v3(1.8, 2.4, -13.2), v3(1.8, 2.4, -13.2), 24)],
		// «Кислота… опять ты?»
		[10.6, actor(dead.a, [2.0, -0.8, -0.2], [1.8, -0.7, -0.2], 30, 'head')],
		// спрыгивает навстречу
		[12.4, fixed(v3(-4, 1.6, -4.5), v3(-3.6, 1.5, -4.8), v3(2, 1.2, -11), v3(2.8, 0.9, -9), 44)],
		[14.3, pair(dead.a, kis.a, {from: [0.3, 3.4, 0.6], to: [-0.2, 3.1, 0.5], fov: 42})],
		[16.0, pair(dead.a, kis.a, {from: [-0.6, -2.8, 0.3], to: [-0.4, -2.6, 0.3], lookK: 0.4, fov: 40})],
		// рывок к ступеням
		[18.6, fixed(v3(3.4, 1.5, -2.0), v3(3.0, 1.6, -2.6), v3(2.6, 0.9, -9.4), v3(1.6, 1.3, -11.0), 44)],
		// сдёрнул и бросил (замедление)
		[20.4, fixed(v3(7.6, 0.7, -9.0), v3(7.4, 0.7, -8.9), v3(2.2, 1.0, -10.6), v3(3.8, 0.4, -9.6), 42)],
		[21.6, fixed(v3(3.6, 3.8, -6.6), v3(3.5, 3.6, -6.8), v3(4.0, 0.2, -9.5), v3(3.8, 0.4, -9.5), 46)],
		[23.2, pair(dead.a, kis.a, {from: [0.2, 3.2, 0.5], to: [-0.3, 3.0, 0.45], fov: 40})],
		// достаёт жемчуг
		[25.3, pair(dead.a, kis.a, {from: [-2.5, 1.2, 0.6], to: [-2.3, 1.1, 0.55], lookK: 0.85, fov: 36})],
		[REL + 0.1, chase(pearl, 2.2, 0.6, 0.5, 52)],
		// удар по пустому месту — только фиолетовые искры
		[TP - 0.3, fixed(v3(-0.6, 1.4, -5.6), v3(-0.4, 1.4, -5.8), v3(3.6, 1.0, -9.4), v3(3.6, 1.0, -9.4), 40)],
		// он уже в лесу: оглядывается на постамент
		[TP + 1.0, fixed(v3(32.2, 2.3, -20.4), v3(32.0, 2.25, -20.3), v3(2.5, 1.6, -10), v3(2.5, 1.6, -10), 30)],
		// Дедлонели смотрит в темноту
		[31.0, fixed(v3(7.2, 2.2, -10.6), v3(7.0, 2.15, -10.5), v3(4.5, 1.9, -9.4), v3(4.5, 1.9, -9.4), 36)],
		// возвращается к ПК
		[33.4, fixed(v3(4, 1.6, 0), v3(3, 2.2, -2), v3(1.6, 1.2, -10), v3(1.4, 3.2, -15.5), 42)],
		[40.4, fixed(v3(4.5, 4.0, -9.0), v3(3.6, 4.4, -10.2), v3(1.3, 3.6, -16.4), v3(1.3, 3.5, -16.6), 38)],
		// кран вверх: постамент в ночи, над ним сияние
		[45.0, fixed(v3(2, 5, -4), v3(0, 14, 6), v3(0.8, 3.6, -16), v3(0, 6, -18), 44)],
	]);
	return scene('p2-night', LEN, b, {
		shots,
		mood: () => NIGHT2({snow: 0.35}),
		flights: [pearl],
		hide: (id, t, a) => hideSet(mem)(id, t, a) || (a === kis.a && t >= TP) || (a === kisB.a && (t < TP || t > TP + 6.2)),
	});
})();
