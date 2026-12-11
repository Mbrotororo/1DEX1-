import React from 'react';
import {mulberry32} from '../../../lib/rng';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, sm, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {PANT} from '../../part2/sStorm';
import {headAt, type Actor} from '../../stage';
import {P3_HOLYWORLD} from '../army';
import {calmActor, smooth} from '../calm';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {BELL, PC3} from '../world3';
import {BL3, CALM3, NORTH, SOUTH, walk3} from './common3';
import {TpBeams, arrived, type Beam} from './p3kit';

// 4. Сбор HolyWorld (2:00–2:40). По всему спавну бьют бело-бирюзовые лучи
// телепорта — игроки приходят на колокол через /spawn: сначала по одному, потом
// десятками. Строятся перед Bloodu, камера с высоты облетает строй.
// «Они придут за ПК.» Bloodu поднимает лук SMYRF — строй поднимает оружие.

const LEN = 40;
const SPEAK = 31.2;
const RAISE = 34.2;
// строй: ряды по 7 к югу от ПК, лицом к Bloodu (на север)
export const RANK = (i: number) => {
	const r = Math.floor(i / 7);
	const c = i % 7;
	return v3((c - 3) * 2.0 + (r % 2 ? 0.5 : 0), 0, 6.2 + r * 1.9);
};
export const BL_SPOT = v3(0, 0, 2.5);

// оружие вверх: правой (меч, топор, булава) или левой (лук)
const RAISE_R = {...CALM3, hp: -0.15, aRf: 2.75, aRo: 0.12, eR: 0.08, wpR: 1.2};
const RAISE_L = {...CALM3, hp: -0.15, aLf: 2.75, aLo: 0.12, eL: 0.08, wpL: 1.2};

