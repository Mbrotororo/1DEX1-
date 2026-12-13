// Сценарий второго ролика «Какой сервер лучше»: клипы речи по порядку.
// Клип = один кусок текста, который 1DEX1 записывает одним файлом (имя файла = id клипа,
// public/video2/voice/<id>.wav — в репозиторий не кладём). Всё остальное — жесты, камера,
// свет, оценки, вставки — привязано к клипу метками времени:
//   число 0..1 — доля речи клипа (0 — первое слово, 1 — последнее);
//   {s: n}     — n секунд от начала речи (отрицательное — до первого слова);
//   {e: n}     — n секунд от конца речи.
// Поэтому, когда придёт голос, достаточно узнать длительность каждого файла — анимация
// сама растянется под запись.

export type At = number | {s: number} | {e: number};

export type GestId =
	| 'open' // развести руки
	| 'openSmall'
	| 'point' // показать рукой на доску
	| 'self' // на себя
	| 'count' // загибать пальцы: n ударов ладонью о ладонь
	| 'shrug'
	| 'facepalm'
	| 'headHold' // схватиться за голову
	| 'laugh'
	| 'drum' // барабанить пальцами по столу
	| 'leanIn' // наклониться к микрофону
	| 'leanBack' // откинуться на спинку
	| 'whistle' // присвистнуть: голова назад
	| 'wave'
	| 'lamp' // щёлкнуть лампой
	| 'mic' // подтянуть микрофон
	| 'showE' // взять изумруд и показать в камеру
	| 'showC' // взять уголь и показать в камеру
	| 'nod'
	| 'no'
	| 'think'
	| 'chop' // ребром ладони по столу
	| 'fist' // кулаком по столу
	| 'lookAround' // оглянуться по сторонам
	| 'down' // показать пальцем вниз, на комментарии
	| 'present' // (стоя) показать на лист
	| 'tap' // (стоя) постучать пальцем по листу
	| 'sweep' // (стоя) провести рукой вдоль рядов
	| 'winner'; // (стоя) показать на победителя

export type ShotId = 'dark' | 'med' | 'close' | 'side' | 'wide' | 'low' | 'ots' | 'board' | 'cells' | 'sheet' | 'desk' | 'bmed' | 'bclose' | 'bwide' | 'top';
export type LookId = 'cam' | 'board' | 'sheet0' | 'sheet1' | 'sheet2' | 'laptop' | 'lamp' | 'tray' | 'down' | 'left' | 'right' | 'up';
export type InsertId = 'anarchy' | 'hwSpawn' | 'case' | 'rift' | 'buyer' | 'clones' | 'youtuber' | 'rilliki' | 'siege' | 'wedding' | 'wipe' | 'cheater';

export type Cue =
	| {k: 'g'; at: At; g: GestId; dur?: number; n?: number; s?: number}
	| {k: 'cam'; at: At; shot: ShotId; s?: number}
	| {k: 'look'; at: At; to: LookId}
	| {k: 'score'; at: At; server: number; cell: number}
	| {k: 'insert'; at: At; to: At; id: InsertId}
	| {k: 'walk'; at: At; to: 'board' | 'seat'; s?: number}
	| {k: 'squint'; at: At; to: At}
	| {k: 'light'; at: At; set: Partial<LightSet>; fade?: number};

// свет: числа 0..1
export type LightSet = {neon: number; lamp: number; screen: number; sheet: number}; // sheet: -1 — все листы ровно, 0..2 — подсвечен один, 3 — все ярко

export type Clip = {
	id: string;
	text: string;
	pre?: number; // тишина до речи, с
	post?: number; // тишина после речи, с
	stance: 'desk' | 'board'; // где ведущий к началу клипа
	sheet?: number; // о каком сервере речь (подсветка листа)
	cues: Cue[];
};

// Оценки: что 1DEX1 кладёт в ячейки. Пока это заглушки — 1DEX1 решает сам и присылает список.
// Порядок ячеек: онлайн, экономика, донат, режимы, атмосфера.
export type Mark = 'emerald' | 'coal';
const E: Mark = 'emerald';
const C: Mark = 'coal';
// теория про читеров (8:40) — про этот сервер: 0 HolyWorld, 1 FunTime, 2 ReallyWorld
export const THEORY_SERVER = 2;

