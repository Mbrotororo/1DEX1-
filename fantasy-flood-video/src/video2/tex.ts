import * as THREE from 'three';
import {hash3} from '../lib/rng';

// Текстуры студии нарисованы кодом, по пикселям (16 пикселей на блок, как в Minecraft).
// Каждый пиксель увеличен в UP раз: вблизи края пикселей остаются чёткими, а вдали
// текстура не рябит (мип-уровни).

export type RGB = [number, number, number];
const UP = 8;

export const mix = (a: RGB, b: RGB, k: number): RGB => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
export const mul = (a: RGB, k: number): RGB => [a[0] * k, a[1] * k, a[2] * k];
const clamp8 = (v: number) => Math.max(0, Math.min(255, Math.round(v)));

type Painter = (x: number, y: number) => RGB | [number, number, number, number];

const canvasOf = (w: number, h: number, paint: Painter, up = UP) => {
	const c = document.createElement('canvas');
	c.width = w * up;
	c.height = h * up;
	const g = c.getContext('2d')!;
	for (let y = 0; y < h; y++)
		for (let x = 0; x < w; x++) {
			const p = paint(x, y);
			g.fillStyle = `rgba(${clamp8(p[0])},${clamp8(p[1])},${clamp8(p[2])},${(p[3] ?? 255) / 255})`;
			g.fillRect(x * up, y * up, up, up);
		}
	return c;
};

const finish = (tex: THREE.Texture, srgb: boolean) => {
	tex.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.LinearMipmapLinearFilter;
	tex.generateMipmaps = true;
	tex.anisotropy = 4;
	tex.wrapS = THREE.RepeatWrapping;
	tex.wrapT = THREE.RepeatWrapping;
	tex.needsUpdate = true;
	return tex;
};

// цвет (sRGB) и, если нужно, карта шероховатости из того же рисунка
export const pixelTex = (w: number, h: number, paint: Painter) => finish(new THREE.CanvasTexture(canvasOf(w, h, paint)), true);
export const dataTex = (w: number, h: number, paint: (x: number, y: number) => number) =>
	finish(
		new THREE.CanvasTexture(
			canvasOf(w, h, (x, y) => {
				const v = paint(x, y) * 255;
				return [v, v, v];
			}),
		),
		false,
	);

export const imageTex = (img: CanvasImageSource, pixelated: boolean) => {
	const t = new THREE.CanvasTexture(img as HTMLCanvasElement);
	t.colorSpace = THREE.SRGBColorSpace;
	t.magFilter = pixelated ? THREE.NearestFilter : THREE.LinearFilter;
	t.minFilter = THREE.LinearMipmapLinearFilter;
	t.generateMipmaps = true;
	t.anisotropy = 4;
	t.needsUpdate = true;
	return t;
};

// картинка, сжатая до n×n пикселей и снова увеличенная: пиксельная, как карта в рамке
export const pixelated = (img: CanvasImageSource, n: number, bg: string | null = null) => {
	const small = document.createElement('canvas');
	small.width = n;
	small.height = n;
	const g = small.getContext('2d')!;
	g.imageSmoothingEnabled = true;
	g.imageSmoothingQuality = 'high';
	if (bg) {
		g.fillStyle = bg;
		g.fillRect(0, 0, n, n);
	}
	g.drawImage(img, 0, 0, n, n);
	const big = document.createElement('canvas');
	big.width = n * UP;
	big.height = n * UP;
	const b = big.getContext('2d')!;
	b.imageSmoothingEnabled = false;
	b.drawImage(small, 0, 0, n * UP, n * UP);
	return big;
};

const n2 = (x: number, y: number, seed: number) => hash3(x, y, 7, seed);

