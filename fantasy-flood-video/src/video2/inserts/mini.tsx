import React, {useMemo} from 'react';
import * as THREE from 'three';
import {hash3} from '../../lib/rng';
import {P, type FPose} from '../../war/rig';
import {Hero, heroMats, makeHeroSkin, type HeroSkin} from '../Hero';
import {kitMat} from '../mats';
import {spriteGeo} from '../skin3d';
import {artOf, mul, noisePaint, pixelTex, plankPaint, woolPaint, type RGB} from '../tex';

// Набор для вставок — коротких сценок, которые идут поверх рассказа (кейс, скупщик, свадьба…).
// Всё рисуется теми же материалами и той же постобработкой, что и студия:
//   • статисты — та же модель, что у ведущего, со скинами, нарисованными кодом;
//   • мир — коробки из Kit с пиксельными текстурами (свои, не из игры);
//   • предметы — объёмный пиксель-арт (монета, сердце, меч…).
// Как и в студии, всё — чистая функция времени.

// ------------------------------------------------------------------ математика
export const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const sm = (x: number) => {
	const k = cl(x);
	return k * k * (3 - 2 * k);
};
export const up = (x: number) => 1 - Math.pow(1 - cl(x), 3);
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const pulse = (x: number) => Math.exp(-x * x);
export const rnd = (i: number, seed = 1) => hash3(i, seed, 17);
export const noise = (t: number, seed: number) => {
	const i = Math.floor(t);
	const f = t - i;
	const a = hash3(i, seed, 23) * 2 - 1;
	const b = hash3(i + 1, seed, 23) * 2 - 1;
	return a + (b - a) * (f * f * (3 - 2 * f));
};
// «выскочил и осел»: 0 → чуть больше 1 → 1
export const pop = (x: number) => {
	const k = cl(x);
	return k <= 0 ? 0 : 1 + 0.35 * Math.sin(k * Math.PI) * (1 - k) - Math.pow(1 - k, 3);
};
export type V3 = [number, number, number];

// ------------------------------------------------------------------ скины, нарисованные кодом
export type SkinSpec = {
	skin?: string;
	hair?: string;
	top: string; // кофта / рубашка
	bottom?: string; // штаны
	shoes?: string;
	sleeves?: number; // сколько рядов руки закрыто рукавом (12 — до кисти, 4 — футболка)
	eyes?: string;
	hood?: boolean; // капюшон поверх головы
	dress?: boolean; // платье до пола
	veil?: boolean; // фата
	tie?: string;
	stripe?: string; // полоса на груди
	mask?: string; // маска на нижней половине лица
	band?: string; // наушники / обруч
};

const hexRgb = (hex: string): RGB => {
	const v = parseInt(hex.slice(1), 16);
	return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
};

type Face = 'top' | 'bottom' | 'right' | 'front' | 'left' | 'back';

