// Тайминг ролика в долях трека и камера.
import * as THREE from 'three';
import {BEAT, DROP_BEAT, END_BEAT, GROUP_BEAT, GROUP_DROP, PAIR_BEATS, PC_FROM_BEAT, PC_TO_BEAT, SPAWN_BEAT, beatTime} from './config';

export const beatAt = (t: number) => t / BEAT;
const frac = (v: number) => v - Math.floor(v);
const clamp01 = (v: number) => Math.min(1, Math.max(0, v));
export const smooth = (v: number) => {
	const k = clamp01(v);
	return k * k * (3 - 2 * k);
};
export const easeInOut = (v: number) => {
	const k = clamp01(v);
	return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
};
export const easeOut = (v: number) => 1 - Math.pow(1 - clamp01(v), 3);
export const easeIn = (v: number) => Math.pow(clamp01(v), 3);

// Бочка: в этом треке в каждом такте бьют доли 1–3, четвёртая — пустая.
// После брейка (40 с): удар на GROUP_BEAT, потом только сильные доли тактов,
// разгон на 104–106, тишина на 107 и второй дроп — бочка на каждую долю.
export const isKick = (beat: number) => {
	const i = Math.floor(beat);
	if (i < 0) return false;
	if (i < DROP_BEAT) return i % 4 !== 3 && i >= 4;
	if (i < END_BEAT) return i % 4 !== 3;
	if (i === GROUP_BEAT) return true;
	if (i > GROUP_BEAT && i < 100) return i % 4 === 0;
	if (i >= 104 && i <= 106) return true;
	if (i === 170 || i === 171) return false; // тишина перед концом
	return i >= GROUP_DROP;
};

// Импульс 1 -> 0 после каждого удара бочки
export const kickPulse = (t: number) => {
	const b = beatAt(t);
	if (!isKick(b)) return 0;
	return Math.exp(-frac(b) * 5.5);
};

// Индекс пары, которая сейчас на сцене (с учётом анимации смены)
export const pairIndex = (beat: number) => {
	let k = 0;
	for (let i = 0; i < PAIR_BEATS.length; i++) if (beat >= PAIR_BEATS[i]) k = i;
	return k;
};

// Стиль кадра: яркий (логотип, снег) или неоновая сцена с панелями света.
// Меняется каждые 8 долей после дропа, как в эдитах, — с жёсткой склейкой.
export const isNeon = (beat: number) => {
	if (beat < DROP_BEAT || beat >= END_BEAT) return false;
	return Math.floor((beat - DROP_BEAT) / 8) % 2 === 0;
};

export const LOOK_SWITCHES: number[] = [];
for (let b = DROP_BEAT; b <= END_BEAT; b += 8) LOOK_SWITCHES.push(b);

// Вспышки: большая — на дропе и смене пары, маленькая — на смене стиля
export const flashAt = (t: number) => {
	const b = beatAt(t);
	let v = 0;
	const hit = (at: number, power: number, len: number) => {
		const d = (b - at) * BEAT;
		if (d >= -0.03 && d < len) v = Math.max(v, power * Math.exp(-Math.max(0, d) * (4.2 / len)));
	};
	hit(DROP_BEAT, 1, 0.55);
	for (const p of PAIR_BEATS.slice(1)) hit(p, 0.95, 0.5);
	for (const s of LOOK_SWITCHES) hit(s, 0.45, 0.28);
	hit(END_BEAT, 0.6, 0.6);
	hit(GROUP_BEAT, 1, 0.6);
	hit(GROUP_DROP, 0.9, 0.5);
	hit(SPAWN_BEAT, 1, 0.7); // телепорт на спавн
	return Math.min(1, v);
};

export const PC_FROM = beatTime(PC_FROM_BEAT);
export const PC_TO = beatTime(PC_TO_BEAT);

// ---------------------------------------------------------------- камера
type Shot = {
	from: number; // доля
	to: number;
	// азимут вокруг центра (рад), дистанция, высота камеры, высота/глубина цели, fov
	az: [number, number];
	dist: [number, number];
	y: [number, number];
	ty: [number, number];
	tz: [number, number];
	fov: [number, number];
	roll?: [number, number];
	ease?: (v: number) => number;
};

