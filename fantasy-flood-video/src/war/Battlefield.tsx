import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {hash3} from '../lib/rng';
import {Aurora, type Curtain} from '../dance/Aurora';
import {VoxelWorld, animFrame, type Atlas, type BlockId} from './blocks';
import {Rift, RiftLights, fissureDist, nearRift} from './Rift';
import {nearHouse, placeHouses, planHouses} from './houses';
import {Backdrop} from './Backdrop';
import {HW_LOGO_AT, HW_LOGO_W, LOGO_HIT, ShrineTop} from './Shrine';
import {LogoPieces, makeCrownScreen, makePcScreen} from './film/fx';

// Поле боя у спавна HolyWorld: ровная заснеженная равнина в чаше холмов с
// елями и валунами. На севере — ступенчатый постамент из каменных кирпичей с
// ПК и логотипом HW, на юге — разлом FunTime (Rift.tsx): от него по полю идёт
// трещина с магмой, снег вокруг сгорел в незерак. Всё из настоящих блоков игры.

export const FIELD = {x0: -38, x1: 38, z0: -30, z1: 76};
export const SHRINE = new THREE.Vector3(0, 3, -18); // верх постамента (здесь стоит ПК, над ним логотип HW — Shrine.tsx)
export const CAMPFIRES: THREE.Vector3[] = [
	[-6, -24],
	[6, -24],
	[-6, -12],
	[6, -12],
].map(([x, z]) => new THREE.Vector3(x + 0.5, 4, z + 0.5));

const EXT = {x0: -96, x1: 96, z0: -92, z1: 120}; // кратно 4: за краем — крупные горы (Backdrop)

// гладкий шум на сетке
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

const fieldDist = (x: number, z: number) => {
	const dx = Math.max(FIELD.x0 - x, 0, x - FIELD.x1);
	const dz = Math.max(FIELD.z0 - z, 0, z - FIELD.z1);
	return Math.hypot(dx, dz);
};

export const groundHeight = (x: number, z: number) => {
	const d = fieldDist(x, z);
	if (d <= 0) return 0;
	const n = vnoise(x, z, 9, 11) * 0.7 + vnoise(x, z, 4, 12) * 0.3;
	// за постаментом — горы выше
	const north = z < -40 ? (-40 - z) * 0.25 : 0;
	return Math.max(0, Math.min(22, Math.floor(d * 0.45 + n * 5 - 1.5 + north)));
};

// большие дома на опушке (houses.ts)
export const HOUSES = planHouses({ext: EXT, field: FIELD, fieldDist, groundHeight, nearRift});

// ели вокруг поля: x, z, случайное число для высоты (нужны и в начале фильма — объехать)
export const TREES: [number, number, number][] = [];
{
	const CELL = 7;
	for (let cx = Math.floor(EXT.x0 / CELL); cx < EXT.x1 / CELL; cx++)
		for (let cz = Math.floor(EXT.z0 / CELL); cz < EXT.z1 / CELL; cz++) {
			const r = hash3(cx, cz, 41, 1);
			const x = cx * CELL + Math.floor(hash3(cx, cz, 42, 1) * (CELL - 2)) + 1;
			const z = cz * CELL + Math.floor(hash3(cx, cz, 43, 1) * (CELL - 2)) + 1;
			const d = fieldDist(x, z);
			const p = d > 4 ? 0.7 : d > 0 ? 0.3 : fieldDist(x, z) === 0 && (x < FIELD.x0 + 5 || x > FIELD.x1 - 5) && z > -6 && z < 40 ? 0.12 : 0;
			if (r > p || nearRift(x, z) < 16 || nearHouse(HOUSES, x, z) < 4 || (Math.abs(x) < 14 && z < -6 && z > -32)) continue;
			TREES.push([x, z, hash3(cx, cz, 44, 1)]);
		}
}

// валуны: x, z, номер (нужны и в начале фильма — объехать)
export const BOULDERS: [number, number, number][] = [];
for (let i = 0; i < 70; i++) {
	const x = Math.floor(EXT.x0 + 10 + hash3(i, 51, 1, 1) * (EXT.x1 - EXT.x0 - 20));
	const z = Math.floor(EXT.z0 + 10 + hash3(i, 52, 1, 1) * (EXT.z1 - EXT.z0 - 20));
	const d = fieldDist(x, z);
	const edge = d === 0 && (x < FIELD.x0 + 6 || x > FIELD.x1 - 6 || z > FIELD.z1 - 6);
	if (!(d > 0 || edge) || nearRift(x, z) < 12 || nearHouse(HOUSES, x, z) < 3) continue;
	BOULDERS.push([x, z, i]);
}

