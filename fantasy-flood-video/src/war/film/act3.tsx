import React from 'react';
import {AbsoluteFill} from 'remotion';
import {CROUCH, DODGE, FALL_BACK, FALL_SIDE, GUARD_HEAVY, HURT, KNEEL, LAND, LAUNCH, MACE_SLAM, MACE_UP, TOTEM_RISE, TUCK, WIND_O} from '../anim';
import type {CamState} from '../camera';
import {maceJump} from '../moves';
import type {FPose} from '../rig';
import {fissureDist} from '../Rift';
import {chestAt, matsAt} from '../stage';
import {Stage, faceTo, v3} from './kit';
import {NIGHT, NORTH, SOUTH, WAR, actor, breathe, cam, cuts, fixed, fn, goTo, pair} from './common';
import type {Flight} from './fx';
import {PovOverlay, povFilter, type PovPlan} from './pov';
import {scene, sm, type FxProps, type OverlayProps, type SceneDef} from './scene';

// Акт 3 — «Псалом» (2:38–5:00): тишина после боя, Нефор против Пионера над
// магмой, 1DEX1 против Аквыча (тотем), удар булавой сверху, вид глазами
// 1DEX1 и жертва Нефора, коса Нефора в руках 1DEX1, последний удар,
// FunTime испаряется с экрана ПК, разлом закрывается, рассвет.

const EAST = Math.PI / 2;
const WEST = -Math.PI / 2;
const at0 = (p: FPose): FPose => ({...p, x: 0, z: 0});
// лёжа на спине; hp > 0 — подбородок к груди (смотрит в сторону ног)
const LIE: FPose = {...FALL_BACK, hp: 0.55, hy: 0, aRf: 0.12, aRo: 1.15, eR: 0.35};

// место главного боя у постамента (1DEX1 спиной к ступеням)
const ME_AT = v3(0.5, 0, -7.4);
const AK_AT = v3(0.5, 0, -4.9);
// где 1DEX1 лежит после удара булавой
const LIE_AT = v3(0.5, 0, -9.0);

// ------------------------------------------------------------------ 1. Тишина после боя (2:38–2:50)
const sAfter = (() => {
	const st = new Stage();
	const LEN = 11.7;
	const C = v3(0, 0, -6.4);
	const me = st.add('me', v3(-0.9, 0, -5.6), SOUTH);
	const nef = st.add('nefor', v3(0.9, 0, -5.6), SOUTH);
	const smy = st.add('smyrf', v3(-1.3, 0, -7.2), WEST);
	const bl = st.add('bloodu', v3(1.3, 0, -7.2), EAST);
	[me, nef, smy, bl].forEach((p, i) => breathe(p, 0, LEN, i + 3));
	const ring = ['knight', 'joker', 'titan', 'frost', 'ghost', 'psycho', 'wolf', 'spartan', 'samurai', 'fury', 'mercenary'];
	ring.forEach((id, i) => {
		const a = ((-105 + i * 21) * Math.PI) / 180;
		const pos = C.clone().add(v3(Math.sin(a) * 6.2, 0, Math.cos(a) * 6.2));
		const p = st.add(id, pos, faceTo(pos, C));
		breathe(p, 0, LEN, i);
	});
	const ak = st.add('akvych', C.clone().add(v3(-0.8, 0, 5.0)), NORTH, GUARD_HEAVY);
	const pi = st.add('pioner', C.clone().add(v3(1.0, 0, 5.0)), NORTH);
	breathe(ak, 0, 9.4, 1);
	breathe(pi, 0, 9.4, 2);
	// Аквыч и Пионер выходят вперёд: каждый к своему
	for (const p of [ak, pi]) {
		p.step(0.45);
		p.key(9.9, {...p.guard, lean: p.guard.lean + 0.05});
		p.step(0.45);
		p.key(10.4, p.guard);
	}
	st.corpse('bain', v3(0, 3, -16.3), SOUTH, 'side');
	st.corpse('new2', v3(-4.2, 0, -1.2), 0.6);
	st.corpse('new3', v3(7.4, 0, -2.6), -2.1, 'side');
	st.corpse('zombie', v3(-7.2, 0, 1.8), 2.6, 'back');
	st.corpse('raider', v3(7.6, 0, -6.9), NORTH, 'back');
	st.corpse('cyber', v3(3.1, 0, 3.4), 1.9);
	st.sound(0.3, 'ambient/nether/soulsand_valley/wind1', 0.45);
	st.sound(2.4, 'block/campfire/crackle2', 0.4);
	st.sound(6.0, 'item/armor/equip_netherite2', 0.4);
	st.sound(9.6, 'step/snow2', 0.6);
	st.sound(10.1, 'step/snow3', 0.6);
	st.sound(9.8, 'item/armor/equip_netherite4', 0.5);
	const b = st.build(LEN);
	const screen = v3(0.216, 4.85, -19.02);
	const shots = cuts(b, LEN, [
		// от экрана ПК назад и вверх: внизу наши в кольце FunTime
		[
			0,
			fn((_s, k) => {
				const e = sm(0, 1, k);
				return cam(v3(0.25, 4.95, -16.2).lerp(v3(0.55, 5.5, -13.9), e), screen.clone().add(v3(0, -0.15 * e, 0)), 10 + 14 * e);
			}),
		],
		[1.9, fixed(v3(2.9, 8.4, -12.2), v3(2.6, 7.4, -10.6), v3(0, 0.8, -6.2), v3(0, 1.0, -5.8), 44)],
		[3.2, fixed(v3(5.2, 0.55, 1.6), v3(4.4, 0.6, 1.2), v3(0, 1.3, -6.2), v3(0, 1.4, -6.2), 46)],
		[6.0, actor(me.a, [2.3, 0.4, -0.15], [2.1, 0.35, -0.12], 30)],
		[7.8, actor(nef.a, [2.3, -0.4, -0.15], [2.1, -0.35, -0.12], 30)],
		[9.4, fixed(v3(0, 1.7, -8.6), v3(0, 1.9, -9.0), v3(0, 1.5, 0), v3(0, 1.5, -1), 40)],
	]);
	return scene('aftermath', LEN, b, {shots, mood: (t) => WAR(t, {snow: 0.9})});
})();