export const sGather = (() => {
	const st = new LiveStage();
	st.solid = solid3(false);
	const bl = st.add(BL3, v3(BELL.x, 0, BELL.z + 1.05), NORTH, PANT);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.5}];

	// ---- лучи: время и место прихода каждого
	const rnd = mulberry32(404);
	const defs = P3_HOLYWORLD.slice(1);
	const n = defs.length;
	// моменты: сначала редко, потом всё гуще
	const times = defs.map((_, i) => {
		const u = i / (n - 1);
		return 1.6 + 17.5 * (1 - (1 - u) ** 2.2) * 0.98 + rnd() * 0.25;
	});
	times.sort((a, b) => a - b);
	const beams: Beam[] = [];
	const hw: {p: Puppet; tb: number}[] = [];
	// кто куда встанет: первые ряды — присланные скины (по порядку)
	defs.forEach((def, i) => {
		const spot = RANK(i);
		const tb = times[(i * 17) % n];
		const far = Math.max(3, 26 - tb * 1.1);
		const a = rnd() * Math.PI * 2;
		let at = spot.clone().add(v3(Math.cos(a) * far, 0, Math.sin(a) * far * 0.8));
		at.x = Math.max(-27, Math.min(27, at.x));
		at.z = Math.max(-23, Math.min(24, at.z));
		if (at.distanceTo(PC3) < 3.5 || at.distanceTo(BELL) < 2.5) at = spot.clone().add(v3(2.5, 0, 3));
		const p = st.add(def, at.clone(), faceTo(at, PC3), CALM3);
		beams.push({t: tb, pos: at.clone()});
		// оглядывается, потом идёт в строй
		st.watch(p, tb + 0.3, PC3.clone().setY(1.5));
		const t0 = tb + 0.8 + rnd() * 0.5;
		const dur = Math.max(1.2, at.distanceTo(spot) / 2.8);
		walk3(p, t0, [[t0 + dur, spot]], {arms: CALM3, face: NORTH});
		st.watch(p, t0 + dur + 0.3, bl);
		hw.push({p, tb});
		if (i % 2 === 0 || tb < 8) st.sound(tb, i % 2 ? 'mob/endermen/portal2' : 'mob/endermen/portal', tb < 8 ? 0.45 : 0.18, 1.1 + (i % 4) * 0.06);
	});
	st.sound(1.6, 'block/beacon/power1', 0.4, 1.4);

	// ---- Bloodu: смотрит на лучи, идёт к ПК, встаёт перед строем
	st.watch(bl, 1.0, beams[0].pos.clone().setY(1.5));
	st.watch(bl, 6.0, beams[Math.floor(n / 4)].pos.clone().setY(1.5));
	walk3(bl, 17.0, [[20.0, BL_SPOT]], {arms: PANT, face: SOUTH});
	for (let t = 17.2, i = 0; t < 20; t += 0.36, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.4);
	st.watch(bl, 20.2, RANK(24).setY(1.6));
	st.watch(bl, 30.6, RANK(3).setY(1.6));
	// поднимает лук — строй поднимает оружие
	bl.hold(RAISE - 0.5)
		.key(RAISE, {...PANT, ...RAISE_L, lean: 0.05}, 'out')
		.hold(RAISE + 3.2)
		.key(RAISE + 4.0, PANT, 'io');
	st.watch(bl, RAISE - 0.3, v3(0, 6, 20));
	hw.forEach(({p}, i) => {
		const tr = RAISE + 0.25 + (i % 7) * 0.03 + Math.floor(i / 7) * 0.05;
		const pose = p.a.def.left === 'bow' && !p.a.def.right ? RAISE_L : RAISE_R;
		p.hold(tr - 0.35)
			.key(tr, pose, 'out')
			.hold(tr + 2.8)
			.key(tr + 3.5, CALM3, 'io');
	});
	for (let i = 0; i < 8; i++) st.sound(RAISE + 0.3 + i * 0.05, `item/armor/equip_netherite${(i % 4) + 1}`, 0.5);
	st.sound(RAISE + 0.35, 'random/anvil_land', 0.15, 1.6);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind1', 0.25);
	const b = st.build(LEN);

	const Fx: React.FC<FxProps> = ({t}) => <TpBeams t={t} beams={beams} />;
	const hidden = new Map(hw.map(({p, tb}) => [p.a, tb]));
	const hide = (_id: string, t: number, a: Actor) => {
		const tb = hidden.get(a);
		return tb !== undefined && !arrived(tb, t);
	};

	const hd = (t: number) => headAt(bl.a, t);
	const C = v3(0, 0, 11);
	const first = beams.reduce((x, y) => (y.t < x.t ? y : x));
	const shots = cuts(b, LEN, [
		// Bloodu у колокола: где-то на площади бьёт первый луч
		[0, fixed(v3(BELL.x + 2.4, 1.9, BELL.z - 2.6), v3(BELL.x + 2.2, 1.9, BELL.z - 2.3), first.pos.clone().setY(2.5), first.pos.clone().setY(1.8), 46)],
		// первый пришедший: оглядывается
		[first.t + 0.6, fixed(first.pos.clone().add(v3(2.2, 1.6, 2.6)), first.pos.clone().add(v3(1.9, 1.6, 2.3)), first.pos.clone().setY(1.5), first.pos.clone().setY(1.5), 40)],
		// Bloodu смотрит
		[first.t + 3.0, calmActor(bl.a, [1.6, 0.5, 0.1], [1.45, 0.45, 0.08], 36)],
		// с высоты: лучи по всему спавну
		[7.6, fixed(v3(-30, 24, 30), v3(-24, 22, 26), v3(0, 0, -2), v3(2, 0, 2), 52)],
		// у земли: лучи бьют рядом, свои идут мимо в строй
		[11.8, fixed(v3(9, 1.2, 15), v3(7, 1.3, 13.5), v3(-6, 2.2, 4), v3(-8, 2.0, 6), 50)],
		// десятками
		[15.6, fixed(v3(22, 30, -24), v3(18, 28, -20), v3(0, 0, 6), v3(0, 0, 8), 56)],
		// Bloodu идёт к ПК, за ним строится строй
		[17.6, fn((s) => cam(smooth(hd, s, 0.6).add(v3(-3.2, 0.6, -3.6)), smooth(hd, s, 0.6).add(v3(0.5, -0.2, 2)), 44))],
		// облёт строя с высоты
		[
			22.0,
			fn((_s, k) => {
				const a = -0.9 + 1.9 * sm(0, 1, k);
				return cam(C.clone().add(v3(Math.sin(a) * 22, 15 - 4 * k, Math.cos(a) * 22)), C.clone().add(v3(0, 0, -3)), 46); // ближе: не сквозь статую лисы
			}),
		],
		// «Они придут за ПК.»
		[SPEAK - 0.6, calmActor(bl.a, [1.7, -0.45, 0.1], [1.5, -0.4, 0.06], 34)],
		// поднимает лук
		[RAISE - 0.8, fixed(BL_SPOT.clone().add(v3(2.4, 0.7, 2.9)), BL_SPOT.clone().add(v3(2.2, 0.65, 2.7)), BL_SPOT.clone().add(v3(0, 1.9, 0)), BL_SPOT.clone().add(v3(0, 2.4, 0)), 48)],
		// строй поднимает оружие: из-за спины Bloodu
		[RAISE + 0.3, fixed(BL_SPOT.clone().add(v3(-1.2, 2.6, -2.8)), BL_SPOT.clone().add(v3(-1.0, 3.2, -3.4)), C.clone().add(v3(0, 1.5, 0)), C.clone().add(v3(0, 1.8, 0)), 50)],
		// кран вверх: строй вокруг ПК
		[37.4, fn((_s, k) => cam(v3(0, 3 + 14 * sm(0, 1, k), 26 + 6 * k), C.clone().add(v3(0, 0, -6)), 50))],
	]);
	const spawn3 = (): {pc: number; snow: number; dark: number} => ({pc: 1, snow: 0.3, dark: 0.12});
	return scene('p3-gather', LEN, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3, fx: Fx, hide});
})();