// клетки, которые разлом выжигает (незерак, трещина): до прихода трещины их
// закрывает «крышка» из снега (Battlefield, mood.scar), x/z/высота верха
const LID: [number, number, number][] = [];

const buildWorld = () => {
	const w = new VoxelWorld();
	LID.length = 0;
	// земля столбиками: сверху снег, под ним земля, глубже камень
	for (let x = EXT.x0; x < EXT.x1; x++)
		for (let z = EXT.z0; z < EXT.z1; z++) {
			const h = groundHeight(x + 0.5, z + 0.5);
			let top: BlockId = 'snow';
			if (h === 0) {
				const n = vnoise(x, z, 5, 21);
				const n2 = hash3(x, z, 22, 1);
				if (n > 0.72 || (n < 0.15 && n2 > 0.4)) top = 'powder';
				// утоптанная тропа от постамента в поле
				if (Math.abs(x + 0.5) < 1.8 + vnoise(x, z, 3, 23) && z > -12 && z < 14 && n2 > 0.25) top = n2 > 0.7 ? 'gravel' : 'coarse';
			}
			// выжженный разломом снег: незерак, багровый нилий, магма
			const pd = nearRift(x + 0.5, z + 0.5) + vnoise(x, z, 3, 31) * 4;
			if (pd < 12 || fissureDist(x + 0.5, z + 0.5) < 0) LID.push([x, z, h]);
			if (pd < 12) {
				const r = hash3(x, z, 32, 1);
				top = pd < 5 ? (r > 0.86 ? 'magma' : r > 0.45 ? 'netherrack' : 'nylium') : r > 0.55 ? 'nylium' : r > 0.3 ? 'netherrack' : top;
			}
			// трещина: глубиной 5 блоков, на дне магма; стенки у трещины — тоже вглубь
			const fd = fissureDist(x + 0.5, z + 0.5);
			const crack = fd < 0;
			const y0 = fd < 2 ? -7 : -3;
			// верхний блок — y = h - 1 (его верх на высоте h)
			for (let y = y0; y < (crack ? -5 : h); y++) {
				let b: BlockId = crack ? 'magma' : y === h - 1 ? top : y >= h - 3 ? 'dirt' : y < -4 ? 'netherrack' : 'stone';
				if (b === 'stone' && hash3(x, y, z, 5) > 0.8) b = 'andesite';
				w.set(x, y, z, b);
			}
		}

	// ели
	for (const [x, z, r] of TREES) spruce(w, x, groundHeight(x + 0.5, z + 0.5), z, r);

	// валуны по краям поля и на холмах
	for (const [x, z, i] of BOULDERS) boulder(w, x, groundHeight(x + 0.5, z + 0.5), z, i);

	shrine(w);
	placeHouses(w, HOUSES, groundHeight);
	return w;
};

// Снежная крышка над будущими шрамами разлома: тонкие квадраты на уровне
// снега. Видна только севернее «фронта» трещины (uFront); у фронта снег тает
// раскалённой кромкой.
const lidGeometry = () => {
	const pos: number[] = [];
	const uv: number[] = [];
	const nrm: number[] = [];
	const idx: number[] = [];
	for (const [x, z, h] of LID) {
		const b = pos.length / 3;
		const y = h + 0.004;
		pos.push(x, y, z, x, y, z + 1, x + 1, y, z + 1, x + 1, y, z);
		uv.push(0, 1, 0, 0, 1, 0, 1, 1);
		for (let i = 0; i < 4; i++) nrm.push(0, 1, 0);
		idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
	}
	const g = new THREE.BufferGeometry();
	g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
	g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
	g.setIndex(idx);
	return g;
};
// где фронт трещины при данном scar: 0 — разлома ещё не было, 1 — трещина дошла до конца
export const scarFront = (scar: number) => (scar <= 0 ? 1000 : 82 - 50 * Math.min(1, scar));

