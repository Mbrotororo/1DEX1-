import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {useWarAssets} from './assets';
import {LineupScene} from './LineupScene';
import {Sfx} from './Sfx';
import {DROP_SFX, DropScene} from './DropScene';
import {FieldPreview, TestScene} from './TestScene';
import {SFX} from './testDuel';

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
			<Sfx events={SFX} fps={WAR_FPS} />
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

export const WarField: React.FC = () => {
	const assets = useWarAssets();
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={WAR_W} height={WAR_H} flat camera={{fov: 50, near: 0.1, far: 900}} gl={{antialias: true}}>
					<FieldPreview assets={assets} />
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};

// Вылет FunTime из разлома (Free Fire): общий план + полёт с Пионером
export const WarDrop: React.FC = () => {
	const assets = useWarAssets();
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={WAR_W} height={WAR_H} flat camera={{fov: 44, near: 0.1, far: 900}} gl={{antialias: true}}>
					<DropScene assets={assets} />
				</ThreeCanvas>
			) : null}
			<Sfx events={DROP_SFX} fps={WAR_FPS} />
		</AbsoluteFill>
	);
};
