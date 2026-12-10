// Настройки новогоднего танцевального ролика «1DEX1 и друзья». Всё главное — тут.

export const DANCE_FPS = 30;
export const DANCE_DURATION_S = 90;
export const DANCE_WIDTH = 1920;
export const DANCE_HEIGHT = 1080;

// Музыка: public/dance/music.m4a — кусок трека с 27.22 по 117.22 сек.
// Сетка долей посчитана по бочке трека: 114.74 BPM, первая доля — на 0.000 с.
export const MUSIC_FILE = 'dance/music.m4a';
export const MUSIC_VOLUME = 1;
export const BEAT = 0.5229;
export const MUSIC_OFFSET = 0;

// Ключевые доли трека
export const DROP_BEAT = 8; // дроп — тут начинается полный танец
export const END_BEAT = 74; // брейк — поза тройки перед общим танцем
// Удар на ~40-й секунде: прилетают все друзья, камера отъезжает, все 9 танцуют
export const GROUP_BEAT = 76;
export const GROUP_DROP = 108; // второй дроп внутри общего танца
// ~60.7 с: все телепортируются на новогодний спавн HolyWorld, к ним
// присоединяются ещё 4 ютубера
export const SPAWN_BEAT = 116;
export const FINAL_BEAT = 168; // общая финальная поза; на 170–171 в треке тишина
// Смены пар друзей (доли). 20 долей ≈ 10.5 сек.
export const PAIR_BEATS = [0, 20, 40, 60];
// Пока танцует третья пара, вместо логотипа HolyWorld стоит ПК
export const PC_FROM_BEAT = 40;
export const PC_TO_BEAT = 60;

export const beatTime = (beat: number) => MUSIC_OFFSET + beat * BEAT;

export type Title = {
	name: string;
	// цвета градиента слева направо (сняты с картинки титулов)
	colors: string[];
};

export const TITLES = {
	CASHFLOW: {name: 'CASHFLOW', colors: ['#1ced6b', '#57f541', '#a8f51d']},
	EXPHUNTER: {name: 'EXPHUNTER', colors: ['#16ed1b', '#16f04f', '#17ef89']},
	GLADIATOR: {name: 'GLADIATOR', colors: ['#e10e0d', '#e23c14', '#ec6a13']},
	NO_LIFE: {name: 'NO LIFE', colors: ['#2f8cff', '#1a3cf0', '#0f72e4']},
	RICH_MAN: {name: 'RICH MAN', colors: ['#f5f71b', '#f3c31a', '#ef9a1b']},
	BOSS_SLAYER: {name: 'BOSS SLAYER', colors: ['#e60a7c', '#b009b0', '#7609e0']},
	TOP_ONE: {name: 'TOP ONE', colors: ['#25e6f0', '#7f7ef3', '#e410e6']},
	KILLER: {name: 'KILLER', colors: ['#e40c56', '#e10b29', '#e30a0d']},
	OLIGARCH: {name: 'OLIGARCH', colors: ['#df3119', '#ba1090', '#dd0f80']},
	ETERNAL: {name: 'ETERNAL', colors: ['#17ee52', '#15f087', '#19ee88']},
	EGGHUNTER: {name: 'EGGHUNTER', colors: ['#950ae6', '#be0ce7', '#e60c85']},
} satisfies Record<string, Title>;

export type Dancer = {
	// для себя: ник и канал, на экран не выводится
	nick: string;
	// скин 64x64 внутри public/
	skin: string;
	// true — тонкие руки (Alex), false — обычные (Steve)
	slim: boolean;
};

// Ты — всегда в центре.
export const ME: Dancer = {nick: '1DEX1', skin: 'skin.png', slim: true};

// 8 друзей, выходят парами: [слева, справа]. Скины — оригинальные файлы
// 64×64 в public/dance/friends/ (у SMYRF тонкие руки — slim).
export const PAIRS: [Dancer, Dancer][] = [
	[
		{nick: '_3AKO_ (Zako)', skin: 'dance/friends/zako.png', slim: false},
		{nick: 'Нефор', skin: 'dance/friends/nefor.png', slim: false},
	],
	[
		{nick: 'BAIN', skin: 'dance/friends/bain.png', slim: false},
		{nick: 'Древчик', skin: 'dance/friends/drevchik.png', slim: false},
	],
	[
		{nick: 'Васаби', skin: 'dance/friends/vasabi.png', slim: false},
		{nick: 'Дедлонели', skin: 'dance/friends/deadlonely.png', slim: false},
	],
	[
		{nick: 'Bloodu455', skin: 'dance/friends/bloodu455.png', slim: false},
		{nick: 'SMYRF', skin: 'dance/friends/smyrf.png', slim: true},
	],
];

// Ещё 4 ютубера — появляются на спавне. Ники для себя, на экран не выводятся.
export const NEW_FRIENDS: Dancer[] = [
	{nick: 'Ютубер 1', skin: 'dance/friends/new1.png', slim: true},
	{nick: 'Ютубер 2', skin: 'dance/friends/new2.png', slim: true},
	{nick: 'Ютубер 3', skin: 'dance/friends/new3.png', slim: false},
	{nick: 'Ютубер 4', skin: 'dance/friends/new4.png', slim: true},
];

// Новогодние шапки на всех танцорах
export const SANTA_HATS = true;

// Расстановка: я по центру чуть впереди, друзья по бокам
export const SLOT_X = 1.75;
export const SLOT_Z = -0.55;

// Общий танец: места друзей [слева, справа] по парам. Пары 1–2 — в первом ряду
// со мной (дугой), пары 3–4 — во втором ряду, в просветах между первым.
export const GROUP_SPOTS: [[number, number], [number, number]][] = [
	[[-2.3, -0.3], [2.3, -0.3]],
	[[-4.6, -0.95], [4.6, -0.95]],
	[[-3.45, -2.5], [3.45, -2.5]],
	[[-1.15, -2.0], [1.15, -2.0]],
];

// Спавн: 13 человек в два ряда. Первый ряд — я, пары 1–2 и новые 1–2,
// второй ряд в просветах — пары 3–4 и новые 3–4.
export const SPAWN_SPOTS: [[number, number], [number, number]][] = [
	[[-2.2, -0.2], [2.2, -0.2]],
	[[-4.4, -0.7], [4.4, -0.7]],
	[[-3.3, -2.3], [3.3, -2.3]],
	[[-1.1, -1.9], [1.1, -1.9]],
];
export const SPAWN_SPOTS_NEW: [number, number][] = [
	[-6.6, -1.4],
	[6.6, -1.4],
	[-5.5, -2.9],
	[5.5, -2.9],
];