export const spruce = (w: VoxelWorld, x: number, y0: number, z: number, r: number) => {
	const H = 7 + Math.floor(r * 5);
	for (let y = 0; y < H; y++) w.set(x, y0 + y, z, 'log');
	// ярусы сверху вниз: ширина то растёт, то чуть сужается, как у ели в игре
	const RAD = [0, 1, 1, 2, 1, 2, 3, 2, 3, 2, 3];
	const top = y0 + H;
	for (let k = 0; k < Math.min(RAD.length, H - 1); k++) {
		const y = top - k;
		const rad = RAD[k];
		for (let dx = -rad; dx <= rad; dx++)
			for (let dz = -rad; dz <= rad; dz++) {
				if (dx * dx + dz * dz > rad * rad + (rad > 1 ? 1 : 0.5)) continue;
				if (dx === 0 && dz === 0 && y < top) continue;
				if (!w.get(x + dx, y, z + dz)) w.set(x + dx, y, z + dz, 'leaves');
			}
	}
};

const boulder = (w: VoxelWorld, x: number, y0: number, z: number, seed: number) => {
	const R = 1 + hash3(seed, 61, 1, 1) * 1.6;
	const kinds: BlockId[] = ['cobble', 'mossy', 'andesite', 'stone'];
	for (let dx = -2; dx <= 2; dx++)
		for (let dy = 0; dy <= 2; dy++)
			for (let dz = -2; dz <= 2; dz++) {
				if (dx * dx + (dy * 1.4) ** 2 + dz * dz > R * R) continue;
				const k = kinds[Math.floor(hash3(x + dx, dy, z + dz, seed) * kinds.length)];
				w.set(x + dx, y0 + dy, z + dz, k);
			}
};

// постамент: три яруса каменных кирпичей, по углам столбы с кострами
const shrine = (w: VoxelWorld) => {
	const tiers = [
		{r: 6, y: 0},
		{r: 4, y: 1},
		{r: 2, y: 2},
	];
	const cz = -18;
	for (const {r, y} of tiers)
		for (let x = -r; x <= r; x++)
			for (let z = cz - r; z <= cz + r; z++) {
				const edge = Math.abs(x) === r || Math.abs(z - cz) === r;
				const h = hash3(x, y, z, 71);
				w.set(x, y, z, edge && (Math.abs(x) === r) === (Math.abs(z - cz) === r) ? 'chiseled' : h > 0.82 ? 'cracked' : h > 0.7 ? 'mossy' : 'bricks');
			}
	for (const c of CAMPFIRES) {
		const x = Math.floor(c.x);
		const z = Math.floor(c.z);
		for (let y = 1; y < 4; y++) w.set(x, y, z, y === 3 ? 'chiseled' : 'deepslate');
	}
};