// ------------------------------------------------------------------ 2. Нефор против Пионера над магмой (2:50–3:30)
// где трещина уже узкая: поперёк неё можно достать косой
const narrowCrack = () => {
	let best = {z: 40, xc: 0, hw: 9};
	for (let z = 35; z <= 46; z += 0.5) {
		let xc = 0;
		let d0 = Infinity;
		for (let x = -10; x <= 10; x += 0.05) {
			const d = fissureDist(x, z);
			if (d < d0) [d0, xc] = [d, x];
		}
		if (d0 >= 0) continue;
		const hw = -d0;
		if (hw >= 0.3 && Math.abs(hw - 0.5) < Math.abs(best.hw - 0.5)) best = {z, xc, hw};
	}
	return best;
};
const sNefor = (() => {
	const st = new Stage();
	const LEN = 40;
	const c = narrowCrack();
	const d = 2 * c.hw + 1.9;
	const [nef, pi] = st.pair('nefor', 'pioner', v3(c.xc, 0, c.z), EAST, d);
	// кружат, не сводя глаз
	nef.step(0, 0.35).key(1.4, nef.guard).step(0, 0.35).key(2.6, nef.guard);
	pi.step(0, 0.35).key(1.4, pi.guard).step(0, 0.35).key(2.6, pi.guard);
	st.clash(pi, nef, 2.9, {style: 'o', slow: 0.45, big: true});
	st.clash(nef, pi, 3.75, {style: 'h'});
	st.clash(pi, nef, 4.5, {style: 'h'});
	st.hit(pi, nef, 5.25, {knock: 0.4});
	nef.step(0.3);
	st.clash(nef, pi, 6.15, {style: 'o', big: true, slow: 0.5});
	st.dodge(pi, nef, 7.0, DODGE);
	st.hit(nef, pi, 7.75, {crit: true, knock: 0.35});
	nef.step(0.2);
	pi.step(0.2);
	st.clash(pi, nef, 8.7, {style: 'o', big: true, power: 1.3, slow: 0.6});
	st.clash(nef, pi, 9.6, {style: 'h'});
	st.clash(pi, nef, 10.35, {style: 'h', power: 0.9});
	st.hit(pi, nef, 11.1, {knock: 0.45});
	nef.step(0.35);
	st.clash(nef, pi, 12.0, {style: 'o'});
	st.clash(pi, nef, 12.9, {style: 'h', big: true, slow: 0.45});
	// Нефор колет — Пионер уходит, Нефор проваливается на самый край магмы
	st.dodge(nef, pi, 13.7, DODGE, {style: 'thrust'});
	nef.step(0.5);
	nef.key(14.25, {...nef.guard, lean: nef.guard.lean + 0.5, hp: 0.6, aLf: 1.6, aLo: 0.9, eL: 0.2}, 'out').key(14.7, {...nef.guard, lean: nef.guard.lean + 0.15, hp: 0.3}, 'io');
	st.slow(14.05, 0.5, 0.2);
	// Пионер рубит сверху: Нефора отбрасывает на колено
	st.hit(pi, nef, 15.0, {style: 'o', heavy: true, knock: 0.9});
	nef.key(15.55, {...KNEEL, hp: 0.2}, 'out');
	// и перепрыгивает трещину
	const J = 2 * c.hw + 0.7;
	pi.key(15.5, pi.guard).key(15.75, CROUCH, 'io');
	pi.step(J * 0.45).key(16.0, {...LAUNCH, y: 0.55}, 'out');
	pi.step(J * 0.45).key(16.25, {...TUCK, y: 0.75}, 'lin');
	pi.step(J * 0.1).key(16.45, LAND, 'in');
	pi.key(16.9, pi.guard, 'io');
	nef.hold(16.2).step(-0.8).key(16.75, nef.guard, 'io');
	// бой на одном берегу
	st.clash(pi, nef, 17.3, {style: 'o', big: true, slow: 0.5});
	st.clash(nef, pi, 18.1, {style: 'h'});
	st.clash(pi, nef, 18.85, {style: 'h', power: 1.1});
	st.hit(nef, pi, 19.6, {style: 'o', crit: true, knock: 0.3, slow: 0.45});
	// Пионер на краю, за спиной — магма
	pi.key(20.2, {...DODGE, lean: -0.7, aLf: 1.9, aLo: 1.1}, 'out').key(20.5, pi.guard, 'io');
	st.dodge(pi, nef, 20.95, DODGE, {style: 'h'});
	st.kill(nef, pi, 21.7, {style: 'h', crit: true, slow: 0.7, fall: 'back'});
	// уходит в магму
	const SINK = 22.5;
	pi.key(SINK, FALL_BACK).key(SINK + 1.1, {...FALL_BACK, y: FALL_BACK.y - 3.2}, 'in');
	const pitAt = () => chestAt(pi.a, SINK).setY(-0.3);
	st.burst(() => [3.0, 6.2, 8.8, 12.95, 14.2, 17.35].map((t, i) => ({t, pos: v3(c.xc, -0.4, c.z), dir: v3(0, 1, 0), kind: 'fire' as const, power: i === 4 ? 1.2 : 0.7, seed: 1300 + i})));
	st.burst(() => [
		{t: SINK + 0.05, pos: pitAt(), dir: v3(0, 1, 0), kind: 'fire', power: 1.8, seed: 1311},
		{t: SINK + 0.6, pos: pitAt(), dir: v3(0, 1, 0), kind: 'fire', power: 1.3, seed: 1312},
		{t: SINK + 1.2, pos: pitAt(), dir: v3(0, 1, 0), kind: 'fire', power: 0.9, seed: 1313},
	]);
	// Нефор: колено, вдох — и бегом к постаменту, на помощь 1DEX1
	nef
		.key(22.6, nef.guard)
		.key(23.2, {...KNEEL, hy: -0.2}, 'io')
		.hold(24.3)
		.key(24.95, {...nef.guard, hy: -0.6, hp: -0.1}, 'io');
	const from = nef.spot();
	const to = v3(6.5, 0, -1.0);
	const dir = to.clone().sub(from).setY(0).normalize();
	const side = v3(-dir.z, 0, dir.x);
	const meet = from.clone().lerp(to, 0.42).addScaledVector(side, 0.6);
	const ron = st.add('ronin', meet.clone().addScaledVector(dir, 6), Math.atan2(-dir.x, -dir.z));
	goTo(nef, 25.3, 28.6, meet.clone().addScaledVector(dir, -0.85), {arms: nef.guard});
	goTo(ron, 26.9, 28.75, meet.clone().addScaledVector(dir, 0.85));
	st.kill(nef, ron, 29.25, {style: 'h', crit: true, slow: 0.55, fall: 'side'});
	goTo(nef, 30.0, 34.7, to, {arms: nef.guard});
	// FunTime стягиваются к постаменту
	const runners: [string, ReturnType<typeof v3>, ReturnType<typeof v3>, number, number][] = [
		['knight', v3(-9, 0, 27), v3(-3.5, 0, 3), 24.0, 31.5],
		['joker', v3(-13, 0, 31), v3(-6, 0, 2.5), 25.0, 33.0],
		['titan', v3(12, 0, 30), v3(10, 0, 6), 26.5, 34.5],
	];
	for (const [id, a, z, t0, t1] of runners) goTo(st.add(id, a, faceTo(a, z)), t0, t1, z);
	st.corpse('vasabi', v3(-5, 0, 11.4), 0.4, 'back');
	st.corpse('assassin', from.clone().addScaledVector(dir, 7).addScaledVector(side, 5.5), 1.2, 'side');
	st.corpse('toxik', from.clone().lerp(to, 0.7).addScaledVector(side, -2.6), -0.7);
	st.sound(0.4, 'ambient/nether/soulsand_valley/wind2', 0.4);
	st.sound(1.0, 'fire/fire', 0.3);
	st.sound(7.2, 'fire/fire', 0.25);
	st.sound(14.2, 'fire/fire', 0.5);
	st.sound(15.75, 'step/snow2', 0.6);
	st.sound(16.45, 'damage/fallsmall', 0.7);
	st.sound(20.2, 'random/fizz', 0.4);
	st.sound(21.7, 'entity/player/attack/crit1', 0.9);
	st.sound(SINK, 'random/fizz', 0.9);
	st.sound(SINK + 0.05, 'fire/fire', 0.8);
	st.sound(SINK + 0.6, 'random/fizz', 0.5, 0.8);
	const b = st.build(LEN);
	const N = nef.a;
	const P = pi.a;
	const R = ron.a;
	// косы скрещены: камера в упор
	const lock = fn((s, k) => {
		const m = chestAt(N, s)
			.lerp(chestAt(P, s), 0.5)
			.add(v3(0, 0.55, 0));
		return cam(m.clone().add(v3(0.25 - k * 0.2, 0.15, 1.35)), m, 34);
	});
	// камера едет с бегущим: сзади-сбоку / спереди
	const run = (back: number, up: number, sd: number, ahead: number, fov: number) =>
		fn((s) => {
			const ch = chestAt(N, s);
			return cam(
				ch
					.clone()
					.addScaledVector(dir, -back)
					.addScaledVector(side, sd)
					.add(v3(0, up, 0)),
				ch.clone().addScaledVector(dir, ahead),
				fov,
			);
		});
	const pit = chestAt(P, SINK);
	const shots = cuts(b, LEN, [
		[0, pair(N, P, {from: [-1.5, 4.2, -0.5], to: [0.5, 3.8, -0.55], fov: 46})],
		[1.6, actor(P, [2.1, 0.5, -0.1], [1.9, 0.45, -0.1], 30)],
		[2.6, pair(N, P, {from: [-0.6, 2.4, -0.8], to: [0.6, 2.2, -0.85], fov: 44})],
		[3.6, pair(N, P, {from: [3.7, 1.75, 0.6], to: [3.5, 1.85, 0.55], lookK: 0.25, fov: 34})],
		[5.1, pair(N, P, {from: [0.2, 2.4, 4.0], to: [0.4, 2.9, 5.0], fov: 46})],
		[6.0, pair(N, P, {from: [-0.3, -3.6, -0.55], to: [0.3, -3.3, -0.6], fov: 44})],
		[7.0, pair(N, P, {from: [-3.7, -1.75, 0.6], to: [-3.5, -1.85, 0.55], lookK: 0.75, fov: 34})],
		[8.45, lock],
		[9.45, pair(N, P, {from: [-3.7, 1.75, 0.6], to: [-3.5, 1.85, 0.55], lookK: 0.75, fov: 34})],
		[11.6, pair(N, P, {from: [-0.5, 4.0, -0.45], to: [0.6, 3.7, -0.5], fov: 46})],
		// край магмы: низко над трещиной
		[13.5, pair(N, P, {from: [0.15, -2.4, -1.05], to: [0.05, -2.2, -1.1], lookK: 0.3, lookY: -0.35, fov: 46})],
		// прыжок через трещину — в профиль
		[14.85, pair(N, P, {from: [0.2, 5.0, 0.1], to: [-0.2, 5.3, 0.35], fov: 44})],
		[16.9, pair(N, P, {from: [-0.4, -2.9, -0.3], to: [0.3, -2.7, -0.3], fov: 44})],
		[18.6, pair(N, P, {from: [-3.6, 1.7, 0.6], to: [-3.4, 1.8, 0.55], lookK: 0.8, fov: 34})],
		// Пионер спиной к магме: камера над трещиной
		[20.0, pair(N, P, {from: [3.7, -2.1, -0.15], to: [3.6, -2.2, -0.1], lookK: 0.3, fov: 36})],
		[21.45, pair(N, P, {from: [0.6, -3.7, -0.15], to: [0.9, -4.0, 0.05], lookK: 0.7, fov: 42})],
		[22.55, fixed(pit.clone().add(v3(0.9, 6.2, 0.9)), pit.clone().add(v3(0.7, 5.4, 0.7)), pit.clone().setY(-0.6), pit.clone().setY(-0.8), 50)],
		[23.9, actor(N, [2.6, -1.0, -0.2], [2.3, -0.9, -0.15], 36)],
		[25.4, run(3.3, 0.9, 1.1, 4, 50)],
		[
			28.3,
			fixed(
				meet
					.clone()
					.addScaledVector(side, 3.4)
					.add(v3(0, 0.55, 0)),
				meet
					.clone()
					.addScaledVector(side, 3.1)
					.add(v3(0, 0.6, 0)),
				meet.clone().add(v3(0, 1.1, 0)),
				meet.clone().add(v3(0, 1.15, 0)),
				46,
			),
		],
		[30.1, run(-4.2, 0.35, 0.6, 0, 46)],
		[32.6, run(5.2, 2.0, -0.9, 9, 52)],
	]);
	return scene('nefor-pioner', LEN, b, {shots, mood: (t) => WAR(t, {snow: 0.8}), hide: (_id, t, a) => (a === P && t > SINK + 1.0) || (a === R && t < 26.5)});
})();

