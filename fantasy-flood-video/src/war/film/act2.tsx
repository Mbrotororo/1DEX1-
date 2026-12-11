import {BOW_AIM, BOW_DOWN, RUN_A, CHOP, CROUCH, DODGE, GUARD_HEAVY, HURT, LAND, LAUNCH, MACE_SLAM, MACE_UP, RECOIL, SPEAR_THROW, SPEAR_WIND, THROW_DOWN, THROW_UP, TUCK, WIND_O} from '../anim';
import {MUSIC} from '../clock';
import {maceJump} from '../moves';
import {mixP, type FPose} from '../rig';
import {fissureDist} from '../Rift';
import {FUNTIME, PLAYERS} from '../roster';
import {chestAt, shieldFace} from '../stage';
import {LOGO_HIT} from '../Shrine';
import {CLASH_F, Stage, faceTo, v3, type Puppet} from './kit';
import {HW_ORDER, NORTH, SOUTH, WAR, actor, background, cam, chase, cuts, fixed, fn, gait, gaitSteps, guardArms, marchInPlace, pair, skirmish, whiteFlash} from './common';
import type {Bolt, Flight} from './fx';
import {scene, type SceneDef} from './scene';

// Акт 2 — «BIBLE X3» (1:01–2:38): армии идут навстречу, на дропе (1:28)
// прыгают друг на друга, дальше дуэли по всей долине: у терема, у трещины,
// у костров, у сруба (молния трезубца), Аквыч в середине поля, жемчуг в
// метели, огненная стрела SMYRF, гибель Zako, логотип вдребезги, щит BAIN.

