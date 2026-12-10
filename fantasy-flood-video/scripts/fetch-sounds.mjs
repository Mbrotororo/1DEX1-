// Скачивает оригинальные звуки Minecraft с официальных серверов Mojang
// в папку public/sounds/. Сами звуки в репозиторий не кладём (это ассеты Mojang),
// поэтому они подтягиваются этим скриптом перед предпросмотром/рендером.
//
// Запуск: npm run sounds
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {fetchSounds} from './mc-sounds.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'public', 'sounds');

// Список звуков, которые использует ролик (пути как в ассетах игры)
export const SOUNDS = [
	'dig/stone1',
	'dig/stone2',
	'dig/stone3',
	'dig/stone4',
	'dig/grass1',
	'dig/grass2',
	'dig/grass3',
	'dig/grass4',
	'dig/wood1',
	'dig/wood2',
	'dig/wood3',
	'dig/wood4',
	'step/grass1',
	'step/grass2',
	'step/grass3',
	'random/pop',
	'random/orb',
	'random/levelup',
	'random/click',
	'random/bow',
	'random/fizz',
	'mob/pig/say1',
	'mob/pig/say2',
	'mob/pig/say3',
	'damage/fallsmall',
	'block/amethyst/place1',
	'block/amethyst/place2',
	'block/amethyst/place3',
	'block/amethyst/place4',
	'block/amethyst/resonate1',
	'block/amethyst/resonate2',
	'block/amethyst/resonate3',
	'block/amethyst/resonate4',
	'block/amethyst/shimmer',
	'block/beacon/activate',
	'block/beacon/power1',
	'block/beacon/power2',
	'block/conduit/activate',
	'block/conduit/attack1',
	'block/enchantment_table/enchant1',
	'ambient/weather/thunder1',
	'item/trident/thunder1',
	'item/trident/riptide1',
	'item/bucket/empty1',
	'item/bucket/empty2',
	'item/bucket/empty3',
	'liquid/water',
	'liquid/splash',
	'liquid/splash2',
	'liquid/heavy_splash',
	'liquid/swim1',
	'liquid/swim2',
	'liquid/swim3',
	'liquid/swim4',
	'random/splash',
	'ambient/underwater/enter1',
	'ambient/underwater/enter2',
	'ambient/underwater/enter3',
	'block/bubble_column/bubble1',
	'block/bubble_column/bubble2',
	'block/bubble_column/bubble3',
	'block/bubble_column/upwards_ambient1',
	'entity/boat/paddle_water1',
	'entity/boat/paddle_water2',
	'entity/boat/paddle_water3',
	'ui/toast/challenge_complete',
	'fireworks/launch1',
	'fireworks/blast1',
	'fireworks/largeblast1',
	'fireworks/twinkle1',
];

fetchSounds(OUT, SOUNDS).catch((err) => {
	console.error(err);
	process.exit(1);
});