// ------------------------------------------------------------------ 3. 1DEX1 против Аквыча: тотем (3:30–3:45)
const sTotem = (() => {
	const st = new Stage();
	const LEN = 15;
	const me = st.add('me', ME_AT, SOUTH);
	const ak = st.add('akvych', AK_AT, NORTH, GUARD_HEAVY);
	st.clash(ak, me, 0.5, {style: 'o', big: true});
	st.clash(me, ak, 1.3, {style: 'h'});
	st.dodge(ak, me, 2.1, DODGE, {style: 'o'});
	st.hit(me, ak, 2.9, {knock: 0.35});
	st.clash(ak, me, 3.8, {style: 'o', big: true, slow: 0.35});
	st.kill(me, ak, 4.7, {style: 'h', crit: true, slow: 0.5, fall: 'back'});
	// тотем бессмертия: вспышка, золото-зелёный вихрь, встаёт и берёт булаву
	const TT = 6.3;
	ak.a.drop = {t: 4.9, until: 7.7};
	// тотем в левой руке: лёжа сжимает его, на вспышке он рассыпается прямо в кулаке
	ak.a.swaps = [
		{t: 4.85, left: 'totem'},
		{t: TT + 0.06, left: null},
	];
	const handL = (t: number) => v3(0, 0, 0).applyMatrix4(matsAt(ak.a, t).handL);
	ak.hold(TT)
		.key(TT + 0.3, TOTEM_RISE, 'out')
		.key(7.1, KNEEL, 'io')
		.key(7.8, at0(GUARD_HEAVY), 'io');
	me.key(5.6, me.guard)
		.step(-0.3)
		.key(6.6, {...me.guard, lean: me.guard.lean - 0.1});
	st.slow(TT - 0.1, 0.7, 0.2);
	st.burst(() => [
		{t: TT, pos: handL(TT), dir: v3(0, 1, 0), kind: 'totem', power: 2.0, seed: 1401},
		{t: TT + 0.25, pos: chestAt(ak.a, TT + 0.25), dir: v3(0, 1, 0), kind: 'totem', power: 1.4, seed: 1402},
	]);
	st.sound(TT, 'item/totem/use_totem', 1);
	st.sound(TT + 0.05, 'random/levelup', 0.35, 0.8);
	st.sound(7.7, 'item/armor/equip_netherite3', 0.6);
	const b = st.build(LEN);
	const h0 = handL(TT);
	const h1 = handL(TT + 0.3);
	const totem: Flight = {kind: 'totem', t0: TT, t1: TT + 0.6, from: h0.clone().add(v3(0, 0.12, 0)), to: h1.clone().add(v3(0, 0.8, 0)), stay: 0.25};
	const shots = cuts(b, LEN, [
		[0, pair(me.a, ak.a, {from: [-0.3, -3.4, -0.3], to: [0.3, -3.1, -0.25], fov: 42})],
		[1.9, pair(me.a, ak.a, {from: [3.3, 1.6, 0.6], to: [3.1, 1.7, 0.55], lookK: 0.25, fov: 36})],
		[3.6, pair(me.a, ak.a, {from: [-0.8, 2.5, -0.8], to: [0.6, 2.4, -0.8], fov: 44})],
		[4.6, pair(me.a, ak.a, {from: [0.4, -2.8, -0.6], to: [0.7, -3.2, -0.4], fov: 42})],
		// спереди-слева: видно кулак с тотемом и как Аквыч поднимается
		[TT - 0.2, fixed(v3(-2.3, 0.95, -6.7), v3(-2.15, 1.05, -6.5), h0.clone().add(v3(0.2, 0.3, -0.1)), h1.clone().add(v3(0.3, 0.1, 0)), 46)],
		[8.2, actor(ak.a, [1.7, -1.6, -0.9], [1.5, -1.5, -0.8], 40)],
	]);
	return scene('totem', LEN, b, {shots, mood: (t) => WAR(t), flights: [totem]});
})();

