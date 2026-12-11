// Боевые звуки Minecraft для фильма «Война серверов» — скачиваются с серверов
// Mojang в public/sounds/ (в репозиторий не кладём, это ассеты Mojang).
//
// Запуск: npm run war:sounds
import {spawnSync} from 'node:child_process';
import {existsSync, mkdirSync} from 'node:fs';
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
	'random/splash',
	'liquid/splash',
	'liquid/splash2',
	'random/fuse',
	'random/levelup',
	'random/orb',
	// начало фильма: звонок, двери, ужин, бар, кони
	'note/pling',
	'note/bell',
	'note/harp',
	'note/bass',
	'random/door_open',
	'random/door_close',
	...range('block/wooden_door/open', 2),
	...range('block/wooden_door/close', 3),
	...range('random/eat', 3),
	'random/drink',
	'random/burp',
	'random/click',
	...range('item/bottle/drink_honey', 3),
	...range('item/bottle/fill', 4),
	...range('step/wood', 6),
	...range('step/stone', 6),
	...range('step/cloth', 4),
	...range('mob/horse/gallop', 4),
	...range('mob/horse/soft', 6),
	...range('mob/horse/idle', 3),
	...range('mob/horse/breathe', 3),
	'mob/horse/angry1',
	'mob/horse/jump',
	'mob/horse/land',
	'mob/horse/leather',
	...range('block/lantern/place', 3),
	'block/bell/bell_use01',
	...range('ambient/cave/cave', 3),
	// третья часть: якорь, сундук, люк в подвал, звон в ушах после взрыва
	...range('block/respawn_anchor/deplete', 2),
	...range('block/respawn_anchor/set_spawn', 3),
	...range('block/respawn_anchor/ambient', 3),
	'block/chest/open',
	...range('block/chest/close', 3),
	...range('block/wooden_trapdoor/open', 5),
	...range('block/wooden_trapdoor/close', 3),
	...range('step/ladder', 5),
	...range('random/explode', 4),
	'block/beacon/ambient',
];

// звон в ушах после взрыва (третья часть) — не звук игры, собираем сами через ffmpeg
const makeRing = () => {
	const out = join(OUT, 'custom', 'ring.ogg');
	if (existsSync(out)) return;
	mkdirSync(dirname(out), {recursive: true});
	const r = spawnSync(
		'ffmpeg',
		[
			'-y',
			'-loglevel',
			'error',
			'-f',
			'lavfi',
			'-i',
			'sine=frequency=5200:duration=9',
			'-f',
			'lavfi',
			'-i',
			'sine=frequency=7350:duration=9',
			'-filter_complex',
			'[0][1]amix=inputs=2:weights=1 0.35,afade=t=in:d=0.05,afade=t=out:st=2:d=7,volume=0.5',
			'-c:a',
			'libvorbis',
			out,
		],
		{stdio: 'inherit'},
	);
	if (r.status !== 0) console.warn('ffmpeg не нашёлся: звона в ушах не будет');
};
makeRing();

fetchSounds(OUT, WAR_SOUNDS).catch((err) => {
	console.error(err);
	process.exit(1);
});
