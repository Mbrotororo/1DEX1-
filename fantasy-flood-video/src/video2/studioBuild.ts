import * as THREE from 'three';
import {Kit} from './kit';
import {BOARD, CELL, CELL_GAP, CELL_Y, DESK, LAMP, LAPTOP, MIC, MIC_CLAMP, MUG, ROOM, SEAT_TOP, SHEET, SHEET_Y, SWITCH, TRAY, WALL_Z, sheetX} from './layout';

// Геометрия студии: всё, что стоит на месте. Ключ — имя материала (см. Studio.tsx).
// Неон, экран ноутбука, лампа — отдельными материалами, чтобы их яркость можно было менять.

type V3 = [number, number, number];

export const buildRoom = () => {
	const k = new Kit();
	const W = ROOM.x1 - ROOM.x0;
	const D = ROOM.z1 - WALL_Z;
	const cz = (ROOM.z1 + WALL_Z) / 2;

	// коробка комнаты
	k.box('floor', [0, -0.05, cz], [W, 0.1, D]);
	k.box('ceiling', [0, ROOM.h + 0.05, cz], [W, 0.1, D]);
	k.box('brick', [0, ROOM.h / 2, WALL_Z - 0.1], [W, ROOM.h, 0.2]);
	k.box('concrete', [ROOM.x0 - 0.1, ROOM.h / 2, cz], [0.2, ROOM.h, D]);
	k.box('concrete', [ROOM.x1 + 0.1, ROOM.h / 2, cz], [0.2, ROOM.h, D]);
	// плинтус и карниз
	k.box('black', [0, 0.06, WALL_Z + 0.02], [W, 0.12, 0.04]);
	k.box('black', [0, ROOM.h - 0.08, WALL_Z + 0.06], [W, 0.16, 0.12]);
	// ковёр
	k.box('rug', [0, 0.012, 0.75], [4.2, 0.024, 3.0]);
	k.box('rugEdge', [0, 0.008, 0.75], [4.4, 0.016, 3.2]);

	// ---- левая часть стены: рейки, полка
	k.box('slat', [-3.15, 1.66, WALL_Z + 0.035], [3.1, 3.1, 0.07], {uv: 2.5});
	k.box('wood', [-3.3, 1.78, WALL_Z + 0.2], [1.5, 0.04, 0.3]);
	k.box('black', [-3.95, 1.7, WALL_Z + 0.2], [0.03, 0.12, 0.26]);
	k.box('black', [-2.65, 1.7, WALL_Z + 0.2], [0.03, 0.12, 0.26]);
	// на полке: кубок, книги, фигурка
	k.box('gold', [-3.75, 1.83, WALL_Z + 0.2], [0.1, 0.06, 0.1]);
	k.box('gold', [-3.75, 1.9, WALL_Z + 0.2], [0.04, 0.08, 0.04]);
	k.box('gold', [-3.75, 2.0, WALL_Z + 0.2], [0.14, 0.12, 0.14]);
	k.box('gold', [-3.84, 2.0, WALL_Z + 0.2], [0.03, 0.07, 0.03]);
	k.box('gold', [-3.66, 2.0, WALL_Z + 0.2], [0.03, 0.07, 0.03]);
	const books: [number, number, string][] = [
		[0.05, 0.24, 'bookA'],
		[0.04, 0.2, 'bookB'],
		[0.06, 0.26, 'bookC'],
		[0.04, 0.22, 'bookA'],
		[0.05, 0.19, 'bookB'],
	];
	let bx = -3.42;
	for (const [w, h, m] of books) {
		k.box(m, [bx + w / 2, 1.8 + h / 2, WALL_Z + 0.2], [w, h, 0.17]);
		bx += w + 0.004;
	}
	k.box('bookC', [bx + 0.1, 1.835, WALL_Z + 0.2], [0.24, 0.05, 0.17], {rot: [0, 0.15, 0]});
	// фигурка-тотем (свой, не из игры): туловище, голова, глаза-изумруды
	k.box('gold', [-2.86, 1.86, WALL_Z + 0.2], [0.1, 0.12, 0.06]);
	k.box('gold', [-2.86, 1.96, WALL_Z + 0.2], [0.12, 0.09, 0.07]);
	k.box('gold', [-2.93, 1.86, WALL_Z + 0.2], [0.04, 0.06, 0.04]);
	k.box('gold', [-2.79, 1.86, WALL_Z + 0.2], [0.04, 0.06, 0.04]);
	k.box('gemDeco', [-2.885, 1.965, WALL_Z + 0.238], [0.025, 0.025, 0.006]);
	k.box('gemDeco', [-2.835, 1.965, WALL_Z + 0.238], [0.025, 0.025, 0.006]);

	// ---- центр стены: акустические панели за спиной ведущего
	for (let i = 0; i < 4; i++)
		for (let j = 0; j < 4; j++) {
			const x = -1.0 + i * 0.52;
			const y = 1.05 + j * 0.52;
			k.box((i + j) % 2 ? 'foamA' : 'foamB', [x, y, WALL_Z + 0.04], [0.5, 0.5, 0.08], {uv: 2});
		}

	// ---- доска: войлок в алюминиевой раме
	const b = BOARD;
	k.box('felt', [b.x, b.y, b.z - 0.02], [b.w, b.h, 0.04], {uv: 2});
	k.box('alu', [b.x, b.y + b.h / 2 + 0.02, b.z], [b.w + 0.08, 0.04, 0.07]);
	k.box('alu', [b.x, b.y - b.h / 2 - 0.02, b.z], [b.w + 0.08, 0.04, 0.07]);
	k.box('alu', [b.x - b.w / 2 - 0.02, b.y, b.z], [0.04, b.h, 0.07]);
	k.box('alu', [b.x + b.w / 2 + 0.02, b.y, b.z], [0.04, b.h, 0.07]);
	// полочка внизу доски
	k.box('alu', [b.x, b.y - b.h / 2 - 0.045, b.z + 0.06], [b.w * 0.6, 0.012, 0.1]);
	// ячейки: под каждым листом пять «окошек» с бортиками
	for (let s = 0; s < 3; s++)
		for (let c = 0; c < 5; c++) {
			const x = sheetX(s) + (c - 2) * CELL_GAP;
			const z = b.z + 0.004;
			k.box('cellBack', [x, CELL_Y, z], [CELL, CELL, 0.008]);
			const t = 0.012;
			const dep = 0.045;
			k.box('cellFrame', [x, CELL_Y - CELL / 2 - t / 2, z + dep / 2], [CELL + 2 * t, t, dep]);
			k.box('cellFrame', [x, CELL_Y + CELL / 2 + t / 2, z + dep / 2], [CELL + 2 * t, t, dep]);
			k.box('cellFrame', [x - CELL / 2 - t / 2, CELL_Y, z + dep / 2], [t, CELL, dep]);
			k.box('cellFrame', [x + CELL / 2 + t / 2, CELL_Y, z + dep / 2], [t, CELL, dep]);
		}
	// кнопки, которыми приколоты листы
	for (let s = 0; s < 3; s++) {
		k.box('pin', [sheetX(s), SHEET_Y + SHEET / 2 - 0.035, b.z + 0.02], [0.03, 0.03, 0.03]);
	}
	// шина со спотами над доской
	const railZ = WALL_Z + 1.0;
	k.box('black', [b.x, ROOM.h - 0.2, railZ], [b.w, 0.03, 0.04]);
	for (let s = 0; s < 3; s++) {
		k.box('black', [sheetX(s), ROOM.h - 0.1, railZ], [0.02, 0.2, 0.02]);
		k.box('black', [sheetX(s), ROOM.h - 0.27, railZ - 0.03], [0.09, 0.09, 0.14], {rot: [0.85, 0, 0]});
	}

	// ---- правый угол: торшер-труба
	k.box('black', [4.15, 0.02, WALL_Z + 0.55], [0.3, 0.04, 0.3]);
	k.box('black', [4.15, 1.0, WALL_Z + 0.55], [0.03, 2.0, 0.03]);

	// ---- растение в левом углу
	plant(k, -4.05, WALL_Z + 0.75, 1.0);
	// маленькое растение на полке не нужно — полка и так занята

	// ---- стол
	const d = DESK;
	k.box('desk', [d.x, d.top - d.thick / 2, d.z], [d.w, d.thick, d.d], {uv: 1});
	k.box('black', [d.x - d.w / 2 + 0.08, (d.top - d.thick) / 2, d.z], [0.06, d.top - d.thick, d.d - 0.12]);
	k.box('black', [d.x + d.w / 2 - 0.08, (d.top - d.thick) / 2, d.z], [0.06, d.top - d.thick, d.d - 0.12]);
	// передняя панель стола (к камере)
	k.box('deskFront', [d.x, 0.44, d.z + d.d / 2 - 0.06], [d.w - 0.3, 0.5, 0.03], {uv: 2.5});
	// коврик на столе перед ведущим
	k.box('mat', [0, d.top + 0.003, 0.74], [0.9, 0.006, 0.42]);

	// ---- лампа: основание, стойка, плечо (головка — отдельно, она светится)
	k.box('black', [LAMP.x, LAMP.y + 0.012, LAMP.z], [0.16, 0.024, 0.16]);
	k.box('alu', [LAMP.x, LAMP.y + 0.24, LAMP.z], [0.02, 0.44, 0.02]);
	k.beam('alu', [LAMP.x, LAMP.y + 0.46, LAMP.z], [LAMP.x + 0.2, LAMP.y + 0.5, LAMP.z - 0.02], 0.018);
	k.box('black', [LAMP.x + 0.2, LAMP.y + 0.49, LAMP.z - 0.02], [0.26, 0.035, 0.07], {rot: [0, 0, 0.12]});
	// выключатель лампы на проводе: шайба с кнопкой, провод идёт к основанию лампы
	k.box('black', [SWITCH.x, SWITCH.y + 0.011, SWITCH.z], [0.07, 0.022, 0.07]);
	k.box('alu', [SWITCH.x, SWITCH.y + 0.027, SWITCH.z], [0.034, 0.01, 0.034]);
	k.beam('black', [SWITCH.x - 0.035, SWITCH.y + 0.006, SWITCH.z], [LAMP.x + 0.08, LAMP.y + 0.006, LAMP.z - 0.03], 0.008);

	// ---- кружка
	k.box('mug', [MUG.x, MUG.y + 0.05, MUG.z], [0.085, 0.1, 0.085]);
	k.box('mug', [MUG.x + 0.06, MUG.y + 0.05, MUG.z], [0.03, 0.06, 0.02]);
	k.box('coffee', [MUG.x, MUG.y + 0.097, MUG.z], [0.066, 0.008, 0.066]);

	// ---- лоток для изумрудов и угля
	const t = TRAY;
	k.box('wood', [t.x, t.y + 0.008, t.z], [0.3, 0.016, 0.18]);
	k.box('wood', [t.x, t.y + 0.035, t.z - 0.085], [0.3, 0.05, 0.012]);
	k.box('wood', [t.x, t.y + 0.035, t.z + 0.085], [0.3, 0.05, 0.012]);
	k.box('wood', [t.x - 0.145, t.y + 0.035, t.z], [0.012, 0.05, 0.16]);
	k.box('wood', [t.x + 0.145, t.y + 0.035, t.z], [0.012, 0.05, 0.16]);
	k.box('wood', [t.x, t.y + 0.035, t.z], [0.012, 0.05, 0.16]);

	// ---- ноутбук (корпус; экран светится отдельно)
	k.push([LAPTOP.x, LAPTOP.y, LAPTOP.z], [0, -0.75, 0]);
	k.box('alu', [0, 0.009, 0], [0.36, 0.018, 0.25]);
	k.box('black', [0, 0.019, -0.02], [0.3, 0.003, 0.13]);
	k.box('alu', [0, 0.13, -0.155], [0.36, 0.24, 0.012], {rot: [-0.26, 0, 0]});
	k.pop();

	// ---- микрофон на пантографе
	const clamp: V3 = [MIC_CLAMP.x, MIC_CLAMP.y, MIC_CLAMP.z];
	k.box('black', [clamp[0], clamp[1] - 0.02, clamp[2]], [0.07, 0.09, 0.07]);
	k.box('black', [clamp[0], clamp[1] + 0.07, clamp[2]], [0.03, 0.14, 0.03]);
	const j1: V3 = [clamp[0], clamp[1] + 0.14, clamp[2]];
	const j2: V3 = [-0.8, 1.36, 0.66];
	const dir = new THREE.Vector3(0.2, 0.16, -0.2).normalize(); // ось микрофона: к губам
	const tail = MIC.clone().addScaledVector(dir, -0.2);
	const j3: V3 = [tail.x - 0.02, tail.y + 0.06, tail.z + 0.03];
	k.beam('black', j1, j2, 0.028);
	k.beam('alu', [j1[0] + 0.03, j1[1] + 0.02, j1[2]], [j2[0] + 0.03, j2[1] + 0.02, j2[2]], 0.008);
	k.box('black', j2, [0.05, 0.05, 0.05]);
	k.beam('black', j2, j3, 0.028);
	k.beam('alu', [j2[0], j2[1] - 0.03, j2[2] + 0.02], [j3[0], j3[1] - 0.03, j3[2] + 0.02], 0.008);
	k.box('black', j3, [0.045, 0.045, 0.045]);
	// подвес-«паук» и сам микрофон
	const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
	const mid = MIC.clone().addScaledVector(dir, -0.1);
	k.beam('black', j3, [mid.x, mid.y + 0.045, mid.z], 0.016);
	k.box('black', [mid.x, mid.y, mid.z], [0.095, 0.03, 0.095], {q});
	k.box('micBody', [mid.x, mid.y, mid.z], [0.062, 0.2, 0.062], {q});
	const headC = MIC.clone().addScaledVector(dir, -0.02);
	k.box('micFoam', [headC.x, headC.y, headC.z], [0.078, 0.075, 0.078], {q});
	return k.build();
};

