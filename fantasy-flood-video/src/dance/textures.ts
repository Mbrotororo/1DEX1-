import * as THREE from 'three';
import {layoutText} from '../lib/font';
import {mulberry32} from '../lib/rng';
import type {Title} from './config';

// Все текстуры рисуются кодом на canvas: пиксельные — без сглаживания.

const canvas = (w: number, h: number) => {
	const c = document.createElement('canvas');
	c.width = w;
	c.height = h;
	return c;
};

const pixelTex = (c: HTMLCanvasElement) => {
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = THREE.SRGBColorSpace;
	t.magFilter = THREE.NearestFilter;
	t.minFilter = THREE.NearestFilter;
	t.generateMipmaps = false;
	return t;
};

const smoothTex = (c: HTMLCanvasElement) => {
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = THREE.SRGBColorSpace;
	t.anisotropy = 4;
	return t;
};

const hex = (c: string) => new THREE.Color(c);
const mixHex = (a: string, b: string, k: number) => '#' + hex(a).lerp(hex(b), k).getHexString();

// Мягкое круглое пятно (свечение, снежинки, тени)
export const radialTexture = (inner = 'rgba(255,255,255,1)', outer = 'rgba(255,255,255,0)', size = 128, mid = 0.35) => {
	const c = canvas(size, size);
	const g = c.getContext('2d')!;
	const grad = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
	grad.addColorStop(0, inner);
	grad.addColorStop(mid, inner.replace(/[\d.]+\)$/, '0.55)'));
	grad.addColorStop(1, outer);
	g.fillStyle = grad;
	g.fillRect(0, 0, size, size);
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = THREE.SRGBColorSpace;
	return t;
};

// Пол: тёмные плиты «глубинного сланца» со снегом и светящимися голубыми пикселями
// (как пол на картинке со сферами). 16 пикселей на блок, 8x8 блоков.
export const floorTextures = () => {
	const N = 8;
	const S = 16;
	const c = canvas(N * S, N * S);
	const e = canvas(N * S, N * S);
	const g = c.getContext('2d')!;
	const ge = e.getContext('2d')!;
	ge.fillStyle = '#000';
	ge.fillRect(0, 0, N * S, N * S);
	const rnd = mulberry32(901);
	const stones = ['#1a2838', '#16222f', '#1e2f42', '#132030', '#22364b'];
	for (let by = 0; by < N; by++) {
		for (let bx = 0; bx < N; bx++) {
			const snowy = rnd() < 0.1;
			for (let y = 0; y < S; y++) {
				for (let x = 0; x < S; x++) {
					let col = stones[Math.floor(rnd() * stones.length)];
					// шов между плитами
					if (x === 0 || y === 0) col = '#0d151f';
					if (snowy) {
						const cx = x - 8;
						const cy = y - 8;
						if (cx * cx * 0.6 + cy * cy * 1.4 < 14 + rnd() * 22) col = rnd() < 0.5 ? '#d8e7f2' : '#eef6fb';
					}
					g.fillStyle = col;
					g.fillRect(bx * S + x, by * S + y, 1, 1);
					// голубые искры
					if (!snowy && x > 0 && y > 0 && rnd() < 0.018) {
						const glow = rnd() < 0.5 ? '#38c8ff' : '#7fe6ff';
						g.fillStyle = glow;
						g.fillRect(bx * S + x, by * S + y, 1, 1);
						ge.fillStyle = glow;
						ge.fillRect(bx * S + x, by * S + y, 1, 1);
					}
				}
			}
		}
	}
	const map = pixelTex(c);
	const emissive = pixelTex(e);
	for (const t of [map, emissive]) {
		t.wrapS = THREE.RepeatWrapping;
		t.wrapT = THREE.RepeatWrapping;
	}
	return {map, emissive};
};

// Хвоя, снег, кора, подарки — простые пиксельные текстуры 16x16
const noiseTex = (colors: string[], seed: number, size = 16) => {
	const c = canvas(size, size);
	const g = c.getContext('2d')!;
	const rnd = mulberry32(seed);
	for (let y = 0; y < size; y++) {
		for (let x = 0; x < size; x++) {
			g.fillStyle = colors[Math.floor(rnd() * colors.length)];
			g.fillRect(x, y, 1, 1);
		}
	}
	return pixelTex(c);
};

export const blockTextures = () => ({
	leaves: noiseTex(['#1d5c34', '#17502c', '#236b3d', '#2c7a46', '#134525'], 11),
	snow: noiseTex(['#eef6fb', '#e3eef6', '#f7fbfd', '#d6e5ef'], 12),
	snowLeaves: (() => {
		const c = canvas(16, 16);
		const g = c.getContext('2d')!;
		const rnd = mulberry32(13);
		for (let y = 0; y < 16; y++) {
			for (let x = 0; x < 16; x++) {
				const snow = y < 5 + Math.floor(rnd() * 3);
				g.fillStyle = snow
					? ['#eef6fb', '#e3eef6', '#f7fbfd'][Math.floor(rnd() * 3)]
					: ['#1d5c34', '#17502c', '#236b3d', '#2c7a46'][Math.floor(rnd() * 4)];
				g.fillRect(x, y, 1, 1);
			}
		}
		return pixelTex(c);
	})(),
	bark: noiseTex(['#4a3020', '#3b2618', '#5a3a26', '#33200f'], 14),
	stone: noiseTex(['#2a3a4c', '#223142', '#324559', '#1b2836'], 15),
});

