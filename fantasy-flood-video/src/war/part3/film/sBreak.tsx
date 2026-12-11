import React from 'react';
import {mulberry32} from '../../../lib/rng';
import {BOW_AIM, BOW_DOWN, CROUCH} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import type {Flight} from '../../film/fx';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import type {FighterDef} from '../../roster';
import {chestAt} from '../../stage';
import {calmActor, calmPair} from '../calm';
import {RIFT3} from '../extras3';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {BLAST, PC3} from '../world3';
import {BL3, CALM3, FTS, HWS, KIS3, ME3, NORTH, run3} from './common3';
import {Tnt} from './p3kit';
import {pondHoles} from './sWall';

// 9. Прорыв (5:40–6:30). Воин FunTime крадётся вдоль восточной стены и
// поджигает ТНТ. Взрыв (слоу-мо): стена и домик разлетаются блоками, бойцов
// рядом раскидывает. В пролом бегут FunTime, стена щитов на тропе обойдена —
// HolyWorld отступает к площади, потери в слоу-мо. Bloodu бьётся с тремя сразу
// двумя мечами, теряет меч — и достаёт лук SMYRF. Вокруг ПК остаётся кольцо
// из пятнадцати защитников; с севера к нему прорубается Кислота.

const LEN = 38;
const TNT_AT = v3(18.5, 0, -48.5);
const PLACE = 2.1;
const LIT = 2.5;
const BOOM = 6.5;
const RING_R = 5.0;
const BL_FIGHT = v3(-9, 0, 6);
export const BL_END = v3(3.4, 0, 1.0); // раненый Bloodu у ПК (здесь его заломает Кислота)
export const ME_AT = v3(2.0, 0, -2.2);
export const KIS_END = v3(-0.6, 0, -8.4);
const dirOf = (a: number) => v3(Math.sin(a), 0, Math.cos(a));
export const slot = (i: number) => PC3.clone().addScaledVector(dirOf((i / 15) * Math.PI * 2 + 0.2), RING_R);
export const slotFace = (i: number) => (i / 15) * Math.PI * 2 + 0.2;

