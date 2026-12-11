import * as THREE from 'three';
import {mulberry32} from '../../../lib/rng';
import {BOW_AIM, BOW_DOWN, FALL_BACK, HURT, type Key} from '../../anim';
import {cam, chase, cuts, fixed, fn} from '../../film/common';
import type {Flight} from '../../film/fx';
import {faceTo, guardOf, v3, type Puppet} from '../../film/kit';
import {scene} from '../../film/scene';
import {DAY} from '../../part2/common';
import {skydive} from '../../moves';
import type {FighterDef} from '../../roster';
import {chestAt, headAt, type Actor} from '../../stage';
import {P3_HOLYWORLD} from '../army';
import {calmActor, smooth} from '../calm';
import {RIFT3, rift3Exit} from '../extras3';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {ANCHOR_AT, HILL_TOP, PC3, SLOPE_DIR, slopeAt} from '../world3';
import {BL3, CALM3, FTS, HWS, KIS3, NORTH, onGround, run3} from './common3';

// 7. Десант (3:50–4:40). Из разлома на площади вылетают воины FunTime, как в
// первой части: пике, «звезда», купол с эмблемой. Лучники HolyWorld под командой
// Bloodu дают залп: следы стрел, пробитые купола, падающие воины. Слоу-мо: самый
// тяжёлый воин FunTime приземляется на площадь, снег фонтаном. Охранники на
// холме ставят якорь в кольцо обсидиана — одно деление. Первая сшибка по краю
// площади. Кислота вылетает последним и приземляется в самом центре.

const LEN = 46;
const VOLLEYS = [9.4, 12.0, 14.6];
const ANCHOR_SET = 22.4;
const KIS_T0 = 35.2;

const SKY_AIM = {...BOW_AIM, lean: -0.32, aLf: BOW_AIM.aLf + 0.5, aRf: BOW_AIM.aRf + 0.5};
const CARRY = {...CALM3, lean: 0.12, aRf: 0.85, aRo: 0.02, eR: 0.55, wpR: 1.0, aLf: 0.85, aLo: 0.02, eL: 0.55, wpL: 1.0};

