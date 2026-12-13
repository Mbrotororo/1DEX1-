import * as THREE from 'three';

// План студии (метры). Ведущий сидит лицом к камере (+z), камера смотрит на него
// спереди; +x — правая сторона кадра. Задняя стена — за спиной ведущего, на ней справа
// доска с листами серверов. Все точки, к которым тянется рука (ячейки доски, лоток с
// изумрудами и углём, лампа), берутся отсюда.

export const WALL_Z = -2.7; // задняя стена
export const ROOM = {x0: -4.8, x1: 4.8, h: 3.3, z1: 7};

// кресло и посадка: таз на высоте HIP, ступни стоят на крестовине кресла
export const SEAT = new THREE.Vector3(0, 0, 0.16); // ось кресла
export const HIP = 0.45;
export const SEAT_TOP = HIP - 0.1125;

// стол
export const DESK = {x: 0, z: 0.87, w: 2.5, d: 0.86, top: 0.75, thick: 0.05};
export const DESK_Z0 = DESK.z - DESK.d / 2; // ближний к ведущему край

// предметы на столе
export const LAMP = new THREE.Vector3(-0.98, DESK.top, 1.0); // основание лампы
export const LAMP_HEAD = new THREE.Vector3(-0.78, DESK.top + 0.46, 0.98);
export const SWITCH = new THREE.Vector3(-0.5, DESK.top, 0.66); // выключатель лампы на проводе: до него дотягивается правая рука
export const TRAY = new THREE.Vector3(0.46, DESK.top, 0.7); // лоток: слева изумруды, справа уголь
export const TRAY_EMERALD = new THREE.Vector3(0.39, DESK.top + 0.07, 0.7);
export const TRAY_COAL = new THREE.Vector3(0.53, DESK.top + 0.07, 0.7);
export const LAPTOP = new THREE.Vector3(0.9, DESK.top, 0.84);
export const MUG = new THREE.Vector3(-0.5, DESK.top, 1.08);
export const MIC = new THREE.Vector3(-0.2, 1.03, 0.55); // головка микрофона: сбоку и ниже губ, лицо открыто
export const MIC_CLAMP = new THREE.Vector3(-1.08, DESK.top, 0.56);

// доска на задней стене
export const BOARD = {x: 2.05, y: 1.66, z: WALL_Z + 0.05, w: 2.6, h: 1.7};
export const SHEET = 0.52; // сторона листа
export const SHEET_Y = 2.0;
export const sheetX = (s: number) => BOARD.x + (s - 1) * 0.82;
export const CELL = 0.108; // сторона ячейки
export const CELL_GAP = 0.128;
export const CELL_Y = 1.4;
export const CELL_Z = BOARD.z + 0.05;
export const cellPos = (s: number, c: number, out = new THREE.Vector3()) => out.set(sheetX(s) + (c - 2) * CELL_GAP, CELL_Y, CELL_Z);

// где стоит ведущий у доски: чтобы положить предмет (лицом к стене) и чтобы рассказывать (вполоборота к камере)
export const standAt = (s: number, out = new THREE.Vector3()) => out.set(sheetX(s) - 0.12, 0, WALL_Z + 0.78);
export const PRESENT = new THREE.Vector3(0.95, 0, -1.55);

// зеркало относительно середины доски: всё, что у третьего листа, отражено
export const mirX = (x: number, mir: boolean) => (mir ? 2 * BOARD.x - x : x);

export const SERVERS = ['hw', 'ft', 'rw'] as const;
export type Server = (typeof SERVERS)[number];