export const drawSkin = (s: SkinSpec, seed = 1): HTMLCanvasElement => {
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	const px = (x: number, y: number, hex: string, k = 1) => {
		const [r, gg, b] = hexRgb(hex);
		const n = (0.93 + 0.12 * hash3(x, y, seed)) * k;
		g.fillStyle = `rgb(${Math.min(255, Math.round(r * n))},${Math.min(255, Math.round(gg * n))},${Math.min(255, Math.round(b * n))})`;
		g.fillRect(x, y, 1, 1);
	};
	// развёртка коробки w×h×d с началом (u, v): paint отвечает цветом пикселя грани или null (прозрачно)
	const part = (u: number, v: number, w: number, h: number, d: number, paint: (f: Face, x: number, y: number) => string | null) => {
		const faces: [Face, number, number, number, number][] = [
			['top', u + d, v, w, d],
			['bottom', u + d + w, v, w, d],
			['right', u, v + d, d, h],
			['front', u + d, v + d, w, h],
			['left', u + d + w, v + d, d, h],
			['back', u + 2 * d + w, v + d, w, h],
		];
		for (const [f, x0, y0, fw, fh] of faces)
			for (let y = 0; y < fh; y++)
				for (let x = 0; x < fw; x++) {
					const col = paint(f, x, y);
					if (col) px(x0 + x, y0 + y, col, f === 'bottom' ? 0.8 : f === 'back' ? 0.92 : 1);
				}
	};
	const skin = s.skin ?? '#e8b48c';
	const hair = s.hair ?? '#3a2a1c';
	const bottom = s.bottom ?? '#2c3350';
	const shoes = s.shoes ?? '#1c1c20';
	const sleeves = s.sleeves ?? 12;
	const hairAt = (f: Face, x: number, y: number) => f === 'top' || (f === 'back' && y < 6) || ((f === 'right' || f === 'left') && y < 4) || (f === 'front' && (y < 2 || (y === 2 && (x < 2 || x > 5))));

	// голова
	part(0, 0, 8, 8, 8, (f, x, y) => {
		if (hairAt(f, x, y)) return hair;
		if (f === 'front') {
			if (s.mask && y >= 5) return s.mask;
			if (y === 4 && (x === 1 || x === 6)) return '#ffffff';
			if (y === 4 && (x === 2 || x === 5)) return s.eyes ?? '#2a2a3a';
			if (y === 6 && (x === 3 || x === 4)) return '#8a4a3c';
		}
		return skin;
	});
	// второй слой головы: волосы объёмом, капюшон, фата, наушники
	part(32, 0, 8, 8, 8, (f, x, y) => {
		if (s.hood) return f === 'front' && y >= 2 && y <= 6 && x >= 1 && x <= 6 ? null : f === 'bottom' ? null : s.top;
		if (s.veil && (f === 'top' || f === 'back' || ((f === 'right' || f === 'left') && x < 6))) return '#ffffff';
		if (s.band && ((f === 'top' && x >= 3 && x <= 4) || ((f === 'right' || f === 'left') && y >= 2 && y <= 5 && x >= 2 && x <= 5))) return s.band;
		return f !== 'bottom' && hairAt(f, x, y) ? hair : null;
	});
	// туловище
	part(16, 16, 8, 12, 4, (f, x, y) => {
		if (s.tie && f === 'front' && (x === 3 || x === 4) && y < 7) return s.tie;
		if (s.tie && f === 'front' && y < 2 && (x === 2 || x === 5)) return '#ffffff';
		if (s.stripe && y >= 4 && y <= 5 && f !== 'top' && f !== 'bottom') return s.stripe;
		return s.top;
	});
	// руки
	const arm = (f: Face, _x: number, y: number) => (f === 'top' ? (sleeves > 0 ? s.top : skin) : f === 'bottom' ? skin : y < sleeves ? s.top : skin);
	part(40, 16, 4, 12, 4, arm);
	part(32, 48, 4, 12, 4, arm);
	// ноги
	const leg = (f: Face, _x: number, y: number) => (s.dress ? s.top : f === 'bottom' || y >= 10 ? shoes : bottom);
	part(0, 16, 4, 12, 4, leg);
	part(16, 48, 4, 12, 4, leg);
	return c;
};

const SKINS = new Map<string, HeroSkin>();
export const skinOf = (key: string, spec: SkinSpec, seed = 1): HeroSkin => {
	let s = SKINS.get(key);
	if (!s) {
		s = makeHeroSkin(drawSkin(spec, seed), false);
		SKINS.set(key, s);
	}
	return s;
};

// случайный зритель из толпы: i — номер
const HAIRS = ['#2a1c12', '#5a3a1c', '#c89a3c', '#1a1a20', '#7a2a1a', '#d8d0c0'];
const TOPS = ['#c83c3c', '#3c7ac8', '#3cb46a', '#e0a02c', '#8a4cc8', '#2ab4b4', '#e06aa0', '#d8d8e0', '#404858', '#e0602c'];
const SKINTONES = ['#f0c8a0', '#e8b48c', '#c8946c', '#a8744c', '#f4d4b4'];
const PANTS = ['#2c3350', '#3a3a44', '#4a3a2c', '#1c2a3c'];
export const crowdSkin = (i: number): HeroSkin => {
	const pick = <T,>(a: T[], k: number) => a[Math.floor(rnd(i, k) * a.length) % a.length];
	return skinOf(
		`crowd${i}`,
		{skin: pick(SKINTONES, 1), hair: pick(HAIRS, 2), top: pick(TOPS, 3), bottom: pick(PANTS, 4), sleeves: rnd(i, 5) > 0.5 ? 12 : 4, stripe: rnd(i, 6) > 0.7 ? '#ffffff' : undefined},
		i + 3,
	);
};

