import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import React, {useLayoutEffect} from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {useWarAssets, type WarAssets} from '../assets';
import {Fighter} from '../Fighter';
import {cuts, fixed} from '../film/common';
import {faceTo, v3, who} from '../film/kit';
import {scene} from '../film/scene';
import {SceneView} from '../film/View';
import {DAY} from '../part2/common';
import {P3_ARMY, P3_FUNTIME, P3_HOLYWORLD} from '../part3/army';
import {LiveStage} from '../part3/live';
import {P, mirrorP, type FPose} from '../rig';
import {FUNTIME, HOLYWORLD, PLAYERS, type FighterDef} from '../roster';
import {leftAt, matsAt, rightAt} from '../stage';

// Превью фильма (обложка 1920×1080), постер «команда в кадре»: 1DEX1 в центре
// без оружия, слева Нефор, справа Пионер — все без брони и смотрят в камеру.
// Спавн HolyWorld и схватки за спинами — в размытии (глубина резкости), герои
// резкие, с тёплым ключевым и цветным контровым светом. Своего текста нет.

export const THUMB_W = 1920;
export const THUMB_H = 1080;

const T = 1.6; // кадр обложки
const CAM = {pos: v3(0, 1.85, 2.45), look: v3(0, 1.8, -1.5), fov: 52};

const melee = (d: FighterDef): FighterDef => (d.left === 'bow' ? {...d, right: 'netherite_sword', left: undefined} : d);

// 1DEX1: без оружия, стоит уверенно, руки чуть в стороны
const ME: FPose = P({lRf: 0.12, kR: 0.12, lRo: 0.16, lLf: -0.08, kL: 0.1, lLo: 0.16, lean: 0.05, twist: -0.08, aRf: 0.12, aRo: 0.22, eR: 0.4, aLf: 0.12, aLo: 0.22, eL: 0.4});
// Нефор и Пионер: оружие опущено вниз и в сторону — лица открыты
const SIDE: FPose = P({lRf: 0.15, kR: 0.2, lRo: 0.12, lLf: -0.12, kL: 0.15, lLo: 0.12, lean: 0.05, aRf: 0.25, aRo: 0.5, eR: 0.45, wpR: 3.0, wrR: -0.5, aLf: 0.15, aLo: 0.22, eL: 0.45, wpL: 1.0});
// справа от 1DEX1 бойцы держат оружие в левой (внешней) руке
const lefty = (d: FighterDef): FighterDef => ({...d, left: d.right, right: d.left === 'shield' ? undefined : d.left});

type Hero = {def: FighterDef; at: THREE.Vector3; pose: FPose; turn: number};
const bare = (d: FighterDef): FighterDef => ({...d, armor: {kind: 'iron'}});
const LINEUP: Hero[] = [
	{def: {...bare(who('me')), right: undefined, left: undefined}, at: v3(0, 0, 0), pose: ME, turn: 0},
	{def: bare(who('nefor')), at: v3(-1.5, 0, -0.7), pose: SIDE, turn: 0.3},
	{def: bare(lefty(who('pioner'))), at: v3(1.5, 0, -0.7), pose: {...mirrorP(SIDE), wrL: -mirrorP(SIDE).wrL}, turn: -0.3},
];
const HERO_IDS = new Set(LINEUP.map((h) => h.def.id));

const build = () => {
	const st = new LiveStage();
	const heroes = LINEUP.map((h) => {
		const p = st.add(h.def, h.at, faceTo(h.at, CAM.pos) + h.turn, h.pose);
		st.watch(p, 0, CAM.pos.clone());
		return p;
	});
	// схватки на площади за спинами героев (в кадре — размытые)
	const E = Math.PI / 2;
	const hw = [...HOLYWORLD, ...P3_HOLYWORLD].filter((d) => !HERO_IDS.has(d.id)).map(melee);
	const ft = [...FUNTIME, ...PLAYERS, ...P3_FUNTIME].filter((d) => !HERO_IDS.has(d.id)).map(melee);
	const spots: [number, number][] = [
		[-1.5, -7.5],
		[5.5, -7.0],
		[-7.5, -8.5],
		[1.8, -11],
		[-4.5, -12.5],
		[8.5, -12],
		[-10, -14],
		[-1, -16],
		[5, -17],
		[11, -18],
		[-6.5, -19],
		[2, -22],
	];
	spots.forEach(([x, z], i) => {
		const [a, b] = st.duo(hw[i % hw.length], ft[(i * 3) % ft.length], v3(x, 0, z), E + Math.sin(i * 2.3) * 0.4, 2.4);
		st.brawl(a, b, 0, T + 1, 40 + i * 7, undefined, {quiet: true});
	});
	return {b: st.build(T + 1), heroes};
};