const BEAT = MUSIC.biblePeriod;
const DROP = MUSIC.drop - MUSIC.bibleAt; // 27.116 с от начала акта
// ------------------------------------------------------------------ 1. Разгон и сшибка (1:01–1:34)
const sCharge = (() => {
	const st = new Stage();
	const LEN = 33;
	const HW_Z = -10;
	const FT_Z = 33;
	const front: Record<string, string> = {
		new4: 'frost',
		new3: 'spartan',
		new2: 'titan',
		drevchik: 'plaid',
		bloodu: 'assassin',
		me: 'akvych',
		nefor: 'pioner',
		zako: 'ronin',
		bain: 'raider',
		deadlonely: 'grin',
		vasabi: 'leopard',
		new1: 'chef',
	};
	const ftAll = [...FUNTIME, ...PLAYERS].map((d) => d.id);
	const back = ftAll.filter((id) => !Object.values(front).includes(id));
	// тайминг бега: марш на месте под бит, трусцой, спринт, прыжок
	const M0 = 0.2423 + BEAT * 2;
	const M1 = 13.0;
	const S1 = 26.6;
	const TJ = 26.75;
	const TH = DROP + 0.32; // сшибка в воздухе — в слоу-мо сразу после дропа
	const ADV = 0.6;
	// разгон без проскальзывания: шагом, потом бегом, в конце — спринт; скорость растёт
	// плавно (v0 → v1), путь до прыжка ровно такой, чтобы сшибка была на прежнем месте
	const D = (FT_Z - HW_Z - 2.5) / 2 - ADV;
	const V0 = 0.75;
	const V1 = 5.2;
	const PW = (V1 - V0) / (D / (S1 - M1) - V0) - 1;
	const dist = (t: number) => {
		const u = Math.min(1, Math.max(0, (t - M1) / (S1 - M1)));
		return (S1 - M1) * (V0 * u + ((V1 - V0) * Math.pow(u, PW + 1)) / (PW + 1));
	};
	const steps = gaitSteps(M1, S1, dist);
	const run = (p: Puppet) => {
		const g = p.guard;
		marchInPlace(p, M0, M1, BEAT, g);
		gait(p, M1, S1, dist, g);
	};
	const leap = (p: Puppet) => {
		const g = p.guard;
		p.key(TJ, guardArms(CROUCH, g), 'out');
		p.step(ADV * 0.7);
		p.key(TJ + 0.33, {...WIND_O, y: 1.35, air: 1}, 'out');
		p.step(ADV * 0.3);
		p.key(TH, {...mixP(WIND_O, CHOP, CLASH_F), y: 0.55, air: 1}, 'in');
		p.key(TH + 0.2, {...RECOIL, y: 0}, 'in');
		p.key(TH + 0.6, g);
	};
	const hw: Record<string, Puppet> = {};
	const ft: Record<string, Puppet> = {};
	HW_ORDER.forEach((id, i) => {
		const x = (i - 6) * 2.05;
		hw[id] = st.add(id, v3(x, 0, HW_Z), SOUTH);
		if (id === 'smyrf') return;
		run(hw[id]);
		leap(hw[id]);
		const f = front[id];
		ft[f] = st.add(f, v3(x, 0, FT_Z), NORTH);
		run(ft[f]);
		leap(ft[f]);
		st.quiet(() => st.clashFx(hw[id], ft[f], TH, 0.8));
	});
	back.forEach((id, i) => {
		const x = -13 + i * 2.0;
		ft[id] = st.add(id, v3(x, 0, FT_Z + 2.6), NORTH);
		run(ft[id]);
		// задний ряд тормозит за два шага
		ft[id].step(0.55).key(S1 + 0.2, {...RUN_A, lRf: 0.45, lLf: -0.35, kR: 0.3, kL: 0.7, lean: 0.05}, 'out');
		ft[id].step(0.2).key(S1 + 0.55, ft[id].guard, 'io');
	});
	// SMYRF остаётся у постамента и стреляет поверх своих
	const sm_ = hw.smyrf;
	sm_.key(0.01, BOW_DOWN).key(16.6, BOW_DOWN).key(17.1, BOW_AIM, 'out').key(17.6, BOW_AIM).key(17.8, BOW_DOWN, 'out');
	// сшибка: в слоу-мо прямо на дропе
	st.slow(DROP, 0.62, 0.17);
	st.clashFx(hw.me, ft.akvych, TH, 1.3, true);
	for (let i = 0; i < 6; i++) st.sound(TH + 0.02 + i * 0.035, `entity/player/attack/strong${(i % 6) + 1}`, 0.7);
	st.sound(TH, 'random/anvil_land', 0.45, 0.9);
	st.shake(TH, 1.4, 0.6);
	// дальше — свалка; главные звенят громко
	st.clash(ft.akvych, hw.me, TH + 1.0, {style: 'o', big: true});
	st.clash(hw.me, ft.akvych, TH + 1.75, {style: 'h'});
	st.clash(ft.pioner, hw.nefor, TH + 1.25, {style: 'h'});
	Object.entries(front).forEach(([h, f], i) => {
		if (h === 'me') return;
		skirmish(st, hw[h], ft[f], TH + 0.9, LEN, i * 5 + 2);
	});
	// звуки: рог, марш под бит, бег, прыжок
	st.sound(0.05, 'item/goat_horn/call0', 0.9);
	st.sound(1.4, 'item/goat_horn/call2', 0.7, 0.8);
	for (let t = M0, i = 0; t < M1; t += BEAT, i++) {
		st.sound(t, `step/snow${(i % 4) + 1}`, 0.55);
		if (i % 2 === 0) st.sound(t + 0.02, `item/armor/equip_netherite${(i % 4) + 1}`, 0.22);
	}
	// шаги армии: на каждую постановку стопы, чуть вразнобой — топот строя
	steps.forEach((t, i) => {
		st.sound(t, `step/snow${(i % 4) + 1}`, 0.5);
		st.sound(t + 0.045, `step/snow${((i + 2) % 4) + 1}`, 0.3, 0.9);
		if (i % 3 === 0) st.sound(t + 0.02, `item/armor/equip_netherite${(i % 4) + 1}`, 0.14);
	});
	st.sound(16.2, 'item/goat_horn/call5', 0.6);
	st.sound(17.6, 'random/bow', 0.8);
	st.sound(TJ, 'entity/player/attack/sweep1', 0.7);
	st.sound(TJ + 0.04, 'entity/player/attack/sweep3', 0.6);
	const b = st.build(LEN);
	const me = hw.me.a;
	const ak = ft.akvych.a;
	const arrow: Flight = {kind: 'arrow', t0: 17.6, t1: 19.0, from: chestAt(sm_.a, 17.6).add(v3(0.25, 0.3, 0.5)), to: v3(-3.4, 0.08, 26.5), arc: 4.5, stay: 14};
	const shots = cuts(b, LEN, [
		[0, fixed(v3(4.2, 3.1, -14.6), v3(3.3, 2.8, -13.6), v3(0, 1.0, 14), v3(0, 1.1, 14), 48)],
		[2.6, actor(me, [1.5, 0.55, -1.45], [1.35, 0.5, -1.4], 44, 'chest', -0.9)],
		[4.4, actor(ak, [2.3, 0.45, -0.1], [2.05, 0.4, -0.08], 34)],
		[6.2, actor(hw.nefor.a, [2.1, -0.5, -0.1], [1.9, -0.45, -0.08], 34)],
		[8.0, fixed(v3(-15, 0.7, 30.5), v3(-13.5, 0.9, 29.8), v3(0, 2, 33), v3(0, 2.1, 32), 44)],
		[10.6, actor(ft.pioner.a, [2.2, 0.55, -0.05], [2.0, 0.5, -0.05], 34)],
		[12.4, actor(me, [1.3, 0.12, 0], [1.18, 0.1, 0], 26)],
		[13.3, actor(me, [3.2, -1.6, 0.1], [2.9, -1.4, 0.0], 44, 'chest')],
		[16.5, actor(sm_.a, [1.7, 1.3, -0.1], [1.5, 1.1, 0], 38)],
		[18.3, fixed(v3(1.2, 0.35, 15.5), v3(1.2, 0.4, 14.8), v3(0, 1.7, 27), v3(0, 1.7, 25), 40)],
		[20.0, actor(me, [2.8, 0.45, -0.7], [2.4, 0.4, -0.6], 46, 'chest')],
		[22.2, actor(ak, [2.8, -0.5, -0.6], [2.4, -0.4, -0.5], 46, 'chest')],
		[24.0, fixed(v3(-19, 1.4, 9.2), v3(-17.5, 1.5, 9.4), v3(0, 1.5, 10), v3(0, 1.5, 10.5), 48)],
		[25.3, actor(me, [1.5, 0.35, 0], [1.35, 0.3, 0], 30)],
		[26.3, fixed(v3(-9.5, 0.45, 9.6), v3(-9.0, 0.5, 10.2), v3(0, 2.2, 11.4), v3(0, 1.6, 11.4), 55)],
		[TH + 0.3, pair(me, ak, {from: [0, 2.3, 0.15], to: [0.35, 2.1, 0.25], fov: 38})],
		[TH + 2.3, fixed(v3(9, 9, 2), v3(11, 8, 4), v3(0, 0, 11), v3(0, 0, 12), 50)],
	]);
	return scene('charge', LEN, b, {shots, mood: (t) => WAR(t), flights: [arrow]});
})();

