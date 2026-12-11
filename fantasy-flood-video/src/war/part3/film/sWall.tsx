import * as THREE from 'three';
import {mulberry32} from '../../../lib/rng';
import {HURT, LOOK_UP, SPEAR_THROW, SPEAR_WIND} from '../../anim';
import {cam, chase, cuts, fixed, fn} from '../../film/common';
import type {Flight} from '../../film/fx';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene} from '../../film/scene';
import {DAY} from '../../part2/common';
import type {FighterDef} from '../../roster';
import {chestAt, type Actor} from '../../stage';
import {calmActor, calmPair} from '../calm';
import {RIFT3} from '../extras3';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {ANCHOR_AT, HILL_TOP, PC3, SLOPE_DIR, inPond, slopeAt} from '../world3';
import {CALM3, FTS, HWS, ME3, NORTH, handAt, onGround, run3} from './common3';

// 8. Стена (4:40–5:40). HolyWorld держит оборону.
//  • Стена щитов поперёк деревянной тропы у северного края площади: FunTime
//    бегут от ворот, бьются в щиты, второй ряд колет из-за щитов.
//  • Трезубцы с южного берега замёрзшего пруда: лёд трескается, воины FunTime
//    проваливаются под воду.
//  • Дуэли у большой ёлки и между заснеженными домиками; HolyWorld валит многих,
//    но FunTime вдвое больше.
//  • 1DEX1 стоит у ПК и ни с кем не дерётся. Воин FunTime пробегает мимо него,
//    как мимо своего; это видит молодой воин HolyWorld.
//  • Дважды мелькает холм: якорь светится одним делением, рядом охрана.

const LEN = 44;
const WALL_Z = -29.5;
const ME_AT = v3(2.2, 0, -2.6);
const ME_FACE = faceTo(ME_AT, slopeAt(0));
const dirOf = (a: number) => v3(Math.sin(a), 0, Math.cos(a));
const wrap = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));

const ICE: [number, number, number, number, number][] = [
	// откуда (x, z), когда вышел на лёд, где проваливается (x, z)
	[-15.6, -47.2, 10.0, -15.0, -38.2],
	[-12.8, -47.6, 10.3, -12.5, -37.6],
	[-10.0, -47.0, 10.2, -10.0, -37.9],
	[-14.2, -48.0, 11.0, -13.8, -41.5],
	[-8.4, -46.6, 10.4, -8.6, -39.5],
];
const SINK_T = [12.9, 14.9, 13.7, 15.6, 14.5];
// проломы во льду после этой сцены (для следующих сцен)
export const pondHoles = (): [number, number, number, number][] => ICE.map(([, , , x, z]) => [x, z, -10, 1.25]);

