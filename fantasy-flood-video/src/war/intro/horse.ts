import * as THREE from 'three';
import type {HorseCoat} from '../assets';
import {K} from '../rig';

// Конь как в Minecraft (модель лошади игры 1:1: туловище 10×10×22, шея,
// голова с мордой, уши, грива, хвост, четыре ноги, текстуры игры) и его ход:
// шаг и галоп. Конь идёт по пути с временем; фаза шага считается по
// пройденному пути, поэтому ноги не скользят.

// пиксель коня в блоках: в игре конь в 1.1 раза крупнее своей модели,
// а бойцы у нас в 1.17 раза крупнее игрока — так же увеличиваем и коня
export const HK = K * 1.1;

export type MountKey = {t: number; p: THREE.Vector3};
export type Mount = {
	id: string;
	coat: HorseCoat;
	keys: MountKey[]; // точки пути (y — высота земли), между ними — по прямой
	table: {t0: number; dt: number; pos: Float32Array; face: Float32Array; phase: Float32Array; speed: Float32Array};
	rear?: [number, number]; // встаёт на дыбы: начало и длина
	ground?: (x: number, z: number) => number;
	show?: number; // с какого момента конь в кадре (раньше — ещё не приехал)
};

const STEP = 1 / 60;

// путь коня: опорные точки → сглаженная таблица положения, направления,
// скорости и фазы шага (галоп — длинный шаг, шаг — короткий)
export const makeMount = (id: string, coat: HorseCoat, keys: [number, THREE.Vector3][], ground?: (x: number, z: number) => number, rear?: [number, number], face0?: number): Mount => {
	const ks: MountKey[] = keys.map(([t, p]) => ({t, p}));
	const t0 = ks[0].t;
	const t1 = ks[ks.length - 1].t + 4;
	const n = Math.ceil((t1 - t0) / STEP) + 1;
	const raw = (t: number) => {
		if (t <= ks[0].t) return ks[0].p.clone();
		for (let i = 1; i < ks.length; i++)
			if (t <= ks[i].t) {
				const a = ks[i - 1];
				const b = ks[i];
				return a.p.clone().lerp(b.p, (t - a.t) / (b.t - a.t));
			}
		return ks[ks.length - 1].p.clone();
	};
	// сглаживание пути окном ±0.35 с — повороты плавные
	const pos = new Float32Array(n * 3);
	const W = 0.35;
	for (let i = 0; i < n; i++) {
		const t = t0 + i * STEP;
		const acc = new THREE.Vector3();
		let wsum = 0;
		for (let j = -6; j <= 6; j++) {
			const wj = 1 - Math.abs(j) / 7;
			acc.addScaledVector(raw(t + (j / 6) * W), wj);
			wsum += wj;
		}
		acc.multiplyScalar(1 / wsum);
		if (ground) acc.y = smoothGround(ground, acc.x, acc.z);
		pos[i * 3] = acc.x;
		pos[i * 3 + 1] = acc.y;
		pos[i * 3 + 2] = acc.z;
	}
	const face = new Float32Array(n);
	const speed = new Float32Array(n);
	const phase = new Float32Array(n);
	// начальное направление — на первую точку пути, отличную от старта (или face0)
	const next = ks.find((k) => k.p.distanceTo(ks[0].p) > 0.01);
	let lastF = face0 ?? (next ? Math.atan2(next.p.x - ks[0].p.x, next.p.z - ks[0].p.z) : 0);
	let ph = 0;
	for (let i = 0; i < n; i++) {
		const a = Math.max(0, i - 3);
		const b = Math.min(n - 1, i + 3);
		const dx = pos[b * 3] - pos[a * 3];
		const dz = pos[b * 3 + 2] - pos[a * 3 + 2];
		const v = Math.hypot(dx, dz) / ((b - a) * STEP || 1);
		speed[i] = v;
		if (v > 0.25) lastF = Math.atan2(dx, dz);
		face[i] = lastF;
		// длина шага: шагом ~1.6 блока, галопом ~4.2
		const g = Math.min(1, v / 7);
		const stride = 1.6 + 2.6 * g;
		ph += (v / stride) * STEP;
		phase[i] = ph;
	}
	// направление без скачков через ±PI
	for (let i = 1; i < n; i++) {
		let d = face[i] - face[i - 1];
		while (d > Math.PI) d -= Math.PI * 2;
		while (d < -Math.PI) d += Math.PI * 2;
		face[i] = face[i - 1] + d;
	}
	return {id, coat, keys: ks, table: {t0, dt: STEP, pos, face, phase, speed}, rear, ground};
};

// земля под копытами без ступенек: среднее высот блоков вокруг
const smoothGround = (ground: (x: number, z: number) => number, x: number, z: number) => {
	let s = 0;
	let c = 0;
	for (let i = -2; i <= 2; i++)
		for (let j = -2; j <= 2; j++) {
			s += ground(x + i * 0.7, z + j * 0.7);
			c++;
		}
	return s / c;
};

