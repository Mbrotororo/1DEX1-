import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {mulberry32} from '../lib/rng';
import {GUARD, GUARD_HEAVY, GUARD_SHIELD} from './anim';
import type {WarAssets} from './assets';
import {Battlefield, FieldLights, type Mood} from './Battlefield';
import {Chute} from './Chute';
import {makeClock} from './clock';
import {Fighter} from './Fighter';
import {skydive} from './moves';
import {RIFT, RIFT_ROWS} from './Rift';
import {FUNTIME, PLAYERS, type FighterDef} from './roster';
import type {SfxEvent} from './Sfx';
import {FlashLights, Sparks, type Burst} from './Sparks';
import {chestAt, matsAt, placeAt, poseAt, type Actor} from './stage';

// Проверка вылета FunTime из разлома (как прыжок из самолёта в Free Fire):
// общий план — из разлома сыплются бойцы, затем камера летит вместе с
// Пионером, слоу-мо на хлопке купола и на приземлении.

const NORTH = Math.PI; // лицом к постаменту HolyWorld
const rowAt = (y: number) => RIFT_ROWS[Math.round((y - RIFT.y0) / RIFT.step)];
const exitAt = (y: number, dx = 0) => {
	const r = rowAt(y);
	return new THREE.Vector3(r.cx + dx, r.y, RIFT.z - 0.6);
};
const afterFor = (d: FighterDef) => (d.left === 'shield' ? GUARD_SHIELD : d.right === 'mace' ? GUARD_HEAVY : GUARD);

type Drop = Actor & {land: number};
const drop = (def: FighterDef, land: THREE.Vector3, t0: number, exitY: number, dx: number, seed: number): Drop => {
	const exit = exitAt(exitY, dx);
	const dist = exit.distanceTo(land);
	const sd = skydive(def, land, NORTH, {t0, exit, fall: 1.7 + dist * 0.022, glide: 1.4, hOpen: 5, after: afterFor(def), wobble: seed});
	return {def, pos: land, facing: NORTH, keys: sd.keys, chute: sd.chute, land: sd.tLand};
};

const pioner = FUNTIME.find((f) => f.id === 'pioner')!;
const HERO_LAND = new THREE.Vector3(1.5, 0, 30);
const HERO = drop(pioner, HERO_LAND, 2.9, 26, 0, 7);

const crowd = (): Drop[] => {
	const defs = [...FUNTIME.filter((f) => f !== pioner), ...PLAYERS.slice(0, 7)];
	const rnd = mulberry32(2026);
	const out: Drop[] = [];
	defs.forEach((def, i) => {
		let land: THREE.Vector3;
		do land = new THREE.Vector3(Math.round(-17 + rnd() * 34), 0, Math.round(24 + rnd() * 26));
		while (land.distanceTo(HERO_LAND) < 4 || out.some((o) => o.pos.distanceTo(land) < 3.2));
		out.push(drop(def, land, 0.25 + (i / defs.length) * 3.6 + rnd() * 0.3, 12 + rnd() * 30, (rnd() - 0.5) * 3, i));
	});
	return out;
};
const ACTORS: Drop[] = [HERO, ...crowd()];

// слоу-мо: хлопок купола и приземление Пионера
const OPEN = HERO.chute!.t0;
const SLOW1 = {at: OPEN - 0.12, len: 0.75, speed: 0.22, ramp: 0.15};
const LAND_FILM = makeClock([SLOW1], 20).F(HERO.land);
export const DROP_CLOCK = makeClock([SLOW1, {at: LAND_FILM - 0.3, len: 0.9, speed: 0.2, ramp: 0.15}], 20);
export const DROP_DUR = Math.ceil((DROP_CLOCK.F(HERO.land + 1.6) + 0.2) * 30);

const BURSTS: Burst[] = ACTORS.map((a, i) => ({t: a.land, pos: a.pos.clone().setY(0.05), dir: new THREE.Vector3(0, 1, 0), kind: 'smash', power: a === HERO ? 0.9 : 0.4, seed: 300 + i}));

