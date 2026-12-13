import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, getInputProps, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {useV2Assets} from './assets';
import {Cam, type Shot} from './Cam';
import {Hero, headCenter, heroMats} from './Hero';
import {reach} from './ik';
import {DESK, cellPos} from './layout';
import {Post, POST_DEFAULT, type PostCfg} from './look/Post';
import {seatPos, seatedBase} from './perform';
import {Studio, StudioLights, type StudioState} from './Studio';
import {V2_FPS, V2_H, V2_W} from './V2Movie';

// Пробный кадр студии: ведущий сидит за столом. Параметры — через --props.

type TestProps = {shot?: string; post?: boolean; ao?: boolean; dof?: boolean; bloom?: boolean; smaa?: boolean; dark?: boolean; mouth?: number; eyes?: number};
const IN = getInputProps() as TestProps;

const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const SHOTS: Record<string, Shot> = {
	med: {pos: v(0.3, 1.16, 3.1), look: v(0.2, 1.22, 0), fov: 27},
	close: {pos: v(-0.5, 1.2, 1.9), look: v(0, 1.3, 0.25), fov: 20},
	wide: {pos: v(0.9, 1.75, 5.4), look: v(0.5, 1.25, -0.6), fov: 36},
	side: {pos: v(-2.3, 1.3, 1.1), look: v(0, 1.25, 0.25), fov: 24},
	board: {pos: v(2.0, 1.7, 0.6), look: v(2.05, 1.66, -2.6), fov: 34},
	low: {pos: v(0.9, 0.95, 2.4), look: v(0, 1.3, 0.1), fov: 26},
};

export const StudioTest: React.FC = () => {
	const assets = useV2Assets();
	const frame = useCurrentFrame();
	const t = frame / V2_FPS;
	const shot = SHOTS[IN.shot ?? 'med'] ?? SHOTS.med;
	const pos = seatPos();
	let pose = seatedBase();
	pose = reach(pose, 'R', v(-0.27, DESK.top + 0.115, 0.66), pos, 0);
	pose = reach(pose, 'L', v(0.27, DESK.top + 0.115, 0.64), pos, 0);
	const mats = heroMats(pos, 0, pose);
	const head = headCenter(mats);
	const dark = IN.dark === true;
	const state: StudioState = {
		t,
		neon: dark ? 0 : 1,
		lamp: dark ? 0 : 1,
		screen: 1,
		spots: [1, 0.25, 0.25],
		chair: {x: 0, z: 0, yaw: 0},
		items: [
			{server: 0, cell: 0, kind: 'emerald', age: 5},
			{server: 0, cell: 1, kind: 'coal', age: 5},
			{server: 0, cell: 2, kind: 'emerald', age: 5},
			{server: 1, cell: 0, kind: 'emerald', age: 5},
		],
	};
	void cellPos;
	const focusAt = IN.shot === 'board' ? new THREE.Vector3(2.05, 1.66, -2.6) : head;
	const cfg: PostCfg = {...POST_DEFAULT, focus: shot.pos.distanceTo(focusAt), focusRange: IN.shot === 'wide' ? 3.5 : 1.0, bokeh: IN.shot === 'wide' ? 2 : 3.5, seed: frame};
	return (
		<AbsoluteFill style={{backgroundColor: '#000', alignItems: 'center', justifyContent: 'center'}}>
			{assets ? (
				<ThreeCanvas width={V2_W} height={V2_H} flat shadows camera={{fov: 30, near: 0.05, far: 60}} gl={{antialias: false}} style={{position: 'absolute', top: (1080 - V2_H) / 2, left: 0}}>
					<color attach="background" args={['#020203']} />
					<Cam shot={shot} />
					<StudioLights state={state} head={head} />
					<Studio state={state} assets={assets} viewH={V2_H} />
					<Hero skin={assets.skin} mats={mats} face={{eyes: IN.eyes ?? 0, mouth: IN.mouth ?? 0}} />
					{IN.post === false ? null : <Post cfg={cfg} flags={IN} />}
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};
