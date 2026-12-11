import * as THREE from 'three';

// Блоки Minecraft для поля боя: настоящие текстуры игры (public/war/mc/block,
// npm run war:textures) собираются в один атлас 16×16 на клетку. Мир строится
// из кубов с затенением граней и мягкими тенями в углах, как в игре.

// файлы текстур блоков (первый кадр у анимированных)
export const BLOCK_TEX = [
	'snow',
	'grass_block_snow',
	'dirt',
	'coarse_dirt',
	'stone',
	'cobblestone',
	'mossy_cobblestone',
	'andesite',
	'gravel',
	'stone_bricks',
	'cracked_stone_bricks',
	'chiseled_stone_bricks',
	'polished_andesite',
	'deepslate_bricks',
	'spruce_log',
	'spruce_log_top',
	'spruce_leaves',
	'spruce_planks',
	'obsidian',
	'crying_obsidian',
	'netherrack',
	'crimson_nylium',
	'crimson_nylium_side',
	'magma',
	'packed_ice',
	'ice',
	'blue_ice',
	'powder_snow',
	'glowstone',
	'gold_block',
	'polished_blackstone_bricks',
	'blackstone',
	'blackstone_top',
	'campfire_log',
	'campfire_log_lit',
	'lantern',
	'glass',
	'oak_planks',
	'dark_oak_planks',
	'oak_log',
	'oak_log_top',
	'stripped_spruce_log',
	'bricks',
	'spruce_door_top',
	'spruce_door_bottom',
	// начало фильма: комнаты героев и бар
	'white_wool',
	'red_wool',
	'light_gray_wool',
	'blue_wool',
	'brown_wool',
	'black_wool',
	'bookshelf',
	'barrel_side',
	'barrel_top',
	'crafting_table_front',
	'crafting_table_side',
	'crafting_table_top',
	'furnace_front',
	'furnace_side',
	'furnace_top',
	'smooth_stone',
	'dark_oak_log',
	'dark_oak_log_top',
	'stripped_oak_log',
	'hay_block_side',
	'hay_block_top',
	'spruce_trapdoor',
] as const;
// клетки, которые рисуются из других текстур: окно с тёплым светом изнутри
// и стороны настоящего фонаря (в файле фонаря кадры сложены, тут — вырезка бока и крышки)
export const SYNTH_TEX = ['window_lit', 'lantern_side', 'lantern_top', 'lantern_lid'] as const;
export type TexName = (typeof BLOCK_TEX)[number] | (typeof SYNTH_TEX)[number];
type FileTex = (typeof BLOCK_TEX)[number];

// анимированные текстуры отдельно (кадры сверху вниз)
export const ANIM_TEX = ['nether_portal', 'campfire_fire'] as const;
export type AnimName = (typeof ANIM_TEX)[number];

// окраска серых текстур (листья ели в игре красятся цветом #619961)
const TINT: Partial<Record<TexName, string>> = {spruce_leaves: '#619961'};
// снег в игре почти ровный: чуть усиливаем рисунок пикселей, чтобы его было видно
const CONTRAST: Partial<Record<TexName, number>> = {snow: 2.4, powder_snow: 1.8, grass_block_snow: 1.3};

export type Faces = {top: TexName; side: TexName; bottom: TexName};
const same = (t: TexName): Faces => ({top: t, side: t, bottom: t});