// ------------------------------------------------------------------ 2. Zako против Ronin у терема (1:34–1:41)
const sZako = (() => {
	const st = new Stage();
	const LEN = 7;
	const [zk, rn] = st.pair('zako', 'ronin', v3(-33, 0, 14), 0, 2.5);
	st.clash(rn, zk, 0.4, {style: 'h'});
	st.clash(zk, rn, 1.1, {style: 'o'});
	st.dodge(zk, rn, 1.75, DODGE);
	st.clash(rn, zk, 2.4, {style: 'o', slow: 0.25});
	st.clash(zk, rn, 3.1, {style: 'h', power: 0.8});
	st.clash(zk, rn, 3.8, {style: 'o', power: 0.9});
	st.kill(zk, rn, 4.5, {style: 'h', crit: true, slow: 0.4, fall: 'back'});
	background(
		st,
		[
			['new2', 'titan', -36.5, 21, 0.4],
			['new3', 'ghost', -36, 7, -0.3],
		],
		0,
		LEN,
	);
	st.corpse('wolf', v3(-30.5, 0, 10.2), 1.1);
	st.corpse('mercenary', v3(-29.8, 0, 18.3), -2.2, 'side');
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, pair(zk.a, rn.a, {from: [-0.4, -3.7, 0.25], to: [0.4, -3.3, 0.3], fov: 42})],
		[1.7, pair(zk.a, rn.a, {from: [2.3, -0.8, 0.4], to: [2.1, -1.0, 0.35], lookK: 0.2, fov: 38})],
		[2.9, pair(zk.a, rn.a, {from: [-1.2, -2.7, -0.7], to: [1.0, -2.5, -0.75], fov: 44})],
		[4.3, pair(zk.a, rn.a, {from: [0.3, -3.4, -0.3], to: [0.6, -4.4, 0.2], fov: 40})],
	]);
	return scene('zako-ronin', LEN, b, {shots, mood: (t) => WAR(t)});
})();

// ------------------------------------------------------------------ 3. Bloodu455 против Assassin у трещины (1:41–1:49)
const crackEdge = (z: number, gap: number) => {
	let xc = 0;
	let best = Infinity;
	for (let x = -10; x <= 10; x += 0.05) {
		const d = fissureDist(x, z);
		if (d < best) [best, xc] = [d, x];
	}
	let x = xc;
	while (fissureDist(x, z) < gap) x += 0.05;
	return x;
};
const sBloodu = (() => {
	const st = new Stage();
	const LEN = 8;
	const x = crackEdge(45, 0.9);
	const [bl, as] = st.pair('bloodu', 'assassin', v3(x, 0, 45), 0, 2.5);
	st.clash(as, bl, 0.45, {style: 'h'});
	st.clash(bl, as, 1.15, {style: 'o', power: 1.1});
	st.clash(bl, as, 1.85, {style: 'h'});
	st.hit(as, bl, 2.55, {knock: 0.35});
	st.clash(bl, as, 3.3, {style: 'h', slow: 0.3});
	st.kill(bl, as, 4.1, {style: 'o', crit: true, slow: 0.4, fall: 'side'});
	background(st, [['new4', 'cyber', x + 8, 38, 0.8]], 0, LEN);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, pair(bl.a, as.a, {from: [-0.4, 3.9, -0.45], to: [0.4, 3.5, -0.5], fov: 44})],
		[1.6, pair(bl.a, as.a, {from: [2.2, 0.9, 0.35], to: [2.0, 1.0, 0.3], lookK: 0.2, fov: 38})],
		[2.9, pair(bl.a, as.a, {from: [-1.0, 2.4, -0.75], to: [0.8, 2.2, -0.8], fov: 44})],
		[4.0, pair(bl.a, as.a, {from: [0.2, 2.6, 4.2], to: [0.4, 3.2, 5.2], fov: 46})],
	]);
	return scene('bloodu-assassin', LEN, b, {shots, mood: (t) => WAR(t)});
})();

