import * as THREE from 'three';
import {hash3} from '../lib/rng';
import {imageTexture} from '../lib/textures';

// Кровь на бойце: пиксельные пятна и потёки прямо в развёртке скина и брони
// (64×64), как будто их нарисовали в редакторе скинов. Уровень 0..1 растёт
// ступенями: на каждой ступени к старым пятнам добавляются новые, старые не
// двигаются. Потёки бегут вниз по граням; на броне кровь только поверх плит.

export const BLOOD_STAGES = 4;
const COUNT = [0, 5, 10, 17, 26];
export const bloodStage = (level: number) => Math.max(0, Math.min(BLOOD_STAGES, Math.round(level * BLOOD_STAGES)));

type PartName = 'head' | 'body' | 'armR' | 'armL' | 'legR' | 'legL';
type FaceName = 'front' | 'back' | 'right' | 'left';
type Spot = {p: PartName; f: FaceName; x: number; y: number; r: number; drip: number};
type Box = {u: number; v: number; w: number; h: number; d: number; ox: number; oy: number};

// u, v — угол развёртки базового слоя; ox, oy — сдвиг до внешнего слоя
const boxes = (slim: boolean): Record<PartName, Box> => {
	const aw = slim ? 3 : 4;
	return {
		head: {u: 0, v: 0, w: 8, h: 8, d: 8, ox: 32, oy: 0},
		body: {u: 16, v: 16, w: 8, h: 12, d: 4, ox: 0, oy: 16},
		armR: {u: 40, v: 16, w: aw, h: 12, d: 4, ox: 0, oy: 16},
		armL: {u: 32, v: 48, w: aw, h: 12, d: 4, ox: 16, oy: 0},
		legR: {u: 0, v: 16, w: 4, h: 12, d: 4, ox: 0, oy: 16},
		legL: {u: 16, v: 48, w: 4, h: 12, d: 4, ox: -16, oy: 0},
	};
};

const faceRect = (b: Box, f: FaceName) => {
	if (f === 'right') return {x: b.u, y: b.v + b.d, w: b.d, h: b.h};
	if (f === 'front') return {x: b.u + b.d, y: b.v + b.d, w: b.w, h: b.h};
	if (f === 'left') return {x: b.u + b.d + b.w, y: b.v + b.d, w: b.d, h: b.h};
	return {x: b.u + b.d + b.w + b.d, y: b.v + b.d, w: b.w, h: b.h};
};

// Главные раны — в этом порядке они появляются
const KEY: Spot[] = [
	{p: 'head', f: 'front', x: 0.72, y: 0.1, r: 1, drip: 4}, // рассечённый лоб, кровь по щеке
	{p: 'body', f: 'front', x: 0.3, y: 0.28, r: 2, drip: 4}, // грудь
	{p: 'armR', f: 'front', x: 0.5, y: 0.62, r: 1, drip: 3}, // предплечье
	{p: 'body', f: 'right', x: 0.5, y: 0.5, r: 1, drip: 3}, // бок
	{p: 'legL', f: 'front', x: 0.5, y: 0.3, r: 1, drip: 3}, // бедро
	{p: 'head', f: 'right', x: 0.55, y: 0.45, r: 1, drip: 3},
	{p: 'body', f: 'front', x: 0.78, y: 0.62, r: 1, drip: 3},
	{p: 'armL', f: 'front', x: 0.4, y: 0.4, r: 1, drip: 4},
	{p: 'body', f: 'back', x: 0.5, y: 0.35, r: 2, drip: 3},
	{p: 'head', f: 'front', x: 0.25, y: 0.72, r: 0, drip: 1},
];
const EXTRA: [PartName, FaceName, number][] = [
	['body', 'front', 3],
	['body', 'back', 2],
	['body', 'right', 1],
	['body', 'left', 1],
	['armR', 'front', 1.5],
	['armL', 'front', 1.5],
	['armR', 'right', 1],
	['armL', 'left', 1],
	['legR', 'front', 1],
	['legL', 'front', 1],
	['head', 'left', 0.6],
	['head', 'right', 0.6],
	['legR', 'right', 0.5],
	['legL', 'left', 0.5],
];

const idSeed = (id: string) => {
	let h = 7;
	for (let i = 0; i < id.length; i++) h = (Math.imul(h, 31) + id.charCodeAt(i)) | 0;
	return h;
};