// ------------------------------------------------------------------ статист
export const Guy: React.FC<{skin: HeroSkin; pos: V3; facing?: number; pose: FPose; handR?: React.ReactNode; handL?: React.ReactNode; mouth?: number; eyes?: number}> = ({
	skin,
	pos,
	facing = 0,
	pose,
	handR,
	handL,
	mouth,
	eyes = 0,
}) => {
	const mats = heroMats(new THREE.Vector3(pos[0], pos[1], pos[2]), facing, pose, skin.slim);
	return <Hero skin={skin} mats={mats} face={{eyes, mouth: mouth ?? 0, wide: 0.5}} noMouth={mouth === undefined} handR={handR} handL={handL} />;
};

// ------------------------------------------------------------------ позы
export const stand = (o: Partial<FPose> = {}): FPose => P({lean: 0.02, aRf: 0.05, aRo: 0.09, eR: 0.3, aLf: 0.05, aLo: 0.09, eL: 0.28, lRo: 0.05, lLo: 0.05, ...o});
// шаг: phase — фаза (PI на шаг), amp — размах
export const walkPose = (p: FPose, phase: number, amp = 1): FPose => {
	const s = Math.sin(phase);
	p.lRf += 0.52 * s * amp;
	p.lLf -= 0.52 * s * amp;
	p.kR += Math.max(0, -Math.cos(phase)) * 0.75 * amp * (s < 0 ? 1 : 0.35);
	p.kL += Math.max(0, Math.cos(phase)) * 0.75 * amp * (s > 0 ? 1 : 0.35);
	p.aRf -= 0.4 * s * amp;
	p.aLf += 0.4 * s * amp;
	p.eR += 0.15 * amp;
	p.eL += 0.15 * amp;
	p.lean += 0.05 * amp;
	p.twist += 0.06 * s * amp;
	return p;
};
// зритель прыгает с поднятыми руками; seed — чтобы толпа не прыгала в ногу
export const cheerPose = (t: number, seed: number, energy = 1): FPose => {
	const ph = t * (5.2 + 1.6 * rnd(seed, 31)) + rnd(seed, 32) * 6.28;
	const hop = Math.max(0, Math.sin(ph));
	const squat = Math.max(0, -Math.sin(ph));
	const arm = 2.55 + 0.35 * Math.sin(ph + 0.7);
	const one = rnd(seed, 33) > 0.65; // некоторые машут одной рукой
	return stand({
		y: 0.24 * hop * energy,
		kR: 0.5 * squat,
		kL: 0.5 * squat,
		lRf: 0.25 * squat,
		lLf: 0.25 * squat,
		aRf: arm,
		aRo: 0.28,
		eR: 0.25,
		aLf: one ? 0.2 : arm - 0.1,
		aLo: one ? 0.12 : 0.28,
		eL: one ? 0.4 : 0.25,
		hp: -0.18,
		lean: 0.04 * squat,
		hr: 0.08 * Math.sin(ph * 0.5),
	});
};

// ------------------------------------------------------------------ материалы мира
type Paint = (x: number, y: number) => RGB | [number, number, number, number];
const cobblePaint =
	(base: RGB, seed = 5): Paint =>
	(x, y) => {
		const row = Math.floor(y / 4);
		const xs = (x + (row % 2) * 3) % 6;
		const stone = Math.floor((x + (row % 2) * 3) / 6);
		const mortar = y % 4 === 3 || xs === 5;
		return mortar ? mul(base, 0.55) : mul(base, 0.82 + 0.3 * hash3(stone, row, seed) + 0.08 * (hash3(x, y, seed) - 0.5));
	};
const grassPaint =
	(base: RGB, seed = 6): Paint =>
	(x, y) => {
		const n = hash3(x, y, seed);
		return mul(base, n > 0.86 ? 1.22 : n < 0.12 ? 0.78 : 0.92 + 0.16 * n);
	};
const barkPaint =
	(base: RGB, seed = 7): Paint =>
	(x, y) =>
		mul(base, (x % 4 === 3 ? 0.62 : 0.9 + 0.2 * hash3(x, Math.floor(y / 3), seed)) * (0.96 + 0.08 * hash3(x, y, seed)));
