import * as THREE from 'three';
import {hash3} from '../lib/rng';
import {BEND_GLSL} from './body';

// Броня в развёртке скина 64×64: нагрудник (с наплечниками), поножи, ботинки.
// Шлемов нет — лица бойцов всегда видны. Пиксель-арт рисуется кодом в трёх
// материалах (железо, алмаз, незерит) с цветной отделкой команды.

export type ArmorKind = 'iron' | 'diamond' | 'netherite';
export type ArmorSet = {chest?: boolean; legs?: boolean; boots?: boolean; kind: ArmorKind; enchanted?: boolean; trim?: string};

// o — контур, d — тень, b — основа, m — светлее, l — блик, h — яркий блик
const PAL: Record<ArmorKind, {o: string; d: string; b: string; m: string; l: string; h: string}> = {
	iron: {o: '#3e4650', d: '#76828e', b: '#a8b4c0', m: '#c8d2dc', l: '#e6eef6', h: '#ffffff'},
	diamond: {o: '#06404f', d: '#0b8597', b: '#16b9c4', m: '#33d8d8', l: '#86f4ea', h: '#e0fffb'},
	netherite: {o: '#141212', d: '#2b2726', b: '#3f3a38', m: '#544d4a', l: '#726966', h: '#9c928d'},
};

type Face = {x: number; y: number; w: number; h: number; name: 'top' | 'bottom' | 'right' | 'front' | 'left' | 'back'};

// грани коробки в развёртке (как skinBox)
const faces = (u: number, v: number, w: number, h: number, d: number): Face[] => [
	{x: u + d, y: v, w, h: d, name: 'top'},
	{x: u + d + w, y: v, w, h: d, name: 'bottom'},
	{x: u, y: v + d, w: d, h, name: 'right'},
	{x: u + d, y: v + d, w, h, name: 'front'},
	{x: u + d + w, y: v + d, w: d, h, name: 'left'},
	{x: u + d + w + d, y: v + d, w, h, name: 'back'},
];

const mixHex = (a: string, b: string, k: number) => {
	const ca = new THREE.Color(a);
	const cb = new THREE.Color(b);
	return '#' + ca.lerp(cb, k).getHexString();
};

export const armorTexture = (set: ArmorSet) => {
	const pal = PAL[set.kind];
	const trim = set.trim;
	const trimD = trim ? mixHex(trim, '#000000', 0.35) : '';
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	const put = (x: number, y: number, col: string) => {
		g.fillStyle = col;
		g.fillRect(x, y, 1, 1);
	};
	// Плита: тёмный контур, светлая фаска сверху и слева, тень справа и снизу,
	// мягкий вертикальный перелив и немного «зерна» — металл, а не шум.
	const plate = (f: Face, rows: [number, number], seed: number, opts: {seam?: boolean; trimRow?: number; trimSeam?: boolean; rivets?: boolean} = {}) => {
		const isSide = f.name !== 'top' && f.name !== 'bottom';
		const r0 = isSide ? rows[0] : 0;
		const r1 = isSide ? rows[1] : f.h - 1;
		for (let yy = r0; yy <= r1; yy++) {
			for (let xx = 0; xx < f.w; xx++) {
				const n = hash3(f.x + xx, f.y + yy, seed, 7);
				const fy = (yy - r0) / Math.max(1, r1 - r0);
				let col = fy < 0.35 ? pal.m : fy < 0.75 ? pal.b : pal.d;
				if (n > 0.86) col = fy < 0.5 ? pal.l : pal.m;
				else if (n < 0.12) col = pal.d;
				const left = xx === 0;
				const right = xx === f.w - 1;
				const top = yy === r0;
				const bottom = yy === r1;
				if (top || left) col = pal.o;
				else if (right || bottom) col = pal.o;
				else if (yy === r0 + 1) col = (xx + yy) % 3 === 0 ? pal.h : pal.l;
				else if (xx === 1) col = pal.l;
				else if (xx === f.w - 2) col = pal.d;
				if (opts.seam && f.name === 'front' && !left && !right && !top && !bottom) {
					const mid = f.w / 2;
					if (xx === mid - 1) col = pal.d;
					if (xx === mid) col = pal.o;
				}
				if (trim && opts.trimRow !== undefined && yy === r0 + opts.trimRow && !left && !right) col = (xx + yy) % 2 ? trim : trimD;
				if (trim && opts.trimSeam && f.name === 'front' && yy > r0 + 1 && yy < r1 - 1 && (xx === f.w / 2 - 1 || xx === f.w / 2)) col = yy % 2 ? trim : trimD;
				if (opts.rivets && f.name === 'front' && yy === r0 + 2 && (xx === 1 || xx === f.w - 2)) col = pal.h;
				put(f.x + xx, f.y + yy, col);
			}
		}
	};
	if (set.chest) {
		// низ нагрудника не рисуем: плиты кончаются на 10-м ряду, иначе низ висит «юбкой»
		faces(16, 16, 8, 12, 4).forEach((f) => f.name !== 'bottom' && plate(f, [0, 9], 2, {seam: !trim, trimSeam: true, trimRow: 1, rivets: true}));
		faces(40, 16, 4, 12, 4).forEach((f) => f.name !== 'bottom' && plate(f, [0, 5], 3, {trimRow: 5}));
		faces(32, 48, 4, 12, 4).forEach((f) => f.name !== 'bottom' && plate(f, [0, 5], 4, {trimRow: 5}));
	}
	if (set.legs) {
		// пояс поножей на корпусе
		faces(16, 16, 8, 12, 4).forEach((f) => f.name !== 'top' && f.name !== 'bottom' && plate(f, [9, 11], 5, {trimRow: 1}));
		faces(0, 16, 4, 12, 4).forEach((f) => f.name !== 'bottom' && plate(f, [0, 6], 6, {trimRow: 4}));
		faces(16, 48, 4, 12, 4).forEach((f) => f.name !== 'bottom' && plate(f, [0, 6], 7, {trimRow: 4}));
	}
	if (set.boots) {
		faces(0, 16, 4, 12, 4).forEach((f) => f.name !== 'top' && plate(f, [7, 11], 8, {trimRow: 1}));
		faces(16, 48, 4, 12, 4).forEach((f) => f.name !== 'top' && plate(f, [7, 11], 9, {trimRow: 1}));
	}
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return tex;
};