export const sDrop = (() => {
	const st = new LiveStage();
	st.solid = solid3(false);
	const rnd = mulberry32(707);
	const flights: Flight[] = [];

	// ================= HolyWorld: кольцо вокруг ПК, лучники южнее, Bloodu
	const hw: Puppet[] = [];
	for (let i = 0; i < 22; i++) {
		const a = (i / 22) * Math.PI * 2 + 0.07;
		const r = 8.2 + (i % 3) * 1.3;
		const pos = PC3.clone().add(v3(Math.sin(a) * r, 0, Math.cos(a) * r));
		const p = st.add(HWS[(i * 2 + 1) % HWS.length], pos, faceTo(pos, v3(0, 0, -17)));
		st.watch(p, 0, v3(RIFT3.x, 8, RIFT3.z));
		hw.push(p);
	}
	const bows = P3_HOLYWORLD.filter((d) => d.left === 'bow' && d.id !== 'bloodu');
	const archers: Puppet[] = [];
	for (let i = 0; i < 9; i++) {
		const pos = v3((i - 4) * 2.3, 0, 13.5 + (i % 2) * 1.2);
		const p = st.add(bows[i % bows.length], pos, NORTH, BOW_DOWN);
		p.a.swaps = [{t: -100, right: null}];
		st.watch(p, 0, v3(0, 10, RIFT3.z));
		archers.push(p);
	}
	const bl = st.add(BL3, v3(0.4, 0, 11.4), NORTH, BOW_DOWN);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.45}];
	st.watch(bl, 0, v3(RIFT3.x, 10, RIFT3.z));

	// ================= десант
	type Jump = {p: Puppet; land: number; open: number; at: THREE.Vector3};
	const jumps: Jump[] = [];
	// места тяжёлого и Кислоты заняты заранее: на них никто не садится
	const HV_AT = v3(-1.5, 0, -9.5);
	const K_AT = v3(0.3, 0, -8.2);
	const taken: THREE.Vector3[] = [HV_AT.clone(), K_AT.clone()];
	const free = (q: THREE.Vector3, d = 3.0) =>
		!taken.some((o) => o.distanceTo(q) < d) && q.distanceTo(PC3) > 5 && !hw.some((h) => h.a.pos.distanceTo(q) < 2.2) && !(Math.abs(q.x) < 7 && q.z < -14 && q.z > -20);
	const spot = (): THREE.Vector3 => {
		for (let n = 0; n < 60; n++) {
			const side = rnd();
			const q = side < 0.55 ? v3(Math.round(-22 + rnd() * 44), 0, Math.round(-13 + rnd() * 8)) : v3((rnd() < 0.5 ? -1 : 1) * Math.round(13 + rnd() * 12), 0, Math.round(-8 + rnd() * 24));
			if (free(q)) return q;
		}
		return v3(Math.round(-20 + rnd() * 40), 0, -10);
	};
	const unborn = new Map<Actor, number>();
	const jump = (def: FighterDef, at: THREE.Vector3, t0: number, y: number, dx: number, seed: number): Jump => {
		const exit = rift3Exit(y, dx);
		const dist = exit.distanceTo(at);
		const sd = skydive(def, at, faceTo(at, PC3), {t0, exit, fall: 1.3 + dist * 0.03, glide: 1.3, hOpen: 4.2, after: guardOf(def), wobble: seed});
		const p = st.add(def, at, faceTo(at, PC3));
		p.a.keys = sd.keys;
		p.a.chute = sd.chute;
		taken.push(at.clone());
		// до вылета его ещё нет на площади — он по ту сторону разлома
		unborn.set(p.a, t0 - 0.01);
		return {p, land: sd.tLand, open: sd.chute.t0, at};
	};
	const crowd = FTS.slice(0, 58);
	const HEAVY = FTS.find((d) => d.right === 'mace') ?? FTS[11];
	crowd.forEach((def, i) => {
		if (def === HEAVY) return;
		const at = spot();
		const t0 = 0.9 + (i / crowd.length) * 13.5 + rnd() * 0.3;
		const j = jump(def, at, t0, 7 + rnd() * 10, (rnd() - 0.5) * 2.4, i);
		jumps.push(j);
		st.burst(() => ({t: j.land, pos: at.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 0.35, seed: 7400 + i}));
		if (i % 3 === 0) st.sound(j.land, `dig/snow${(i % 4) + 1}`, 0.22);
		if (i % 4 === 1) st.sound(j.open, `item/armor/equip_leather${(i % 6) + 1}`, 0.2);
		st.watch(j.p, j.land + 0.6, v3(0, 1.5, 0));
	});
	// первые — с хлопком и рёвом
	st.sound(0.6, 'mob/warden/sonic_boom3', 0.45);
	st.sound(0.9, 'item/elytra/elytra_loop', 0.5);
	for (let t = 1.2, i = 0; t < 14; t += 1.1, i++) st.sound(t, `mob/phantom/flap${(i % 3) + 1}`, 0.3, 0.8);

	// ================= залпы: Bloodu машет — лучники стреляют, пробитые купола
	const pierce = (p: Puppet, th: number) => {
		const ks = p.a.keys;
		const i = ks.findIndex((k) => k.t > th);
		const k0 = ks[Math.max(0, i - 1)];
		const y0 = Math.max(0.5, k0.p.y);
		const g = 14;
		const T = Math.sqrt((2 * y0) / g);
		const out: Key[] = ks.slice(0, Math.max(1, i));
		out.push({t: th + 0.01, p: {...k0.p}, e: 'lin'});
		for (let s = 0.06; s < T; s += 0.06)
			out.push({t: th + s, p: {...HURT, x: k0.p.x, z: k0.p.z, yaw: k0.p.yaw, pitch: -0.7 * (s / T), bank: 0.3 * (s / T), air: 1, y: Math.max(0, y0 - 0.5 * g * s * s)}, e: 'lin'});
		out.push({t: th + T, p: {...FALL_BACK, x: k0.p.x, z: k0.p.z, yaw: k0.p.yaw}, e: 'in'});
		p.a.keys = out;
		p.a.chute = {t0: p.a.chute!.t0, t1: Math.min(p.a.chute!.t1, th + 0.1)};
		p.a.deadAt = th + T;
		p.a.drop = {t: th + 0.05};
		p.hit(th);
		st.sound(th + T, 'damage/fallbig', 0.5);
		st.sound(th + T, 'dig/snow3', 0.5);
		st.bleed(p, th, 0.5);
		return th + T;
	};
	const shooters = [bl, ...archers];
	VOLLEYS.forEach((tv, v) => {
		// Bloodu поднимает руку — «Залп!»
		bl.hold(tv - 1.1).key(tv - 0.6, SKY_AIM, 'io');
		shooters.forEach((s, i) => {
			s.hold(tv - 0.9)
				.key(tv - 0.45, SKY_AIM, 'io')
				.key(tv, {...SKY_AIM, aRf: SKY_AIM.aRf + 0.3, eR: 0.35}, 'out')
				.key(tv + 0.4, SKY_AIM, 'io');
			// цель — купол в воздухе в момент попадания
			const cand = jumps.filter((j) => j.open < tv + 0.4 && j.land > tv + 0.9 && !j.p.a.deadAt);
			const j = cand[(i * 3 + v * 5) % Math.max(1, cand.length)];
			if (!j || i % 2 === 1) {
				const to = v3((rnd() - 0.5) * 30, 14 + rnd() * 6, -6 - rnd() * 10);
				flights.push({kind: 'arrow', t0: tv, t1: tv + 0.9, from: chestAt(s.a, tv).add(v3(0, 0.3, -0.5)), to, arc: 0.6, stay: 0});
				return;
			}
			const hit = tv + 0.55;
			pierce(j.p, hit);
			st.burst(() => {
				flights.push({kind: 'arrow', t0: tv, t1: hit, from: chestAt(s.a, tv).add(v3(0, 0.3, -0.5)), to: chestAt(j.p.a, hit).add(v3(0, 1.4, 0)), arc: 0.5, stay: 3});
				return [{t: hit, pos: chestAt(j.p.a, hit).add(v3(0, 1.5, 0)), dir: v3(0, 1, 0), kind: 'armor', power: 0.6, seed: 7600 + v * 20 + i}];
			});
		});
		st.sound(tv, 'random/bow', 1);
		st.sound(tv + 0.03, 'random/bow', 0.7, 1.1);
		st.sound(tv + 0.06, 'random/bow', 0.6, 0.9);
		st.sound(tv + 0.55, 'random/bowhit2', 0.8);
		st.sound(tv + 0.6, 'random/bowhit3', 0.6);
		bl.key(tv + 1.2, BOW_DOWN, 'io');
		shooters.slice(1).forEach((s) => s.key(tv + 1.0, BOW_DOWN, 'io'));
	});

	// ================= самый тяжёлый: приземление в слоу-мо
	const hv = jump(HEAVY, HV_AT, 15.0, 15, 0, 99);
	st.slow(hv.land - 0.35, 1.6, 0.16);
	st.burst(() => [{t: hv.land, pos: HV_AT.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 2.0, seed: 7700}]);
	st.gusts.push({t: hv.land, pos: HV_AT.clone().setY(0.4), size: 4.6, seed: 77});
	for (let i = 0; i < 8; i++) {
		const a = (i / 8) * Math.PI * 2;
		st.gusts.push({t: hv.land + 0.04 + i * 0.02, pos: HV_AT.clone().add(v3(Math.cos(a) * 1.8, 0.3, Math.sin(a) * 1.8)), size: 1.2, small: true, seed: 78 + i});
	}
	st.sound(hv.land, 'item/mace/smash_ground_heavy', 1);
	st.sound(hv.land, 'damage/fallbig', 0.8);
	st.sound(hv.land + 0.02, 'entity/wind_charge/wind_burst2', 0.8);
	st.sound(hv.open, 'mob/phantom/flap2', 0.7, 0.6);
	st.watch(hv.p, hv.land + 1.0, bl);

	// ================= холм: охранники ставят якорь в кольцо обсидиана
	const g0 = slopeAt(0.86, -0.7);
	const g1 = slopeAt(0.86, 0.7);
	const guards = [FTS[20], FTS[33]].map((def, i) => {
		const from = i ? g1 : g0;
		const p = st.add(def, from, faceTo(from, HILL_TOP), CARRY);
		p.a.swaps = [{t: -100, right: null, left: null}];
		const to = HILL_TOP.clone()
			.addScaledVector(SLOPE_DIR, -0.9)
			.add(v3(SLOPE_DIR.z * (i ? -0.6 : 0.6), 0, -SLOPE_DIR.x * (i ? -0.6 : 0.6))); // каждый на своей стороне: не перебегают друг через друга
		run3(p, 18.6, [[ANCHOR_SET - 0.5, onGround(to)]], {arms: CARRY, per: 0.42, end: CARRY});
		p.key(ANCHOR_SET, {...CARRY, lean: 0.45, hp: 0.4, kR: 0.6, kL: 0.6, lRf: 0.45, lLf: 0.45}, 'io').key(ANCHOR_SET + 0.8, CALM3, 'io');
		st.watch(p, 18.6, ANCHOR_AT);
		st.watch(p, ANCHOR_SET + 1.2, v3(0, 2, 0));
		return p;
	});
	st.sound(ANCHOR_SET, 'step/stone3', 0.8, 0.7);
	st.sound(ANCHOR_SET + 0.05, 'block/respawn_anchor/set_spawn2', 0.7);

	// ================= первая сшибка по краю площади
	const edge = jumps.filter((j) => Math.abs(j.at.x) > 12).slice(0, 7);
	edge.forEach((j, i) => {
		const h = hw.reduce((a, b) => (b.a.pos.distanceTo(j.at) < a.a.pos.distanceTo(j.at) ? b : a));
		const mid = h.a.pos.clone().lerp(j.at, 0.5);
		const t0 = 24.5 + i * 0.6;
		const hp = h.a.pos.clone().lerp(mid, 0.82);
		run3(h, t0, [[t0 + Math.max(0.8, hp.distanceTo(h.a.pos) / 5), hp]]);
		st.face(h, t0, j.p).face(j.p, t0, h);
		const tc = t0 + Math.max(0.8, hp.distanceTo(h.a.pos) / 5) + 0.3;
		st.clash(h, j.p, tc, {style: i % 2 ? 'h' : 'o', big: i === 0});
		st.brawl(h, j.p, tc + 0.5, LEN, 900 + i * 7, i % 3 === 1 ? {loser: 'b', how: 'back'} : undefined, {quiet: i > 1});
	});
	for (let i = 0; i < 6; i++) st.sound(24.8 + i * 0.7, `item/armor/equip_netherite${(i % 4) + 1}`, 0.3);

	// ================= Кислота — последним, в самый центр
	const kj = jump(KIS3, K_AT, KIS_T0, 16, 0, 55);
	kj.p.a.blood = [{t: 0, level: 0.35}];
	st.slow(kj.land - 0.3, 1.4, 0.2);
	st.burst(() => [{t: kj.land, pos: K_AT.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 1.3, seed: 7800}]);
	st.sound(KIS_T0, 'mob/enderdragon/growl2', 0.4);
	st.sound(kj.open, 'mob/phantom/flap1', 0.7, 0.7);
	st.sound(kj.land, 'damage/fallbig', 0.8);
	st.sound(kj.land, 'item/mace/smash_ground2', 0.6);
	st.watch(kj.p, kj.land + 0.8, v3(0, 1.4, 0));
	st.watch(bl, kj.land + 0.4, kj.p);

	st.sound(0.05, 'ambient/nether/soulsand_valley/wind2', 0.35);
	st.sound(0.2, 'portal/portal', 0.35);
	const b = st.build(LEN + 6);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const lead = jumps[2];
	const leadFlight: Flight = {kind: 'arrow', t0: lead.p.a.keys[1].t, t1: lead.open, from: rift3Exit(12), to: lead.at.clone().setY(4), arc: 0};
	const hvH = (t: number) => headAt(hv.p.a, t);
	const kH = (t: number) => headAt(kj.p.a, t);
	const shots = cuts(b, LENF, [
		// с юга: разлом на площади пульсирует, наши ждут
		[0, fixed(v3(3, 2.2, 22), v3(2.5, 2.6, 20), v3(0, 6, -17), v3(0, 8, -17), 46)],
		// из разлома вылетают первые
		[2.2, fixed(v3(-9, 3.0, 2), v3(-8.4, 3.4, 1.6), v3(0, 7, -16), v3(0, 6, -12), 50)],
		// за одним — пике и купол
		[lead.p.a.keys[1].t + 0.3, chase(leadFlight, 3.2, 0.9, 1.2, 55)],
		// сверху: небо в куполах
		[7.0, fixed(v3(-16, 26, 22), v3(-12, 24, 18), v3(0, 4, -6), v3(0, 3, -4), 52)],
		// Bloodu: «Залп!»
		[VOLLEYS[0] - 1.4, calmActor(bl.a, [1.8, 0.6, 0.2], [1.6, 0.55, 0.15], 38, 0.3)],
		// лучники: стрелы уходят в небо
		[VOLLEYS[0] - 0.2, fixed(v3(-9, 0.8, 18), v3(-8.6, 0.9, 17.6), v3(0, 6, 4), v3(0, 9, -2), 48)],
		// пробитые купола, падающие
		[VOLLEYS[1] - 0.2, fixed(v3(14, 3, 6), v3(13, 3.6, 5), v3(0, 6, -6), v3(-2, 3, -8), 50)],
		[VOLLEYS[2] - 0.2, fixed(v3(-6, 1.4, 10), v3(-5.5, 1.6, 9), v3(4, 7, -6), v3(4, 3, -8), 48)],
		// слоу-мо: самый тяжёлый — в площадь, снег фонтаном
		[hv.open - 0.2, fn((s) => cam(HV_AT.clone().add(v3(4.2, 1.0, 5.6)), smooth(hvH, s, 0.25).lerp(HV_AT.clone().setY(1), 0.3), 44))],
		[hv.land + 0.25, calmActor(hv.p.a, [2.4, 0.9, -0.1], [2.1, 0.8, 0.1], 40)],
		// холм: охранники ставят якорь в кольцо обсидиана
		[19.6, fixed(ANCHOR_AT.clone().add(v3(-7, 3.5, 7)), ANCHOR_AT.clone().add(v3(-6, 3.0, 6)), ANCHOR_AT.clone(), ANCHOR_AT.clone(), 40)],
		[ANCHOR_SET + 0.3, fixed(ANCHOR_AT.clone().add(v3(1.6, 0.9, 2.4)), ANCHOR_AT.clone().add(v3(1.4, 0.8, 2.1)), ANCHOR_AT.clone(), ANCHOR_AT.clone(), 34)],
		// первая сшибка по краю площади
		[24.6, fn((_s, k) => cam(v3(-30 + 4 * k, 5, 6), v3(-14, 1.2, 2 + 3 * k), 48))],
		[28.8, fn((_s, k) => cam(v3(30 - 3 * k, 3.5, 10), v3(16, 1.3, 4), 46))],
		// с высоты: бой по краям, площадь в куполах
		[31.6, fixed(v3(0, 30, 30), v3(4, 28, 26), v3(0, 0, -2), v3(0, 0, -4), 54)],
		// Кислота — последним
		[KIS_T0 - 0.2, fixed(v3(5, 2.5, 4), v3(4.6, 2.8, 3.4), v3(0, 9, -16), v3(0.3, 4, -10), 50)],
		[kj.open + 0.2, fn((s) => cam(K_AT.clone().add(v3(-3.6, 0.8, 4.4)), smooth(kH, s, 0.25), 42))],
		[kj.land + 0.6, calmActor(kj.p.a, [2.0, 0.4, 0.3], [1.6, 0.35, 0.2], 38)],
		// вокруг ПК — свои, напротив — FunTime
		[kj.land + 3.0, fn((_s, k) => cam(v3(-8 + 8 * k, 9, 16), v3(0, 1, -5), 50))],
	]);
	const spawn3 = (t: number) => ({
		pc: 1,
		rift: 1,
		dark: 0.5,
		red: 0.45,
		snow: 0.45,
		anchor: 1,
		anchorAt:
			t < ANCHOR_SET
				? chestAt(guards[0].a, t)
						.lerp(chestAt(guards[1].a, t), 0.5)
						.add(v3(0, -0.45, 0))
						.addScaledVector(SLOPE_DIR, 0.45)
				: ANCHOR_AT,
	});
	return scene('p3-drop', LENF, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3, flights, hide: (_id, t, a) => t < (unborn.get(a) ?? -1)});
})();
