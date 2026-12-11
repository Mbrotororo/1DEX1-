import * as THREE from 'three';
import {BOW_DOWN} from '../anim';
import {groundHeight} from '../Battlefield';
import type {Clock} from '../clock';
import {REST, type FPose} from '../rig';
import {headAt} from '../stage';
import {HORSE_COATS} from '../assets';
import {Stage, faceTo, v3, type Puppet} from '../film/kit';
import {HW_ORDER, NIGHT, WALK_A, WALK_B, cam, cuts, fixed, fn, guardArms, type Built} from '../film/common';
import {lerp, scene, sm, type SceneDef} from '../film/scene';
import {horseAt, makeMount, type Mount} from './horse';
import {RIDE, RIDE_SWORD, dismount, ride} from './kit';

// Начало фильма, часть 3: все ютуберы HolyWorld встречаются в горах (на плато
// к северу от поля), под «Я свободен» скачут вниз по склону между елями и
// медленно выходят на поле — встают в строй, как в начале середины фильма.
// Одна постановка, три сцены — три окна в ней. Места на плато и путь вниз
// выбраны по блокам: ни конь, ни всадник не задевают лапы елей.

const LEN = 51.5;
const WIN = {gather: [0, 20], ride: [20, 37.5], arrive: [37.5, 51.5]} as const;

// ------------------------------------------------------------------ кто где
// Поляна на плато (высота 22): шестеро ждут в «кармане» между елями (север),
// трое — с юга. Четверо приезжают с северо-востока — между елями и башней —
// и встают посередине, между двумя группами.
const WAITING: [string, number, number][] = [
	['bain', 3.0, -73.6],
	['new1', 5.6, -73.4],
	['smyrf', 2.8, -76.2],
	['vasabi', 7.6, -74.8],
	['new2', 5.4, -76.0],
	['drevchik', 4.2, -78.4],
	['bloodu', 3.2, -64.4],
	['new4', 5.6, -64.8],
	['new3', 7.4, -64.0],
];
const MEET = v3(9.0, 0, -70.4);
// приезд: [кто, где встал z, где встал x, когда выехал из-за елей]
const ARRIVE: [string, number, number, number][] = [
	['me', -70.4, 7.8, 4.6],
	['nefor', -68.6, 10.6, 5.0],
	['zako', -71.9, 10.2, 5.4],
	['deadlonely', -70.5, 12.0, 5.8],
];
const ARRIVE_IDS = new Set(ARRIVE.map((a) => a[0]));
const arriveT = (id: string) => ARRIVE.find((a) => a[0] === id)?.[3] ?? -1e9;
// порядок в колонне: впереди 1DEX1, за ним Нефор, Зако, Дедлонели, потом
// северная группа (ближние к спуску первыми) и южная (с запада на восток)
const COLUMN = ['me', 'nefor', 'zako', 'deadlonely', 'bain', 'new1', 'smyrf', 'vasabi', 'new2', 'drevchik', 'bloodu', 'new4', 'new3'];
const lineX = (id: string) => (HW_ORDER.indexOf(id) - 6) * 2.05;
const lineZ = (id: string) => -8 - Math.abs(lineX(id)) * 0.07;
// где встаёт конь у края поля: две группы по бокам постамента (он x -6..7, z -24..-11)
const horseX = (id: string) => (lineX(id) < 0 ? lineX(id) - 6.95 : lineX(id) + 9.0);
// спуск: с плато на запад вниз, через узкое место между елями (x -6.75, z -55..-51)
const DESCENT = [v3(-4.5, 0, -66.5), v3(-8.5, 0, -61.5), v3(-8.3, 0, -58), v3(-6.75, 0, -55), v3(-6.75, 0, -50.8), v3(-9.6, 0, -46.5), v3(-10, 0, -40.5), v3(-7, 0, -36.5), v3(-4, 0, -32)];
const ENTRY = DESCENT[0];
const PASS = v3(1.5, 0, -68.4); // между валуном (x -2.5..1, z -67..-64) и елями
const FOOT = DESCENT[DESCENT.length - 1]; // низ склона: отсюда каждый к своему месту
const STOP_Z = -24.5; // кони встают у края поля
const TURN_Z = -10.2; // пешком: вдоль постамента до сюда, потом в строй
const T_ENTRY = 22.2; // 1DEX1 у начала спуска (сорвался в 20.0 — громкая часть «Я свободен»)
const GAP = 0.45;
const GALLOP = 8.0; // по плато
const DOWN = 7.0; // по склону
const WALK_V = 2.5;

