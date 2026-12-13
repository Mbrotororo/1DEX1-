import {useThree} from '@react-three/fiber';
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {BOARD, CELL, DESK, LAMP, LAPTOP, MUG, ROOM, SEAT, SHEET, SHEET_Y, TRAY_COAL, TRAY_EMERALD, WALL_Z, cellPos, sheetX} from './layout';
import {kitMat} from './mats';
import {spriteGeo} from './skin3d';
import {buildChair, buildRoom} from './studioBuild';
import {artOf, brickPaint, dataTex, feltPaint, foamPaint, noisePaint, pixelTex, plankPaint, slatPaint, woolPaint, type RGB} from './tex';

// Тёмная студия: комната, стол, микрофон, кресло, доска. Всё, что светится (неон, лампа,
// экран, споты), управляется числами в StudioState — свет можно включать и гасить по сценарию.

export type ItemKind = 'emerald' | 'coal';
export type Placed = {server: number; cell: number; kind: ItemKind; age: number}; // age — секунд с момента, как положили
export type StudioState = {
	t: number; // время, с (мерцание, пыль, пар)
	neon: number; // 0..1 неон на стенах
	lamp: number; // 0..1 лампа на столе (и основной свет)
	screen: number; // 0..1 экран ноутбука
	spots: [number, number, number]; // 0..1 подсветка каждого листа
	chair: {x: number; z: number; yaw: number}; // сдвиг кресла от его места и поворот
	items: Placed[];
	win?: number; // 0..1 — праздничное сияние листа-победителя
	winner?: number;
};

// ------------------------------------------------------------------ цвета
const C = {purple: new THREE.Color('#8f5bff'), cyan: new THREE.Color('#37c8ff'), amber: new THREE.Color('#ffb060'), warm: new THREE.Color('#ffd9a8'), screen: new THREE.Color('#8fb6ff')};
const glow = (c: THREE.Color, k: number) => new THREE.Color(c.r * k, c.g * k, c.b * k);

// ------------------------------------------------------------------ предметы (свой пиксель-арт)
const EMERALD_ART = artOf(
	[
		'................',
		'......####......',
		'....##gGGg##....',
		'...#gGGLLGGg#...',
		'..#gGLLWLGGGg#..',
		'..#GGLWLGGGgg#..',
		'.#gGLLLGGGGggd#.',
		'.#gGLGGGGGggdd#.',
		'.#gGGGGGGggddd#.',
		'.#gGGGGGggdddd#.',
		'..#gGGGggdddd#..',
		'..#gGGggddddd#..',
		'...#ggdddddd#...',
		'....##dddd##....',
		'......####......',
		'................',
	],
	{'#': '#0b3d1e', d: '#17803d', g: '#27b358', G: '#41e07a', L: '#9bf5b8', W: '#eafff0'},
);
const COAL_ART = artOf(
	[
		'................',
		'................',
		'.....####.......',
		'...##kkKk###....',
		'..#kKKkkkKkk#...',
		'..#kKHKkkkkkk#..',
		'.#kkKKkkkbkkk#..',
		'.#kkkkkkbbkkkk#.',
		'.#kkbkkkkkkKkk#.',
		'.#kbbkkkkkKHKk#.',
		'..#kkkkkkkkKkk#.',
		'..#kkkKkkbkkk#..',
		'...##kkkkbkk#...',
		'.....###kk##....',
		'........##......',
		'................',
	],
	{'#': '#0c0c0e', k: '#1d1d22', K: '#34343c', H: '#55555f', b: '#121216'},
);

// Изумруд: поверх обычного блеска — световая полоска, которая раз в несколько секунд
// пробегает по камню, и внутреннее свечение, пульсирующее как дыхание.
const emeraldMaterial = () => {
	const u = {uTime: {value: 0}, uGlow: {value: 1}};
	const mat = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.18, metalness: 0.05, emissive: '#11a94a', emissiveIntensity: 0.55});
	mat.onBeforeCompile = (shader) => {
		Object.assign(shader.uniforms, u);
		shader.vertexShader =
			'varying vec3 vGemPos;\nvarying float vGemSeed;\n' +
			shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGemPos = position;\nvGemSeed = fract(dot(modelMatrix[3].xyz, vec3(3.7, 5.3, 7.1)));');
		shader.fragmentShader =
			'uniform float uTime;\nuniform float uGlow;\nvarying vec3 vGemPos;\nvarying float vGemSeed;\n' +
			shader.fragmentShader.replace(
				'#include <emissivemap_fragment>',
				`#include <emissivemap_fragment>
				float gd = (vGemPos.x + vGemPos.y) * 9.0;
				float gp = (fract(uTime * 0.21 + vGemSeed) * 5.0 - 1.0) * 9.0;
				float band = exp(-pow((gd - gp) * 0.7, 2.0));
				float pulse = 0.75 + 0.25 * sin(uTime * 2.1);
				totalEmissiveRadiance = totalEmissiveRadiance * pulse * uGlow * (0.6 + 1.2 * diffuseColor.g) + vec3(0.55, 1.0, 0.7) * band * 1.6 * uGlow;`,
			);
	};
	mat.customProgramCacheKey = () => 'v2-emerald';
	return {mat, u};
};

