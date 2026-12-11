import React, {useMemo} from 'react';
import * as THREE from 'three';
import {SPEAR_THROW, SPEAR_WIND, FALL_BACK} from '../anim';
import {K, trs} from '../rig';
import {headAt, matsAt} from '../stage';
import {Stage, faceTo, v3, type Puppet} from '../film/kit';
import {NIGHT, cam, cuts, fixed, fn, goTo} from '../film/common';
import {lerp, scene, sm, type FxProps, type SceneDef} from '../film/scene';
import type {TownState} from './TownView';
import {horseAt, makeMount, type Mount} from './horse';
import {RIDE, SIT, STAND, dismount, mount, ride, talk} from './kit';
import {SPOTS, townGround} from './town';

// Начало фильма, часть 2: трое выходят из домов и скачут к бару, Нефор
// рассказывает про ПК (вставка: ПК один на поле), тост — и тут входит Кислота.
// Дедлонели метает кинжал ему в голову.

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

// ------------------------------------------------------------------ звуки
const hooves = (st: Stage, m: Mount, t0: number, t1: number, v = 0.5) => {
	let i = m.id.length;
	for (let t = t0; t < t1; ) {
		const g = horseAt(m, t).gallop;
		if (g > 0.45) {
			st.sound(t, `mob/horse/gallop${(i++ % 4) + 1}`, v * (0.6 + 0.4 * g));
			t += 0.36;
		} else if (g > 0.06) {
			st.sound(t, `mob/horse/soft${(i++ % 6) + 1}`, v * 0.7);
			t += 0.48;
		} else t += 0.1;
	}
};
const steps = (st: Stage, t0: number, t1: number, kind: 'snow' | 'wood', v = 0.35, per = 0.32) => {
	for (let t = t0, i = 0; t < t1; t += per, i++) st.sound(t, `step/${kind}${(i % (kind === 'wood' ? 6 : 4)) + 1}`, v);
};
const door = (st: Stage, t: number, v = 0.8) => st.sound(t, `block/wooden_door/open${(Math.round(t * 10) % 2) + 1}`, v);

// повернуться на месте (по пути)
const turn = (p: Puppet, t0: number, t1: number, f: number) => {
	const path = p.a.path ?? [{t: 0, p: p.a.pos.clone(), f: p.a.facing, e: 'lin' as const}];
	const last = path[path.length - 1];
	path.push({t: t0, p: last.p.clone(), f: last.f, e: 'lin'}, {t: t1, p: last.p.clone(), f, e: 'io'});
	p.a.path = path;
};
const casual = (st: Stage, id: string, pos: THREE.Vector3, f: number, pose = STAND) => {
	const p = st.add(id, pos, f, pose);
	p.guard = STAND;
	return p;
};