const stripePaint =
	(a: RGB, b: RGB): Paint =>
	(x, y) =>
		mul(Math.floor(x / 4) % 2 ? a : b, 0.92 + 0.14 * hash3(x, y, 9));

const std = (paint: Paint, rough: number, metal = 0, extra: THREE.MeshStandardMaterialParameters = {}, bevel = 0.025) =>
	kitMat({map: pixelTex(16, 16, paint), roughness: rough, metalness: metal, ...extra}, bevel);
const flat = (c: RGB, rough: number, metal = 0, amount = 0.08, extra: THREE.MeshStandardMaterialParameters = {}) => std(noisePaint(c, amount), rough, metal, extra);
const glowMat = (hex: string, k: number) => new THREE.MeshBasicMaterial({color: new THREE.Color(hex).multiplyScalar(k), toneMapped: false});

const DEFS: Record<string, () => THREE.Material> = {
	grass: () => std(grassPaint([84, 148, 60]), 0.95, 0, {}, 0),
	dirt: () => flat([122, 86, 58], 0.95, 0, 0.14),
	stone: () => flat([118, 120, 128], 0.9, 0, 0.12),
	darkStone: () => flat([62, 64, 74], 0.85, 0, 0.12),
	cobble: () => std(cobblePaint([124, 124, 130]), 0.92),
	planks: () => std(plankPaint([176, 132, 84]), 0.7),
	darkPlanks: () => std(plankPaint([88, 60, 42]), 0.7),
	log: () => std(barkPaint([96, 70, 46]), 0.9),
	leaves: () => flat([54, 118, 48], 0.9, 0, 0.3),
	gold: () => flat([240, 190, 60], 0.25, 1, 0.1),
	iron: () => flat([196, 200, 208], 0.35, 0.85, 0.06),
	darkIron: () => flat([70, 74, 84], 0.4, 0.8, 0.08),
	white: () => std(woolPaint([236, 236, 240]), 0.9),
	red: () => std(woolPaint([196, 44, 52]), 0.9),
	pink: () => std(woolPaint([240, 130, 170]), 0.9),
	black: () => std(woolPaint([34, 34, 40]), 0.9),
	purple: () => std(woolPaint([120, 70, 200]), 0.9),
	awning: () => std(stripePaint([206, 50, 56], [238, 236, 232]), 0.9),
	wheat: () => flat([226, 190, 80], 0.9, 0, 0.2),
	goldBlock: () => flat([246, 206, 64], 0.45, 0.15, 0.14),
	water: () => new THREE.MeshStandardMaterial({color: '#2f6fd8', roughness: 0.12, metalness: 0.1, transparent: true, opacity: 0.8}),
	glass: () => new THREE.MeshStandardMaterial({color: '#0c1018', roughness: 0.08, metalness: 0.6}),
	glowGold: () => glowMat('#ffc850', 2.6),
	glowWarm: () => glowMat('#ffd9a8', 2.2),
	glowRed: () => glowMat('#ff3040', 2.4),
	glowCyan: () => glowMat('#40d8ff', 2.4),
	glowPurple: () => glowMat('#9a60ff', 2.4),
	glowWhite: () => glowMat('#ffffff', 2.4),
	glowGreen: () => glowMat('#40ff70', 2.4),
};
const MATS = new Map<string, THREE.Material>();
export const mat = (name: string): THREE.Material => {
	let m = MATS.get(name);
	if (!m) {
		m = (DEFS[name] ?? DEFS.stone)();
		MATS.set(name, m);
	}
	return m;
};

// готовая геометрия Kit: по мешу на материал
export const Built: React.FC<{geo: Record<string, THREE.BufferGeometry>; position?: V3; rotation?: V3; scale?: number | V3}> = ({geo, position, rotation, scale}) => (
	<group position={position} rotation={rotation} scale={scale}>
		{Object.entries(geo).map(([k, g]) => (
			<mesh key={k} geometry={g} material={mat(k)} castShadow={!k.startsWith('glow')} receiveShadow={!k.startsWith('glow')} />
		))}
	</group>
);

