import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, Audio, getInputProps, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../../assets';
import {Sfx, type SfxEvent} from '../../Sfx';
import type {SceneDef} from '../../film/scene';
import {SceneView} from '../../film/View';
import {END_T} from '../../part2/common';
import {P3_ARMY} from '../army';
import {useP3Tex} from '../p3tex';
import {P3_SCENES} from './scenes';
import {P3_VOICE} from './voice';

// Третья часть «Последний заряд» (10:00): Кислота и 1DEX1 встают из снега —
// у Кислоты якорь возрождения, один заряд на двоих. Bloodu приносит ПК на спавн
// HolyWorld и созывает своих; FunTime выходит из разлома прямо на площади спавна.
// 1DEX1 бежит сквозь армию на холм к якорю, заряжает его светокамнем и кликает:
// взрыв уносит Кислоту, 1DEX1 и всю армию FunTime. Рассвет над спавном.

export const P3_FPS = 30;
// на поле экран ПК и логотип — как в конце второй части
export const P3_LIST: SceneDef[] = P3_SCENES.map((s) => (s.world === 'town' || s.world === 'spawn3' || s.frozenT !== undefined ? s : {...s, frozenT: END_T}));
export const P3_STARTS: number[] = [];
{
	let s = 0;
	for (const sc of P3_LIST) {
		P3_STARTS.push(s);
		s += sc.len;
	}
}
export const P3_LEN = P3_LIST.reduce((s, x) => s + x.len, 0);
export const P3_FRAMES = Math.round(P3_LEN * P3_FPS);
const ALL_SFX: SfxEvent[] = P3_LIST.flatMap((sc, i) => sc.sfx.map((e) => ({...e, t: e.t + P3_STARTS[i]})));
export const p3StartOf = (id: string) => P3_STARTS[P3_LIST.findIndex((s) => s.id === id)] ?? 0;
const has = (id: string) => P3_LIST.some((s) => s.id === id);

const sceneAt = (T: number) => {
	let i = 0;
	while (i + 1 < P3_LIST.length && T >= P3_STARTS[i + 1]) i++;
	return {i, def: P3_LIST[i], ft: T - P3_STARTS[i]};
};
const mixAt = (T: number) => {
	const {def, ft} = sceneAt(T);
	return def.audio?.(ft) ?? {muffle: 0, gain: 1};
};

// Звук рендерим отдельно с {"audioOnly": true}: без тяжёлой 3D-сцены Remotion успевает
// записать звуки каждого кадра (под нагрузкой он теряет их на отдельных кадрах — щелчки и дыры в музыке).
const AUDIO_ONLY = (getInputProps() as {audioOnly?: boolean}).audioOnly === true;

export const Part3Movie: React.FC = () => {
	if (AUDIO_ONLY) return <Part3Sound />;
	return <Part3Picture />;
};

const Part3Sound: React.FC = () => (
	<AbsoluteFill style={{backgroundColor: '#000'}}>
		<Part3Music />
		<Sfx events={ALL_SFX} fps={P3_FPS} />
	</AbsoluteFill>
);

const Part3Picture: React.FC = () => {
	const assets = useWarAssets(P3_ARMY);
	const tex = useP3Tex();
	const frame = useCurrentFrame();
	const T = frame / P3_FPS;
	const {def, ft} = sceneAt(T);
	const Overlay = def.overlay;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets && tex ? (
				<AbsoluteFill style={{filter: def.filter?.(def.clock.S(ft), ft)}}>
					<ThreeCanvas width={1920} height={1080} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
						<SceneView def={def} ft={ft} T={T} assets={assets} />
					</ThreeCanvas>
				</AbsoluteFill>
			) : null}
			{Overlay ? <Overlay t={def.clock.S(ft)} ft={ft} /> : null}
			<Part3Music />
			<Sfx events={ALL_SFX} fps={P3_FPS} />
		</AbsoluteFill>
	);
};

// ------------------------------------------------------------------ музыка
// Три трека прислал 1DEX1 (public/war/part3, в репозиторий не кладём), план — docs/part3.md.
const MUSIC = 0.3;
type Seg = {src: string; at: string; dt?: number; from: number; len: number; fadeIn: number; fadeOut: number; vol?: number; until?: string; untilDt?: number};
// at — сцена, с которой начинается кусок (dt — сдвиг от её начала); from — секунда трека;
// until — сцена, на которой кусок обрывается (untilDt — сдвиг от её начала)
const SEGS: Seg[] = [
	// метель, якорь, Bloodu несёт ПК — третий трек целиком
	{src: 'war/part3/track3.mp3', at: 'p3-snow', from: 0, len: 123, fadeIn: 2, fadeOut: 4, until: 'p3-gather'},
	// сбор HolyWorld и вся битва до прорыва — «И вновь продолжается бой»
	{src: 'war/part3/boy.mp3', at: 'p3-gather', from: 0, len: 256, fadeIn: 1, fadeOut: 3, until: 'p3-hit'},
	// рывок и сделка — «Погоня», обрывается на клике по якорю
	{src: 'war/part3/pogonya.mp3', at: 'p3-dash', from: 0, len: 190, fadeIn: 0.5, fadeOut: 0.05, until: 'p3-boom'},
	// воронка и рассвет — тихое начало третьего трека
	{src: 'war/part3/track3.mp3', at: 'p3-crater', from: 0, len: 45, fadeIn: 2, fadeOut: 4, vol: 0.9},
];

const Part3Music: React.FC = () => (
	<>
		{SEGS.filter((g) => has(g.at)).map((g, i) => {
			const start = p3StartOf(g.at) + (g.dt ?? 0);
			const stop = g.until && has(g.until) ? p3StartOf(g.until) + (g.untilDt ?? 0) : P3_LEN;
			const len = Math.min(g.len, stop - start, P3_LEN - start);
			if (len <= 0) return null;
			return (
				<Sequence key={i} from={Math.round(start * P3_FPS)} durationInFrames={Math.round(len * P3_FPS)}>
					<Audio
						src={staticFile(g.src)}
						trimBefore={Math.round(g.from * P3_FPS)}
						volume={(f) => {
							const t = f / P3_FPS;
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

// места под голос во времени третьей части
export const P3_VOICE_T = P3_VOICE.filter((l) => has(l.scene)).map((l) => ({...l, t: p3StartOf(l.scene) + l.t}));
const duck = (T: number) => {
	let k = 0;
	for (const v of P3_VOICE_T) {
		const a = Math.min(1, Math.max(0, (T - (v.t - 0.3)) / 0.3));
		const b = Math.min(1, Math.max(0, (v.t + v.len + 0.4 - T) / 0.4));
		k = Math.max(k, Math.min(a, b));
	}
	return 1 - 0.5 * k;
};