const G = (x: number, z: number) => groundHeight(x, z);

// Пешком по точкам (лицом по ходу), ноги — шаг, оружие наготове; в конце —
// повернуться к face и встать в позу end.
const walkPath = (p: Puppet, t0: number, t1: number, pts: THREE.Vector3[], face: number, end: FPose) => {
	const path = p.a.path!;
	const from = path[path.length - 1].p.clone();
	const all = [from, ...pts];
	const lens = all.slice(1).map((q, i) => q.distanceTo(all[i]));
	const total = lens.reduce((s, x) => s + x, 0);
	let t = t0;
	path.push({t: t0, p: from.clone(), f: path[path.length - 1].f, e: 'lin'});
	all.slice(1).forEach((q, i) => {
		const a = all[i];
		const dt = ((t1 - t0) * lens[i]) / total;
		const f = Math.atan2(q.x - a.x, q.z - a.z);
		const k = Math.min(0.3, dt * 0.5) / dt;
		path.push({t: t + dt * k, p: a.clone().lerp(q, k), f, e: 'lin'}, {t: t + dt, p: q.clone(), f, e: 'lin'});
		t += dt;
	});
	path.push({t: t1 + 0.5, p: all[all.length - 1].clone(), f: face, e: 'io'});
	p.hold(t0);
	let i = 0;
	for (let s = t0 + 0.05; s < t1 - 0.1; s += 0.38, i++) p.key(s, guardArms(i % 2 ? WALK_B : WALK_A, p.guard), 'lin');
	p.key(t1 + 0.2, guardArms(WALK_A, p.guard));
	p.key(t1 + 0.8, end, 'io');
};

// поза в строю, как в первом кадре середины фильма
const linePose = (id: string, p: Puppet): FPose => (id === 'smyrf' ? BOW_DOWN : id === 'me' || id === 'nefor' ? REST : p.guard);