// ------------------------------------------------------------------ 4. Булава сверху: 1DEX1 сбит, меч в снегу (3:45–3:55)
const sSlam = (() => {
	const st = new Stage();
	// последний план (1DEX1 лежит) — короткий: 3.6 с отданы падению Нефора в следующей сцене
	const LEN = 6.4;
	const me = st.add('me', ME_AT, SOUTH);
	const ak = st.add('akvych', AK_AT, NORTH, GUARD_HEAVY);
	breathe(me, 0, 1.2, 2);
	const mj = maceJump(ak.a.def, AK_AT, NORTH, {t0: 0.9, z0: 0, z1: 1.7, height: 5.4, up: 0.85, down: 0.4, flips: 1});
	ak.a.keys = [{t: 0, p: GUARD_HEAVY}, ...mj.keys];
	ak.z = 1.7;
	if (mj.charge) st.charges.push(mj.charge);
	st.gusts.push(...mj.gusts);
	const tS = mj.tSmash;
	ak.key(tS + 0.9, at0(MACE_SLAM)).key(tS + 1.8, at0(GUARD_HEAVY), 'io');
	ak.step(0.5);
	ak.key(tS + 2.8, at0(GUARD_HEAVY));
	// 1DEX1 поднимает меч навстречу — бесполезно: его отбрасывает, меч летит в снег
	me.key(tS - 0.6, me.guard).key(tS - 0.25, {...WIND_O, hp: -0.4}, 'out');
	me.hit(tS);
	me.key(tS + 0.12, HURT, 'out');
	me.step(-1.6);
	me.key(tS + 0.62, LIE, 'in');
	me.a.drop = {t: tS + 0.05};
	st.slow(mj.tBurst + 0.65, 0.4, 0.2);
	st.slow(tS - 0.08, 0.45, 0.17);
	st.burst(() => [
		{t: tS, pos: ME_AT.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 1.6, seed: 1501},
		{t: tS, pos: chestAt(me.a, tS), dir: v3(0, 0.3, -1), kind: 'armor', power: 1.3, seed: 1502},
	]);
	st.gusts.push({t: tS, pos: ME_AT.clone().setY(0.4), size: 4.0, seed: 151});
	st.sound(mj.tBurst, 'entity/wind_charge/wind_burst3', 1);
	st.sound(mj.tBurst + 0.35, 'item/mace/smash_air3', 0.7);
	st.sound(tS, 'item/mace/smash_ground_heavy', 1);
	st.sound(tS, 'entity/player/attack/crit2', 0.9);
	st.sound(tS + 0.02, 'damage/hit1', 0.9);
	st.sound(tS + 0.62, 'damage/fallbig', 0.7);
	st.sound(tS + 0.9, 'item/armor/equip_netherite4', 0.4);
	st.shake(tS, 1.9, 0.8);
	const b = st.build(LEN);
	const M = me.a;
	const A = ak.a;
	const shots = cuts(b, LEN, [
		[0, pair(M, A, {from: [-3.2, 1.35, 0.55], to: [-3.0, 1.45, 0.5], lookK: 0.85, fov: 38})],
		[mj.tBurst, fn((s) => cam(chestAt(M, s).add(v3(0.8, -0.6, -1.6)), chestAt(A, s), 52))],
		[tS - 0.1, pair(M, A, {from: [0.2, -3.6, -0.5], to: [0.5, -4.2, -0.3], fov: 46})],
		[tS + 1.4, fn((s) => cam(LIE_AT.clone().add(v3(2.4, 0.35, -0.6)), chestAt(M, s).lerp(chestAt(A, s), 0.25), 42))],
	]);
	return scene('mace-slam', LEN, b, {shots, mood: (t) => WAR(t)});
})();

