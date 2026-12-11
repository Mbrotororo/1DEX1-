import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {limbBox} from './body';

// Оружие и предметы.
//  - Ванильные предметы Minecraft (булава, незеритовые меч и топор, лук, стрела,
//    тотем) — 1 в 1 по текстурам игры (public/war/mc, npm run war:textures):
//    спрайт 16×16 с толщиной в пиксель, развёрнутый диагональю вверх, как
//    предмет в руке в игре.
//  - Трезубец и щит — 3D-модели игры с их родными текстурами.
//  - Легендарное оружие — из тир-листа 1DEX1 (public/war/weapons/*.png).

export type ItemArt = {w: number; h: number; px: Uint8ClampedArray}; // RGBA сверху вниз

// ----------------------------------------------------------- из картинки
export const artFromImage = (img: HTMLImageElement): ItemArt => {
	const c = document.createElement('canvas');
	c.width = img.width;
	c.height = img.height;
	const g = c.getContext('2d', {willReadFrequently: true})!;
	g.drawImage(img, 0, 0);
	return {w: img.width, h: img.height, px: g.getImageData(0, 0, img.width, img.height).data};
};

// ----------------------------------------------------------- модель
// Затенение граней как у блоков Minecraft
const SHADE = {px: 0.72, nx: 0.72, py: 1, ny: 0.6, pz: 0.92, nz: 0.8};

// geo — модель с осью Y вдоль клинка и хватом в начале координат;
// map — текстура (у трезубца и щита), иначе цвета в вершинах.
export type ItemModel = {geo: THREE.BufferGeometry; tip: number; mid: number; len: number; map?: THREE.Texture};

// Сетка из вокселей: видимые грани каждого кубика с затенением «как блоки».
// Кубик (x, y, z) занимает [x-0.5, x+0.5] × [y-0.5, y+0.5] × [z-0.5, z+0.5].
type VoxGet = (x: number, y: number, z: number) => THREE.Color | null;
const meshVoxels = (keys: [number, number, number][], get: VoxGet, sx = 1, sy = 1, sz = 1) => {
	const pos: number[] = [];
	const col: number[] = [];
	const quad = (pts: number[][], c: THREE.Color, shade: number) => {
		for (const i of [0, 1, 2, 0, 2, 3]) {
			pos.push(pts[i][0] * sx, pts[i][1] * sy, pts[i][2] * sz);
			col.push(c.r * shade, c.g * shade, c.b * shade);
		}
	};
	for (const [x, y, z] of keys) {
		const c = get(x, y, z)!;
		const X0 = x - 0.5;
		const X1 = x + 0.5;
		const Y0 = y - 0.5;
		const Y1 = y + 0.5;
		const Z0 = z - 0.5;
		const Z1 = z + 0.5;
		if (!get(x, y, z + 1))
			quad(
				[
					[X0, Y0, Z1],
					[X1, Y0, Z1],
					[X1, Y1, Z1],
					[X0, Y1, Z1],
				],
				c,
				SHADE.pz,
			);
		if (!get(x, y, z - 1))
			quad(
				[
					[X1, Y0, Z0],
					[X0, Y0, Z0],
					[X0, Y1, Z0],
					[X1, Y1, Z0],
				],
				c,
				SHADE.nz,
			);
		if (!get(x + 1, y, z))
			quad(
				[
					[X1, Y0, Z1],
					[X1, Y0, Z0],
					[X1, Y1, Z0],
					[X1, Y1, Z1],
				],
				c,
				SHADE.px,
			);
		if (!get(x - 1, y, z))
			quad(
				[
					[X0, Y0, Z0],
					[X0, Y0, Z1],
					[X0, Y1, Z1],
					[X0, Y1, Z0],
				],
				c,
				SHADE.nx,
			);
		if (!get(x, y + 1, z))
			quad(
				[
					[X0, Y1, Z1],
					[X1, Y1, Z1],
					[X1, Y1, Z0],
					[X0, Y1, Z0],
				],
				c,
				SHADE.py,
			);
		if (!get(x, y - 1, z))
			quad(
				[
					[X0, Y0, Z0],
					[X1, Y0, Z0],
					[X1, Y0, Z1],
					[X0, Y0, Z1],
				],
				c,
				SHADE.ny,
			);
	}
	const geo = new THREE.BufferGeometry();
	geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
	geo.computeVertexNormals();
	geo.computeBoundingSphere();
	return geo;
};

