import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {Burst} from '../scene/Particles';
import {BEAT, DANCE_FPS, DROP_BEAT, END_BEAT, ME, PAIRS, PAIR_BEATS, PC_FROM_BEAT, PC_TO_BEAT, SANTA_HATS, SLOT_X, SLOT_Z, beatTime} from './config';
import {DANCER_TOP, Dancer} from './Dancer';
import {CubeMorph, HwLogo, SHOW_NEW_AT, type LogoAssets} from './Logo';
import {NEUTRAL, dancerPose, mixPose, type Pose} from './moves';
import {Pc} from './Pc';
import {Spheres} from './Spheres';
import {TitleCard} from './TitleCard';
import {beatAt, cameraAt, easeIn, isNeon, kickPulse, pairIndex} from './timeline';
import {Backdrop, Bokeh, Floor, Gifts, NeonStage, Sky, Snow, Trees} from './World';
import {radialTexture} from './textures';

export type DanceAssets = LogoAssets & {
	me: THREE.Texture;
	friends: [THREE.Texture, THREE.Texture][];
};

const AIR_POSE: Pose = {...NEUTRAL, aRo: 2.55, aLo: 2.55, aRf: 0.2, aLf: 0.2, lRf: 0.35, lLf: -0.25, hp: -0.25};

const SNOW_POOF = ['#ffffff', '#e6f3ff', '#bfe4ff'];
const NEON_POOF = ['#c38bff', '#ffffff', '#43e4ff'];
const FALL_BEATS = 0.55;
const EXIT_BEATS = 0.6;

// Положение и анимация друга в слоте с учётом смены пар
const friendState = (beat: number, k: number) => {
	const start = PAIR_BEATS[k];
	const end = k + 1 < PAIR_BEATS.length ? PAIR_BEATS[k + 1] : Infinity;
	let y = 0;
	let scale = 1;
	let squash = 1;
	let spin = 0;
	let air = 0;
	if (k > 0 && beat < start + FALL_BEATS) {
		const u = Math.max(0, (beat - start) / FALL_BEATS);
		y = 4.8 * (1 - u * u);
		air = 1;
	} else if (k > 0) {
		const d = (beat - start - FALL_BEATS) * BEAT;
		squash = 1 - 0.28 * Math.exp(-d * 14) * Math.cos(d * 20);
		air = Math.max(0, 1 - d / 0.25);
	}
	if (beat > end - EXIT_BEATS) {
		const u = Math.min(1, (beat - end + EXIT_BEATS) / EXIT_BEATS);
		y = Math.sin(u * Math.PI * 0.6) * 1.4;
		scale = 1 - easeIn(u);
		spin = u * Math.PI * 1.5;
		air = Math.min(1, u * 2);
	}
	return {y, scale, squash, spin, air};
};

