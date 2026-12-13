import * as THREE from 'three';

// Объёмный скин. Второй слой скина (волосы, чёлка, манжеты, полоски) не натягивается
// плоской плёнкой, а «выдавливается»: каждый непрозрачный пиксель слоя становится
// плиткой толщиной t над поверхностью тела. Плитки отбрасывают тени на лицо, у чёлки
// виден торец — как в анимациях на Blender / Mine-imator.

export type SkinPixels = {data: Uint8ClampedArray; w: number; h: number};

export const skinPixels = (img: CanvasImageSource): SkinPixels => {
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d', {willReadFrequently: true})!;
	g.drawImage(img, 0, 0, 64, 64);
	return {data: g.getImageData(0, 0, 64, 64).data, w: 64, h: 64};
};

type V3 = [number, number, number];
// Грань коробки: откуда на ней начинается картинка (левый верх), куда идут U и V, нормаль,
// размер в пикселях и положение прямоугольника на развёртке. Совпадает с limbBox (body.ts).
type Face = {tl: V3; u: V3; v: V3; n: V3; nu: number; nv: number; ox: number; oy: number; flip?: boolean};

const faces = (w: number, h: number, d: number, u: number, v: number): Face[] => [
	{tl: [-1, 1, 1], u: [1, 0, 0], v: [0, -1, 0], n: [0, 0, 1], nu: w, nv: h, ox: u + d, oy: v + d}, // перед
	{tl: [1, 1, -1], u: [-1, 0, 0], v: [0, -1, 0], n: [0, 0, -1], nu: w, nv: h, ox: u + d + w + d, oy: v + d}, // спина
	{tl: [1, 1, 1], u: [0, 0, -1], v: [0, -1, 0], n: [1, 0, 0], nu: d, nv: h, ox: u + d + w, oy: v + d}, // +x
	{tl: [-1, 1, -1], u: [0, 0, 1], v: [0, -1, 0], n: [-1, 0, 0], nu: d, nv: h, ox: u, oy: v + d}, // -x
	{tl: [-1, 1, -1], u: [1, 0, 0], v: [0, 0, 1], n: [0, 1, 0], nu: w, nv: d, ox: u + d, oy: v}, // верх
	{tl: [-1, -1, -1], u: [1, 0, 0], v: [0, 0, 1], n: [0, -1, 0], nu: w, nv: d, ox: u + d + w, oy: v, flip: true}, // низ (картинка зеркальна — обход вершин обратный)
];

