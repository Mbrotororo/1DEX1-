import React from 'react';
import * as THREE from 'three';
import {mulberry32} from '../../../lib/rng';
import {BOW_DOWN, KNEEL} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {calmActor, smooth} from '../calm';
import {headAt} from '../../stage';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {CRATER, HILL, PC3, SLOPE_DIR, blockY3, footY3, slopeAt} from '../world3';
import {BL3, CALM3, FTS, HWS, climb3, run3} from './common3';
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
C.y = blockY3(C.x, C.z, true);
const SWORD_AT = C.clone()
	.addScaledVector(SLOPE_DIR, -0.7)
	.add(v3(0.5, 0, 0));
SWORD_AT.y = blockY3(SWORD_AT.x, SWORD_AT.z, true);
const DAGGER_AT = C.clone()
	.addScaledVector(SLOPE_DIR, -0.5)
	.add(v3(-0.6, 0, 0.2));
DAGGER_AT.y = blockY3(DAGGER_AT.x, DAGGER_AT.z, true);
const PICK_SWORD = 14.6;
const PICK_DAGGER = 15.4;
const KNEEL_T = 19.0;
const on = (p: THREE.Vector3) => p.setY(footY3(p.x, p.z, true));

// шагом по рельефу (с воронкой): точки пути через ~1.5 м
export const sCrater = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);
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
		const away = v3(at.x + 30 + (i >= 4 ? 2.6 : 0), 0, at.z + 40 + rnd() * 10); // ряды не сбегаются в одну точку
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
	// по склону и вниз в воронку — с блока на блок
	climb3(
		bl,
		2.6,
		[
			[8.2, RIM],
			[13.4, on(SWORD_AT.clone().addScaledVector(SLOPE_DIR, -0.9))],
		],
		{arms: BOW_DOWN, walk: true, crater: true, end: BOW_DOWN},
	);
	st.watch(bl, 2.6, RIM.clone().setY(RIM.y + 1));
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
	for (let t = 2.8, i = 0; t < 13.4; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);

	st.sound(0.05, 'ambient/nether/soulsand_valley/wind1', 0.5);
	st.sound(8.0, 'ambient/nether/soulsand_valley/wind3', 0.45);
	st.sound(15.0, 'ambient/nether/soulsand_valley/wind1', 0.4);
	st.sound(0.3, 'fire/fire', 0.35);

	const b = st.build(LEN + 3);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const up = (p: THREE.Vector3, y: number) => p.clone().setY(p.y + y);
	// точка камеры: не ниже снега и ступенек воронки под ней
	const eye = (p: THREE.Vector3, y: number) => p.clone().setY(Math.max(p.y + y, footY3(p.x, p.z, true, 0.3) + 0.45));
	// склон воронки не должен закрывать то, на что смотрит камера: поднять камеру, пока луч не станет чистым
	const seen = (a: THREE.Vector3, b: THREE.Vector3) => {
		const d = b.clone().sub(a);
		const D = d.length();
		d.divideScalar(D);
		for (let r = 0; r < D - 1.5; r += 0.2) if (a.y + d.y * r < footY3(a.x + d.x * r, a.z + d.z * r, true, 0.3) + 0.3) return false;
		return true;
	};
	const clear = (c: THREE.Vector3, look: THREE.Vector3) => {
		const p = c.clone();
		for (let i = 0; i < 48 && !seen(p, look); i++) p.y += 0.25;
		return p;
	};
	// он поднимается по склону прямо на камеру: камера впереди по его ходу, на земле, склон не загораживает
	const hd = (s: number) => headAt(bl.a, s);
	const upDir = hd(9.6).sub(hd(7.6)).setY(0).normalize();
	let UP_CAM = eye(on(hd(9.6).addScaledVector(upDir, 2.8)), 1.6);
	for (const s of [7.6, 8.1, 8.6, 9.1, 9.6]) UP_CAM = clear(UP_CAM, hd(s));
	const see = (a0: THREE.Vector3, a1: THREE.Vector3, l0: THREE.Vector3, l1: THREE.Vector3, fov: number) => fixed(clear(a0, l0), clear(a1, l1), l0, l1, fov);
	const shots = cuts(b, LENF, [
		// снег с пеплом; FunTime бросают оружие
		[0, fixed(v3(6, 2.4, -2), v3(6.4, 2.5, -2.6), v3(18, 1.4, -18), v3(19, 1.6, -19), 44)],
		[2.0, calmActor(flee[1].a, [3.2, 1.0, 0.4], [2.9, 0.9, 0.35], 42)],
		// бегут в лес
		[3.6, fixed(v3(22, 2.2, -8), v3(22.4, 2.3, -7.4), v3(26, 1.2, -6), v3(34, 1.2, 8), 48)],
		// Bloodu поднимается по склону
		[5.2, fn((_s, kk) => cam(up(slopeAt(0.12, 1.6), 2.2 + kk), up(slopeAt(0.5), 1.5), 44))],
		// с края воронки: он идёт на камеру
		[7.6, fn((s) => cam(UP_CAM, smooth(hd, s, 0.5).add(v3(0, -0.25, 0)), 40))],
		// воронка: дым, пепел, искр нет
		[9.6, see(up(C.clone().addScaledVector(SLOPE_DIR, -CRATER.r - 3), 7), up(C.clone().addScaledVector(SLOPE_DIR, -CRATER.r - 2), 7.5), up(C, 0.5), up(C, 0.2), 50)],
		// на дне крутятся два предмета
		[11.6, see(eye(SWORD_AT.clone().addScaledVector(SLOPE_DIR, -2.2), 0.9), eye(SWORD_AT.clone().addScaledVector(SLOPE_DIR, -1.9), 0.8), up(SWORD_AT, 0.3), up(SWORD_AT, 0.35), 34)],
		// поднимает
		[13.6, calmActor(bl.a, [1.7, 0.6, 0.3], [1.5, 0.55, 0.25], 40)],
		// «Ты вернулся…»
		[CRATER_SAY - 0.4, calmActor(bl.a, [1.2, 0.25, 0.05], [1.1, 0.2, 0.04], 32)],
		// на колено — дым над воронкой
		[
			18.6,
			see(
				eye(
					C.clone()
						.addScaledVector(SLOPE_DIR, -5.5)
						.add(v3(2, 0, 0)),
					0.6,
				),
				eye(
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
		[21.0, fn((_s, kk) => cam(clear(eye(C.clone().addScaledVector(SLOPE_DIR, -8), 3 + 9 * kk), up(C, 0.5)), up(C, 0.5), 46))],
	]);
	const Fx: React.FC<FxProps> = ({t, assets}) => (
		<>
			<FloatItem id="goated" at={SWORD_AT} t={t} scale={0.045} assets={assets} k={t < PICK_SWORD ? 1 : 0} />
			<FloatItem id="dagger" at={DAGGER_AT} t={t} scale={0.045} assets={assets} phase={1.7} k={t < PICK_DAGGER ? 1 : 0} />
		</>
	);
	return scene('p3-crater', LENF, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3: () => ({pc: 1, blast: 60, boom: 60, snow: 0.6, ash: 0.8, smoke: 0.7, crack: 1}), fx: Fx});
})();