// ------------------------------------------------------------------ предметы (свой пиксель-арт)
export const ART = {
	coin: artOf(
		['....oooo....', '..ooYYYYoo..', '.oYYyyyyYYo.', '.oYyYYYYyYo.', 'oYyYYyyYYyYo', 'oYyYyWYyYyYo', 'oYyYyYYyYyYo', 'oYyYYyyYYyYo', '.oYyYYYYyYo.', '.oYYyyyyYYo.', '..ooYYYYoo..', '....oooo....'],
		{o: '#7a4a08', Y: '#ffd23e', y: '#e89f12', W: '#fff4c0'},
	),
	heart: artOf(['.rr...rr.', 'rRRr.rRRr', 'rRWRrRRRr', 'rRRRRRRRr', '.rRRRRRr.', '..rRRRr..', '...rRr...', '....r....'], {r: '#7a0a1c', R: '#ff2d4d', W: '#ffb3c0'}),
	star: artOf(['.....o.....', '....oYo....', '....oYo....', 'oooooYooooo', 'oYYYWYYYYYo', '.oYYYYYYYo.', '..oYYYYYo..', '..oYYoYYo..', '.oYYo.oYYo.', '.oYo...oYo.', '.oo.....oo.'], {
		o: '#8a5a00',
		Y: '#ffe14a',
		W: '#fffbe0',
	}),
	potion: artOf(['...www...', '...wbw...', '...wbw...', '..wwbww..', '.wPPPPPw.', 'wPPpPPPPw', 'wPpPPPPPw', 'wPPPPPPPw', 'wPPPPPPPw', '.wPPPPPw.', '..wwwww..'], {
		w: '#cfd8e8',
		b: '#8b5a2b',
		P: '#c13cff',
		p: '#f0b3ff',
	}),
	sword: artOf(
		[
			'.............bbb',
			'............bBWb',
			'...........bBWBb',
			'..........bBWBb.',
			'.........bBWBb..',
			'........bBWBb...',
			'.......bBWBb....',
			'..dd..bBWBb.....',
			'..dDdbBWBb......',
			'...dDdBBb.......',
			'....dDdb........',
			'...hdDDd........',
			'..hHh.dDd.......',
			'.hHh...dd.......',
			'hHh.............',
			'hh..............',
		],
		{b: '#0e3a44', B: '#35d6e6', W: '#c8fbff', d: '#3a2a12', D: '#8a6a2a', h: '#2a1a0a', H: '#6b4a1c'},
	),
	wheat: artOf(['.y..y..y..', 'yYy.yYy.Yy', 'yYy.yYy.yY', '.Yy.yY.yYy', '.yY.Yy.yY.', '..yYyYyY..', '..ttttttt.', '...yYYYy..', '...yYyYy..', '..yYy.yYy.', '..yY...Yy.', '..y.....y.'], {
		y: '#b8860b',
		Y: '#f1c84b',
		t: '#8b4a1c',
	}),
	ingot: artOf(['...iiiiiii..', '..iIIIIIIWi.', '.iIIIIIIIIi.', 'iIIIIIIIIi..', 'iiiiiiiiii..', '.ssssssss...'], {i: '#5c6068', I: '#d8dce4', W: '#ffffff', s: '#3a3d44'}),
	gem: artOf(['...dddd...', '..dBBBBd..', '.dBLLBBBd.', 'dBLWLBBBbd', 'dBLLBBBbbd', 'dBBBBBbbbd', '.dBBBbbbd.', '..dBbbbd..', '...dbbd...', '....dd....'], {
		d: '#0b3a5a',
		B: '#3fd0ff',
		L: '#a8f0ff',
		W: '#ffffff',
		b: '#1b8fc8',
	}),
	play: artOf(
		[
			'..RRRRRRRRRRRR..',
			'.RRRRRRRRRRRRRR.',
			'RRRRRRWRRRRRRRRR',
			'RRRRRRWWWRRRRRRR',
			'RRRRRRWWWWWRRRRR',
			'RRRRRRWWWWWWWRRR',
			'RRRRRRWWWWWRRRRR',
			'RRRRRRWWWRRRRRRR',
			'RRRRRRWRRRRRRRRR',
			'.RRRRRRRRRRRRRR.',
			'..RRRRRRRRRRRR..',
		],
		{R: '#ff1e2d', W: '#ffffff'},
	),
};
export type ArtId = keyof typeof ART;

