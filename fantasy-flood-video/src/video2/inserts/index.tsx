import {useThree} from '@react-three/fiber';
import React from 'react';
import * as THREE from 'three';
import type {V2Assets} from '../assets';
import {Cam} from '../Cam';
import {Post, POST_DEFAULT, type PostCfg, type PostFlags} from '../look/Post';
import type {InsertId} from '../script';
import {SCENES_A, type MiniScene} from './scenesA';
import {SCENES_B} from './scenesB';

// Вставки-сценки, которые рисуются прямо в ролике (а не идут готовым видеофайлом).
// Порядок такой: если в public/video2/inserts есть файл вставки — играет он; если файла нет,
// но есть сценка отсюда — рисуется она; иначе ведущий просто остаётся в студии.

const MINI: Record<string, MiniScene> = {...SCENES_A, ...SCENES_B};
export const miniScene = (id: InsertId): MiniScene | null => MINI[id] ?? null;

// у сценки своё небо и свой свет: отражения студии выключаем
const NoEnv: React.FC = () => {
	const scene = useThree((s) => s.scene);
	scene.environment = null;
	return null;
};

// содержимое холста для вставки: t — секунд от её начала, len — её длина
export const MiniStage: React.FC<{scene: MiniScene; t: number; len: number; assets: V2Assets; post: boolean; flags?: PostFlags; seed: number}> = ({scene, t, len, assets, post, flags, seed}) => {
	const c = scene.cam(t, len);
	const pos = new THREE.Vector3(...c.pos);
	const look = new THREE.Vector3(...c.look);
	const cfg: PostCfg = {...POST_DEFAULT, focus: c.focus ?? pos.distanceTo(look), focusRange: c.range ?? 2, bokeh: c.bokeh ?? 3, seed, exposure: POST_DEFAULT.exposure * (scene.exposure ?? 1)};
	return (
		<>
			<color attach="background" args={[scene.bg]} />
			{scene.fog ? <fog attach="fog" args={scene.fog} /> : null}
			<NoEnv />
			<Cam shot={{pos, look, fov: c.fov, roll: c.roll ?? 0}} />
			<scene.Scene t={t} len={len} assets={assets} />
			{post ? <Post cfg={cfg} flags={flags} /> : null}
		</>
	);
};
