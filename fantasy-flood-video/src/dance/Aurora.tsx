import React, {useMemo} from 'react';
import * as THREE from 'three';

// Северное сияние: несколько огромных «занавесей» света высоко в небе.
// Нижний край — яркая зелёная кромка, выше свет уходит в бирюзу и фиолетовый,
// по ткани бегут вертикальные лучи. Всё колышется медленно и плавно.

const vertex = /* glsl */ `
uniform float uTime;
uniform float uSeed;
varying vec2 vUv;
void main() {
	vUv = uv;
	vec3 p = position;
	float x = p.x;
	// складки занавеси: волны вглубь и по высоте
	p.z += sin(x * 0.016 + uTime * 0.16 + uSeed) * 22.0 + sin(x * 0.043 - uTime * 0.23 + uSeed * 1.7) * 8.0;
	// нижний край изгибается лентой
	p.y += (sin(x * 0.011 + uTime * 0.12 + uSeed * 0.6) * 11.0 + sin(x * 0.029 - uTime * 0.19 + uSeed * 2.1) * 4.5) * (1.0 - uv.y * 0.3);
	gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
}`;

const fragment = /* glsl */ `
uniform float uTime;
uniform float uSeed;
uniform float uI;
uniform vec3 uLow;
uniform vec3 uMid;
uniform vec3 uHigh;
varying vec2 vUv;
void main() {
	float u = vUv.x;
	float v = vUv.y;
	// вертикальные лучи разной толщины, медленно плывут вдоль занавеси
	float rays = 0.5
		+ 0.22 * sin(u * 230.0 + sin(u * 31.0 + uTime * 0.35 + uSeed) * 3.0 + uSeed)
		+ 0.16 * sin(u * 560.0 - uTime * 0.7 + uSeed * 2.3)
		+ 0.12 * sin(u * 90.0 + uTime * 0.25);
	// тело: резкий низ, плавное угасание вверх
	float body = smoothstep(0.0, 0.06, v) * pow(1.0 - v, 1.5);
	// концы занавеси растворяются
	float ends = smoothstep(0.0, 0.18, u) * smoothstep(1.0, 0.82, u);
	// по сиянию медленно ходят более яркие пятна
	float drift = 0.55 + 0.45 * sin(u * 7.0 - uTime * 0.3 + uSeed) * sin(u * 3.1 + uTime * 0.17 + uSeed * 0.5);
	float a = body * ends * rays * (0.45 + 0.55 * drift) * uI;
	vec3 col = mix(uLow, uMid, smoothstep(0.08, 0.45, v));
	col = mix(col, uHigh, smoothstep(0.45, 0.95, v));
	// яркая кромка снизу
	col += uLow * smoothstep(0.1, 0.0, v) * 0.8;
	gl_FragColor = vec4(col, clamp(a, 0.0, 1.0));
	#include <colorspace_fragment>
}`;

export type Curtain = {
	pos: [number, number, number]; // x, высота нижнего края, z
	rotY: number;
	width: number;
	height: number;
	seed: number;
	i: number;
	colors?: [string, string, string];
};

const GREEN: [string, string, string] = ['#3dff9a', '#35d8ff', '#a35cff'];
const TEAL: [string, string, string] = ['#46ffc8', '#3aa8ff', '#e45cff'];

// для ночной сцены: за логотипом и ёлками
export const STAGE_CURTAINS: Curtain[] = [
	{pos: [-50, 7, -135], rotY: 0.18, width: 300, height: 62, seed: 1, i: 1.15},
	{pos: [70, 12, -160], rotY: -0.22, width: 330, height: 72, seed: 2.7, i: 0.95, colors: TEAL},
	{pos: [0, 28, -200], rotY: 0.05, width: 420, height: 56, seed: 5.1, i: 0.7},
];

// для спавна: над надписью HOLY WORLD и лисой
export const SPAWN_CURTAINS: Curtain[] = [
	{pos: [-60, 22, -170], rotY: 0.2, width: 340, height: 70, seed: 1.4, i: 1.5},
	{pos: [75, 28, -195], rotY: -0.25, width: 360, height: 78, seed: 3.3, i: 1.3, colors: TEAL},
	{pos: [0, 48, -235], rotY: 0.04, width: 460, height: 60, seed: 6.2, i: 1.0},
];

// красное сияние (война): цвета занавеси уходят в багровый
const RED: [string, string, string] = ['#ff2a3c', '#ff2a8a', '#8a1cff'];

const CurtainMesh: React.FC<{c: Curtain; t: number; dim: number; red: number}> = ({c, t, dim, red}) => {
	const mat = useMemo(() => {
		const [lo, mid, hi] = c.colors ?? GREEN;
		return new THREE.ShaderMaterial({
			vertexShader: vertex,
			fragmentShader: fragment,
			uniforms: {
				uTime: {value: 0},
				uSeed: {value: c.seed},
				uI: {value: c.i},
				uLow: {value: new THREE.Color(lo)},
				uMid: {value: new THREE.Color(mid)},
				uHigh: {value: new THREE.Color(hi)},
			},
			transparent: true,
			depthWrite: false,
			blending: THREE.AdditiveBlending,
			side: THREE.DoubleSide,
			fog: false,
		});
	}, [c]);
	mat.uniforms.uTime.value = t;
	mat.uniforms.uI.value = c.i * dim;
	const [lo, mid, hi] = c.colors ?? GREEN;
	mat.uniforms.uLow.value.set(lo).lerp(new THREE.Color(RED[0]), red);
	mat.uniforms.uMid.value.set(mid).lerp(new THREE.Color(RED[1]), red);
	mat.uniforms.uHigh.value.set(hi).lerp(new THREE.Color(RED[2]), red);
	return (
		<mesh material={mat} position={[c.pos[0], c.pos[1] + c.height / 2, c.pos[2]]} rotation={[0, c.rotY, 0]} renderOrder={-5} frustumCulled={false}>
			<planeGeometry args={[c.width, c.height, 220, 1]} />
		</mesh>
	);
};

export const Aurora: React.FC<{t: number; curtains: Curtain[]; dim?: number; red?: number}> = ({t, curtains, dim = 1, red = 0}) => {
	if (dim <= 0.01) return null;
	return (
		<group>
			{curtains.map((c, i) => (
				<CurtainMesh key={i} c={c} t={t} dim={dim} red={red} />
			))}
		</group>
	);
};