export const BLOCKS = {
	snow: {top: 'snow', side: 'grass_block_snow', bottom: 'dirt'},
	snowy: same('snow'),
	powder: same('powder_snow'),
	dirt: same('dirt'),
	coarse: same('coarse_dirt'),
	stone: same('stone'),
	cobble: same('cobblestone'),
	mossy: same('mossy_cobblestone'),
	andesite: same('andesite'),
	gravel: same('gravel'),
	bricks: same('stone_bricks'),
	cracked: same('cracked_stone_bricks'),
	chiseled: same('chiseled_stone_bricks'),
	pandesite: same('polished_andesite'),
	deepslate: same('deepslate_bricks'),
	log: {top: 'spruce_log_top', side: 'spruce_log', bottom: 'spruce_log_top'},
	leaves: same('spruce_leaves'),
	planks: same('spruce_planks'),
	obsidian: same('obsidian'),
	crying: same('crying_obsidian'),
	netherrack: same('netherrack'),
	nylium: {top: 'crimson_nylium', side: 'crimson_nylium_side', bottom: 'netherrack'},
	magma: same('magma'),
	packed: same('packed_ice'),
	ice: same('ice'),
	blueice: same('blue_ice'),
	glowstone: same('glowstone'),
	gold: same('gold_block'),
	bsbricks: same('polished_blackstone_bricks'),
	blackstone: {top: 'blackstone_top', side: 'blackstone', bottom: 'blackstone_top'},
	// хижины
	glass: same('glass'),
	window: same('window_lit'),
	oakplanks: same('oak_planks'),
	darkplanks: same('dark_oak_planks'),
	oaklog: {top: 'oak_log_top', side: 'oak_log', bottom: 'oak_log_top'},
	stripped: {top: 'spruce_log_top', side: 'stripped_spruce_log', bottom: 'spruce_log_top'},
	redbricks: same('bricks'),
	doortop: {top: 'spruce_planks', side: 'spruce_door_top', bottom: 'spruce_planks'},
	doorbot: {top: 'spruce_planks', side: 'spruce_door_bottom', bottom: 'spruce_planks'},
	lantern: same('lantern'),
	// доска крыши, сверху снег
	roofdark: {top: 'snow', side: 'dark_oak_planks', bottom: 'dark_oak_planks'},
	roofspruce: {top: 'snow', side: 'spruce_planks', bottom: 'spruce_planks'},
	roofoak: {top: 'snow', side: 'oak_planks', bottom: 'oak_planks'},
	// начало фильма
	wool: same('white_wool'),
	redwool: same('red_wool'),
	graywool: same('light_gray_wool'),
	bluewool: same('blue_wool'),
	brownwool: same('brown_wool'),
	blackwool: same('black_wool'),
	books: {top: 'oak_planks', side: 'bookshelf', bottom: 'oak_planks'},
	barrel: {top: 'barrel_top', side: 'barrel_side', bottom: 'barrel_top'},
	keg: {top: 'barrel_side', side: 'barrel_top', bottom: 'barrel_side'}, // бочка на боку, дном к нам
	crafting: {top: 'crafting_table_top', side: 'crafting_table_front', bottom: 'oak_planks'},
	craftside: {top: 'crafting_table_top', side: 'crafting_table_side', bottom: 'oak_planks'},
	furnaceside: {top: 'furnace_top', side: 'furnace_side', bottom: 'furnace_top'},
	furnace: {top: 'furnace_top', side: 'furnace_front', bottom: 'furnace_top'},
	smooth: same('smooth_stone'),
	darklog: {top: 'dark_oak_log_top', side: 'dark_oak_log', bottom: 'dark_oak_log_top'},
	oakstrip: {top: 'oak_log_top', side: 'stripped_oak_log', bottom: 'oak_log_top'},
	hay: {top: 'hay_block_top', side: 'hay_block_side', bottom: 'hay_block_top'},
	trapdoor: same('spruce_trapdoor'),
	// стёкла в доме: окно без света изнутри (комната видна сквозь него)
	pane: same('glass'),
} as const satisfies Record<string, Faces>;
export type BlockId = keyof typeof BLOCKS;

// не закрывают соседей (сквозь них видно)
const SEE_THROUGH = new Set<BlockId>(['leaves', 'ice', 'glass', 'lantern', 'pane', 'trapdoor']);
// светятся сами (без затенения)
export const GLOWING = new Set<BlockId>(['magma', 'glowstone', 'crying', 'window', 'lantern']);

const COLS = 16; // 16×16 клеток — до 256 текстур
export type Atlas = {tex: THREE.Texture; tile: Record<TexName, [number, number]>; size: number};

