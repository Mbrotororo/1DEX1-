import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {Burst} from '../scene/Particles';
import {
	BEAT,
	DANCE_FPS,
	DROP_BEAT,
	END_BEAT,
	GROUP_BEAT,
	GROUP_DROP,
	GROUP_SPOTS,
	ME,
	NEW_FRIENDS,
	PAIRS,
	PAIR_BEATS,
	PC_FROM_BEAT,
	PC_TO_BEAT,
	SANTA_HATS,
	SLOT_X,
	SLOT_Z,
	SPAWN_BEAT,
	SPAWN_SPOTS,
	SPAWN_SPOTS_NEW,
	beatTime,
} from './config';
import {Dancer} from './Dancer';
import {CubeMorph, HwLogo, SHOW_NEW_AT, type LogoAssets} from './Logo';
import {NEUTRAL, dancerPose, mixPose, type Pose} from './moves';
import {Pc} from './Pc';
import {Aurora, STAGE_CURTAINS} from './Aurora';
import {Spheres} from './Spheres';
import {SPAWN_FOG, SpawnWorld} from './Spawn';
import {hash3} from '../lib/rng';
import {TitleParade} from './TitleParade';
import {beatAt, cameraAt, easeIn, easeOut, isNeon, kickPulse, pairIndex, smooth} from './timeline';
import {Backdrop, Bokeh, Floor, Gifts, NeonStage, Sky, Snow, Trees} from './World';
import {radialTexture} from './textures';

export type DanceAssets = LogoAssets & {me: THREE.Texture; friends: [THREE.Texture, THREE.Texture][]; extra: THREE.Texture[]};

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

// Общий танец: пара 4 перепрыгивает на свои места, остальные шестеро
// падают с неба, крутясь, — все приземляются ровно на удар GROUP_BEAT
const GROUP_FALL = 0.9; // доли
const GROUP_FALL_H = 6.5;
const GROUP_FROM = GROUP_BEAT - GROUP_FALL;

const landing = (beat: number) => {
	const d = (beat - GROUP_BEAT) * BEAT;
	return {squash: 1 - 0.28 * Math.exp(-d * 14) * Math.cos(d * 20), air: Math.max(0, 1 - d / 0.25)};
};

const groupFriendState = (beat: number, pair: number, j: number) => {
	const side = j === 0 ? -1 : 1;
	const [sx, sz] = GROUP_SPOTS[pair][j];
	if (beat >= GROUP_BEAT) return {x: sx, y: 0, z: sz, spin: 0, ...landing(beat)};
	const u = (beat - GROUP_FROM) / GROUP_FALL;
	if (pair === PAIRS.length - 1) {
		// пара 4 уже на сцене — прыжок дугой со своего места
		const k = smooth(u);
		return {x: side * SLOT_X + (sx - side * SLOT_X) * k, y: 4 * 1.15 * u * (1 - u), z: SLOT_Z + (sz - SLOT_Z) * k, spin: 0, squash: 1, air: Math.min(1, u * 3)};
	}
	return {x: sx, y: GROUP_FALL_H * (1 - u * u), z: sz, spin: (1 - u) * (1 - u) * Math.PI * 2 * side, squash: 1, air: 1};
};

// Телепорт на спавн: перед SPAWN_BEAT все вытягиваются в тонкий луч и
// исчезают во вспышке, на спавне — вырастают из луча на своих местах
const TP_OUT = 0.7; // доли
const TP_IN = 0.8;
const teleport = (beat: number) => {
	if (beat < SPAWN_BEAT - TP_OUT) return {k: 1, squash: 1, lift: 0};
	if (beat < SPAWN_BEAT) {
		const u = easeIn((beat - SPAWN_BEAT + TP_OUT) / TP_OUT);
		return {k: 1 - 0.78 * u, squash: 1 + 2.4 * u, lift: 0.5 * u};
	}
	const u = (beat - SPAWN_BEAT) / TP_IN;
	if (u >= 1) return {k: 1, squash: 1, lift: 0};
	const e = easeOut(u);
	return {k: 0.22 + 0.78 * e, squash: 1 + 2.4 * (1 - e) - 0.12 * Math.sin(u * Math.PI), lift: 0.5 * (1 - e)};
};