// ------------------------------------------------------------------ 4. BAIN против Raider у костров (1:49–1:56)
const sBain = (() => {
	const st = new Stage();
	const LEN = 7;
	const [bn, rd] = st.pair('bain', 'raider', v3(7.6, 0, -8.2), 0, 2.5);
	st.block(rd, bn, 0.5, {style: 'thrust'});
	st.block(rd, bn, 1.25, {style: 'thrust'});
	st.block(rd, bn, 2.0, {style: 'o', slow: 0.3});
	st.kill(bn, rd, 2.9, {style: 'o', crit: true, slow: 0.45, fall: 'back'});
	background(
		st,
		[
			['new1', 'chef', 3, -2, 0.3],
			['new4', 'cyber', 12, 0.5, -0.5],
		],
		0,
		LEN,
	);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, pair(bn.a, rd.a, {from: [2.7, 1.35, 0.45], to: [2.5, 1.45, 0.4], lookK: 0.2, fov: 40})],
		[1.15, pair(bn.a, rd.a, {from: [-0.2, -3.0, -0.45], to: [0.3, -2.8, -0.5], fov: 42})],
		[2.6, pair(bn.a, rd.a, {from: [0.2, 3.1, -0.3], to: [0.5, 3.4, 0.0], fov: 40})],
		[4.2, pair(bn.a, rd.a, {from: [-2.6, 0.7, 0.5], to: [-2.9, 0.8, 0.6], lookK: 1.6, lookY: -0.6, fov: 46})],
	]);
	return scene('bain-raider', LEN, b, {shots, mood: (t) => WAR(t)});
})();

// ------------------------------------------------------------------ 5. Древчик против Плэда у сруба: молния (1:56–2:04)
const sDrev = (() => {
	const st = new Stage();
	const LEN = 8;
	// на 4 блока от края поля: у x ≤ -34 начинается насыпь двора (дом у опушки) — трезубец втыкался в неё
	const [dr, pl] = st.pair('drevchik', 'plaid', v3(-29.5, 0, 52), 0, 2.5);
	st.clash(pl, dr, 0.45, {style: 'thrust'});
	st.clash(dr, pl, 1.15, {style: 'h'});
	st.hit(pl, dr, 1.85, {style: 'thrust', knock: 1.0});
	// бросок трезубца с «Громовержцем»
	const TT = 2.8;
	const TB = 3.2;
	dr.key(2.45, SPEAR_WIND)
		.key(TT + 0.05, SPEAR_THROW, 'in')
		.key(3.5, dr.guard);
	dr.a.swaps = [
		{t: TT, right: null},
		{t: 4.9, right: 'trident_blue'},
	];
	pl.key(2.6, pl.guard);
	pl.key(3.05, pl.guard);
	pl.key(3.12, HURT, 'out');
	pl.hit(3.05);
	st.die(pl, TB, 'back');
	st.slow(TT - 0.05, 0.5, 0.2);
	// ловит вернувшийся трезубец
	dr.key(4.7, dr.guard)
		.key(4.88, {...dr.guard, aRf: 1.25, eR: 0.35}, 'out')
		.key(5.2, dr.guard);
	st.burst(() => [
		{t: TB, pos: chestAt(pl.a, TB), dir: v3(0, 1, 0), kind: 'bolt', power: 1.6, seed: 501},
		{t: TB, pos: chestAt(pl.a, TB).setY(0.1), dir: v3(0, 1, 0), kind: 'smash', power: 1.1, seed: 502},
		...[0, 0.45, 0.9, 1.35, 1.8, 2.25].map((d, i) => ({t: TB + 0.15 + d, pos: chestAt(pl.a, TB + 0.15 + d), dir: v3(0, 1, 0), kind: 'fire' as const, power: 0.8, seed: 510 + i})),
	]);
	st.sound(TT, 'item/trident/throw1', 1);
	st.sound(3.05, 'item/trident/pierce2', 1);
	st.sound(TB, 'item/trident/thunder1', 1);
	st.sound(TB + 0.05, 'ambient/weather/thunder2', 0.9);
	st.sound(TB + 0.3, 'fire/ignite', 0.7);
	st.sound(TB + 0.5, 'fire/fire', 0.6);
	st.sound(4.3, 'item/trident/return1', 0.9);
	st.sound(4.9, 'item/trident/return3', 0.7);
	st.shake(TB, 1.6, 0.6);
	background(
		st,
		[
			['new2', 'blaze', -27, 60, 0.6],
			['deadlonely', 'wolf', -26, 45, -0.4],
		],
		0,
		LEN,
	);
	const b = st.build(LEN);
	const hand = (t: number) => chestAt(dr.a, t).add(v3(0, 0.7, 0));
	const spear: Flight = {kind: 'trident', item: 'trident_blue', t0: TT, t1: 3.05, from: hand(TT), to: chestAt(pl.a, 3.05), arc: 0.3};
	const back: Flight = {kind: 'trident', item: 'trident_blue', t0: 4.3, t1: 4.88, from: chestAt(pl.a, 4.3).add(v3(0, 0.4, 0)), to: hand(4.88), arc: 1.2, glow: '#7fe6ff'};
	const bolt: Bolt = {t: TB, at: chestAt(pl.a, TB).setY(0), seed: 7};
	const plAt = chestAt(pl.a, TB);
	const shots = cuts(b, LEN, [
		// с западной стороны, лицом к полю: за спиной у бойцов не стена склона, трезубцы на фоне поля
		[0, pair(dr.a, pl.a, {from: [-0.3, 3.0, 0.2], to: [0.4, 2.7, 0.25], fov: 44})],
		// из-за плеча Древчика с той же западной стороны: оба бойца и трезубцы в кадре, позади — поле
		[1.75, pair(dr.a, pl.a, {from: [-3.0, 2.8, 0.5], to: [-2.7, 2.6, 0.45], lookK: 0.35, fov: 44})],
		[TT, fixed(plAt.clone().add(v3(3.2, 0.2, -2.8)), plAt.clone().add(v3(3.0, 0.25, -2.6)), plAt.clone().add(v3(0, -0.2, -1.6)), plAt.clone().add(v3(0, 0, -0.4)), 48)],
		[3.12, fixed(plAt.clone().add(v3(7.5, 1.4, -7)), plAt.clone().add(v3(7.8, 1.6, -7.6)), plAt.clone().add(v3(0, 3.5, 0)), plAt.clone().add(v3(0, 2.2, 0)), 52)],
		[4.2, pair(dr.a, pl.a, {from: [-3.5, -1.9, 0.6], to: [-3.3, -1.7, 0.55], lookK: 0.45, fov: 44})],
		[5.1, pair(dr.a, pl.a, {from: [0.4, -3.0, -0.5], to: [0.8, -3.6, -0.2], fov: 40})],
	]);
	return scene('drev-plaid', LEN, b, {shots, mood: (t) => WAR(t), flights: [spear, back], bolts: [bolt], overlay: whiteFlash(TB, 0.35)});
})();

