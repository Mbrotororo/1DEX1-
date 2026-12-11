// Время фильма и время сцены.
// Фильм идёт с постоянной скоростью (под музыку), а сцена в моменты слоу-мо
// замедляется. Вся хореография живёт во времени сцены, камера и музыка — во
// времени фильма. S(t) — время сцены для момента фильма t, F(s) — наоборот.

export const FPS = 30;
export const DURATION = 300; // секунд

// Музыка (секунды фильма): Противостояние -> BIBLE X3 -> Псалом
export const MUSIC = {
	// BIBLE X3 начинается с 4.0 с трека на 61-й секунде фильма
	bibleAt: 61,
	bibleFrom: 4,
	// дроп BIBLE X3 (31.116 с трека)
	drop: 61 + 31.1163 - 4,
	biblePeriod: 0.44056,
	// Псалом: доля 216.108 с трека ставится на 158.3 с фильма
	psalmAt: 158.3,
	psalmFrom: 216.108,
	psalmPeriod: 0.58823,
	// Противостояние: ровной сетки нет, опорные точки
	confPeriod: 0.66819,
	confOffset: 0.8187,
};

// доля BIBLE X3 (0 — дроп) -> секунда фильма
export const bb = (n: number) => MUSIC.drop + n * MUSIC.biblePeriod;
// доля Псалма -> секунда фильма
export const pb = (n: number) => MUSIC.psalmAt + n * MUSIC.psalmPeriod;
// доля Противостояния -> секунда фильма
export const cb = (n: number) => MUSIC.confOffset + n * MUSIC.confPeriod;

// Слоу-мо: начало и длительность (секунды фильма), скорость сцены, плавный вход/выход
export type Slow = {at: number; len: number; speed: number; ramp: number};
export const SLOWMO: Slow[] = [
	{at: bb(-3) + 0.05, len: 2.2, speed: 0.18, ramp: 0.3}, // прыжок двух армий навстречу и удар на дропе
];

export type Clock = {S: (t: number) => number; F: (s: number) => number; speed: (t: number) => number};

// Часы со слоу-мо: таблица S(t) с шагом 1/600 с
export const makeClock = (slows: Slow[], duration: number): Clock => {
	const speed = (t: number) => {
		let s = 1;
		for (const w of slows) {
			if (w.len <= 0) continue;
			const a = w.at;
			const b = w.at + w.len;
			if (t <= a - w.ramp || t >= b + w.ramp) continue;
			let k = 1;
			if (t < a) k = (t - (a - w.ramp)) / w.ramp;
			else if (t > b) k = 1 - (t - b) / w.ramp;
			k = k * k * (3 - 2 * k);
			s = Math.min(s, 1 + (w.speed - 1) * k);
		}
		return s;
	};
	const STEP = 1 / 600;
	const N = Math.ceil((duration + 2) / STEP) + 2;
	const table = new Float64Array(N);
	for (let i = 1; i < N; i++) table[i] = table[i - 1] + speed((i - 0.5) * STEP) * STEP;
	const S = (t: number) => {
		if (t <= 0) return t;
		const x = t / STEP;
		const i = Math.min(N - 2, Math.floor(x));
		return table[i] + (table[i + 1] - table[i]) * (x - i);
	};
	const F = (s: number) => {
		if (s <= 0) return s;
		let lo = 0;
		let hi = N - 1;
		while (hi - lo > 1) {
			const mid = (lo + hi) >> 1;
			if (table[mid] < s) lo = mid;
			else hi = mid;
		}
		const d = table[hi] - table[lo];
		return (lo + (d > 0 ? (s - table[lo]) / d : 0)) * STEP;
	};
	return {S, F, speed};
};

const FILM = makeClock(SLOWMO, DURATION);
export const S = FILM.S;
export const F = FILM.F;
export const sceneSpeed = FILM.speed;
