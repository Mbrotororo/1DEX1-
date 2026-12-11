import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx, type SfxEvent} from '../Sfx';
import type {SceneDef} from '../film/scene';
import {SceneView} from '../film/View';
import {INTRO_A} from './scenesA';
import {INTRO_B} from './scenesB';
import {INTRO_C} from './scenesC';
import {VOICE_LINES} from './voice';

// Начало фильма (~2.5 мин): городок ночью, звонок Нефора, бар, Кислота,
// сбор в горах, скачка и выход на поле. Музыка — два трека, которые прислал
// 1DEX1 (public/war/intro, в репозиторий не кладём): первый — дома и в баре,
// «Я свободен» — горы и дорога на поле. В местах под голос музыка тише.

export const INTRO_FPS = 30;
export const INTRO_SCENES: SceneDef[] = [...INTRO_A, ...INTRO_B, ...INTRO_C];
export const INTRO_STARTS: number[] = [];
{
	let s = 0;
	for (const sc of INTRO_SCENES) {
		INTRO_STARTS.push(s);
		s += sc.len;
	}
}
export const INTRO_LEN = INTRO_SCENES.reduce((s, x) => s + x.len, 0);
export const INTRO_FRAMES = Math.round(INTRO_LEN * INTRO_FPS);
const ALL_SFX: SfxEvent[] = INTRO_SCENES.flatMap((sc, i) => sc.sfx.map((e) => ({...e, t: e.t + INTRO_STARTS[i]})));
export const startOf = (id: string) => INTRO_STARTS[INTRO_SCENES.findIndex((s) => s.id === id)] ?? 0;

const sceneAt = (T: number) => {
	let i = 0;
	while (i + 1 < INTRO_SCENES.length && T >= INTRO_STARTS[i + 1]) i++;
	return {i, def: INTRO_SCENES[i], ft: T - INTRO_STARTS[i]};
};

export const IntroMovie: React.FC = () => {
	const assets = useWarAssets();
	const frame = useCurrentFrame();
	const T = frame / INTRO_FPS;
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
			<IntroMusic />
			<Sfx events={ALL_SFX} fps={INTRO_FPS} />
		</AbsoluteFill>
	);
};

// ------------------------------------------------------------------ музыка
// музыка тихо, только фоном (просьба 1DEX1): голоса и звуки — громче
const MUSIC = 0.3;
const IntroMusic: React.FC = () => {
	const ride = startOf('gather');
	const end = INTRO_LEN;
	return (
		<>
			<Audio src={staticFile('war/intro/track_home.m4a')} volume={(f) => MUSIC * duck(f / INTRO_FPS)} />
			{ride > 0 ? (
				<Sequence from={Math.round(ride * INTRO_FPS)}>
					<Audio
						src={staticFile('war/intro/svoboden.mp3')}
						trimBefore={Math.round(SVOB_FROM * INTRO_FPS)}
						volume={(f) => {
							const t = f / INTRO_FPS;
							const T = ride + t;
							return MUSIC * Math.min(1, t / 1.5) * Math.min(1, Math.max(0, (end - T) / 3)) * duck(T);
						}}
					/>
				</Sequence>
			) : null}
		</>
	);
};

// «Я свободен»: с тихой части перед последним припевом — громкая часть (283.4 с
// трека) начинается, когда все срываются в галоп
export const SVOB_FROM = 263.4;

// Места под голос во времени начала фильма (сцены, которых нет, пропускаются)
export const VOICE = VOICE_LINES.filter((l) => INTRO_SCENES.some((s) => s.id === l.scene)).map((l) => ({...l, t: startOf(l.scene) + l.t}));
const duck = (T: number) => {
	let k = 0;
	for (const v of VOICE) {
		const a = Math.min(1, Math.max(0, (T - (v.t - 0.3)) / 0.3));
		const b = Math.min(1, Math.max(0, (v.t + v.len + 0.4 - T) / 0.4));
		k = Math.max(k, Math.min(a, b));
	}
	return 1 - 0.5 * k;
};