export const sWall = (() => {
	const st = new LiveStage();
	st.solid = solid3(false);
	const rnd = mulberry32(808);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 0;
	const ft = () => FTS[j++ % FTS.length];
	const busy: THREE.Vector3[] = [];

	// ================= 1DEX1 у ПК — первым: на него смотрят
	const me = st.add(ME3, ME_AT.clone(), ME_FACE, CALM3);
	me.a.blood = [{t: 0, level: 0.4}];
	st.watch(me, 0, v3(0, 1.4, -14));

	// ================= стена щитов на тропе
	const wall: Puppet[] = [];
	for (let i = 0; i < 7; i++) {
		const d: FighterDef = {...hw(), left: 'shield'};
		const p = st.add(d, v3(-3 + i, 0, WALL_Z), NORTH);
		st.watch(p, 0, v3(-3 + i, 1.5, -45));
		wall.push(p);
	}
	const row2: Puppet[] = [];
	for (let i = 0; i < 5; i++) {
		const p = st.add(hw(), v3(-2.5 + i * 1.25, 0, WALL_Z + 1.25), NORTH);
		st.watch(p, 0, v3(-2.5 + i * 1.25, 1.5, -45));
		row2.push(p);
	}
	busy.push(v3(0, 0, -31));
	// бегут от ворот и бьются в щиты
	const charge: Puppet[] = [];
	const arrive: number[] = [];
	for (let i = 0; i < 7; i++) {
		const from = v3(-3 + i + (rnd() - 0.5) * 1.5, 0, -45 - rnd() * 3);
		const p = st.add(ft(), from, 0);
		const ta = 2.9 + (i % 3) * 0.14;
		run3(p, 0.2 + rnd() * 0.25, [[ta, v3(-3 + i, 0, WALL_Z - 1.35)]], {per: 0.18});
		st.watch(p, 0, wall[i]);
		charge.push(p);
		arrive.push(ta);
	}
	charge.forEach((f, i) => st.block(f, wall[i], arrive[i] + 0.55, {style: i % 2 ? 'o' : 'h'}));
	st.slow(3.3, 1.8, 0.3);
	st.sound(3.4, 'random/anvil_land', 0.4, 0.7);
	// второй ряд колет из-за щитов
	const STABS: [number, number, number][] = [
		[0, 0, 4.7],
		[2, 1, 5.5],
		[4, 2, 6.3],
		[6, 4, 7.1],
	];
	for (const [fi, ri, t] of STABS) {
		const r = row2[ri];
		st.watch(r, t - 0.8, charge[fi]);
		st.kill(r, charge[fi], t, {style: 'thrust', fall: 'back'});
		st.bleed(charge[fi], t, 0.5);
	}
	// остальные давят: щиты держат
	for (const i of [1, 3, 5]) {
		st.block(charge[i], wall[i], arrive[i] + 1.7, {style: 'o'});
		st.brawl(wall[i], charge[i], arrive[i] + 2.4, LEN, 810 + i, i === 3 ? {loser: 'b', how: 'fwd'} : undefined, {quiet: true});
	}
	// подкрепление FunTime от ворот: давят на стену
	for (let i = 0; i < 8; i++) {
		const from = v3(-3 + (i % 4) * 2 + (rnd() - 0.5), 0, -47 - Math.floor(i / 4) * 2);
		const p = st.add(ft(), from, 0);
		const to = v3(from.x * 0.9, 0, -33.2 - Math.floor(i / 4) * 1.4 - rnd() * 0.6);
		run3(p, 5.4 + i * 0.25, [[8.0 + i * 0.3, to]], {per: 0.22});
		st.watch(p, 0, wall[3]);
	}

	// ================= пруд: трезубцы с южного берега
	const throwers = [v3(-15.5, 0, -33.4), v3(-11.5, 0, -32.8), v3(-7.6, 0, -33.2)].map((pos) => {
		const p = st.add({...hw(), right: 'trident', left: undefined}, pos, NORTH);
		st.watch(p, 0, v3(pos.x, 0.8, -44));
		return p;
	});
	type Walker = {p: Puppet; end: THREE.Vector3; t: number};
	const sinkAt = new Map<Actor, number>();
	const holes: [number, number, number, number][] = [];
	const walkers: Walker[] = ICE.map(([x0, z0, t0, x1, z1], i) => {
		const end = v3(x1, 0, z1);
		if (!inPond(x1, z1)) throw new Error('sWall: точка провала не на льду');
		const p = st.add(ft(), v3(x0, 0, z0), 0);
		run3(p, t0, [[SINK_T[i], end]], {per: 0.24, end: HURT});
		st.watch(p, 0, throwers[1]);
		const t = SINK_T[i];
		// проваливается: по пояс, руки вверх — и под воду
		p.hold(t + 0.25)
			.key(t + 0.45, {...HURT, y: -0.6}, 'in')
			.key(t + 0.9, {...LOOK_UP, y: -1.35})
			.key(t + 1.5, {...LOOK_UP, y: -2.4}, 'in');
		sinkAt.set(p.a, t + 1.55);
		holes.push([x1, z1, t + 0.28, 1.25]);
		st.sound(t + 0.25, `random/glass${(i % 3) + 1}`, 0.7, 0.8);
		st.sound(t + 0.32, i % 2 ? 'liquid/splash' : 'random/splash', 0.8);
		st.sound(t + 0.9, 'liquid/splash2', 0.4);
		return {p, end, t};
	});
	// броски: кто в кого (индексы walkers), с возвратом («Верность»)
	const THROWS: [number, number][] = [
		[0, 0],
		[1, 2],
		[2, 4],
	];
	const spears: {h: Puppet; w: Walker; t0: number; back: number}[] = [];
	for (const [hi, wi] of THROWS) {
		const h = throwers[hi];
		const w = walkers[wi];
		const t0 = w.t - 0.35;
		st.watch(h, t0 - 1.4, w.p);
		h.hold(t0 - 0.55)
			.key(t0 - 0.12, SPEAR_WIND, 'io')
			.key(t0 + 0.04, SPEAR_THROW, 'out')
			.key(t0 + 0.6, h.guard, 'io');
		const back = w.t + 1.5;
		h.a.swaps = [
			{t: t0 + 0.04, right: null},
			{t: back, right: 'trident'},
		];
		w.p.hit(w.t);
		st.bleed(w.p, w.t, 0.4);
		st.sound(t0 + 0.04, `item/trident/throw${(hi % 2) + 1}`, 0.9);
		st.sound(w.t, `item/trident/pierce${hi + 1}`, 0.9);
		st.sound(w.t + 0.9, `item/trident/return${hi + 1}`, 0.6);
		spears.push({h, w, t0: t0 + 0.04, back});
	}
	st.sound(11.6, 'random/glass1', 0.35, 0.6);
	st.sound(12.4, 'random/glass3', 0.3, 0.55);
	// остальные останавливаются у северного берега
	for (let i = 0; i < 3; i++) {
		const from = v3(-16 + i * 3.5, 0, -49.5);
		const p = st.add(ft(), from, 0);
		st.watch(p, 0, throwers[i]);
		run3(p, 10.8 + i * 0.3, [[12.6 + i * 0.3, v3(from.x, 0, -46.8)]], {per: 0.24});
		st.watch(p, 15.0, v3(-12, 0, -38));
	}

	// ================= дуэли у ёлки и между домиками
	const p1 = st.duo(hw(), ft(), v3(20.5, 0, -29.5), 0.6);
	const p2 = st.duo(ft(), hw(), v3(26.2, 0, -36.6), 2.2);
	const p3 = st.duo(hw(), ft(), v3(33.5, 0, -13.8), Math.PI / 2);
	const p4 = st.duo(ft(), hw(), v3(-20.2, 0, -29.8), 1.0);
	busy.push(v3(20.5, 0, -29.5), v3(26.2, 0, -36.6), v3(33.5, 0, -13.8), v3(-20.2, 0, -29.8));
	st.brawl(p1[0], p1[1], 0, 25.6, 821, {loser: 'b', how: 'back', slow: 1.2});
	st.brawl(p2[0], p2[1], 0, 27.4, 822, {loser: 'b', how: 'side'});
	st.brawl(p3[0], p3[1], 0, 28.2, 823, undefined, {quiet: true});
	st.disarm(p3[0], p3[1], 28.5);
	st.kill(p3[0], p3[1], 29.5, {fall: 'fwd', crit: true});
	st.brawl(p4[0], p4[1], 0, 31.0, 824, {loser: 'b', how: 'knees'}, {quiet: true});
	// победителю у ёлки — ещё двое
	const p1w = p1[0];
	const more = [v3(16.5, 0, -37.5), v3(13.8, 0, -33.2)].map((from, i) => {
		const p = st.add(ft(), from, faceTo(from, p1w.a.pos));
		run3(p, 25.9 + i * 0.25, [[27.1 + i * 0.3, p1w.a.pos.clone().lerp(from, 0.62)]], {per: 0.2});
		st.watch(p, 0, p1w);
		return p;
	});
	st.face(p1w, 26.6, more[0]);
	st.clash(more[0], p1w, 28.0, {style: 'h'});
	st.brawl(p1w, more[0], 28.7, LEN, 825, undefined, {quiet: true});

	// ================= кольцо у ПК: наши лицом наружу, FunTime напирают
	const RUN_IN = faceTo(PC3, v3(-6, 0, -10));
	const RUN_OUT = faceTo(PC3, v3(9, 0, 1.8));
	const ring: (readonly [Puppet, Puppet])[] = [];
	for (let i = 0; i < 9; i++) {
		const a = (i / 9) * Math.PI * 2 + 0.25;
		if (Math.abs(wrap(a - RUN_IN)) < 0.4 || Math.abs(wrap(a - RUN_OUT)) < 0.4 || Math.abs(wrap(a - ME_FACE)) < 0.3) continue;
		const pr = st.duo(hw(), ft(), PC3.clone().addScaledVector(dirOf(a), 6.6), a);
		ring.push(pr);
	}
	ring.forEach(([a, b], i) => st.brawl(a, b, 0, LEN, 830 + i * 3, i % 3 === 1 ? {loser: 'b', how: 'back'} : undefined, {quiet: i % 2 === 1}));

	// ================= молодой воин HolyWorld и бегущий мимо 1DEX1 FunTime
	const Y_AT = v3(-3.4, 0, 2.4);
	const young = st.add(hw(), Y_AT.clone(), faceTo(Y_AT, ME_AT));
	st.watch(young, 0, v3(-12, 1.4, 6));
	st.track(young, 0, v3(-12, 0, 6));
	const runner = st.add(ft(), v3(-6.5, 0, -10.5), faceTo(v3(-6.5, 0, -10.5), ME_AT));
	st.watch(runner, 0, v3(9, 1.5, 2));
	run3(
		runner,
		31.6,
		[
			[33.0, v3(0.6, 0, -5.4)],
			[33.8, v3(4.4, 0, -3.8)],
			[35.2, v3(9.4, 0, 1.6)],
			[36.2, v3(14, 0, 5.5)],
		],
		{per: 0.19},
	);
	st.glance(runner, 33.15, me, 0.65);
	st.glance(me, 33.2, runner, 0.9);
	for (let t = 31.7, i = 0; t < 36.2; t += 0.19, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.25);
	// молодой: оборачивается на шум, видит — и не верит
	st.face(young, 32.9, runner);
	st.watch(young, 34.3, me);
	st.track(young, 34.3, me);
	young.hold(34.6).key(35.1, {...CALM3, hp: 0.05}, 'io');
	// 1DEX1 переводит взгляд на холм
	st.watch(me, 36.6, ANCHOR_AT);

	// ================= бой по всей площади: FunTime вдвое больше
	const taken = [...busy, ME_AT, PC3];
	const spot = (rMin: number) => {
		for (let n = 0; n < 80; n++) {
			const q = v3(Math.round(-25 + rnd() * 50), 0, Math.round(-23 + rnd() * 46));
			if (q.length() < rMin) continue;
			if (Math.abs(q.x - RIFT3.x) < 5 && Math.abs(q.z - RIFT3.z) < 4) continue;
			if (taken.some((o) => o.distanceTo(q) < 4.5)) continue;
			taken.push(q);
			return q;
		}
		return null;
	};
	for (let i = 0; i < 11; i++) {
		const c = spot(10.5);
		if (!c) break;
		const ang = rnd() * Math.PI * 2;
		const [a, b] = st.duo(hw(), ft(), c, ang);
		const end = i % 4 === 0 ? {loser: 'b' as const, how: 'side' as const} : i % 4 === 2 ? {loser: 'a' as const, how: 'fwd' as const} : undefined;
		st.brawl(a, b, 0, 12 + rnd() * 28, 850 + i * 5, end, {quiet: true});
		// второй FunTime ждёт рядом
		if (i % 2 === 0) {
			// за спиной своего, не вплотную к схватке
			const q = c
				.clone()
				.addScaledVector(dirOf(ang), 3.0 + rnd() * 0.6)
				.addScaledVector(dirOf(ang + Math.PI / 2), (rnd() - 0.5) * 2);
			const p = st.add(ft(), q, faceTo(q, a.a.pos));
			st.watch(p, 0, a);
		}
	}
	// павшие после залпов и первой сшибки
	for (let i = 0; i < 12; i++) {
		const c = spot(8);
		if (!c) break;
		st.corpse(i % 4 === 3 ? hw() : ft(), c, rnd() * Math.PI * 2, i % 3 === 0 ? 'back' : i % 3 === 1 ? 'side' : 'fwd');
	}

	// ================= холм: охрана у якоря
	for (const [dx, dz] of [
		[1.8, 1.4],
		[-1.6, 1.9],
	]) {
		const g = st.add(
			ft(),
			onGround(
				HILL_TOP.clone()
					.add(v3(dx, 0, dz))
					.addScaledVector(SLOPE_DIR, -3),
			),
			faceTo(HILL_TOP, slopeAt(0)),
		);
		st.watch(g, 0, PC3.clone().setY(1));
	}

	// ================= звук битвы
	st.sound(0.05, 'ambient/nether/soulsand_valley/wind2', 0.3);
	for (let t = 0.3, i = 0; t < LEN; t += 0.7 + (i % 3) * 0.3, i++) st.sound(t, `item/armor/equip_netherite${(i % 4) + 1}`, 0.07);
	for (let t = 0.2, i = 0; t < 3; t += 0.18, i++) st.sound(t, `step/wood${(i % 6) + 1}`, 0.3);

	const b = st.build(LEN + 4);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	// трезубцы: туда и назад
	const flights: Flight[] = [];
	for (const s of spears) {
		const to = chestAt(s.w.p.a, s.w.t);
		flights.push({kind: 'trident', item: 'trident', t0: s.t0, t1: s.w.t, from: handAt(s.h.a, s.t0, 'R'), to, arc: 0.25});
		flights.push({kind: 'trident', item: 'trident', t0: s.w.t + 0.9, t1: s.back, from: to.clone().setY(0.4), to: handAt(s.h.a, s.back, 'R'), arc: 1.0, glow: '#7fe6ff'});
	}
	const crack = (t: number) => Math.max(0, Math.min(1, (t - 11.4) / 3.8));

	const w0 = walkers[0].end;
	const w1 = walkers[1].end;
	const yh = v3(0, 1.55, 0);
	const yc = Y_AT.clone().lerp(ME_AT, 0.32);
	const yn = v3(-(ME_AT.z - Y_AT.z), 0, ME_AT.x - Y_AT.x).normalize();
	const shots = cuts(b, LENF, [
		// из-за стены щитов: от ворот бегут FunTime
		[0, fixed(v3(2.6, 3.0, -23.5), v3(2.2, 3.1, -24.2), v3(0, 0.8, -42), v3(0, 0.8, -38), 44)],
		// сбоку, низко: удар в щиты (слоу-мо)
		[2.4, fixed(v3(7.6, 0.9, -30.8), v3(7.1, 0.9, -30.3), v3(0, 1.2, -30.4), v3(0, 1.2, -30.2), 40)], // не в сугробе (6..9, -35..-32)
		// из-за плеча щитоносца
		[4.1, calmPair(wall[3].a, charge[3].a, {from: [-2.2, 0.62, 1.3], to: [-2.0, 0.62, 1.2], fov: 40, lookK: 0.7})],
		// спереди: второй ряд колет из-за щитов
		[5.7, fixed(v3(-3.6, 1.4, -35.2), v3(-3.1, 1.5, -34.7), v3(0, 1.2, -29.6), v3(0, 1.2, -29.4), 42)],
		// сверху: стена держит тропу, от ворот идут ещё
		[7.5, fixed(v3(10, 8, -25.5), v3(9, 9, -26.5), v3(0, 0.5, -34), v3(0, 0.5, -36), 48)],
		// холм: якорь светится, охрана
		[9.0, fixed(v3(30, 3.0, -22), v3(30.6, 3.0, -22.4), ANCHOR_AT.clone().add(v3(0, 0.6, 0)), ANCHOR_AT.clone().add(v3(0, 0.5, 0)), 11)],
		// пруд: FunTime идут по льду
		[10.2, fixed(v3(-14.8, 5.5, -25.7), v3(-14.2, 5.8, -26.3), v3(-12, 0.5, -41), v3(-12, 0.5, -42), 46)], // не в кроне большой ёлки
		// из-за плеча: замах трезубцем
		[11.9, calmPair(throwers[0].a, walkers[0].p.a, {from: [-2.6, 0.7, 0.5], to: [-2.4, 0.6, 0.45], fov: 42, lookK: 0.75})],
		// за трезубцем
		[12.6, chase(flights[0], 2.4, 0.4, 0.5, 52)],
		// у самого льда: пролом, уходит под воду
		[12.95, fixed(w0.clone().add(v3(2.6, 0.35, 2.4)), w0.clone().add(v3(2.4, 0.3, 2.2)), w0.clone().add(v3(0, 0.5, 0)), w0.clone().add(v3(0, 0.1, 0)), 40)],
		// с востока: второй и третий трезубцы
		[13.6, fixed(v3(-1.5, 2.2, -37), v3(-2.0, 2.4, -37.5), v3(-12, 0.8, -38.5), v3(-12, 0.6, -39), 44)],
		// лёд трескается под ногами
		[14.6, fixed(w1.clone().add(v3(-2.6, 0.3, 3.0)), w1.clone().add(v3(-2.3, 0.28, 2.7)), w1.clone().add(v3(0, 0.7, 0)), w1.clone().add(v3(0, 0.2, 0)), 40)],
		// с северного берега: трезубцы возвращаются в руки
		[15.8, fixed(v3(-12, 4.4, -51), v3(-12.5, 4.6, -51.5), v3(-12, 0.8, -36), v3(-12, 0.9, -35), 44)], // поверх стены, а не сквозь неё
		// над площадью: бой везде
		[17.5, fn((_s, kk) => cam(v3(-22 + 7 * kk, 6, 15), v3(0, 1, -5), 50))],
		// ёлка: дуэли
		[21.0, fixed(v3(16.8, 1.5, -24.6), v3(17.4, 1.55, -25.2), v3(22.5, 1.1, -32.5), v3(22.8, 1.0, -33), 46)],
		[23.2, calmPair(p1[0].a, p1[1].a, {from: [0.4, 2.8, 0.3], to: [0.6, 2.6, 0.25], fov: 40})],
		// победитель — и на него бегут ещё двое
		[25.2, calmActor(p1w.a, [2.2, 0.9, 0.15], [2.0, 0.8, 0.1], 46)],
		// второй дуэль у ёлки: наш падает
		[26.6, calmPair(p2[0].a, p2[1].a, {from: [-2.8, 0.9, 0.5], to: [-2.6, 0.8, 0.45], fov: 40, lookK: 0.6})],
		// между домиками: выбил оружие и добил
		[28.0, fixed(v3(30.0, 1.6, -11.6), v3(30.3, 1.5, -11.7), v3(33.5, 1.1, -13.8), v3(33.5, 1.0, -13.8), 46)],
		// у маленькой ёлки
		[30.0, fixed(v3(-14, 2, -24), v3(-14.6, 2.1, -24.6), v3(-20, 1, -30), v3(-20, 0.8, -30.4), 42)],
		// у ПК: 1DEX1 стоит, вокруг бой
		[31.2, fixed(v3(-6, 2.6, 6.5), v3(-5.4, 2.5, 6.0), ME_AT.clone().setY(1.3), ME_AT.clone().setY(1.2), 42)],
		// FunTime пробегает мимо него, как мимо своего
		[32.7, fixed(v3(6.6, 1.5, -7.6), v3(6.9, 1.5, -6.9), v3(1.2, 1.3, -4.2), v3(3.6, 1.3, -2.8), 40)],
		// молодой воин видит это
		[34.1, fixed(yc.clone().addScaledVector(yn, 0.5).setY(1.6), yc.clone().addScaledVector(yn, 0.4).setY(1.6), Y_AT.clone().add(yh), Y_AT.clone().add(yh), 36)],
		// из-за его плеча: 1DEX1
		[35.5, calmPair(young.a, me.a, {from: [-2.6, 0.6, 0.45], to: [-2.3, 0.55, 0.4], fov: 36, lookK: 0.85})],
		// 1DEX1 смотрит на холм
		[37.0, calmActor(me.a, [1.3, 0.3, 0.05], [1.15, 0.25, 0.0], 34)],
		// якорь: одно деление
		[38.4, fixed(ANCHOR_AT.clone().add(v3(-6, 2.5, 6.5)), ANCHOR_AT.clone().add(v3(-5.4, 2.3, 5.9)), ANCHOR_AT.clone(), ANCHOR_AT.clone(), 36)],
		// кран над спавном
		[40.0, fn((_s, kk) => cam(v3(-26 + 10 * kk, 18 + 3 * kk, 24), v3(0, 0, -8), 54))],
	]);
	const spawn3 = (t: number) => ({pc: 1, rift: 1, dark: 0.45, red: 0.4, snow: 0.4, anchor: 1, crack: crack(t), holes});
	return scene('p3-wall', LENF, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3, flights, hide: (_id, t, a) => t > (sinkAt.get(a) ?? 1e9)});
})();