// Фиолетовые частицы портала вокруг каждого, кто телепортируется
const PORTAL = ['#b04cff', '#e08cff', '#ffffff', '#7a3cff'];
const PER_CENTER = 40;
const PortalSwirl: React.FC<{t: number; centers: [number, number, number][]; on: number}> = ({t, centers, on}) => {
	const tex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)', 64, 0.25), []);
	const geo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		const n = 16 * PER_CENTER;
		g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
		const col = new Float32Array(n * 3);
		const c = new THREE.Color();
		for (let i = 0; i < n; i++) {
			c.set(PORTAL[Math.floor(hash3(i, 3, 1, 5) * PORTAL.length)]);
			col.set([c.r, c.g, c.b], i * 3);
		}
		g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
		return g;
	}, []);
	const mat = useMemo(() => new THREE.PointsMaterial({size: 0.24, map: tex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}), [tex]);
	mat.opacity = on;
	useLayoutEffect(() => {
		const a = geo.getAttribute('position') as THREE.BufferAttribute;
		centers.forEach((c, ci) => {
			for (let j = 0; j < PER_CENTER; j++) {
				const i = ci * PER_CENTER + j;
				const h1 = hash3(i, 1, 0, 7);
				const h2 = hash3(i, 2, 0, 7);
				const h3 = hash3(i, 3, 0, 7);
				const ang = h1 * Math.PI * 2 + t * (3 + h2 * 2.5);
				const r = 0.5 + h2 * 0.45;
				const y = ((h3 + t * (0.7 + h1 * 0.6)) % 1) * 2.7;
				a.setXYZ(i, c[0] + Math.cos(ang) * r, c[1] + y, c[2] + Math.sin(ang) * r);
			}
		});
		a.needsUpdate = true;
		geo.setDrawRange(0, centers.length * PER_CENTER);
	}, [t, centers, geo]);
	if (on <= 0.01) return null;
	return <points geometry={geo} material={mat} frustumCulled={false} />;
};