// ------------------------------------------------------------------ 5. Глазами 1DEX1: Нефор закрывает собой (3:55–4:08)
// где лежит выбитый меч 1DEX1: задаётся в сцене от первого лица (куда он посмотрит)
const SWORD_HOLDER = LIE_AT.clone().add(v3(-2.0, 0, 0.5));
const POV_PLAN: PovPlan = {
	lids: [
		[0, 1],
		[0.15, 1],
		[1.1, 0.12],
		[1.6, 0.05],
		[3.5, 0.05],
		[3.62, 0.85],
		[3.8, 0.08],
		[4.66, 0.08],
		[4.76, 0.55],
		[5.1, 0.08],
		[7.9, 0.1],
		[9.0, 1],
		[9.7, 1],
	],
	blur: [
		[0, 16],
		[1.3, 5],
		[2.4, 2.2],
		[3.4, 2.4],
		[4.6, 1.6],
		[4.75, 9],
		[5.6, 2.4],
		[7.5, 3.2],
		[8.6, 8],
		[9.4, 14],
	],
	dark: [
		[0, 1],
		[1.5, 0.45],
		[4.6, 0.38],
		[4.8, 0.8],
		[6.0, 0.45],
		[8.5, 0.75],
		[9.5, 1],
	],
	hurt: [0.05],
	white: [4.72],
	beats: [0.35, 1.35, 2.35, 3.3, 4.2, 5.1, 6.25, 7.45, 8.7],
	flakes: [0.9, 1.8, 2.6, 3.3, 5.3, 6.0, 6.9, 7.6, 8.4],
	end: 9.75,
};
const sPov = (() => {
	const st = new Stage();
	const LEN = 16.6;
	const me = st.add('me', LIE_AT, SOUTH, LIE);
	me.a.swaps = [{t: -10, right: null}];
	// меч лежит в снегу справа: не дотянуться (держатель невидим)
	const holder = st.add('me', SWORD_HOLDER, WEST);
	holder.a.drop = {t: -5, stick: true};
	const ak = st.add('akvych', v3(0.5, 0, -6.3), NORTH, GUARD_HEAVY);
	const nef = st.add('nefor', v3(7, 0, -7.5), WEST);
	// голова и рука 1DEX1: тянется к мечу справа, потом — к Нефору
	// сначала только небо и снег; потом щекой к снегу — меч в двух блоках, рука не достаёт;
	// моргнул — и уже смотрит к ногам: Аквыч с поднятой булавой
	const sky: FPose = {...LIE, hp: 0.2};
	const reachR: FPose = {...LIE, hy: -1.15, hp: 0.12, aRf: 0.1, aRo: 1.45, eR: 0.05};
	const feet: FPose = {...LIE, hp: 1.0, hy: -0.08};
	me.a.keys[0].p = sky;
	me.key(1.2, sky)
		.key(2.2, {...sky, hy: -1.15, hp: 0.12}, 'io')
		.key(2.7, reachR, 'out');
	me.key(2.9, {...reachR, aRo: 1.53, aRf: 0.03})
		.key(3.1, reachR)
		.key(3.3, {...reachR, aRo: 1.53, aRf: 0.03});
	me.key(3.85, {...feet, aRo: 1.1, aRf: 0.15}, 'io');
	me.hold(6.3);
	me.key(7.0, {...feet, hp: 1.12, hy: 0.08}, 'io').key(7.8, {...feet, hp: 1.12, hy: 0.08, aRf: 0.95, aRo: 0.5, eR: 0.15}, 'out');
	me.key(8.3, {...feet, hp: 1.12, hy: 0.08, aRf: 0.9, aRo: 0.55, eR: 0.2}).key(9.2, {...feet, hp: 0.9, hy: 0.05, aRf: 0.5, aRo: 0.8, eR: 0.3}, 'io');
	// уже со стороны: тянет руку к Нефору — и рука падает
	me.key(10.5, {...LIE, hp: 0.5, hy: 0.1, aRf: 0.8, aRo: 0.35, eR: 0.1}, 'io')
		.hold(11.7)
		.key(12.6, {...LIE, hp: 0.35, aRf: 0.35, aRo: 0.6, eR: 0.2}, 'io');
	// Аквыч медленно заносит булаву
	ak.key(0.6, GUARD_HEAVY).key(3.0, MACE_UP, 'io').hold(4.45).key(4.72, MACE_SLAM, 'in').hold(5.4).key(6.6, GUARD_HEAVY, 'io');
	// Нефор вбегает и встаёт между
	nef.a.path = [
		{t: 0, p: v3(7, 0, -7.5), f: WEST},
		{t: 3.5, p: v3(7, 0, -7.5), f: WEST},
		{t: 4.25, p: v3(0.6, 0, -7.5), f: WEST, e: 'lin'},
		{t: 4.42, p: v3(0.6, 0, -7.5), f: SOUTH},
		{t: 5.5, p: v3(0.6, 0, -7.5), f: SOUTH},
		{t: 6.2, p: v3(0.6, 0, -7.5), f: NORTH},
	];
	for (let t = 3.5, i = 0; t < 4.25; t += 0.17, i++)
		nef.key(t, i % 2 ? {...nef.guard, lRf: -0.7, kR: 1.2, lLf: 0.9, kL: 0.3, lean: 0.35} : {...nef.guard, lRf: 0.9, kR: 0.3, lLf: -0.7, kL: 1.2, lean: 0.35}, 'lin');
	nef.key(4.35, nef.guard).key(4.55, {...WIND_O, hp: -0.3}, 'out');
	nef.hit(4.72);
	// падает долго, в глубоком слоу-мо: на колено, оборачивается к 1DEX1, тянет к нему руку,
	// слабеет, клонится — и валится набок в снег
	nef.key(4.85, HURT, 'out').key(5.45, KNEEL, 'io').hold(5.7);
	nef
		.key(6.2, {...KNEEL, lean: 0.05, hp: 0.05, aRf: 0.75, aRo: 0.22, eR: 0.15}, 'io')
		.key(6.5, {...KNEEL, lean: 0.38, hp: 0.45, hr: 0.12, aRf: 0.3, aRo: 0.45, eR: 0.3}, 'io')
		.key(6.95, FALL_SIDE, 'in');
	nef.a.drop = {t: 4.8};
	st.slow(4.62, 0.35, 0.22);
	st.slow(5.2, 5.85, 0.3);
	st.shake(6.95, 0.45, 0.5);
	st.burst(() => [{t: 6.95, pos: chestAt(nef.a, 6.95).setY(0.08), dir: v3(0, 1, 0), kind: 'smash', power: 0.7, seed: 1602}]);
	st.shake(4.72, 1.0, 0.5);
	st.burst(() => [{t: 4.72, pos: chestAt(nef.a, 4.72), dir: v3(0, 0.4, -1), kind: 'armor', power: 1.2, seed: 1601}]);
	// звук глухой: сердце громко, остальное тихо и ниже
	POV_PLAN.beats.forEach((t, i) => st.sound(t, `mob/warden/heartbeat_${(i % 4) + 1}`, 1.0));
	st.sound(0.1, 'damage/hit1', 0.3, 0.6);
	st.sound(0.7, 'item/armor/equip_netherite2', 0.25, 0.7);
	for (let t = 3.5, i = 0; t < 4.25; t += 0.17, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.25, 0.75);
	st.sound(4.72, 'item/mace/smash_ground_heavy', 0.45, 0.7);
	st.sound(4.73, 'entity/player/attack/crit1', 0.3, 0.7);
	st.sound(6.95, 'damage/fallbig', 0.55, 0.6);
	st.sound(6.97, 'item/armor/equip_netherite1', 0.3, 0.7);
	st.sound(9.85, 'ambient/nether/soulsand_valley/wind3', 0.5);
	const b = st.build(LEN);
	const F = b.clock.F;
	const M = me.a;
	const N = nef.a;
	// меч — ровно туда, куда повернётся голова: в двух блоках, чуть ближе к ногам
	const e0 = v3(0, 4.4, 4.3).applyMatrix4(matsAt(M, 2.75).head);
	SWORD_HOLDER.set(e0.x - 1.35, 0, e0.z + 0.55);
	// камера в глазах: следует за поворотами головы
	const eyes = fn((s) => {
		const h = matsAt(M, s).head;
		const eye = v3(0, 4.4, 4.3).applyMatrix4(h);
		const fwd = v3(0, 0, 1).transformDirection(h);
		const up = v3(0, 1, 0).transformDirection(h);
		eye.y += 0.012 * Math.sin(s * 2.4);
		const c: CamState = {pos: eye.clone().addScaledVector(fwd, 0.03), look: eye.clone().addScaledVector(fwd, 3), fov: 74, up};
		return c;
	});
	const shots = cuts(b, LEN, [
		[0, eyes],
		// открыл глаза — уже со стороны: Нефор лежит и не встаёт
		[POV_PLAN.end, fixed(v3(4.4, 0.55, -8.0), v3(3.6, 0.5, -8.2), v3(0.5, 0.35, -8.3), v3(0.5, 0.3, -8.3), 38)],
	]);
	const Over: React.FC<OverlayProps> = ({t}) => <PovOverlay plan={POV_PLAN} t={t} />;
	// тёплый свет у глаз: лица над ним читаются на фоне красного неба
	const Lamp: React.FC<FxProps> = ({t}) => {
		const h = matsAt(M, t).head;
		const eye = v3(0, 4.4, 4.3).applyMatrix4(h);
		const fwd = v3(0, 0, 1).transformDirection(h);
		const p = eye.addScaledVector(fwd, 0.6).add(v3(0, 0.25, 0));
		const on = t < POV_PLAN.end ? sm(3.45, 3.9, t) : 0;
		return <pointLight position={p.toArray()} color="#ffd8c4" intensity={11 * on} distance={8} decay={1.4} />;
	};
	return scene('pov', LEN, b, {
		shots,
		fx: Lamp,
		mood: (t) => WAR(t),
		overlay: Over,
		headless: (a, t) => (a === M && t < POV_PLAN.end - 0.01 ? 'arm' : false),
		hide: (_id, t, a) => a === holder.a || (a === N && t < 3.45) || (a === M && t < POV_PLAN.end - 0.01 && (t < 1.9 || t > 3.45)),
		filter: (t) => povFilter(POV_PLAN, t),
		audio: (ft) => ({muffle: 1 - sm(F(9.0), F(POV_PLAN.end), ft), gain: 1 - 0.8 * sm(F(8.6), F(9.1), ft) + 0.8 * sm(F(POV_PLAN.end), F(POV_PLAN.end) + 0.8, ft)}),
	});
})();

