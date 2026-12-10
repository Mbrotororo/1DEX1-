import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {ItemModel} from './items';
import type {Charge, Gust} from './moves';
import {K} from './rig';

// Заряд ветра и его вихрь — текстуры частиц gust из игры, кадр за кадром:
// большой вихрь 12 кадров, малый 7, каждый кадр — один тик игры (0.05 с).
export type WindAssets = {gust: THREE.Texture[]; smallGust: THREE.Texture[]; windCharge: ItemModel};

const TICK = 0.05;
const POOL = 24;

export const gustLife = (g: Gust) => (g.small ? 7 : 12) * TICK;

export const Wind: React.FC<{gusts: Gust[]; charges: Charge[]; t: number; assets: WindAssets}> = ({gusts, charges, t, assets}) => {
	const mats = useMemo(
		() => Array.from({length: POOL}, () => new THREE.SpriteMaterial({map: assets.gust[0], color: '#eef6ff', transparent: true, depthWrite: false, fog: false, alphaTest: 0.05})),
		[assets],
	);
	const chargeMat = useMemo(() => new THREE.MeshLambertMaterial({vertexColors: true, emissive: '#3a4a7a'}), []);
	const live = gusts.filter((g) => t >= g.t && t < g.t + gustLife(g)).slice(0, POOL);
	return (
		<group>
			{live.map((g, i) => {
				const frames = g.small ? assets.smallGust : assets.gust;
				const f = Math.min(frames.length - 1, Math.floor((t - g.t) / TICK));
				const mat = mats[i];
				mat.map = frames[f];
				mat.rotation = (g.seed % 4) * (Math.PI / 2);
				mat.opacity = 0.95;
				return <sprite key={i} material={mat} position={g.pos} scale={g.size} />;
			})}
			{charges.map((c, i) => {
				if (t < c.t0 || t >= c.t1) return null;
				const k = (t - c.t0) / (c.t1 - c.t0);
				const p = c.from.clone().lerp(c.to, k);
				return (
					<group key={i} position={p} rotation={[t * 9, t * 13, t * 5]} scale={K * 0.75}>
						<mesh geometry={assets.windCharge.geo} material={chargeMat} />
					</group>
				);
			})}
		</group>
	);
};
