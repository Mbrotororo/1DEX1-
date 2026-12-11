import React, {useMemo} from 'react';
import * as THREE from 'three';
import {hash3} from '../lib/rng';
import {VoxelWorld, type Atlas, type BlockId} from './blocks';

// Дальний фон: кольцо снежных гор вокруг долины. Горы далеко и тонут в
// дымке: своя дымка цвета неба у горизонта, а понизу — стелющийся туман,
// из которого торчат только вершины.
//
// Горы строятся крупными блоками: одна клетка — 4×4×4 обычных блока, вдали
// это не видно, а мир получается в 64 раза легче.

const C = 4; // размер крупной клетки в блоках
const CENTER = {x: 0, z: 20};

const vnoise = (x: number, z: number, cell: number, seed: number) => {
	const gx = Math.floor(x / cell);
	const gz = Math.floor(z / cell);
	const fx = x / cell - gx;
	const fz = z / cell - gz;
	const s = (a: number) => a * a * (3 - 2 * a);
	const h = (i: number, j: number) => hash3(gx + i, gz + j, seed, 3);
	const a = h(0, 0) + (h(1, 0) - h(0, 0)) * s(fx);
	const b = h(0, 1) + (h(1, 1) - h(0, 1)) * s(fx);
	return a + (b - a) * s(fz);
};
// острые хребты: 1 - |2n - 1|
const ridge = (x: number, z: number, cell: number, seed: number) => 1 - Math.abs(vnoise(x, z, cell, seed) * 2 - 1);
const smooth = (a: number, b: number, x: number) => {
	const k = Math.min(1, Math.max(0, (x - a) / (b - a)));
	return k * k * (3 - 2 * k);
};

// высота гор (в блоках) — растёт от края долины, на севере выше
export const mountainHeight = (x: number, z: number) => {
	const r = Math.hypot(x - CENTER.x, z - CENTER.z);
	const north = z < 0 ? Math.min(1, -z / 200) : 0;
	const peaks = ridge(x, z, 70, 61) * 0.6 + ridge(x, z, 31, 62) * 0.3 + vnoise(x, z, 12, 63) * 0.1;
	return smooth(130, 280, r) * (24 + (66 + 40 * north) * peaks);
};

export type Region = {x0: number; x1: number; z0: number; z1: number};

// Горы крупными клетками вне области ближнего мира (там свои блоки)
export const buildMountains = (atlas: Atlas, near: Region, groundHeight: (x: number, z: number) => number) => {
	const w = new VoxelWorld();
	const R = 420;
	const i0 = Math.floor((CENTER.x - R) / C);
	const i1 = Math.ceil((CENTER.x + R) / C);
	const j0 = Math.floor((CENTER.z - R) / C);
	const j1 = Math.ceil((CENTER.z + R) / C);
	const inside = (i: number, j: number) => i * C >= near.x0 && (i + 1) * C <= near.x1 && j * C >= near.z0 && (j + 1) * C <= near.z1;
	const hc = (i: number, j: number) => {
		const x = (i + 0.5) * C;
		const z = (j + 0.5) * C;
		return Math.round(Math.max(groundHeight(x, z), mountainHeight(x, z)) / C);
	};
	const H = new Map<string, number>();
	const height = (i: number, j: number) => {
		const k = `${i},${j}`;
		let v = H.get(k);
		if (v === undefined) H.set(k, (v = hc(i, j)));
		return v;
	};
	for (let i = i0; i <= i1; i++)
		for (let j = j0; j <= j1; j++) {
			if (inside(i, j) || Math.hypot((i + 0.5) * C - CENTER.x, (j + 0.5) * C - CENTER.z) > R) continue;
			const h = height(i, j);
			// снизу — только до самого низкого соседа: ниже никто не увидит
			const low = Math.min(height(i - 1, j), height(i + 1, j), height(i, j - 1), height(i, j + 1));
			for (let y = Math.max(-1, Math.min(h - 1, low - 1)); y < h; y++) {
				const top = y === h - 1;
				const hb = y * C;
				let b: BlockId = 'stone';
				if (top) b = hb > 56 ? 'snowy' : hb > 30 && hash3(i, j, 64, 1) > 0.5 ? 'snowy' : 'snow';
				else if (hash3(i, y, j, 65) > 0.7) b = 'andesite';
				w.set(i, y, j, b);
			}
		}
	return w.build(atlas);
};

// ------------------------------------------------------------------ дымка
const hazeVertex = ['#include <project_vertex>', '#include <project_vertex>\nvHazePos = (modelMatrix * vec4(transformed, 1.0)).xyz;'] as const;
const hazeFragment = /* glsl */ `
	float hd = length(vHazePos - cameraPosition);
	float hz = 1.0 - exp(-pow(hd * 0.0045, 2.0));
	// стелющийся туман: низ гор растворяется, вершины торчат
	float mist = (1.0 - smoothstep(10.0, 70.0, vHazePos.y)) * smoothstep(110.0, 220.0, hd);
	gl_FragColor.rgb = mix(gl_FragColor.rgb, uHaze, clamp(hz * 0.8 + mist * 0.55, 0.0, 0.95));
`;
const NIGHT_HOR = new THREE.Color(0.07, 0.1, 0.2);
const DAWN_HOR = new THREE.Color(1.0, 0.7, 0.55);
const RED_HOR = new THREE.Color(0.3, 0.035, 0.06);

export type BackdropAssets = {atlas: Atlas};

export const Backdrop: React.FC<{assets: BackdropAssets; near: Region; groundHeight: (x: number, z: number) => number; dawn: number; red?: number}> = ({assets, near, groundHeight, dawn, red = 0}) => {
	const geo = useMemo(() => buildMountains(assets.atlas, near, groundHeight), [assets.atlas, near, groundHeight]);
	const haze = useMemo(() => ({value: new THREE.Color()}), []);
	const mat = useMemo(() => {
		// туман сцены горам не нужен — у них своя дымка
		const m = new THREE.MeshLambertMaterial({map: assets.atlas.tex, vertexColors: true, fog: false});
		m.onBeforeCompile = (sh) => {
			sh.uniforms.uHaze = haze;
			sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vHazePos;').replace(...hazeVertex);
			sh.fragmentShader = sh.fragmentShader
				.replace('#include <common>', '#include <common>\nuniform vec3 uHaze;\nvarying vec3 vHazePos;')
				.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n' + hazeFragment);
		};
		m.customProgramCacheKey = () => 'backdrop-haze';
		return m;
	}, [assets.atlas, haze]);
	// смешиваем уже в sRGB (после перевода цвета), как небо на экране
	haze.value
		.copy(NIGHT_HOR)
		.lerp(RED_HOR, red * (1 - dawn))
		.lerp(DAWN_HOR, dawn)
		.convertLinearToSRGB();
	return <mesh geometry={geo} material={mat} scale={C} />;
};