export const DanceScene: React.FC<{assets: DanceAssets}> = ({assets}) => {
	const frame = useCurrentFrame();
	const t = frame / DANCE_FPS;
	const beat = beatAt(t);

	const cam = cameraAt(t);
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	const scene = useThree((s) => s.scene);
	useLayoutEffect(() => {
		camera.position.copy(cam.position);
		camera.quaternion.copy(cam.quaternion);
		camera.fov = cam.fov;
		camera.updateProjectionMatrix();
		camera.updateMatrixWorld();
	});

	const neon = isNeon(beat) ? 1 : 0;
	const k = kickPulse(t);
	// до дропа мир чуть приглушён, на дропе «включается»
	const intro = beat < DROP_BEAT ? 0.72 + 0.28 * Math.min(1, beat / DROP_BEAT) : 1;
	const outro = beat >= END_BEAT ? 1 - Math.min(1, (beat - END_BEAT) * BEAT / 1.1) * 0.35 : 1;
	const bright = (1 - neon) * intro * outro;

	const fog = useMemo(() => new THREE.FogExp2('#0d2433', 0.03), []);
	fog.color.set(neon ? '#090a1c' : '#0f2a3a');
	fog.density = neon ? 0.05 : 0.028;
	useLayoutEffect(() => {
		scene.fog = fog;
	}, [scene, fog]);

	const shadowTex = useMemo(() => radialTexture('rgba(0,0,0,0.85)', 'rgba(0,0,0,0)', 64, 0.4), []);

	// ---------------------------------------------------------------- танцоры
	const k0 = pairIndex(beat);
	const pair = PAIRS[k0];
	const skins = assets.friends[k0];
	const fs = friendState(beat, k0);
	const glow = neon * (0.75 + k * 0.25);
	const glowColor = beat >= 40 && beat < 60 ? '#43e4ff' : '#b45cff';

	const poses = ([-1, 0, 1] as const).map((side) => {
		let p = dancerPose(t, side);
		if (side !== 0 && fs.air > 0) p = mixPose(p, AIR_POSE, fs.air);
		return p;
	});
	const hatSway = (i: number) => Math.sin(t * 7 + i) * 0.5 + poses[i].roll * 1.5;

	const slots: [number, number, number][] = [
		[-SLOT_X, 0, SLOT_Z],
		[0, 0, 0],
		[SLOT_X, 0, SLOT_Z],
	];

	// титулы: друзьям — при выходе пары, мне — сразу после дропа
	const titleY = DANCER_TOP + 0.95;
	const pairTitleFrom = beatTime(PAIR_BEATS[k0]) + (k0 === 0 ? 0.35 : FALL_BEATS * BEAT + 0.15);
	const meTitleFrom = beatTime(DROP_BEAT) + 0.15;

	// облачка при смене пар
	const bursts = PAIR_BEATS.slice(1).flatMap((pb, i) =>
		[-1, 1].flatMap((side) => [
			{at: beatTime(pb) - 0.06, origin: [side * SLOT_X, 1.4, SLOT_Z] as [number, number, number], seed: 500 + i * 10 + side, colors: SNOW_POOF, shape: 'sphere' as const},
			{at: beatTime(pb + FALL_BEATS), origin: [side * SLOT_X, 0.1, SLOT_Z] as [number, number, number], seed: 600 + i * 10 + side, colors: i === 1 ? NEON_POOF : SNOW_POOF, shape: 'ring' as const},
		]),
	);

	return (
		<>
			<Sky t={t} dim={neon ? 0.35 : intro} />
			<hemisphereLight args={['#bfe3ff', '#1a2a3a', (0.55 * bright + 0.12) * Math.PI]} />
			<directionalLight position={[-3, 7, 6]} color="#d8ecff" intensity={(1.05 * bright + 0.18 + neon * 0.32 + k * 0.12) * Math.PI} />
			{/* тёплый свет от логотипа */}
			<pointLight position={[0, 4.5, -5]} color="#ff9a4a" intensity={(1.3 * bright + 0.2) * (1 + k * 0.4)} distance={16} decay={1} />
			{/* контровой неон */}
			<directionalLight position={[-6, 3, -5]} color="#b45cff" intensity={(0.35 + neon * 1.6) * Math.PI} />
			<directionalLight position={[6, 3, -5]} color="#43d9ff" intensity={(0.3 + neon * 1.4) * Math.PI} />

			<Floor t={t} neon={neon} />
			<Backdrop />
			<Trees t={t} />
			<Gifts />
			<HwLogo t={t} assets={assets} dim={neon ? 0.5 : intro} />
			<CubeMorph t={t} assets={assets} />
			<Pc t={t} screen={assets.logo} showAt={SHOW_NEW_AT} />
			<Spheres t={t} />
			<NeonStage t={t} on={neon} low={beat >= PC_FROM_BEAT && beat < PC_TO_BEAT + 3} />
			<Snow t={t} />

			{/* тени */}
			{slots.map((s, i) => {
				const p = poses[i];
				const lift = i === 1 ? p.y : p.y + fs.y;
				const sc = i === 1 ? 1 : fs.scale;
				return (
					<mesh key={`sh${i}`} position={[s[0] + p.x, 0.015, s[2] + p.z]} rotation={[-Math.PI / 2, 0, 0]}>
						<planeGeometry args={[1.5, 1.5]} />
						<meshBasicMaterial map={shadowTex} transparent depthWrite={false} opacity={0.6 * sc * Math.max(0, 1 - lift / 4)} />
					</mesh>
				);
			})}

			{/* я в центре */}
			<Dancer
				skin={assets.me}
				slim={ME.slim}
				pose={poses[1]}
				position={slots[1]}
				glow={glow}
				glowColor={glowColor}
				hat={SANTA_HATS}
				hatSway={hatSway(1)}
				scale={1.04}
			/>
			{/* друзья */}
			{fs.scale > 0.01
				? ([0, 2] as const).map((i, j) => {
						const p = {...poses[i], yaw: poses[i].yaw + fs.spin * (j === 0 ? 1 : -1)};
						return (
							<Dancer
								key={`${k0}-${j}`}
								skin={skins[j]}
								slim={pair[j].slim}
								pose={p}
								position={[slots[i][0], fs.y, slots[i][2]]}
								scale={fs.scale}
								squash={fs.squash}
								glow={glow}
								glowColor={glowColor}
								hat={SANTA_HATS}
								hatSway={hatSway(i)}
							/>
						);
					})
				: null}

			{/* титулы */}
			<TitleCard
				title={ME.title}
				t={t}
				from={meTitleFrom}
				to={meTitleFrom + 3.7}
				position={[poses[1].x, titleY + poses[1].y, poses[1].z + 0.1]}
				quaternion={cam.quaternion}
				width={1.75}
			/>
			{([0, 2] as const).map((i, j) => (
				<TitleCard
					key={`title${k0}-${j}`}
					title={pair[j].title}
					t={t}
					from={pairTitleFrom}
					to={pairTitleFrom + 3.6}
					position={[slots[i][0] + poses[i].x, titleY + fs.y + poses[i].y, slots[i][2] + poses[i].z]}
					quaternion={cam.quaternion}
					width={1.75}
				/>
			))}

			{/* частицы */}
			{bursts.map((b) => (
				<Burst
					key={b.seed}
					t={t}
					at={b.at}
					origin={b.origin}
					count={b.shape === 'ring' ? 26 : 40}
					seed={b.seed}
					colors={b.colors}
					speed={b.shape === 'ring' ? [2, 5] : [2.5, 6.5]}
					shape={b.shape}
					gravity={b.shape === 'ring' ? -6 : -3}
					drag={2}
					life={[0.35, 0.8]}
					size={[0.07, 0.17]}
				/>
			))}
			<Burst t={t} at={beatTime(DROP_BEAT)} origin={[0, 0.1, 0]} count={60} seed={77} colors={NEON_POOF} speed={[3, 9]} shape="ring" gravity={-4} drag={2.2} life={[0.4, 0.9]} size={[0.08, 0.2]} />

			<Bokeh t={t} camPos={cam.position} camQuat={cam.quaternion} />
		</>
	);
};