// ------------------------------------------------------------------ 1. Выходят из домов и садятся на коней (10.4 с)
// Двери домов: 1DEX1 и Зако — на север (z = 6), Дедлонели — на юг (z = -6).
const sLeave = (() => {
	const LEN = 10.4;
	const st = new Stage();
	// 1DEX1: белый конь у крыльца, мордой на восток
	const mMe = makeMount(
		'm_me',
		'white',
		[
			[0, v3(-25.2, 0, 3.4)],
			[2.95, v3(-25.2, 0, 3.4)],
			[3.6, v3(-23.8, 0, 3.3)],
			[4.4, v3(-20.6, 0, 1.6)],
			[5.1, v3(-17, 0, 0.9)],
			[7, v3(-5, 0, 0.8)],
		],
		townGround,
		undefined,
		E,
	);
	const me = casual(st, 'me_home', v3(-26.5, 0, 8.3), N);
	goTo(me, 0.55, 2.0, v3(-26.5, 0, 4.5), {walk: true});
	mount(me, mMe, 2.3, v3(-26.5, 0, 4.5));
	ride(me, mMe, 2.9, 4.0);
	// Зако: чёрный конь, мордой на запад
	const mZa = makeMount(
		'm_zako',
		'black',
		[
			[0, v3(24.2, 0, 3.4)],
			[6.35, v3(24.2, 0, 3.4)],
			[7.0, v3(22.8, 0, 3.3)],
			[7.8, v3(19.6, 0, 1.8)],
			[8.5, v3(16, 0, 0.9)],
			[10.4, v3(4, 0, 0.6)],
		],
		townGround,
		undefined,
		W,
	);
	const za = casual(st, 'zako_home', v3(23.5, 0, 8.3), N);
	za.hold(3.9);
	goTo(za, 3.95, 5.4, v3(23.5, 0, 4.5), {walk: true});
	mount(za, mZa, 5.7, v3(23.5, 0, 4.5));
	ride(za, mZa, 6.3, 7.4);
	// Дедлонели: так и вышел с курицей, рыжий конь мордой на восток
	const mDe = makeMount(
		'm_dead',
		'chestnut',
		[
			[0, v3(-26.4, 0, -3.4)],
			[9.45, v3(-26.4, 0, -3.4)],
			[10.1, v3(-25.0, 0, -3.3)],
			[10.8, v3(-22, 0, -1.8)],
			[12, v3(-17, 0, -1.0)],
		],
		townGround,
		undefined,
		E,
	);
	const de = casual(st, 'deadlonely_home', v3(-27.5, 0, -8.0), 0);
	de.a.swaps = [{t: 0, right: 'bread'}];
	de.hold(7.2);
	goTo(de, 7.25, 8.6, v3(-27.5, 0, -4.55), {walk: true});
	mount(de, mDe, 8.85, v3(-27.5, 0, -4.55));
	ride(de, mDe, 9.45, LEN);
	// звуки: двери, шаги по снегу, седло, конь срывается с места
	door(st, 0.3);
	steps(st, 1.2, 2.0, 'snow');
	st.sound(2.6, 'mob/horse/leather', 0.7);
	st.sound(3.0, 'mob/horse/angry1', 0.5);
	hooves(st, mMe, 2.9, 3.6, 0.55);
	door(st, 3.75);
	steps(st, 4.6, 5.4, 'snow');
	st.sound(6.0, 'mob/horse/leather', 0.7);
	st.sound(6.4, 'mob/horse/breathe1', 0.6);
	hooves(st, mZa, 6.3, 7.0, 0.55);
	door(st, 7.05);
	steps(st, 7.9, 8.6, 'snow');
	st.sound(8.0, 'random/eat2', 0.6);
	st.sound(9.15, 'mob/horse/leather', 0.7);
	hooves(st, mDe, 9.45, LEN, 0.55);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(-28.8, 2.3, -0.8), v3(-28.5, 2.2, -0.4), v3(-26.2, 1.4, 5.0), v3(-25.6, 1.5, 4.0), 46)],
		[3.6, fixed(v3(19.6, 2.3, -0.6), v3(19.9, 2.2, -0.2), v3(23.4, 1.5, 5.0), v3(23.0, 1.6, 4.0), 46)],
		[7.0, fixed(v3(-23.0, 2.3, 1.4), v3(-23.3, 2.2, 1.0), v3(-27.2, 1.5, -5.2), v3(-26.6, 1.6, -4.2), 46)],
	]);
	const town = (t: number): TownState => ({snow: 0.9, doors: {me: sm(0.3, 0.75, t), zako: sm(3.75, 4.2, t), dead: sm(7.05, 7.5, t)}});
	return scene('leave', LEN, b, {shots, mood: () => NIGHT, world: 'town', town, mounts: [mMe, mZa, mDe]});
})();