type Drawn = {key: string; skin: THREE.Texture; slim: boolean; pose: Pose; pos: [number, number, number]; scale: number; squash: number; seed: number};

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
	// брейк перед общим танцем — чуть темнее, на ударе снова светло
	const pause = beat >= END_BEAT && beat < GROUP_BEAT ? 1 - Math.min(1, ((beat - END_BEAT) * BEAT) / 1.1) * 0.35 : 1;
	const bright = (1 - neon) * intro * pause;
	// после 40-й секунды снег усиливается
	const heavy = smooth((beat - GROUP_BEAT + 0.5) / 6);

	const fog = useMemo(() => new THREE.FogExp2('#0d2433', 0.03), []);
	const spawnFog = beat >= SPAWN_BEAT;
	fog.color.set(spawnFog ? SPAWN_FOG : neon ? '#090a1c' : '#0f2a3a');
	fog.density = spawnFog ? 0.0105 : neon ? 0.05 : 0.028 + heavy * 0.005;
	useLayoutEffect(() => {
		scene.fog = fog;
	}, [scene, fog]);

	const shadowTex = useMemo(() => radialTexture('rgba(0,0,0,0.85)', 'rgba(0,0,0,0)', 64, 0.4), []);

	// ---------------------------------------------------------------- танцоры
	const glow = neon * (0.75 + k * 0.25);
	const glowColor = beat >= 40 && beat < 60 ? '#43e4ff' : '#b45cff';
	const poses = ([-1, 0, 1] as const).map((side) => dancerPose(t, side));

	const drawn: Drawn[] = [{key: 'me', skin: assets.me, slim: ME.slim, pose: poses[1], pos: [0, 0, 0], scale: 1.04, squash: 1, seed: 1}];
	if (beat < GROUP_FROM) {
		// пары по очереди: слева и справа от меня
		const k0 = pairIndex(beat);
		const fs = friendState(beat, k0);
		if (fs.scale > 0.01) {
			([0, 1] as const).forEach((j) => {
				const i = j === 0 ? 0 : 2;
				let p = poses[i];
				if (fs.air > 0) p = mixPose(p, AIR_POSE, fs.air);
				drawn.push({
					key: `${k0}-${j}`,
					skin: assets.friends[k0][j],
					slim: PAIRS[k0][j].slim,
					pose: {...p, yaw: p.yaw + fs.spin * (j === 0 ? 1 : -1)},
					pos: [(j === 0 ? -1 : 1) * SLOT_X, fs.y, SLOT_Z],
					scale: fs.scale,
					squash: fs.squash,
					seed: i,
				});
			});
		}
	} else if (beat < SPAWN_BEAT) {
		// все девять на сцене
		PAIRS.forEach((pair, n) =>
			([0, 1] as const).forEach((j) => {
				const g = groupFriendState(beat, n, j);
				let p = poses[j === 0 ? 0 : 2];
				if (g.air > 0) p = mixPose(p, AIR_POSE, g.air);
				drawn.push({key: `${n}-${j}`, skin: assets.friends[n][j], slim: pair[j].slim, pose: {...p, yaw: p.yaw + g.spin}, pos: [g.x, g.y, g.z], scale: 1, squash: g.squash, seed: 3 + n * 2 + j});
			}),
		);
	} else {
		// спавн: все девять и ещё четверо
		PAIRS.forEach((pair, n) =>
			([0, 1] as const).forEach((j) => {
				const [x, z] = SPAWN_SPOTS[n][j];
				drawn.push({key: `s${n}-${j}`, skin: assets.friends[n][j], slim: pair[j].slim, pose: poses[j === 0 ? 0 : 2], pos: [x, 0, z], scale: 1, squash: 1, seed: 3 + n * 2 + j});
			}),
		);
		NEW_FRIENDS.forEach((f, i) => {
			const [x, z] = SPAWN_SPOTS_NEW[i];
			drawn.push({key: `n${i}`, skin: assets.extra[i], slim: f.slim, pose: poses[i % 2 === 0 ? 0 : 2], pos: [x, 0, z], scale: 1, squash: 1, seed: 20 + i});
		});
	}
	// телепорт: вытягивание в луч и появление
	const tp = teleport(beat);
	if (tp.k !== 1 || tp.squash !== 1) {
		for (const d of drawn) {
			d.scale *= tp.k;
			d.squash *= tp.squash;
			d.pos = [d.pos[0], d.pos[1] + tp.lift, d.pos[2]];
		}
	}
	const onSpawn = beat >= SPAWN_BEAT;
	const portalOn = beat < SPAWN_BEAT ? smooth((beat - SPAWN_BEAT + 1.3) / 1.0) : 1 - smooth((beat - SPAWN_BEAT - 0.4) / 1.2);
	const portalCenters = drawn.map((d) => [d.pos[0], 0, d.pos[2]] as [number, number, number]);
	const hatSway = (d: Drawn) => Math.sin(t * 7 + d.seed) * 0.5 + d.pose.roll * 1.5;

	// облачка при смене пар
	const bursts = PAIR_BEATS.slice(1).flatMap((pb, i) =>
		[-1, 1].flatMap((side) => [
			{at: beatTime(pb) - 0.06, origin: [side * SLOT_X, 1.4, SLOT_Z] as [number, number, number], seed: 500 + i * 10 + side, colors: SNOW_POOF, shape: 'sphere' as const},
			{at: beatTime(pb + FALL_BEATS), origin: [side * SLOT_X, 0.1, SLOT_Z] as [number, number, number], seed: 600 + i * 10 + side, colors: i === 1 ? NEON_POOF : SNOW_POOF, shape: 'ring' as const},
		]),
	);
	// кольца портала там, где все появляются на спавне
	[...SPAWN_SPOTS.flat(), ...SPAWN_SPOTS_NEW, [0, 0] as [number, number]].forEach(([x, z], i) =>
		bursts.push({at: beatTime(SPAWN_BEAT) + 0.05, origin: [x, 0.1, z], seed: 900 + i, colors: NEON_POOF, shape: 'ring' as const}),
	);
	// снежные кольца там, где все приземляются на удар
	GROUP_SPOTS.forEach((pair, n) => pair.forEach(([x, z], j) => bursts.push({at: beatTime(GROUP_BEAT), origin: [x, 0.1, z], seed: 700 + n * 10 + j, colors: SNOW_POOF, shape: 'ring' as const})));

	return (
		<>
			{onSpawn ? (
				<>
					{/* новогодний спавн днём: ровный белый свет */}
					<hemisphereLight args={['#ffffff', '#b9c6d3', 1.05 * Math.PI]} />
					<directionalLight position={[-4, 9, 7]} color="#ffffff" intensity={(1.25 + k * 0.1) * Math.PI} />
					<SpawnWorld t={t} logo={assets.logo} />
				</>
			) : (
				<>
					<Sky t={t} dim={neon ? 0.35 : intro} />
					<Aurora t={t} curtains={STAGE_CURTAINS} dim={neon ? 0.45 : intro} />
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
				</>
			)}
			<Snow t={t} heavy={heavy} />
			<PortalSwirl t={t} centers={portalCenters} on={portalOn} />

			{/* тени */}
			{drawn.map((d) => (
				<mesh key={`sh-${d.key}`} position={[d.pos[0] + d.pose.x, 0.015, d.pos[2] + d.pose.z]} rotation={[-Math.PI / 2, 0, 0]}>
					<planeGeometry args={[1.5, 1.5]} />
					<meshBasicMaterial map={shadowTex} transparent depthWrite={false} opacity={0.6 * Math.min(1, d.scale) * Math.max(0, 1 - (d.pos[1] + d.pose.y) / 4)} />
				</mesh>
			))}

			{/* я в центре и друзья */}
			{drawn.map((d) => (
				<Dancer key={d.key} skin={d.skin} slim={d.slim} pose={d.pose} position={d.pos} scale={d.scale} squash={d.squash} glow={glow} glowColor={glowColor} hat={SANTA_HATS} hatSway={hatSway(d)} />
			))}

			{/* пролёт всех титулов в конце */}
			<TitleParade t={t} quaternion={cam.quaternion} />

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
			{/* удар на 40-й секунде и второй дроп — большие снежные волны */}
			<Burst t={t} at={beatTime(GROUP_BEAT)} origin={[0, 0.1, -1]} count={90} seed={78} colors={SNOW_POOF} speed={[4, 12]} shape="ring" gravity={-3} drag={2} life={[0.5, 1.1]} size={[0.09, 0.22]} />
			<Burst t={t} at={beatTime(GROUP_DROP)} origin={[0, 0.1, -1]} count={90} seed={79} colors={SNOW_POOF} speed={[4, 12]} shape="ring" gravity={-3} drag={2} life={[0.5, 1.1]} size={[0.09, 0.22]} />

			<Bokeh t={t} camPos={cam.position} camQuat={cam.quaternion} heavy={heavy} />
		</>
	);
};