const SPRITE_GEO = new Map<string, THREE.BufferGeometry>();
const SPRITE_MAT = new Map<string, THREE.Material>();
const spriteMat = (glow: string | null, k: number) => {
	const key = `${glow}:${k}`;
	let m = SPRITE_MAT.get(key);
	if (!m) {
		m = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.3, metalness: 0.25, emissive: glow ?? '#000000', emissiveIntensity: glow ? k : 0});
		SPRITE_MAT.set(key, m);
	}
	return m;
};
// предмет: size — ширина в мире; glow — цвет и сила собственного свечения
export const Sprite: React.FC<{art: ArtId; size: number; position?: V3; rotation?: V3; glow?: string; power?: number; thick?: number; shadow?: boolean}> = ({
	art,
	size,
	position,
	rotation,
	glow,
	power = 0.6,
	thick = 1.8,
	shadow = true,
}) => {
	const key = `${art}:${thick}`;
	let geo = SPRITE_GEO.get(key);
	if (!geo) {
		geo = spriteGeo(ART[art], 1, thick);
		SPRITE_GEO.set(key, geo);
	}
	return <mesh geometry={geo} material={spriteMat(glow ?? null, power)} position={position} rotation={rotation} scale={size} castShadow={shadow} />;
};

// ------------------------------------------------------------------ свет
// солнце с тенями + небо; size — половина стороны области, где нужны тени
export const Sun: React.FC<{from: V3; target?: V3; color?: string; power?: number; sky?: string; ground?: string; amb?: number; size?: number}> = ({
	from,
	target = [0, 0, 0],
	color = '#fff1dc',
	power = 2.6,
	sky = '#9cc4ff',
	ground = '#4a4038',
	amb = 0.9,
	size = 9,
}) => {
	const sun = useMemo(() => {
		const l = new THREE.DirectionalLight('#fff', 1);
		l.castShadow = true;
		l.shadow.mapSize.set(2048, 2048);
		l.shadow.bias = -0.0005;
		l.shadow.normalBias = 0.03;
		l.shadow.radius = 5;
		return l;
	}, []);
	sun.color.set(color);
	sun.intensity = power;
	sun.position.set(from[0], from[1], from[2]);
	sun.target.position.set(target[0], target[1], target[2]);
	const cam = sun.shadow.camera;
	if (cam.right !== size) {
		cam.left = -size;
		cam.right = size;
		cam.top = size;
		cam.bottom = -size;
		cam.near = 0.5;
		cam.far = 70;
		cam.updateProjectionMatrix();
	}
	return (
		<>
			<hemisphereLight args={[sky, ground, amb]} />
			<primitive object={sun} />
			<primitive object={sun.target} />
		</>
	);
};

// прожектор, который светит в заданную точку
export const Spot: React.FC<{from: V3; to: V3; color?: string; power: number; angle?: number; soft?: number; reach?: number}> = ({
	from,
	to,
	color = '#fff1dc',
	power,
	angle = 0.5,
	soft = 0.7,
	reach = 24,
}) => {
	const l = useMemo(() => new THREE.SpotLight('#fff', 1, 24, 0.5, 0.7, 1.6), []);
	l.color.set(color);
	l.intensity = power;
	l.angle = angle;
	l.penumbra = soft;
	l.distance = reach;
	l.position.set(from[0], from[1], from[2]);
	l.target.position.set(to[0], to[1], to[2]);
	return (
		<>
			<primitive object={l} />
			<primitive object={l.target} />
		</>
	);
};

