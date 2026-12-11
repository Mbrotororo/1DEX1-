import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {GUARD, GUARD_HEAVY, GUARD_SHIELD} from '../anim';
import {useWarAssets, type WarAssets} from '../assets';
import {Fighter} from '../Fighter';
import {NORTH, SOUTH} from '../film/common';
import {WEAPONS, type FighterDef} from '../roster';
import {matsAt, type Actor} from '../stage';
import {P3_ARMY, P3_FUNTIME, P3_HOLYWORLD} from './army';

// Смотр армий третьей части: 50 HolyWorld (север) против 100 FunTime (юг).
// Кадр 0 — общий план сбоку, 1 — лица HolyWorld, 2 — лица FunTime.
export const ARMY_PREVIEW_FRAMES = 3;
const W = 1920;
const H = 1080;
const GAP = 1.35;

const guardFor = (d: FighterDef) => (d.left === 'shield' ? GUARD_SHIELD : d.right && WEAPONS[d.right].kind === 'heavy' ? GUARD_HEAVY : GUARD);

// строй: cols в ряд, ряды уходят от линии фронта
const formation = (defs: FighterDef[], cols: number, front: number, dir: 1 | -1, facing: number): Actor[] =>
	defs.map((def, i) => {
		const r = Math.floor(i / cols);
		const c = i % cols;
		const x = (c - (cols - 1) / 2) * GAP + (r % 2) * GAP * 0.5;
		return {def, pos: new THREE.Vector3(x, 0, dir * (front + r * GAP)), facing, keys: [{t: 0, p: guardFor(def)}]};
	});

const CAMS: [pos: [number, number, number], at: [number, number, number], fov: number][] = [
	[[20, 15, 21], [0, -0.5, 0.5], 50],
	[[0, 3.2, 3.5], [0, 1.0, -8.5], 52],
	[[0, 3.2, -3.5], [0, 1.0, 10], 52],
];

const ArmyScene: React.FC<{assets: WarAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useLayoutEffect(() => {
		const [p, at, fov] = CAMS[Math.min(frame, CAMS.length - 1)];
		camera.position.set(...p);
		camera.lookAt(...at);
		camera.fov = fov;
		camera.updateProjectionMatrix();
	});
	const actors = useMemo(() => [...formation(P3_HOLYWORLD, 10, 4, -1, SOUTH), ...formation(P3_FUNTIME, 20, 4, 1, NORTH)], []);
	return (
		<>
			<color attach="background" args={['#9fb4cc']} />
			<fog attach="fog" args={['#9fb4cc', 30, 90]} />
			<hemisphereLight args={['#dce8ff', '#6a7890', 0.8 * Math.PI]} />
			<directionalLight position={[-6, 9, 4]} intensity={1.2 * Math.PI} color="#fff2e0" />
			<directionalLight position={[6, 3, -5]} intensity={0.4 * Math.PI} color="#8fb0ff" />
			<mesh rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[200, 200]} />
				<meshLambertMaterial color="#e9eff6" />
			</mesh>
			{actors.map((a) => (
				<Fighter key={a.def.id} def={a.def} assets={assets} mats={matsAt(a, 0)} look={{hurt: 0, glow: 0.7, alpha: 1, time: 0}} />
			))}
		</>
	);
};

export const WarArmy3: React.FC = () => {
	const assets = useWarAssets(P3_ARMY);
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={W} height={H} flat camera={{fov: 46, near: 0.1, far: 900}} gl={{antialias: true}}>
					<ArmyScene assets={assets} />
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};