// ------------------------------------------------------------------ 6. Аквыч и Васаби: булава сверху (2:04–2:10)
const sVasabi = (() => {
	const st = new Stage();
	const LEN = 6;
	const P = v3(-5, 0, 6);
	const ak = st.add('akvych', P, SOUTH, GUARD_HEAVY);
	const vs = st.add('vasabi', v3(-5, 0, 11.4), NORTH);
	const mj = maceJump(ak.a.def, P, SOUTH, {t0: 0.45, z0: 0, z1: 4.4, height: 4.6, up: 0.78, down: 0.36, flips: 1});
	ak.a.keys = mj.keys;
	ak.z = 4.4;
	if (mj.charge) st.charges.push(mj.charge);
	st.gusts.push(...mj.gusts);
	const tS = mj.tSmash;
	ak.key(tS + 0.5, at0(MACE_SLAM)).key(tS + 1.3, {...GUARD_HEAVY, hp: -0.1}, 'io');
	vs.key(tS - 0.45, vs.guard).key(tS - 0.15, WIND_O, 'out');
	st.die(vs, tS, 'back');
	st.slow(mj.tBurst + 0.6, 0.35, 0.2);
	st.slow(tS - 0.06, 0.35, 0.18);
	st.burst(() => [
		{t: tS, pos: v3(-5, 0.05, 10.6), dir: v3(0, 1, 0), kind: 'smash', power: 1.6, seed: 601},
		{t: tS, pos: chestAt(vs.a, tS), dir: v3(0, 0.3, 1), kind: 'armor', power: 1.3, seed: 602},
	]);
	st.gusts.push({t: tS, pos: v3(-5, 0.4, 10.6), size: 4.4, seed: 61});
	st.sound(mj.tBurst, 'entity/wind_charge/wind_burst1', 1);
	st.sound(mj.tBurst + 0.3, 'item/mace/smash_air2', 0.7);
	st.sound(tS, 'item/mace/smash_ground_heavy', 1);
	st.sound(tS, 'entity/player/attack/crit2', 0.9);
	st.sound(tS + 0.03, 'damage/hit3', 0.8);
	st.shake(tS, 1.8, 0.7);
	background(
		st,
		[
			['new1', 'mercenary', -12, 14, 0.5],
			['new3', 'joker', 3, 3, -0.6],
		],
		0,
		LEN,
	);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, actor(ak.a, [2.1, 1.2, -0.4], [1.9, 1.0, -0.5], 40, 'chest')],
		[mj.tBurst, fn((s) => cam(v3(-4.0, 0.35, 12.9), chestAt(ak.a, s), 52))],
		[tS - 0.1, pair(ak.a, vs.a, {from: [0.6, -3.4, -0.6], to: [0.8, -3.8, -0.4], fov: 42})],
		[tS + 1.2, actor(ak.a, [2.4, 0.6, -0.3], [2.7, 0.8, -0.2], 40)],
	]);
	return scene('akvych-vasabi', LEN, b, {shots, mood: (t) => WAR(t)});
})();
function at0(p: FPose): FPose {
	return {...p, x: 0, z: 0};
}

