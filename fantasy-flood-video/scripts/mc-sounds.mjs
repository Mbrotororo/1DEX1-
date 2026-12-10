// Общая часть: скачивание звуков Minecraft с официальных серверов Mojang.
import {mkdir, writeFile, access} from 'node:fs/promises';
import {dirname, join} from 'node:path';

const MANIFEST = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json';
// Запасной индекс ассетов, если манифест версий недоступен
const FALLBACK_INDEX =
	'https://piston-meta.mojang.com/v1/packages/331e5c80937c9cd79647ab34bdc1cbb5ef09f456/34.json';
const CDN = 'https://resources.download.minecraft.net';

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

const loadIndex = async () => {
	try {
		const manifest = await getJson(MANIFEST);
		const release = manifest.versions.find((v) => v.id === manifest.latest.release);
		const version = await getJson(release.url);
		return await getJson(version.assetIndex.url);
	} catch (err) {
		console.warn('Манифест версий недоступен, беру запасной индекс:', err.message);
		return getJson(FALLBACK_INDEX);
	}
};

export const fetchSounds = async (out, sounds) => {
	const missing = [];
	for (const name of sounds) {
		if (!(await exists(join(out, `${name}.ogg`)))) missing.push(name);
	}
	if (missing.length === 0) {
		console.log(`Звуки Minecraft уже на месте (${sounds.length} шт.)`);
		return;
	}

	console.log(`Скачиваю ${missing.length} звуков Minecraft с серверов Mojang...`);
	const index = await loadIndex();
	let failed = 0;
	for (const name of missing) {
		const entry = index.objects[`minecraft/sounds/${name}.ogg`];
		if (!entry) {
			console.warn(`  нет в индексе: ${name}`);
			failed++;
			continue;
		}
		const url = `${CDN}/${entry.hash.slice(0, 2)}/${entry.hash}`;
		const res = await fetch(url);
		if (!res.ok) {
			console.warn(`  ${res.status}: ${name}`);
			failed++;
			continue;
		}
		const file = join(out, `${name}.ogg`);
		await mkdir(dirname(file), {recursive: true});
		await writeFile(file, Buffer.from(await res.arrayBuffer()));
	}
	if (failed > 0) {
		throw new Error(`Не удалось скачать ${failed} звук(ов)`);
	}
	console.log(`Готово: ${out}`);
};