// Материал брони: металл с бликом
export const armorMaterial = (set: ArmorSet, map: THREE.Texture) =>
	new THREE.MeshPhongMaterial({
		map,
		alphaTest: 0.5,
		side: THREE.DoubleSide,
		specular: new THREE.Color(set.kind === 'netherite' ? '#5e5a58' : set.kind === 'diamond' ? '#9ff6ff' : '#d0d8e0'),
		shininess: set.kind === 'netherite' ? 26 : 42,
	});

// Блеск зачарования: тонкие фиолетовые полосы медленно бегут по броне или
// оружию, как в игре. Сам предмет при этом не перекрашивается.
const glintVertex = /* glsl */ `
${BEND_GLSL}
varying vec3 vPos;
varying vec2 vUv;
void main() {
	vUv = uv;
	vPos = (modelMatrix * vec4(bendP(position), 1.0)).xyz;
	gl_Position = projectionMatrix * viewMatrix * vec4(vPos, 1.0);
}`;
const glintFragment = /* glsl */ `
uniform float uTime;
uniform float uI;
uniform vec3 uColor;
uniform sampler2D uMap;
uniform float uUseMap;
varying vec3 vPos;
varying vec2 vUv;
void main() {
	if (uUseMap > 0.5 && texture2D(uMap, vUv).a < 0.5) discard;
	float a = sin((vPos.x * 1.3 + vPos.y * 2.1 - vPos.z * 0.7) * 4.0 - uTime * 2.2);
	float b = sin((vPos.x * -1.7 + vPos.y * 1.1 + vPos.z * 1.2) * 3.0 + uTime * 1.6);
	float s = pow(max(a, 0.0), 20.0) + 0.5 * pow(max(b, 0.0), 24.0);
	gl_FragColor = vec4(uColor * (0.015 + s) * uI, 1.0);
	#include <colorspace_fragment>
}`;

// у конечностей блеск сгибается вместе с бронёй (uBend, uJoint — как в body.ts)
export const glintMaterial = (color = '#8a4dff', map: THREE.Texture | null = null, intensity = 0.55, joint = 0) =>
	new THREE.ShaderMaterial({
		vertexShader: glintVertex,
		fragmentShader: glintFragment,
		uniforms: {uTime: {value: 0}, uI: {value: intensity}, uColor: {value: new THREE.Color(color)}, uMap: {value: map}, uUseMap: {value: map ? 1 : 0}, uBend: {value: 0}, uJoint: {value: joint}},
		transparent: true,
		blending: THREE.AdditiveBlending,
		depthWrite: false,
		depthFunc: THREE.LessEqualDepth,
		fog: false,
	});
