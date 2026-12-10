import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import type {WarAssets} from './assets';
import {Fighter, FreeItem} from './Fighter';
import {FlashLights, Sparks} from './Sparks';
import {droppedAt, hurtAt, matsAt} from './stage';
import {ACTORS, BURSTS, CHARGES, GUSTS} from './testDuel';
import {Wind} from './Wind';
import {Battlefield, FieldLights, type Mood} from './Battlefield';

const MOOD: Mood = {dawn: 0, portal: 1, snow: 0.6, aurora: 1};

// Проверочная сцена: два поединка на снегу (см. testDuel.ts)
export const TestScene: React.FC<{assets: WarAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const t = frame / 30;
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useLayoutEffect(() => {
		camera.position.set(0.4 + Math.sin(t * 0.25) * 0.5, 2.6, 10.2);
		camera.lookAt(0.4, 1.4, -0.8);
		camera.fov = 40;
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
						{drop && a.def.right ? <FreeItem m={drop} id={a.def.right} assets={assets} /> : null}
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
	[-10, 5, 40, 0, 4, 56],
	[0, 3, 12, 0, 1.5, 0],
	[-30, 14, -10, 10, 0, 20],
	[5, 2.2, -5, -6, 4, -24],
];
export const FieldPreview: React.FC<{assets: WarAssets; dawn?: number}> = ({assets, dawn = 0}) => {
	const frame = useCurrentFrame();
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	const v = VIEWS[frame % VIEWS.length];
	const mood: Mood = {dawn: frame >= VIEWS.length ? 1 : dawn, portal: 1, snow: 0.6, aurora: 1};
	useLayoutEffect(() => {
		camera.position.set(v[0], v[1], v[2]);
		camera.lookAt(v[3], v[4], v[5]);
		camera.fov = 50;
		camera.updateProjectionMatrix();
	});
	return (
		<>
			<FieldLights mood={mood} />
			<Battlefield t={frame / 30} assets={assets} mood={mood} cam={camera.position} />
		</>
	);
};
