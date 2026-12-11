import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {BOW_DOWN, KNEEL} from '../../anim';
import {FreeItem} from '../../Fighter';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type FxProps, type OverlayProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import type {WeaponId} from '../../roster';
import {calmActor} from '../calm';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {HILL_TOP, PC3} from '../world3';
import {BL3, CALM3, HWS} from './common3';
import {slot} from './sBreak';

// 16. Рассвет (9:45–10:00). Впервые за трилогию сквозь тучи пробивается солнце.
// Bloodu оставляет у ПК лук SMYRF, кинжал Дедлонели и меч 1DEX1, воткнутый в
// снег. Выжившие HolyWorld молча поднимают оружие к небу. Удар колокола. Кран
// над спавном: лиса, ёлка, пруд, надпись HOLY WORLD, дымящаяся воронка на холме.
// Экран ПК на мгновение показывает 1DEX1 в короне, потом логотип HW.
// Затемнение. Последний удар колокола.

const LEN = 16;
const B_AT = v3(0.4, 0, 2.3);
const DAGGER_T = 1.7;
const BOW_T = 3.3;
const SWORD_T = 4.7;
const RAISE = 6.6;
const BELL1 = 8.0;
const CROWN0 = 10.8;
const CROWN1 = 12.4;
const FADE = 14.2;
const BELL2 = 15.2;
const SWORD_AT = v3(1.0, 0, 1.6);
// что лежит на снегу у ПК: [предмет, где, поворот]
const LAID: [WeaponId, THREE.Vector3, THREE.Euler, number][] = [
	['dagger', v3(-0.2, 0.04, 1.45), new THREE.Euler(-Math.PI / 2, 0, 0.6), DAGGER_T],
	['bow', v3(-0.9, 0.05, 1.2), new THREE.Euler(-Math.PI / 2, 0, -0.4), BOW_T],
];

