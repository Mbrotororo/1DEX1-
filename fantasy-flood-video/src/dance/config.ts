// Настройки танцевального ролика «1DEX1 & друзья». Всё главное меняется тут.

export const DANCE_FPS = 30;
export const DANCE_DURATION_S = 30;

// Темп музыки. Вся хореография, смены сцен и вспышки привязаны к долям.
// Если ставишь свой трек — впиши его BPM и сдвиг первой сильной доли (сек).
export const BPM = 120;
export const BEAT = 60 / BPM;
export const BAR = BEAT * 4;
export const MUSIC_OFFSET = 0;
// Музыка: по умолчанию свой бит, который собирает scripts/make-beat.mjs.
// Свой трек положи в public/dance/ и впиши имя файла сюда.
export const MUSIC_FILE = 'dance/beat.wav';
export const MUSIC_VOLUME = 0.9;

// Ник в центре и его скин (public/skin.png, тонкие руки)
export const ME = {nick: '1DEX1', skin: 'skin.png', slim: true};

export type Friend = {
	nick: string;
	// путь к скину 64x64 внутри public/, например 'friends/Steve.png'.
	// Если не указан — скин рисуется кодом в цветах friend.colors.
	skin?: string;
	// true — тонкие руки (Alex), false — обычные (Steve)
	slim?: boolean;
	// цвета нарисованного скина: [кофта, штаны, волосы, кожа]
	colors?: [string, string, string, string];
};

// 10 друзей. Выходят парами: 1–2, 3–4, 5–6, 7–8, 9–10 (нечётный слева).
// Впиши свои ники, а скины положи в public/friends/ (см. README).
export const FRIENDS: Friend[] = [
	{nick: 'Friend1', colors: ['#e23b3b', '#2b2b3a', '#3a2412', '#e8b48f']},
	{nick: 'Friend2', colors: ['#2f8de8', '#e9e9ef', '#f2d36b', '#f0c3a0']},
	{nick: 'Friend3', colors: ['#25b866', '#3b3024', '#121212', '#c68c62']},
	{nick: 'Friend4', colors: ['#f2c12e', '#1d2a55', '#7a3b1b', '#e8b48f']},
	{nick: 'Friend5', colors: ['#ff7ac8', '#ffffff', '#ff4f9a', '#f4cdb0']},
	{nick: 'Friend6', colors: ['#1c1c22', '#5a5a66', '#d9d9d9', '#d9a27c']},
	{nick: 'Friend7', colors: ['#ff8a1f', '#3a3a3a', '#25160c', '#a8724c']},
	{nick: 'Friend8', colors: ['#39d6e0', '#20314a', '#ffffff', '#eab896']},
	{nick: 'Friend9', colors: ['#8e3bff', '#111111', '#c9a2ff', '#f0c3a0']},
	{nick: 'Friend10', colors: ['#ffffff', '#c23030', '#1b1b1b', '#e2a982']},
];

// Каждая пара танцует столько тактов (5 пар x 3 такта x 2 сек = 30 сек)
export const BARS_PER_PAIR = 3;
export const PAIR_DURATION = BARS_PER_PAIR * BAR;

// Палитра ролика
export const NEON = '#b45cff';
export const NEON_2 = '#ff4fd8';
export const BANNER_TOP = '#7a3cff';
export const BANNER_BOTTOM = '#2a0d6e';

export const VERTICAL = {width: 1080, height: 1920};
export const WIDE = {width: 1920, height: 1080};