// растение: кашпо, стебли и крупные листья-пластины
const plant = (k: Kit, x: number, z: number, s: number) => {
	k.box('pot', [x, 0.22 * s, z], [0.42 * s, 0.44 * s, 0.42 * s]);
	k.box('soil', [x, 0.445 * s, z], [0.36 * s, 0.01, 0.36 * s]);
	const leaves: [number, number, number, number, number][] = [
		// угол вокруг Y, наклон, высота крепления, длина, ширина
		[0.2, 0.5, 0.9, 0.55, 0.26],
		[1.3, 0.7, 1.15, 0.6, 0.3],
		[2.5, 0.45, 1.0, 0.5, 0.24],
		[3.6, 0.8, 1.3, 0.62, 0.3],
		[4.7, 0.55, 0.8, 0.48, 0.22],
		[5.6, 0.35, 1.45, 0.55, 0.26],
		[0.9, 0.25, 1.6, 0.5, 0.22],
		[3.1, 0.3, 1.7, 0.45, 0.2],
	];
	for (const [a, tilt, h, len, w] of leaves) {
		const base = new THREE.Vector3(x, h * s, z);
		k.beam('stem', [x, 0.44 * s, z], [base.x, base.y, base.z], 0.025 * s);
		const dir = new THREE.Vector3(Math.sin(a) * Math.cos(tilt), Math.sin(tilt), Math.cos(a) * Math.cos(tilt));
		const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir);
		const c = base.clone().addScaledVector(dir, (len * s) / 2);
		k.box(a % 2 > 1 ? 'leafA' : 'leafB', [c.x, c.y, c.z], [w * s, 0.012, len * s], {q});
		const c2 = base.clone().addScaledVector(dir, len * s * 0.95);
		k.box('leafA', [c2.x, c2.y - 0.03, c2.z], [w * s * 0.6, 0.012, len * s * 0.35], {q: q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), 0.35))});
	}
};

