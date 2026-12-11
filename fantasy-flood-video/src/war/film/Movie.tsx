import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx, type SfxEvent} from '../Sfx';
import {ACT1} from './act1';
import type {SceneDef} from './scene';
import {SceneView} from './View';

// Фильм целиком: сцены подряд в одном 3D-холсте (мир строится один раз),
// поверх — музыка (три трека, public/war/music.m4a) и звуки Minecraft.

export const MOVIE_FPS = 30;
export const SCENES: SceneDef[] = [...ACT1];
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

export const WarMovie: React.FC = () => {
	const assets = useWarAssets();
	const frame = useCurrentFrame();
	const T = frame / MOVIE_FPS;
	const {def, ft} = sceneAt(T);
	const Overlay = def.overlay;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={1920} height={1080} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
					<SceneView def={def} ft={ft} T={T} assets={assets} />
				</ThreeCanvas>
			) : null}
			{Overlay ? <Overlay t={def.clock.S(ft)} ft={ft} /> : null}
			<Audio src={staticFile('war/music.m4a')} volume={0.85} />
			<Sfx events={ALL_SFX} fps={MOVIE_FPS} />
		</AbsoluteFill>
	);
};