export type Items = {emerald: THREE.BufferGeometry; coal: THREE.BufferGeometry; emeraldMat: THREE.Material; coalMat: THREE.Material; u: {uTime: {value: number}; uGlow: {value: number}}};
export const ITEM_SIZE = 0.088;
const makeItems = (): Items => {
	const em = emeraldMaterial();
	return {
		emerald: spriteGeo(EMERALD_ART, 1, 2.6),
		coal: spriteGeo(COAL_ART, 1, 3.0),
		emeraldMat: em.mat,
		coalMat: new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.82, metalness: 0.1}),
		u: em.u,
	};
};
let ITEMS: Items | null = null;
export const getItems = () => (ITEMS ??= makeItems());

// Предмет: size — ширина в единицах родителя
export const Item: React.FC<{kind: ItemKind; size: number; position?: [number, number, number]; rotation?: [number, number, number]}> = ({kind, size, position, rotation}) => {
	const it = getItems();
	return (
		<mesh
			geometry={kind === 'emerald' ? it.emerald : it.coal}
			material={kind === 'emerald' ? it.emeraldMat : it.coalMat}
			scale={size}
			position={position}
			rotation={rotation}
			castShadow
			receiveShadow
		/>
	);
};

// ------------------------------------------------------------------ материалы
const makeMats = () => {
	const std = (map: THREE.Texture | null, rough: number, metal = 0, extra: THREE.MeshStandardMaterialParameters = {}, bevel = 0.012) =>
		kitMat({map: map ?? undefined, roughness: rough, metalness: metal, ...extra}, bevel);
	const flat = (c: RGB, rough: number, metal = 0, amount = 0.06, bevel = 0.012) => std(pixelTex(16, 16, noisePaint(c, amount)), rough, metal, {}, bevel);
	const floorTex = pixelTex(16, 16, plankPaint([88, 64, 50]));
	const floorRough = dataTex(16, 16, (x, y) => 0.38 + 0.25 * (((x * 7 + y * 13) % 5) / 5));
	return {
		floor: std(floorTex, 0.5, 0, {roughnessMap: floorRough}, 0),
		ceiling: flat([20, 20, 24], 0.95, 0, 0.05, 0),
		brick: std(pixelTex(16, 16, brickPaint([74, 76, 90])), 0.88, 0, {}, 0),
		concrete: flat([56, 58, 66], 0.92, 0, 0.1, 0),
		black: flat([20, 20, 23], 0.42, 0.6, 0.05, 0.006),
		alu: flat([150, 152, 160], 0.32, 0.9, 0.04, 0.005),
		rug: std(pixelTex(16, 16, woolPaint([38, 34, 52])), 0.97, 0, {}, 0.01),
		rugEdge: std(pixelTex(16, 16, woolPaint([92, 62, 170])), 0.97, 0, {}, 0.008),
		slat: std(pixelTex(16, 16, slatPaint([92, 70, 56])), 0.6, 0, {}, 0),
		wood: std(pixelTex(16, 16, plankPaint([86, 62, 44], 11)), 0.55),
		gold: flat([232, 180, 62], 0.28, 1, 0.08, 0.008),
		bookA: flat([120, 70, 200], 0.7),
		bookB: flat([40, 150, 190], 0.7),
		bookC: flat([200, 190, 170], 0.75),
		gemDeco: new THREE.MeshStandardMaterial({color: '#2fe07a', emissive: '#19c060', emissiveIntensity: 1.5, roughness: 0.2}),
		foamA: std(pixelTex(16, 16, foamPaint([52, 46, 74])), 0.98, 0, {}, 0.02),
		foamB: std(pixelTex(16, 16, foamPaint([34, 34, 42])), 0.98, 0, {}, 0.02),
		felt: std(pixelTex(16, 16, feltPaint([58, 56, 68])), 0.96, 0, {}, 0),
		cellBack: flat([22, 22, 27], 0.9, 0, 0.1, 0),
		cellFrame: flat([126, 96, 62], 0.5, 0.1, 0.1, 0.004),
		pin: new THREE.MeshStandardMaterial({color: '#e23b4e', roughness: 0.3, metalness: 0.2}),
		pot: flat([70, 68, 76], 0.6, 0.1, 0.08, 0.02),
		soil: flat([40, 30, 24], 1, 0, 0.3, 0),
		stem: flat([50, 96, 50], 0.7, 0, 0.1, 0.004),
		leafA: flat([44, 128, 62], 0.55, 0, 0.14, 0.004),
		leafB: flat([32, 100, 52], 0.55, 0, 0.14, 0.004),
		desk: std(pixelTex(16, 16, plankPaint([40, 32, 30], 21)), 0.36, 0.05, {}, 0.01),
		deskFront: std(pixelTex(16, 16, slatPaint([34, 30, 34], 22)), 0.5, 0.1, {}, 0.008),
		mat: flat([24, 24, 30], 0.85, 0, 0.1, 0.003),
		mug: flat([96, 62, 180], 0.35, 0.1, 0.04, 0.008),
		coffee: flat([38, 22, 14], 0.2, 0, 0.05, 0),
		micBody: flat([44, 44, 50], 0.3, 0.85, 0.05, 0.012),
		micFoam: flat([18, 18, 20], 1, 0, 0.25, 0.02),
		popMesh: new THREE.MeshStandardMaterial({color: '#0c0c0e', roughness: 0.9, transparent: true, opacity: 0.42, depthWrite: false}),
		chair: std(pixelTex(16, 16, woolPaint([24, 24, 30], 31)), 0.8, 0, {}, 0.02),
		chairAccent: flat([112, 66, 214], 0.55, 0, 0.06, 0.012),
		chairPad: flat([36, 36, 44], 0.85, 0, 0.1, 0.015),
	};
};