const lookup = (m: Mount, t: number) => {
	const T = m.table;
	const f = Math.min(T.face.length - 1.001, Math.max(0, (t - T.t0) / T.dt));
	const i = Math.floor(f);
	const k = f - i;
	const L = (arr: Float32Array, stride = 1, o = 0) => arr[i * stride + o] * (1 - k) + arr[(i + 1) * stride + o] * k;
	return {pos: new THREE.Vector3(L(T.pos, 3, 0), L(T.pos, 3, 1), L(T.pos, 3, 2)), face: L(T.face), phase: L(T.phase), speed: L(T.speed)};
};

// Поза коня в момент t: где стоит, куда смотрит, углы ног, шеи и хвоста,
// подскок туловища. Седло (для всадника) — тоже отсюда.
export type HorsePose = {
	pos: THREE.Vector3;
	face: number;
	pitch: number; // наклон туловища (вверх по склону, на дыбы)
	bob: number; // подскок в блоках
	legs: [number, number, number, number]; // ПЗ, ЛЗ, ПП, ЛП (правая задняя, левая задняя, правая передняя, левая передняя)
	neck: number; // наклон шеи (вперёд-вниз — плюс)
	tail: number;
	gallop: number; // 0 — стоит, 1 — галоп
};

export const horseAt = (m: Mount, t: number): HorsePose => {
	const L = lookup(m, t);
	const g = Math.min(1, L.speed / 7);
	const moving = Math.min(1, L.speed / 0.6);
	const a = L.phase * Math.PI * 2;
	// шаг (четырёхтактный) → галоп (задние почти вместе, потом передние)
	const offs = [0, 0.5 - 0.38 * g, 0.25 + 0.25 * g, 0.75 - 0.13 * g].map((o) => o * Math.PI * 2);
	const amp = (0.45 + 0.55 * g) * moving;
	const legs = offs.map((o) => Math.sin(a + o) * amp) as HorsePose['legs'];
	// наклон по склону: высота земли впереди и сзади
	let pitch = 0;
	if (m.ground) {
		const fw = new THREE.Vector3(Math.sin(L.face), 0, Math.cos(L.face));
		const front = L.pos.clone().addScaledVector(fw, 0.9);
		const back = L.pos.clone().addScaledVector(fw, -0.9);
		pitch = -Math.atan2(smoothGround(m.ground, front.x, front.z) - smoothGround(m.ground, back.x, back.z), 1.8) * 0.8;
	}
	pitch += Math.sin(a * 2 - 0.6) * 0.05 * g * moving;
	let neck = Math.PI / 6 + 0.12 * g * moving + Math.sin(a * 2) * 0.08 * g * moving;
	// стоит — изредка опускает голову и машет хвостом
	const idle = 1 - moving;
	neck += idle * 0.1 * Math.max(0, Math.sin(t * 0.7 + m.id.length));
	let tail = Math.PI / 6 + 0.75 * g * moving + Math.sin(t * 9 + m.id.length) * 0.06 * g + idle * 0.05 * Math.sin(t * 1.3 + m.id.length);
	let bob = Math.abs(Math.sin(a)) * 0.12 * g * moving;
	// на дыбы: задние ноги под себя, передние вверх
	if (m.rear) {
		const [r0, rl] = m.rear;
		const k = Math.max(0, Math.min(1, (t - r0) / 0.35)) * Math.max(0, Math.min(1, (r0 + rl - t) / 0.4));
		const s = k * k * (3 - 2 * k);
		pitch -= 0.85 * s;
		legs[0] += 0.5 * s;
		legs[1] += 0.45 * s;
		legs[2] -= (1.1 + Math.sin(t * 9) * 0.35) * s;
		legs[3] -= (1.1 + Math.sin(t * 9 + 1.5) * 0.35) * s;
		neck -= 0.5 * s;
		tail += 0.3 * s;
		bob += 0.05 * s;
	}
	return {pos: L.pos, face: L.face, pitch, bob, legs, neck, tail, gallop: g * moving};
};

// Матрица туловища коня (в пикселях модели), из неё — седло
// Модель игры: y вниз, перёд в -z; у нас y вверх, перёд в +z: (x, 24 - y, -z).
export const HIND_PIVOT = new THREE.Vector3(0, 10, -7); // ось наклона — над задними ногами
export const horseRoot = (h: HorsePose) => {
	const m = new THREE.Matrix4().compose(h.pos.clone().add(new THREE.Vector3(0, h.bob, 0)), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), h.face), new THREE.Vector3(HK, HK, HK));
	// наклон всего коня вокруг задних ног
	const pv = h.pitch < 0 ? HIND_PIVOT : new THREE.Vector3(0, 10, 0);
	m.multiply(new THREE.Matrix4().makeTranslation(pv.x, pv.y, pv.z));
	m.multiply(new THREE.Matrix4().makeRotationX(h.pitch));
	m.multiply(new THREE.Matrix4().makeTranslation(-pv.x, -pv.y, -pv.z));
	return m;
};

// точка седла: верх спины над серединой туловища (в пикселях модели)
export const SADDLE = new THREE.Vector3(0, 22.3, -0.5);
export const saddleAt = (h: HorsePose) => {
	const m = horseRoot(h);
	const p = SADDLE.clone().applyMatrix4(m);
	return {p, m};
};