// Плоский предмет из картинки (как предметы в руке Minecraft), толщиной в пиксель.
// length — длина предмета в пикселях скина; grip — доля высоты от низа, где хват.
// thick — объёмная «голова»: широкие ряды картинки (боёк молота, лезвие топора)
// получают толщину до thick пикселей, рукоять остаётся тонкой.
export const buildItem = (art: ItemArt, length: number, grip: number, thick = 1): ItemModel => {
	const {w, h, px} = art;
	const s = length / h;
	const opaque = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < h && px[(y * w + x) * 4 + 3] > 127;
	// точка хвата: строка на высоте grip, середина её пикселей
	const gy = Math.min(h - 1, Math.max(0, Math.round(h - 1 - grip * (h - 1))));
	let sum = 0;
	let n = 0;
	for (let yy = gy - 1; yy <= gy + 1; yy++)
		for (let x = 0; x < w; x++)
			if (opaque(x, yy)) {
				sum += x + 0.5;
				n++;
			}
	const gx = Math.round(n ? sum / n - 0.5 : w / 2);
	// толщина каждого ряда (в вокселях, нечётная, симметрично вокруг z = 0)
	const rowW = Array.from({length: h}, (_, y) => {
		let c = 0;
		for (let x = 0; x < w; x++) if (opaque(x, y)) c++;
		return c;
	});
	const handleW = Math.max(1, Math.min(...rowW.filter((c) => c > 0)));
	const half = (y: number) => {
		if (thick <= 1) return 0;
		const k = (rowW[y] - handleW) / Math.max(1, Math.max(...rowW) - handleW);
		return Math.round(Math.max(0, Math.min(1, k * 1.6)) * ((thick - 1) / 2));
	};
	const colors = new Map<string, THREE.Color>();
	const keys: [number, number, number][] = [];
	for (let y = 0; y < h; y++)
		for (let x = 0; x < w; x++) {
			if (!opaque(x, y)) continue;
			const i = (y * w + x) * 4;
			const hz = half(y);
			for (let z = -hz; z <= hz; z++) {
				const c = new THREE.Color().setRGB(px[i] / 255, px[i + 1] / 255, px[i + 2] / 255, THREE.SRGBColorSpace);
				// края объёмной головы чуть темнее — читается толщина
				if (Math.abs(z) === hz && hz > 0) c.multiplyScalar(0.88);
				const vx = x - gx;
				// ряд хвата — ноль, клинок вверх (+y), рукоять с навершием вниз
				const vy = gy - y;
				colors.set(`${vx},${vy},${z}`, c);
				keys.push([vx, vy, z]);
			}
		}
	const get: VoxGet = (x, y, z) => colors.get(`${x},${y},${z}`) ?? null;
	const geo = meshVoxels(keys, get, s, s, s * (thick > 1 ? 1 : 1.4));
	let top = 0;
	for (const [, y] of keys) top = Math.max(top, (y + 0.5) * s);
	return {geo, tip: top, mid: top * 0.5, len: length};
};

// ----------------------------------------------------------- ванильные предметы
// Объёмный предмет из картинки: каждый пиксель вытянут в глубину на свой
// отрезок z (кружка — квадратная в сечении, ручка — тонкая).
export const blockItem = (art: ItemArt, grip: [number, number], scale: number, depth: (x: number, y: number) => [number, number]): ItemModel => {
	const {w, h, px} = art;
	const colors = new Map<string, THREE.Color>();
	const keys: [number, number, number][] = [];
	for (let y = 0; y < h; y++)
		for (let x = 0; x < w; x++) {
			const i = (y * w + x) * 4;
			if (px[i + 3] <= 127) continue;
			const c = new THREE.Color().setRGB(px[i] / 255, px[i + 1] / 255, px[i + 2] / 255, THREE.SRGBColorSpace);
			const [z0, z1] = depth(x, y);
			for (let z = z0; z <= z1; z++) {
				const k: [number, number, number] = [x - grip[0], grip[1] - y, z];
				colors.set(k.join(','), c);
				keys.push(k);
			}
		}
	const geo = meshVoxels(keys, (x, y, z) => colors.get(`${x},${y},${z}`) ?? null, scale, scale, scale);
	geo.computeBoundingBox();
	const top = geo.boundingBox!.max.y;
	const bottom = geo.boundingBox!.min.y;
	return {geo, tip: top, mid: top * 0.55, len: top - bottom};
};