// ------------------------------------------------------------------ постановка
const build = () => {
	const st = new Stage();
	const mounts: Mount[] = [];
	const riders: Record<string, Puppet> = {};
	const stopAt: Record<string, number> = {};
	const start: Record<string, {p: THREE.Vector3; f: number}> = {};
	const coatOf = (i: number) => HORSE_COATS[(i * 3 + 1) % HORSE_COATS.length];

	WAITING.forEach(([id, x, z]) => (start[id] = {p: v3(x, 0, z), f: faceTo(v3(x, 0, z), MEET)}));
	ARRIVE.forEach(([id, z, x]) => (start[id] = {p: v3(x, 0, z), f: -Math.PI / 2}));

	COLUMN.forEach((id, k) => {
		const s = start[id];
		const keys: [number, THREE.Vector3][] = [];
		if (ARRIVE_IDS.has(id)) {
			// с северо-востока: по проходу между елями и башней, потом на запад к своим
			const t = arriveT(id);
			const {x, z} = s.p;
			const mid = id === 'nefor' ? [v3(12.0, 0, -70.0)] : id === 'zako' ? [v3(11.4, 0, -71.2)] : [];
			const way = [v3(30, 0, -87), v3(19.2, 0, -81.5), v3(19.2, 0, -75), v3(15.5, 0, -70.8), ...mid, v3(x + 0.7, 0, z), s.p.clone()];
			const sp = [7.5, 7.5, 7.0, 6.0, 4.0, 1.4];
			keys.push([t - 1.8, way[0]]);
			let tt = t - 1.8;
			way.slice(1).forEach((q, i) => {
				tt += way[i].distanceTo(q) / (i === way.length - 2 ? sp[5] : sp[Math.min(i, 4)]);
				keys.push([tt, q]);
			});
		} else keys.push([0, s.p.clone()]);
		// вниз по склону: к началу спуска, по прямой между елями, внизу — к своему месту
		const tA = T_ENTRY + GAP * k;
		// из «кармана» на севере — сперва на юг из-под елей; все — севернее валуна у края плато, потом к спуску
		const out = [...(s.p.z < -73 ? [v3(3.6, 0, -71.2)] : []), PASS];
		const toEntry = [s.p, ...out, ENTRY].reduce((d, q, i, arr) => (i ? d + arr[i - 1].distanceTo(q) : 0), 0);
		const dep = tA - 0.45 - toEntry / GALLOP;
		const hx = horseX(id);
		const side = Math.sign(hx);
		const route = side < 0 ? [v3(-6, 0, -27.8), v3(hx, 0, -26.8), v3(hx, 0, STOP_Z)] : [v3(6, 0, -28), v3(hx, 0, -26.8), v3(hx, 0, STOP_Z)];
		const speeds = [7.5, 6.5, 3.2];
		keys.push([dep, s.p.clone()]);
		out.forEach((q, i) => {
			const rest = [q, ...out.slice(i + 1), ENTRY].reduce((d, r, j, arr) => (j ? d + arr[j - 1].distanceTo(r) : 0), 0);
			keys.push([tA - rest / GALLOP, q]);
		});
		keys.push([tA, ENTRY.clone()]);
		let t = tA;
		DESCENT.slice(1).forEach((q, i) => {
			t += DESCENT[i].distanceTo(q) / DOWN;
			keys.push([t, q.clone()]);
		});
		let from = FOOT;
		route.forEach((q, i) => {
			t += from.distanceTo(q) / speeds[i];
			keys.push([t, q]);
			from = q;
		});
		stopAt[id] = t;
		// 1DEX1: конь встаёт на дыбы перед стартом
		const m = makeMount(`hw_${id}`, coatOf(k), keys, G, id === 'me' ? [18.75, 1.05] : undefined, ARRIVE_IDS.has(id) ? undefined : s.f);
		if (ARRIVE_IDS.has(id)) m.show = arriveT(id) - 0.6;
		mounts.push(m);

		const p = st.add(id, s.p.clone(), s.f, RIDE);
		const base = p.a.def.right ? RIDE_SWORD : RIDE;
		// приветствие: девять поднимают оружие; 1DEX1 на словах указывает вперёд
		const pose = (t: number): FPose => {
			let q: FPose = base;
			if (!ARRIVE_IDS.has(id)) {
				const up = sm(11.8 + (k % 3) * 0.12, 12.3 + (k % 3) * 0.12, t) * (1 - sm(14.0, 14.6, t));
				q = {...q, aRf: q.aRf + 1.9 * up, aRo: q.aRo + 0.25 * up, eR: q.eR - 0.4 * up, hp: q.hp - 0.15 * up};
			}
			if (id === 'me') {
				const say = sm(16.3, 16.7, t) * (1 - sm(18.6, 19.0, t));
				const go = sm(19.6, 20.1, t) * (1 - sm(23, 24, t));
				q = {...q, aRf: q.aRf + 1.3 * say + 0.8 * go, aRo: q.aRo + 0.2 * say, eR: q.eR - 0.3 * say, hp: q.hp + say * 0.07 * Math.sin(t * 8.5)};
			}
			return q;
		};
		ride(p, m, 0, LEN, pose, 1 / 12);
		riders[id] = p;
	});

	// у края поля: когда встал последний конь, все спешиваются, идут вдоль
	// постамента (каждый по своей дорожке) и встают в строй
	const allIn = Math.max(...Object.values(stopAt));
	HW_ORDER.forEach((id, i) => {
		const p = riders[id];
		const m = mounts.find((q) => q.id === `hw_${id}`)!;
		const tD = allIn + 0.25 + ((i * 5) % 7) * 0.12;
		// дальше путь всадника не нужен — обрезаем ключи после спешивания
		p.a.keys = p.a.keys.filter((q) => q.t < tD);
		p.a.path = p.a.path!.filter((q) => q.t < tD);
		const land = dismount(p, m, tD, G, 1, p.guard);
		const end = v3(lineX(id), 0, lineZ(id));
		const pts = [v3(land.x, 0, TURN_Z), end];
		const dist = land.distanceTo(pts[0]) + pts[0].distanceTo(end);
		// все трогаются вместе; кто дальше от середины — чуть позже (на косой не догонит соседа)
		const w0 = Math.max(WIN.arrive[0] + 0.4, allIn + 2.2) + Math.abs(lineX(id)) * 0.03;
		walkPath(p, w0, w0 + dist / WALK_V, pts, 0, linePose(id, p));
	});

	// ------------------------------------------------------------------ звуки
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind1', 0.35);
	st.sound(2.5, 'mob/horse/breathe1', 0.4);
	st.sound(3.4, 'mob/horse/idle1', 0.35);
	const hooves = (m: Mount, t0: number, t1: number, v: number) => {
		let i = m.id.length;
		for (let t = t0; t < t1; ) {
			const g = horseAt(m, t).gallop;
			if (g > 0.45) {
				st.sound(t, `mob/horse/gallop${(i++ % 4) + 1}`, v * (0.6 + 0.4 * g));
				t += 0.36;
			} else if (g > 0.06) {
				st.sound(t, `mob/horse/soft${(i++ % 6) + 1}`, v * 0.7);
				t += 0.48;
			} else t += 0.1;
		}
	};
	mounts.slice(0, 4).forEach((m) => hooves(m, 4.0, 8.6, 0.45));
	st.sound(8.0, 'mob/horse/breathe2', 0.5);
	[11.9, 12.05, 12.2].forEach((t, i) => st.sound(t, `item/armor/equip_netherite${i + 1}`, 0.5));
	st.sound(12.1, 'entity/player/attack/sweep1', 0.5);
	st.sound(18.8, 'mob/horse/angry1', 0.9);
	st.sound(19.5, 'mob/horse/jump', 0.6);
	[0, 1, 2, 3, 6].forEach((k) => hooves(mounts[k], 19.8, 36.5, k < 2 ? 0.5 : 0.35));
	st.sound(30.5, 'mob/horse/breathe3', 0.5);
	st.sound(32.6, 'mob/horse/idle2', 0.45);
	HW_ORDER.forEach((id, i) => i % 3 === 0 && st.sound(stopAt[id] + 0.5, 'mob/horse/leather', 0.45));
	for (let t = WIN.arrive[0] + 0.5, i = 0; t < WIN.arrive[0] + 11.5; t += 0.36, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3 + 0.1 * (i % 2));
	st.sound(WIN.arrive[0] + 4, 'ambient/nether/soulsand_valley/wind2', 0.3);
	st.sound(WIN.arrive[0] + 10, 'block/campfire/crackle1', 0.4);

	const b = st.build(LEN + 1);
	return {b, mounts, riders};
};