export const SCORES: Record<'hw' | 'ft' | 'rw', Mark[]> = {hw: [E, E, C, E, E], ft: [E, E, C, E, C], rw: [E, E, C, E, C]};
export const SERVER_KEYS = ['hw', 'ft', 'rw'] as const;
export const totals = () => SERVER_KEYS.map((k) => SCORES[k].filter((m) => m === 'emerald').length);
export const winner = () => {
	const t = totals();
	return t.indexOf(Math.max(...t));
};

const g = (at: At, gest: GestId, o: {dur?: number; n?: number; s?: number} = {}): Cue => ({k: 'g', at, g: gest, ...o});
const cam = (at: At, shot: ShotId, s?: number): Cue => ({k: 'cam', at, shot, s});
const look = (at: At, to: LookId): Cue => ({k: 'look', at, to});
const score = (at: At, server: number, cell: number): Cue => ({k: 'score', at, server, cell});
const insert = (at: At, to: At, id: InsertId): Cue => ({k: 'insert', at, to, id});

export const CLIPS: Clip[] = [
	// ------------------------------------------------------------ 0:00 холодное начало
	{
		id: 'open-a',
		pre: 4.2,
		post: 0.3,
		stance: 'desk',
		text: 'Каждый день мне в комменты пишут одно и то же: «1DEX1, а какой сервер лучше — HolyWorld, FunTime или ReallyWorld?»',
		cues: [
			{k: 'light', at: {s: -4.2}, set: {neon: 0, lamp: 0, screen: 1, sheet: -1}, fade: 0},
			cam({s: -4.2}, 'dark'),
			look({s: -4.2}, 'laptop'),
			look({s: -2.9}, 'lamp'),
			g({s: -2.7}, 'lamp'),
			{k: 'light', at: {s: -1.75}, set: {lamp: 1}, fade: 0.08},
			{k: 'light', at: {s: -1.55}, set: {neon: 1}, fade: 0.7},
			cam({s: -1.72}, 'med'),
			look({s: -1.3}, 'cam'),
			g({s: -1.15}, 'mic'),
			g(0.02, 'leanIn', {dur: 1.6}),
			g(0.4, 'openSmall'),
			cam(0.5, 'close'),
			g(0.68, 'count', {n: 3}),
			cam(0.86, 'ots'),
			look(0.88, 'board'),
		],
	},
	{
		id: 'open-b',
		post: 0.5,
		stance: 'desk',
		text: 'Короче, я устал отвечать по одному. Сегодня разберу все три. Честно, без рекламы, по пунктам. И да, сразу скажу: я играю на HolyWorld. Но поблажек ему не будет. Погнали.',
		cues: [cam(0, 'med'), look(0, 'cam'), g(0.03, 'shrug'), g(0.22, 'point'), g(0.38, 'chop'), cam(0.52, 'side'), g(0.6, 'self'), g(0.78, 'no'), cam(0.86, 'low'), g(0.93, 'fist')],
	},
	// ------------------------------------------------------------ 0:35 анархия и правила
	{
		id: 'rules-a',
		post: 0.3,
		stance: 'desk',
		text: 'Для тех, кто не в теме: все три сервера — это анархия. Тут можно грабить, ломать чужие базы, убивать — почти без правил. Читы и баги, конечно, бан.',
		cues: [cam(0, 'close'), g(0.05, 'openSmall'), insert(0.3, 0.8, 'anarchy'), cam(0.8, 'med'), g(0.88, 'chop')],
	},
	{
		id: 'rules-b',
		post: 0.6,
		stance: 'desk',
		text: 'Оцениваем по пяти пунктам: онлайн, экономика, донат, режимы и атмосфера. Хорошо — кладу изумруд. Плохо — уголь. В конце считаем. Всё по-честному.',
		cues: [
			{k: 'light', at: 0, set: {sheet: 3}, fade: 0.5},
			cam(0, 'ots'),
			look(0, 'board'),
			g(0.02, 'point', {dur: 2.4}),
			cam(0.2, 'board'),
			cam(0.45, 'med'),
			look(0.45, 'cam'),
			g(0.47, 'showE', {dur: 2.2}),
			g(0.66, 'showC', {dur: 2.0}),
			cam(0.84, 'close'),
			g(0.9, 'open'),
			{k: 'light', at: 0.98, set: {sheet: -1}, fade: 0.6},
		],
	},
	// ------------------------------------------------------------ 1:20 HolyWorld
	{
		id: 'hw-intro',
		post: 0.4,
		stance: 'desk',
		sheet: 0,
		text: 'Начнём с моего родного — HolyWorld. Заходишь через хаб, и там выбираешь ветку: есть Лайт, Прайм и Классик анархия, а ещё Альфа СМП. Версии — 1.16.5 и новые, 1.20 и выше, так что играть можно хоть на старой, хоть на свежей.',
		cues: [
			cam(0, 'wide'),
			look(0.01, 'sheet0'),
			g(0.02, 'point', {dur: 1.8}),
			insert(0.16, 0.56, 'hwSpawn'),
			cam(0.56, 'med'),
			look(0.56, 'cam'),
			g(0.6, 'count', {n: 2}),
			cam(0.74, 'wide'),
			{k: 'walk', at: 0.76, to: 'board', s: 0},
		],
	},
	{
		id: 'hw-online',
		pre: 0.5,
		post: 0.5,
		stance: 'board',
		sheet: 0,
		text: 'Онлайн. По мониторингам там обычно несколько тысяч человек, вечером больше. […как ощущается — всегда есть с кем подраться?] Изумруд.',
		cues: [cam({s: -0.5}, 'bmed'), g(0.05, 'present'), g(0.35, 'open'), cam(0.5, 'bclose'), g(0.6, 'nod'), score(0.96, 0, 0)],
	},
	{
		id: 'hw-economy',
		post: 0.5,
		stance: 'board',
		sheet: 0,
		text: 'Экономика. […как зарабатываешь, что дорого, легко ли новичку подняться]. [изумруд/уголь].',
		cues: [cam(0, 'bwide'), g(0.1, 'count', {n: 3}), cam(0.5, 'bmed'), g(0.55, 'shrug'), score(0.95, 0, 1)],
	},
	{
		id: 'hw-donate',
		post: 0.5,
		stance: 'board',
		sheet: 0,
		text: 'Донат. Привилегии есть, самые дешёвые — от пары сотен рублей. Плюс кейсы, койны, бустеры. […мешает ли донат честной игре, по-твоему]. [изумруд/уголь].',
		cues: [cam(0, 'bclose'), g(0.08, 'openSmall'), insert(0.22, 0.5, 'case'), cam(0.5, 'bmed'), g(0.6, 'think'), score(0.96, 0, 2)],
	},
	{
		id: 'hw-modes',
		post: 0.5,
		stance: 'board',
		sheet: 0,
		text: 'Режимы. Несколько веток анархии плюс СМП — выбор нормальный. […что из этого любишь]. [изумруд/уголь].',
		cues: [cam(0, 'bmed'), g(0.1, 'count', {n: 2}), cam(0.45, 'bclose'), g(0.55, 'open'), score(0.95, 0, 3)],
	},
	{
		id: 'hw-vibe',
		post: 0.5,
		stance: 'board',
		sheet: 0,
		text: 'И атмосфера. Тут я, честно, предвзят — у меня тут друзья, ютуберы, вся наша движуха. […что больше всего нравится]. Изумруд.',
		cues: [cam(0, 'bclose'), g(0.12, 'self'), g(0.35, 'open'), cam(0.55, 'bmed'), g(0.65, 'laugh'), score(0.96, 0, 4)],
	},
	{
		id: 'hw-fix',
		post: 0.6,
		stance: 'board',
		sheet: 0,
		text: '[…одна вещь, которую HolyWorld стоило бы улучшить — честно, чтобы не было «рекламы»].',
		cues: [cam(0, 'bwide'), g(0.1, 'think'), g(0.5, 'chop'), cam(0.6, 'bmed'), g(0.85, 'shrug')],
	},
	// ------------------------------------------------------------ 3:50 FunTime
	{
		id: 'ft-intro',
		pre: 0.8,
		post: 0.4,
		stance: 'board',
		sheet: 1,
		text: 'Дальше — FunTime. Вы знаете, у нас с ними… сложная история. Целый фильм про это сняли. Но я обещал честно. Режимы: анархия, гриферское выживание и скайблок, но все сидят, конечно, на анархии.',
		cues: [
			cam({s: -0.8}, 'bclose'),
			look({s: -0.8}, 'sheet1'),
			{k: 'squint', at: {s: -0.6}, to: 0.2},
			look(0.14, 'cam'),
			g(0.2, 'shrug'),
			insert(0.3, 0.6, 'rift'),
			{k: 'walk', at: 0.32, to: 'seat', s: 1},
			cam(0.6, 'med'),
			g(0.62, 'fist'),
			g(0.75, 'count', {n: 3}),
			cam(0.86, 'side'),
		],
	},
	{
		id: 'ft-online',
		post: 0.4,
		stance: 'desk',
		sheet: 1,
		text: 'Онлайн. Тут без вопросов — по мониторингам у них тысяч семь-девять человек, а в Дискорде больше ста тридцати пяти тысяч. Это огромно. Изумруд, даже спорить не буду.',
		cues: [cam(0, 'med'), g(0.03, 'whistle'), g(0.3, 'open'), cam(0.5, 'close'), g(0.62, 'leanBack', {dur: 1.4}), score(0.82, 1, 0), cam({e: 0.1}, 'low')],
	},
	{
		id: 'ft-economy',
		post: 0.4,
		stance: 'desk',
		sheet: 1,
		text: 'Экономика. Там есть скупщик — продаёшь ему ресурсы, есть данжи, бесплатные кейсы и промокоды. Многие на этом нормально поднимаются. […твоё мнение]. [изумруд/уголь].',
		cues: [cam(0, 'side'), g(0.05, 'openSmall'), insert(0.12, 0.4, 'buyer'), cam(0.4, 'med'), g(0.45, 'count', {n: 3}), cam(0.7, 'close'), g(0.75, 'think'), score(0.96, 1, 1)],
	},
	{
		id: 'ft-donate',
		post: 0.4,
		stance: 'desk',
		sheet: 1,
		text: 'Донат. Привилегии, кейсы, платный разбан и размут. […как тебе]. [изумруд/уголь].',
		cues: [cam(0, 'low'), g(0.1, 'count', {n: 4}), cam(0.5, 'med'), g(0.55, 'shrug'), score(0.95, 1, 2)],
	},
	{
		id: 'ft-modes',
		post: 0.4,
		stance: 'desk',
		sheet: 1,
		text: 'Режимы — плюс кланы, ивенты, свои механики. […что зашло, что нет]. [изумруд/уголь].',
		cues: [cam(0, 'close'), g(0.1, 'open'), cam(0.5, 'side'), g(0.6, 'chop'), score(0.95, 1, 3)],
	},
	{
		id: 'ft-clones',
		post: 0.3,
		stance: 'desk',
		sheet: 1,
		text: 'И смешной факт: у FunTime больше ста копий. Серьёзно, сотни серверов-клонов с «бесплатным донатом». Если вам обещают бесплатный донат на «FunTime» — это не FunTime, не ведитесь.',
		cues: [cam(0, 'med'), g(0.05, 'laugh'), insert(0.2, 0.52, 'clones'), cam(0.52, 'close'), g(0.54, 'headHold', {dur: 1.8}), g(0.8, 'no'), cam(0.85, 'med'), g(0.9, 'chop')],
	},
	{
		id: 'ft-vibe',
		post: 0.4,
		stance: 'desk',
		sheet: 1,
		text: 'А по атмосфере — […твоё честное мнение]. [изумруд/уголь].',
		cues: [cam(0, 'side'), g(0.2, 'think'), cam(0.6, 'med'), g(0.65, 'openSmall'), score(0.95, 1, 4)],
	},
	{
		id: 'ft-respect',
		post: 0.6,
		stance: 'desk',
		sheet: 1,
		text: 'Признаю: […одна вещь, которая у FunTime реально круто сделана]. Респект.',
		cues: [cam(0, 'close'), g(0.05, 'nod'), g(0.4, 'open'), cam(0.75, 'med'), g(0.9, 'fist')],
	},
	// ------------------------------------------------------------ 6:20 ReallyWorld
	{
		id: 'rw-intro',
		pre: 0.4,
		post: 0.4,
		stance: 'desk',
		sheet: 2,
		text: 'И третий — ReallyWorld. Это сервер Домера. Многие вообще узнали про анархии из его видео. У них даже слоган: «Начало новой эры». Громко, конечно.',
		cues: [
			cam({s: -0.4}, 'wide'),
			{k: 'walk', at: {s: -0.3}, to: 'board', s: 2},
			g(0.3, 'tap'),
			cam(0.34, 'bclose'),
			insert(0.42, 0.72, 'youtuber'),
			cam(0.72, 'bmed'),
			g(0.76, 'open'),
			g(0.92, 'shrug'),
		],
	},
	{
		id: 'rw-online',
		post: 0.5,
		stance: 'board',
		sheet: 2,
		text: 'Онлайн — тоже тысячи: по мониторингам в среднем шесть-восемь тысяч, на пиках больше. [изумруд/уголь].',
		cues: [cam(0, 'bmed'), g(0.1, 'present'), g(0.5, 'nod'), score(0.94, 2, 0)],
	},
	{
		id: 'rw-economy',
		post: 0.5,
		stance: 'board',
		sheet: 2,
		text: 'Экономика. У них своя валюта — риллики. Есть аукцион, кланы со своим банком и домом. […твоё мнение]. [изумруд/уголь].',
		cues: [cam(0, 'bclose'), g(0.08, 'openSmall'), insert(0.14, 0.4, 'rilliki'), cam(0.4, 'bwide'), g(0.45, 'count', {n: 2}), cam(0.7, 'bmed'), g(0.75, 'think'), score(0.96, 2, 1)],
	},
	{
		id: 'rw-donate',
		post: 0.5,
		stance: 'board',
		sheet: 2,
		text: 'Донат. Привилегий — девять штук, от HERO до GOD. И разница огромная: на аукционе у младшей привилегии пять слотов, а у GOD — девятьсот девяносто девять. Приватов — два против «девятьсот девяносто девять плюс». […честно, как тебе такой разрыв]. [изумруд/уголь].',
		cues: [cam(0, 'bmed'), g(0.04, 'count', {n: 5}), cam(0.3, 'bclose'), g(0.36, 'open'), g(0.55, 'whistle'), cam(0.7, 'bwide'), g(0.78, 'shrug'), score(0.97, 2, 2)],
	},
	{
		id: 'rw-modes',
		post: 0.5,
		stance: 'board',
		sheet: 2,
		text: 'А вот режимов у них реально много: анархия с грифом, кланы с захватом территорий и осадами замка, выживание с квестами, мини-игры, дуэли, моб-арена, паркур… И даже свадьбы. Свадьбы, Карл! Изумруд — за разнообразие.',
		cues: [cam(0, 'bmed'), g(0.05, 'count', {n: 5}), insert(0.2, 0.44, 'siege'), cam(0.44, 'bclose'), insert(0.6, 0.8, 'wedding'), cam(0.8, 'bmed'), g(0.81, 'laugh'), score(0.93, 2, 3)],
	},
	{
		id: 'rw-vibe',
		post: 0.6,
		stance: 'board',
		sheet: 2,
		text: 'Ещё у них вайпы — примерно раз в пару-тройку месяцев мир сносится, все начинают заново. Кому-то нравится — честный старт, кому-то больно терять всё. Ну и ивенты каждый день. […твоё мнение]. [изумруд/уголь].',
		cues: [cam(0, 'bclose'), g(0.05, 'openSmall'), insert(0.12, 0.36, 'wipe'), cam(0.36, 'bmed'), g(0.4, 'shrug'), cam(0.68, 'bwide'), g(0.75, 'think'), score(0.96, 2, 4)],
	},
	// ------------------------------------------------------------ 8:40 теория про читеров
	{
		id: 'theory-a',
		pre: 3.6,
		post: 0.3,
		stance: 'board',
		text: 'Ладно, пока не считаем — у меня есть теория. Почему на ReallyWorld столько читеров? Я думаю, тут две причины. Первая — античит. По моему опыту он там слабый: с читами летают, бьют через стену, и сервер это просто не видит.',
		cues: [
			cam({s: -3.6}, 'wide'),
			{k: 'walk', at: {s: -3.5}, to: 'seat', s: 2},
			{k: 'light', at: {s: -1.4}, set: {neon: 0.22, sheet: THEORY_SERVER}, fade: 1.2},
			cam({s: -0.5}, 'close'),
			g({s: -0.4}, 'lookAround', {dur: 1.3}),
			g(0.02, 'leanIn', {dur: 2.2}),
			cam(0.3, 'med'),
			g(0.32, 'count', {n: 2}),
			insert(0.5, 0.92, 'cheater'),
			cam(0.92, 'side'),
		],
	},
	{
		id: 'theory-b',
		post: 0.6,
		stance: 'desk',
		text: 'Вторая — модераторы. Мне кажется, им просто пофиг: кидаешь жалобу, а в ответ тишина. […свой случай на ReallyWorld: когда ты видел читера и что было после жалобы]. Это не доказательства, это моя теория. Но если я не прав — пусть меня переубедят в комментах.',
		cues: [
			cam(0, 'med'),
			g(0.03, 'count', {n: 2}),
			g(0.12, 'open'),
			cam(0.3, 'close'),
			g(0.4, 'shrug'),
			cam(0.66, 'low'),
			g(0.7, 'self'),
			g(0.86, 'down'),
			{k: 'light', at: 0.97, set: {neon: 1}, fade: 0.8},
		],
	},
	// ------------------------------------------------------------ 9:10 подсчёт
	{
		id: 'count-a',
		pre: 0.6,
		post: 0.3,
		stance: 'board',
		text: 'Ну что, считаем. HolyWorld — […]. FunTime — […]. ReallyWorld — […].',
		cues: [
			{k: 'light', at: {s: -0.6}, set: {sheet: 3}, fade: 0.4},
			cam({s: -0.6}, 'board'),
			g(0.2, 'sweep', {s: 0, dur: 1.6}),
			cam(0.3, 'bwide'),
			g(0.5, 'sweep', {s: 1, dur: 1.6}),
			g(0.8, 'sweep', {s: 2, dur: 1.6}),
		],
	},
	{
		id: 'count-b',
		pre: 0.3,
		post: 1.6,
		stance: 'board',
		text: 'И у кого больше всего изумрудов?.. [Победитель]! […одна фраза: неожиданно или ожидаемо и почему].',
		cues: [
			cam({s: -0.3}, 'bclose'),
			{k: 'light', at: 0.02, set: {sheet: -1, neon: 0.35}, fade: 0.5},
			g(0.03, 'think', {dur: 1.6}),
			cam(0.28, 'board'),
			g(0.3, 'winner', {dur: 3.0}),
			{k: 'light', at: 0.32, set: {neon: 1}, fade: 0.3},
			cam(0.55, 'bmed'),
			g(0.7, 'open'),
			g(0.9, 'nod'),
		],
	},
	// ------------------------------------------------------------ 9:40 финал
	{
		id: 'final',
		pre: 0.5,
		post: 3.4,
		stance: 'desk',
		text: 'Но реально запомните одно: лучший сервер — тот, где вам весело и где ваши друзья. Пишите в комментах, с чем согласны, а с чем нет — и какой сервер разобрать следующим. Подписывайтесь, всем пока!',
		cues: [
			cam({s: -0.5}, 'med'),
			g(0.03, 'leanIn', {dur: 2}),
			g(0.2, 'open'),
			cam(0.38, 'close'),
			g(0.45, 'down'),
			g(0.62, 'count', {n: 2}),
			cam(0.8, 'med'),
			g(0.86, 'wave', {dur: 2.2}),
			cam({e: 0.5}, 'wide'),
			g({e: 0.9}, 'lamp'),
			{k: 'light', at: {e: 1.85}, set: {lamp: 0}, fade: 0.08},
			{k: 'light', at: {e: 1.95}, set: {neon: 0}, fade: 0.5},
			{k: 'light', at: {e: 2.6}, set: {screen: 0}, fade: 0.4},
		],
	},
];
