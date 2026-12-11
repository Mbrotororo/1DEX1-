import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import type {WarAssets} from './assets';
import {Fighter, FreeItem} from './Fighter';
import {FlashLights, Sparks} from './Sparks';
import {droppedAt, droppedId, hurtAt, matsAt} from './stage';
import {ACTORS, AKVYCH, BAIN, BURSTS, CHARGES, DUR, GUSTS, ME, RAIDER, SFX, T_CLASH, T_CUT, T_KILL, T_SLAM} from './testDuel';
import {cameraAt, type Shake, type Shot} from './camera';
import {makeClock, type Slow} from './clock';
import type {SfxEvent} from './Sfx';
import {Wind} from './Wind';
import {Battlefield, FieldLights, HOUSES, groundHeight, type Mood} from './Battlefield';
import {GUARD, GUARD_HEAVY, GUARD_SHIELD} from './anim';
import {HOLYWORLD, WEAPONS} from './roster';
import type {Actor} from './stage';

const MOOD: Mood = {dawn: 0, rift: 1, snow: 0.6, aurora: 1};

// Слоу-мо на каждом важном ударе: звон клинков, удар булавой, убийство, ответный удар.
// Окна ставятся по очереди: каждое следующее считается с учётом предыдущих.
const SLOW_AT: [number, number, number][] = [
	[T_CLASH - 0.1, 0.7, 0.2],
	[T_SLAM - 0.3, 1.1, 0.18],
	[T_KILL - 0.1, 0.6, 0.22],
	[T_CUT - 0.12, 0.8, 0.2],
];
const slows: Slow[] = [];
for (const [st, len, speed] of SLOW_AT) slows.push({at: makeClock(slows, 30).F(st), len, speed, ramp: 0.12});
export const TEST_CLOCK = makeClock(slows, 30);
const F = TEST_CLOCK.F;
export const TEST_DUR = Math.ceil(F(DUR) * 30);
export const TEST_SFX: SfxEvent[] = SFX.map((e) => ({...e, t: F(e.t)}));

// Планы: почти всё — дуэли крупно, камера обходит пару
const SHOTS: Shot[] = [
	{kind: 'duel', t0: 0, t1: F(T_CLASH + 0.4), a: ME, b: AKVYCH, angle: [-0.7, 0.1], dist: [4.8, 3.4], h: [0.25, 0.05]},
	{kind: 'duel', t0: F(T_CLASH + 0.4), t1: F(1.75), a: BAIN, b: RAIDER, angle: [0.55, 0.25], dist: [4.0, 3.6], h: [0.1, 0.2]},
	{kind: 'duel', t0: F(1.75), t1: F(T_SLAM + 0.35), a: ME, b: AKVYCH, angle: [0.35, 0.6], dist: [6.6, 5.0], h: [-0.9, -0.7], fov: 46},
	{kind: 'duel', t0: F(T_SLAM + 0.35), t1: F(T_KILL + 0.45), a: BAIN, b: RAIDER, angle: [-0.25, -0.55], dist: [3.6, 3.2], h: [0.0, 0.3]},
	{kind: 'duel', t0: F(T_KILL + 0.45), t1: 99, a: ME, b: AKVYCH, angle: [0.9, 1.45], dist: [3.8, 4.6], h: [0.05, 0.6]},
];
const SHAKES: Shake[] = [
	{t: F(T_CLASH), power: 0.7},
	{t: F(T_SLAM), power: 1.4, len: 0.6},
	{t: F(T_KILL), power: 0.6},
	{t: F(T_CUT), power: 0.8},
];

// Проверочная сцена: два поединка на снегу (см. testDuel.ts)
export const TestScene: React.FC<{assets: WarAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const ft = frame / 30;
	const t = TEST_CLOCK.S(ft);
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useLayoutEffect(() => {
		const c = cameraAt(SHOTS, SHAKES, ft, t);
		camera.position.copy(c.pos);
		camera.lookAt(c.look);
		camera.fov = c.fov;
		camera.updateProjectionMatrix();
	});
	return (
		<>
			<FieldLights mood={MOOD} />
			<Battlefield t={t} assets={assets} mood={MOOD} cam={camera.position} />
			{ACTORS.map((a) => {
				const drop = droppedAt(a, t);
				return (
					<React.Fragment key={a.def.id}>
						<Fighter def={a.def} assets={assets} mats={matsAt(a, t)} look={{hurt: hurtAt(a, t), glow: 0.7, alpha: 1, time: t}} dropped={Boolean(drop)} />
						{drop && droppedId(a) ? <FreeItem m={drop} id={droppedId(a)!} assets={assets} /> : null}
					</React.Fragment>
				);
			})}
			<Wind gusts={GUSTS} charges={CHARGES} t={t} assets={assets} />
			<Sparks bursts={BURSTS} t={t} snowTex={assets.snowTex} />
			<FlashLights bursts={BURSTS} t={t} />
		</>
	);
};