// ------------------------------------------------------------------ 6. 1DEX1 поднимает косу Нефора (4:08–4:16)
const NEF_AT = v3(0.6, 0, -7.5);
const sScythe = (() => {
	const st = new Stage();
	const LEN = 8;
	const me = st.add('me', LIE_AT, SOUTH, LIE);
	me.a.swaps = [
		{t: -10, right: null},
		{t: 3.6, right: 'ice_scythe'},
	];
	const nef = st.add('nefor', NEF_AT, NORTH, FALL_SIDE);
	nef.a.drop = {t: -5, until: 3.6};
	const ak = st.add('akvych', v3(0.5, 0, -4.6), NORTH, GUARD_HEAVY);
	breathe(ak, 0, LEN, 2);
	const holder = st.add('me', SWORD_HOLDER.clone(), WEST);
	holder.a.drop = {t: -5, stick: true};
	me.hold(0.8).key(1.9, at0(KNEEL), 'io').hold(2.4);
	me.step(0.7);
	me.key(3.0, {...KNEEL, hp: 0.6})
		.key(3.4, {...KNEEL, hp: 0.5, aRf: 1.0, eR: 0.2}, 'out')
		.key(3.7, {...KNEEL, aRf: 0.6})
		.key(4.7, me.guard, 'io')
		.key(5.6, {...me.guard, lean: 0.2});
	const smy = st.add('smyrf', v3(-6, 0, -3.5), SOUTH);
	const bl = st.add('bloodu', v3(7, 0, -4.2), SOUTH);
	goTo(smy, 3.5, 5.3, v3(-1.4, 0, -9.0), {face: SOUTH});
	goTo(bl, 3.8, 5.5, v3(2.5, 0, -9.0), {face: SOUTH});
	st.sound(1.0, 'step/snow1', 0.5);
	st.sound(1.9, 'item/armor/equip_netherite1', 0.5);
	st.sound(3.6, 'item/armor/equip_netherite2', 0.6);
	st.sound(4.6, 'item/armor/equip_netherite3', 0.6);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(3.6, 0.5, -9.6), v3(3.4, 0.55, -9.4), v3(0.5, 0.6, -8.8), v3(0.5, 0.8, -8.6), 42)],
		[2.0, fixed(v3(1.3, 0.75, -6.2), v3(1.15, 0.8, -6.35), v3(0.55, 0.55, -8.0), v3(0.55, 0.78, -8.1), 40)],
		[3.8, fixed(v3(1.6, 2.0, -3.2), v3(1.4, 2.1, -3.0), v3(0.5, 1.4, -9.0), v3(0.5, 1.5, -9.0), 44)],
		[5.6, fixed(v3(1.7, 1.85, -2.4), v3(1.5, 1.8, -2.8), v3(0.4, 1.5, -8.4), v3(0.4, 1.6, -8.4), 38)],
	]);
	return scene('scythe', LEN, b, {shots, mood: (t) => WAR(t, {snow: 0.9}), hide: (_id, _t, a) => a === holder.a});
})();