// световой столб / луч прожектора: конус, который только добавляет свет
const CONE = new THREE.CylinderGeometry(0.12, 1, 1, 32, 1, true);
// луч прожектора: свет в пыльном воздухе. Ярче у источника, тает к дальнему концу и к краям
// силуэта (там взгляд идёт вдоль стенки конуса) — поэтому луч не закрывает то, что за ним.
const BEAM_VERT = `
varying vec2 vUv;
varying vec3 vN;
varying vec3 vV;
void main() {
	vUv = uv;
	vec4 mv = modelViewMatrix * vec4(position, 1.0);
	vN = normalize(normalMatrix * normal);
	vV = normalize(-mv.xyz);
	gl_Position = projectionMatrix * mv;
}`;
const BEAM_FRAG = `
uniform vec3 uColor;
uniform float uPower;
varying vec2 vUv;
varying vec3 vN;
varying vec3 vV;
void main() {
	float rim = abs(dot(normalize(vN), normalize(vV)));
	float edge = smoothstep(0.0, 0.85, rim);
	float along = clamp(vUv.y, 0.0, 1.0);
	float fall = (0.08 + 0.92 * along * along) * smoothstep(0.0, 0.12, along);
	gl_FragColor = vec4(uColor * (uPower * edge * edge * fall), 1.0);
	#include <colorspace_fragment>
}`;
const BEAM_MATS = new Map<string, THREE.ShaderMaterial>();
// power — яркость у источника (1 ≈ белый до тонмаппинга)
export const LightBeam: React.FC<{from: V3; to: V3; radius: number; color: string; power: number}> = ({from, to, radius, color, power}) => {
	let m = BEAM_MATS.get(color);
	if (!m) {
		m = new THREE.ShaderMaterial({
			uniforms: {uColor: {value: new THREE.Color(color)}, uPower: {value: 1}},
			vertexShader: BEAM_VERT,
			fragmentShader: BEAM_FRAG,
			transparent: true,
			blending: THREE.AdditiveBlending,
			depthWrite: false,
			side: THREE.DoubleSide,
			toneMapped: false,
		});
		BEAM_MATS.set(color, m);
	}
	const a = new THREE.Vector3(...from);
	const b = new THREE.Vector3(...to);
	const dir = a.clone().sub(b);
	const len = dir.length();
	const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
	const mid = a.add(b).multiplyScalar(0.5);
	// сила — своя у каждого луча: материал общий на цвет, значение ставится перед отрисовкой этого меша
	return (
		<mesh
			geometry={CONE}
			material={m}
			position={mid}
			quaternion={q}
			scale={[radius, len, radius]}
			renderOrder={5}
			onBeforeRender={(_r, _s, _c, _g, mm) => {
				(mm as THREE.ShaderMaterial).uniforms.uPower.value = power;
				(mm as THREE.ShaderMaterial).uniformsNeedUpdate = true;
			}}
		/>
	);
};

// ------------------------------------------------------------------ много одинаковых коробок, которые двигаются
// (обломки, лепестки, блоки мира при вайпе): один вызов отрисовки на материал
const UNIT = new THREE.BoxGeometry(1, 1, 1);
export type BoxInst = {p: V3; s: V3 | number; r?: V3};
export const Boxes: React.FC<{material: string; items: BoxInst[]; max: number; shadow?: boolean}> = ({material, items, max, shadow = true}) => {
	const mesh = useMemo(() => {
		const m = new THREE.InstancedMesh(UNIT, plainMat(material), max);
		m.castShadow = shadow;
		m.receiveShadow = shadow;
		m.frustumCulled = false;
		return m;
	}, [material, max, shadow]);
	const d = useMemo(() => new THREE.Object3D(), []);
	const n = Math.min(max, items.length);
	for (let i = 0; i < n; i++) {
		const it = items[i];
		d.position.set(it.p[0], it.p[1], it.p[2]);
		if (typeof it.s === 'number') d.scale.setScalar(it.s);
		else d.scale.set(it.s[0], it.s[1], it.s[2]);
		d.rotation.set(it.r?.[0] ?? 0, it.r?.[1] ?? 0, it.r?.[2] ?? 0);
		d.updateMatrix();
		mesh.setMatrixAt(i, d.matrix);
	}
	mesh.count = n;
	mesh.instanceMatrix.needsUpdate = true;
	return <primitive object={mesh} />;
};
// тот же рисунок, что у материала мира, но без скруглённых рёбер (для InstancedMesh)
const PLAIN = new Map<string, THREE.Material>();
const plainMat = (name: string) => {
	let m = PLAIN.get(name);
	if (!m) {
		const src = mat(name) as THREE.MeshStandardMaterial;
		m = src instanceof THREE.MeshStandardMaterial ? new THREE.MeshStandardMaterial({map: src.map, color: src.color, roughness: src.roughness, metalness: src.metalness}) : src;
		PLAIN.set(name, m);
	}
	return m;
};
