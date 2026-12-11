// Боевые звуки Minecraft для фильма «Война серверов» — скачиваются с серверов
// Mojang в public/sounds/ (в репозиторий не кладём, это ассеты Mojang).
//
// Запуск: npm run war:sounds
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {fetchSounds} from './mc-sounds.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'public', 'sounds');

const range = (base, n, from = 1) => Array.from({length: n}, (_, i) => `${base}${i + from}`);

export const WAR_SOUNDS = [
	...range('entity/player/attack/sweep', 7),
	...range('entity/player/attack/strong', 6),
	...range('entity/player/attack/crit', 3),
	...range('entity/player/attack/knockback', 4),
	...range('entity/player/attack/weak', 4),
	...range('item/shield/block', 5),
	'random/anvil_land',
	'random/anvil_use',
	...range('block/chain/break', 4),
	...range('block/iron/break', 4),
	...range('block/netherite/step', 4),
	...range('item/mace/smash_ground', 4),
	'item/mace/smash_ground_heavy',
	...range('item/mace/smash_air', 3),
	...range('item/trident/throw', 2),
	...range('item/trident/pierce', 3),
	...range('item/trident/thunder', 2),
	...range('item/trident/ground_impact', 4),
	...range('item/trident/riptide', 3),
	...range('item/spear/lunge', 3),
	...range('item/spear/attack', 3),
	'item/totem/use_totem',
	...range('random/explode', 4),
	'portal/trigger',
	'portal/travel',
	'portal/portal',
	'mob/wither/spawn',
	...range('mob/enderdragon/growl', 4),
	...range('mob/warden/sonic_boom', 4),
	...range('entity/wind_charge/wind_burst', 3),
	...range('ambient/weather/thunder', 3),
	...range('damage/hit', 3),
	'damage/fallbig',
	'damage/fallsmall',
	...range('step/snow', 4),
	...range('dig/snow', 4),
	'random/bow',
	...range('random/bowhit', 4),
	...range('item/armor/equip_netherite', 4),
	...range('item/armor/equip_leather', 6),
	'item/elytra/elytra_loop',
	...range('mob/phantom/flap', 3),
	...range('item/goat_horn/call', 8, 0),
	'random/break',
	...range('random/glass', 3),
	...range('block/amethyst/break', 4),
	'block/beacon/activate',
	'block/beacon/power1',
	'block/beacon/deactivate',
	...range('block/respawn_anchor/charge', 3),
	'block/conduit/activate',
	'random/fizz',
	'random/pop',
	...range('block/powder_snow/break', 4),
	'ui/toast/challenge_complete',
	...range('ambient/nether/soulsand_valley/wind', 4),
	...range('block/campfire/crackle', 6),
	...range('mob/blaze/breathe', 4),
	'mob/ghast/fireball4',
	...range('item/armor/equip_generic', 6),
	// эндер-жемчуг, сердце (вид глазами), трезубец возвращается, огонь
	'mob/endermen/portal',
	'mob/endermen/portal2',
	...range('mob/warden/heartbeat_', 4),
	...range('item/trident/return', 3),
	'fire/ignite',
	'fire/fire',
	...range('random/glass', 3),
	'random/levelup',
	'random/orb',
];

fetchSounds(OUT, WAR_SOUNDS).catch((err) => {
	console.error(err);
	process.exit(1);
});