const C = build();

// окно постановки: время сцены = время постановки (часы со сдвигом)
const windowOf = (b: Built, off: number, len: number): Built => {
	const clock: Clock = {S: (t) => b.clock.S(t + off), F: (s) => b.clock.F(s) - off, speed: (t) => b.clock.speed(t + off)};
	return {...b, clock, sfxScene: b.sfxScene.filter((e) => e.t >= off && e.t < off + len), shakes: []};
};
const rider = (id: string) => C.riders[id].a;
const horse = (id: string) => C.mounts.find((m) => m.id === `hw_${id}`)!;
const hide = (id: string, t: number) => t < arriveT(id) - 0.6;
const mood = () => ({...NIGHT, snow: 0.75});
const atHorse = (id: string, s: number, up = 1.6) => horseAt(horse(id), s).pos.add(v3(0, up, 0));

// ------------------------------------------------------------------ 1. Сбор в горах (20 с)
const sGather = (() => {
	const [off, end] = WIN.gather;
	const b = windowOf(C.b, off, end - off);
	const shots = cuts(b, end - off, [
		// кран над поляной: всадники ждут среди елей
		[0, fixed(v3(2, 36, -55), v3(3, 31, -60.5), v3(4.5, 23, -72.5), v3(5.5, 23, -71.5), 46)],
		// из-за спин южной группы: четверо вылетают из-за елей
		[4.6, fixed(v3(4.2, 25.6, -66.6), v3(4.3, 25.6, -66.8), v3(15.5, 23.8, -71.3), v3(10.5, 23.9, -70.6), 46)],
		// четверо спереди
		[8.4, fn((s, k) => cam(v3(lerp(4.0, 3.8, k), 24.9, lerp(-70.2, -70.1, k)), headAt(rider('me'), s).add(v3(1.2, -0.5, 0.2)), 42))],
		// обратная точка: из-за спин четверых — все поднимают оружие
		[11.5, fixed(v3(16.5, 27.6, -70.6), v3(16.8, 27.7, -70.5), v3(4.5, 23.4, -73.0), v3(4.5, 23.5, -72.8), 50)],
		// 1DEX1: «Все в сборе. Погнали!» — и конь на дыбы
		[16.2, fn((s, k) => cam(v3(lerp(5.2, 5.0, k), 24.9, lerp(-67.8, -67.9, k)), headAt(rider('me'), s).add(v3(0, -0.2, 0)), 40))],
	]);
	return scene('gather', end - off, b, {shots, mood, world: 'field', frozenT: 0, mounts: C.mounts, hide});
})();

