import type {VoiceLine} from '../intro/voice';

// Реплики второй части — места под озвучку (на экране подписей нет).
// scene — сцена, t — секунда от начала сцены, len — сколько длится место под голос.
export const P2_VOICE: VoiceLine[] = [
	{who: 'Дедлонели', scene: 'p2-night', t: 11.0, len: 2.2, text: 'Кислота… опять ты?'},
	{who: 'Кислота', scene: 'p2-deal', t: 17.0, len: 3.6, text: 'Помоги убрать Дедлонели — и сервер наш.'},
	{who: 'SMYRF', scene: 'p2-smyrf', t: 22.8, len: 1.8, text: '1DEX1! Помоги!'},
	{who: '1DEX1', scene: 'p2-lie', t: 6.0, len: 2.6, text: 'SMYRF… FunTime достали.'},
	{who: 'Дедлонели', scene: 'p2-storm', t: 64.4, len: 1.8, text: '1DEX1, бей его!'},
	{who: 'Кислота', scene: 'p2-betray', t: 13.8, len: 2.2, text: 'Мы же договорились…'},
	{who: 'Bloodu', scene: 'p2-revenge', t: 6.0, len: 1.6, text: 'За Дедлонели.'},
];
