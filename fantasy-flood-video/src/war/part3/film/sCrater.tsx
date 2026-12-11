import React from 'react';
import * as THREE from 'three';
import {mulberry32} from '../../../lib/rng';
import {BOW_DOWN, KNEEL} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type FxProps} from '../../film/scene';
import {DAY, walkPath} from '../../part2/common';
import {calmActor} from '../calm';
import {LiveStage} from '../live';
import {CRATER, HILL, PC3, SLOPE_DIR, groundY3, slopeAt} from '../world3';
import {BL3, CALM3, FTS, HWS, run3} from './common3';
import {FloatItem} from './p3kit';

// 15. Воронка (9:20–9:45). С неба вперемешку падают снег и пепел. Последние
// воины FunTime бросают оружие и бегут в лес. Bloodu поднимается на холм: на
// месте вершины — воронка, фиолетовых искр нигде нет. На дне над снегом
// крутятся и покачиваются два выпавших предмета, как в игре: зачарованный меч
// 1DEX1 и кинжал Дедлонели. Bloodu поднимает их. «Ты вернулся…» — и опускается
// на колено, как у Дедлонели во второй части.

const LEN = 23;
export const CRATER_SAY = 16.6; // «Ты вернулся…»
const C = v3(HILL.x + 0.5, 0, HILL.z + 0.5);
C.y = groundY3(C.x, C.z, true);
const SWORD_AT = C.clone()
	.addScaledVector(SLOPE_DIR, -0.7)
	.add(v3(0.5, 0, 0));
const DAGGER_AT = C.clone()
	.addScaledVector(SLOPE_DIR, -0.5)
	.add(v3(-0.6, 0, 0.2));
const PICK_SWORD = 14.6;
const PICK_DAGGER = 15.4;
const KNEEL_T = 19.0;
const on = (p: THREE.Vector3) => p.setY(groundY3(p.x, p.z, true));

// шагом по рельефу (с воронкой): точки пути через ~1.5 м
const walk3 = (p: Puppet, t0: number, pts: [number, THREE.Vector3][], o: {face?: number; arms?: typeof CALM3} = {}) => {
	let from = p.a.path ? p.a.path[p.a.path.length - 1].p.clone() : p.a.pos.clone();
	let tp = t0;
	const out: [number, THREE.Vector3][] = [];
	for (const [t, q] of pts) {
		const n = Math.max(1, Math.ceil(from.distanceTo(q) / 1.5));
		for (let i = 1; i <= n; i++) out.push([tp + ((t - tp) * i) / n, on(from.clone().lerp(q, i / n))]);
		from = q.clone();
		tp = t;
	}
	walkPath(p, t0, out, o);
};