export const sDawn3 = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);

	const bl = st.add({...BL3, right: 'goated', left: 'dagger'}, B_AT.clone(), faceTo(B_AT, PC3), CALM3);
	bl.a.blood = [{t: 0, level: 0.55}];
	st.watch(bl, 0, PC3.clone().setY(0.9));
	// кинжал — на снег; лук SMYRF — рядом; меч — в снег
	bl.hold(DAGGER_T - 0.6)
		.key(DAGGER_T - 0.1, {...KNEEL, aLf: 0.9, eL: 0.2}, 'io')
		.key(DAGGER_T + 0.4, {...KNEEL, aLf: 0.4, eL: 0.4}, 'io')
		.key(BOW_T - 0.1, {...KNEEL, aLf: 0.95, eL: 0.15}, 'io')
		.key(BOW_T + 0.4, {...KNEEL, aRf: 1.2, eR: 0.3, wpR: 1.6}, 'io')
		.key(SWORD_T - 0.15, {...KNEEL, aRf: 1.0, eR: 0.1, wpR: 2.2, lean: 0.4}, 'io')
		.key(SWORD_T + 0.5, KNEEL, 'io')
		.key(SWORD_T + 1.3, BOW_DOWN, 'io');
	bl.a.swaps = [
		{t: DAGGER_T, left: 'bow'},
		{t: BOW_T, left: null},
	];
	bl.a.drop = {t: SWORD_T, stick: true, to: SWORD_AT};
	st.sound(DAGGER_T, 'step/stone2', 0.5);
	st.sound(BOW_T, 'item/armor/equip_leather1', 0.5);
	st.sound(SWORD_T + 0.05, 'item/trident/ground_impact2', 0.8);
	st.sound(SWORD_T + 0.06, 'dig/snow2', 0.7);
	st.watch(bl, SWORD_T + 1.2, HILL_TOP.clone().setY(HILL_TOP.y + 1));

	// выжившие: молча поднимают оружие к небу
	const UP = {...CALM3, aRf: 2.85, aRo: 0.05, eR: 0.05, wpR: 1.25, hp: -0.3};
	const hw: Puppet[] = [];
	for (let i = 0; i < 15; i++) {
		if (i === 6 || i === 11) continue;
		const p = st.add(HWS[(i * 4 + 1) % HWS.length], slot(i), faceTo(slot(i), PC3));
		st.watch(p, 0, PC3.clone().setY(1.0));
		p.hold(RAISE - 0.4 + (i % 5) * 0.12).key(RAISE + 0.4 + (i % 5) * 0.12, UP, 'io');
		st.watch(p, RAISE, PC3.clone().setY(9));
		hw.push(p);
	}
	for (let i = 0; i < 5; i++) st.sound(RAISE + 0.2 + i * 0.13, `item/armor/equip_netherite${(i % 4) + 1}`, 0.35);
	bl.key(RAISE + 0.6, {...BOW_DOWN, hp: -0.2}, 'io');
	st.watch(bl, RAISE + 0.2, PC3.clone().setY(9));
	st.sound(BELL1, 'block/bell/bell_use01', 1);
	st.sound(BELL2, 'block/bell/bell_use01', 0.9, 0.95);
	st.sound(0.05, 'ambient/nether/soulsand_valley/wind1', 0.3);

	const b = st.build(LEN + 2);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const shots = cuts(b, LENF, [
		// у ПК: Bloodu кладёт кинжал и лук
		[0, fixed(v3(2.1, 1.1, 4.0), v3(1.9, 1.0, 3.7), PC3.clone().add(v3(0, 0.5, 1.0)), PC3.clone().add(v3(0.2, 0.4, 1.3)), 42)],
		// меч — в снег
		[SWORD_T - 0.9, fixed(SWORD_AT.clone().add(v3(2.2, 1.3, 1.6)), SWORD_AT.clone().add(v3(2.0, 1.2, 1.4)), SWORD_AT.clone().setY(0.6), SWORD_AT.clone().setY(0.4), 40)],
		// Bloodu смотрит на холм
		[SWORD_T + 1.0, calmActor(bl.a, [1.4, 0.4, 0.1], [1.25, 0.35, 0.08], 36)],
		// оружие — к небу, солнце сквозь тучи
		[RAISE - 0.3, fixed(v3(-7, 1.0, 8), v3(-6.6, 1.1, 7.6), PC3.clone().setY(2.5), PC3.clone().setY(3.4), 46)],
		// кран над спавном
		[
			BELL1 + 0.6,
			fn((_s, kk) =>
				cam(
					v3(-6 - 8 * kk, 4 + 30 * kk * kk, 14 + 22 * kk),
					PC3.clone()
						.lerp(HILL_TOP, 0.25 * kk)
						.setY(0.6),
					42 + 10 * kk,
				),
			),
		],
	]);
	// предметы на снегу и меч в снегу
	const Fx: React.FC<FxProps> = ({t, assets}) => <Laid t={t} assets={assets} />;
	const Fade: React.FC<OverlayProps> = ({t}) => {
		const k = Math.max(0, Math.min(1, (t - FADE) / 1.3));
		return k > 0.001 ? <AbsoluteFill style={{backgroundColor: '#000', opacity: k}} /> : null;
	};
	return scene('p3-dawn', LENF, b, {
		shots,
		mood: () => DAY(),
		world: 'spawn3',
		spawn3: (t) => ({
			pc: 1,
			blast: 60,
			boom: 120,
			dawn: Math.min(1, t / 6),
			snow: 0.15,
			ash: 0.1,
			smoke: 0.45,
			crack: 1,
			bell: [BELL1, BELL2],
			crown: t > CROWN0 && t < CROWN1 ? Math.min(1, (t - CROWN0) / 0.25, (CROWN1 - t) / 0.25) : 0,
		}),
		fx: Fx,
		overlay: Fade,
	});
})();

const Laid: React.FC<{t: number; assets: FxProps['assets']}> = ({t, assets}) => {
	const ms = useMemo(
		() =>
			LAID.map(([, p, e]) => {
				const m = new THREE.Matrix4();
				m.compose(PC3.clone().add(p), new THREE.Quaternion().setFromEuler(e), new THREE.Vector3(0.05, 0.05, 0.05));
				return m;
			}),
		[],
	);
	return <>{LAID.map(([id, , , t0], i) => (t >= t0 ? <FreeItem key={id} m={ms[i]} id={id} assets={assets} /> : null))}</>;
};
