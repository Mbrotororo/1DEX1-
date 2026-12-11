// Реплики начала фильма — места под озвучку (на экране подписей нет).
// scene — сцена, t — секунда от начала сцены, len — сколько длится место под голос.
// Ютуберы записывают эти фразы, файлы ставятся в эти окна (музыка там тише).
export type VoiceLine = {who: string; scene: string; t: number; len: number; text: string};

export const VOICE_LINES: VoiceLine[] = [
	{who: 'Нефор', scene: 'call-nefor', t: 0.6, len: 6.2, text: 'Пацаны, срочно! Встречаемся в баре — пиво с меня. Разговор есть, очень срочный.'},
	{who: '1DEX1', scene: 'call-split', t: 3.2, len: 2.2, text: 'Нефор… ты время видел?'},
	{who: 'Зако', scene: 'call-split', t: 5.8, len: 1.8, text: 'Щас, видос досмотрю…'},
	{who: 'Нефор', scene: 'call-split', t: 8.0, len: 1.6, text: 'Никаких видосов! Бегом!'},
	{who: 'Дедлонели', scene: 'call-split', t: 10.0, len: 2.0, text: 'Ладно. Доем — и еду.'},
	{who: 'Нефор', scene: 'bar-a', t: 1.5, len: 4.0, text: 'Короче. FunTime хочет забрать наш ПК.'},
	{who: 'Зако', scene: 'bar-a', t: 6.0, len: 2.0, text: 'Чего?! Наш ПК?'},
	{who: 'Нефор', scene: 'flash-pc', t: 0.4, len: 6.2, text: 'Он каким-то образом оказался прямо на поле. Надо срочно туда — и собрать всех ютуберов HolyWorld.'},
	{who: '1DEX1', scene: 'bar-b', t: 0.5, len: 2.5, text: 'Значит, едем. Собираем всех.'},
	{who: 'Кислота', scene: 'kislota', t: 3.4, len: 2.6, text: 'Э, стоп. Это мой ПК.'},
	{who: 'Дедлонели', scene: 'kislota', t: 12.3, len: 2.0, text: 'Кислота, хуй тебе.'},
	{who: '1DEX1', scene: 'gather', t: 16.5, len: 2.0, text: 'Все в сборе. Погнали!'},
];