// ---------------------------------------------------------------- сферы
// Пять сфер с картинки (I–V): кубы-головы с внешним «объёмным» слоем.
const SPHERE_STYLES: {base: string[]; vein: string[]; veinShape: 'none' | 'diag' | 'cross' | 'blob'}[] = [
	{base: ['#e9e9ec', '#d4d4d8', '#c4c4c8', '#f4f4f6', '#b8b8bd'], vein: [], veinShape: 'none'},
	{base: ['#6d6d72', '#59595e', '#828287', '#4a4a4f', '#93939a'], vein: ['#e21bd0', '#ff3bea', '#b40fa6'], veinShape: 'diag'},
	{base: ['#6d6d72', '#59595e', '#828287', '#4a4a4f', '#93939a'], vein: ['#f4f4f4', '#ffffff', '#dcdcdc'], veinShape: 'diag'},
	{base: ['#6d6d72', '#59595e', '#828287', '#4a4a4f', '#93939a'], vein: ['#e0441a', '#ff5a22', '#b8320f'], veinShape: 'blob'},
	{base: ['#f4b6cc', '#ffd0e0', '#e89ab6', '#fbe4ec', '#ffffff'], vein: ['#13607a', '#0e4f66', '#1a7896'], veinShape: 'cross'},
];

export const SPHERE_COUNT = SPHERE_STYLES.length;

export const sphereTextures = () =>
	SPHERE_STYLES.map((style, i) => {
		const S = 16;
		const make = (outer: boolean) => {
			const c = canvas(S, S);
			const g = c.getContext('2d')!;
			const rnd = mulberry32(300 + i * 7 + (outer ? 1 : 0));
			for (let y = 0; y < S; y++) {
				for (let x = 0; x < S; x++) {
					let vein = false;
					if (style.veinShape === 'diag') {
						const d = Math.abs(((x + y * 0.8 + Math.sin(y * 0.9) * 2) % 9) - 4.5);
						vein = d < 1.3;
					} else if (style.veinShape === 'cross') {
						vein = Math.abs(x - 7.5) < 1.6 || Math.abs(y - 7.5) < 1.6;
					} else if (style.veinShape === 'blob') {
						vein = Math.sin(x * 0.7 + 1) * Math.cos(y * 0.6) + Math.sin((x + y) * 0.45) > 0.85;
					}
					const palette = vein ? style.vein : style.base;
					if (outer) {
						// внешний слой — только часть пикселей, остальное прозрачно
						if (rnd() < 0.55 && !vein) continue;
					}
					g.fillStyle = palette[Math.floor(rnd() * palette.length)];
					g.fillRect(x, y, 1, 1);
				}
			}
			return pixelTex(c);
		};
		return {inner: make(false), outer: make(true), glow: style.vein[0] ?? '#ffffff'};
	});

// ---------------------------------------------------------------- титулы
// Стеклянная табличка как на картинке титулов: тёмное полупрозрачное стекло,
// светлая кромка, пиксельная надпись с градиентом слева направо.
export const titleTexture = (title: Title) => {
	const W = 640;
	const H = 200;
	const c = canvas(W, H);
	const g = c.getContext('2d')!;
	const r = 46;
	const rr = (x: number, y: number, w: number, h: number, rad: number) => {
		g.beginPath();
		g.moveTo(x + rad, y);
		g.arcTo(x + w, y, x + w, y + h, rad);
		g.arcTo(x + w, y + h, x, y + h, rad);
		g.arcTo(x, y + h, x, y, rad);
		g.arcTo(x, y, x + w, y, rad);
		g.closePath();
	};
	rr(6, 6, W - 12, H - 12, r);
	const fill = g.createLinearGradient(0, 0, 0, H);
	fill.addColorStop(0, 'rgba(58,70,92,0.78)');
	fill.addColorStop(1, 'rgba(22,28,42,0.82)');
	g.fillStyle = fill;
	g.fill();
	g.lineWidth = 4;
	g.strokeStyle = 'rgba(255,255,255,0.28)';
	g.stroke();
	// блик сверху
	rr(16, 12, W - 32, 26, 14);
	g.fillStyle = 'rgba(255,255,255,0.07)';
	g.fill();

	const layout = layoutText(title.name);
	const ps = Math.min((W * 0.8) / layout.width, (H * 0.48) / 7);
	const tw = layout.width * ps;
	const x0 = (W - tw) / 2;
	const y0 = (H - 7 * ps) / 2 + ps * 0.1;
	const colorAt = (u: number) => {
		const n = title.colors.length - 1;
		const k = Math.min(n - 1e-6, Math.max(0, u * n));
		const i = Math.floor(k);
		return mixHex(title.colors[i], title.colors[i + 1], k - i);
	};
	// тень
	g.fillStyle = 'rgba(0,0,0,0.45)';
	for (const p of layout.pixels) {
		g.fillRect(x0 + p.x * ps + ps * 0.3, y0 + (6 - p.y) * ps + ps * 0.35, Math.ceil(ps), Math.ceil(ps));
	}
	for (const p of layout.pixels) {
		g.fillStyle = colorAt((p.x + 0.5) / layout.width);
		g.fillRect(x0 + p.x * ps, y0 + (6 - p.y) * ps, Math.ceil(ps), Math.ceil(ps));
	}
	return {texture: smoothTex(c), aspect: W / H};
};

// Небо: градиент + звёзды (рисуется в шейдере, тут — только звёзды)
export const starsTexture = () => {
	const S = 1024;
	const c = canvas(S, S / 2);
	const g = c.getContext('2d')!;
	g.fillStyle = '#000';
	g.fillRect(0, 0, S, S / 2);
	const rnd = mulberry32(77);
	for (let i = 0; i < 900; i++) {
		const x = rnd() * S;
		const y = rnd() * S * 0.42;
		const b = rnd();
		const s = b > 0.97 ? 2 : 1;
		g.fillStyle = `rgba(255,255,255,${0.25 + b * 0.75})`;
		g.fillRect(x, y, s, s);
	}
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = THREE.SRGBColorSpace;
	return t;
};
