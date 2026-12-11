import React from 'react';
import {SLASH_H, WIND_H} from '../../anim';
import {RIFT} from '../../Rift';
import {WAR, cam, cuts, fixed, fn, goTo} from '../../film/common';
import {v3, type Puppet} from '../../film/kit';
import {scene, sm, type FxProps} from '../../film/scene';
import {chestAt, headAt, placeAt, type Actor} from '../../stage';
import {calmActor, smooth} from '../calm';
import {Anchor3} from '../extras3';
import {LiveStage} from '../live';
import {CALM3, FTS, KIS3, ME3, NORTH, SOUTH, handAt} from './common3';

// 5. Армия FunTime (2:40–3:20). Поле из первой части под красным небом.
// Кислота стоит на вершине постамента (ПК унёс Bloodu), рядом 1DEX1; внизу строй
// FunTime — сотня. Двое охранников несут из городка якорь возрождения: теперь
// 1DEX1 знает, где он спрятан, и самое надёжное место — посреди своих.
// Кислота направляет кинжал в сторону HolyWorld: «Сегодня заберём всё.»
// Крупно — 1DEX1 сжимает кулак со светокамнем. Кислота разрезает воздух
// кинжалом, на юге раскрывается разлом, и армия уходит в него.

const LEN = 40;
const SET = 16.2; // охранники ставят якорь
const POINT = 20.6;
const SPEAK = 22.0;
const FIST = 25.6;
const SLASH = 27.0;
const OPEN = 27.3;
const TURN = 29.4;
const MARCH = 31.2;
const GONE_Z = RIFT.z - 2.5;

const CARRY = {...CALM3, lean: 0.12, aRf: 0.85, aRo: 0.02, eR: 0.55, wpR: 1.0, aLf: 0.85, aLo: 0.02, eL: 0.55, wpL: 1.0};
const RAISE_R = {...CALM3, hp: -0.15, aRf: 2.75, aRo: 0.12, eR: 0.08, wpR: 1.2};
const POINT_R = {...CALM3, hp: -0.1, aRf: 1.55, aRo: 0.05, eR: 0.0, wpR: 1.1};
const FISTP = {...CALM3, aLf: 0.55, aLo: 0.15, eL: 1.25, wpL: 1.45};

