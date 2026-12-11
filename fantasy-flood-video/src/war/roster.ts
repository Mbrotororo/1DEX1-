import type {ArmorSet} from './armor';

// Состав сторон: скины, оружие, броня.

export type WeaponId =
	| 'goated'
	| 'ice_scythe'
	| 'bone_scythe'
	| 'dark_scythe'
	| 'blood_sword'
	| 'red_sword'
	| 'battle_axe'
	| 'katana'
	| 'sickle_a'
	| 'sickle_b'
	| 'flame_sword'
	| 'diamond_long'
	| 'void_sword'
	| 'rune_hammer'
	| 'fire_axe'
	| 'trident_blue'
	| 'spear_gold'
	| 'great_axe'
	| 'netherite_sword'
	| 'netherite_axe'
	| 'mace'
	| 'trident'
	| 'bow'
	| 'shield'
	// начало фильма: кинжал Дедлонели, кружка пива, телефон, жареная курица
	| 'dagger'
	| 'mug'
	| 'phone'
	| 'chicken'
	| 'bread'
	// тотем бессмертия в руке (Аквыч)
	| 'totem';

export type WeaponDef = {length: number; grip: number; reach?: number; aura?: string; image?: boolean; thick?: number; kind: 'blade' | 'heavy' | 'pole' | 'bow' | 'shield'};

// length — длина в пикселях скина (рост бойца 32), grip — где хват (доля от низа),
// thick — толщина объёмной головы у тяжёлого оружия из картинок.
// Ванильные предметы и модели игры (items.ts) имеют свой размер: для них reach —
// расстояние от кулака до острия в пикселях скина.
export const WEAPONS: Record<WeaponId, WeaponDef> = {
	goated: {length: 23, grip: 0.13, aura: '#3dffc8', image: true, kind: 'blade'},
	ice_scythe: {length: 27, grip: 0.1, aura: '#7fd8ff', image: true, kind: 'pole'},
	bone_scythe: {length: 27, grip: 0.1, aura: '#ffb35c', image: true, kind: 'pole'},
	dark_scythe: {length: 25, grip: 0.1, aura: '#c58cff', image: true, kind: 'pole'},
	blood_sword: {length: 21, grip: 0.14, aura: '#ff3040', image: true, kind: 'blade'},
	red_sword: {length: 19, grip: 0.14, aura: '#ff6a4a', image: true, kind: 'blade'},
	battle_axe: {length: 20, grip: 0.12, image: true, thick: 3, kind: 'heavy'},
	katana: {length: 22, grip: 0.12, aura: '#ffe08a', image: true, kind: 'blade'},
	sickle_a: {length: 15, grip: 0.12, aura: '#b56cff', image: true, kind: 'blade'},
	sickle_b: {length: 15, grip: 0.12, aura: '#d58cff', image: true, kind: 'blade'},
	flame_sword: {length: 22, grip: 0.12, aura: '#ff8a2a', image: true, kind: 'blade'},
	diamond_long: {length: 21, grip: 0.12, aura: '#6ff6ff', image: true, kind: 'blade'},
	void_sword: {length: 21, grip: 0.12, aura: '#b14cff', image: true, kind: 'blade'},
	rune_hammer: {length: 23, grip: 0.08, aura: '#5fe3ff', image: true, thick: 5, kind: 'heavy'},
	fire_axe: {length: 19, grip: 0.1, aura: '#ff7a1a', image: true, thick: 3, kind: 'heavy'},
	trident_blue: {length: 32, grip: 0.28, reach: 22.3, aura: '#5fb8ff', kind: 'pole'},
	spear_gold: {length: 30, grip: 0.3, aura: '#ffd25a', image: true, kind: 'pole'},
	great_axe: {length: 21, grip: 0.1, image: true, thick: 3, kind: 'heavy'},
	netherite_sword: {length: 19, grip: 0.14, reach: 21, kind: 'blade'},
	netherite_axe: {length: 18, grip: 0.1, reach: 14.8, kind: 'heavy'},
	mace: {length: 20, grip: 0.15, reach: 18.5, kind: 'heavy'},
	trident: {length: 32, grip: 0.28, reach: 22.3, kind: 'pole'},
	bow: {length: 17, grip: 0.5, kind: 'bow'},
	shield: {length: 21, grip: 0.5, kind: 'shield'},
	dagger: {length: 12, grip: 0.2, reach: 10.5, kind: 'blade'},
	mug: {length: 8, grip: 0.5, reach: 5, kind: 'shield'},
	phone: {length: 8, grip: 0.3, reach: 6, kind: 'shield'},
	chicken: {length: 10, grip: 0.3, reach: 7, kind: 'blade'},
	bread: {length: 10, grip: 0.3, reach: 7, kind: 'shield'},
	totem: {length: 10, grip: 0.1, reach: 8, kind: 'shield'},
};