// Кресло: начало координат — ось кресла на полу; спинка в -z
export const buildChair = () => {
	const k = new Kit();
	// крестовина и колёса
	for (let i = 0; i < 5; i++) {
		const a = (i / 5) * Math.PI * 2 + 0.3;
		const r = 0.17;
		k.box('black', [Math.sin(a) * r, 0.085, Math.cos(a) * r], [0.05, 0.035, 0.34], {rot: [0, a, 0]});
		k.box('alu', [Math.sin(a) * 0.33, 0.035, Math.cos(a) * 0.33], [0.05, 0.06, 0.05], {rot: [0, a, 0]});
	}
	k.box('alu', [0, 0.16, 0], [0.05, 0.16, 0.05]);
	k.box('black', [0, SEAT_TOP - 0.115, 0], [0.2, 0.03, 0.2]);
	// сиденье с боковыми валиками
	k.box('chair', [0, SEAT_TOP - 0.05, 0.03], [0.5, 0.1, 0.5], {uv: 3});
	k.box('chairAccent', [-0.27, SEAT_TOP - 0.03, 0.03], [0.05, 0.11, 0.48]);
	k.box('chairAccent', [0.27, SEAT_TOP - 0.03, 0.03], [0.05, 0.11, 0.48]);
	// спинка, чуть откинута
	k.push([0, SEAT_TOP, -0.2], [-0.1, 0, 0]);
	k.box('chair', [0, 0.42, 0], [0.46, 0.84, 0.09], {uv: 3});
	k.box('chairAccent', [-0.25, 0.4, 0.015], [0.05, 0.8, 0.1]);
	k.box('chairAccent', [0.25, 0.4, 0.015], [0.05, 0.8, 0.1]);
	k.box('chair', [0, 0.97, 0], [0.4, 0.3, 0.09], {uv: 3});
	k.box('chairAccent', [0, 1.125, 0], [0.4, 0.02, 0.095]);
	// «крылья» на уровне плеч — видны из-за спины ведущего
	k.box('chair', [-0.29, 0.62, 0.03], [0.1, 0.34, 0.1], {uv: 3});
	k.box('chair', [0.29, 0.62, 0.03], [0.1, 0.34, 0.1], {uv: 3});
	k.box('chairAccent', [-0.345, 0.62, 0.035], [0.02, 0.34, 0.11]);
	k.box('chairAccent', [0.345, 0.62, 0.035], [0.02, 0.34, 0.11]);
	// подушка под голову
	k.box('chairPad', [0, 0.86, 0.055], [0.24, 0.12, 0.05]);
	k.pop();
	// подлокотники
	for (const sx of [-1, 1]) {
		k.box('black', [sx * 0.33, SEAT_TOP + 0.07, -0.02], [0.03, 0.24, 0.04]);
		k.box('black', [sx * 0.33, SEAT_TOP + 0.2, 0.03], [0.07, 0.03, 0.26]);
	}
	return k.build();
};