// ------------------------------------------------------------------ 2. Скачут к бару, Нефор ждёт на площади (10 с)
const sRideIn = (() => {
	const LEN = 10;
	const st = new Stage();
	const mMe = makeMount(
		'm_me',
		'white',
		[
			[-1, v3(-40.4, 0, 1.0)],
			[3.9, v3(-9, 0, 1.0)],
			[5.3, v3(-3.6, 0, 0.7)],
			[5.9, v3(-2.5, 0, 0.6)],
		],
		townGround,
		[5.85, 1.25],
	);
	const mDe = makeMount(
		'm_dead',
		'chestnut',
		[
			[-1, v3(-44, 0, -1.0)],
			[4.1, v3(-11, 0, -1.0)],
			[5.6, v3(-5.8, 0, -1.2)],
			[6.2, v3(-4.8, 0, -1.3)],
		],
		townGround,
	);
	const mZa = makeMount(
		'm_zako',
		'black',
		[
			[-1, v3(42, 0, 0.4)],
			[4.3, v3(11.5, 0, 0.4)],
			[5.7, v3(7.4, 0, 0.1)],
			[6.3, v3(6.6, 0, 0.0)],
		],
		townGround,
	);
	// всадники: 1DEX1 держится, пока конь на дыбах
	const me = casual(st, 'me_home', v3(-40, 0, 1), E, RIDE);
	ride(me, mMe, 0, 7.35, (t) => ({...RIDE, lean: RIDE.lean + 0.35 * sm(5.8, 6.1, t) * (1 - sm(6.9, 7.2, t))}));
	const de = casual(st, 'deadlonely_home', v3(-44, 0, -1), E, RIDE);
	ride(de, mDe, 0, 6.9);
	const za = casual(st, 'zako_home', v3(42, 0, 0.4), W, RIDE);
	ride(za, mZa, 0, 7.0);
	dismount(de, mDe, 6.9, townGround, 1, STAND);
	dismount(za, mZa, 7.0, townGround, -1, STAND);
	dismount(me, mMe, 7.35, townGround, 1, STAND);
	// Нефор на площади: смотрит на запад, машет, ведёт всех в бар
	const nef = casual(st, 'nefor_home', SPOTS.neforCall.clone(), 0.25);
	nef.key(1.0, {...STAND, hy: 0.9});
	nef.key(4.2, {...STAND, hy: 1.1});
	nef.key(5.0, {...STAND, hy: -0.8}, 'io');
	nef.key(5.9, {...STAND, hy: 0.6}, 'io');
	nef.key(6.2, {...STAND, hy: 0.6, aLf: 2.7, aLo: 0.35, eL: 0.35}, 'out');
	[6.45, 6.75, 7.05].forEach((t, i) => nef.key(t, {...STAND, hy: 0.6, aLf: 2.7, aLo: i % 2 ? 0.1 : 0.55, eL: 0.35}));
	nef.key(7.4, {...STAND, hy: 0.3});
	goTo(nef, 7.5, 8.3, v3(0.5, 0, -2.6), {walk: true});
	nef.key(8.45, {...STAND, aRf: 1.2, aRo: -0.1, eR: 0.3});
	nef.key(8.8, {...STAND, aRf: 0.9, aRo: 0.3, eR: 0.2}, 'io');
	goTo(nef, 8.9, 10.4, v3(0.3, 0, -6.2), {walk: true});
	goTo(de, 7.9, 9.6, v3(-1.4, 0, -2.5), {walk: true});
	goTo(za, 8.1, 9.7, v3(1.9, 0, -2.4), {walk: true});
	goTo(me, 8.45, 10.4, v3(-0.4, 0, -3.6), {walk: true});
	// звуки
	hooves(st, mMe, 0, 6.2, 0.5);
	hooves(st, mDe, 0.18, 6.6, 0.45);
	hooves(st, mZa, 0.1, 6.6, 0.45);
	st.sound(5.9, 'mob/horse/angry1', 0.9);
	st.sound(6.1, 'mob/horse/breathe2', 0.6);
	st.sound(7.0, 'mob/horse/land', 0.5);
	st.sound(7.45, 'step/snow2', 0.6);
	st.sound(7.55, 'step/snow3', 0.6);
	st.sound(7.9, 'step/snow1', 0.6);
	steps(st, 7.9, 9.8, 'snow', 0.3, 0.33);
	door(st, 8.45, 0.9);
	st.sound(8.5, 'block/wooden_door/open2', 0.7);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fn((s, k) => cam(v3(lerp(-11.2, -12.4, k), 0.95, 2.9), horseAt(mMe, s).pos.add(v3(0, 1.4, -1.0)), 38))],
		[3.0, fn((s, k) => cam(v3(lerp(9.6, 9.2, k), 0.85, -2.5), horseAt(mZa, s).pos.add(v3(0, 1.4, 0)), 40))],
		[5.2, fixed(v3(0.8, 3.2, 9.6), v3(0.6, 2.8, 8.4), v3(0, 1.4, -1.0), v3(-0.5, 1.5, -1.5), 50)],
		[7.6, fixed(v3(3.2, 2.4, 2.4), v3(2.8, 2.3, 1.9), v3(-0.2, 1.5, -3.8), v3(-0.3, 1.6, -4.3), 46)],
	]);
	const town = (t: number): TownState => ({snow: 0.9, doors: {bar_l: sm(8.4, 8.85, t), bar_r: sm(8.45, 8.9, t)}});
	return scene('ride-in', LEN, b, {shots, mood: () => NIGHT, world: 'town', town, mounts: [mMe, mDe, mZa]});
})();

