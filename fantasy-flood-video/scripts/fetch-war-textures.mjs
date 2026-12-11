// Текстуры предметов Minecraft для фильма «Война серверов»: булава,
// незеритовые меч и топор, лук, стрела, тотем, трезубец и щит, заряд ветра и
// его вихрь (частицы gust) — 1 в 1 как в игре. Достаются из официального клиента игры (серверы Mojang) в
// public/war/mc/ и в репозиторий не кладутся — это ассеты Mojang.
//
// Запуск: npm run war:textures
import {mkdir, writeFile, access} from 'node:fs/promises';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {inflateRawSync} from 'node:zlib';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'public', 'war', 'mc');
const MANIFEST = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json';

export const BLOCKS = [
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
	'nether_portal',
	'netherrack',
	'crimson_nylium',
	'crimson_nylium_side',
	'magma',
	'packed_ice',
	'ice',
	'blue_ice',
	'powder_snow',
	'campfire_fire',
	'campfire_log_lit',
	'campfire_log',
	'glowstone',
	'lantern',
	'gold_block',
	'polished_blackstone_bricks',
	'blackstone',
	'blackstone_top',
	// хижины в лесу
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
];

// путь в клиенте -> имя файла в public/war/mc
export const MC_TEXTURES = {
	'assets/minecraft/textures/item/mace.png': 'mace.png',
	'assets/minecraft/textures/item/netherite_sword.png': 'netherite_sword.png',
	'assets/minecraft/textures/item/netherite_axe.png': 'netherite_axe.png',
	'assets/minecraft/textures/item/bow.png': 'bow.png',
	'assets/minecraft/textures/item/arrow.png': 'arrow.png',
	'assets/minecraft/textures/item/totem_of_undying.png': 'totem_of_undying.png',
	'assets/minecraft/textures/entity/trident/trident.png': 'trident.png',
	'assets/minecraft/textures/entity/shield/shield_base_nopattern.png': 'shield.png',
	'assets/minecraft/textures/item/wind_charge.png': 'wind_charge.png',
	'assets/minecraft/textures/item/ender_pearl.png': 'ender_pearl.png',
	// вихрь при взрыве заряда ветра: 12 кадров большого и 7 малого
	...Object.fromEntries(Array.from({length: 12}, (_, i) => [`assets/minecraft/textures/particle/gust_${i}.png`, `gust_${i}.png`])),
	...Object.fromEntries(Array.from({length: 7}, (_, i) => [`assets/minecraft/textures/particle/small_gust_${i}.png`, `small_gust_${i}.png`])),
	// блоки поля боя: снег, камень, ели, постамент, портал FunTime, костры
	...Object.fromEntries(BLOCKS.map((b) => [`assets/minecraft/textures/block/${b}.png`, `block/${b}.png`])),
	// начало фильма: кони, еда на столе, мёд вместо пива
	...Object.fromEntries(['brown', 'black', 'white', 'chestnut', 'darkbrown', 'gray', 'creamy'].map((c) => [`assets/minecraft/textures/entity/horse/horse_${c}.png`, `entity/horse_${c}.png`])),
	...Object.fromEntries(['cooked_chicken', 'bread', 'apple', 'baked_potato', 'cooked_beef'].map((f) => [`assets/minecraft/textures/item/${f}.png`, `${f}.png`])),
	// небо: луна, солнце и облака игры
	'assets/minecraft/textures/environment/celestial/moon/full_moon.png': 'env/moon.png',
	'assets/minecraft/textures/environment/celestial/sun.png': 'env/sun.png',
	'assets/minecraft/textures/environment/clouds.png': 'env/clouds.png',
	// третья часть: якорь возрождения (5 ступеней заряда), ТНТ и колокол
	...Object.fromEntries(
		['respawn_anchor_top', 'respawn_anchor_top_off', 'respawn_anchor_bottom', ...[0, 1, 2, 3, 4].map((i) => `respawn_anchor_side${i}`), 'tnt_side', 'tnt_top', 'tnt_bottom'].map((b) => [
			`assets/minecraft/textures/block/${b}.png`,
			`block/${b}.png`,
		]),
	),
	'assets/minecraft/textures/entity/bell/bell_body.png': 'entity/bell_body.png',
	// подвал бара: сундук со светокамнем, люк, лестница
	'assets/minecraft/textures/entity/chest/normal.png': 'entity/chest_normal.png',
	...Object.fromEntries(['oak_trapdoor', 'ladder', 'cobblestone', 'mossy_cobblestone', 'oak_planks', 'torch'].map((b) => [`assets/minecraft/textures/block/${b}.png`, `block/${b}.png`])),
};

const exists = (p) =>
	access(p).then(
		() => true,
		() => false,
	);

const getJson = async (url) => {
	const res = await fetch(url);
	if (!res.ok) throw new Error(`${res.status} ${url}`);
	return res.json();
};

// Минимальное чтение zip (jar): центральный каталог -> нужные файлы
const unzip = (buf, wanted) => {
	let eocd = buf.length - 22;
	while (eocd >= 0 && buf.readUInt32LE(eocd) !== 0x06054b50) eocd--;
	if (eocd < 0) throw new Error('это не zip');
	const count = buf.readUInt16LE(eocd + 10);
	let p = buf.readUInt32LE(eocd + 16);
	const out = {};
	for (let i = 0; i < count; i++) {
		const method = buf.readUInt16LE(p + 10);
		const size = buf.readUInt32LE(p + 20);
		const nameLen = buf.readUInt16LE(p + 28);
		const extraLen = buf.readUInt16LE(p + 30);
		const commentLen = buf.readUInt16LE(p + 32);
		const local = buf.readUInt32LE(p + 42);
		const name = buf.toString('utf8', p + 46, p + 46 + nameLen);
		if (wanted.includes(name)) {
			const start = local + 30 + buf.readUInt16LE(local + 26) + buf.readUInt16LE(local + 28);
			const data = buf.subarray(start, start + size);
			out[name] = method === 0 ? data : inflateRawSync(data);
		}
		p += 46 + nameLen + extraLen + commentLen;
	}
	return out;
};

const names = Object.keys(MC_TEXTURES);
const missing = [];
for (const n of names) if (!(await exists(join(OUT, MC_TEXTURES[n])))) missing.push(n);
if (missing.length === 0) {
	console.log(`Текстуры Minecraft уже на месте (${names.length} шт.)`);
} else {
	console.log('Скачиваю клиент Minecraft с серверов Mojang, чтобы достать текстуры...');
	const manifest = await getJson(MANIFEST);
	const release = manifest.versions.find((v) => v.id === manifest.latest.release);
	const version = await getJson(release.url);
	const res = await fetch(version.downloads.client.url);
	if (!res.ok) throw new Error(`${res.status} client.jar`);
	const files = unzip(Buffer.from(await res.arrayBuffer()), missing);
	await mkdir(OUT, {recursive: true});
	let failed = 0;
	for (const n of missing) {
		if (!files[n]) {
			console.warn(`  нет в клиенте: ${n}`);
			failed++;
			continue;
		}
		await mkdir(dirname(join(OUT, MC_TEXTURES[n])), {recursive: true});
		await writeFile(join(OUT, MC_TEXTURES[n]), files[n]);
		console.log(`  ${MC_TEXTURES[n]}`);
	}
	if (failed) process.exit(1);
	console.log(`Текстуры Minecraft на месте (${names.length} шт., версия ${release.id})`);
}