// Как предмет лежит в кулаке. Рукоять всегда проходит сквозь кулак, а плоскость
// клинка смотрит вбок (как у предметов в руке в Minecraft): лезвие топора, косы
// и молота — вперёд по ходу удара. Лук — тетивой к себе. Щит — лицом вперёд.
export const spinFor = (def: WeaponDef) => (def.kind === 'bow' ? Math.PI / 2 : def.kind === 'shield' ? 0 : -Math.PI / 2);

export type Team = 'hw' | 'ft';

export type FighterDef = {
	id: string;
	team: Team;
	skin: string; // путь в public/
	slim: boolean;
	right?: WeaponId;
	left?: WeaponId;
	armor: ArmorSet;
	enchant?: boolean; // блеск зачарования на оружии
	scale?: number;
};

// Отделка брони — цвет команды: золото HolyWorld, красный FunTime
const HW = '#ffb52e';
const FT = '#e3263a';
const A = (kind: ArmorSet['kind'], parts: string, team: Team, enchanted = false): ArmorSet => ({
	kind,
	chest: parts.includes('c'),
	legs: parts.includes('l'),
	boots: parts.includes('b'),
	enchanted,
	trim: team === 'hw' ? HW : FT,
});

export const armorFor = A;

export const HOLYWORLD: FighterDef[] = [
	{id: 'me', team: 'hw', skin: 'skin.png', slim: true, right: 'goated', armor: A('netherite', 'clb', 'hw', true)},
	{id: 'nefor', team: 'hw', skin: 'dance/friends/nefor.png', slim: false, right: 'ice_scythe', armor: A('diamond', 'clb', 'hw', true)},
	{id: 'zako', team: 'hw', skin: 'dance/friends/zako.png', slim: false, right: 'katana', armor: A('iron', 'cb', 'hw')},
	{id: 'bain', team: 'hw', skin: 'dance/friends/bain.png', slim: false, right: 'battle_axe', left: 'shield', armor: A('netherite', 'clb', 'hw')},
	{id: 'drevchik', team: 'hw', skin: 'dance/friends/drevchik.png', slim: false, right: 'trident_blue', armor: A('diamond', 'cl', 'hw')},
	{id: 'vasabi', team: 'hw', skin: 'dance/friends/vasabi.png', slim: false, right: 'flame_sword', armor: A('iron', 'clb', 'hw')},
	{id: 'deadlonely', team: 'hw', skin: 'dance/friends/deadlonely.png', slim: false, right: 'sickle_a', left: 'sickle_b', armor: A('netherite', 'cb', 'hw')},
	{id: 'bloodu', team: 'hw', skin: 'dance/friends/bloodu455.png', slim: false, right: 'blood_sword', left: 'red_sword', armor: A('diamond', 'c', 'hw')},
	{id: 'smyrf', team: 'hw', skin: 'dance/friends/smyrf.png', slim: true, left: 'bow', armor: A('iron', 'cl', 'hw')},
	{id: 'new1', team: 'hw', skin: 'dance/friends/new1.png', slim: true, right: 'diamond_long', armor: A('diamond', 'cl', 'hw')},
	{id: 'new2', team: 'hw', skin: 'dance/friends/new2.png', slim: true, right: 'great_axe', armor: A('netherite', 'clb', 'hw')},
	{id: 'new3', team: 'hw', skin: 'dance/friends/new3.png', slim: false, right: 'spear_gold', armor: A('iron', 'clb', 'hw')},
	{id: 'new4', team: 'hw', skin: 'dance/friends/new4.png', slim: true, right: 'dark_scythe', armor: A('diamond', 'cb', 'hw')},
];