export const buildAtlas = (imgs: Record<FileTex, HTMLImageElement>): Atlas => {
	// квадратный атлас: UV по обеим осям делятся на один размер
	const c = document.createElement('canvas');
	c.width = COLS * 16;
	c.height = COLS * 16;
	const g = c.getContext('2d')!;
	g.imageSmoothingEnabled = false;
	const tile = {} as Record<TexName, [number, number]>;
	BLOCK_TEX.forEach((name, i) => {
		const x = (i % COLS) * 16;
		const y = Math.floor(i / COLS) * 16;
		g.drawImage(imgs[name], 0, 0, 16, 16, x, y, 16, 16);
		const tint = TINT[name];
		if (tint) {
			// умножаем цвет, прозрачность листвы сохраняем
			const d = g.getImageData(x, y, 16, 16);
			const col = new THREE.Color(tint);
			for (let k = 0; k < d.data.length; k += 4) {
				d.data[k] *= col.r ** (1 / 2.2);
				d.data[k + 1] *= col.g ** (1 / 2.2);
				d.data[k + 2] *= col.b ** (1 / 2.2);
			}
			g.putImageData(d, x, y);
		}
		const kc = CONTRAST[name];
		if (kc) {
			const d = g.getImageData(x, y, 16, 16);
			let mean = 0;
			for (let k = 0; k < d.data.length; k += 4) mean += (d.data[k] + d.data[k + 1] + d.data[k + 2]) / 3;
			mean /= 256;
			for (let k = 0; k < d.data.length; k += 4) for (let ch = 0; ch < 3; ch++) d.data[k + ch] = Math.max(0, Math.min(255, mean + (d.data[k + ch] - mean) * kc));
			g.putImageData(d, x, y);
		}
		tile[name] = [x, y];
	});
	// окно: тёплый свет комнаты, поверх — стекло
	SYNTH_TEX.forEach((name, k) => {
		const i = BLOCK_TEX.length + k;
		const x = (i % COLS) * 16;
		const y = Math.floor(i / COLS) * 16;
		if (name !== 'window_lit') {
			g.imageSmoothingEnabled = false;
			if (name === 'lantern_side') g.drawImage(imgs.lantern, 0, 2, 6, 7, x, y, 16, 16);
			else if (name === 'lantern_lid') g.drawImage(imgs.lantern, 1, 0, 4, 2, x, y, 16, 16);
			else g.drawImage(imgs.lantern, 0, 9, 6, 6, x, y, 16, 16);
			tile[name] = [x, y];
			return;
		}
		const grad = g.createLinearGradient(0, y, 0, y + 16);
		grad.addColorStop(0, '#ffd27a');
		grad.addColorStop(1, '#ff8f2e');
		g.fillStyle = grad;
		g.fillRect(x, y, 16, 16);
		g.drawImage(imgs.glass, 0, 0, 16, 16, x, y, 16, 16);
		// переплёт рамы
		g.fillStyle = '#5a3d22';
		g.fillRect(x + 7, y + 1, 2, 14);
		g.fillRect(x + 1, y + 7, 14, 2);
		tile[name] = [x, y];
	});
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return {tex, tile, size: c.width};
};

// ------------------------------------------------------------------ мир из кубов
// Граница: x, y, z — целые координаты блока, блок занимает [x, x+1]×[y, y+1]×[z, z+1].
const key = (x: number, y: number, z: number) => `${x},${y},${z}`;

// грани: нормаль, 4 угла (против часовой снаружи), тень грани как в игре
const FACES = [
	{
		n: [0, 1, 0],
		c: [
			[0, 1, 1],
			[1, 1, 1],
			[1, 1, 0],
			[0, 1, 0],
		],
		shade: 1,
		kind: 'top',
	},
	{
		n: [0, -1, 0],
		c: [
			[0, 0, 0],
			[1, 0, 0],
			[1, 0, 1],
			[0, 0, 1],
		],
		shade: 0.55,
		kind: 'bottom',
	},
	{
		n: [1, 0, 0],
		c: [
			[1, 0, 1],
			[1, 0, 0],
			[1, 1, 0],
			[1, 1, 1],
		],
		shade: 0.72,
		kind: 'side',
	},
	{
		n: [-1, 0, 0],
		c: [
			[0, 0, 0],
			[0, 0, 1],
			[0, 1, 1],
			[0, 1, 0],
		],
		shade: 0.72,
		kind: 'side',
	},
	{
		n: [0, 0, 1],
		c: [
			[0, 0, 1],
			[1, 0, 1],
			[1, 1, 1],
			[0, 1, 1],
		],
		shade: 0.86,
		kind: 'side',
	},
	{
		n: [0, 0, -1],
		c: [
			[1, 0, 0],
			[0, 0, 0],
			[0, 1, 0],
			[1, 1, 0],
		],
		shade: 0.86,
		kind: 'side',
	},
] as const;
// UV углов грани: низ-лево, низ-право, верх-право, верх-лево (для боковых)
const SIDE_UV = [
	[0, 1],
	[1, 1],
	[1, 0],
	[0, 0],
] as const;

