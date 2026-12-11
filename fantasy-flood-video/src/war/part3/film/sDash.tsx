import React from 'react';
import * as THREE from 'three';
import {BOW_AIM, BOW_DOWN, SLASH_H, WIND_H} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import type {Flight} from '../../film/fx';
import type {PovPlan} from '../../film/pov';
import {scene, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {chestAt, headAt, placeAt, type Actor} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {ANCHOR_AT, HILL_TOP, SLOPE_DIR, slopeAt} from '../world3';
import {MEMORY, excerpt} from './p3kit';
import {TAKE, sAnchor} from './sAnchor';
import {BL3, CALM3, FTS, Glowstone, HWS, KIS3, ME3, follow3, handAt, inWin, onGround, pov, povFilterIn, povOverlay, run3, type PovWin} from './common3';

// 12. Рывок (7:30–8:15). У ПК кольцо из пятнадцати защитников, вокруг — FunTime.
// 1DEX1 смотрит на холм, на тёмный якорь, разжимает кулак: в нём светокамень.
// Переглядывается с Bloodu — тот кивает и поднимает лук SMYRF. 1DEX1 бежит
// сквозь армию вверх по склону (слоу-мо, местами — его глазами): стрелы Bloodu
// свистят у самого уха и валят тех, кто встаёт на пути; двое наших клином
// врубаются в толпу; 1DEX1 пропускает удары — красные вспышки, искры по броне,
// трескается наплечник. Кислота понимает, куда он бежит, и бросается следом,
// за вожаком разворачивается вся армия. ПК на миг спасён.

const LEN = 25.5;
const T0 = 9.4; // старт рывка
const PC = v3(0, 0, 0);
const ME0 = v3(2.0, 0, -2.2);
const BL0 = v3(3.6, 0, 1.4); // где Bloodu остался в конце «Последнего заряда»
const FOOT = slopeAt(0);
const HEAD = faceTo(ME0, FOOT); // куда бежит (на северо-восток)
const dirOf = (a: number) => v3(Math.sin(a), 0, Math.cos(a));
const wrap = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));

// путь 1DEX1: [время сцены, точка]
const WPS: [number, THREE.Vector3][] = [
	[T0 + 1.6, ME0.clone().addScaledVector(dirOf(HEAD), 10)],
	[T0 + 4.2, v3(24, 0, -20)],
	[T0 + 7.6, FOOT],
	[T0 + 10.1, slopeAt(0.4)],
	[T0 + 12.7, slopeAt(0.8)],
];
// после run3 — настоящий путь (на крутом склоне он прыгает с блока на блок и идёт медленнее плана)
let meReal: Actor | null = null;
const meAt = (t: number) => {
	if (meReal?.path) return onGround(placeAt(meReal, t).pos.clone());
	let p = ME0.clone();
	let tp = T0;
	if (t <= T0) return p;
	for (const [tw, q] of WPS) {
		if (t <= tw) return onGround(p.clone().lerp(q, (t - tp) / (tw - tp)));
		p = q;
		tp = tw;
	}
	return onGround(p.clone());
};
// сбоку от пути в момент t: side > 0 — слева по ходу
const beside = (t: number, side: number, ahead = 0) => {
	const a = meAt(t - 0.3);
	const b = meAt(t + 0.3);
	const d = b.clone().sub(a).setY(0).normalize();
	const n = v3(d.z, 0, -d.x).multiplyScalar(-1); // влево по ходу
	return onGround(meAt(t).addScaledVector(n, side).addScaledVector(d, ahead));
};

const POV_WINS: PovWin[] = [
	[10.2, 11.8],
	[12.7, 13.6],
	[14.5, 15.2],
	[17.6, 19.4],
];
const HITS = [13.0, 14.8, 20.6];

