// Автопоиск глаз на лице скина (передняя грань головы 8×8, накладка уже
// поверх основы). Глаза в Minecraft — пара пятен на высоте 1…3 пикселя в
// рядах 1…5, зеркальных (или одинаковых) слева и справа, которые отличаются и
// от пикселей над ними (веко), и от пикселей под ними (щека). Ищем лучшую
// такую полосу; если ничего похожего нет (маска, шлем, чёлка), глаз нет и
// боец не моргает. Ошибки поправляются вручную в EYES_FIX (face.ts).

export type Eye = {cols: number[]; rows: number[]};
export type RGB = [number, number, number];

const dist = (a: RGB, b: RGB) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);

// варианты левого глаза (столбцы); правый — зеркально (7 - x)
// (у края лица и у переносицы глаз не бывает: там баки, нос, рот)
const LEFT: number[][] = [[1, 2], [1], [2]];
const DISTINCT = 70; // глаз отличается от века / щеки
const SAME = 60; // левый и правый глаз похожи

export const detectEyes = (face: RGB[][]): Eye[] | null => {
	let best: Eye[] | null = null;
	let bestScore = 0;
	for (let h = 1; h <= 3; h++)
		for (let r0 = 1; r0 + h - 1 <= 5; r0++) {
			const rows = Array.from({length: h}, (_, k) => r0 + k);
			const above = r0 - 1;
			const below = r0 + h;
			for (const L of LEFT) {
				const R = L.map((x) => 7 - x).reverse();
				let ok = true;
				let score = 0;
				// у каждого столбца глаза есть пиксель, отличный от века, и пиксель, отличный от щеки
				for (const x of [...L, ...R]) {
					let topD = 0;
					let botD = 0;
					for (const y of rows) {
						topD = Math.max(topD, dist(face[y][x], face[above][x]));
						botD = Math.max(botD, dist(face[y][x], face[below][x]));
					}
					if (topD < DISTINCT || botD < DISTINCT) {
						ok = false;
						break;
					}
					score += Math.min(topD, 300) + Math.min(botD, 300);
				}
				if (!ok) continue;
				// глаза похожи: зеркально или сдвигом
				let mirror = 0;
				let shift = 0;
				for (const y of rows)
					for (let i = 0; i < L.length; i++) {
						mirror = Math.max(mirror, dist(face[y][L[i]], face[y][7 - L[i]]));
						shift = Math.max(shift, dist(face[y][L[i]], face[y][R[i]]));
					}
				if (Math.min(mirror, shift) > SAME) continue;
				// между глазами переносица — того же цвета, что и щека под глазами
				// (не тёмные очки, не повязка, не поля шляпы)
				let bridge = true;
				for (const y of rows) for (const x of [3, 4]) if (dist(face[y][x], face[below][x]) >= DISTINCT) bridge = false;
				if (!bridge) continue;
				// веко над обоими глазами одного цвета (это кожа или чёлка, а не рисунок)
				if (dist(face[above][L[0]], face[above][7 - L[0]]) > SAME) continue;
				// глаза в 2 пикселя шириной в рядах 2…4 — самые обычные
				const width = L.length === 2 ? 1.25 : 1;
				const height = r0 >= 2 && r0 + h - 1 <= 4 ? 1.2 : r0 + h - 1 === 5 ? 0.8 : 1;
				const tall = h === 3 ? 0.9 : 1;
				score *= (width * height * tall) / (L.length * 2);
				if (score > bestScore) {
					bestScore = score;
					best = [
						{cols: L, rows},
						{cols: R, rows},
					];
				}
			}
		}
	return best;
};

// лицо из развёртки 64×64 (RGBA): основа 8..16 × 8..16, накладка 40..48 × 8..16
export const faceOf = (px: Uint8ClampedArray | Uint8Array): RGB[][] => {
	const at = (x: number, y: number) => (y * 64 + x) * 4;
	return Array.from({length: 8}, (_, y) =>
		Array.from({length: 8}, (_, x) => {
			const b = at(8 + x, 8 + y);
			const o = at(40 + x, 8 + y);
			const a = px[o + 3] / 255;
			return [0, 1, 2].map((k) => Math.round(px[o + k] * a + px[b + k] * (1 - a))) as RGB;
		}),
	);
};
