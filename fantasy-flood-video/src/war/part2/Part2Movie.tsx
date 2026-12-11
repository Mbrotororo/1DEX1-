import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx, type SfxEvent} from '../Sfx';
import type {SceneDef} from '../film/scene';
import {SceneView} from '../film/View';
import {END_T} from './common';
import {P2_SCENES} from './scenes';
import {P2_VOICE} from './voice';

// Вторая часть «Предатель» (8:00): Дедлонели охраняет ПК, Кислота возвращается,
// 1DEX1 сговаривается с ним, убивает SMYRF, одним ударом — Кислоту и Дедлонели,
// а Bloodu мстит за Дедлонели. В конце Кислота опять возрождается.

export const P2_FPS = 30;
// на поле экран ПК и логотип — как в конце первой части
export const P2_LIST: SceneDef[] = P2_SCENES.map((s) => (s.world === 'town' || s.frozenT !== undefined ? s : {...s, frozenT: END_T}));
export const P2_STARTS: number[] = [];
{
	let s = 0;
	for (const sc of P2_LIST) {
		P2_STARTS.push(s);
		s += sc.len;
	}
}
export const P2_LEN = P2_LIST.reduce((s, x) => s + x.len, 0);
export const P2_FRAMES = Math.round(P2_LEN * P2_FPS);
const ALL_SFX: SfxEvent[] = P2_LIST.flatMap((sc, i) => sc.sfx.map((e) => ({...e, t: e.t + P2_STARTS[i]})));
export const p2StartOf = (id: string) => P2_STARTS[P2_LIST.findIndex((s) => s.id === id)] ?? 0;

const sceneAt = (T: number) => {
	let i = 0;
	while (i + 1 < P2_LIST.length && T >= P2_STARTS[i + 1]) i++;
	return {i, def: P2_LIST[i], ft: T - P2_STARTS[i]};
};
const mixAt = (T: number) => {
	const {def, ft} = sceneAt(T);
	return def.audio?.(ft) ?? {muffle: 0, gain: 1};
};

export const Part2Movie: React.FC = () => {
	const assets = useWarAssets();
	const frame = useCurrentFrame();
	const T = frame / P2_FPS;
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
			<Part2Music />
			<Sfx events={ALL_SFX} fps={P2_FPS} />
		</AbsoluteFill>
	);
};

// ------------------------------------------------------------------ музыка
// Треки первой части и трейлерный трек, который прислал 1DEX1 (public/war/part2,
// в репозиторий не кладём). Музыка фоном, в местах под голос — тише.
const MUSIC = 0.3;
type Seg = {src: string; at: string; dt?: number; from: number; len: number; fadeIn: number; fadeOut: number; vol?: number};
// at — сцена, с которой начинается кусок (dt — сдвиг от её начала); from — секунда трека
const SEGS: Seg[] = [
	// рассвет, Дедлонели, Кислота в баре — домашний трек начала первой части
	{src: 'war/intro/track_home.m4a', at: 'p2-dawn', from: 0, len: 103, fadeIn: 2, fadeOut: 3},
	// ночная драка у ПК и сделка — первый трек середины (противостояние)
	{src: 'war/music.m4a', at: 'p2-night', from: 0, len: 100, fadeIn: 1.5, fadeOut: 3},
	// смерть SMYRF, ложь, лук — «Псалом»
	{src: 'war/music.m4a', at: 'p2-smyrf', from: 158, len: 105, fadeIn: 1.5, fadeOut: 3},
	// штурм, предательство, месть — трейлерный трек: вступает с первой волной штурма,
	// обрывается на ударе, которым Bloodu убивает 1DEX1 (дальше только ветер)
	{src: 'war/part2/trailer.mp3', at: 'p2-storm', dt: 12.1, from: 0, len: 121.6, fadeIn: 0.5, fadeOut: 0.3},
	// финал — тихий хвост «Псалома»
	{src: 'war/music.m4a', at: 'p2-end', from: 272, len: 27, fadeIn: 2, fadeOut: 3, vol: 0.8},
];

const Part2Music: React.FC = () => (
	<>
		{SEGS.map((g, i) => {
			const start = p2StartOf(g.at) + (g.dt ?? 0);
			const len = Math.min(g.len, P2_LEN - start);
			if (len <= 0) return null;
			return (
				<Sequence key={i} from={Math.round(start * P2_FPS)} durationInFrames={Math.round(len * P2_FPS)}>
					<Audio
						src={staticFile(g.src)}
						trimBefore={Math.round(g.from * P2_FPS)}
						volume={(f) => {
							const t = f / P2_FPS;
							const k = Math.min(1, t / g.fadeIn) * Math.min(1, Math.max(0, (len - t) / g.fadeOut));
							const m = mixAt(start + t);
							return MUSIC * (g.vol ?? 1) * k * m.gain * duck(start + t);
						}}
					/>
				</Sequence>
			);
		})}
	</>
);

// места под голос во времени второй части
export const P2_VOICE_T = P2_VOICE.filter((l) => P2_LIST.some((s) => s.id === l.scene)).map((l) => ({...l, t: p2StartOf(l.scene) + l.t}));
const duck = (T: number) => {
	let k = 0;
	for (const v of P2_VOICE_T) {
		const a = Math.min(1, Math.max(0, (T - (v.t - 0.3)) / 0.3));
		const b = Math.min(1, Math.max(0, (v.t + v.len + 0.4 - T) / 0.4));
		k = Math.max(k, Math.min(a, b));
	}
	return 1 - 0.5 * k;
};