const sDashFull = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 0;
	const ft = () => FTS[j++ % FTS.length];

	// герои — первыми: на них смотрят все остальные
	const me = st.add(ME3, ME0.clone(), HEAD, CALM3);
	me.a.blood = [{t: 0, level: 0.45}];
	const bl = st.add(BL3, BL0.clone(), faceTo(BL0, ME0), CALM3);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.55}];

	// ================= кольцо у ПК: наши лицом наружу, FunTime напирают
	const ring: [Puppet, Puppet][] = [];
	for (let i = 0; i < 15; i++) {
		const a = (i / 15) * Math.PI * 2 + 0.1;
		if (Math.abs(wrap(a - HEAD)) < 0.32) continue; // здесь 1DEX1 прорывается из кольца
		if (Math.abs(wrap(a - Math.PI)) < 0.2) continue; // на севере — Кислота
		const d = st.duo(hw(), ft(), PC.clone().addScaledVector(dirOf(a), 5.9), a);
		ring.push(d as unknown as [Puppet, Puppet]);
	}
	// тут встанут двое наших, что побегут клином рядом с ним — кольцо в них не шагает
	const ESCORT = [2.3, -2.3].map((side) => PC.clone().addScaledVector(dirOf(HEAD + side * 0.065), 4.3));
	const KEEP = [...ESCORT, v3(0, 0, -4.6), v3(0, 0, -7.2)]; // и Кислота со своим противником на севере
	ring.forEach(([a, b], i) => st.brawl(a, b, 0, LEN, 300 + i * 11, i % 4 === 2 ? {loser: 'b', how: i % 2 ? 'back' : 'side'} : undefined, {quiet: i % 3 !== 0, keep: KEEP}));
	// ================= Кислота бьётся на севере кольца
	const hk = st.add(hw(), v3(0, 0, -4.6), Math.PI);
	const kis = st.add(KIS3, v3(0, 0, -7.2), 0);
	kis.a.blood = [{t: 0, level: 0.5}];
	st.face(hk, 0, kis).face(kis, 0, hk);
	st.brawl(kis, hk, 0, 15.0, 77);
	st.kill(kis, hk, 15.3, {fall: 'back', crit: true});
	st.watch(kis, 15.65, me);
	st.track(kis, 15.65, null);

	// ================= вторая линия FunTime: ждут, потом бегут за вожаком на холм
	const rank: Puppet[] = [];
	for (let i = 0; rank.length < 22 && i < 80; i++) {
		const a = (i * 2.39996) % (Math.PI * 2);
		const r = 9.8 + ((i * 37) % 5) * 0.9;
		const p = PC.clone().addScaledVector(dirOf(a), r);
		if (Math.abs(wrap(a - HEAD)) < 0.4 && r < 16) continue;
		if (p.distanceTo(v3(0, 0, -17)) < 5) continue; // разлом
		const f = st.add(ft(), p, a + Math.PI);
		const foe = ring[i % ring.length][0];
		st.watch(f, 0, foe);
		rank.push(f);
	}
	rank.forEach((f, i) => {
		const t0 = 16.6 + (i % 7) * 0.32 + Math.floor(i / 7) * 0.2;
		st.glance(f, t0 - 0.8, kis, 0.7);
		const end = slopeAt(0.1 + (i % 5) * 0.06, ((i * 5) % 11) - 5);
		const mid = f.a.pos.clone().lerp(end, 0.45);
		run3(f, t0, [
			[t0 + 2.6 + (i % 3) * 0.2, mid],
			[t0 + 5.4 + (i % 4) * 0.3, end],
		]);
		st.watch(f, t0, null);
	});

	// ================= 1DEX1
	st.watch(me, 0, ANCHOR_AT);
	// смотрит на кулак — разжимает: светокамень
	const SHOW = {...CALM3, aLf: 1.05, aLo: -0.2, eL: 0.95, wpL: 1.4, hp: 0.3};
	st.watch(
		me,
		3.4,
		ME0.clone()
			.addScaledVector(dirOf(HEAD), 0.7)
			.add(v3(0.1, 0.95, 0)),
	);
	me.hold(3.5).key(4.1, SHOW, 'io').hold(5.4).key(5.9, CALM3, 'io');
	// оборачивается к Bloodu и обратно к холму
	st.watch(me, 6.0, bl);
	st.track(me, 6.0, BL0);
	st.track(me, 8.7, FOOT);
	st.watch(me, 8.8, ANCHOR_AT);
	st.track(me, T0, null);
	me.hold(8.9).key(9.3, me.guard, 'io');
	run3(me, T0, WPS, {per: 0.2});
	meReal = me.a;
	for (let t = T0 + 0.1, i = 0; t < WPS[WPS.length - 1][0]; t += 0.2, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3);

	// ================= Bloodu у ПК с луком SMYRF
	st.watch(bl, 0, PC.clone().setY(1.2));
	st.watch(bl, 6.3, me);
	bl.hold(7.2)
		.key(7.6, {...CALM3, hp: 0.32}, 'io')
		.key(8.0, {...CALM3, hp: -0.05}, 'io')
		.key(8.4, {...CALM3, hp: 0.25}, 'io')
		.key(8.8, CALM3, 'io');
	bl.key(9.2, BOW_DOWN, 'io');

	// ================= стрелы Bloodu: валят тех, кто встаёт на пути
	const flights: Flight[] = [];
	const shoot = (target: Puppet, rel: number, hit: number, arc = 0.4, fall: 'back' | 'side' | 'fwd' = 'back') => {
		st.track(bl, rel - 0.7, target);
		st.watch(bl, rel - 0.7, target);
		bl.key(rel - 0.35, BOW_AIM, 'io')
			.key(rel, {...BOW_AIM, aRf: 1.35, eR: 0.3}, 'out')
			.key(rel + 0.25, BOW_AIM, 'io');
		st.sound(rel, 'random/bow', 0.8);
		st.sound(hit, 'random/bowhit1', 0.9);
		st.burst(() => {
			const to = chestAt(target.a, hit);
			const from = chestAt(bl.a, rel).add(v3(0, 0.3, 0));
			from.addScaledVector(to.clone().sub(from).setY(0).normalize(), 0.6);
			flights.push({kind: 'arrow', t0: rel, t1: hit, from, to, arc, stay: 6});
			return [];
		});
		st.die(target, hit, fall);
		target.hit(hit);
		st.bleed(target, hit, 0.5);
		st.shove(target, hit, bl, 1.2);
	};
	// кто встаёт на пути: стоит сбоку от пути, разворачивается и заносит оружие
	const blocker = (t: number, side: number, wind: number) => {
		const p = st.add(ft(), beside(t, side, 0.6), 0);
		p.a.facing = faceTo(p.a.pos, meAt(t - 0.6));
		st.watch(p, 0, me);
		p.hold(wind - 0.35).key(wind, WIND_H, 'io');
		return p;
	};
	// 1. первая стрела: свистит у уха 1DEX1
	const fa = blocker(11.45, 0.9, 11.1);
	shoot(fa, 10.95, 11.35, 0.3);
	// 2. клин: двое наших бегут рядом и встречают тех, кто бросился сбоку
	for (const side of [2.3, -2.3]) {
		const h = st.add(hw(), ESCORT[side > 0 ? 0 : 1].clone(), HEAD); // в проёме кольца, не в соседях по кругу
		const q = beside(12.3, side);
		run3(h, 9.9, [
			[11.0, beside(11.0, side, -0.6)],
			[12.25, q],
		]);
		const f = st.add(ft(), beside(12.6, side * 2.1), 0);
		f.a.facing = faceTo(f.a.pos, q);
		st.watch(f, 0, me);
		st.watch(f, 12.0, h);
		st.watch(h, 12.0, f);
		f.hold(11.8).step(0.7).key(12.2, f.guard, 'io');
		st.clash(h, f, 12.4, {style: side > 0 ? 'h' : 'o', big: true});
		st.face(h, 12.5, f).face(f, 12.5, h);
		st.brawl(h, f, 12.6, LEN, side > 0 ? 501 : 502, undefined, {quiet: true});
	}
	// 3. удары по 1DEX1: он не останавливается
	const strike = (t: number, side: number, crack = false) => {
		const f = st.add(ft(), beside(t, side, 0.5), 0);
		f.a.facing = faceTo(f.a.pos, meAt(t));
		st.watch(f, 0, me);
		f.hold(t - 0.45)
			.key(t - 0.2, WIND_H, 'io')
			.key(t, SLASH_H, 'in')
			.key(t + 0.5, f.guard, 'io');
		me.hit(t);
		st.shove(me, t, f, 0.55);
		st.bleed(me, t, 0.12);
		st.sound(t, 'damage/hit1', 0.9);
		st.sound(t + 0.01, 'entity/player/attack/crit1', 0.5);
		st.burst(() => {
			const c = chestAt(me.a, t);
			const sh = c
				.clone()
				.add(v3(0, 0.32, 0))
				.addScaledVector(f.a.pos.clone().sub(c).setY(0).normalize(), 0.22);
			return crack
				? [
						{t, pos: sh, dir: v3(0, 1, 0), kind: 'shieldbreak', power: 0.8, seed: 7100 + Math.round(t * 10)},
						{t, pos: sh, dir: v3(0, 0.6, 0), kind: 'armor', power: 1.3, seed: 7200 + Math.round(t * 10)},
					]
				: [{t, pos: c, dir: v3(0, 0.5, 0), kind: 'armor', power: 1.0, seed: 7300 + Math.round(t * 10)}];
		});
		if (crack) {
			st.sound(t, 'random/break', 1.0, 0.8);
			st.sound(t + 0.03, 'item/armor/equip_netherite1', 0.7, 0.6);
		}
		// провожает его взглядом и бросается следом
		st.track(f, t + 0.6, (x: number) => meAt(x));
		return f;
	};
	strike(HITS[0], -1.3);
	// 4. вторая стрела
	const fe = blocker(14.05, 0.9, 13.7);
	shoot(fe, 13.45, 13.85, 0.3, 'side');
	strike(HITS[1], 1.2, true);
	// 5. на склоне: третья стрела — издалека, по дуге
	const fg = st.add(ft(), slopeAt(0.58, 0.9), 0);
	fg.a.facing = faceTo(fg.a.pos, FOOT);
	st.watch(fg, 0, me);
	fg.hold(18.2).key(18.5, WIND_H, 'io');
	shoot(fg, 17.5, 18.6, 3.2, 'back');
	strike(HITS[2], -1.1);
	bl.hold(19.4).key(20.0, BOW_DOWN, 'io');
	st.watch(bl, 19.6, ANCHOR_AT);
	st.track(bl, 19.6, null);

	// ================= Кислота бросается следом
	run3(kis, 16.0, [
		[17.4, v3(13.5, 0, -17.5)],
		[19.8, FOOT.clone().add(v3(-1.5, 0, 1.5))],
		[22.6, slopeAt(0.42, -0.8)],
	]);

	// ================= охрана якоря на вершине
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
			faceTo(HILL_TOP, FOOT),
		);
		st.watch(g, 0, me);
	}

	// ================= звук: битва вокруг, ветер, сердце в виде глазами
	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.35);
	for (let t = 0.4, i = 0; t < LEN; t += 0.9 + (i % 3) * 0.35, i++) st.sound(t, `item/armor/equip_netherite${(i % 4) + 1}`, 0.08);
	const beats: number[] = [];
	for (const [a, b] of POV_WINS) for (let t = a + 0.1; t < b; t += 0.5) beats.push(t);
	beats.forEach((t, i) => st.sound(t, `mob/warden/heartbeat_${(i % 4) + 1}`, 0.55));
	st.slow(9.6, 12.5 / 0.55, 0.55); // длина слоу-мо — в секундах фильма

	const b = st.build(LEN + 20);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30; // длина сцены в фильме

	// ================= камера
	const meH = (t: number) => headAt(me.a, t);
	const shots = cuts(b, LENF, [
		// из-за его плеча: на холме — тёмный якорь
		[
			0,
			fn((s) => {
				const f = dirOf(HEAD);
				const n = v3(-f.z, 0, f.x);
				return cam(
					ME0.clone()
						.addScaledVector(f, -1.7)
						.addScaledVector(n, -0.75)
						.setY(1.9 - s * 0.02),
					HILL_TOP.clone().add(v3(0, 1.5, 0)),
					30,
				);
			}),
		],
		// длиннофокусный: якорь на вершине, деления не светятся; рядом охрана
		[1.9, fixed(v3(30, 3.0, -22), v3(30.6, 3.0, -22.4), ANCHOR_AT.clone().add(v3(0, 0.6, 0)), ANCHOR_AT.clone().add(v3(0, 0.5, 0)), 11)],
		// лицо: опускает глаза на кулак
		[3.3, calmActor(me.a, [1.25, 0.3, 0.05], [1.1, 0.25, -0.02], 36)],
		// разжимает кулак: светокамень
		[
			4.4,
			fn((s) => {
				const h = smooth((x) => handAt(me.a, x), s, 0.25);
				const f = dirOf(HEAD);
				const n = v3(-f.z, 0, f.x);
				return cam(
					h
						.clone()
						.addScaledVector(f, 0.75)
						.addScaledVector(n, 0.35)
						.add(v3(0, 0.25, 0)),
					h,
					32,
				);
			}),
		],
		// Bloodu смотрит на него
		[5.9, calmActor(bl.a, [1.4, -0.35, 0.1], [1.25, -0.3, 0.08], 36)],
		// из-за плеча Bloodu: 1DEX1 оборачивается
		[6.9, calmPair(bl.a, me.a, {from: [-3.9, 0.7, 0.6], to: [-3.7, 0.65, 0.55], fov: 34, lookK: 0.85})],
		// из-за плеча 1DEX1: Bloodu кивает
		[7.9, calmPair(me.a, bl.a, {from: [-3.8, -0.7, 0.6], to: [-3.6, -0.65, 0.55], fov: 34, lookK: 0.85})],
		// низко впереди: срывается с места и бежит на камеру
		[
			9.0,
			fn((s) =>
				cam(
					ME0.clone()
						.addScaledVector(dirOf(HEAD), 9)
						.add(v3(0.8, 0.55, 0)),
					smooth(meH, s, 0.2),
					48,
				),
			),
		],
		// его глазами: стрела у самого уха, впереди падает тот, кто встал на пути
		[10.2, pov(me.a, {fov: 74})],
		// сбоку: клин наших врубается в толпу
		[11.8, follow3(me.a, [1.2, 4.6, 0.1], [2.2, 4.9, 0.2], 50)],
		// его глазами: удар сбоку
		[12.7, pov(me.a, {fov: 74})],
		// спереди: вторая стрела
		[13.6, follow3(me.a, [5.2, -0.9, 0.05], [4.6, -1.0, 0.0], 46)],
		// его глазами: трескается наплечник
		[14.5, pov(me.a, {fov: 74})],
		// Кислота понимает, куда он бежит
		[15.2, calmActor(kis.a, [1.5, 0.45, 0.12], [1.35, 0.4, 0.1], 36)],
		// сзади, низко: выбегает к подножию холма
		[16.3, follow3(me.a, [-3.0, 0.9, -0.5], [-2.6, 0.8, -0.35], 52, {ahead: 5})],
		// его глазами вверх по склону: впереди якорь
		[17.6, pov(me.a, {fov: 72, look: () => ANCHOR_AT, mix: 0.35})],
		// с вершины: он лезет вверх, за ним Кислота и вся армия
		[19.4, fn((s) => cam(slopeAt(0.97, 2.5).add(v3(0, 2.6, 0)), smooth(meH, s, 0.3).lerp(slopeAt(0.25), 0.25), 42))],
		// над площадью: армия отворачивает от ПК вверх по холму
		[21.4, fixed(v3(-6, 13, 14), v3(-4, 14.5, 12), v3(14, 1, -14), v3(20, 2, -20), 50)],
		// Bloodu опускает лук
		[23.8, calmActor(bl.a, [1.3, 1.5, 0.9], [1.2, 1.4, 0.85], 40)],
	]);

	const plan: PovPlan = {lids: [[0, 0]], blur: [[0, 0]], dark: [[0, 0.32]], hurt: HITS, white: [], beats, flakes: [10.6, 11.2, 13.1, 18.0, 18.7], end: 1000};
	const Fx: React.FC<FxProps> = ({t}) => (inWin(POV_WINS, t) || t < 4.4 ? null : <Glowstone pos={handAt(me.a, t)} t={t} k={Math.min(1, (t - 4.4) / 0.35)} />);
	return scene('p3-dash', LENF, b, {
		shots,
		mood: () => DAY(),
		world: 'spawn3',
		spawn3: () => ({pc: 1, blast: 60, anchor: 0, rift: 1, dark: 0.3, red: 0.2, snow: 0.35}),
		flights,
		fx: Fx,
		overlay: povOverlay(POV_WINS, plan),
		filter: povFilterIn(POV_WINS, plan),
		headless: (a, t) => (a === me.a && inWin(POV_WINS, t) ? 'arm' : false),
	});
})();

// разжимает кулак — вспышка: как он забирал светокамень из сундука (сцена 2)
const OPEN = 5.4;
export const sDash = excerpt(sDashFull, 'p3-dash', 0, OPEN, {flash: 0});
export const sFlashStone = excerpt(sAnchor, 'p3-flash-stone', TAKE - 1.0, TAKE + 1.0, {filter: MEMORY, gain: 0.8, flash: 0.25});
export const sDash2 = excerpt(sDashFull, 'p3-dash-2', OPEN, LEN, {flash: 0});