// ------------------------------------------------------------------ бар: кто где сидит
// Нефор — лицом к двери, 1DEX1 — спиной к двери, Зако — справа, Дедлонели — слева
const S = SPOTS.barSeats;
const SEAT = {
	nef: {p: S.n.clone().add(v3(0, 0, -0.08)), f: 0},
	me: {p: S.s.clone().add(v3(0, 0, 0.08)), f: N},
	zako: {p: S.e.clone().add(v3(0.08, 0, 0)), f: W},
	dead: {p: S.w.clone().add(v3(-0.08, 0, 0)), f: E},
};
const SIT_TABLE = {...SIT, lean: 0.12, aRf: 0.8, aRo: 0.15, eR: 0.75, aLf: 0.8, aLo: 0.15, eL: 0.75, wpR: 1.0, wpL: 1.0};
const seatAll = (st: Stage) => ({
	nef: casual(st, 'nefor_home', SEAT.nef.p, SEAT.nef.f, SIT_TABLE),
	me: casual(st, 'me_home', SEAT.me.p, SEAT.me.f, SIT_TABLE),
	zako: casual(st, 'zako_home', SEAT.zako.p, SEAT.zako.f, SIT_TABLE),
	dead: casual(st, 'deadlonely_home', SEAT.dead.p, SEAT.dead.f, SIT_TABLE),
});
const BAR: TownState = {night: 0.3, snow: 0, mugs: 4};
// голова одного из сидящих (для камеры через плечо)
const head = (p: Puppet, s: number, dy = -0.12) => headAt(p.a, s).add(v3(0, dy, 0));

// ------------------------------------------------------------------ 3. Бар: «FunTime хочет забрать наш ПК» (9 с)
const sBarA = (() => {
	const LEN = 9;
	const st = new Stage();
	const {nef, me, zako, dead} = seatAll(st);
	// все смотрят на Нефора; он наклоняется и говорит вполголоса
	me.key(0.6, {...SIT_TABLE, hp: 0.05});
	zako.key(0.7, {...SIT_TABLE, hy: -0.5, hp: 0.05});
	dead.key(0.8, {...SIT_TABLE, hy: 0.5});
	nef.key(1.2, {...SIT_TABLE, lean: 0.28, hp: 0.08});
	talk(nef, 1.5, 5.5, 7);
	nef.key(6.0, {...SIT_TABLE, lean: 0.2, hy: -0.4});
	// Зако: «Чего?!» — откинулся, руки вверх
	zako.key(5.9, {...SIT_TABLE, hy: -0.5});
	zako.key(6.15, {...SIT, lean: -0.1, hy: -0.45, hp: -0.15, aRf: 1.3, aRo: 0.35, eR: 1.3, aLf: 1.3, aLo: 0.35, eL: 1.3}, 'out');
	talk(zako, 6.2, 8.0, 3, false);
	zako.key(8.6, {...SIT_TABLE, hy: -0.5});
	me.key(6.2, {...SIT_TABLE, hy: -0.6, hp: 0.05}, 'io');
	dead.key(6.3, {...SIT_TABLE, hy: 0.1});
	st.sound(0.1, 'fire/fire', 0.25);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(6.0, 3.3, -5.3), v3(5.5, 3.1, -5.7), v3(0.5, 1.3, -10.5), v3(0.5, 1.35, -10.6), 48)],
		[1.5, fn((s, k) => cam(v3(lerp(1.9, 1.8, k), 2.25, lerp(-7.4, -7.55, k)), head(nef, s, -0.15), 32))],
		[5.9, fn((s, k) => cam(v3(lerp(-2.9, -2.8, k), 2.3, lerp(-9.1, -9.2, k)), head(zako, s), 32))],
	]);
	return scene('bar-a', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: () => BAR});
})();