// звуки во времени сцены -> во время фильма
const scene: SfxEvent[] = [
	{t: 0, s: 'portal/portal', v: 0.35},
	{t: 0.1, s: 'ambient/weather/thunder2', v: 0.35, pitch: 0.8},
	...ACTORS.flatMap((a, i): SfxEvent[] => [
		{t: a.keys[1].t, s: `mob/phantom/flap${(i % 3) + 1}`, v: a === HERO ? 0.6 : 0.18},
		{t: a.chute!.t0, s: `item/armor/equip_leather${(i % 6) + 1}`, v: a === HERO ? 1 : 0.25},
		{t: a.land, s: 'damage/fallsmall', v: a === HERO ? 0.8 : 0.2},
		{t: a.land, s: `dig/snow${(i % 4) + 1}`, v: a === HERO ? 1 : 0.3},
	]),
	{t: HERO.keys[1].t, s: 'item/elytra/elytra_loop', v: 0.7},
	{t: OPEN, s: 'mob/phantom/flap2', v: 0.7, pitch: 0.7},
	{t: HERO.land, s: 'item/mace/smash_ground1', v: 0.6},
	{t: HERO.land, s: 'damage/fallbig', v: 0.7},
];
export const DROP_SFX: SfxEvent[] = scene.map((e) => ({...e, t: DROP_CLOCK.F(e.t)}));

const MOOD: Mood = {dawn: 0, rift: 1, snow: 0.5, aurora: 0.6};
const lerpV = (a: THREE.Vector3, b: THREE.Vector3, k: number) => a.clone().lerp(b, k);
const sm = (a: number, b: number, x: number) => {
	const k = Math.min(1, Math.max(0, (x - a) / (b - a)));
	return k * k * (3 - 2 * k);
};

export const DropScene: React.FC<{assets: WarAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const ft = frame / 30;
	const t = DROP_CLOCK.S(ft);
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	const mood: Mood = {...MOOD, pulse: 0.5 + 0.5 * Math.sin(t * 2.4)};
	useLayoutEffect(() => {
		const CUT = 4.3;
		if (ft < CUT) {
			// общий план с поля: разлом и сыплющиеся из него бойцы
			const k = ft / CUT;
			camera.position.set(-7 + k * 2, 1.3 + k * 0.4, 12 + k * 4);
			camera.lookAt(0, 15 - k * 2, 64);
			camera.fov = 52;
		} else if (t < OPEN - 0.12) {
			// летим вместе с Пионером: камера впереди и чуть ниже, смотрит на него
			const c = chestAt(HERO, t);
			camera.position.copy(c.clone().add(new THREE.Vector3(-2.1, -0.5, -4.2)));
			camera.lookAt(c);
			camera.fov = 44;
		} else if (t < HERO.land - 0.55) {
			// хлопок купола — сверху и сзади, как камера в Free Fire: видна эмблема FunTime на куполе и земля внизу
			const c = chestAt(HERO, t);
			const u = t - (OPEN - 0.12);
			camera.position.copy(c.clone().add(new THREE.Vector3(-1.4 - u * 0.4, 7.6 - u * 0.6, 5.6 + u * 0.3)));
			camera.lookAt(c.clone().add(new THREE.Vector3(0, 2.2, 0)));
			camera.fov = 50;
		} else {
			// приземление — низко спереди, встряска от удара о землю
			const pos = HERO_LAND.clone().add(new THREE.Vector3(-2.4, 0.55, -4.1));
			const sh = t > HERO.land ? Math.max(0, 1 - (t - HERO.land) / 0.35) : 0;
			pos.x += Math.sin(t * 90) * 0.05 * sh;
			pos.y += Math.sin(t * 73 + 1) * 0.06 * sh;
			camera.position.copy(pos);
			const c = chestAt(HERO, t);
			camera.lookAt(lerpV(c, HERO_LAND.clone().add(new THREE.Vector3(0, 1.0, 0)), sm(HERO.land - 0.3, HERO.land + 0.3, t)));
			camera.fov = 44;
		}
		camera.updateProjectionMatrix();
	});
	return (
		<>
			<FieldLights mood={mood} />
			<Battlefield t={t} assets={assets} mood={mood} cam={camera.position} />
			{ACTORS.map((a) => {
				const mats = matsAt(a, t);
				return (
					<React.Fragment key={a.def.id}>
						<Fighter def={a.def} assets={assets} mats={mats} look={{hurt: 0, glow: 0.7, alpha: 1, time: t}} dropped={false} />
						{a.chute ? <Chute span={a.chute} t={t} mats={mats} facing={placeAt(a, t).facing + poseAt(a, t).yaw} logo={assets.ftLogo} /> : null}
					</React.Fragment>
				);
			})}
			<Sparks bursts={BURSTS} t={t} snowTex={assets.snowTex} />
			<FlashLights bursts={BURSTS} t={t} />
		</>
	);
};