const S = build();
const HERO_ACTORS = S.heroes.map((p) => p.a);

// фон: спавн и схватки без героев
export const THUMB_SCENE = scene('thumb', T + 1, S.b, {
	mood: () => DAY({snow: 0.7}),
	world: 'spawn3',
	hide: (id) => HERO_IDS.has(id),
	shots: cuts(S.b, T + 1, [[0, fixed(CAM.pos, CAM.pos, CAM.look, CAM.look, CAM.fov)]]),
});

// передний план: только герои, свой свет, прозрачный фон
const Heroes: React.FC<{assets: WarAssets}> = ({assets}) => {
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useLayoutEffect(() => {
		camera.position.copy(CAM.pos);
		camera.up.set(0, 1, 0);
		camera.lookAt(CAM.look);
		camera.fov = CAM.fov;
		camera.updateProjectionMatrix();
	});
	return (
		<>
			<hemisphereLight args={['#e4eeff', '#6a5a66', 0.95 * Math.PI]} />
			{/* тёплый ключевой спереди-справа, холодный контровой сзади-слева, тёплый сзади-справа */}
			<directionalLight position={[2.5, 3.5, 6]} color="#fff0d8" intensity={1.55 * Math.PI} />
			<directionalLight position={[-6, 2.5, -4]} color="#5fb4ff" intensity={1.6 * Math.PI} />
			<directionalLight position={[6, 2.5, -4]} color="#ff7a4a" intensity={1.3 * Math.PI} />
			{HERO_ACTORS.map((a) => (
				<Fighter
					key={a.def.id}
					def={a.def}
					assets={assets}
					mats={matsAt(a, T)}
					look={{hurt: 0, glow: 0.8, alpha: 1, time: T, blood: 0, eyes: 0}}
					right={rightAt(a, T) ?? null}
					left={leftAt(a, T) ?? null}
				/>
			))}
		</>
	);
};

export const WarThumb: React.FC = () => {
	const assets = useWarAssets(P3_ARMY);
	const ft = THUMB_SCENE.clock.F(T);
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<>
					{/* фон в мягком размытии, сочный */}
					<AbsoluteFill style={{filter: 'blur(5px) brightness(1.0) saturate(1.6) contrast(1.04)', transform: 'scale(1.02)'}}>
						<ThreeCanvas width={THUMB_W} height={THUMB_H} flat camera={{fov: CAM.fov, near: 0.05, far: 900}} gl={{antialias: true}}>
							<SceneView def={THUMB_SCENE} ft={ft} T={ft} assets={assets} />
						</ThreeCanvas>
					</AbsoluteFill>
					{/* герои резкие, со светлым ореолом по контуру */}
					<AbsoluteFill style={{filter: 'saturate(1.4) contrast(1.08) brightness(1.04) drop-shadow(0 0 10px rgba(255,255,255,0.5)) drop-shadow(0 0 28px rgba(140,200,255,0.35))'}}>
						<ThreeCanvas width={THUMB_W} height={THUMB_H} flat camera={{fov: CAM.fov, near: 0.05, far: 900}} gl={{antialias: true, alpha: true}}>
							<Heroes assets={assets} />
						</ThreeCanvas>
					</AbsoluteFill>
				</>
			) : null}
			{/* холодный HolyWorld слева, огненный FunTime справа */}
			<AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(40,140,255,0.3) 0%, rgba(40,140,255,0.0) 35%, rgba(255,90,40,0.0) 65%, rgba(255,80,30,0.3) 100%)', mixBlendMode: 'overlay'}} />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.35) 100%)'}} />
		</AbsoluteFill>
	);
};
