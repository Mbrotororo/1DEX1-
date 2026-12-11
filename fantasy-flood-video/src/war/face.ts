import {detectEyes, faceOf} from './eyesAuto';
import {idHash} from './life';

// Моргание. Глаза на лице (передняя грань головы 8×8, отсчёт от левого
// верхнего угла лица) размечены вручную по скинам: столбцы и ряды пикселей.
// Веко — цвет пикселя над глазом, нижний ряд закрытого глаза — ресницы
// (тот же цвет темнее). У скина 1DEX1 глаза закрыты чёлкой — он не моргает.

type Eye = {cols: number[]; rows: number[]};

export const EYES: Record<string, Eye[]> = {
	'dance/friends/deadlonely.png': [
		{cols: [2], rows: [2, 3]},
		{cols: [5], rows: [2, 3]},
	],
	'dance/friends/bloodu455.png': [
		{cols: [0, 1], rows: [3]},
		{cols: [6, 7], rows: [3]},
	],
	'dance/friends/smyrf.png': [
		{cols: [1, 2], rows: [5]},
		{cols: [5, 6], rows: [5]},
	],
	'war/intro/kislota.png': [
		{cols: [1, 2], rows: [2, 3, 4]},
		{cols: [5, 6], rows: [2, 3, 4]},
	],
	'war/funtime/grin.png': [
		{cols: [1, 2], rows: [2, 3]},
		{cols: [5, 6], rows: [2, 3]},
	],
};

// Армии третьей части: глаза ищутся автоматически (eyesAuto). Здесь — правки:
// null — не моргает (маска, череп, шлем, тыква или глаза не найти), иначе разметка вручную.
// Скины, которые прислал 1DEX1, размечены вручную все.
const L = (cols: number[], rows: number[]): Eye[] => [
	{cols, rows},
	{cols: cols.map((x) => 7 - x).reverse(), rows},
];
export const EYES_FIX: Record<string, Eye[] | null> = {
	'war/players/sent/hw1.png': L([2], [5]),
	'war/players/sent/hw2.png': L([1], [5]),
	'war/players/sent/hw3.png': null,
	'war/players/sent/hw4.png': null,
	'war/players/sent/hw5.png': L([1, 2], [4, 5]),
	'war/players/sent/hw6.png': L([1], [4]),
	'war/players/sent/hw7.png': L([1, 2], [4, 5]),
	'war/players/Legend.png': L([1, 2], [5, 6]),
	'war/players/Hurricane.png': L([1, 2], [5, 6]),
	'war/players/Viking.png': L([1, 2], [4, 5]),
	'war/players/Galaxy.png': L([1, 2], [5, 6]),
	'war/players/Blizzard.png': null,
	'war/players/Falcon.png': null,
	'war/players/King.png': null,
	'war/players/Hacker.png': null,
	'war/players/Vortex.png': null,
	'war/players/Sigma.png': null,
	'war/players/SOLDIER.png': null,
	'war/players/Rhino.png': null,
	'war/players/Knight.png': null,
	'war/players/Spartan.png': null,
};

// Глаза скина: ручная разметка героев, правки, иначе автопоиск (один раз на скин)
const found = new Map<string, Eye[] | null>();
export const eyesFor = (skin: string, img: CanvasImageSource | undefined): Eye[] | null => {
	if (EYES[skin]) return EYES[skin];
	if (skin in EYES_FIX) return EYES_FIX[skin];
	if (!skin.startsWith('war/players/') || !img) return null;
	let e = found.get(skin);
	if (e === undefined) {
		const c = document.createElement('canvas');
		c.width = 64;
		c.height = 64;
		const g = c.getContext('2d')!;
		g.drawImage(img, 0, 0, 64, (img as HTMLImageElement).height === 32 ? 32 : 64);
		e = detectEyes(faceOf(g.getImageData(0, 0, 64, 64).data));
		found.set(skin, e);
	}
	return e;
};

// Копия скина с прикрытыми (level 1) или закрытыми (level 2) глазами
export const eyesCanvas = (src: CanvasImageSource, eyes: Eye[], level: number): HTMLCanvasElement => {
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	g.drawImage(src, 0, 0, 64, 64);
	const d = g.getImageData(0, 0, 64, 64);
	const at = (x: number, y: number) => (y * 64 + x) * 4;
	// цвет, который виден: накладка поверх основы
	const seen = (x: number, y: number): [number, number, number] => {
		const b = at(8 + x, 8 + y);
		const o = at(40 + x, 8 + y);
		const a = d.data[o + 3] / 255;
		return [0, 1, 2].map((k) => Math.round(d.data[o + k] * a + d.data[b + k] * (1 - a))) as [number, number, number];
	};
	const put = (x: number, y: number, col: [number, number, number]) => {
		for (const [px, onlyOpaque] of [
			[8 + x, false],
			[40 + x, true],
		] as const) {
			const i = at(px, 8 + y);
			if (onlyOpaque && d.data[i + 3] < 128) continue;
			d.data[i] = col[0];
			d.data[i + 1] = col[1];
			d.data[i + 2] = col[2];
			d.data[i + 3] = 255;
		}
	};
	for (const e of eyes) {
		const top = e.rows[0];
		const n = e.rows.length;
		for (const x of e.cols) {
			const lid = seen(x, Math.max(0, top - 1));
			const lash = lid.map((v) => Math.round(v * 0.55)) as [number, number, number];
			if (level >= 2) {
				e.rows.forEach((y, k) => put(x, y, k === n - 1 ? lash : lid));
			} else if (n === 1) {
				const eye = seen(x, top);
				put(x, top, eye.map((v, k) => Math.round((v + lash[k]) / 2)) as [number, number, number]);
			} else {
				const cover = Math.ceil(n / 2);
				e.rows.forEach((y, k) => k < cover && put(x, y, k === cover - 1 ? lash : lid));
			}
		}
	}
	g.putImageData(d, 0, 0);
	return c;
};

// Насколько закрыты глаза в момент t: 0 — открыты, 1 — прикрыты, 2 — закрыты.
// Моргает раз в 2…5 с (иногда дважды подряд); погибший — с закрытыми глазами.
export const eyesAt = (id: string, t: number, deadAt?: number, wakeAt?: number): number => {
	if (wakeAt !== undefined && t >= wakeAt) {
		// ожил: глаза открываются медленно (прикрыты 0.35 с)
		if (t < wakeAt + 0.35) return 1;
	} else if (deadAt !== undefined && t >= deadAt + 0.25) return 2;
	const h = idHash(id);
	const r = (i: number) => (idHash(`${h}:${i}`) % 1000) / 1000;
	let bt = -2 + r(0) * 3;
	for (let i = 1; bt <= t && i < 400; i++) {
		const dt = t - bt;
		if (dt < 0.19) return dt < 0.04 ? 1 : dt < 0.12 ? 2 : 1;
		const dbl = r(i * 7) < 0.18;
		bt += dbl ? 0.28 : 2.0 + 3.2 * r(i);
	}
	return 0;
};