// w, h, d — размеры части тела в пикселях; (u, v) — угол развёртки второго слоя;
// t — толщина слоя; dy — сдвиг части по высоте (как в Fighter: голова +4, руки -4, ноги -6)
export const shellGeo = (px: SkinPixels, w: number, h: number, d: number, u: number, v: number, t: number, dy: number): THREE.BufferGeometry | null => {
	const pos: number[] = [];
	const nor: number[] = [];
	const col: number[] = [];
	const half: V3 = [w / 2, h / 2, d / 2];
	const c = new THREE.Color();
	const opaque = (f: Face, i: number, j: number) => i >= 0 && j >= 0 && i < f.nu && j < f.nv && px.data[((f.oy + j) * px.w + f.ox + i) * 4 + 3] > 127;
	let flip = false;
	const quad = (a: V3, b: V3, cc: V3, e: V3, n: V3) => {
		for (const p of flip ? [a, cc, b, a, e, cc] : [a, b, cc, a, cc, e]) {
			pos.push(p[0], p[1] + dy, p[2]);
			nor.push(n[0], n[1], n[2]);
			col.push(c.r, c.g, c.b);
		}
	};
	for (const f of faces(w, h, d, u, v)) {
		flip = f.flip === true;
		// размеры раздутой грани вдоль U и V
		const lenU = Math.abs(f.u[0]) * (w + 2 * t) + Math.abs(f.u[1]) * (h + 2 * t) + Math.abs(f.u[2]) * (d + 2 * t);
		const lenV = Math.abs(f.v[0]) * (w + 2 * t) + Math.abs(f.v[1]) * (h + 2 * t) + Math.abs(f.v[2]) * (d + 2 * t);
		const su = lenU / f.nu;
		const sv = lenV / f.nv;
		const tl: V3 = [f.tl[0] * (half[0] + t), f.tl[1] * (half[1] + t), f.tl[2] * (half[2] + t)];
		const at = (i: number, j: number, depth: number): V3 => [
			tl[0] + f.u[0] * i * su + f.v[0] * j * sv - f.n[0] * depth,
			tl[1] + f.u[1] * i * su + f.v[1] * j * sv - f.n[1] * depth,
			tl[2] + f.u[2] * i * su + f.v[2] * j * sv - f.n[2] * depth,
		];
		const neg = (x: V3): V3 => [-x[0], -x[1], -x[2]];
		for (let j = 0; j < f.nv; j++)
			for (let i = 0; i < f.nu; i++) {
				if (!opaque(f, i, j)) continue;
				const k = ((f.oy + j) * px.w + f.ox + i) * 4;
				c.setRGB(px.data[k] / 255, px.data[k + 1] / 255, px.data[k + 2] / 255, THREE.SRGBColorSpace);
				// порядок вершин — против часовой, если смотреть снаружи
				quad(at(i, j + 1, 0), at(i + 1, j + 1, 0), at(i + 1, j, 0), at(i, j, 0), f.n);
				// торцы там, где сосед пуст
				if (!opaque(f, i - 1, j)) quad(at(i, j, 0), at(i, j, t), at(i, j + 1, t), at(i, j + 1, 0), neg(f.u));
				if (!opaque(f, i + 1, j)) quad(at(i + 1, j + 1, 0), at(i + 1, j + 1, t), at(i + 1, j, t), at(i + 1, j, 0), f.u);
				if (!opaque(f, i, j - 1)) quad(at(i + 1, j, 0), at(i + 1, j, t), at(i, j, t), at(i, j, 0), neg(f.v));
				if (!opaque(f, i, j + 1)) quad(at(i, j + 1, 0), at(i, j + 1, t), at(i + 1, j + 1, t), at(i + 1, j + 1, 0), f.v);
			}
	}
	if (pos.length === 0) return null;
	const geo = new THREE.BufferGeometry();
	geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
	geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
	geo.computeBoundingSphere();
	return geo;
};

// Пиксель-арт предмета -> объёмная плитка (каждый пиксель — кубик), центр в начале координат.
// size — ширина предмета в мире, thick — толщина в пикселях.
export const spriteGeo = (art: {w: number; h: number; px: Uint8ClampedArray}, size: number, thick = 1.6) => {
	const pos: number[] = [];
	const nor: number[] = [];
	const col: number[] = [];
	const s = size / art.w;
	const c = new THREE.Color();
	const on = (x: number, y: number) => x >= 0 && y >= 0 && x < art.w && y < art.h && art.px[(y * art.w + x) * 4 + 3] > 127;
	const quad = (a: V3, b: V3, cc: V3, e: V3, n: V3) => {
		for (const p of [a, b, cc, a, cc, e]) {
			pos.push(p[0] * s, p[1] * s, p[2] * s);
			nor.push(n[0], n[1], n[2]);
			col.push(c.r, c.g, c.b);
		}
	};
	const z = thick / 2;
	for (let y = 0; y < art.h; y++)
		for (let x = 0; x < art.w; x++) {
			if (!on(x, y)) continue;
			const k = (y * art.w + x) * 4;
			c.setRGB(art.px[k] / 255, art.px[k + 1] / 255, art.px[k + 2] / 255, THREE.SRGBColorSpace);
			const x0 = x - art.w / 2;
			const x1 = x0 + 1;
			const y1 = art.h / 2 - y;
			const y0 = y1 - 1;
			quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [0, 0, 1]);
			quad([x1, y0, -z], [x0, y0, -z], [x0, y1, -z], [x1, y1, -z], [0, 0, -1]);
			if (!on(x - 1, y)) quad([x0, y0, -z], [x0, y0, z], [x0, y1, z], [x0, y1, -z], [-1, 0, 0]);
			if (!on(x + 1, y)) quad([x1, y0, z], [x1, y0, -z], [x1, y1, -z], [x1, y1, z], [1, 0, 0]);
			if (!on(x, y - 1)) quad([x0, y1, z], [x1, y1, z], [x1, y1, -z], [x0, y1, -z], [0, 1, 0]);
			if (!on(x, y + 1)) quad([x0, y0, -z], [x1, y0, -z], [x1, y0, z], [x0, y0, z], [0, -1, 0]);
		}
	const geo = new THREE.BufferGeometry();
	geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
	geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
	geo.computeBoundingSphere();
	return geo;
};
