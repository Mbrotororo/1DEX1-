import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx, type SfxEvent} from '../Sfx';
import {ACT1} from './act1';
import {ACT2} from './act2';
import {ACT3} from './act3';
import type {SceneDef} from './scene';
import {SceneView} from './View';

// Фильм целиком: сцены подряд в одном 3D-холсте (мир строится один раз),
// поверх — музыка (три трека, public/war/music.m4a) и звуки Minecraft.

// музыка тихо, только фоном (просьба 1DEX1)
const MUSIC = 0.3;

export const MOVIE_FPS = 30;
export const SCENES: SceneDef[] = [...ACT1, ...ACT2, ...ACT3];
export const STARTS: number[] = [];
{
	let s = 0;
	for (const sc of SCENES) {
		STARTS.push(s);
		s += sc.len;
	}
}
export const MOVIE_LEN = SCENES.reduce((s, x) => s + x.len, 0);
export const MOVIE_FRAMES = Math.round(MOVIE_LEN * MOVIE_FPS);
const ALL_SFX: SfxEvent[] = SCENES.flatMap((sc, i) => sc.sfx.map((e) => ({...e, t: e.t + STARTS[i]})));

export const sceneAt = (T: number) => {
	let i = 0;
	while (i + 1 < SCENES.length && T >= STARTS[i + 1]) i++;
	return {i, def: SCENES[i], ft: T - STARTS[i]};
};

const mixAt = (T: number) => {
	const {def, ft} = sceneAt(T);
	return def.audio?.(ft) ?? {muffle: 0, gain: 1};
};

export const WarMovie: React.FC = () => {
	const assets = useWarAssets();
	const frame = useCurrentFrame();
	const T = frame / MOVIE_FPS;
	const {def, ft} = sceneAt(T);
	const Overlay = def.overlay;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<AbsoluteFill style={{filter: def.filter?.(def.clock.S(ft), ft)}}>
					<ThreeCanvas width={1920} height={1080} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
						<SceneView def={def} ft={ft} T={T} assets={assets} />
					</ThreeCanvas>
				</AbsoluteFill>
			) : null}
			{Overlay ? <Overlay t={def.clock.S(ft)} ft={ft} /> : null}
			{/* музыка: в виде глазами — глухая копия трека (низкие частоты), громкость по сцене */}
			<Audio src={staticFile('war/music.m4a')} volume={(f) => MUSIC * (1 - mixAt(f / MOVIE_FPS).muffle) * mixAt(f / MOVIE_FPS).gain} />
			<Audio src={staticFile('war/music_muffled.m4a')} volume={(f) => MUSIC * mixAt(f / MOVIE_FPS).muffle * mixAt(f / MOVIE_FPS).gain} />
			<Sfx events={ALL_SFX} fps={MOVIE_FPS} />
		</AbsoluteFill>
	);
};
