import {hash3} from '../lib/rng';

// Речь клипа: по тексту — примерная длительность и «рисунок» слогов (когда рот открыт,
// где ударения). Пока голоса 1DEX1 нет, этим рисунком двигаются губы и жесты в черновике.
// Когда голос придёт, длительность и громкость берутся из записи (voiceMeta), а этот
// рисунок остаётся запасным.

export type Syl = {t: number; w: number; stress: boolean}; // t — секунды от начала речи, w — сила 0..1
export type Speech = {d: number; syl: Syl[]; pauses: [number, number][]};

const VOWELS = 'аеёиоуыэюяaeiouy';
const HOLE = /\[[^\]]*\]/g; // место, которое 1DEX1 заполнит своими словами

const WORD = 0.3; // длительность: секунд на слово
const SYL = 0.085; // плюс на каждый слог
const HOLE_WORDS = 13; // сколько слов в среднем займёт «своё мнение»

type Tok = {dur: number; syl: number; pause: number; strong: boolean};

const tokens = (text: string, seed: number): Tok[] => {
	const out: Tok[] = [];
	let n = 0;
	const filled = text.replace(HOLE, (m) => {
		// решение «изумруд/уголь» — одно слово, а не целая фраза
		if (/^\[(изумруд|уголь|изумруд\/уголь|Победитель)\]$/i.test(m)) return 'изумруд.';
		// «[…]» без пояснения — короткий ответ (например, счёт)
		if (m === '[…]') return 'четыре изумруда.';
		const words: string[] = [];
		for (let i = 0; i < HOLE_WORDS; i++)
			words.push(['ну', 'вообще', 'честно', 'тут', 'реально', 'нормально', 'короче', 'играю', 'сервер', 'народ', 'бывает', 'кажется', 'хорошо'][i % 13] + (i % 5 === 4 ? ',' : ''));
		return words.join(' ') + '.';
	});
	for (const raw of filled.split(/\s+/)) {
		if (!raw) continue;
		const word = raw.replace(/[^\p{L}\p{N}]/gu, '');
		const end = raw.slice(-1);
		let pause = 0;
		if (/[.!?…»]/.test(end) || raw.endsWith('?»')) pause = 0.42;
		else if (/[,;:]/.test(end)) pause = 0.2;
		if (raw === '—' || raw === '–') {
			if (out.length) out[out.length - 1].pause = Math.max(out[out.length - 1].pause, 0.26);
			continue;
		}
		if (!word) continue;
		const syl = Math.max(1, [...word.toLowerCase()].filter((c) => VOWELS.includes(c)).length);
		const strong = out.length === 0 || out[out.length - 1].pause > 0.3 || /[!?]/.test(end) || hash3(n, seed, 3) > 0.72;
		out.push({dur: WORD * 0.55 + SYL * syl * 1.9, syl, pause, strong});
		n++;
	}
	return out;
};

// примерная длительность речи по тексту
export const estimate = (text: string) => tokens(text, 1).reduce((s, t) => s + t.dur + t.pause, 0);

// рисунок слогов, растянутый на длительность d (из записи голоса или из оценки)
export const speechOf = (text: string, d: number, seed: number): Speech => {
	const toks = tokens(text, seed);
	const total = toks.reduce((s, t) => s + t.dur + t.pause, 0) || 1;
	const k = d / total;
	const syl: Syl[] = [];
	const pauses: [number, number][] = [];
	let t = 0;
	toks.forEach((tok, i) => {
		const each = (tok.dur * k) / tok.syl;
		for (let j = 0; j < tok.syl; j++) {
			const stress = j === Math.min(tok.syl - 1, tok.syl > 2 ? 1 : 0);
			const w = (stress ? 0.75 : 0.45) + (tok.strong && stress ? 0.25 : 0) + 0.15 * (hash3(i, j, seed) - 0.5);
			syl.push({t: t + each * (j + 0.5), w: Math.max(0.2, Math.min(1, w)), stress: stress && tok.strong});
		}
		t += tok.dur * k;
		if (tok.pause > 0) {
			pauses.push([t, t + tok.pause * k]);
			t += tok.pause * k;
		}
	});
	return {d, syl, pauses};
};

// громкость 0..1 в момент t (секунды от начала речи)
export const loudness = (sp: Speech, t: number) => {
	if (t < -0.1 || t > sp.d + 0.1) return 0;
	let v = 0;
	for (const s of sp.syl) {
		const x = (t - s.t) / 0.085;
		if (x < -2.2 || x > 2.2) continue;
		v = Math.max(v, s.w * Math.exp(-x * x * 0.9));
	}
	return v;
};