// ------------------------------------------------------------------ 4. Вставка: ПК один на пустом поле (7 с), голос Нефора за кадром
const sFlashPc = (() => {
	const LEN = 7;
	const st = new Stage();
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind1', 0.35);
	st.sound(0.4, 'ambient/cave/cave1', 0.4);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(26, 20, 22), v3(20, 15, 12), v3(0, 3, -18), v3(0, 3, -18), 46)],
		[3.4, fixed(v3(-2.5, 3.6, -5), v3(-1.2, 4.4, -11.5), v3(0, 3.8, -18), v3(0, 3.8, -18), 40)],
	]);
	return scene('flash-pc', LEN, b, {shots, mood: () => ({...NIGHT, snow: 0.7}), world: 'field', frozenT: 0});
})();

// ------------------------------------------------------------------ 5. Бар: «Значит, едем» — тост (6 с)
const CHEERS = {aRf: 1.6, aRo: -0.08, eR: 0.35, wpR: 0.25};
// глоток: кулак сбоку у губ, корпус кружки перед ртом, голова запрокинута
const DRINK = {aRf: 1.25, aRo: -0.25, eR: 1.25, wpR: 0.6, hp: -0.35};
const sBarB = (() => {
	const LEN = 6;
	const st = new Stage();
	const {nef, me, zako, dead} = seatAll(st);
	nef.key(0.3, {...SIT_TABLE, lean: 0.2});
	zako.key(0.3, {...SIT_TABLE, hy: -0.2});
	dead.key(0.3, {...SIT_TABLE, hy: 0.2});
	me.key(0.4, {...SIT_TABLE, lean: 0.22});
	talk(me, 0.5, 3.0, 9);
	// все берут кружки и чокаются
	const all = [nef, me, zako, dead];
	all.forEach((p, i) => {
		const d = i * 0.06;
		p.key(3.0 + d, {...SIT_TABLE, aRf: 0.85, eR: 0.5, wpR: 0.6});
		p.key(3.6 + d, {...SIT_TABLE, lean: 0.25, ...CHEERS}, 'out');
		p.key(3.95 + d, {...SIT_TABLE, lean: 0.25, ...CHEERS, aRf: 1.5});
		p.key(4.4 + d, {...SIT, ...DRINK}, 'io');
		p.key(5.3 + d, {...SIT, ...DRINK, hp: -0.45, aRf: 1.32});
		p.key(5.9 + d, {...SIT_TABLE, aRf: 0.85, eR: 0.5, wpR: 0.6}, 'io');
		p.a.swaps = [{t: 3.05 + d, right: 'mug'}];
	});
	st.sound(3.75, 'block/lantern/place1', 0.6, 1.3);
	st.sound(3.77, 'random/orb', 0.3, 1.8);
	st.sound(3.85, 'block/lantern/place2', 0.45, 1.4);
	st.sound(4.6, 'random/drink', 0.6);
	st.sound(4.95, 'random/drink', 0.5, 1.1);
	st.sound(5.85, 'random/burp', 0.5);
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fn((s, k) => cam(v3(lerp(-1.0, -1.1, k), 2.35, lerp(-14.0, -13.9, k)), head(me, s), 30))],
		[3.1, fixed(v3(4.6, 2.5, -8.6), v3(4.4, 2.45, -9.0), v3(0.5, 1.75, -10.5), v3(0.5, 1.8, -10.5), 44)],
	]);
	return scene('bar-b', LEN, b, {shots, mood: () => NIGHT, world: 'town', town: (t) => ({...BAR, mugs: t < 3.05 ? 4 : 0})});
})();