const SHOTS: Shot[] = [
	// вступление: с высоты над ёлками и логотипом спускаемся к танцорам
	{from: 0, to: DROP_BEAT, az: [0.12, 0], dist: [18, 9.6], y: [8.5, 2.35], ty: [4.6, 2.0], tz: [-6, 0], fov: [42, 37], ease: easeInOut},
	// дроп: фронтальный план, медленный наезд
	{from: DROP_BEAT, to: 20, az: [-0.06, 0.06], dist: [9.4, 8.5], y: [2.4, 2.25], ty: [2.0, 1.95], tz: [0, 0], fov: [37, 37]},
	// вторая пара: облёт слева
	{from: 20, to: 32, az: [-0.36, -0.06], dist: [8.8, 8.4], y: [1.6, 2.0], ty: [2.05, 2.0], tz: [0, 0], fov: [38, 37], roll: [0.03, 0]},
	{from: 32, to: 40, az: [0.34, 0.1], dist: [9.0, 8.4], y: [2.75, 2.3], ty: [1.95, 1.95], tz: [0, 0], fov: [37, 37]},
	// третья пара: отъезд, чтобы было видно, как собирается ПК
	{from: 40, to: 48, az: [0, 0.08], dist: [10.0, 12.4], y: [1.7, 2.1], ty: [2.6, 3.4], tz: [-1.5, -3], fov: [38, 38], ease: easeOut},
	// длиннофокусный план на ПК: он крупно за спинами, танцоры по пояс спереди
	{from: 48, to: 56, az: [-0.14, 0.06], dist: [19.2, 18.2], y: [2.5, 2.6], ty: [4.3, 4.25], tz: [-8.6, -8.6], fov: [27, 26.5], ease: easeInOut},
	{from: 56, to: 60, az: [0.12, 0.34], dist: [10.2, 9.8], y: [1.85, 1.9], ty: [2.6, 2.5], tz: [-2, -1.6], fov: [38, 37]},
	// четвёртая пара: низкий героический ракурс
	{from: 60, to: 68, az: [0.04, -0.04], dist: [7.9, 7.3], y: [1.0, 1.15], ty: [2.15, 2.1], tz: [0, 0], fov: [41, 40]},
	{from: 68, to: END_BEAT, az: [0.28, 0.02], dist: [9.2, 8.0], y: [2.5, 2.25], ty: [2.0, 1.95], tz: [0, 0], fov: [37, 36]},
	// брейк: поза тройки, лёгкий наезд
	{from: END_BEAT, to: GROUP_BEAT, az: [0.02, 0], dist: [8.0, 7.6], y: [2.25, 2.15], ty: [1.95, 1.9], tz: [0, 0], fov: [36, 35.5]},
	// удар на 40-й секунде: камера отъезжает, прилетают все — в кадре все девять
	{from: GROUP_BEAT, to: 86, az: [0, 0.1], dist: [7.6, 13.6], y: [2.15, 4.8], ty: [1.9, 1.35], tz: [0, -1], fov: [35.5, 39], ease: easeOut},
	{from: 86, to: 98, az: [0.1, -0.14], dist: [13.6, 13.0], y: [4.8, 4.1], ty: [1.35, 1.4], tz: [-1, -1], fov: [39, 39], ease: easeInOut},
	{from: 98, to: GROUP_DROP, az: [-0.14, -0.04], dist: [13.0, 12.2], y: [4.1, 3.6], ty: [1.4, 1.45], tz: [-1, -1], fov: [39, 38.5]},
	// второй дроп: склейка чуть ниже и ближе, медленный облёт
	{from: GROUP_DROP, to: SPAWN_BEAT, az: [0.06, 0.16], dist: [11.2, 11.8], y: [2.9, 3.3], ty: [1.55, 1.55], tz: [-1, -1], fov: [40, 40]},
	// спавн: все появляются из лучей портала
	{from: SPAWN_BEAT, to: 120, az: [0.05, 0.12], dist: [12.5, 13.5], y: [2.6, 3.2], ty: [2.0, 2.2], tz: [-1.2, -1.2], fov: [42, 41]},
	// кран вверх и назад: открывается весь спавн — лиса, надпись, ёлка
	{from: 120, to: 128, az: [0.12, 0.3], dist: [13.5, 30], y: [3.2, 13], ty: [2.2, 12], tz: [-1.2, -14], fov: [41, 48], ease: easeInOut},
	// облёт слева
	{from: 128, to: 136, az: [-0.5, -0.2], dist: [17, 15], y: [5.5, 3.8], ty: [2.4, 1.9], tz: [-1.2, -1.2], fov: [40, 40], ease: easeInOut},
	// низкий план, проезд вдоль первого ряда
	{from: 136, to: 144, az: [0.32, -0.3], dist: [10.8, 10.4], y: [1.2, 1.4], ty: [2.3, 2.3], tz: [-0.8, -0.8], fov: [44, 44]},
	// сверху справа
	{from: 144, to: 152, az: [0.62, 0.28], dist: [18, 16], y: [8, 5.8], ty: [1.6, 1.8], tz: [-1.2, -1.2], fov: [40, 40], ease: easeInOut},
	// фронтальный наезд
	{from: 152, to: 160, az: [-0.12, 0.1], dist: [16, 13.8], y: [3.6, 3.1], ty: [2.0, 2.0], tz: [-1.2, -1.2], fov: [40, 40]},
	// финал: пролёт титулов, общая поза, лёгкий отъезд
	{from: 160, to: 174, az: [0.06, -0.04], dist: [14.6, 18], y: [3.3, 3.0], ty: [2.0, 5.2], tz: [-1.2, -1.2], fov: [40, 44], ease: easeInOut},
];

