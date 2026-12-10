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
			<color attach="background" args={['#1c2740']} />
			<fog attach="fog" args={['#1c2740', 9, 26]} />
			<hemisphereLight args={['#b8d0ff', '#3a4660', 0.75 * Math.PI]} />
			<directionalLight position={[-4, 7, 5]} intensity={1.25 * Math.PI} color="#fff2e0" />
			<directionalLight position={[5, 3, -4]} intensity={0.45 * Math.PI} color="#7fa8ff" />
			<mesh rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[80, 80]} />
				<meshLambertMaterial color="#aebdcc" />
			</mesh>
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
			<Sparks bursts={BURSTS} t={t} />
			<FlashLights bursts={BURSTS} t={t} />
		</>
	);
};