// ------------------------------------------------------------------ 2. Скачка вниз по склону
const sRide = (() => {
	const [off, end] = WIN.ride;
	const b = windowOf(C.b, off, end - off);
	const camLow = v3(-9.5, G(-9.5, -68) + 2.4, -68);
	const camGap = v3(-7.5, G(-7.5, -32.5) + 7, -32.5);
	const shots = cuts(b, end - off, [
		// низко у начала спуска: колонна проносится мимо и уходит вниз
		[20, fn((s) => cam(camLow, atHorse('me', s), 44))],
		// в узком месте между елями: колонна выходит из просвета и проносится мимо
		[
			23.2,
			fn((s) => {
				// у подножия камера не смотрит вниз: всадники уходят из кадра снизу
				const L = atHorse('me', s).lerp(atHorse('deadlonely', s), 0.5);
				if (L.z > -40.5) L.set(L.x, G(L.x, -40.5) + 1.6, -40.5);
				return cam(camGap, L, 40);
			}),
		],
		// у края поля: всадники вылетают из леса и расходятся
		[28.6, fixed(v3(0.6, 1.4, -25.4), v3(0.5, 1.45, -25.6), v3(-5.5, 2.6, -34), v3(-4.5, 2.0, -32), 46)],
		// с запада: кони встают, все спешиваются
		[32.4, fixed(v3(-24, 2.6, -21), v3(-23.6, 2.7, -21.4), v3(4, 1.6, -27.5), v3(4, 1.5, -27), 46)],
	]);
	return scene('ride', end - off, b, {shots, mood, world: 'field', frozenT: 0, mounts: C.mounts});
})();

// ------------------------------------------------------------------ 3. Медленно выходят на поле и встают в строй
const sArrive = (() => {
	const [off, end] = WIN.arrive;
	const b = windowOf(C.b, off, end - off);
	const shots = cuts(b, end - off, [
		// спереди сбоку (логотип HW виден спереди): восточная группа идёт мимо постамента к камере
		[off, fixed(v3(16, 2.0, -6), v3(15.8, 2.0, -6.4), v3(10, 1.8, -20), v3(9.6, 1.8, -19), 48)],
		// сбоку, низко: западная группа идёт мимо постамента
		[off + 4.5, fn((s, k) => cam(v3(-25, 1.5, lerp(-20, -13, k)), v3(-10, 1.7, lerp(-17, -10.5, k)), 44))],
		// спереди: встают в строй
		[off + 9, fixed(v3(0.5, 2.3, 4), v3(0.3, 2.2, 1.5), v3(0, 1.8, -9), v3(0, 1.9, -9), 46)],
	]);
	return scene('arrive', end - off, b, {shots, mood, world: 'field', frozenT: 0, mounts: C.mounts});
})();

export const INTRO_C: SceneDef[] = [sGather, sRide, sArrive];