// ------------------------------------------------------------------ небо
export const skyVertex = /* glsl */ `
varying vec3 vDir;
void main() {
	vDir = normalize(position);
	gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;
export const skyFragment = /* glsl */ `
uniform float uDawn;
uniform float uRift;
uniform float uRed;
varying vec3 vDir;
float hash(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 45.164))) * 43758.5453); }
void main() {
	float h = clamp(vDir.y, -0.1, 1.0);
	vec3 nightTop = vec3(0.012, 0.02, 0.05);
	vec3 nightHor = vec3(0.07, 0.1, 0.2);
	vec3 dawnTop = vec3(0.16, 0.25, 0.45);
	vec3 dawnHor = vec3(1.0, 0.62, 0.42);
	// кровавое небо, пока открыт разлом
	float rr = uRed * (1.0 - uDawn);
	vec3 top = mix(mix(nightTop, vec3(0.07, 0.004, 0.018), rr), dawnTop, uDawn);
	vec3 hor = mix(mix(nightHor, vec3(0.3, 0.035, 0.06), rr), dawnHor, uDawn);
	// рассвет на юге (+z), где был разлом — тёплое пятно у горизонта
	float sunSide = pow(max(0.0, vDir.z * 0.8 + 0.2), 2.0) * uDawn;
	vec3 c = mix(hor, top, pow(max(h, 0.0), 0.45));
	c += vec3(1.0, 0.45, 0.25) * sunSide * pow(1.0 - max(h, 0.0), 3.0) * 0.8;
	// зарево разлома на юге
	vec3 rd = normalize(vec3(0.0, 0.45, 1.0));
	float rg = max(dot(vDir, rd), 0.0);
	c += vec3(0.55, 0.05, 0.3) * (pow(rg, 10.0) * 0.8 + pow(rg, 3.0) * 0.18) * uRift;
	// звёзды — квадратные точки, как в игре
	vec3 q = floor(vDir * 420.0);
	float s = step(0.9975, hash(q)) * smoothstep(0.02, 0.25, h) * (1.0 - uDawn);
	c += vec3(s) * 0.9;
	gl_FragColor = vec4(c, 1.0);
	#include <colorspace_fragment>
}`;

const GREEN: [string, string, string] = ['#3dff9a', '#35d8ff', '#a35cff'];
// сияние высоко и далеко на севере — над горами
export const CURTAINS: Curtain[] = [
	{pos: [-80, 112, -330], rotY: 0.2, width: 480, height: 95, seed: 1.4, i: 1.25, colors: GREEN},
	{pos: [90, 124, -360], rotY: -0.25, width: 500, height: 100, seed: 3.3, i: 1.0},
	{pos: [0, 150, -400], rotY: 0.04, width: 620, height: 80, seed: 6.2, i: 0.85, colors: GREEN},
];

// ------------------------------------------------------------------ снегопад у камеры
const FLAKES = 1400;
const BOX = 36;
export const Snowfall: React.FC<{t: number; cam: THREE.Vector3; amount: number; tex: THREE.Texture}> = ({t, cam, amount, tex}) => {
	const seeds = useMemo(() => Array.from({length: FLAKES * 2}, (_, i) => [hash3(i, 1, 2, 3), hash3(i, 4, 5, 6), hash3(i, 7, 8, 9), 0.6 + hash3(i, 9, 9, 9) * 0.8]), []);
	const geo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(FLAKES * 2 * 3), 3));
		return g;
	}, []);
	const mat = useMemo(() => new THREE.PointsMaterial({size: 0.11, map: tex, transparent: true, depthWrite: false, color: '#f0f6ff', alphaTest: 0.05}), [tex]);
	// больше 1 — метель: снега до двух раз больше и сильный боковой ветер
	const n = Math.min(FLAKES * 2, Math.round(FLAKES * amount));
	const wind = 0.6 + Math.max(0, amount - 1) * 5;
	useLayoutEffect(() => {
		const a = geo.getAttribute('position') as THREE.BufferAttribute;
		const wrap = (v: number, c: number) => c - BOX / 2 + ((((v - c + BOX / 2) % BOX) + BOX) % BOX);
		for (let i = 0; i < n; i++) {
			const [sx, sy, sz, v] = seeds[i];
			const x = sx * BOX * 3 + Math.sin(t * 0.7 + i) * 0.4 + t * wind;
			const y = sy * BOX * 3 - t * v * 1.6;
			const z = sz * BOX * 3 + Math.cos(t * 0.5 + i) * 0.3;
			a.setXYZ(i, wrap(x, cam.x), Math.max(-1, wrap(y, cam.y + 6)), wrap(z, cam.z));
		}
		geo.setDrawRange(0, n);
		a.needsUpdate = true;
	});
	return <points geometry={geo} material={mat} frustumCulled={false} />;
};

// ------------------------------------------------------------------ сцена
export type BattlefieldAssets = {
	atlas: Atlas;
	portalTex: THREE.Texture;
	fireTex: THREE.Texture;
	moon: THREE.Texture;
	sun: THREE.Texture;
	clouds: THREE.Texture;
	flake: THREE.Texture;
	logo: THREE.Texture;
	letters: THREE.Texture;
	snowTex: THREE.Texture;
	ftLogo?: THREE.Texture;
	skins?: Record<string, THREE.Texture>;
};

// dawn: 0 — ночь, 1 — рассвет; rift: 0 — разлома нет, 1 — раскрыт; pulse — вспышки разлома в такт; snow — снегопад
// red — сияние краснеет; scar — трещина бежит по полю (0 — поле ещё целое, 1 — вся выжжена; по умолчанию 1)
// pcTake/pcEvap — FunTime на экране ПК (fx.makePcScreen); logoBrk — секунды после того, как логотип HW разбит (<0 — целый), logoFix — сборка 0…1
export type Mood = {
	dawn: number;
	rift: number;
	pulse?: number;
	snow: number;
	aurora: number;
	red?: number;
	scar?: number;
	pcTake?: number;
	pcEvap?: number;
	logoBrk?: number;
	logoFix?: number;
	pcCrown?: number;
	fog?: number; // метель: во сколько раз гуще туман (1 — обычный)
	pcGone?: number; // 1 — ПК с постамента забрали (финал второй части)
};

export const Battlefield: React.FC<{t: number; assets: BattlefieldAssets; mood: Mood; cam: THREE.Vector3}> = ({t, assets, mood, cam}) => {
	const geo = useMemo(() => buildWorld().build(assets.atlas), [assets.atlas]);
	const lidGeo = useMemo(() => (geo ? lidGeometry() : null), [geo]);
	const lid = useMemo(() => ({value: 1000}), []);
	const lidMat = useMemo(() => {
		const m = new THREE.MeshLambertMaterial({map: assets.snowTex});
		m.onBeforeCompile = (sh) => {
			sh.uniforms.uFront = lid;
			sh.vertexShader = sh.vertexShader
				.replace('#include <common>', '#include <common>\nvarying float vLidZ;')
				.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLidZ = position.z + 0.5;');
			sh.fragmentShader = sh.fragmentShader
				.replace('#include <common>', '#include <common>\nuniform float uFront;\nvarying float vLidZ;')
				.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (vLidZ > uFront) discard;')
				.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vec3(1.0, 0.35, 0.08) * exp(-(uFront - vLidZ) * 1.4) * 2.2 * step(uFront, 900.0);');
		};
		m.customProgramCacheKey = () => 'scar-lid';
		return m;
	}, [assets.snowTex, lid]);
	const pc = useMemo(() => (assets.ftLogo ? makePcScreen(assets.logo.image as HTMLImageElement, assets.ftLogo.image as CanvasImageSource) : null), [assets.logo, assets.ftLogo]);
	const take = mood.pcTake ?? 0;
	const evap = mood.pcEvap ?? 0;
	const onScreen = pc && take > 0.001 && evap < 0.999 ? pc : null;
	onScreen?.draw({take, evap, t});
	// вторая часть: на экране лицо 1DEX1 в короне (pcCrown 0..1)
	const meSkin = assets.skins?.['skin.png'];
	const crown = useMemo(() => (meSkin ? makeCrownScreen(assets.logo.image as HTMLImageElement, meSkin.image as CanvasImageSource) : null), [assets.logo, meSkin]);
	const ck = mood.pcCrown ?? 0;
	const crownOn = crown && ck > 0.001 ? crown : null;
	crownOn?.draw(ck, t);
	const logoWhole = (mood.logoBrk ?? -1) < 0 || (mood.logoFix ?? 0) >= 1;
	const front = scarFront(mood.scar ?? 1);
	lid.value = front;
	const mat = useMemo(() => {
		const m = new THREE.MeshLambertMaterial({map: assets.atlas.tex, vertexColors: true, alphaTest: 0.5, side: THREE.FrontSide});
		// магма, светокамень, плачущий обсидиан светятся сами, даже в темноте
		m.onBeforeCompile = (sh) => {
			sh.vertexShader = sh.vertexShader
				.replace('#include <common>', '#include <common>\nattribute float glow;\nvarying float vGlow;')
				.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = glow;');
			sh.fragmentShader = sh.fragmentShader
				.replace('#include <common>', '#include <common>\nvarying float vGlow;')
				.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vGlow * 0.8;');
		};
		m.customProgramCacheKey = () => 'voxel-glow';
		return m;
	}, [assets.atlas]);
	const skyMat = useMemo(
		() =>
			new THREE.ShaderMaterial({
				vertexShader: skyVertex,
				fragmentShader: skyFragment,
				uniforms: {uDawn: {value: 0}, uRift: {value: 0}, uRed: {value: 0}},
				side: THREE.BackSide,
				depthWrite: false,
				fog: false,
			}),
		[],
	);
	const fireMat = useMemo(() => new THREE.MeshBasicMaterial({map: assets.fireTex, transparent: true, alphaTest: 0.1, side: THREE.DoubleSide, depthWrite: false, toneMapped: false}), [assets.fireTex]);
	const cloudMat = useMemo(() => {
		const tex = assets.clouds;
		tex.wrapS = THREE.RepeatWrapping;
		tex.wrapT = THREE.RepeatWrapping;
		tex.repeat.set(3, 3);
		return new THREE.MeshBasicMaterial({map: tex, transparent: true, opacity: 0.5, depthWrite: false, side: THREE.DoubleSide, fog: false});
	}, [assets.clouds]);
	skyMat.uniforms.uDawn.value = mood.dawn;
	skyMat.uniforms.uRift.value = mood.rift;
	skyMat.uniforms.uRed.value = mood.red ?? 0;
	animFrame(assets.portalTex, 32, t);
	animFrame(assets.fireTex, 8, t);
	assets.clouds.offset.set(t * 0.002, 0);
	const rr = (mood.red ?? 0) * (1 - mood.dawn);
	cloudMat.color.setRGB(0.18 + 0.8 * mood.dawn + 0.34 * rr, 0.2 + 0.62 * mood.dawn - 0.12 * rr, 0.3 + 0.5 * mood.dawn - 0.16 * rr);
	const flick = (i: number) => 0.85 + 0.15 * Math.sin(t * 11 + i * 2.1) * Math.sin(t * 7.3 + i);
	return (
		<group>
			<mesh material={skyMat} renderOrder={-10} frustumCulled={false}>
				<sphereGeometry args={[480, 32, 16]} />
			</mesh>
			{/* луна и солнце — квадратные, как в игре */}
			<sprite position={[-160, 210, -330]} scale={58 * (1 - mood.dawn * 0.6)}>
				<spriteMaterial map={assets.moon} fog={false} depthWrite={false} opacity={1 - mood.dawn * 0.85} transparent blending={THREE.AdditiveBlending} />
			</sprite>
			{mood.dawn > 0.01 ? (
				<sprite position={[60, -10 + 90 * mood.dawn, 420]} scale={90}>
					<spriteMaterial map={assets.sun} fog={false} depthWrite={false} blending={THREE.AdditiveBlending} transparent opacity={mood.dawn} />
				</sprite>
			) : null}
			<mesh material={cloudMat} position={[0, 170, 0]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[900, 900]} />
			</mesh>
			<Aurora t={t} curtains={CURTAINS} dim={mood.aurora} red={mood.red ?? 0} />
			<mesh geometry={geo} material={mat} />
			{lidGeo && front > -40 ? <mesh geometry={lidGeo} material={lidMat} /> : null}
			<Backdrop assets={assets} near={EXT} groundHeight={groundHeight} dawn={mood.dawn} red={mood.red ?? 0} />
			<ShrineTop t={t} assets={assets} dim={1} screen={crownOn?.tex ?? onScreen?.tex} logo={logoWhole} pc={(mood.pcGone ?? 0) < 1} />
			{logoWhole ? null : <LogoPieces logo={assets.logo} letters={assets.letters} at={HW_LOGO_AT} width={HW_LOGO_W} hit={LOGO_HIT} brk={mood.logoBrk ?? 0} fix={mood.logoFix ?? 0} />}
			<Rift t={t} open={mood.rift} pulse={mood.pulse} front={front > 900 ? 1000 : front} cam={cam} assets={assets} />
			<RiftLights open={mood.rift} pulse={mood.pulse} />
			{/* костры на столбах постамента */}
			{CAMPFIRES.map((c, i) => (
				<group key={i} position={c}>
					{[0, Math.PI / 2].map((r) => (
						<mesh key={r} material={fireMat} rotation={[0, r + Math.PI / 4, 0]} position={[0, 0.5, 0]}>
							<planeGeometry args={[1, 1]} />
						</mesh>
					))}
				</group>
			))}
			{CAMPFIRES.slice(0, 2).map((c, i) => (
				<pointLight key={i} position={[c.x, c.y + 1.2, c.z + 2]} color="#ff9a3c" intensity={16 * flick(i)} distance={14} decay={1.4} />
			))}
			<Snowfall t={t} cam={cam} amount={mood.snow} tex={assets.flake} />
		</group>
	);
};

// Свет ночи и рассвета: луна, небо, тёплое солнце
export const FieldLights: React.FC<{mood: Mood}> = ({mood}) => {
	const d = mood.dawn;
	const sky = new THREE.Color('#7f9cff').lerp(new THREE.Color('#ff7f95'), 0.45 * (mood.red ?? 0) * (1 - d)).lerp(new THREE.Color('#ffd6b0'), d);
	const ground = new THREE.Color('#202838').lerp(new THREE.Color('#6a5a60'), d);
	return (
		<>
			<hemisphereLight args={[sky, ground, (0.7 + 0.4 * d) * Math.PI]} />
			<directionalLight position={[-30, 60, 40]} intensity={(1.05 - 0.6 * d) * Math.PI} color="#c4d4ff" />
			<directionalLight position={[40, 18, 120]} intensity={1.5 * d * Math.PI} color="#ffb27a" />
			{/* экспоненциальный туман: поле чистое, дальние горы и эмблемы — в дымке */}
			<fogExp2
				attach="fog"
				args={[
					new THREE.Color('#121c33')
						.lerp(new THREE.Color('#3b0c16'), (mood.red ?? 0) * (1 - d))
						.lerp(new THREE.Color('#c99a8a'), d)
						.lerp(new THREE.Color('#5d6a85'), Math.min(1, Math.max(0, ((mood.fog ?? 1) - 1) / 10))),
					0.0038 * (mood.fog ?? 1),
				]}
			/>
		</>
	);
};
