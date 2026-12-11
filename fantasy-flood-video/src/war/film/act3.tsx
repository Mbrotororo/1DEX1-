import React from 'react';
import {AbsoluteFill} from 'remotion';
import {DODGE, FALL_BACK, FALL_SIDE, GUARD_HEAVY, HURT, KNEEL, MACE_SLAM, MACE_UP, TOTEM_RISE, WIND_O} from '../anim';
import type {CamState} from '../camera';
import {maceJump} from '../moves';
import type {FPose} from '../rig';
import {fissureDist} from '../Rift';
import {chestAt, matsAt} from '../stage';
import {Stage, faceTo, v3} from './kit';
import {NIGHT, NORTH, SOUTH, WAR, actor, breathe, cam, cuts, fixed, fn, goTo, pair} from './common';
import type {Flight} from './fx';
import {PovOverlay, povFilter, type PovPlan} from './pov';
import {scene, sm, type OverlayProps, type SceneDef} from './scene';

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
	st.corpse('new3', v3(5.6, 0, 0.4), -2.1, 'side');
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
				const c = cam(v3(0.25, 4.9, -16.2).lerp(v3(2.6, 7.2, -10.5), e), screen.clone().lerp(v3(0, 1.2, -5.5), sm(0.15, 0.85, k)), 10 + 36 * e);
				return c;
			}),
		],
		[3.2, fixed(v3(5.2, 0.55, 1.6), v3(4.4, 0.6, 1.2), v3(0, 1.3, -6.2), v3(0, 1.4, -6.2), 46)],
		[6.0, actor(me.a, [1.4, 0.3, -0.05], [1.3, 0.25, -0.05], 32)],
		[7.8, actor(nef.a, [1.4, -0.3, -0.05], [1.3, -0.25, -0.05], 32)],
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
	st.hit(nef, pi, 7.75, {crit: true, knock: 0.35, slow: 0.4});
	nef.step(0.2);
	pi.step(0.2);
	st.clash(pi, nef, 8.7, {style: 'o', big: true, power: 1.3, slow: 0.6});
	st.clash(nef, pi, 9.6, {style: 'h'});
	st.clash(pi, nef, 10.35, {style: 'h', power: 0.9});
	st.hit(pi, nef, 11.1, {knock: 0.45});
	nef.step(0.35);
	st.clash(nef, pi, 12.0, {style: 'o', slow: 0.4});
	st.clash(pi, nef, 12.9, {style: 'h', big: true, slow: 0.45});
	st.kill(nef, pi, 13.8, {style: 'h', crit: true, slow: 0.6, fall: 'fwd'});
	// Нефор опускается на колено, переводит дыхание, смотрит на постамент
	nef
		.key(15.6, nef.guard)
		.key(16.6, {...KNEEL, hy: -0.2}, 'io')
		.hold(18.6)
		.key(19.6, {...nef.guard, hy: -0.6, hp: -0.1}, 'io');
	const here = nef.spot();
	goTo(nef, 20.4, 23.8, here.clone().add(v3(-2.5, 0, -9)), {arms: nef.guard});
	// искры над магмой на каждом звоне — плюс угли снизу
	st.burst(() => [3.0, 6.2, 8.8, 12.95].map((t, i) => ({t, pos: v3(c.xc, -0.4, c.z), dir: v3(0, 1, 0), kind: 'fire' as const, power: 0.7, seed: 1300 + i})));
	st.sound(0.4, 'ambient/nether/soulsand_valley/wind2', 0.4);
	st.sound(1.0, 'fire/fire', 0.3);
	st.sound(7.2, 'fire/fire', 0.25);
	st.sound(13.8, 'entity/player/attack/crit1', 0.9);
	st.sound(15.4, 'fire/fire', 0.3);
	const b = st.build(LEN);
	const N = nef.a;
	const P = pi.a;
	// косы скрещены: камера в упор
	const lock = fn((s, k) => {
		const m = chestAt(N, s)
			.lerp(chestAt(P, s), 0.5)
			.add(v3(0, 0.55, 0));
		return cam(m.clone().add(v3(0.25 - k * 0.2, 0.15, 1.35)), m, 34);
	});
	const shots = cuts(b, LEN, [
		[0, pair(N, P, {from: [-1.5, 4.2, -0.5], to: [0.5, 3.8, -0.55], fov: 46})],
		[1.6, actor(P, [1.5, 0.45, 0.0], [1.35, 0.4, 0.0], 32)],
		[2.6, pair(N, P, {from: [-0.6, 2.4, -0.8], to: [0.6, 2.2, -0.85], fov: 44})],
		[3.6, pair(N, P, {from: [2.4, 0.95, 0.4], to: [2.2, 1.05, 0.35], lookK: 0.2, fov: 40})],
		[5.1, pair(N, P, {from: [0.2, 2.4, 4.0], to: [0.4, 2.9, 5.0], fov: 46})],
		[6.0, pair(N, P, {from: [-0.3, -3.6, -0.55], to: [0.3, -3.3, -0.6], fov: 44})],
		[7.0, pair(N, P, {from: [-2.4, -0.9, 0.4], to: [-2.2, -1.0, 0.35], lookK: 0.8, fov: 40})],
		[8.45, lock],
		[9.45, pair(N, P, {from: [-2.5, 1.0, 0.45], to: [-2.3, 1.1, 0.4], lookK: 0.8, fov: 40})],
		[11.6, pair(N, P, {from: [-0.5, 4.0, -0.45], to: [0.6, 3.7, -0.5], fov: 46})],
		[13.5, pair(N, P, {from: [-1.0, -2.6, -0.8], to: [0.8, -2.4, -0.8], fov: 44})],
		[15.8, pair(N, P, {from: [0, 3.5, 1.5], to: [0, 6.5, 4.5], fov: 46})],
		[19.4, actor(N, [1.6, 0.6, 0.0], [2.2, 0.9, 0.2], 40)],
	]);
	return scene('nefor-pioner', LEN, b, {shots, mood: (t) => WAR(t, {snow: 0.8})});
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
	ak.hold(TT)
		.key(TT + 0.3, TOTEM_RISE, 'out')
		.key(7.1, KNEEL, 'io')
		.key(7.8, at0(GUARD_HEAVY), 'io');
	me.key(5.6, me.guard)
		.step(-0.3)
		.key(6.6, {...me.guard, lean: me.guard.lean - 0.1});
	st.slow(TT - 0.1, 0.7, 0.2);
	st.burst(() => [
		{t: TT, pos: chestAt(ak.a, TT), dir: v3(0, 1, 0), kind: 'totem', power: 2.0, seed: 1401},
		{t: TT + 0.25, pos: chestAt(ak.a, TT + 0.25), dir: v3(0, 1, 0), kind: 'totem', power: 1.4, seed: 1402},
	]);
	st.sound(TT, 'item/totem/use_totem', 1);
	st.sound(TT + 0.05, 'random/levelup', 0.35, 0.8);
	st.sound(7.7, 'item/armor/equip_netherite3', 0.6);
	const b = st.build(LEN);
	const c0 = chestAt(ak.a, TT);
	const totem: Flight = {kind: 'totem', t0: TT, t1: TT + 0.75, from: c0.clone().add(v3(0, 0.3, 0)), to: c0.clone().add(v3(0, 2.2, 0)), stay: 0.35};
	const shots = cuts(b, LEN, [
		[0, pair(me.a, ak.a, {from: [-0.3, -3.4, -0.3], to: [0.3, -3.1, -0.25], fov: 42})],
		[1.9, pair(me.a, ak.a, {from: [2.6, 1.1, 0.5], to: [2.4, 1.2, 0.45], lookK: 0.25, fov: 40})],
		[3.6, pair(me.a, ak.a, {from: [-0.8, 2.5, -0.8], to: [0.6, 2.4, -0.8], fov: 44})],
		[4.6, pair(me.a, ak.a, {from: [0.4, -2.8, -0.6], to: [0.7, -3.2, -0.4], fov: 42})],
		[TT - 0.2, fixed(c0.clone().add(v3(2.4, 0.9, 1.6)), c0.clone().add(v3(2.1, 1.0, 1.3)), c0.clone().add(v3(0, 1.2, 0)), c0.clone().add(v3(0, 1.4, 0)), 44)],
		[8.2, actor(ak.a, [2.6, 0.6, -0.4], [2.2, 0.5, -0.3], 38)],
	]);
	return scene('totem', LEN, b, {shots, mood: (t) => WAR(t), flights: [totem]});
})();