// ------------------------------------------------------------------ 6. Кислота: «Это мой ПК» — кинжал в голову (14 с)
const KIS_AT = v3(2.4, 0, -7.0);
const DEAD_AT = v3(-2.2, 0, -9.0);
const THROW = {t0: 8.08, t1: 8.4};

// Летящий кинжал: крутится через голову, входит остриём в лоб и остаётся
// в голове (дальше двигается вместе с ней — Кислота падает с кинжалом).
const makeDagger = (dead: Puppet, kis: Puppet) => {
	let base: {from: THREE.Vector3; tip: THREE.Vector3; dir: THREE.Vector3; axis: THREE.Vector3} | null = null;
	const setup = () => {
		if (base) return base;
		const from = new THREE.Vector3().applyMatrix4(matsAt(dead.a, THROW.t0).handR);
		const hd = headAt(kis.a, THROW.t1);
		const dir = hd.clone().sub(from).normalize();
		// остриё — в лоб: поверхность головы со стороны броска, чуть глубже
		const tip = hd
			.clone()
			.addScaledVector(dir, -0.29 + 0.12)
			.add(v3(0, 0.05, 0));
		const axis = dir
			.clone()
			.cross(new THREE.Vector3(0, 1, 0))
			.normalize();
		base = {from, tip, dir, axis};
		return base;
	};
	const uAt = (s: number) => Math.min(1, Math.max(0, (s - THROW.t0) / (THROW.t1 - THROW.t0)));
	// центр кинжала в полёте (len — длина в блоках)
	const center = (s: number, len: number) => {
		const g = setup();
		const u = uAt(s);
		const to = g.tip.clone().addScaledVector(g.dir, -len / 2);
		return g.from
			.clone()
			.lerp(to, u)
			.add(v3(0, 0.12 * 4 * u * (1 - u), 0));
	};
	// мировая матрица: c — от рукояти до центра (блоки), K — масштаб модели
	const flying = (s: number, len: number, c: number, K: number) => {
		const g = setup();
		const tipDir = g.dir.clone().applyAxisAngle(g.axis, -(1 - uAt(s)) * 2 * Math.PI * 2);
		const z = g.axis.clone();
		const x = tipDir.clone().cross(z).normalize();
		// к концу полёта кинжал поворачивается плашмя: в голове он виден клинком, а не ребром
		const roll = (Math.PI / 2) * sm(0.6, 1, uAt(s));
		const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, tipDir, z)).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), roll));
		const grip = center(s, len).addScaledVector(tipDir, -c);
		return new THREE.Matrix4().compose(grip, q, new THREE.Vector3(K, K, K));
	};
	let local: THREE.Matrix4 | null = null;
	const at = (s: number, len: number, c: number) => {
		if (s < THROW.t1) return flying(s, len, c, K);
		if (!local)
			local = matsAt(kis.a, THROW.t1)
				.head.clone()
				.invert()
				.multiply(flying(THROW.t1, len, c, K));
		return matsAt(kis.a, s).head.clone().multiply(local);
	};
	const Fx: React.FC<FxProps> = ({t, assets}) => {
		const mat = useMemo(() => new THREE.MeshLambertMaterial({vertexColors: true}), []);
		const model = assets.items.dagger;
		if (!model || t < THROW.t0) return null;
		const x = trs(at(t, model.len * K, (model.tip - model.len / 2) * K));
		return <mesh geometry={model.geo} material={mat} position={x.position} quaternion={x.quaternion} scale={x.scale} />;
	};
	return {Fx, dir: () => setup().dir, pos: (s: number) => center(s, 0.8)};
};

