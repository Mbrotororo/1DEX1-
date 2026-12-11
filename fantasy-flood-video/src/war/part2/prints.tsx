import React, {useMemo} from 'react';
import * as THREE from 'three';
import {groundHeight} from '../Battlefield';
import type {FxProps} from '../film/scene';

// Следы ботинок на снегу: вдавленные пиксельные отпечатки. У следов 1DEX1 —
// фиолетовые крапинки от зачарованного меча, они мерцают.

export type Print = {x: number; z: number; yaw: number; left: boolean; glint?: boolean};

// цепочка следов по ломаной: шаг stride, ноги на ±half от оси
export const trail = (pts: THREE.Vector3[], o: {stride?: number; half?: number; glint?: boolean} = {}): Print[] => {
	const stride = o.stride ?? 0.62;
	const half = o.half ?? 0.15;
	const out: Print[] = [];
	let i = 0;
	for (let k = 0; k + 1 < pts.length; k++) {
		const a = pts[k];
		const d = pts[k + 1].clone().sub(a).setY(0);
		const len = d.length();
		d.normalize();
		const n = new THREE.Vector3(-d.z, 0, d.x);
		const yaw = Math.atan2(d.x, d.z);
		for (let s = k === 0 ? 0.25 : stride * 0.5; s < len; s += stride, i++) {
			const left = i % 2 === 0;
			const p = a
				.clone()
				.addScaledVector(d, s)
				.addScaledVector(n, left ? half : -half);
			out.push({x: p.x, z: p.z, yaw: yaw + (((i * 37) % 7) - 3) * 0.03, left, glint: o.glint && i % 3 !== 1});
		}
	}
	return out;
};

// пиксельный отпечаток 8×16: носок, перемычка, каблук
const printTexture = () => {
	const c = document.createElement('canvas');
	c.width = 8;
	c.height = 16;
	const g = c.getContext('2d')!;
	const deep = 'rgba(52,62,104,0.62)';
	const mid = 'rgba(70,82,128,0.45)';
	const rim = 'rgba(255,255,255,0.32)';
	// валик снега по краю
	g.fillStyle = rim;
	g.fillRect(0, 0, 8, 8);
	g.fillRect(1, 9, 6, 7);
	// носок
	g.fillStyle = mid;
	g.fillRect(1, 1, 6, 6);
	g.fillStyle = deep;
	g.fillRect(2, 1, 4, 5);
	g.fillRect(1, 2, 6, 3);
	// перемычка
	g.fillStyle = 'rgba(70,82,128,0.25)';
	g.fillRect(2, 7, 4, 2);
	// каблук
	g.fillStyle = mid;
	g.fillRect(2, 10, 4, 5);
	g.fillStyle = deep;
	g.fillRect(2, 11, 4, 3);
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.colorSpace = THREE.SRGBColorSpace;
	return tex;
};

const W = 0.22;
const L = 0.42;

export const Footprints = (prints: Print[]) => {
	const ys = prints.map((p) => groundHeight(p.x, p.z) + 0.035);
	const Fx: React.FC<FxProps> = ({t}) => {
		const geo = useMemo(() => new THREE.PlaneGeometry(W, L), []);
		const dotGeo = useMemo(() => new THREE.PlaneGeometry(0.045, 0.045), []);
		const mat = useMemo(() => new THREE.MeshLambertMaterial({map: printTexture(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}), []);
		const dotA = useMemo(() => new THREE.MeshBasicMaterial({color: '#c26bff', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3}), []);
		const dotB = useMemo(() => new THREE.MeshBasicMaterial({color: '#e0a8ff', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3}), []);
		dotA.opacity = 0.55 + 0.45 * Math.sin(t * 5.3);
		dotB.opacity = 0.55 + 0.45 * Math.sin(t * 4.1 + 2.0);
		return (
			<group>
				{prints.map((p, i) => (
					<group key={i} position={[p.x, ys[i], p.z]} rotation={[-Math.PI / 2, 0, p.yaw + Math.PI]}>
						<mesh geometry={geo} material={mat} scale={[p.left ? -1 : 1, 1, 1]} />
						{p.glint ? (
							<>
								<mesh geometry={dotGeo} material={i % 2 ? dotA : dotB} position={[0.04 * (i % 2 ? 1 : -1), 0.06, 0.002]} />
								<mesh geometry={dotGeo} material={i % 2 ? dotB : dotA} position={[-0.03, -0.12 + 0.02 * (i % 3), 0.002]} />
							</>
						) : null}
					</group>
				))}
			</group>
		);
	};
	return Fx;
};
