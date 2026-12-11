import React, {useMemo} from 'react';
import * as THREE from 'three';
import {KNEEL} from '../../anim';
import {NIGHT, cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3} from '../../film/kit';
import {scene, type FxProps} from '../../film/scene';
import {STAND} from '../../intro/kit';
import type {TownState} from '../../intro/TownView';
import {walkPath} from '../../part2/common';
import {sDeal} from '../../part2/sDeal';
import {headAt, type Actor} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {LiveStage} from '../live';
import {p3tex} from '../p3tex';
import {CALM3, Glowstone, KIS3, ME3, NORTH, climb3, handAt} from './common3';
import {CELLAR, CELLAR_ANCHOR, CELLAR_CHEST, Cellar, MEMORY, SparkStream, excerpt} from './p3kit';

// 2. Якорь (0:40–1:20). Сначала — воспоминание: рукопожатие из второй части,
// и теперь крупно видно, что тогда пропустили: фиолетовые искры перетекают из
// ладони Кислоты в руку 1DEX1. Дальше — настоящее: двое входят в пустой бар,
// Кислота открывает люк за стойкой, они спускаются в подвал. Там светится якорь
// возрождения — одно деление из четырёх, рядом открытый сундук со светокамнем.
// Кислота стучит по якорю, 1DEX1 переводит взгляд с якоря на свою ладонь:
// «Один на двоих?» Кислота ухмыляется и отворачивается к лестнице — и 1DEX1
// незаметно берёт из сундука блок светокамня.

// ---------------------------------------------------------------- воспоминание
const dealMe = sDeal.actors.find((a) => a.def.id === 'me')!;
const dealKis = sDeal.actors.find((a) => a.def.id === 'kislota_p2')!;
const palm = (a: Actor) => (t: number) => handAt(a, t, 'R');
const DealSparks: React.FC<FxProps> = ({t}) => <SparkStream t={t} t0={32.8} t1={36.4} from={palm(dealKis)} to={palm(dealMe)} n={80} size={0.07} />;
export const sFlashDeal = excerpt(sDeal, 'p3-flash-deal', 32.1, 36.3, {
	filter: MEMORY,
	gain: 0.6,
	fx: DealSparks,
	cams: [
		// сбоку: двое на верхнем ярусе пожимают руки
		[32.1, fixed(v3(-2.1, 4.65, -17.0), v3(-2.0, 4.6, -16.9), v3(0, 4.45, -15.7), v3(0, 4.45, -15.7), 40)],
		// крупно ладони: искры перетекают из руки Кислоты в руку 1DEX1
		[
			33.4,
			fn((s, k) => {
				const h = smooth((x) => palm(dealKis)(x).lerp(palm(dealMe)(x), 0.5), s, 0.3);
				return cam(h.clone().add(v3(-0.95 + 0.25 * k, 0.25, 0.35)), h, 30);
			}),
		],
	],
});

// ---------------------------------------------------------------- бар и подвал
const LEN = 32;
const DOWN = 10.6; // уходят под пол — дальше подвал
const HATCH = {x: 3, z: -16}; // люк за стойкой (блок x 3…4, z −16…−15)
const TAP = [15.6, 16.0];
export const TAKE = 22.7; // 1DEX1 берёт светокамень

// люк в полу бара: крышка откидывается, под ней — темнота
const Hatch: React.FC<{open: number}> = ({open}) => {
	const tx = p3tex();
	const mat = useMemo(() => new THREE.MeshLambertMaterial(tx ? {map: tx['block/oak_trapdoor'], transparent: true, alphaTest: 0.5} : {color: '#9a7a4a'}), [tx]);
	return (
		<group>
			<mesh position={[HATCH.x + 0.5, 0.012, HATCH.z + 0.5]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[1, 1]} />
				<meshBasicMaterial color="#050403" polygonOffset polygonOffsetFactor={-2} />
			</mesh>
			<group position={[HATCH.x + 0.5, 0.02, HATCH.z + 1]} rotation={[(-Math.PI / 2) * open * 0.98, 0, 0]}>
				<mesh material={mat} position={[0, 0.05, -0.5]}>
					<boxGeometry args={[1, 0.1, 1]} />
				</mesh>
			</group>
		</group>
	);
};