// ------------------------------------------------------------------ 7. Последний удар (4:16–4:21)
const sFinal = (() => {
	const st = new Stage();
	const LEN = 5;
	const me = st.add('me', v3(0.5, 0, -8.0), SOUTH);
	me.a.swaps = [{t: -10, right: 'ice_scythe'}];
	const ak = st.add('akvych', v3(0.5, 0, -5.5), NORTH, GUARD_HEAVY);
	st.add('smyrf', v3(-1.4, 0, -9.0), SOUTH);
	st.add('bloodu', v3(2.5, 0, -9.0), SOUTH);
	st.kill(me, ak, 0.75, {style: 'o', crit: true, slow: 0.6, fall: 'fwd'});
	st.sound(0.75, 'entity/player/attack/crit3', 1);
	st.sound(0.77, 'damage/hit3', 0.9);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, actor(me.a, [2.0, 0.6, -0.5], [1.8, 0.55, -0.45], 40, 'chest')],
		[0.6, pair(me.a, ak.a, {from: [0.3, -3.2, -0.4], to: [0.6, -3.8, -0.2], fov: 42})],
	]);
	return scene('final-blow', LEN, b, {shots, mood: (t) => WAR(t, {snow: 0.8})});
})();

// ------------------------------------------------------------------ 8. Экран ПК: FunTime испаряется, логотип собирается (4:21–4:27)
const sScreen = (() => {
	const st = new Stage();
	const LEN = 6;
	st.corpse('bain', v3(0, 3, -16.3), SOUTH, 'side');
	st.sound(0.6, 'random/orb', 0.5, 0.7);
	st.sound(2.2, 'random/orb', 0.5, 0.9);
	st.sound(3.6, 'block/beacon/activate', 0.9);
	st.sound(4.4, 'random/orb', 0.6, 1.2);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(0.3, 4.9, -16.0), v3(0.24, 4.87, -16.5), v3(0.216, 4.85, -19.02), v3(0.216, 4.85, -19.02), 10)],
		[3.0, fixed(v3(2.6, 6.2, -13), v3(1.4, 7.3, -13.6), v3(0, 7.6, -19.4), v3(0, 7.8, -19.4), 40)],
	]);
	return scene('pc-screen', LEN, b, {shots, mood: (t) => WAR(t, {snow: 0.6})});
})();