const sKislota = (() => {
	const LEN = 15.8;
	const st = new Stage();
	const {nef, me, zako, dead} = seatAll(st);
	const kis = casual(st, 'kislota', v3(0, 0, -1.6), N);
	// двери распахиваются, Кислота входит и встаёт у стола
	goTo(kis, 0.45, 1.9, v3(0.2, 0, -5.0), {walk: true});
	goTo(kis, 1.95, 3.0, KIS_AT, {walk: true, face: faceTo(KIS_AT, SPOTS.barTable)});
	kis.key(3.3, {...STAND, aRf: 0.55, aRo: -0.35, eR: 1.5});
	talk(kis, 3.4, 6.0, 5);
	kis.key(6.2, STAND);
	turn(kis, 6.4, 6.9, faceTo(KIS_AT, DEAD_AT));
	kis.key(7.4, {...STAND, lean: -0.06, aRf: 0.6, aRo: 0.2, eR: 0.9, aLf: 0.6, aLo: 0.2, eL: 0.9}, 'io');
	kis.hold(THROW.t1);
	kis.hit(THROW.t1);
	kis.key(THROW.t1 + 0.15, {...STAND, hp: -0.75, lean: -0.3, aRf: 0.9, aRo: 0.5, eR: 0.4, aLf: 0.9, aLo: 0.5, eL: 0.4}, 'out');
	kis.key(9.25, FALL_BACK, 'in');
	steps(st, 0.9, 3.0, 'wood', 0.45, 0.33);

	// все оборачиваются на дверь
	nef.key(0.45, {...SIT_TABLE, lean: -0.05, hp: -0.1});
	nef.key(1.4, {...SIT_TABLE, lean: 0.02, hy: 0.35});
	me.key(0.5, {...SIT_TABLE, lean: 0.02, twist: -0.55, hy: -1.0}, 'out');
	zako.key(0.55, {...SIT_TABLE, twist: 0.35, hy: 0.8}, 'out');
	dead.key(0.6, {...SIT_TABLE, hy: -0.7}, 'out');
	// после слов Кислоты Нефор и 1DEX1 переглядываются, Дедлонели молча встаёт
	nef.key(6.2, {...SIT_TABLE, hy: 0.2, hp: 0.1});
	nef.key(6.6, {...SIT_TABLE, hy: -0.7}, 'io');
	me.key(6.2, {...SIT_TABLE, twist: -0.2, hy: -0.2}, 'io');
	me.key(6.7, {...SIT_TABLE, twist: 0.35, hy: 0.9}, 'io');
	zako.key(6.4, {...SIT_TABLE, hy: 0.3}, 'io');
	dead.key(6.25, {...SIT_TABLE, hy: -0.7});
	dead.key(6.7, STAND, 'io');
	dead.a.path = [
		{t: 0, p: SEAT.dead.p.clone(), f: E, e: 'lin'},
		{t: 6.25, p: SEAT.dead.p.clone(), f: E, e: 'lin'},
		{t: 6.7, p: v3(-1.35, 0, -9.75), f: 1.0, e: 'io'},
		{t: 7.25, p: DEAD_AT.clone(), f: faceTo(DEAD_AT, KIS_AT), e: 'io'},
	];
	dead.key(6.95, {...STAND, lRf: 0.3, kR: 0.3, lLf: -0.2, kL: 0.2});
	dead.key(7.25, STAND);
	// достаёт кинжал из-за пояса, замах из-за плеча, бросок
	dead.key(7.45, {...STAND, twist: -0.15, aRf: -0.35, aRo: 0.35, eR: 0.5}, 'io');
	dead.key(7.9, SPEAR_WIND, 'io');
	dead.key(8.14, SPEAR_THROW, 'out');
	dead.key(8.7, SPEAR_THROW);
	dead.key(9.4, STAND, 'io');
	dead.a.swaps = [
		{t: 7.5, right: 'dagger'},
		{t: THROW.t0, right: null},
	];
	st.slow(7.95, 2.2, 0.18);
	st.sound(7.5, 'item/armor/equip_generic1', 0.6);
	st.sound(THROW.t0, 'item/trident/throw1', 0.9, 1.5);
	st.sound(THROW.t1, 'item/trident/pierce1', 1.0);
	st.sound(THROW.t1 + 0.02, 'damage/hit2', 0.8);
	st.shake(THROW.t1, 0.35);
	st.sound(9.25, 'damage/fallbig', 0.7);
	st.sound(9.27, 'step/wood3', 0.8);
	// все в шоке; Дедлонели смотрит на тело сверху вниз: «Кислота, хуй тебе»
	nef.key(THROW.t1 + 0.1, {...SIT_TABLE, lean: -0.15, hy: 0.2});
	me.key(THROW.t1 + 0.12, {...SIT_TABLE, lean: -0.05, twist: -0.5, hy: -0.9}, 'out');
	zako.key(THROW.t1 + 0.1, {...SIT_TABLE, twist: 0.35, hy: 0.8});
	zako.key(9.5, {...SIT, twist: 0.3, hy: 0.7, aRf: 2.4, aRo: 0.45, eR: 1.6, aLf: 2.4, aLo: 0.45, eL: 1.6}, 'io');
	zako.hold(12.0);
	zako.key(12.6, {...SIT_TABLE, twist: 0.2, hy: -0.2}, 'io');
	dead.key(9.9, {...STAND, hp: 0.4});
	talk(dead, 10.4, 12.4, 2, false);
	turn(dead, 12.6, 13.0, 0.4);
	dead.key(13.2, STAND);
	nef.key(10.0, {...SIT_TABLE, lean: -0.05, hy: -0.3});
	nef.key(12.6, {...SIT_TABLE, lean: 0.05, hy: -0.3, hp: 0.25}, 'io');
	nef.key(12.9, {...SIT_TABLE, lean: 0.05, hy: -0.3, hp: -0.05}, 'io');
	nef.key(13.2, {...SIT_TABLE, lean: 0.05, hy: -0.3, hp: 0.2}, 'io');
	me.key(10.0, {...SIT_TABLE, twist: 0.3, hy: 0.8});
	const b = st.build(LEN);
	const dagger = makeDagger(dead, kis);
	// камера сбоку от полёта кинжала, после попадания — смотрит на Кислоту
	const chaseDagger = (s: number) => {
		const d = dagger.dir();
		const n = new THREE.Vector3(-d.z, 0, d.x).normalize();
		if (n.z < 0) n.negate();
		const p = dagger.pos(Math.min(s, THROW.t1));
		const c = p
			.clone()
			.addScaledVector(n, 1.6)
			.addScaledVector(d, -0.6)
			.add(v3(0, 0.25, 0));
		const look = s < THROW.t1 ? p.clone().addScaledVector(d, 0.5) : headAt(kis.a, s).lerp(p, Math.max(0, 1 - (s - THROW.t1) / 0.3));
		return cam(c, look, 44);
	};
	const shots = cuts(b, LEN, [
		[0, fixed(v3(-0.6, 2.75, -14.9), v3(-0.4, 2.65, -14.6), v3(0.8, 1.5, -6.0), v3(1.2, 1.5, -6.5), 46)],
		[3.2, fn((s, k) => cam(v3(lerp(1.45, 1.55, k), 2.0, lerp(-9.15, -9.3, k)), head(kis, s), 40))],
		[6.2, fixed(v3(0.6, 1.85, -6.3), v3(0.4, 1.85, -6.5), v3(-2.0, 1.6, -9.6), v3(-2.1, 1.7, -9.2), 40)],
		[7.9, fn((s) => chaseDagger(s))],
		[9.7, fixed(v3(-3.8, 2.65, -8.9), v3(-3.85, 2.7, -9.0), v3(3.6, 0.4, -6.4), v3(3.6, 0.35, -6.4), 40)],
		[10.9, fn((s, k) => cam(v3(lerp(3.0, 2.9, k), 0.8, lerp(-6.6, -6.7, k)), head(dead, s, -0.1), 36))],
	]);
	const town = (t: number): TownState => ({...BAR, doors: {bar_l: sm(0.35, 0.6, t), bar_r: sm(0.35, 0.62, t)}});
	return scene('kislota', LEN, b, {shots, mood: () => NIGHT, world: 'town', town, fx: dagger.Fx});
})();

export const INTRO_B: SceneDef[] = [sLeave, sRideIn, sBarA, sFlashPc, sBarB, sKislota];