// ------------------------------------------------------------------ рисунки
// тёмные «глубинные» кирпичи: 16×16, кирпич 8×4, ряды со сдвигом
export const brickPaint =
	(base: RGB, seed = 1): Painter =>
	(x, y) => {
		const row = Math.floor(y / 4);
		const xs = (x + (row % 2) * 4) % 8;
		const mortar = y % 4 === 3 || xs === 7;
		const brick = Math.floor((x + (row % 2) * 4) / 8) % 2;
		const tone = 0.86 + 0.22 * n2(brick, row, seed) + 0.1 * (n2(x, y, seed) - 0.5);
		const edge = y % 4 === 0 ? 1.1 : y % 4 === 2 ? 0.92 : 1;
		return mortar ? mul(base, 0.5) : mul(base, tone * edge);
	};

// доски: вдоль X, 4 пикселя на доску, стыки вразбежку
export const plankPaint =
	(base: RGB, seed = 2): Painter =>
	(x, y) => {
		const row = Math.floor(y / 4);
		const joint = (x + row * 5) % 16 === 0;
		const gap = y % 4 === 3;
		const grain = 0.92 + 0.14 * n2(Math.floor(x / 3) + row * 7, row, seed) + 0.08 * (n2(x, y, seed) - 0.5);
		return gap || joint ? mul(base, 0.62) : mul(base, grain);
	};

// вертикальные рейки: рейка 3 пикселя, щель 1
export const slatPaint =
	(base: RGB, seed = 3): Painter =>
	(x, y) => {
		const k = x % 4;
		const tone = 0.95 + 0.1 * (n2(Math.floor(x / 4), Math.floor(y / 5), seed) - 0.5);
		return k === 3 ? mul(base, 0.25) : mul(base, tone * (k === 0 ? 1.12 : k === 2 ? 0.88 : 1));
	};

// гладкий материал с еле заметным пиксельным шумом (бетон, металл, пластик)
export const noisePaint =
	(base: RGB, amount = 0.08, seed = 4): Painter =>
	(x, y) =>
		mul(base, 1 + amount * (n2(x, y, seed) - 0.5) * 2);

// акустический поролон: пирамидки 4×4
export const foamPaint =
	(base: RGB, seed = 5): Painter =>
	(x, y) => {
		const cx = (x % 4) - 1.5;
		const cy = (y % 4) - 1.5;
		const d = Math.max(Math.abs(cx), Math.abs(cy));
		const side = Math.abs(cx) > Math.abs(cy) ? (cx < 0 ? 1.12 : 0.8) : cy < 0 ? 1.25 : 0.7;
		return mul(base, (d < 1 ? 1.3 : side) * (0.96 + 0.08 * n2(x, y, seed)));
	};

// шерсть/ткань: мелкий узор
export const woolPaint =
	(base: RGB, seed = 6): Painter =>
	(x, y) =>
		mul(base, 0.9 + 0.2 * n2(x, y, seed) + ((x + y) % 2 ? 0.03 : -0.03));

// пробка/войлок доски
export const feltPaint =
	(base: RGB, seed = 8): Painter =>
	(x, y) =>
		mul(base, 0.88 + 0.24 * n2(x, y, seed));

// бумага: белый лист с лёгким тоном и тенью по краю
export const paperPaint =
	(seed = 9): Painter =>
	(x, y) => {
		const edge = x === 0 || y === 0 || x === 15 || y === 15 ? 0.9 : 1;
		const v = (236 + 12 * n2(x, y, seed)) * edge;
		return [v, v * 0.985, v * 0.95];
	};

// ------------------------------------------------------------------ пиксель-арт предметов (свой, не из игры)
// Палитра: символ -> цвет; '.' — пусто
export type Art = {w: number; h: number; px: Uint8ClampedArray};
export const artOf = (rows: string[], pal: Record<string, string>): Art => {
	const h = rows.length;
	const w = rows[0].length;
	const px = new Uint8ClampedArray(w * h * 4);
	rows.forEach((row, y) =>
		[...row].forEach((ch, x) => {
			const hex = pal[ch];
			if (ch === '.' || !hex) return;
			const v = parseInt(hex.slice(1), 16);
			const i = (y * w + x) * 4;
			px[i] = (v >> 16) & 255;
			px[i + 1] = (v >> 8) & 255;
			px[i + 2] = v & 255;
			px[i + 3] = 255;
		}),
	);
	return {w, h, px};
};