// ------------------------------------------------------------------ 9. Разлом закрывается (4:27–4:37)
const sClose = (() => {
	const st = new Stage();
	const LEN = 10;
	const me = st.add('me', v3(0.3, 0, -4), SOUTH);
	me.a.swaps = [{t: -10, right: 'ice_scythe'}];
	st.add('smyrf', v3(-1.6, 0, -4.3), SOUTH);
	st.add('bloodu', v3(2.2, 0, -4.3), SOUTH);
	// остатки FunTime уходят к разлому
	['frost', 'ghost', 'wolf', 'spartan', 'fury', 'samurai'].forEach((id, i) => {
		const from = v3(-9 + i * 3.6, 0, 8 + (i % 3) * 2);
		const p = st.add(id, from, NORTH);
		goTo(p, 0.4 + i * 0.25, 9.5, from.clone().add(v3((i - 2.5) * 0.8, 0, 26)), {walk: false});
	});
	st.sound(1.0, 'mob/warden/sonic_boom1', 0.4, 0.6);
	st.sound(3.0, 'ambient/weather/thunder3', 0.4);
	st.sound(6.5, 'random/fizz', 0.6);
	st.sound(6.0, 'block/beacon/deactivate', 0.8, 0.8);
	st.sound(7.2, 'random/fizz', 0.4, 0.8);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(1.4, 1.7, -7.6), v3(1.2, 1.8, -7.9), v3(0, 9, 68), v3(0, 7, 68), 46)],
		[5.5, fixed(v3(-22, 8.5, 18), v3(-20, 8, 22), v3(0, 8, 64), v3(0, 4, 64), 50)],
	]);
	return scene('rift-close', LEN, b, {
		shots,
		mood: (t) => WAR(t, {rift: 1 - sm(1, 7, t), red: 1 - sm(2, 8.5, t), pulse: (1 - sm(1, 6, t)) * (0.5 + 0.5 * Math.sin(t * 2.4)), aurora: 0.6 + 0.4 * sm(3, 9, t), snow: 0.6}),
	});
})();

// ------------------------------------------------------------------ 10. Рассвет (4:37–5:00)
const sDawn = (() => {
	const st = new Stage();
	const LEN = 23;
	const me = st.add('me', v3(-0.4, 1, -12.6), SOUTH);
	me.a.swaps = [{t: -10, right: null}];
	const smy = st.add('smyrf', v3(-2.3, 1, -12.9), SOUTH);
	const bl = st.add('bloodu', v3(1.6, 1, -12.9), SOUTH);
	[me, smy, bl].forEach((p, i) => breathe(p, 0, LEN, i));
	// оружие павших воткнуто в снег по всему полю (бойцов не видно)
	const stuck: [string, number, number, number][] = [
		['zako', -9, 2, 0.4],
		['vasabi', -5, 11.5, 1.2],
		['new2', -4.2, -1.2, -0.6],
		['new3', 5.6, 0.4, 2.0],
		['new4', 9, 6, -1.4],
		['new1', 12, 14, 0.9],
		['bain', 4.4, -3.5, 2.6],
		['grin', 13, 24, -2.2],
		['plaid', -12, 20, 1.6],
		['leopard', 2, 17, -0.3],
		['chef', -7, 26, 2.9],
		['pioner', -3, 37, 0.7],
		['akvych', 0.5, -5.2, 3.0],
		['zombie', 7, 30, -1.0],
	];
	const ghosts = stuck.map(([id, x, z, f]) => {
		const p = st.add(id, v3(x, 0, z), f);
		p.a.drop = {t: -10, stick: true};
		return p.a;
	});
	// коса Нефора воткнута у ступеней, прямо перед 1DEX1
	const scythe = st.add('nefor', v3(-0.4, 0, -11.3), SOUTH);
	scythe.a.drop = {t: -10, stick: true};
	ghosts.push(scythe.a);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		// у самой земли мимо воткнутого оружия — к рассвету
		[0, fixed(v3(2.8, 0.4, -6.4), v3(3.4, 0.5, -1.6), v3(12, 1.4, 40), v3(14, 1.8, 40), 44)],
		// коса Нефора — и над ней трое выживших
		[7, fixed(v3(0.9, 0.85, -8.6), v3(0.5, 1.15, -9.1), v3(-0.4, 0.7, -11.3), v3(-0.4, 2.3, -12.6), 40)],
		// отъезд: лица, за ними ПК и собранный логотип HolyWorld
		[13.5, fixed(v3(0.4, 1.9, -7.6), v3(0.9, 6.0, -1.0), v3(-0.3, 2.3, -13), v3(-0.3, 4.6, -17), 42)],
	]);
	const Fade: React.FC<OverlayProps> = ({t}) => {
		const k = sm(19.5, 22.6, t);
		return k > 0.001 ? <AbsoluteFill style={{backgroundColor: '#000', opacity: k}} /> : null;
	};
	return scene('dawn', LEN, b, {
		shots,
		mood: (t) => ({...NIGHT, dawn: sm(0, 10, t), rift: 0, red: 0, scar: 1, snow: 0.35 * (1 - sm(4, 14, t)), aurora: 1 - sm(1, 9, t)}),
		hide: (_id, _t, a) => ghosts.includes(a),
		overlay: Fade,
		audio: (ft) => ({muffle: 0, gain: 1 - sm(20, 23, ft)}),
	});
})();

export const ACT3: SceneDef[] = [sAfter, sNefor, sTotem, sSlam, sPov, sScythe, sFinal, sScreen, sClose, sDawn];