// Спрайт предмета Minecraft. grip — пиксель хвата (x вправо, y вниз, как в
// картинке). diag — спрайт нарисован по диагонали (рукоять слева внизу, остриё
// справа вверху): модель поворачивается на 45°, чтобы остриё смотрело вверх
// по оси предмета — пиксели при этом остаются ровными.
export const spriteItem = (art: ItemArt, grip: [number, number], diag = true, scale = 1, depth = 1): ItemModel => {
	const {w, h, px} = art;
	const opaque = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < h && px[(y * w + x) * 4 + 3] > 127;
	const colors = new Map<string, THREE.Color>();
	const keys: [number, number, number][] = [];
	for (let y = 0; y < h; y++)
		for (let x = 0; x < w; x++) {
			if (!opaque(x, y)) continue;
			const i = (y * w + x) * 4;
			const vx = x - grip[0];
			const vy = grip[1] - y;
			colors.set(`${vx},${vy},0`, new THREE.Color().setRGB(px[i] / 255, px[i + 1] / 255, px[i + 2] / 255, THREE.SRGBColorSpace));
			keys.push([vx, vy, 0]);
		}
	const geo = meshVoxels(keys, (x, y, z) => colors.get(`${x},${y},${z}`) ?? null, scale, scale, scale * depth);
	if (diag) geo.rotateZ(Math.PI / 4);
	geo.computeBoundingBox();
	const top = geo.boundingBox!.max.y;
	const bottom = geo.boundingBox!.min.y;
	return {geo, tip: top, mid: top * 0.55, len: top - bottom};
};

// Пиксели хвата ванильных предметов (по картинке 16×16)
export const MC_GRIP = {mace: [2, 13], netherite_sword: [2, 13], netherite_axe: [3, 12], bow: [5, 5], arrow: [7, 8], totem_of_undying: [8, 15]} as const satisfies Record<
	string,
	readonly [number, number]
>;

// ----------------------------------------------------------- 3D-модели игры
// Коробка модели Minecraft: from — угол в координатах модели игры (ось y вниз,
// перед — в -z), size, uv — место развёртки на текстуре. В нашей системе
// (y вверх, перед в +z) это поворот на 180° вокруг X: x тот же, y и z — с минусом.
type McBox = {from: [number, number, number]; size: [number, number, number]; uv: [number, number]};
const mcModel = (boxes: McBox[], tex: THREE.Texture, tw: number, th: number, offset: THREE.Vector3): ItemModel => {
	const parts = boxes.map(({from, size, uv}) => {
		const g = limbBox(size[0], size[1], size[2], uv[0], uv[1], 0, 1, tw, th).toNonIndexed();
		g.translate(from[0] + size[0] / 2, -(from[1] + size[1] / 2), -(from[2] + size[2] / 2));
		g.translate(offset.x, offset.y, offset.z);
		return g;
	});
	const geo = mergeGeometries(parts)!;
	geo.computeBoundingBox();
	const top = geo.boundingBox!.max.y;
	return {geo, tip: top, mid: top * 0.6, len: top - geo.boundingBox!.min.y, map: tex};
};

// Трезубец (TridentModel): древко 1×25, основание 3×2, три зуба 1×4. Хват —
// на 28% длины от низа древка.
export const tridentModel = (tex: THREE.Texture) =>
	mcModel(
		[
			{from: [-0.5, 2, -0.5], size: [1, 25, 1], uv: [0, 6]},
			{from: [-1.5, 0, -0.5], size: [3, 2, 1], uv: [4, 0]},
			{from: [-2.5, -3, -0.5], size: [1, 4, 1], uv: [4, 3]},
			{from: [-0.5, -4, -0.5], size: [1, 4, 1], uv: [0, 0]},
			{from: [1.5, -3, -0.5], size: [1, 4, 1], uv: [4, 3]},
		],
		tex,
		32,
		32,
		// низ древка (y = 27 в модели игры) уходит на 28% длины ниже кулака
		new THREE.Vector3(0, 27 - 0.28 * 31, 0),
	);

// Щит (ShieldModel): доска 12×22×1 и рукоять сзади. Рукоять — в кулаке,
// доска перед ним лицом вперёд (+z).
export const shieldModel = (tex: THREE.Texture) =>
	mcModel(
		[
			{from: [-6, -11, -2], size: [12, 22, 1], uv: [0, 0]},
			{from: [-1, -3, -1], size: [2, 6, 6], uv: [26, 0]},
		],
		tex,
		64,
		64,
		new THREE.Vector3(0, 0, 2.2),
	);