// экран ноутбука: «монтажка» без единой буквы — превью и дорожки таймлайна
const screenTex = () =>
	pixelTex(32, 20, (x, y) => {
		if (y < 1 || y > 18 || x < 1 || x > 30) return [8, 10, 16];
		if (y < 11) {
			if (x > 3 && x < 20) {
				const sky = y < 6;
				return sky ? [70, 120, 220] : [60, 150, 80];
			}
			if (x >= 22 && x < 29) return (y % 3 === 0 ? [50, 60, 90] : [28, 34, 52]) as RGB;
			return [16, 20, 30];
		}
		const track = y - 12;
		const cols: RGB[] = [
			[150, 90, 255],
			[60, 200, 255],
			[255, 170, 70],
			[80, 220, 130],
			[150, 90, 255],
			[60, 200, 255],
		];
		if (track < 0 || track > 5) return [14, 16, 24];
		const seg = Math.floor((x + track * 5) / 6);
		const gap = (x + track * 5) % 6 === 0;
		return gap || (seg + track) % 3 === 0 ? [20, 24, 36] : cols[(seg + track) % cols.length];
	});

// лист бумаги с логотипом сервера: логотип пиксельный, как карта в рамке
export const sheetTexture = (logo: CanvasImageSource | null, fallback: [string, string], grid = 64) => {
	const n = grid;
	const small = document.createElement('canvas');
	small.width = n;
	small.height = n;
	const g = small.getContext('2d')!;
	g.fillStyle = '#f1efe8';
	g.fillRect(0, 0, n, n);
	const m = Math.round(n * 0.08);
	if (logo) {
		// обрезаем пустые (белые или прозрачные) поля вокруг логотипа, чтобы он занял весь лист
		const iw = (logo as HTMLImageElement).width || n;
		const ih = (logo as HTMLImageElement).height || n;
		const probe = document.createElement('canvas');
		const pk = Math.min(1, 256 / Math.max(iw, ih));
		probe.width = Math.max(1, Math.round(iw * pk));
		probe.height = Math.max(1, Math.round(ih * pk));
		const pg = probe.getContext('2d', {willReadFrequently: true})!;
		pg.drawImage(logo, 0, 0, probe.width, probe.height);
		const d = pg.getImageData(0, 0, probe.width, probe.height).data;
		let x0 = probe.width;
		let y0 = probe.height;
		let x1 = 0;
		let y1 = 0;
		for (let y = 0; y < probe.height; y++)
			for (let x = 0; x < probe.width; x++) {
				const i = (y * probe.width + x) * 4;
				const blank = d[i + 3] < 40 || (d[i] > 244 && d[i + 1] > 244 && d[i + 2] > 244);
				if (blank) continue;
				x0 = Math.min(x0, x);
				y0 = Math.min(y0, y);
				x1 = Math.max(x1, x);
				y1 = Math.max(y1, y);
			}
		if (x1 <= x0 || y1 <= y0) {
			x0 = 0;
			y0 = 0;
			x1 = probe.width - 1;
			y1 = probe.height - 1;
		}
		const sx = x0 / pk;
		const sy = y0 / pk;
		const w = (x1 - x0 + 1) / pk;
		const h = (y1 - y0 + 1) / pk;
		const k = Math.min((n - 2 * m) / w, (n - 2 * m) / h);
		g.imageSmoothingEnabled = true;
		g.imageSmoothingQuality = 'high';
		g.drawImage(logo, sx, sy, w, h, (n - w * k) / 2, (n - h * k) / 2, w * k, h * k);
	} else {
		g.fillStyle = fallback[0];
		g.fillRect(m * 2, m * 2, n - 4 * m, n - 4 * m);
		g.fillStyle = fallback[1];
		g.fillRect(n / 2 - m, m * 3, 2 * m, n - 6 * m);
	}
	const big = document.createElement('canvas');
	big.width = n * 8;
	big.height = n * 8;
	const b = big.getContext('2d')!;
	b.imageSmoothingEnabled = false;
	b.drawImage(small, 0, 0, n * 8, n * 8);
	const t = new THREE.CanvasTexture(big);
	t.colorSpace = THREE.SRGBColorSpace;
	t.magFilter = THREE.NearestFilter;
	t.minFilter = THREE.LinearMipmapLinearFilter;
	t.generateMipmaps = true;
	t.anisotropy = 8;
	t.needsUpdate = true;
	return t;
};