export type CameraState = {position: THREE.Vector3; quaternion: THREE.Quaternion; fov: number};

const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export const cameraAt = (t: number): CameraState => {
	const b = beatAt(t);
	let shot = SHOTS[0];
	for (const s of SHOTS) if (b >= s.from) shot = s;
	const u = (shot.ease ?? ((v: number) => v))(clamp01((b - shot.from) / (shot.to - shot.from)));
	const az = lerp(shot.az[0], shot.az[1], u);
	const dist = lerp(shot.dist[0], shot.dist[1], u);
	const ty = lerp(shot.ty[0], shot.ty[1], u);
	const tz = lerp(shot.tz[0], shot.tz[1], u);
	let fov = lerp(shot.fov[0], shot.fov[1], u);
	const roll = shot.roll ? lerp(shot.roll[0], shot.roll[1], u) : 0;

	// плавное «дыхание» камеры
	const swayX = Math.sin(t * 0.7) * 0.06;
	const swayY = Math.sin(t * 0.9 + 1) * 0.04;

	// удар бочки — короткий зум; на дропе и сменах пары — тряска
	const kick = kickPulse(t);
	fov -= kick * 0.9;
	let shake = 0;
	for (const p of [DROP_BEAT, ...PAIR_BEATS.slice(1), GROUP_BEAT, GROUP_DROP, SPAWN_BEAT]) {
		const d = (b - p) * BEAT;
		if (d >= 0 && d < 0.6) shake = Math.max(shake, Math.exp(-d * 7));
	}
	const sx = Math.sin(t * 61) * 0.05 * shake;
	const sy = Math.cos(t * 53) * 0.04 * shake;

	const target = new THREE.Vector3(0, ty, tz);
	const position = new THREE.Vector3(
		Math.sin(az) * dist + swayX + sx,
		lerp(shot.y[0], shot.y[1], u) + swayY + sy,
		tz + Math.cos(az) * dist,
	);
	const m = new THREE.Matrix4().lookAt(position, target, new THREE.Vector3(0, 1, 0));
	const quaternion = new THREE.Quaternion().setFromRotationMatrix(m);
	if (roll) quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), roll));
	return {position, quaternion, fov};
};