export const sArmy = (() => {
	const st = new LiveStage();
	const TOP = 3;
	const K0 = v3(0.2, TOP, -16.0);
	const M0 = v3(1.7, TOP, -15.6);
	const kis = st.add(KIS3, K0.clone(), SOUTH, CALM3);
	kis.a.blood = [{t: 0, level: 0.3}];
	const me = st.add(ME3, M0.clone(), SOUTH, CALM3);
	me.a.blood = [{t: 0, level: 0.3}];

	// ---- строй: 10 рядов по 10 (без охранников — 98), лицом к постаменту
	const guardsDef = [FTS[20], FTS[33]];
	const crowd = FTS.filter((d) => !guardsDef.includes(d));
	const army: Puppet[] = [];
	crowd.forEach((def, i) => {
		const r = Math.floor(i / 10);
		const c = i % 10;
		const p = st.add(def, v3((c - 4.5) * 2.5 + (r % 2 ? 0.6 : 0), 0, 14 + r * 2.5), NORTH, CALM3);
		p.a.blood = [{t: 0, level: 0}];
		st.watch(p, 0, kis);
		army.push(p);
	});

	// ---- охранники несут якорь: с востока, по краю строя, к подножию постамента
	const ANCHOR_SET = v3(3.2, 0.5, -10.4);
	const gs = guardsDef.map((def, i) => {
		const side = i ? 1 : -1;
		const p = st.add(def, v3(30, 0, -3.5 + side * 0.6), -Math.PI / 2, CARRY);
		p.a.swaps = [{t: -100, right: null, left: null}];
		const at = ANCHOR_SET.clone()
			.setY(0)
			.add(v3(0.85, 0, side * 0.6));
		goTo(p, 6.0, SET - 0.6, at, {walk: true, period: 0.4, arms: CARRY, face: -Math.PI / 2});
		p.key(SET, {...CARRY, lean: 0.45, hp: 0.4, kR: 0.6, kL: 0.6, lRf: 0.45, lLf: 0.45}, 'io').key(SET + 0.7, CALM3, 'io');
		st.watch(p, 6.0, ANCHOR_SET.clone());
		st.watch(p, SET + 1.0, kis);
		// поднимают и несут в середине строя к разлому
		p.key(MARCH - 0.6, {...CARRY, lean: 0.45, hp: 0.4, kR: 0.6, kL: 0.6, lRf: 0.45, lLf: 0.45}, 'io').key(MARCH, CARRY, 'io');
		return p;
	});
	for (let t = 6.2, i = 0; t < SET; t += 0.4, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3);
	st.sound(SET, 'step/stone2', 0.8, 0.7);
	st.sound(SET + 0.05, 'block/respawn_anchor/ambient1', 0.6);
	// Кислота и 1DEX1 смотрят вниз на якорь
	st.watch(kis, 10.5, gs[0]);
	st.watch(kis, SET + 0.2, ANCHOR_SET);
	st.watch(me, 12.0, ANCHOR_SET);
	st.watch(kis, POINT - 0.6, v3(0, 6, 60));
	st.watch(me, POINT + 0.5, kis);
	// кинжал — в сторону HolyWorld
	kis
		.hold(POINT - 0.6)
		.key(POINT, POINT_R, 'io')
		.hold(SLASH - 0.6);
	// разрезает воздух
	kis
		.key(SLASH - 0.25, {...WIND_H, aLf: 0.3, aLo: 0.2, eL: 0.4}, 'io')
		.key(SLASH, {...SLASH_H, aLf: 0.3, aLo: 0.2, eL: 0.4}, 'in')
		.key(SLASH + 0.8, CALM3, 'io');
	st.sound(SLASH - 0.05, 'entity/player/attack/sweep3', 0.9);
	st.sound(OPEN, 'mob/warden/sonic_boom1', 0.7);
	st.sound(OPEN + 0.4, 'mob/wither/spawn', 0.6);
	st.sound(OPEN + 0.6, 'portal/travel', 0.35);
	st.sound(OPEN + 1.2, 'ambient/weather/thunder2', 0.5);
	st.watch(me, OPEN + 0.2, v3(0, 10, RIFT.z));
	// 1DEX1 сжимает кулак
	me.hold(FIST - 0.6)
		.key(FIST, FISTP, 'io')
		.hold(FIST + 1.6)
		.key(FIST + 2.2, CALM3, 'io');
	st.sound(FIST, 'step/cloth3', 0.5);

	// ---- армия: оборачивается к разлому, оружие вверх, бегом в разлом
	army.forEach((p, i) => {
		const r = Math.floor(i / 10);
		st.watch(p, TURN + (i % 10) * 0.03, v3(0, 8, RIFT.z));
		st.track(p, TURN + (i % 10) * 0.03, v3(p.a.pos.x * 0.4, 0, RIFT.z));
		const tr = TURN + 0.6 + (i % 7) * 0.04;
		p.hold(tr - 0.3)
			.key(tr, RAISE_R, 'out')
			.hold(tr + 0.9)
			.key(tr + 1.3, CALM3, 'io');
		const t0 = MARCH + (9 - r) * 0.25 + (i % 3) * 0.08;
		const to = v3(p.a.pos.x * 0.45, 0, RIFT.z + 2);
		const dist = to.distanceTo(p.a.pos);
		st.track(p, t0, null);
		goTo(p, t0, t0 + dist / 5.2, to, {period: 0.19});
	});
	for (let i = 0; i < 10; i++) st.sound(TURN + 0.6 + i * 0.05, `item/armor/equip_netherite${(i % 4) + 1}`, 0.45);
	st.sound(TURN + 0.7, 'item/goat_horn/call2', 0.7);
	for (let t = MARCH, i = 0; t < LEN; t += 0.22, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	// охранники — в середине бегущих
	gs.forEach((p, i) => {
		const to = v3(-0.4 + i * 1.2, 0, RIFT.z + 2);
		goTo(p, MARCH + 1.6, MARCH + 1.6 + to.distanceTo(p.spot()) / 4.6, to, {period: 0.24, arms: CARRY});
	});
	// Кислота и 1DEX1 спускаются следом
	kis.hold(35.0);
	goTo(kis, 35.2, LEN + 6, v3(0.8, 0, 20), {walk: true, period: 0.36});
	goTo(me, 35.8, LEN + 6, v3(2.2, 0, 20), {walk: true, period: 0.36});

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.45);
	st.sound(0.2, 'fire/fire', 0.3);
	st.sound(14, 'ambient/nether/soulsand_valley/wind4', 0.4);
	st.sound(SPEAK + 2.4, 'item/armor/equip_netherite3', 0.4);

	const b = st.build(LEN + 4);

	// якорь: в руках охранников, у подножия, снова в руках
	const anchorAt = (t: number) => {
		if (t >= SET && t < MARCH) return ANCHOR_SET.clone();
		const c = chestAt(gs[0].a, t).lerp(chestAt(gs[1].a, t), 0.5);
		const pl = placeAt(gs[0].a, t);
		return c.add(v3(Math.sin(pl.facing) * 0.45, -0.45, Math.cos(pl.facing) * 0.45));
	};
	const Fx: React.FC<FxProps> = ({t}) => <Anchor3 t={t} charges={1} at={anchorAt(t)} />;
	const gone = (_id: string, t: number, a: Actor) => placeAt(a, t).pos.z > GONE_Z;

	const kh = (t: number) => headAt(kis.a, t);
	const C = v3(0, 0, 25);
	const shots = cuts(b, LEN, [
		// кран: красное небо, внизу строй, на постаменте — двое
		[0, fixed(v3(-14, 3, 46), v3(-8, 11, 30), v3(0, 2, 10), v3(0, 3.5, -14), 50)],
		// снизу: Кислота и 1DEX1 на фоне красного неба
		[4.8, fixed(v3(3.6, 1.6, -9.0), v3(3.3, 1.5, -9.4), v3(0.9, 4.8, -15.8), v3(0.9, 5.0, -15.8), 40)],
		// охранники несут якорь по краю строя
		[
			8.6,
			fn((s) => {
				const a = smooth(anchorAt, s, 0.5);
				return cam(a.clone().add(v3(-4.5, 1.4, 4.8)), a.clone().add(v3(0, 0.3, 0)), 42);
			}),
		],
		// якорь: светится одно деление
		[
			12.8,
			fn((s) => {
				const a = smooth(anchorAt, s, 0.4);
				return cam(a.clone().add(v3(-1.1, 0.7, 1.9)), a, 36);
			}),
		],
		// Кислота смотрит вниз, на якорь
		[SET + 0.4, calmActor(kis.a, [1.4, 0.5, -0.25], [1.25, 0.45, -0.3], 36, -0.05)],
		// 1DEX1 тоже
		[18.6, calmActor(me.a, [1.4, -0.5, -0.2], [1.25, -0.45, -0.25], 36, -0.05)],
		// кинжал в сторону HolyWorld: снизу, спереди
		[POINT - 0.7, fixed(K0.clone().add(v3(1.2, -1.6, 4.2)), K0.clone().add(v3(1.0, -1.5, 3.8)), K0.clone().add(v3(0, 1.8, 0)), K0.clone().add(v3(0, 1.9, 0)), 44)],
		// «Сегодня заберём всё.»
		[SPEAK - 0.3, calmActor(kis.a, [1.5, 0.35, 0.05], [1.35, 0.3, 0.03], 32)],
		// лицо 1DEX1
		[24.4, calmActor(me.a, [1.3, -0.3, 0.05], [1.15, -0.28, 0.03], 32)],
		// кулак сжимается: в нём спрятан светокамень
		[
			FIST - 0.4,
			fn((s) => {
				const h = smooth((x) => handAt(me.a, x, 'L'), s, 0.25);
				return cam(h.clone().add(v3(0.55, 0.15, 0.6)), h, 30);
			}),
		],
		// взмах — на юге раскрывается разлом: из-за спины Кислоты
		[SLASH - 0.5, fn((s, k) => cam(smooth(kh, s, 0.3).add(v3(-0.9, 0.4 + 0.6 * k, -1.8 - 0.8 * k)), v3(0, 14 + 6 * k, RIFT.z), 46))],
		// строй оборачивается, оружие вверх
		[TURN, fixed(v3(-22, 3.5, 18), v3(-21, 4.0, 20), C.clone().add(v3(0, 1.5, -2)), C.clone().add(v3(0, 1.8, 2)), 46)],
		// у земли: бегут мимо камеры к разлому
		[MARCH + 1.0, fixed(v3(6.5, 1.0, 48), v3(6.0, 1.1, 50), v3(-1, 1.5, 34), v3(-2, 2.5, 60), 50)],
		// сверху: армия уходит в разлом, Кислота и 1DEX1 спускаются следом
		[35.6, fn((_s, k) => cam(v3(-26 + 6 * k, 22, -4 + 10 * k), v3(0, 2, 30 + 10 * k), 48))],
	]);
	const mood = (t: number) => WAR(t, {rift: sm(OPEN, OPEN + 3.2, t), pcGone: 1, snow: 0.45, scar: 1});
	return scene('p3-army', LEN, b, {shots, mood, fx: Fx, hide: gone});
})();