// ------------------------------------------------------------------ лучи спотов, пыль, пар
const BEAM_VERT = /* glsl */ `
varying vec3 vN;
varying vec3 vV;
varying float vT;
void main() {
	vT = uv.y;
	vec4 mv = modelViewMatrix * vec4(position, 1.0);
	vN = normalize(normalMatrix * normal);
	vV = normalize(-mv.xyz);
	gl_Position = projectionMatrix * mv;
}`;
const BEAM_FRAG = /* glsl */ `
uniform vec3 uColor;
uniform float uPower;
varying vec3 vN;
varying vec3 vV;
varying float vT;
void main() {
	float rim = pow(abs(dot(normalize(vN), normalize(vV))), 2.2);
	float along = pow(vT, 1.6) * smoothstep(0.0, 0.18, 1.0 - vT) + 0.12 * vT;
	gl_FragColor = vec4(uColor * uPower * rim * along, 1.0);
}`;
const beamMat = (color: THREE.Color) =>
	new THREE.ShaderMaterial({
		vertexShader: BEAM_VERT,
		fragmentShader: BEAM_FRAG,
		uniforms: {uColor: {value: color}, uPower: {value: 1}},
		blending: THREE.AdditiveBlending,
		transparent: true,
		depthWrite: false,
		side: THREE.DoubleSide,
		fog: false,
	});

const Beam: React.FC<{from: THREE.Vector3; to: THREE.Vector3; radius: number; mat: THREE.ShaderMaterial; geo: THREE.BufferGeometry}> = ({from, to, radius, mat, geo}) => {
	const dir = from.clone().sub(to);
	const len = dir.length();
	const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
	const mid = from.clone().add(to).multiplyScalar(0.5);
	return <mesh geometry={geo} material={mat} position={mid} quaternion={q} scale={[radius, len, radius]} renderOrder={5} />;
};

const DUST_VERT = /* glsl */ `
attribute vec4 aSeed;
uniform float uTime;
uniform float uScale;
varying float vA;
void main() {
	vec3 p = position;
	p.x += 0.35 * sin(uTime * 0.05 * (0.5 + aSeed.x) + aSeed.y * 6.28);
	p.y += 0.25 * sin(uTime * 0.07 * (0.5 + aSeed.z) + aSeed.x * 6.28) + mod(uTime * 0.012 * (0.4 + aSeed.w), 0.6);
	p.z += 0.3 * cos(uTime * 0.045 * (0.5 + aSeed.w) + aSeed.z * 6.28);
	vec4 mv = modelViewMatrix * vec4(p, 1.0);
	gl_Position = projectionMatrix * mv;
	gl_PointSize = uScale * (0.006 + 0.012 * aSeed.x) / -mv.z;
	vA = (0.35 + 0.65 * aSeed.y) * (0.6 + 0.4 * sin(uTime * (0.6 + aSeed.z) + aSeed.w * 6.28));
}`;
const DUST_FRAG = /* glsl */ `
uniform vec3 uColor;
uniform float uPower;
varying float vA;
void main() {
	float d = length(gl_PointCoord - 0.5) * 2.0;
	float a = smoothstep(1.0, 0.1, d);
	gl_FragColor = vec4(uColor * uPower * vA * a, 1.0);
}`;

const STEAM_VERT = /* glsl */ `
attribute float aPhase;
uniform float uTime;
uniform float uScale;
varying float vA;
void main() {
	float k = fract(uTime * 0.16 + aPhase);
	vec3 p = position;
	p.y += k * 0.34;
	p.x += 0.03 * sin(k * 7.0 + aPhase * 20.0) * k;
	p.z += 0.02 * cos(k * 5.0 + aPhase * 13.0) * k;
	vec4 mv = modelViewMatrix * vec4(p, 1.0);
	gl_Position = projectionMatrix * mv;
	gl_PointSize = uScale * (0.035 + 0.07 * k) / -mv.z;
	vA = sin(k * 3.1416) * 0.5;
}`;