export const FUNTIME: FighterDef[] = [
	{id: 'pioner', team: 'ft', skin: 'war/funtime/pioner.png', slim: false, right: 'bone_scythe', armor: A('netherite', 'clb', 'ft', true), scale: 1.04},
	{id: 'akvych', team: 'ft', skin: 'war/funtime/akvych.png', slim: false, right: 'mace', armor: A('netherite', 'clb', 'ft', true), enchant: true, scale: 1.04},
	{id: 'grin', team: 'ft', skin: 'war/funtime/grin.png', slim: false, right: 'void_sword', armor: A('diamond', 'cl', 'ft')},
	{id: 'plaid', team: 'ft', skin: 'war/funtime/plaid.png', slim: true, right: 'trident', armor: A('iron', 'cl', 'ft')},
	{id: 'zombie', team: 'ft', skin: 'war/funtime/zombie.png', slim: false, right: 'netherite_sword', armor: A('iron', 'clb', 'ft')},
	{id: 'leopard', team: 'ft', skin: 'war/funtime/leopard.png', slim: false, right: 'fire_axe', armor: A('netherite', 'cl', 'ft')},
	{id: 'chef', team: 'ft', skin: 'war/funtime/chef.png', slim: false, right: 'rune_hammer', armor: A('diamond', 'lb', 'ft')},
	{id: 'halfzombie', team: 'ft', skin: 'war/funtime/halfzombie.png', slim: false, right: 'netherite_sword', armor: A('netherite', 'clb', 'ft')},
];

// Ютуберы Аквыча: скины реальных игроков (npm run war:skins качает их в
// public/war/players). Вместе с восемью главными FunTime их 26 — вдвое больше
// HolyWorld. Оружие и броня — вперемешку, легендарное только у главных.
type P = [nick: string, slim: boolean, right: WeaponId | undefined, left: WeaponId | undefined, kind: ArmorSet['kind'], parts: string];
const PLAYER_LIST: P[] = [
	['Assassin', false, 'netherite_sword', undefined, 'netherite', 'clb'],
	['blaze', true, 'trident', undefined, 'diamond', 'cl'],
	['Cyber', false, 'netherite_axe', undefined, 'netherite', 'clb'],
	['Frost', true, 'netherite_sword', undefined, 'diamond', 'clb'],
	['Fury', true, undefined, 'bow', 'iron', 'cl'],
	['Ghost', false, 'netherite_sword', undefined, 'iron', 'clb'],
	['joker', true, 'mace', undefined, 'netherite', 'cl'],
	['Knight', false, 'netherite_sword', 'shield', 'iron', 'clb'],
	['Mercenary', false, 'netherite_axe', undefined, 'netherite', 'cb'],
	['Psycho', false, 'netherite_sword', undefined, 'diamond', 'cl'],
	['Raider', true, 'trident', undefined, 'iron', 'cl'],
	['Reaper', false, 'netherite_axe', undefined, 'netherite', 'clb'],
	['Ronin', false, 'netherite_sword', undefined, 'iron', 'cb'],
	['Samurai', false, 'netherite_sword', undefined, 'netherite', 'clb'],
	['Spartan', false, 'trident', undefined, 'iron', 'clb'],
	['Titan', true, 'mace', undefined, 'netherite', 'clb'],
	['Toxik', false, 'netherite_sword', undefined, 'diamond', 'cb'],
	['Wolf', false, 'netherite_axe', undefined, 'iron', 'cl'],
];
export const PLAYERS: FighterDef[] = PLAYER_LIST.map(([nick, slim, right, left, kind, parts]) => ({
	id: nick.toLowerCase(),
	team: 'ft' as const,
	skin: `war/players/${nick}.png`,
	slim,
	right,
	left,
	armor: A(kind, parts, 'ft'),
}));

// Начало фильма: герои дома и в баре — без брони и оружия; Кислота (скин прислал
// 1DEX1, public/war/intro — в репозиторий не кладём)
const NO_ARMOR: ArmorSet = {kind: 'iron'};
const casual = (id: string): FighterDef => {
	const d = HOLYWORLD.find((f) => f.id === id)!;
	return {...d, id: `${id}_home`, right: undefined, left: undefined, armor: NO_ARMOR};
};
export const INTRO_CAST: FighterDef[] = [casual('me'), casual('nefor'), casual('zako'), casual('deadlonely'), {id: 'kislota', team: 'ft', skin: 'war/intro/kislota.png', slim: false, armor: NO_ARMOR}];

export const ALL_FIGHTERS: FighterDef[] = [...HOLYWORLD, ...FUNTIME, ...PLAYERS, ...INTRO_CAST];
