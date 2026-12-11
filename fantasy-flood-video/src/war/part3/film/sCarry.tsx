import React, {useMemo} from 'react';
import * as THREE from 'three';
import {PcBody} from '../../../dance/Pc';
import {radialTexture} from '../../../dance/textures';
import {KNEEL} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import {v3} from '../../film/kit';
import {scene, sm, type FxProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {PANT} from '../../part2/sStorm';
import {headAt, placeAt, weaponSeg} from '../../stage';
import {calmActor, smooth} from '../calm';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {BELL, PC3} from '../world3';
import {BL3, NORTH, follow3, walk3} from './common3';

// 3. Bloodu несёт ПК (1:20–2:00). Bloodu один идёт сквозь метель, по ельнику
// с юга. В руке светится бирюзовый ПК, за спиной — лук SMYRF. Метель стихает,
// впереди спавн HolyWorld — пустой. Bloodu выходит в центр площади и ставит ПК:
// тот вырастает в целый блок, на экране загорается логотип HW. Три удара в колокол.

const LEN = 40;
const PLACE = 24.6; // ПК из руки — на площадь
const GROW = 25.4;
const RINGS = [32.6, 34.3, 36.0];
const ITEM_K = 0.12;
const ITEM_H = 3.9 * ITEM_K;

const CARRY = {...PANT, lean: 0.16, aRf: 0.06, aRo: 0.26, eR: 0.12, wpR: 0};
const PUT = {...KNEEL, lean: 0.45, hp: 0.45, aRf: 0.95, aRo: 0.05, eR: 0.2, wpR: 0};
// бьёт в колокол правой рукой
const RING_UP = {...PANT, lean: 0.02, hp: -0.25, aRf: 2.3, aRo: 0.05, eR: 0.45, wpR: 0};
const RING_HIT = {...PANT, lean: 0.12, hp: -0.2, aRf: 1.55, aRo: 0.02, eR: 0.15, wpR: 0};

export const sCarry = (() => {
	const st = new LiveStage();
	st.solid = solid3(false, false);
	const B0 = v3(9.5, 0, 55);
	const bl = st.add(BL3, B0.clone(), NORTH, CARRY);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.55}];
	const STAND_AT = v3(0.1, 0, 1.45);
	walk3(
		bl,
		0.2,
		[
			[9.0, v3(9.0, 0, 40)],
			[13.0, v3(10.3, 0, 31)], // правее фонаря (8, 29): и он, и камера сбоку проходят мимо столба
			[18.5, v3(3.4, 0, 14)],
			[23.4, STAND_AT],
		],
		{arms: CARRY, face: NORTH},
	);
	for (let t = 0.4, i = 0; t < 23.4; t += 0.36, i++) st.sound(t, `step/snow${(i % 4) + 1}`, t < 10 ? 0.25 : 0.4);
	// ставит ПК
	st.watch(bl, 22.6, PC3.clone().setY(0.2));
	bl.hold(23.8)
		.key(PLACE, PUT, 'io')
		.hold(PLACE + 0.4)
		.key(PLACE + 1.3, CARRY, 'io');
	st.sound(PLACE, 'block/lantern/place1', 0.8);
	st.sound(GROW, 'block/beacon/activate', 0.7);
	st.sound(GROW + 1.6, 'block/beacon/power1', 0.5);
	st.watch(bl, GROW + 0.2, PC3.clone().setY(1.3));
	// к колоколу
	const RING_AT = v3(BELL.x, 0, BELL.z + 1.05);
	walk3(bl, 29.4, [[31.6, RING_AT]], {arms: CARRY, face: NORTH});
	for (let t = 29.6, i = 0; t < 31.6; t += 0.36, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.4);
	st.watch(bl, 29.6, BELL.clone().setY(2.4));
	RINGS.forEach((t, i) => {
		bl.key(t - 0.35, RING_UP, 'io')
			.key(t, RING_HIT, 'in')
			.key(t + 0.6, CARRY, 'io');
		st.sound(t, 'block/bell/bell_use01', 1.0, 1 - i * 0.02);
	});
	st.watch(bl, 37.2, v3(-20, 3, -30));

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.6);
	st.sound(7, 'ambient/nether/soulsand_valley/wind3', 0.55);
	st.sound(14, 'ambient/nether/soulsand_valley/wind1', 0.3);

	const b = st.build(LEN);

	// ПК: в руке — маленький предмет, после PLACE — на площади (вырастает через state.pc)
	const inHand = (t: number) => {
		const pl = placeAt(bl.a, t);
		const fist = weaponSeg(bl.a, t)[0];
		const n = v3(-Math.cos(pl.facing), 0, Math.sin(pl.facing));
		return {pos: fist.addScaledVector(n, 0.05).add(v3(0, 0.04 - ITEM_H, 0)), yaw: pl.facing - Math.PI / 2};
	};
	const itemAt = (t: number) => {
		if (t >= PLACE) return null;
		return inHand(t);
	};
	const Fx: React.FC<FxProps> = ({t, assets, cam: camera}) => {
		const glow = useMemo(() => radialTexture('rgba(90,230,255,1)', 'rgba(40,160,255,0)', 128, 0.25), []);
		const it = itemAt(t);
		if (!it) return null;
		const c = it.pos.clone().add(v3(0, ITEM_H / 2, 0));
		const d = camera.position.distanceTo(c);
		return (
			<group>
				<group position={it.pos} rotation={[0, it.yaw, 0]} scale={ITEM_K}>
					<PcBody t={t} screen={assets.logo} appear={1} pulse={0.3 + 0.15 * Math.sin(t * 2.2)} flash={0} standH={0} />
				</group>
				<pointLight position={c} color="#43e4ff" intensity={5} distance={6} decay={1.6} />
				<sprite position={c} scale={1.3}>
					<spriteMaterial map={glow} transparent opacity={0.5 * Math.exp(-d / 16)} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
				</sprite>
			</group>
		);
	};

	const hd = (t: number) => headAt(bl.a, t);
	const shots = cuts(b, LEN, [
		// метель: среди елей приближается одинокая фигура с бирюзовым огоньком
		[0, fixed(v3(9.6, 2.0, 31.5), v3(9.6, 2.1, 32.5), v3(9.4, 1.4, 52), v3(9.2, 1.4, 46), 38)], // в проходе между домами, а не у стены
		// лицо в свете ПК
		[5.6, calmActor(bl.a, [2.0, 0.5, 0.15], [1.7, 0.45, 0.12], 36)],
		// ноги в снегу, в руке — ПК
		[9.6, follow3(bl.a, [-0.6, 1.4, -0.9], [0.4, 1.5, -0.95], 44, {lookY: -0.6})],
		// метель стихает — впереди спавн: из-за его плеча
		[13.2, fn((s, k) => cam(smooth(hd, s, 0.5).add(v3(0.8 + 0.4 * k, 0.5 + 0.8 * k, 2.4 + 0.6 * k)), v3(0, 4 + 2 * k, -40), 44))], // справа от фонаря
		// кран над пустой площадью: Bloodu выходит в центр
		[18.0, fixed(v3(-18, 14, 22), v3(-14, 11, 18), v3(2, 0, 8), v3(0.5, 0.5, 2.5), 46)],
		// ставит ПК
		[23.4, fixed(v3(-2.4, 1.2, 3.4), v3(-2.2, 1.1, 3.1), v3(0, 0.5, 0.3), v3(0, 0.6, 0.2), 40)],
		// ПК вырастает, на экране — логотип HW
		[GROW + 0.1, fixed(v3(0.6, 1.6, 6.5), v3(0.5, 1.7, 5.4), v3(0, 1.5, 0), v3(0, 1.8, 0), 40)],
		// лицо в бирюзовом свете
		[28.0, calmActor(bl.a, [1.5, -0.4, 0.1], [1.35, -0.35, 0.08], 34)],
		// к колоколу
		[29.6, fixed(v3(BELL.x + 3.5, 2.0, BELL.z + 5.5), v3(BELL.x + 3.2, 2.1, BELL.z + 5.0), v3(BELL.x - 1, 1.6, BELL.z), v3(BELL.x, 2.2, BELL.z), 40)],
		// удар — колокол качается
		[33.6, fixed(v3(BELL.x - 1.6, 1.4, BELL.z + 2.6), v3(BELL.x - 1.5, 1.35, BELL.z + 2.5), v3(BELL.x, 2.6, BELL.z), v3(BELL.x, 2.6, BELL.z), 36)],
		// звон над пустым спавном
		[35.6, fn((_s, k) => cam(v3(8 + 10 * k, 6 + 16 * sm(0, 1, k), 14 + 14 * k), v3(0, 1, -6), 48))],
	]);
	const spawn3 = (t: number) => ({pc: t < PLACE ? 0 : t < GROW ? 0.001 : Math.min(1, (t - GROW) / 2.2), bell: RINGS, snow: 2.6 - 2.3 * sm(9, 17, t), fog: 6 - 5 * sm(9, 17, t), dark: 0.18});
	return scene('p3-carry', LEN, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3, fx: Fx});
})();