// Окружение для отражений: металл, лак стола и пол отражают «комнату» — тёмную коробку
// с неоновыми полосами и тёплым софтбоксом. Без этого металл выглядит чёрным пластиком.
const makeEnv = (gl: THREE.WebGLRenderer) => {
	const sc = new THREE.Scene();
	const box = new THREE.BoxGeometry(1, 1, 1);
	const add = (color: THREE.Color, k: number, pos: [number, number, number], scale: [number, number, number]) => {
		const m = new THREE.Mesh(box, new THREE.MeshBasicMaterial({color: color.clone().multiplyScalar(k), side: THREE.DoubleSide}));
		m.position.set(...pos);
		m.scale.set(...scale);
		sc.add(m);
	};
	const shell = new THREE.Mesh(box, new THREE.MeshBasicMaterial({color: '#0d0b16', side: THREE.BackSide}));
	shell.scale.set(10, 4, 10);
	shell.position.set(0, 0.6, 1.5);
	sc.add(shell);
	// точка обзора — над столом; координаты ниже — относительно неё
	add(C.purple, 9, [-2.2, 0.5, -3.3], [0.12, 2.6, 0.05]);
	add(C.purple, 9, [-1.3, 0.5, -3.3], [0.12, 2.6, 0.05]);
	add(C.cyan, 7, [-3.4, 0.6, -3.3], [0.12, 2.8, 0.05]);
	add(C.cyan, 5, [0.5, 2.0, -3.2], [5.5, 0.08, 0.05]);
	add(C.amber, 8, [3.6, 0.4, -3.3], [0.14, 1.4, 0.05]);
	add(C.warm, 7, [-1.6, 2.2, 2.6], [1.4, 0.9, 0.05]); // софтбокс ключевого света
	add(new THREE.Color('#b9c8ff'), 2.5, [2.6, 1.0, 3.5], [1.2, 1.2, 0.05]); // холодный заполняющий
	add(C.purple, 3, [0, -1.15, 1.9], [2.2, 0.04, 0.04]); // полоса под столом
	const pmrem = new THREE.PMREMGenerator(gl);
	const tex = pmrem.fromScene(sc, 0.035, 0.1, 30).texture;
	pmrem.dispose();
	box.dispose();
	return tex;
};

// ------------------------------------------------------------------ студия
export type StudioAssets = {sheets: THREE.Texture[]};