// Обзор поля боя с нескольких точек (кадр = точка), для проверки мира
const VIEWS: [number, number, number, number, number, number][] = [
	[0, 30, 75, 0, 2, 10],
	[24, 9, 2, 0, 4, -18],
	[-14, 6, 34, 0, 14, 68],
	[0, 3, 12, 0, 1.5, 0],
	[-30, 14, -10, 10, 0, 20],
	[5, 2.2, -5, -6, 4, -24],
	[3, 1.7, 22, 0, 9, 68],
];
// кадры 0–5: ночь, 6–11: рассвет, 12–17: разлом раскрывается (вид с поля на юг),
// 18–23: дома на опушке (по одному каждого вида и два общих плана),
// 24–27: дальний фон — горы в дымке (ночь, рассвет),
// 28–29: наши перед постаментом, за спиной ПК и логотип HW
const BACKDROP: [number, number, number, number, number, number][] = [
	[-6, 12, -8, 40, 40, 300],
	[8, 12, 48, -45, 42, -250],
];
const GUARDS_VIEW: [number, number, number, number, number, number][] = [
	[2.5, 2.2, -2.5, 0, 3.2, -14],
	[-3, 3.5, 8, 0, 3.5, -14],
];
const GUARDS = HOLYWORLD.slice(0, 5).map(
	(def, i): Actor => ({
		def,
		pos: new THREE.Vector3((i - 2) * 2.1, 0, -9.5 + Math.abs(i - 2) * 0.6),
		facing: 0,
		keys: [{t: 0, p: def.left === 'shield' ? GUARD_SHIELD : def.right && WEAPONS[def.right].kind === 'heavy' ? GUARD_HEAVY : GUARD}],
	}),
);
const OPENING = [0.08, 0.22, 0.4, 0.6, 0.8, 1];
const hutView = (i: number): [number, number, number, number, number, number] => {
	const h = HOUSES[i % HOUSES.length];
	const f = [0, Math.PI / 2, Math.PI, -Math.PI / 2][h.rot];
	// камера перед дверью, чуть сбоку
	const fx = Math.sin(f);
	const fz = Math.cos(f);
	const y = groundHeight(h.x + 0.5, h.z + 0.5);
	return [h.x + fx * 20 + fz * 7, y + 4, h.z + fz * 20 - fx * 7, h.x, y + 5, h.z];
};
export const FieldPreview: React.FC<{assets: WarAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	const opening = frame >= 12 && frame < 18;
	const huts = frame >= 18 && frame < 24;
	const far = frame >= 24 && frame < 28;
	const guards = frame >= 28;
	const dawn = (frame >= 6 && frame < 12) || (frame >= 26 && frame < 28);
	const v = guards
		? GUARDS_VIEW[frame % 2]
		: far
			? BACKDROP[frame % 2]
			: huts
				? frame < 22
					? hutView(frame - 18)
					: frame === 22
						? ([-30, 10, 30, -70, 4, 18] as const)
						: ([33, 10, -6, 75, 6, 2] as const)
				: VIEWS[opening ? 6 : frame % 6];
	const mood: Mood = {dawn: dawn ? 1 : 0, rift: opening ? OPENING[frame - 12] : dawn ? 0 : 1, snow: 0.6, aurora: 1};
	useLayoutEffect(() => {
		camera.position.set(v[0], v[1], v[2]);
		camera.lookAt(v[3], v[4], v[5]);
		camera.fov = 50;
		camera.updateProjectionMatrix();
	});
	return (
		<>
			<FieldLights mood={mood} />
			<Battlefield t={frame / 30 + (opening ? 3 : 0)} assets={assets} mood={mood} cam={camera.position} />
			{guards ? GUARDS.map((a) => <Fighter key={a.def.id} def={a.def} assets={assets} mats={matsAt(a, 0)} look={{hurt: 0, glow: 0.7, alpha: 1, time: 0}} />) : null}
		</>
	);
};