export class VoxelWorld {
	private map = new Map<string, BlockId>();
	set(x: number, y: number, z: number, id: BlockId | null) {
		if (id) this.map.set(key(x, y, z), id);
		else this.map.delete(key(x, y, z));
	}
	get(x: number, y: number, z: number) {
		return this.map.get(key(x, y, z));
	}
	private solid(x: number, y: number, z: number) {
		const b = this.map.get(key(x, y, z));
		return b !== undefined && !SEE_THROUGH.has(b);
	}

	// Одна геометрия на весь мир: позиции, UV в атласе, цвета (тень грани и
	// мягкая тень в углах — ambient occlusion, как «плавное освещение» игры).
	build(atlas: Atlas) {
		const pos: number[] = [];
		const nor: number[] = [];
		const uv: number[] = [];
		const col: number[] = [];
		const glw: number[] = [];
		const idx: number[] = [];
		const A = atlas.size;
		for (const [k, id] of this.map) {
			const [x, y, z] = k.split(',').map(Number);
			const faces = BLOCKS[id];
			const glow = GLOWING.has(id);
			for (const f of FACES) {
				const [nx, ny, nz] = f.n;
				if (this.solid(x + nx, y + ny, z + nz)) continue;
				// под землю камера не заглядывает
				if (ny < 0 && y < 0) continue;
				if (id === 'leaves' && this.get(x + nx, y + ny, z + nz) === 'leaves' && (x + y + z) % 2 === 0) continue;
				const tname = f.kind === 'top' ? faces.top : f.kind === 'bottom' ? faces.bottom : faces.side;
				const [tx, ty] = atlas.tile[tname];
				const base = pos.length / 3;
				f.c.forEach((c, ci) => {
					const vx = x + c[0];
					const vy = y + c[1];
					const vz = z + c[2];
					pos.push(vx, vy, vz);
					nor.push(nx, ny, nz);
					// UV: у верха и низа — по x/z, у боковых — сверху вниз
					let u: number;
					let v: number;
					if (f.kind === 'side') [u, v] = SIDE_UV[ci];
					else [u, v] = [c[0], c[2]];
					const e = 0.002;
					uv.push((tx + (e + u * (1 - 2 * e)) * 16) / A, 1 - (ty + (e + v * (1 - 2 * e)) * 16) / A);
					// тень в углу: соседи у вершины снаружи грани
					let ao = 1;
					if (!glow) {
						const ox = c[0] * 2 - 1;
						const oy = c[1] * 2 - 1;
						const oz = c[2] * 2 - 1;
						// две оси грани
						const ax = nx !== 0 ? [0, oy, 0] : [ox, 0, 0];
						const bx = nz !== 0 ? [0, oy, 0] : ny !== 0 ? [0, 0, oz] : [0, 0, oz];
						const s1 = this.solid(x + nx + ax[0], y + ny + ax[1], z + nz + ax[2]) ? 1 : 0;
						const s2 = this.solid(x + nx + bx[0], y + ny + bx[1], z + nz + bx[2]) ? 1 : 0;
						const cr = this.solid(x + nx + ax[0] + bx[0], y + ny + ax[1] + bx[1], z + nz + ax[2] + bx[2]) ? 1 : 0;
						const occ = s1 && s2 ? 3 : s1 + s2 + cr;
						ao = [1, 0.8, 0.66, 0.52][occ];
					}
					const sh = glow ? 1 : f.shade * ao;
					col.push(sh, sh, sh);
					glw.push(glow ? 1 : 0);
				});
				idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
			}
		}
		const geo = new THREE.BufferGeometry();
		geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
		geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
		geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
		geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
		geo.setAttribute('glow', new THREE.Float32BufferAttribute(glw, 1));
		geo.setIndex(idx);
		geo.computeBoundingSphere();
		return geo;
	}
}

// Анимированная текстура игры: кадры 16×16 стопкой, по кадру на тик (0.05 с)
export const animFrame = (tex: THREE.Texture, frames: number, t: number, tick = 0.05) => {
	tex.repeat.set(1, 1 / frames);
	const f = Math.floor(t / tick) % frames;
	tex.offset.set(0, 1 - (f + 1) / frames);
};
