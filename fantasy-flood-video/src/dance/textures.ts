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

// ---------------------------------------------------------------- ПК
// Мелкие детали корпуса по фото: рёбра радиаторов, сотовая решётка,
// RGB-подсветка оперативки, текстолит платы, оплётка кабелей.
export const pcTextures = () => {
	const wrap = (t: THREE.Texture, rx: number, ry: number) => {
		t.wrapS = THREE.RepeatWrapping;
		t.wrapT = THREE.RepeatWrapping;
		t.repeat.set(rx, ry);
		return t;
	};

	// рёбра: полоски вдоль, в обе стороны
	const fins = (vertical: boolean) => {
		const c = canvas(32, 32);
		const g = c.getContext('2d')!;
		g.fillStyle = '#0f1217';
		g.fillRect(0, 0, 32, 32);
		for (let i = 0; i < 32; i += 4) {
			const grad = vertical ? g.createLinearGradient(i, 0, i + 3, 0) : g.createLinearGradient(0, i, 0, i + 3);
			grad.addColorStop(0, '#5a6170');
			grad.addColorStop(0.5, '#2c313b');
			grad.addColorStop(1, '#171a20');
			g.fillStyle = grad;
			if (vertical) g.fillRect(i, 0, 3, 32);
			else g.fillRect(0, i, 32, 3);
		}
		return smoothTex(c);
	};

	// соты: светлая латунная сетка с тёмными шестигранными дырами
	const honey = (() => {
		const S = 128;
		const c = canvas(S, S);
		const g = c.getContext('2d')!;
		g.fillStyle = '#b9a473';
		g.fillRect(0, 0, S, S);
		const r = 7.2;
		const w = r * Math.sqrt(3);
		g.fillStyle = '#0c0d10';
		for (let row = -1; row < S / (r * 1.5) + 1; row++) {
			for (let col = -1; col < S / w + 1; col++) {
				const cx = col * w + (row % 2 ? w / 2 : 0);
				const cy = row * r * 1.5;
				g.beginPath();
				for (let k = 0; k < 6; k++) {
					const a = Math.PI / 6 + (k * Math.PI) / 3;
					const px = cx + Math.cos(a) * (r - 1.6);
					const py = cy + Math.sin(a) * (r - 1.6);
					if (k === 0) g.moveTo(px, py);
					else g.lineTo(px, py);
				}
				g.closePath();
				g.fill();
			}
		}
		return smoothTex(c);
	})();

	// радуга для RGB-планок
	const rgb = (() => {
		const c = canvas(8, 128);
		const g = c.getContext('2d')!;
		const grad = g.createLinearGradient(0, 0, 0, 128);
		['#ff3b6b', '#ff9a2e', '#ffe14a', '#4dff8a', '#3fd4ff', '#6a5bff', '#ff4fd8'].forEach((col, i, a) => grad.addColorStop(i / (a.length - 1), col));
		g.fillStyle = grad;
		g.fillRect(0, 0, 8, 128);
		return smoothTex(c);
	})();

	// текстолит платы: тёмный, с дорожками, мелкими элементами и надписями-штрихами
	const pcb = (() => {
		const S = 256;
		const c = canvas(S, S);
		const g = c.getContext('2d')!;
		g.fillStyle = '#121722';
		g.fillRect(0, 0, S, S);
		const rnd = mulberry32(4242);
		g.strokeStyle = 'rgba(70,95,130,0.35)';
		g.lineWidth = 1;
		for (let i = 0; i < 70; i++) {
			let x = rnd() * S;
			let y = rnd() * S;
			g.beginPath();
			g.moveTo(x, y);
			for (let k = 0; k < 3; k++) {
				if (rnd() < 0.5) x += (rnd() - 0.5) * 80;
				else y += (rnd() - 0.5) * 80;
				g.lineTo(x, y);
			}
			g.stroke();
		}
		for (let i = 0; i < 90; i++) {
			const w = 2 + Math.floor(rnd() * 6);
			const h = 2 + Math.floor(rnd() * 4);
			g.fillStyle = rnd() < 0.25 ? '#8f97a6' : rnd() < 0.5 ? '#2a3240' : '#1c222d';
			g.fillRect(Math.floor(rnd() * S), Math.floor(rnd() * S), w, h);
		}
		for (let i = 0; i < 40; i++) {
			g.fillStyle = '#b39a55';
			g.fillRect(Math.floor(rnd() * S), Math.floor(rnd() * S), 2, 2);
		}
		return smoothTex(c);
	})();

	// оплётка кабелей и трубок СВО: тёмная «косичка»
	const braid = (() => {
		const c = canvas(32, 32);
		const g = c.getContext('2d')!;
		g.fillStyle = '#0d0f13';
		g.fillRect(0, 0, 32, 32);
		g.lineWidth = 3;
		for (let i = -32; i < 64; i += 6) {
			g.strokeStyle = '#2b2f38';
			g.beginPath();
			g.moveTo(i, 0);
			g.lineTo(i + 32, 32);
			g.stroke();
			g.strokeStyle = '#1c1f26';
			g.beginPath();
			g.moveTo(i + 32, 0);
			g.lineTo(i, 32);
			g.stroke();
		}
		return c;
	})();

	return {
		finsV: (rx: number, ry: number) => wrap(fins(true), rx, ry),
		finsH: (rx: number, ry: number) => wrap(fins(false), rx, ry),
		honey: wrap(honey, 3, 3),
		rgb,
		pcb,
		braid: (rx: number, ry: number) => wrap(smoothTex(braid), rx, ry),
	};
};