// ------------------------------------------------------------------ 7. Дедлонели: жемчуг за спину Грина, метель (2:10–2:16)
const sPearl = (() => {
	const st = new Stage();
	const LEN = 6;
	const [gr, n1] = st.pair('grin', 'new1', v3(32.5, 0, 32.75), 0, 2.5);
	const B = v3(32.5, 0, 29.4);
	const A = v3(26, 0, 23.5);
	const dA = st.add('deadlonely', A, faceTo(A, B));
	const dB = st.add('deadlonely', B, SOUTH);
	const TP = 1.75;
	dA.key(0.45, dA.guard).key(0.62, SPEAR_WIND).key(0.86, SPEAR_THROW, 'in').key(1.4, dA.guard);
	dB.key(TP, guardArms(CROUCH, dB.guard)).key(TP + 0.35, dB.guard, 'out');
	skirmish(st, n1, gr, 0, 2.05, 4);
	st.kill(dB, gr, 2.6, {style: 'h', crit: true, slow: 0.45, fall: 'fwd'});
	st.slow(TP - 0.1, 0.35, 0.22);
	st.burst(() => [
		{t: TP, pos: chestAt(dA.a, TP), dir: v3(0, 1, 0), kind: 'portal', power: 1.2, seed: 701},
		{t: TP, pos: chestAt(dB.a, TP), dir: v3(0, 1, 0), kind: 'portal', power: 1.4, seed: 702},
	]);
	st.sound(0.86, 'random/bow', 0.7, 0.6);
	st.sound(TP, 'mob/endermen/portal', 1);
	st.sound(TP + 0.05, 'mob/endermen/portal2', 0.6);
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind2', 0.5);
	const b = st.build(LEN);
	const pearl: Flight = {kind: 'pearl', t0: 0.86, t1: TP, from: chestAt(dA.a, 0.86).add(v3(0, 0.8, 0)), to: B.clone().add(v3(0, 0.15, 0)), arc: 2.4};
	const shots = cuts(b, LEN, [
		[0, actor(dA.a, [1.9, -1.2, 0], [1.7, -1.0, 0.05], 40, 'chest')],
		[0.95, chase(pearl, 2.2, 0.6, 0.5, 52)],
		[TP, pair(dB.a, gr.a, {from: [0, 3.0, 0.2], to: [0.3, 2.7, 0.1], fov: 40})],
		[3.6, pair(dB.a, gr.a, {from: [-0.4, -3.2, 0.3], to: [-0.8, -3.8, 0.6], fov: 42})],
	]);
	return scene('pearl', LEN, b, {shots, mood: (t) => WAR(t, {snow: 1.8}), flights: [pearl], hide: (_id, t, a) => (a === dA.a && t >= TP + 0.02) || (a === dB.a && t < TP - 0.02)});
})();

