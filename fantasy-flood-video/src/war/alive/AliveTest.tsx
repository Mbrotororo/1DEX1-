import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, getInputProps, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx} from '../Sfx';
import {SceneView} from '../film/View';
import {P3_ARMY} from '../part3/army';
import {LIVE_FPS, LIVE_FRAMES, LIVE_SCENE} from '../part3/LiveTest';
import {AliveLook} from './look';

// Пробник «живого» движка: тот же бой, что в WarLive3, но с новой картинкой
// (тени, затенение, свечение, цвет) и новыми движениями. {"old": true} — как было.
export const ALIVE_W = 1920;
export const ALIVE_H = 1080;
export const ALIVE_FPS = LIVE_FPS;
export const ALIVE_FRAMES = LIVE_FRAMES;
const OLD = typeof window !== 'undefined' && (getInputProps() as {old?: boolean}).old === true;

export const AliveTest: React.FC = () => {
	const assets = useWarAssets(P3_ARMY);
	const frame = useCurrentFrame();
	const ft = frame / ALIVE_FPS;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={ALIVE_W} height={ALIVE_H} flat shadows={!OLD} camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: !OLD ? false : true}}>
					<SceneView def={LIVE_SCENE} ft={ft} T={ft} assets={assets} />
					{OLD ? null : <AliveLook preset="day" />}
				</ThreeCanvas>
			) : null}
			<Sfx events={LIVE_SCENE.sfx} fps={ALIVE_FPS} />
		</AbsoluteFill>
	);
};
