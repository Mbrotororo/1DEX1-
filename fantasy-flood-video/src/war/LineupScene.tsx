import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {GUARD, GUARD_HEAVY, GUARD_SHIELD} from './anim';
import type {WarAssets} from './assets';
import {Fighter} from './Fighter';
import {REST} from './rig';
import {ALL_FIGHTERS, WEAPONS} from './roster';
import {matsAt, type Actor} from './stage';

// Проверка хвата: по 4 бойца в кадре. Кадры 0..9 — боевая стойка (вид 3/4),
// 10..19 — стоят спокойно (вид сбоку), 20..29 — стойка крупно сбоку.
export const LINEUP_GROUPS = Math.ceil(ALL_FIGHTERS.length / 4);

const guardFor = (a: (typeof ALL_FIGHTERS)[number]) => (a.left === 'shield' ? GUARD_SHIELD : a.right && WEAPONS[a.right].kind === 'heavy' ? GUARD_HEAVY : GUARD);

export const LineupScene: React.FC<{assets: WarAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const mode = Math.floor(frame / LINEUP_GROUPS);
	const group = frame % LINEUP_GROUPS;
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useLayoutEffect(() => {
		if (mode === 0) camera.position.set(1.2, 1.5, 6.2);
		else camera.position.set(0, 1.4, 6.6);
		camera.lookAt(0, 1.05, 0);
		camera.fov = 40;
		camera.updateProjectionMatrix();
	});
	const defs = ALL_FIGHTERS.slice(group * 4, group * 4 + 4);
	return (
		<>
			<color attach="background" args={['#1c2740']} />
			<hemisphereLight args={['#b8d0ff', '#3a4660', 0.75 * Math.PI]} />
			<directionalLight position={[-4, 7, 5]} intensity={1.25 * Math.PI} color="#fff2e0" />
			<directionalLight position={[5, 3, -4]} intensity={0.45 * Math.PI} color="#7fa8ff" />
			<mesh rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[80, 80]} />
				<meshLambertMaterial color="#aebdcc" />
			</mesh>
			{defs.map((def, i) => {
				const pose = mode === 1 ? REST : guardFor(def);
				const a: Actor = {def, pos: new THREE.Vector3((i - 1.5) * 1.75, 0, 0), facing: mode === 0 ? 0.55 : Math.PI / 2, keys: [{t: 0, p: pose}]};
				return <Fighter key={def.id} def={def} assets={assets} mats={matsAt(a, 0)} look={{hurt: 0, glow: 0.7, alpha: 1, time: 0}} />;
			})}
		</>
	);
};