// ------------------------------------------------------------------ 8. Огненная стрела SMYRF над всем полем (2:16–2:22)
const sArrow = (() => {
	const st = new Stage();
	const LEN = 6;
	const sm2 = st.add('smyrf', v3(-2.6, 2, -15.2), SOUTH, BOW_DOWN);
	const [bl, ps] = st.pair('bloodu', 'psycho', v3(11, 0, 27.5), Math.PI / 2, 2.5);
	const tx = st.add('toxik', v3(7.6, 0, 27.5), Math.PI / 2);
	const REL = 1.0;
	const HIT = 2.3;
	sm2
		.key(0.2, BOW_DOWN)
		.key(0.6, BOW_AIM, 'out')
		.key(REL, BOW_AIM)
		.key(REL + 0.25, BOW_DOWN, 'out');
	skirmish(st, bl, ps, 0, LEN, 9);
	tx.key(1.5, tx.guard).key(2.05, WIND_O, 'out');
	st.die(tx, HIT, 'side');
	st.slow(REL + 0.05, 1.15, 0.24);
	background(
		st,
		[
			['new4', 'frost', -5, 3, 0.3],
			['new3', 'spartan', 4, 6, -0.5],
			['new2', 'titan', -2, 13, 0.9],
			['drevchik', 'blaze', 8, 14, -0.2],
			['deadlonely', 'wolf', 16, 20, 0.6],
			['me', 'knight', 1, 21, -0.4],
			['nefor', 'pioner', -8, 22, 0.2],
			['new1', 'ghost', 14, 9, 1.1],
		],
		0,
		LEN,
	);
	st.corpse('zombie', v3(-1, 0, 9), 0.5);
	st.corpse('halfzombie', v3(6, 0, 18.5), 2.4, 'side');
	st.corpse('cyber', v3(-9, 0, 12), -1.2);
	st.corpse('vasabi', v3(-5, 0, 11.6), Math.PI, 'back');
	st.burst(() => [
		{t: 0.55, pos: chestAt(sm2.a, 0.55).add(v3(0.3, 0.3, 0.55)), dir: v3(0, 1, 0), kind: 'fire', power: 0.6, seed: 801},
		{t: HIT, pos: chestAt(tx.a, HIT), dir: v3(1, 0.4, 0), kind: 'fire', power: 1.0, seed: 802},
		{t: HIT, pos: chestAt(tx.a, HIT), dir: v3(1, 0.4, 0), kind: 'armor', power: 1.0, seed: 803},
		{t: HIT + 0.5, pos: chestAt(tx.a, HIT + 0.5), dir: v3(0, 1, 0), kind: 'fire', power: 0.7, seed: 804},
	]);
	st.sound(0.55, 'fire/ignite', 0.8);
	st.sound(0.6, 'item/armor/equip_leather2', 0.5);
	st.sound(REL, 'random/bow', 1);
	st.sound(REL + 0.1, 'fire/fire', 0.35);
	st.sound(HIT, 'random/bowhit1', 1);
	st.sound(HIT, 'damage/hit2', 0.8);
	st.sound(HIT + 0.1, 'fire/fire', 0.6);
	const b = st.build(LEN);
	const arrow: Flight = {kind: 'arrow', t0: REL, t1: HIT, from: chestAt(sm2.a, REL).add(v3(0.25, 0.3, 0.6)), to: chestAt(tx.a, HIT), arc: 3.0, fire: true, stay: 0.2};
	const shots = cuts(b, LEN, [
		[0, actor(sm2.a, [1.6, 1.0, -0.05], [1.45, 0.9, 0], 36)],
		[REL, chase(arrow, 2.1, 0.65, 0.5, 54)],
		[HIT - 0.02, pair(tx.a, bl.a, {from: [0.3, -3.0, -0.2], to: [0.6, -3.6, 0.1], fov: 42})],
	]);
	return scene('fire-arrow', LEN, b, {shots, mood: (t) => WAR(t), flights: [arrow]});
})();

// ------------------------------------------------------------------ 9. Гибель Zako (2:22–2:26)
const sZakoDies = (() => {
	const st = new Stage();
	const LEN = 4;
	const [zk, sa] = st.pair('zako', 'samurai', v3(-33, 0, 20), 0, 2.5);
	st.clash(sa, zk, 0.1, {style: 'h', power: 0.7});
	st.kill(sa, zk, 0.85, {style: 'o', slow: 0.35, fall: 'fwd', stick: true});
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [[0, pair(zk.a, sa.a, {from: [-0.5, -3.4, -0.55], to: [0.2, -3.0, -0.6], fov: 40, lookK: 0.35})]]);
	return scene('zako-dies', LEN, b, {shots, mood: (t) => WAR(t)});
})();