export const sBreak = (() => {
	const st = new LiveStage();
	st.solid = solid3(false);
	const rnd = mulberry32(909);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 0;
	const ft = () => FTS[j++ % FTS.length];
	const flights: Flight[] = [];

	// ================= герои у ПК (Bloodu пока бьётся на юго-западе)
	const me = st.add(ME3, ME_AT.clone(), faceTo(ME_AT, v3(0, 0, -12)), CALM3);
	me.a.blood = [{t: 0, level: 0.4}];
	st.watch(me, 0, v3(18, 2, -46));
	const BLD: FighterDef = {...BL3, right: 'netherite_sword', left: 'netherite_sword'};
	const bl = st.add(BLD, BL_FIGHT.clone(), NORTH);
	bl.a.blood = [{t: 0, level: 0.4}];

	// ================= сапёр FunTime у восточной стены
	const sap = st.add(ft(), v3(10.5, 0, -45.6), faceTo(v3(10.5, 0, -45.6), TNT_AT));
	st.watch(sap, 0, TNT_AT);
	const SNEAK = {...CROUCH, aRf: 0.3, eR: 0.6};
	sap.key(0.2, SNEAK, 'io');
	run3(sap, 0.3, [[PLACE - 0.3, TNT_AT.clone().add(v3(-1.3, 0, 0.9))]], {per: 0.3, arms: SNEAK, end: SNEAK});
	sap.key(PLACE, {...CROUCH, aRf: 0.9, eR: 0.3, hp: 0.6}, 'io').key(LIT, {...CROUCH, aRf: 1.0, eR: 0.2, hp: 0.65}, 'io');
	st.sound(PLACE, 'step/stone2', 0.8);
	st.sound(LIT, 'fire/ignite', 0.9);
	st.sound(LIT + 0.05, 'random/fuse', 1);
	st.watch(sap, LIT + 0.3, v3(4, 1.5, -40));
	run3(sap, LIT + 0.45, [[5.6, v3(4.5, 0, -39.5)]], {per: 0.19});
	st.blast(sap, BOOM, BLAST, {dist: 2.0});

	// ================= у стены бьются трое на трое: взрыв раскидывает всех
	const near = [v3(14.5, 0, -42.5), v3(17.8, 0, -41.2), v3(21.2, 0, -43.4)].map((c, i) => {
		const pr = st.duo(hw(), ft(), c, 2.6 + i * 0.4);
		st.brawl(pr[0], pr[1], 0, BOOM - 0.3, 900 + i * 3, undefined, {quiet: i > 0});
		return pr;
	});
	// один замечает огонь у стены
	const spot0 = near[1][0];
	st.glance(spot0, 4.0, TNT_AT, 1.0);
	near.forEach(([a, b], i) => {
		st.blast(a, BOOM, BLAST, {dist: 3.2 + i * 0.4, die: i === 1, up: 1.1});
		st.blast(b, BOOM, BLAST, {dist: 3.0 + i * 0.5, die: i !== 2, up: 1.2});
	});
	st.slow(BOOM - 0.1, 2.6, 0.22);
	st.sound(BOOM, 'random/explode1', 1);
	st.sound(BOOM + 0.04, 'random/explode3', 0.8, 0.8);
	for (let i = 0; i < 10; i++) st.sound(BOOM + 0.6 + i * 0.11, `step/stone${(i % 6) + 1}`, 0.5 - i * 0.03);
	st.sound(BOOM + 0.8, 'random/break', 0.6, 0.7);

	// ================= в пролом бегут FunTime (стены и домика у ворот больше нет)
	st.solid = solid3(true);
	const mass: Puppet[] = [];
	for (let i = 0; i < 10; i++) {
		const from = v3(14 + (i % 5) * 2.2 + rnd(), 0, -58 - Math.floor(i / 5) * 2.5);
		const p = st.add(ft(), from, 0);
		const t0 = BOOM + 1.2 + i * 0.22;
		const gate = v3(17 + (i % 4) * 1.2, 0, -48);
		const a = -2.3 + i * 0.12;
		const end = PC3.clone().addScaledVector(dirOf(a), 11 + (i % 3) * 1.3);
		run3(
			p,
			t0,
			[
				[t0 + 2.4, gate],
				[t0 + 6.8 + (i % 3) * 0.4, end],
			],
			{per: 0.19},
		);
		st.watch(p, 0, null);
		st.watch(p, t0 + 7.2, PC3.clone().setY(1.2));
		mass.push(p);
	}
	st.sound(BOOM + 1.5, 'mob/enderdragon/growl2', 0.3);

	// ================= стена щитов обойдена: отступают к ПК
	const defenders: Puppet[] = [];
	const wallMen: Puppet[] = [];
	for (let i = 0; i < 7; i++) wallMen.push(st.add({...hw(), left: 'shield'}, v3(-3 + i, 0, -29.5), NORTH));
	for (let i = 0; i < 5; i++) wallMen.push(st.add(hw(), v3(-2.5 + i * 1.25, 0, -28.25), NORTH));
	const FALL1 = wallMen[6];
	const FALL2 = wallMen[11];
	wallMen.forEach((p, i) => {
		st.watch(p, 0, v3(p.a.pos.x, 1.5, -44));
		st.watch(p, BOOM + 0.4, BLAST);
		const t0 = 10.4 + (i % 4) * 0.18;
		if (p === FALL1 || p === FALL2) {
			const at = p.a.pos.clone().add(v3(1.5, 0, 6 + (i % 3)));
			run3(p, t0, [[t0 + 1.5, at]], {per: 0.2});
			return;
		}
		const s = defenders.length;
		run3(p, t0, [[t0 + 3.6 + (i % 3) * 0.3, slot(s)]], {per: 0.2, face: slotFace(s)});
		st.watch(
			p,
			t0 + 4.4,
			PC3.clone()
				.addScaledVector(dirOf(slotFace(s)), 12)
				.setY(1.4),
		);
		defenders.push(p);
	});
	// погоня: двое из пролома догоняют отстающих (слоу-мо)
	[FALL1, FALL2].forEach((victim, i) => {
		const tk = i ? 14.6 : 13.2;
		const from = victim.a.pos.clone().add(v3(5 - i * 2, 0, -6));
		const p = st.add(ft(), from, faceTo(from, victim.a.pos));
		const vEnd = victim.a.path![victim.a.path!.length - 1].p;
		run3(p, 10.3, [[tk - 0.35, vEnd.clone().add(v3(0.6, 0, -1.5))]], {per: 0.19});
		st.watch(p, 0, victim);
		st.face(victim, tk - 1.1, p);
		st.kill(p, victim, tk, {fall: i ? 'fwd' : 'side', slow: 1.3, crit: true});
	});
	// остальные места в кольце — те, кто уже стоял у ПК
	while (defenders.length < 15) {
		const s = defenders.length;
		const p = st.add(hw(), slot(s), slotFace(s));
		st.watch(p, 0, slot(s).multiplyScalar(2.4).setY(1.4));
		defenders.push(p);
	}

	// ================= Bloodu против троих: два меча, потом лук SMYRF
	const trio = [
		[-11.5, 3.6],
		[-6.6, 3.2],
		[-9.2, 9.0],
	].map(([x, z]) => {
		const pos = v3(x, 0, z);
		const p = st.add(ft(), pos, faceTo(pos, BL_FIGHT));
		st.watch(p, 0, bl);
		return p;
	});
	const [fa, fb, fc] = trio;
	st.face(bl, 15.6, fa);
	fa.hold(15.6).step(0.6);
	st.clash(fa, bl, 16.6, {style: 'h', big: true});
	st.face(bl, 17.0, fb);
	st.hit(bl, fb, 17.6, {style: 'o'});
	st.face(bl, 18.1, fa);
	st.kill(bl, fa, 18.7, {style: 'h', fall: 'back', crit: true});
	st.face(bl, 19.1, fb);
	st.block(fb, bl, 19.6, {style: 'h'});
	st.kill(bl, fb, 20.4, {style: 'thrust', fall: 'fwd', slow: 1.1});
	st.face(bl, 20.8, fc);
	fc.hold(20.4).step(0.8);
	st.disarm(fc, bl, 21.3, {side: 1});
	// бросает второй меч — в руке лук SMYRF
	bl.a.swaps = [{t: 21.85, left: 'bow', right: null}];
	st.sound(21.85, 'item/armor/equip_leather2', 0.7);
	bl.hold(21.9)
		.key(22.3, BOW_AIM, 'io')
		.key(22.6, {...BOW_AIM, aRf: 1.35, eR: 0.3}, 'out')
		.key(22.9, BOW_AIM, 'io');
	const arrowAt = (from: Puppet, to: Puppet, t0: number, t1: number, fall: 'back' | 'side' | 'fwd') => {
		st.sound(t0, 'random/bow', 0.9);
		st.sound(t1, 'random/bowhit2', 0.9);
		st.burst(() => {
			flights.push({kind: 'arrow', t0, t1, from: chestAt(from.a, t0).add(v3(0, 0.3, 0)), to: chestAt(to.a, t1), arc: 0.15, stay: 8});
			return [];
		});
		st.die(to, t1, fall);
		to.hit(t1);
		st.bleed(to, t1, 0.5);
		st.shove(to, t1, from, 1.3);
	};
	arrowAt(bl, fc, 22.6, 22.72, 'back');
	// ещё двое бегут на него — две стрелы
	const late = [v3(-18, 0, -3), v3(-19.5, 0, 9)].map((from, i) => {
		const p = st.add(ft(), from, faceTo(from, BL_FIGHT));
		run3(p, 22.4 + i * 0.4, [[25.2 + i * 0.9, BL_FIGHT.clone().lerp(from, 0.45)]], {per: 0.19});
		st.watch(p, 0, bl);
		return p;
	});
	st.face(bl, 23.4, late[0]);
	bl.hold(23.6)
		.key(23.9, BOW_AIM, 'io')
		.key(24.2, {...BOW_AIM, aRf: 1.35, eR: 0.3}, 'out')
		.key(24.5, BOW_AIM, 'io');
	arrowAt(bl, late[0], 24.2, 24.45, 'side');
	st.face(bl, 24.7, late[1]);
	bl.hold(24.9)
		.key(25.2, BOW_AIM, 'io')
		.key(25.5, {...BOW_AIM, aRf: 1.35, eR: 0.3}, 'out')
		.key(25.8, BOW_AIM, 'io');
	arrowAt(bl, late[1], 25.5, 25.72, 'back');
	bl.key(26.2, BOW_DOWN, 'io');
	st.bleed(bl, 17.0, 0.1);
	// раненый — к ПК, в кольцо
	st.face(bl, 26.4, null);
	st.watch(bl, 26.4, PC3.clone().setY(1.2));
	run3(bl, 26.6, [[29.4, BL_END]], {per: 0.22, end: BOW_DOWN, face: faceTo(BL_END, v3(0, 0, -12))});
	st.watch(bl, 29.6, v3(0, 1.5, -12));

	// ================= FunTime стягиваются вокруг кольца
	for (let i = 0; i < 26; i++) {
		const a = (i / 26) * Math.PI * 2 + rnd() * 0.15;
		if (Math.abs(a - Math.PI) < 0.25 || Math.abs(a + Math.PI) < 0.25) continue; // север — Кислота
		const r1 = 9.5 + (i % 3) * 1.4 + rnd();
		const from = PC3.clone().addScaledVector(dirOf(a), r1 + 9 + rnd() * 5);
		if (Math.abs(from.x - RIFT3.x) < 5 && Math.abs(from.z - RIFT3.z) < 4) continue;
		const p = st.add(ft(), from, a + Math.PI);
		const t0 = 18 + rnd() * 7;
		run3(p, t0, [[t0 + 3.2, PC3.clone().addScaledVector(dirOf(a), r1)]], {per: 0.2, face: a + Math.PI});
		st.watch(p, 0, PC3.clone().setY(1.2));
		mass.push(p);
	}

	// ================= Кислота прорубается с севера
	const kis = st.add(KIS3, v3(0.4, 0, -14.2), 0);
	kis.a.blood = [{t: 0, level: 0.45}];
	const hk = st.add(hw(), v3(0.2, 0, -11.6), NORTH);
	st.face(kis, 0, hk).face(hk, 0, kis);
	st.brawl(kis, hk, 27.0, 33.4, 931, undefined, {quiet: true});
	st.behead(kis, hk, 33.7, {slow: 1.2});
	st.watch(kis, 34.4, bl);
	st.track(kis, 34.4, bl);
	run3(kis, 34.8, [[37.6, KIS_END]], {per: 0.28, face: faceTo(KIS_END, BL_END)});

	// павшие по площади
	for (let i = 0; i < 9; i++) {
		const a = rnd() * Math.PI * 2;
		const c = PC3.clone().addScaledVector(dirOf(a), 7.5 + rnd() * 9);
		if (Math.abs(c.x - RIFT3.x) < 5 && Math.abs(c.z - RIFT3.z) < 4) continue;
		st.corpse(i % 3 === 0 ? hw() : ft(), c, rnd() * 6, i % 2 ? 'back' : 'fwd');
	}

	st.sound(0.05, 'ambient/nether/soulsand_valley/wind2', 0.3);
	for (let t = 0.3, i = 0; t < LEN; t += 0.8 + (i % 3) * 0.3, i++) st.sound(t, `item/armor/equip_netherite${(i % 4) + 1}`, 0.07);
	for (let t = 0.3, i = 0; t < PLACE - 0.3; t += 0.3, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.15);

	const b = st.build(LEN + 4);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const T = TNT_AT;
	const shots = cuts(b, LENF, [
		// вдоль стены: сапёр крадётся с ТНТ
		[0, fixed(v3(8.6, 1.3, -43.2), v3(9.4, 1.25, -43.9), v3(16, 0.8, -47.5), v3(18, 0.6, -48.4), 40)],
		// ТНТ у стены: поджёг — мигает
		[PLACE - 0.1, fixed(T.clone().add(v3(1.6, 0.75, 3.0)), T.clone().add(v3(1.4, 0.7, 2.8)), T.clone().add(v3(-0.4, 0.45, 0)), T.clone().add(v3(-0.4, 0.5, 0)), 38)],
		// рядом бьются: один замечает огонь
		[3.3, calmPair(near[1][0].a, near[1][1].a, {from: [0.4, -3.2, 0.4], to: [0.5, -3.0, 0.35], fov: 42})],
		// общий план: стена, домик, мигает ТНТ — взрыв (слоу-мо)
		[5.0, fixed(v3(4.5, 3.6, -32), v3(5.2, 3.8, -32.8), v3(18, 2, -48), v3(18, 3, -49), 46)],
		// в пролом бегут FunTime
		[BOOM + 2.0, fixed(v3(11.5, 1.0, -36), v3(12, 1.1, -36.6), v3(19, 2, -50), v3(18, 1.3, -45), 44)],
		// стена щитов: оглядываются на пролом
		[10.0, fixed(v3(-6.5, 1.7, -22.5), v3(-6.2, 1.7, -23.0), v3(0, 1.3, -29.5), v3(1, 1.3, -29.5), 40)],
		// сверху: отступают к ПК
		[11.4, fn((_s, kk) => cam(v3(14 - 4 * kk, 12, -8), v3(2, 0.5, -24 + 6 * kk), 50))],
		// потери — в слоу-мо
		[12.8, calmActor(FALL1.a, [-0.5, -3.4, 0.3], [-0.3, -3.2, 0.25], 44)],
		[14.3, calmActor(FALL2.a, [-0.5, -3.4, 0.3], [-0.3, -3.2, 0.25], 44)],
		// Bloodu против троих
		[15.4, fixed(v3(-2.5, 1.9, 11.5), v3(-3.0, 1.8, 11.0), BL_FIGHT.clone().setY(1.2), BL_FIGHT.clone().setY(1.2), 42)],
		[17.0, calmActor(bl.a, [1.6, 0.8, 0.1], [1.4, 0.7, 0.08], 40)],
		[18.3, calmPair(bl.a, fa.a, {from: [0.2, 4.0, 0.6], to: [0.3, 3.8, 0.55], fov: 44})],
		[19.3, calmPair(bl.a, fb.a, {from: [-2.6, 0.9, 0.5], to: [-2.4, 0.8, 0.45], fov: 40, lookK: 0.6})],
		// выбили меч
		[20.9, calmPair(fc.a, bl.a, {from: [-0.3, -3.6, 0.5], to: [-0.2, -3.4, 0.45], fov: 42, lookK: 0.6})],
		// лук SMYRF — в упор
		[21.8, calmActor(bl.a, [0.6, -2.8, 0.35], [0.5, -2.6, 0.3], 42)],
		// ещё двое — две стрелы
		[23.4, fixed(BL_FIGHT.clone().add(v3(2.2, 1.7, 1.0)), BL_FIGHT.clone().add(v3(2.0, 1.6, 0.8)), v3(-17, 1, 2), v3(-17, 1, 5), 44)],
		// раненый Bloodu идёт к ПК
		[26.3, fixed(v3(-9, 1.6, -2.5), v3(-8.5, 1.6, -2.0), BL_FIGHT.clone().setY(1.2), BL_END.clone().setY(1.2), 40)],
		// сверху: маленькое бирюзовое кольцо в чёрно-красной толпе
		[29.0, fn((_s, kk) => cam(v3(2, 24 - 3 * kk, 14 - 2 * kk), v3(0, 0, -1), 50))],
		// изнутри кольца: спины наших, за ними FunTime
		[31.2, fixed(v3(1.2, 1.2, 1.8), v3(0.9, 1.25, 1.6), v3(0, 1.2, -12), v3(-1, 1.2, -12), 46)],
		// с севера: Кислота прорубается к кольцу
		[32.6, calmPair(kis.a, hk.a, {from: [0.2, 3.6, 0.6], to: [0.3, 3.4, 0.55], fov: 42, lookK: 0.5})],
		// Кислота смотрит на Bloodu
		[34.5, calmActor(kis.a, [1.6, 0.4, 0.1], [1.4, 0.35, 0.08], 38)],
		// Bloodu — у ПК, в крови
		[36.4, calmActor(bl.a, [1.5, 0.5, 0.1], [1.35, 0.45, 0.08], 38)],
	]);
	const Fx: React.FC<FxProps> = ({t}) => (t >= PLACE ? <Tnt at={TNT_AT} t={t} lit={LIT} boom={BOOM} /> : null);
	const spawn3 = (t: number) => ({pc: 1, rift: 1, dark: 0.45, red: 0.4, snow: 0.4, anchor: 1, crack: 1, holes: pondHoles(), blast: t - BOOM});
	return scene('p3-break', LENF, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3, flights, fx: Fx});
})();
