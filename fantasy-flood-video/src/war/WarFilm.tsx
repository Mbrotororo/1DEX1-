import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {useWarAssets} from './assets';
import {LineupScene} from './LineupScene';
import {TestScene} from './TestScene';

export const WAR_FPS = 30;
export const WAR_W = 1920;
export const WAR_H = 1080;

export const WarTest: React.FC = () => {
	const assets = useWarAssets();
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={WAR_W} height={WAR_H} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
					<TestScene assets={assets} />
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};

// Проверка хвата оружия у всех бойцов (см. LineupScene)
export const WarLineup: React.FC = () => {
	const assets = useWarAssets();
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={WAR_W} height={WAR_H} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
					<LineupScene assets={assets} />
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};