// ------------------------------------------------------------------ 10. Аквыч разбивает логотип HW (2:26–2:32)
const sLogo = (() => {
	const st = new Stage();
	const LEN = 6;
	const P = v3(-0.4, 0, -7.5);
	const ak = st.add('akvych', P, NORTH, GUARD_HEAVY);
	const HIT = 2.0;
	const flip = (p: FPose, k: number): FPose => ({...p, pitch: p.pitch + Math.PI * 2 * k});
	ak.key(0.3, {...GUARD_HEAVY, hp: -0.45}, 'out');
	ak.key(0.62, THROW_UP).key(0.8, THROW_DOWN, 'in').key(0.96, CROUCH, 'out');
	// взлёт на заряде ветра, сальто, булава сверху в логотип
	const fly = (t: number, p: FPose, fwd: number, y: number, e?: 'in' | 'out' | 'io' | 'lin') => ak.key(t, {...p, z: fwd, y, air: 1}, e);
	fly(1.08, LAUNCH, 0.3, 0.6, 'out');
	fly(1.3, flip(TUCK, 0.35), 3.2, 4.2);
	fly(1.5, flip(TUCK, 0.7), 6.0, 6.3);
	fly(1.72, flip(MACE_UP, 1), 8.6, 7.15, 'out');
	fly(HIT, flip(MACE_SLAM, 1), 10.0, 6.75, 'in');
	fly(2.25, flip(MACE_SLAM, 1), 9.1, 5.4);
	fly(2.58, flip(LAND, 1), 7.4, 2.0, 'in');
	ak.key(3.3, flip({...GUARD_HEAVY, y: 2}, 1), 'io');
	ak.z = 7.4;
	ak.key(4.4, flip({...GUARD_HEAVY, y: 2, hp: -0.1}, 1));
	st.slow(HIT - 0.1, 0.5, 0.2);
	st.burst(() => [
		{t: HIT, pos: LOGO_HIT.clone(), dir: v3(0, 0.4, 1).normalize(), kind: 'smash', power: 1.4, seed: 1001},
		{t: HIT, pos: LOGO_HIT.clone(), dir: v3(0, 0.4, 1).normalize(), kind: 'magic', power: 1.2, seed: 1002},
		{t: 2.58, pos: v3(-0.4, 2.05, -14.9), dir: v3(0, 1, 0), kind: 'smash', power: 0.8, seed: 1003},
	]);
	st.sound(0.8, 'random/bow', 0.5, 0.7);
	st.sound(1.0, 'entity/wind_charge/wind_burst2', 1);
	st.sound(1.25, 'item/mace/smash_air1', 0.7);
	st.sound(HIT, 'item/mace/smash_ground_heavy', 1);
	st.sound(HIT, 'random/explode3', 0.7);
	st.sound(HIT + 0.02, 'random/glass1', 0.9);
	st.sound(HIT + 0.08, 'random/glass2', 0.7);
	st.sound(HIT + 0.2, 'random/glass3', 0.5);
	st.sound(2.58, 'damage/fallbig', 0.6);
	st.sound(2.6, 'item/mace/smash_ground2', 0.5);
	st.shake(HIT, 1.5, 0.7);
	st.shake(2.58, 0.8, 0.4);
	const b = st.build(LEN);
	// заряд ветра из руки под ноги и вихрь, который подбрасывает
	const feet = P.clone().add(v3(0, 0.12, -0.45));
	b.charges.push({t0: 0.84, t1: 0.98, from: chestAt(ak.a, 0.84).add(v3(0.3, 0.2, -0.3)), to: feet});
	b.gusts.push({t: 1.0, pos: feet.clone().setY(0.4), size: 3.4, seed: 91});
	const land = v3(-0.4, 2, -14.9);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(1.4, 0.45, -4.2), v3(1.1, 0.5, -4.6), v3(0, 5.5, -18), v3(0, 6.2, -18), 44)],
		[1.0, fixed(v3(10, 3.0, -10.5), v3(9.5, 3.6, -11.5), v3(0, 5, -14), v3(0, 6.5, -16), 46)],
		[HIT - 0.12, fixed(v3(3.8, 7.0, -13.2), v3(4.4, 7.2, -12.6), v3(-0.3, 7.4, -18.5), v3(-0.3, 6.8, -18), 42)],
		[3.0, fn((s) => cam(land.clone().add(v3(2.0, 0.6, 2.4)), chestAt(ak.a, s), 42))],
	]);
	return scene('logo-smash', LEN, b, {shots, mood: (t) => WAR(t, {logoBrk: t - HIT, logoFix: 0})});
})();

// ------------------------------------------------------------------ 11. BAIN закрывает ПК щитом (2:32–2:38)
const sShield = (() => {
	const st = new Stage();
	const LEN = 6.3;
	const bn = st.add('bain', v3(0, 3, -16.3), SOUTH);
	const rp = st.add('reaper', v3(0, 2, -14.2), NORTH);
	const BRK = 2.0;
	st.block(rp, bn, 0.5, {style: 'o'});
	st.block(rp, bn, 1.25, {style: 'o'});
	st.block(rp, bn, BRK, {style: 'o', slow: 0.4});
	bn.a.swaps = [{t: BRK + 0.02, left: null}];
	bn.key(BRK + 0.25, HURT, 'out').key(2.55, bn.guard);
	st.clash(rp, bn, 2.85, {style: 'h'});
	st.kill(rp, bn, 3.65, {style: 'o', slow: 0.45, fall: 'side'});
	st.burst(() => ({t: BRK, pos: shieldFace(bn.a, BRK), dir: v3(0, 0.5, 1).normalize(), kind: 'shieldbreak', power: 1.3, seed: 1101}));
	st.sound(BRK, 'random/break', 1);
	st.sound(BRK + 0.02, 'random/anvil_land', 0.4, 0.8);
	st.sound(BRK + 0.05, 'block/chain/break1', 0.6, 0.7);
	st.shake(BRK, 1.1, 0.5);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, pair(rp.a, bn.a, {from: [-2.2, 0.8, 0.5], to: [-2.0, 0.9, 0.4], lookK: 0.8, fov: 40})],
		[1.15, pair(rp.a, bn.a, {from: [0.4, -2.4, 0.1], to: [0.55, -2.2, 0.15], lookK: 0.7, fov: 38})],
		[2.6, pair(rp.a, bn.a, {from: [0.2, 3.0, -0.6], to: [0.0, 3.3, -0.5], fov: 40})],
		// экран ПК крупно: половина FunTime ползёт по логотипу HolyWorld
		[4.4, fixed(v3(0.3, 4.9, -16.0), v3(0.24, 4.87, -16.5), v3(0.216, 4.85, -19.02), v3(0.216, 4.85, -19.02), 10)],
	]);
	return scene('bain-shield', LEN, b, {shots, mood: (t) => WAR(t)});
})();

export const ACT2: SceneDef[] = [sCharge, sZako, sBloodu, sBain, sDrev, sVasabi, sPearl, sArrow, sZakoDies, sLogo, sShield];
