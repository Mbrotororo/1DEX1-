import {HOLYWORLD, PLAYERS, armorFor, type FighterDef, type Team, type WeaponId} from '../roster';
import type {ArmorSet} from '../armor';
import NICKS from './army.json';

// Армии третьей части: 50 HolyWorld против 100 FunTime (Кислота и 1DEX1 —
// сверх счёта). HolyWorld — Bloodu, 7 скинов от 1DEX1 и 42 игрока, пришедших
// на колокол.
// FunTime — 11 игроков, выживших в первой части, и 89 новых из Разлома.
// Скины — скины реальных игроков Minecraft: npm run war:skins качает их по никам
// из army.json в public/war/players/ (в репозиторий не кладутся). Погибших в
// первых двух частях в армиях нет, чтобы их не узнали в толпе.

type Kit = [right: WeaponId | undefined, left: WeaponId | undefined, kind: ArmorSet['kind'], parts: string];

// HolyWorld: щиты для стены на тропе, лучники для залпа по парашютам,
// трезубцы для боя у пруда
const HW_KITS: Kit[] = [
	['netherite_sword', 'shield', 'netherite', 'clb'],
	[undefined, 'bow', 'iron', 'cl'],
	['trident', undefined, 'diamond', 'clb'],
	['netherite_sword', undefined, 'diamond', 'cl'],
	['netherite_axe', 'shield', 'iron', 'clb'],
	[undefined, 'bow', 'diamond', 'cb'],
	['mace', undefined, 'netherite', 'clb'],
];
const FT_KITS: Kit[] = [
	['netherite_sword', undefined, 'netherite', 'clb'],
	['netherite_axe', undefined, 'iron', 'cl'],
	['trident', undefined, 'diamond', 'clb'],
	['netherite_sword', 'shield', 'iron', 'clb'],
	['mace', undefined, 'netherite', 'cl'],
	[undefined, 'bow', 'iron', 'cb'],
	['netherite_sword', undefined, 'diamond', 'cb'],
	['netherite_axe', undefined, 'netherite', 'clb'],
];

const crowd = (list: [string, boolean][], team: Team, kits: Kit[], dir = 'war/players', from = 0): FighterDef[] =>
	list.map(([nick, slim], i) => {
		const [right, left, kind, parts] = kits[(from + i) % kits.length];
		return {id: `p3_${nick.toLowerCase()}`, team, skin: `${dir}/${nick}.png`, slim, right, left, armor: armorFor(kind, parts, team)};
	});

// семь скинов HolyWorld прислал 1DEX1 — они стоят в первом ряду рядом с Bloodu
// (public/war/players/sent, в репозиторий не кладутся)
const SENT: [string, boolean][] = [
	['hw1', false],
	['hw2', true],
	['hw3', true],
	['hw4', true],
	['hw5', false],
	['hw6', true],
	['hw7', false],
];

// выжившие в первой части игроки FunTime
const FT_VETERANS = ['blaze', 'frost', 'fury', 'ghost', 'joker', 'knight', 'psycho', 'reaper', 'samurai', 'spartan', 'titan'];

export const P3_NICKS = NICKS as {hw: [string, boolean][]; ft: [string, boolean][]};
export const P3_HOLYWORLD: FighterDef[] = [
	HOLYWORLD.find((f) => f.id === 'bloodu')!,
	...crowd(SENT, 'hw', HW_KITS, 'war/players/sent'),
	...crowd(P3_NICKS.hw, 'hw', HW_KITS, 'war/players', SENT.length),
];
export const P3_FUNTIME: FighterDef[] = [...PLAYERS.filter((f) => FT_VETERANS.includes(f.id)), ...crowd(P3_NICKS.ft, 'ft', FT_KITS)];
export const P3_ARMY: FighterDef[] = [...P3_HOLYWORLD, ...P3_FUNTIME];