export const sAnchor = (() => {
	const st = new LiveStage();
	const kis = st.add(KIS3, v3(0.6, 0, 7.5), Math.PI, CALM3);
	kis.a.blood = [{t: 0, level: 0.6}];
	const me = st.add(ME3, v3(-0.7, 0, 8.6), Math.PI, CALM3);
	me.a.blood = [{t: 0, level: 0.6}];
	const arms = {...CALM3};

	// ---- улица → бар → за стойку
	walkPath(
		kis,
		0.2,
		[
			[2.6, v3(0.3, 0, -1.0)],
			[4.4, v3(0.2, 0, -6.0)],
			[6.6, v3(7.6, 0, -12.6)],
			[7.6, v3(7.6, 0, -15.5)],
			[8.6, v3(4.4, 0, -15.5)],
		],
		{arms, face: -Math.PI / 2},
	);
	walkPath(
		me,
		0.6,
		[
			[3.2, v3(-0.4, 0, -1.0)],
			[5.0, v3(-0.2, 0, -6.2)],
			[7.3, v3(7.2, 0, -12.4)],
			[8.3, v3(7.3, 0, -15.0)],
			[9.0, v3(6.0, 0, -15.4)],
		],
		{arms, face: -Math.PI / 2},
	);
	for (let t = 0.4, i = 0; t < 9; t += 0.34, i++) st.sound(t, t < 2.6 ? `step/snow${(i % 4) + 1}` : `step/wood${(i % 6) + 1}`, 0.4);
	st.sound(1.9, 'block/wooden_door/open1', 0.8);
	st.sound(4.6, 'block/wooden_door/close1', 0.6);
	// Кислота приседает и откидывает люк
	kis
		.hold(8.7)
		.key(9.1, {...KNEEL, lean: 0.4, hp: 0.4, aRf: 0.9, eR: 0.3}, 'io')
		.key(9.5, {...KNEEL, lean: 0.2, hp: 0.2, aRf: 1.6, eR: 0.2}, 'out')
		.key(9.9, CALM3, 'io');
	st.sound(9.35, 'block/wooden_trapdoor/open2', 0.9);
	st.watch(me, 8.8, v3(HATCH.x + 0.5, 0, HATCH.z + 0.5));
	// вниз: сначала Кислота, за ним 1DEX1 — встают над проёмом и спрыгивают в люк
	// (проём 1×1: падает, только когда весь над ним — не сквозь доски пола)
	const hole = (x: number, z: number) => (Math.abs(x - HATCH.x - 0.5) < 0.2 && Math.abs(z - HATCH.z - 0.5) < 0.2 ? -1.9 : 0);
	const sink = (p: typeof kis, t0: number, dur: number) => climb3(p, t0, [[t0 + dur, v3(HATCH.x + 0.5, 0, HATCH.z + 0.5)]], {arms, walk: true, ground: hole, end: arms});
	sink(kis, 9.9, 0.4);
	sink(me, 10.1, 0.8);

	// ---- подвал: спускаются по ступеням (ниже пола — тот же бар, в пустоте под землёй)
	const Y = CELLAR.y;
	const top = (dz: number) => v3(CELLAR.x0 + 0.75, Y + 3, -10.5 + dz);
	// ступени — целые блоки: вниз — шаг с края, вверх — прыжок на каждую; из люка — прыжок наверх
	const stairs = (x: number, z: number) => (x > CELLAR.x0 + 1.6 ? Y : z >= -10.35 ? Y + 4.6 : z >= -11 ? Y + 3 : z >= -12 ? Y + 2 : z >= -13 ? Y + 1 : Y);
	const down = (p: typeof kis, t0: number, end: THREE.Vector3, face: number) => {
		// склейка: из люка бара — в проём над лестницей подвала; спрыгивает на верхнюю ступень
		const path = p.a.path ?? [];
		const was = path[path.length - 1];
		path.push({t: t0, p: was.p.clone(), f: was.f, e: 'lin'}, {t: t0 + 0.02, p: top(0.3).setY(Y + 4.6), f: NORTH, e: 'lin'});
		climb3(
			p,
			t0 + 0.04,
			[
				[t0 + 0.3, top(0)],
				[t0 + 0.75, v3(CELLAR.x0 + 0.75, Y + 2, -11.5)],
				[t0 + 1.2, v3(CELLAR.x0 + 0.75, Y + 1, -12.5)],
				[t0 + 1.65, v3(CELLAR.x0 + 0.8, Y, -13.6)],
				[t0 + 3.0, end],
			],
			{arms, face, walk: true, ground: stairs, end: arms},
		);
		st.sound(t0 + 0.35, 'step/wood1', 0.6);
		for (let t = t0 + 0.1, i = 0; t < t0 + 3; t += 0.4, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.45);
	};
	const K_AT = v3(-0.4, Y, -15.6);
	const M_AT = v3(1.6, Y, -14.9);
	down(kis, 11.0, K_AT, faceTo(K_AT, CELLAR_ANCHOR));
	down(me, 12.0, M_AT, faceTo(M_AT, CELLAR_ANCHOR));
	st.watch(kis, 13.6, CELLAR_ANCHOR);
	st.watch(me, 14.6, CELLAR_ANCHOR);
	// стучит пальцем по якорю
	TAP.forEach((t, i) => {
		kis.key(t - 0.2, {...CALM3, aRf: 1.15, aRo: -0.05, eR: 0.35, wpR: 1.1, lean: 0.2}, 'io').key(t, {...CALM3, aRf: 1.05, aRo: -0.05, eR: 0.15, wpR: 1.1, lean: 0.24}, 'in');
		st.sound(t, 'block/respawn_anchor/ambient2', 0.6 - i * 0.1);
		st.sound(t, 'step/stone1', 0.4, 1.4);
	});
	kis.key(16.6, CALM3, 'io');
	st.watch(kis, 16.4, me);
	// переводит взгляд с якоря на свою ладонь
	const PALM = {...CALM3, aRf: 0.95, aRo: -0.1, eR: 1.25, wpR: 1.5};
	st.watch(me, 17.2, M_AT.clone().add(v3(0, 1.05, -0.35)));
	me.hold(17.0).key(17.6, PALM, 'io').hold(18.9).key(19.5, CALM3, 'io');
	st.watch(me, 19.2, kis);
	// ухмыляется и отворачивается к лестнице
	kis.key(19.9, {...CALM3, hp: -0.12, hy: 0.25}, 'io').key(20.6, CALM3, 'io');
	st.watch(kis, 21.0, v3(CELLAR.x0 + 0.75, Y + 2.6, -11.5));
	climb3(
		kis,
		21.2,
		[
			[22.8, v3(CELLAR.x0 + 0.8, Y, -13.6)],
			[23.3, v3(CELLAR.x0 + 0.75, Y + 1, -12.5)],
			[23.8, v3(CELLAR.x0 + 0.75, Y + 2, -11.5)],
			[24.3, top(0)],
		],
		{arms, face: 0, walk: true, ground: stairs, end: arms},
	);
	for (let t = 21.4, i = 0; t < 24.3; t += 0.38, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.4);
	// наверху оборачивается — 1DEX1 уже идёт следом, кулак сжат
	kis.hold(24.6).key(25.2, {...CALM3, hy: -0.6}, 'io');
	st.watch(kis, 24.7, me);
	// 1DEX1 — шаг к сундуку, рука внутрь, светокамень в кулак
	st.watch(me, 21.4, CELLAR_CHEST.clone().add(v3(0, 0.6, 0)));
	st.track(me, 21.6, CELLAR_CHEST.clone());
	const GRAB = {...KNEEL, lean: 0.5, hp: 0.5, aLf: 1.25, aLo: 0.05, eL: 0.25, wpL: 1.1};
	me.hold(21.9)
		.key(TAKE - 0.15, GRAB, 'io')
		.key(TAKE + 0.6, {...STAND, aLf: 0.35, eL: 0.9}, 'io');
	st.sound(TAKE, 'random/pop', 0.25);
	st.track(me, TAKE + 0.8, null);
	st.watch(me, TAKE + 0.8, kis);
	const FIST = {...CALM3, aLf: 0.35, eL: 0.9};
	climb3(
		me,
		24.4,
		[
			[25.6, v3(CELLAR.x0 + 0.8, Y, -13.6)],
			[26.1, v3(CELLAR.x0 + 0.75, Y + 1, -12.5)],
			[26.6, v3(CELLAR.x0 + 0.75, Y + 2, -11.5)],
			[27.1, top(0)],
			[27.8, top(0).add(v3(0, 0, 0.3))],
		],
		{arms: FIST, face: 0, walk: true, ground: stairs, end: FIST},
	);
	climb3(kis, 25.8, [[26.6, top(0).add(v3(0, 0, 0.3))]], {arms, walk: true, ground: stairs, end: arms});
	for (let t = 24.6, i = 0; t < 27.2; t += 0.38, i++) st.sound(t, `step/stone${(i % 6) + 1}`, 0.4);
	st.sound(29.6, 'block/wooden_trapdoor/close1', 0.7);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind1', 0.35);
	st.sound(5.0, 'fire/fire', 0.35);
	st.sound(11.2, 'ambient/cave/cave1', 0.35);
	st.sound(13.8, 'block/respawn_anchor/ambient1', 0.5);
	st.sound(19.0, 'block/respawn_anchor/ambient3', 0.35);

	const b = st.build(LEN);

	// ---- рука 1DEX1 со светокамнем: из сундука в кулак, потом не видно
	const Fx: React.FC<FxProps> = ({t}) => {
		const hand = handAt(me.a, t, 'L');
		const grow = t < TAKE ? 0 : t < TAKE + 0.9 ? 1 - Math.max(0, (t - TAKE - 0.55) / 0.35) : 0;
		return (
			<group>
				{t < DOWN + 0.6 ? <Hatch open={Math.min(1, Math.max(0, (t - 9.2) / 0.35))} /> : null}
				<Cellar t={t} charges={1} lid={1} glow={1} hatch={t < 29.4 ? 1 : Math.max(0, 1 - (t - 29.4) / 0.3)} stones={t < TAKE ? 3 : 2} />
				{grow > 0.01 ? <Glowstone pos={hand} t={t} k={grow * 0.9} /> : null}
			</group>
		);
	};

	const head = (a: Actor) => (t: number) => headAt(a, t);
	const A = CELLAR_ANCHOR;
	const shots = cuts(b, LEN, [
		// ночная улица: двое идут к бару
		[0, fixed(v3(2.8, 1.7, 2.6), v3(2.6, 1.65, 2.2), v3(0.2, 1.5, 6.0), v3(0.1, 1.6, -2.0), 44)],
		// пустой бар: идут за стойку
		[3.8, fixed(v3(-6.5, 3.2, -6.4), v3(-6.0, 3.0, -7.0), v3(2, 1.2, -9), v3(6, 1.0, -15), 46)],
		// за стойкой: Кислота откидывает люк
		[8.4, fixed(v3(0.9, 2.3, -15.4), v3(1.0, 2.2, -15.5), v3(3.9, 0.3, -15.6), v3(3.8, 0.2, -15.6), 44)],
		// подвал: снизу, у якоря — спускаются по ступеням
		[DOWN + 0.4, fixed(v3(2.6, Y + 1.2, -16.6), v3(2.4, Y + 1.1, -16.4), v3(CELLAR.x0 + 0.8, Y + 2.2, -11.8), v3(-1.5, Y + 1.4, -14.2), 46)],
		// якорь: светится одно деление из четырёх
		[13.4, fixed(A.clone().add(v3(1.4, 0.5, 1.9)), A.clone().add(v3(1.2, 0.45, 1.6)), A.clone(), A.clone(), 36)],
		// Кислота стучит по якорю
		[15.0, calmPair(me.a, kis.a, {from: [-1.6, -0.6, 0.5], to: [-1.5, -0.55, 0.45], fov: 40, lookK: 0.75})],
		// 1DEX1: с якоря на ладонь — «Один на двоих?»
		[17.0, fn((s) => cam(v3(-2.6, Y + 1.75, -12.2), smooth(head(me.a), s, 0.4), 34))],
		// Кислота ухмыляется
		[19.6, calmActor(kis.a, [1.3, -0.45, 0.08], [1.2, -0.4, 0.06], 36)],
		// уходит к лестнице, 1DEX1 — к сундуку
		[21.0, fixed(v3(-2.4, Y + 1.9, -17.2), v3(-2.2, Y + 1.85, -17.0), v3(1.2, Y + 1.0, -15.4), v3(1.6, Y + 0.8, -15.8), 44)],
		// крупно: светокамень исчезает в его руке
		[
			TAKE - 0.4,
			fn((s) => {
				const h = smooth((x) => handAt(me.a, x, 'L'), s, 0.2);
				return cam(CELLAR_CHEST.clone().add(v3(-0.8, 1.6, 1.8)), h.lerp(CELLAR_CHEST.clone().add(v3(0, 0.5, 0)), 0.5), 44);
			}),
		],
		// наверху Кислота оборачивается: 1DEX1 идёт следом, кулак сжат
		[24.0, fn((s) => cam(v3(CELLAR.x0 + 0.9, Y + 1.0, -14.6), smooth(head(me.a), s, 0.4).lerp(smooth(head(kis.a), s, 0.4), 0.4), 46))],
		// пустой подвал: якорь светится один
		[27.6, fixed(A.clone().add(v3(-2.2, 1.6, 4.4)), A.clone().add(v3(-1.6, 1.2, 3.4)), A.clone(), A.clone(), 40)],
	]);
	const town = (t: number): TownState =>
		t < 1.6 || t > 4.8
			? {night: t < 4 ? 1 : 0.25, snow: t < 4 ? 0.9 : 0, mugs: 4, lights: ['bar_c', 'bar_a', 'street'], doors: {}}
			: {
					night: 0.6,
					snow: 0.6,
					mugs: 4,
					lights: ['bar_c', 'bar_a', 'street'],
					doors: {
						bar_l: Math.min(1, Math.max(0, (t - 1.9) / 0.4)) * Math.min(1, Math.max(0, (4.7 - t) / 0.4)),
						bar_r: Math.min(1, Math.max(0, (t - 1.95) / 0.4)) * Math.min(1, Math.max(0, (4.7 - t) / 0.4)),
					},
				};
	return scene('p3-anchor', LEN, b, {shots, mood: () => NIGHT, world: 'town', town, fx: Fx});
})();