const spots = (seed: number): Spot[] => {
	const out = [...KEY];
	const total = EXTRA.reduce((s, e) => s + e[2], 0);
	for (let i = 0; out.length < COUNT[BLOOD_STAGES]; i++) {
		let pick = hash3(i, 1, seed, 41) * total;
		let e = EXTRA[0];
		for (const x of EXTRA) {
			e = x;
			pick -= x[2];
			if (pick <= 0) break;
		}
		const k = hash3(i, 4, seed, 41);
		out.push({
			p: e[0],
			f: e[1],
			x: hash3(i, 2, seed, 41),
			y: 0.1 + 0.7 * hash3(i, 3, seed, 41),
			r: k < 0.3 || e[0] !== 'body' ? (k < 0.5 ? 0 : 1) : k < 0.85 ? 1 : 2,
			drip: Math.floor(hash3(i, 5, seed, 41) * 4),
		});
	}
	return out;
};

type Role = 'core' | 'mid' | 'dark' | 'hi' | 'drip' | 'end';
const PAL: Record<Role, [number, number, number]> = {
	core: [0x8e, 0x0e, 0x0e],
	mid: [0xa5, 0x18, 0x18],
	dark: [0x5e, 0x06, 0x06],
	hi: [0xc5, 0x3a, 0x2c],
	drip: [0x7c, 0x0a, 0x0a],
	end: [0x54, 0x05, 0x05],
};

const toCanvas = (src: CanvasImageSource) => {
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	g.drawImage(src, 0, 0, 64, 64);
	return {c, g, d: g.getImageData(0, 0, 64, 64)};
};

// Окровавленные копии скина и брони для ступени stage (1..BLOOD_STAGES)
export const bloodTextures = (skinImg: CanvasImageSource, armorImg: CanvasImageSource, slim: boolean, id: string, stage: number) => {
	const seed = idSeed(id);
	const B = boxes(slim);
	const skin = toCanvas(skinImg);
	const armor = toCanvas(armorImg);
	const set = (img: ImageData, x: number, y: number, role: Role, onlyOpaque: boolean) => {
		if (x < 0 || y < 0 || x >= 64 || y >= 64) return;
		const i = (y * 64 + x) * 4;
		if (onlyOpaque && img.data[i + 3] < 128) return;
		const [r, g, b] = PAL[role];
		img.data[i] = r;
		img.data[i + 1] = g;
		img.data[i + 2] = b;
		img.data[i + 3] = 255;
	};
	const list = spots(seed).slice(0, COUNT[Math.max(0, Math.min(BLOOD_STAGES, stage))]);
	list.forEach((s, si) => {
		const b = B[s.p];
		const R = faceRect(b, s.f);
		const inR = (x: number, y: number) => x >= R.x && x < R.x + R.w && y >= R.y && y < R.y + R.h;
		const put = (x: number, y: number, role: Role) => {
			if (!inR(x, y)) return;
			set(skin.d, x, y, role, false);
			set(skin.d, x + b.ox, y + b.oy, role, true);
			set(armor.d, x, y, role, true);
		};
		const cx = R.x + Math.min(R.w - 1, Math.floor(s.x * R.w));
		const cy = R.y + Math.min(R.h - 1, Math.floor(s.y * R.h));
		for (let dy = -s.r; dy <= s.r; dy++) {
			for (let dx = -s.r; dx <= s.r; dx++) {
				const dist = Math.abs(dx) + Math.abs(dy);
				const n = hash3(cx + dx, cy + dy, si, seed);
				const keep = dist === 0 || (dist <= s.r ? n > 0.2 : n > 0.62);
				if (keep) put(cx + dx, cy + dy, dist === 0 ? 'core' : n > 0.85 ? 'dark' : 'mid');
			}
		}
		if (s.r > 0 && hash3(cx, cy, si, seed + 1) > 0.45) put(cx - 1, cy - 1, 'hi');
		// потёк вниз, иногда со сдвигом на пиксель вбок
		let x = cx;
		for (let k = 1; k <= s.drip; k++) {
			if (hash3(k, si, seed, 3) < 0.15) x += hash3(k, si, seed, 4) < 0.5 ? -1 : 1;
			if (!inR(x, cy + s.r + k)) break;
			put(x, cy + s.r + k, k === s.drip ? 'end' : 'drip');
		}
	});
	const done = (p: ReturnType<typeof toCanvas>) => {
		p.g.putImageData(p.d, 0, 0);
		return p.c as unknown as HTMLImageElement;
	};
	const armorTex = new THREE.CanvasTexture(done(armor));
	armorTex.colorSpace = THREE.SRGBColorSpace;
	armorTex.magFilter = THREE.NearestFilter;
	armorTex.minFilter = THREE.NearestFilter;
	armorTex.generateMipmaps = false;
	const skinTex = imageTexture(done(skin), true);
	skinTex.needsUpdate = true;
	return {skin: skinTex, armor: armorTex};
};

// Уровень крови у актёра в момент t: ступенчатая лесенка {t, level}
export const bloodLevel = (keys: {t: number; level: number}[] | undefined, t: number) => {
	let l = 0;
	for (const k of keys ?? []) if (t >= k.t) l = k.level;
	return l;
};