export const Studio: React.FC<{state: StudioState; assets: StudioAssets; viewH: number; env?: boolean}> = ({state, assets, viewH, env = true}) => {
	const gl = useThree((x) => x.gl);
	const scene = useThree((x) => x.scene);
	const envTex = useMemo(() => (env ? makeEnv(gl) : null), [gl, env]);
	scene.environment = envTex;
	scene.environmentIntensity = 0.5 * (0.12 + 0.88 * Math.max(state.neon, state.lamp * 0.5));
	const s = useMemo(() => {
		const room = buildRoom();
		const chair = buildChair();
		const mats = makeMats();
		const neon = {
			purple: new THREE.MeshBasicMaterial({color: '#000'}),
			cyan: new THREE.MeshBasicMaterial({color: '#000'}),
			amber: new THREE.MeshBasicMaterial({color: '#000'}),
			lamp: new THREE.MeshBasicMaterial({color: '#000'}),
			lens: [0, 1, 2].map(() => new THREE.MeshBasicMaterial({color: '#000'})),
			screen: new THREE.MeshBasicMaterial({map: screenTex(), color: '#000'}),
		};
		const sheets = assets.sheets.map((map) => new THREE.MeshStandardMaterial({map, roughness: 0.92, emissiveMap: map, emissive: '#ffffff', emissiveIntensity: 0.03}));
		const cone = new THREE.CylinderGeometry(0.06, 1, 1, 24, 1, true);
		const beams = [0, 1, 2].map(() => beamMat(C.warm));
		const lampBeam = beamMat(C.warm);
		const unit = new THREE.BoxGeometry(1, 1, 1);
		const plane = new THREE.PlaneGeometry(1, 1);
		// пыль
		const N = 220;
		const pos = new Float32Array(N * 3);
		const seed = new Float32Array(N * 4);
		let a = 1234567;
		const rnd = () => {
			a = (a * 1664525 + 1013904223) >>> 0;
			return a / 4294967296;
		};
		for (let i = 0; i < N; i++) {
			pos[i * 3] = -3.6 + rnd() * 7.6;
			pos[i * 3 + 1] = 0.5 + rnd() * 2.4;
			pos[i * 3 + 2] = WALL_Z + 0.2 + rnd() * 5.2;
			for (let k = 0; k < 4; k++) seed[i * 4 + k] = rnd();
		}
		const dustGeo = new THREE.BufferGeometry();
		dustGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
		dustGeo.setAttribute('aSeed', new THREE.BufferAttribute(seed, 4));
		dustGeo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.5, 0), 20);
		const dustMat = new THREE.ShaderMaterial({
			vertexShader: DUST_VERT,
			fragmentShader: DUST_FRAG,
			uniforms: {uTime: {value: 0}, uScale: {value: 1000}, uColor: {value: new THREE.Color('#ffe6c4')}, uPower: {value: 0.5}},
			blending: THREE.AdditiveBlending,
			transparent: true,
			depthWrite: false,
			fog: false,
		});
		const SN = 10;
		const sp = new Float32Array(SN * 3);
		const sph = new Float32Array(SN);
		for (let i = 0; i < SN; i++) {
			sp[i * 3] = MUG.x + (rnd() - 0.5) * 0.04;
			sp[i * 3 + 1] = MUG.y + 0.1;
			sp[i * 3 + 2] = MUG.z + (rnd() - 0.5) * 0.04;
			sph[i] = i / SN + rnd() * 0.05;
		}
		const steamGeo = new THREE.BufferGeometry();
		steamGeo.setAttribute('position', new THREE.BufferAttribute(sp, 3));
		steamGeo.setAttribute('aPhase', new THREE.BufferAttribute(sph, 1));
		steamGeo.boundingSphere = new THREE.Sphere(new THREE.Vector3(MUG.x, MUG.y + 0.2, MUG.z), 2);
		const steamMat = new THREE.ShaderMaterial({
			vertexShader: STEAM_VERT,
			fragmentShader: DUST_FRAG,
			uniforms: {uTime: {value: 0}, uScale: {value: 1000}, uColor: {value: new THREE.Color('#cfd6e6')}, uPower: {value: 0.12}},
			blending: THREE.AdditiveBlending,
			transparent: true,
			depthWrite: false,
			fog: false,
		});
		return {room, chair, mats, neon, sheets, cone, beams, lampBeam, unit, plane, dustGeo, dustMat, steamGeo, steamMat};
	}, [assets]);

	// ---- яркости
	const flick = 0.96 + 0.04 * Math.sin(state.t * 37.0) * Math.sin(state.t * 11.3);
	s.neon.purple.color.copy(glow(C.purple, 3.2 * state.neon * flick));
	s.neon.cyan.color.copy(glow(C.cyan, 2.6 * state.neon));
	s.neon.amber.color.copy(glow(C.amber, 3.2 * state.neon));
	s.neon.lamp.color.copy(glow(C.warm, 5 * state.lamp));
	s.neon.screen.color.copy(glow(new THREE.Color('#ffffff'), 2.2 * state.screen));
	const win = state.win ?? 0;
	for (let i = 0; i < 3; i++) {
		const sp = state.spots[i] + (state.winner === i ? win * 1.2 : 0);
		s.neon.lens[i].color.copy(glow(C.warm, 6 * sp));
		s.beams[i].uniforms.uPower.value = 0.13 * sp;
		s.sheets[i].emissiveIntensity = 0.07 * sp;
	}
	s.lampBeam.uniforms.uPower.value = 0.1 * state.lamp;
	const light = Math.max(state.lamp, state.neon * 0.7);
	s.dustMat.uniforms.uTime.value = state.t;
	s.dustMat.uniforms.uScale.value = viewH * 1.6;
	s.dustMat.uniforms.uPower.value = 0.35 * light;
	s.steamMat.uniforms.uTime.value = state.t;
	s.steamMat.uniforms.uScale.value = viewH * 1.6;
	s.steamMat.uniforms.uPower.value = 0.1 * light;
	const items = getItems();
	items.u.uTime.value = state.t;

	const railZ = WALL_Z + 1.0;
	const neonBar = (key: string, mat: THREE.Material, x: number, y: number, z: number, w: number, h: number, d = 0.03) => (
		<mesh key={key} geometry={s.unit} material={mat} position={[x, y, z]} scale={[w, h, d]} />
	);

	return (
		<group>
			{Object.entries(s.room).map(([key, geo]) => (
				<mesh key={key} geometry={geo} material={(s.mats as Record<string, THREE.Material>)[key]} castShadow={key !== 'popMesh' && key !== 'floor' && key !== 'ceiling'} receiveShadow />
			))}
			{/* кресло */}
			<group position={[SEAT.x + state.chair.x, 0, SEAT.z + state.chair.z]} rotation={[0, state.chair.yaw, 0]}>
				{Object.entries(s.chair).map(([key, geo]) => (
					<mesh key={key} geometry={geo} material={(s.mats as Record<string, THREE.Material>)[key]} castShadow receiveShadow />
				))}
			</group>

			{/* неон: рейки слева, две стойки по бокам панелей, торшер, лента под столом */}
			{neonBar('n1', s.neon.purple, -4.2, 1.66, WALL_Z + 0.085, 0.045, 2.7)}
			{neonBar('n2', s.neon.cyan, -3.15, 1.66, WALL_Z + 0.085, 0.045, 2.7)}
			{neonBar('n3', s.neon.purple, -2.1, 1.66, WALL_Z + 0.085, 0.045, 2.7)}
			{neonBar('n4', s.neon.purple, -1.36, 1.7, WALL_Z + 0.06, 0.06, 2.6)}
			{neonBar('n5', s.neon.purple, 0.66, 1.7, WALL_Z + 0.06, 0.06, 2.6)}
			{neonBar('n6', s.neon.amber, 4.15, 1.25, WALL_Z + 0.55, 0.06, 1.5, 0.06)}
			{neonBar('n7', s.neon.purple, 0, 0.2, DESK.z + DESK.d / 2 - 0.04, DESK.w - 0.34, 0.02, 0.02)}
			{neonBar('n8', s.neon.cyan, 0, ROOM.h - 0.17, WALL_Z + 0.13, 9.2, 0.02, 0.02)}

			{/* лампа: светящаяся полоса снизу головки */}
			<mesh geometry={s.unit} material={s.neon.lamp} position={[LAMP.x + 0.2, LAMP.y + 0.468, LAMP.z - 0.02]} rotation={[0, 0, 0.12]} scale={[0.22, 0.012, 0.05]} />
			<Beam from={new THREE.Vector3(LAMP.x + 0.2, LAMP.y + 0.46, LAMP.z - 0.02)} to={new THREE.Vector3(LAMP.x + 0.26, LAMP.y, LAMP.z - 0.02)} radius={0.34} mat={s.lampBeam} geo={s.cone} />

			{/* экран ноутбука */}
			<group position={[LAPTOP.x, LAPTOP.y, LAPTOP.z]} rotation={[0, -0.75, 0]}>
				<mesh geometry={s.plane} material={s.neon.screen} position={[0, 0.13, -0.148]} rotation={[-0.26, 0, 0]} scale={[0.33, 0.21, 1]} />
			</group>

			{/* листы с логотипами, линзы и лучи спотов */}
			{[0, 1, 2].map((i) => {
				const from = new THREE.Vector3(sheetX(i), ROOM.h - 0.3, railZ - 0.08);
				const to = new THREE.Vector3(sheetX(i), SHEET_Y - 0.15, BOARD.z);
				return (
					<group key={i}>
						<mesh geometry={s.plane} material={s.sheets[i]} position={[sheetX(i), SHEET_Y, BOARD.z + 0.012]} rotation={[0, 0, [-0.035, 0.028, -0.02][i]]} scale={[SHEET, SHEET, 1]} receiveShadow />
						<mesh geometry={s.unit} material={s.neon.lens[i]} position={[from.x, from.y - 0.035, from.z - 0.04]} rotation={[0.85, 0, 0]} scale={[0.06, 0.012, 0.06]} />
						<Beam from={from} to={to} radius={0.52} mat={s.beams[i]} geo={s.cone} />
					</group>
				);
			})}

			{/* предметы в ячейках: падают на полочку и слегка пружинят */}
			{state.items.map((it, k) => {
				const p = cellPos(it.server, it.cell);
				const a = Math.max(0, it.age);
				const bounce = a < 0.6 ? Math.exp(-7 * a) * Math.cos(22 * a) * 0.018 : 0;
				const pop = a < 0.25 ? 1 + 0.25 * Math.sin((a / 0.25) * Math.PI) : 1;
				return (
					<Item key={k} kind={it.kind} size={ITEM_SIZE * pop} position={[p.x, p.y - CELL / 2 + ITEM_SIZE * 0.47 + Math.abs(bounce), p.z + 0.012]} rotation={[-0.1, 0, Math.sin(k * 7.3) * 0.08]} />
				);
			})}

			{/* лоток: кучки изумрудов и угля */}
			{[0, 1, 2, 3, 4].map((i) => (
				<React.Fragment key={i}>
					<Item
						kind="emerald"
						size={0.07}
						position={[TRAY_EMERALD.x + ((i * 37) % 5) * 0.012 - 0.024, TRAY_EMERALD.y - 0.03 + (i % 3) * 0.012, TRAY_EMERALD.z + ((i * 53) % 5) * 0.014 - 0.028]}
						rotation={[-1.2 + i * 0.3, i * 1.1, i * 0.7]}
					/>
					<Item
						kind="coal"
						size={0.07}
						position={[TRAY_COAL.x + ((i * 41) % 5) * 0.012 - 0.024, TRAY_COAL.y - 0.03 + (i % 3) * 0.012, TRAY_COAL.z + ((i * 29) % 5) * 0.014 - 0.028]}
						rotation={[-1.3 + i * 0.4, i * 0.9, i * 1.3]}
					/>
				</React.Fragment>
			))}

			<points geometry={s.dustGeo} material={s.dustMat} renderOrder={6} />
			<points geometry={s.steamGeo} material={s.steamMat} renderOrder={6} />
		</group>
	);
};

