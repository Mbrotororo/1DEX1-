import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {useV2Assets} from './assets';
import {Cam} from './Cam';
import {Hero} from './Hero';
import {Insert, insertFile} from './Insert';
import {MiniStage, miniScene} from './inserts';
import {Post, POST_DEFAULT, type PostCfg, type PostFlags} from './look/Post';
import {performAt} from './perform';
import {cameraAt} from './shots';
import {V2Sound} from './Sound';
import {ITEM_SIZE, Item, Studio, StudioLights, type StudioState} from './Studio';
import {TL, TOTAL, clipById, insertAt, lightAt, placedAt, shotAt} from './timeline';
import {winner} from './script';

// Ролик «Какой сервер лучше»: студия, ведущий, доска. Всё, что видно в кадре, считается
// из времени ролика: поза (perform.ts), камера (shots.ts), свет и оценки (timeline.ts).
export const V2_W = 1920;
export const V2_H = 804; // кадр 2.39:1, сверху и снизу — чёрные полосы
export const V2_FPS = 30;

export const V2_FRAMES = Math.ceil(TOTAL * V2_FPS);
// пробный кусок: холодное начало, правила, выход к доске и первый изумруд
export const DEMO_FROM = clipById('open-a').t0;
export const DEMO_TO = clipById('hw-online').t1;
export const V2_DEMO_FRAMES = Math.ceil((DEMO_TO - DEMO_FROM) * V2_FPS);

const WIN_T = TL.gests.find((g) => g.g === 'winner')?.t ?? Infinity;
const sm = (x: number) => {
	const k = Math.min(1, Math.max(0, x));
	return k * k * (3 - 2 * k);
};

// speed — для быстрых просмотров: время идёт быстрее (каждый кадр — speed кадров ролика)
export const V2Movie: React.FC<{start?: number; post?: boolean; speed?: number; flags?: PostFlags}> = ({start = 0, post = true, speed = 1, flags}) => {
	const assets = useV2Assets();
	const frame = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	const t = start + (frame * speed) / V2_FPS;
	const hero = performAt(t);
	const light = lightAt(t);
	const cam = cameraAt(t, shotAt(t), hero.head);
	const state: StudioState = {
		t,
		neon: light.neon,
		lamp: light.lamp,
		screen: light.screen,
		spots: light.spots,
		chair: {x: 0, z: 0, yaw: hero.chairYaw},
		items: placedAt(t),
		win: sm((t - WIN_T - 0.3) / 0.6),
		winner: winner(),
	};
	const cfg: PostCfg = {...POST_DEFAULT, focus: cam.focus, focusRange: cam.range, bokeh: cam.bokeh, seed: Math.round(t * V2_FPS)};
	// вставка идёт поверх студии; студию в это время не рисуем — так рендер быстрее
	const ins = insertAt(t);
	const file = ins ? insertFile(ins.id) : null;
	const mini = ins && !file ? miniScene(ins.id) : null;
	return (
		<AbsoluteFill style={{backgroundColor: '#000', alignItems: 'center', justifyContent: 'center'}}>
			{speed === 1 ? <V2Sound start={start} fps={V2_FPS} frames={durationInFrames} /> : null}
			{ins && file ? (
				<Insert file={file} from={Math.round(((ins.t0 - start) * V2_FPS) / speed)} age={t - ins.t0} len={ins.t1 - ins.t0} height={V2_H} speed={speed} />
			) : assets ? (
				<ThreeCanvas width={V2_W} height={V2_H} flat shadows camera={{fov: 30, near: 0.05, far: 60}} gl={{antialias: false}} style={{position: 'absolute', top: (1080 - V2_H) / 2, left: 0}}>
					{mini && ins ? (
						<MiniStage scene={mini} t={t - ins.t0} len={ins.t1 - ins.t0} assets={assets} post={post} flags={flags} seed={Math.round(t * V2_FPS)} />
					) : (
						<>
							<color attach="background" args={['#020203']} />
							<Cam shot={cam.shot} />
							<StudioLights state={state} head={hero.head} />
							<Studio state={state} assets={assets} viewH={V2_H} />
							<Hero skin={assets.skin} mats={hero.mats} face={hero.face} />
							{hero.held ? (
								<Item kind={hero.held.kind} size={ITEM_SIZE * hero.held.scale} position={[hero.held.pos.x, hero.held.pos.y, hero.held.pos.z]} rotation={[0, hero.held.rotY, hero.held.rotZ ?? 0]} />
							) : null}
							{post ? <Post cfg={cfg} flags={flags} /> : null}
						</>
					)}
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};
