import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useV2Assets} from './assets';
import {MiniStage, miniScene} from './inserts';
import type {PostFlags} from './look/Post';
import type {InsertId} from './script';
import {TL} from './timeline';
import {V2_FPS, V2_H, V2_W} from './V2Movie';

// Одна вставка-сценка отдельно от ролика — чтобы смотреть и править её, не рендеря всё.
export const insertLen = (id: InsertId) => {
	const ev = TL.inserts.find((i) => i.id === id);
	return ev ? ev.t1 - ev.t0 : 5;
};

export const V2Insert: React.FC<{id: InsertId; post?: boolean; flags?: PostFlags; at?: number}> = ({id, post = true, flags, at}) => {
	const assets = useV2Assets();
	const frame = useCurrentFrame();
	const t = at ?? frame / V2_FPS;
	const scene = miniScene(id);
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets && scene ? (
				<ThreeCanvas width={V2_W} height={V2_H} flat shadows camera={{fov: 30, near: 0.05, far: 60}} gl={{antialias: false}} style={{position: 'absolute', top: (1080 - V2_H) / 2, left: 0}}>
					<MiniStage scene={scene} t={t} len={insertLen(id)} assets={assets} post={post} flags={flags} seed={frame} />
				</ThreeCanvas>
			) : null}
		</AbsoluteFill>
	);
};