export const sCrater = (() => {
	const st = new LiveStage();
	const rnd = mulberry32(1501);

	// ================= последние FunTime бросают оружие и бегут в лес
	const flee: Puppet[] = [];
	for (let i = 0; i < 8; i++) {
		const at = v3(14 + (i % 4) * 3.2 + rnd(), 0, -14 - Math.floor(i / 4) * 4 + rnd());
		const p = st.add(FTS[(i * 5 + 3) % FTS.length], at, faceTo(at, C));
		st.watch(p, 0, C.clone().setY(C.y + 6));
		const td = 1.2 + i * 0.25;
		p.a.drop = {t: td};
		st.sound(td + 0.4, `dig/snow${(i % 4) + 1}`, 0.25);
		p.hold(td - 0.2);
		st.watch(p, td + 0.3, null);
		const away = v3(at.x + 30, 0, at.z + 40 + rnd() * 10);
		run3(p, td + 0.5, [[td + 7.5, away]], {per: 0.19});
		flee.push(p);
	}
	// выжившие HolyWorld у ПК смотрят им вслед
	for (let i = 0; i < 6; i++) {
		const at = PC3.clone().add(v3(Math.sin(i * 1.1) * 5, 0, Math.cos(i * 1.1) * 5));
		const p = st.add(HWS[(i * 3 + 2) % HWS.length], at, faceTo(at, C));
		st.watch(p, 0, C.clone().setY(C.y + 6));
	}

	// ================= Bloodu поднимается на холм и спускается в воронку
	const B0 = slopeAt(0.22);
	const bl = st.add(BL3, B0, faceTo(B0, C), BOW_DOWN);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.6}];
	const rimK = 1 - (CRATER.r + 1.5) / HILL.r;
	const RIM = on(slopeAt(rimK));
	walk3(
		bl,
		3.8,
		[
			[9.4, RIM],
			[13.4, on(SWORD_AT.clone().addScaledVector(SLOPE_DIR, -0.9))],
		],
		{arms: BOW_DOWN},
	);
	st.watch(bl, 3.8, RIM.clone().setY(RIM.y + 1));
	st.watch(bl, 9.2, C.clone().setY(C.y + 0.4));
	// поднимает меч, потом кинжал
	bl.hold(13.8)
		.key(14.3, {...KNEEL, aRf: 0.9, eR: 0.2}, 'io')
		.key(PICK_SWORD + 0.2, {...KNEEL, aRf: 0.5, eR: 0.5}, 'io')
		.key(PICK_DAGGER - 0.2, {...KNEEL, aLf: 0.9, eL: 0.2, aRf: 0.3}, 'io')
		.key(PICK_DAGGER + 0.3, {...KNEEL, aLf: 0.4, eL: 0.5, aRf: 0.3}, 'io')
		.key(16.0, {...CALM3, aRf: 0.6, eR: 0.5, aLf: 0.6, eL: 0.5}, 'io');
	bl.a.swaps.push({t: PICK_SWORD, right: 'goated'}, {t: PICK_DAGGER, left: 'dagger'});
	st.watch(bl, 13.6, SWORD_AT);
	st.watch(bl, PICK_SWORD + 0.2, DAGGER_AT);
	st.watch(bl, 16.0, C.clone().setY(C.y + 4));
	st.sound(PICK_SWORD, 'random/pop', 0.6);
	st.sound(PICK_DAGGER, 'random/pop', 0.6, 1.1);
	// «Ты вернулся…» — и на колено
	bl.hold(CRATER_SAY - 0.3)
		.key(CRATER_SAY + 0.4, {...CALM3, hp: 0.25, aRf: 0.6, eR: 0.5, aLf: 0.6, eL: 0.5}, 'io')
		.key(KNEEL_T, {...KNEEL, hp: 0.45, aRf: 0.3, eR: 0.4, aLf: 0.3, eL: 0.4}, 'io');
	for (let t = 4.0, i = 0; t < 13.4; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);

	st.sound(0.05, 'ambient/nether/soulsand_valley/wind1', 0.5);
	st.sound(8.0, 'ambient/nether/soulsand_valley/wind3', 0.45);
	st.sound(15.0, 'ambient/nether/soulsand_valley/wind1', 0.4);
	st.sound(0.3, 'fire/fire', 0.35);

	const b = st.build(LEN + 3);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const up = (p: THREE.Vector3, y: number) => p.clone().setY(p.y + y);
	const shots = cuts(b, LENF, [
		// снег с пеплом; FunTime бросают оружие
		[0, fixed(v3(6, 2.4, -2), v3(6.4, 2.5, -2.6), v3(18, 1.4, -18), v3(19, 1.6, -19), 44)],
		[2.0, calmActor(flee[1].a, [1.8, 0.6, 0.1], [1.6, 0.55, 0.1], 40)],
		// бегут в лес
		[3.6, fixed(v3(22, 2.2, -8), v3(22.4, 2.3, -7.4), v3(26, 1.2, -6), v3(34, 1.2, 8), 48)],
		// Bloodu поднимается по склону
		[5.2, fn((_s, kk) => cam(up(slopeAt(0.12, 1.6), 2.2 + kk), up(slopeAt(0.5), 1.5), 44))],
		// с края воронки: он идёт на камеру
		[7.6, fixed(up(on(slopeAt(rimK + 0.02, 2.5)), 1.6), up(on(slopeAt(rimK + 0.02, 2.3)), 1.5), up(RIM, -6), up(RIM, 1.4), 40)],
		// воронка: дым, пепел, искр нет
		[9.6, fixed(up(C.clone().addScaledVector(SLOPE_DIR, -CRATER.r - 3), 7), up(C.clone().addScaledVector(SLOPE_DIR, -CRATER.r - 2), 7.5), up(C, 0.5), up(C, 0.2), 50)],
		// на дне крутятся два предмета
		[11.6, fixed(up(SWORD_AT.clone().addScaledVector(SLOPE_DIR, -2.2), 0.9), up(SWORD_AT.clone().addScaledVector(SLOPE_DIR, -1.9), 0.8), up(SWORD_AT, 0.3), up(SWORD_AT, 0.35), 34)],
		// поднимает
		[13.6, calmActor(bl.a, [1.7, 0.6, 0.3], [1.5, 0.55, 0.25], 40)],
		// «Ты вернулся…»
		[CRATER_SAY - 0.4, calmActor(bl.a, [1.2, 0.25, 0.05], [1.1, 0.2, 0.04], 32)],
		// на колено — дым над воронкой
		[
			18.6,
			fixed(
				up(
					C.clone()
						.addScaledVector(SLOPE_DIR, -5.5)
						.add(v3(2, 0, 0)),
					0.6,
				),
				up(
					C.clone()
						.addScaledVector(SLOPE_DIR, -5.2)
						.add(v3(1.8, 0, 0)),
					0.7,
				),
				up(SWORD_AT, 1.0),
				up(SWORD_AT, 0.9),
				40,
			),
		],
		// кран вверх
		[21.0, fn((_s, kk) => cam(up(C.clone().addScaledVector(SLOPE_DIR, -8), 3 + 9 * kk), up(C, 0.5), 46))],
	]);
	const Fx: React.FC<FxProps> = ({t, assets}) => (
		<>
			<FloatItem id="goated" at={SWORD_AT} t={t} scale={0.045} assets={assets} k={t < PICK_SWORD ? 1 : 0} />
			<FloatItem id="dagger" at={DAGGER_AT} t={t} scale={0.045} assets={assets} phase={1.7} k={t < PICK_DAGGER ? 1 : 0} />
		</>
	);
	return scene('p3-crater', LENF, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3: () => ({pc: 1, boom: 60, snow: 0.6, ash: 0.8, smoke: 0.7, crack: 1}), fx: Fx});
})();