// ------------------------------------------------------------------ свет
// Семь источников: рассеянный, основной (тёплый, с тенью), контровой (фиолетовый неон),
// спот на доску, лампа, экран ноутбука, неон у стены.
const smooth01 = (x: number) => {
	const k = Math.min(1, Math.max(0, x));
	return k * k * (3 - 2 * k);
};
export const StudioLights: React.FC<{state: StudioState; head: THREE.Vector3}> = ({state, head}) => {
	const l = useMemo(() => {
		const key = new THREE.SpotLight('#ffdcb8', 0, 12, 0.5, 0.75, 1.6);
		key.position.set(-2.0, 2.5, 3.1);
		key.castShadow = true;
		key.shadow.mapSize.set(2048, 2048);
		key.shadow.radius = 7;
		key.shadow.bias = -0.0004;
		key.shadow.normalBias = 0.012;
		key.shadow.camera.near = 1.2;
		key.shadow.camera.far = 9;
		const rim = new THREE.SpotLight('#9a6bff', 0, 10, 0.7, 0.8, 1.6);
		rim.position.set(2.3, 2.5, -2.2);
		const board = new THREE.SpotLight('#fff0dc', 0, 8, 0.75, 0.9, 1.4);
		board.position.set(BOARD.x, ROOM.h - 0.25, WALL_Z + 2.1);
		board.target.position.set(BOARD.x, 1.6, BOARD.z);
		const lamp = new THREE.PointLight('#ffc890', 0, 3.2, 1.8);
		lamp.position.set(LAMP.x + 0.22, LAMP.y + 0.4, LAMP.z - 0.02);
		const screen = new THREE.PointLight('#8fb6ff', 0, 3, 1.6);
		screen.position.set(LAPTOP.x - 0.12, LAPTOP.y + 0.16, LAPTOP.z - 0.1);
		const neon = new THREE.PointLight('#8f5bff', 0, 4.5, 1.6);
		neon.position.set(-0.4, 1.9, WALL_Z + 0.6);
		const cyan = new THREE.PointLight('#37c8ff', 0, 5, 1.6);
		cyan.position.set(-3.0, 1.8, WALL_Z + 0.9);
		return {key, rim, board, lamp, screen, neon, cyan};
	}, []);
	// основной свет стоит слева от камеры; когда ведущий уходит к правому краю доски, свет едет за ним,
	// иначе у третьего листа лицо остаётся в тени
	l.key.position.set(-2.0 + Math.max(0, head.x - 0.6), 2.5, 3.1);
	l.key.target.position.copy(head).add(new THREE.Vector3(0, -0.25, 0.1));
	// контровой свет: за столом он светит из-за спины справа. У доски за спиной места нет — оттуда он
	// бил вскользь по листам и засвечивал логотипы, поэтому там он уходит под потолок над доской
	// и светит сверху вниз, от стены в комнату: волосы и плечи подсвечены, доска не задета
	const atBoard = smooth01((-0.6 - head.z) / 0.9);
	l.rim.position.set(2.3 + (head.x - 0.9 - 2.3) * atBoard, 2.5 + 0.65 * atBoard, -2.2 - 0.25 * atBoard);
	l.rim.angle = 0.7 - 0.25 * atBoard;
	l.rim.target.position.copy(head);
	l.key.intensity = 64 * state.lamp;
	l.rim.intensity = 95 * state.neon * (1 - 0.68 * atBoard);
	const sp = (state.spots[0] + state.spots[1] + state.spots[2]) / 3;
	l.board.intensity = 17 * (0.25 * state.neon + 0.75 * sp) + (state.win ?? 0) * 12;
	l.lamp.intensity = 1.5 * state.lamp;
	l.screen.intensity = 1.5 * state.screen * (0.92 + 0.08 * Math.sin(state.t * 9.0) * Math.sin(state.t * 2.3));
	l.neon.intensity = 3 * state.neon;
	l.cyan.intensity = 3.5 * state.neon;
	const amb = 0.05 + 0.75 * Math.max(state.neon, state.lamp * 0.6);
	return (
		<>
			<hemisphereLight args={['#3a3d4e', '#131114', amb]} />
			<primitive object={l.key} />
			<primitive object={l.key.target} />
			<primitive object={l.rim} />
			<primitive object={l.rim.target} />
			<primitive object={l.board} />
			<primitive object={l.board.target} />
			<primitive object={l.lamp} />
			<primitive object={l.screen} />
			<primitive object={l.neon} />
			<primitive object={l.cyan} />
		</>
	);
};