// ------------------------------------------------------------------ 4. Булава сверху: 1DEX1 сбит, меч в снегу (3:45–3:55)
const sSlam = (() => {
	const st = new Stage();
	const LEN = 10;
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
		[0, pair(M, A, {from: [-2.3, 0.8, 0.4], to: [-2.1, 0.9, 0.35], lookK: 0.85, fov: 40})],
		[mj.tBurst, fn((s) => cam(chestAt(M, s).add(v3(0.8, -0.6, -1.6)), chestAt(A, s), 52))],
		[tS - 0.1, pair(M, A, {from: [0.2, -3.6, -0.5], to: [0.5, -4.2, -0.3], fov: 46})],
		[tS + 1.4, fn((s) => cam(LIE_AT.clone().add(v3(2.4, 0.35, -0.6)), chestAt(M, s).lerp(chestAt(A, s), 0.25), 42))],
	]);
	return scene('mace-slam', LEN, b, {shots, mood: (t) => WAR(t)});
})();

// ------------------------------------------------------------------ 5. Глазами 1DEX1: Нефор закрывает собой (3:55–4:08)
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
		[1.3, 6],
		[2.4, 3.5],
		[3.4, 4.5],
		[4.6, 3],
		[4.75, 10],
		[5.6, 4],
		[7.5, 5],
		[8.6, 9],
		[9.4, 14],
	],
	dark: [
		[0, 1],
		[1.5, 0.55],
		[4.6, 0.5],
		[4.8, 0.85],
		[6.0, 0.6],
		[8.5, 0.8],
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
	const LEN = 13;
	const me = st.add('me', LIE_AT, SOUTH, LIE);
	me.a.swaps = [{t: -10, right: null}];
	// меч лежит в снегу справа: не дотянуться (держатель невидим)
	const holder = st.add('me', LIE_AT.clone().add(v3(-2.0, 0, 0.5)), WEST);
	holder.a.drop = {t: -5};
	const ak = st.add('akvych', v3(0.5, 0, -6.3), NORTH, GUARD_HEAVY);
	const nef = st.add('nefor', v3(7, 0, -7.5), WEST);
	// голова и рука 1DEX1: тянется к мечу справа, потом — к Нефору
	const reachR: FPose = {...LIE, hy: -0.7, hp: 0.3, aRf: 0.5, aRo: 1.45, eR: 0.05};
	me.key(1.2, LIE)
		.key(2.1, {...LIE, hy: -0.7, hp: 0.3}, 'io')
		.key(2.6, reachR, 'out');
	me.key(2.8, {...reachR, aRo: 1.5, aRf: 0.45})
		.key(3.0, reachR)
		.key(3.15, {...reachR, aRo: 1.5});
	me.key(3.6, {...LIE, aRo: 1.1, aRf: 0.15}, 'io');
	me.hold(6.3);
	me.key(7.0, {...LIE, hp: 0.65, hy: 0.15}, 'io').key(7.8, {...LIE, hp: 0.65, hy: 0.15, aRf: 0.95, aRo: 0.5, eR: 0.15}, 'out');
	me.key(8.3, {...LIE, hp: 0.65, hy: 0.15, aRf: 0.9, aRo: 0.55, eR: 0.2}).key(9.2, {...LIE, hp: 0.6, hy: 0.1, aRf: 0.5, aRo: 0.8, eR: 0.3}, 'io');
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
	nef.key(4.85, HURT, 'out').key(5.45, KNEEL, 'io').hold(5.9).key(6.6, FALL_SIDE, 'in');
	nef.a.drop = {t: 4.8};
	st.slow(4.62, 0.35, 0.22);
	st.slow(5.3, 1.0, 0.5);
	st.shake(4.72, 1.0, 0.5);
	st.burst(() => [{t: 4.72, pos: chestAt(nef.a, 4.72), dir: v3(0, 0.4, -1), kind: 'armor', power: 1.2, seed: 1601}]);
	// звук глухой: сердце громко, остальное тихо и ниже
	POV_PLAN.beats.forEach((t, i) => st.sound(t, `mob/warden/heartbeat_${(i % 4) + 1}`, 1.0));
	st.sound(0.1, 'damage/hit1', 0.3, 0.6);
	st.sound(0.7, 'item/armor/equip_netherite2', 0.25, 0.7);
	for (let t = 3.5, i = 0; t < 4.25; t += 0.17, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.25, 0.75);
	st.sound(4.72, 'item/mace/smash_ground_heavy', 0.45, 0.7);
	st.sound(4.73, 'entity/player/attack/crit1', 0.3, 0.7);
	st.sound(6.6, 'damage/fallsmall', 0.3, 0.7);
	st.sound(9.85, 'ambient/nether/soulsand_valley/wind3', 0.5);
	const b = st.build(LEN);
	const F = b.clock.F;
	const M = me.a;
	const N = nef.a;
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
	return scene('pov', LEN, b, {
		shots,
		mood: (t) => WAR(t),
		overlay: Over,
		headless: (a, t) => a === M && t < POV_PLAN.end - 0.01,
		hide: (_id, t, a) => a === holder.a || (a === N && t < 3.45),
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
	const holder = st.add('me', LIE_AT.clone().add(v3(-2.0, 0, 0.5)), WEST);
	holder.a.drop = {t: -5};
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
		[2.0, fixed(NEF_AT.clone().add(v3(1.3, 0.7, -1.4)), NEF_AT.clone().add(v3(1.1, 0.8, -1.3)), NEF_AT.clone().add(v3(0, 0.3, -0.6)), NEF_AT.clone().add(v3(0, 0.6, -0.9)), 38)],
		[3.8, fixed(v3(1.6, 2.0, -3.2), v3(1.4, 2.1, -3.0), v3(0.5, 1.4, -9.0), v3(0.5, 1.5, -9.0), 44)],
		[5.6, fixed(v3(-1.5, 0.45, -6.8), v3(-1.2, 0.5, -6.6), v3(0.5, 1.9, -10), v3(0.5, 2.0, -10), 46)],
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
	// коса Нефора у постамента
	const scythe = st.add('nefor', v3(2.4, 0, -10.6), SOUTH);
	scythe.a.drop = {t: -10, stick: true};
	ghosts.push(scythe.a);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(-5, 0.45, 12), v3(-4, 0.5, 16), v3(0, 1.6, 60), v3(0, 2.2, 60), 44)],
		[8, fixed(v3(3.6, 0.7, -8.6), v3(3.2, 0.75, -9.0), v3(2.4, 0.6, -10.6), v3(1.6, 1.2, -11.6), 40)],
		[14.5, fixed(v3(0.5, 2.2, -7), v3(0, 26, 14), v3(0, 1.6, -12.5), v3(0, 4, 60), 46)],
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
