// Скины игроков для армии FunTime в фильме «Война серверов».
// Это скины реальных игроков Minecraft: скачиваются по никам через официальный
// API Mojang в public/war/players/ и в репозиторий не кладутся.
// Сюда же — эмблема FunTime для парашютов: аватар их Telegram-канала
// (t.me/funtime) кладётся в public/war/players/funtime-logo.jpg.
//
// Запуск: npm run war:skins
import {mkdir, writeFile, access} from 'node:fs/promises';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'public', 'war', 'players');

// Ники совпадают с PLAYERS в src/war/roster.ts
export const PLAYER_NICKS = [
	'Assassin',
	'blaze',
	'Cyber',
	'Frost',
	'Fury',
	'Ghost',
	'joker',
	'Knight',
	'Mercenary',
	'Psycho',
	'Raider',
	'Reaper',
	'Ronin',
	'Samurai',
	'Spartan',
	'Titan',
	'Toxik',
	'Wolf',
];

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

const skinUrl = async (nick) => {
	const prof = await getJson(`https://api.mojang.com/users/profiles/minecraft/${nick}`);
	const sess = await getJson(`https://sessionserver.mojang.com/session/minecraft/profile/${prof.id}`);
	const prop = sess.properties.find((p) => p.name === 'textures');
	const tex = JSON.parse(Buffer.from(prop.value, 'base64').toString('utf8'));
	if (!tex.textures.SKIN) throw new Error(`у ${nick} стандартный скин`);
	return tex.textures.SKIN.url;
};

await mkdir(OUT, {recursive: true});
let failed = 0;
for (const nick of PLAYER_NICKS) {
	const file = join(OUT, `${nick}.png`);
	if (await exists(file)) continue;
	try {
		const res = await fetch(await skinUrl(nick));
		if (!res.ok) throw new Error(`${res.status}`);
		await writeFile(file, Buffer.from(await res.arrayBuffer()));
		console.log(`  ${nick}`);
	} catch (err) {
		console.warn(`  не скачался ${nick}: ${err.message}`);
		failed++;
	}
}
// эмблема FunTime: картинка канала из превью страницы t.me/funtime
const LOGO = join(OUT, 'funtime-logo.jpg');
if (!(await exists(LOGO))) {
	try {
		const page = await (await fetch('https://t.me/funtime')).text();
		const url = page.match(/<meta property="og:image" content="([^"]+)"/)?.[1];
		if (!url) throw new Error('нет картинки канала');
		const res = await fetch(url);
		if (!res.ok) throw new Error(`${res.status}`);
		await writeFile(LOGO, Buffer.from(await res.arrayBuffer()));
		console.log('  эмблема FunTime');
	} catch (err) {
		console.warn(`  не скачалась эмблема FunTime: ${err.message}`);
		failed++;
	}
}
if (failed) {
	console.error(`Не скачалось: ${failed}`);
	process.exit(1);
}
console.log(`Скины игроков на месте (${PLAYER_NICKS.length} шт.)`);
