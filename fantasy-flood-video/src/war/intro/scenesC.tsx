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
// Одна постановка на 50 секунд, три сцены — три окна в ней.

const LEN = 50;
const WIN = {gather: [0, 20], ride: [20, 36], arrive: [36, 50]} as const;

// ------------------------------------------------------------------ кто где
// Девять ждут на поляне между елями (плато на высоте 22 к северу от поля),
// четверо приезжают с востока — из-за башни на краю плато.
const WAITING: [string, number, number][] = [
	['bain', 0.8, -70.5],
	['new2', 1.4, -73.6],
	['drevchik', 2.6, -76.4],
	['new4', 4.8, -78.2],
	['new3', 7.4, -78.8],
	['bloodu', 9.8, -78.6],
	['smyrf', 4.4, -74.6],
	['vasabi', 7.0, -75.6],
	['new1', 3.6, -71.2],
];
const MEET = v3(10, 0, -70);
// приезд: [кто, где встал z, где встал x, когда выехал из-за башни, по какой полосе]
const ARRIVE: [string, number, number, number, number][] = [
	['me', -70.2, 9.6, 4.6, -65.5],
	['nefor', -68.2, 10.0, 4.8, -64.0],
	['zako', -72.2, 10.2, 5.5, -65.5],
	['deadlonely', -70.2, 12.4, 5.9, -64.0],
];
const ARRIVE_IDS = new Set(ARRIVE.map((a) => a[0]));
const arriveT = (id: string) => ARRIVE.find((a) => a[0] === id)?.[3] ?? -1e9;
// порядок в колонне: впереди 1DEX1, за ним Нефор, Зако, Дедлонели, потом остальные
const COLUMN = ['me', 'nefor', 'zako', 'deadlonely', 'bain', 'new1', 'new2', 'smyrf', 'drevchik', 'vasabi', 'new4', 'new3', 'bloodu'];
const lineX = (id: string) => (HW_ORDER.indexOf(id) - 6) * 2.05;
const lineZ = (id: string) => -8 - Math.abs(lineX(id)) * 0.07;
// где встаёт конь у края поля: две группы по бокам постамента (он x -6..7, z -24..-11)
const horseX = (id: string) => (lineX(id) < 0 ? lineX(id) - 6.95 : lineX(id) + 9.0);
const ENTRY = v3(1.5, 0, -63.5); // спуск начинается здесь
const FOOT = v3(1.5, 0, -36); // низ склона: отсюда каждый к своему коню-месту
const STOP_Z = -24.5; // кони встают у края поля
const TURN_Z = -10.2; // пешком: вдоль постамента до сюда, потом в строй
const T_ENTRY = 21.8; // 1DEX1 у начала спуска (сорвался в 20.0 — громкая часть «Я свободен»)
const GAP = 0.5;
const GALLOP = 8.0;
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
			// выезжает галопом из-за башни и тормозит у своих
			const [, , , t, lane] = ARRIVE.find((a) => a[0] === id)!;
			const {x, z} = s.p;
			keys.push([t - 1, v3(29.5, 0, lane + 0.8)], [t, v3(22, 0, lane)], [t + 1.0, v3(x + 4.5, 0, z + (lane - z) * 0.35)], [t + 2.0, v3(x + 0.6, 0, z)], [t + 2.6, s.p.clone()]);
		} else keys.push([0, s.p.clone()]);
		// вниз по склону: к началу спуска, по прямой между елями, внизу — к своему месту
		const tA = T_ENTRY + GAP * k;
		const dep = tA - 0.45 - s.p.distanceTo(ENTRY) / GALLOP;
		const tB = tA + ENTRY.distanceTo(FOOT) / GALLOP;
		const hx = horseX(id);
		const side = Math.sign(hx);
		const route = [v3(side < 0 ? -3.5 : 6, 0, -28), v3(hx, 0, -26.8), v3(hx, 0, STOP_Z)];
		const speeds = [7.5, 6.5, 3.2];
		keys.push([dep, s.p.clone()], [tA, ENTRY.clone()], [tB, FOOT.clone()]);
		let t = tB;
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
		const w0 = 36.4 + ((i * 3) % 5) * 0.12;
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
	[0, 1, 2, 3, 6].forEach((k) => hooves(mounts[k], 19.8, 34, k < 2 ? 0.5 : 0.35));
	st.sound(30.5, 'mob/horse/breathe3', 0.5);
	st.sound(32.6, 'mob/horse/idle2', 0.45);
	HW_ORDER.forEach((id, i) => i % 3 === 0 && st.sound(stopAt[id] + 0.5, 'mob/horse/leather', 0.45));
	for (let t = 36.5, i = 0; t < 47.5; t += 0.36, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3 + 0.1 * (i % 2));
	st.sound(40, 'ambient/nether/soulsand_valley/wind2', 0.3);
	st.sound(46.2, 'block/campfire/crackle1', 0.4);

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
		// кран над поляной: девять всадников ждут среди елей
		[0, fixed(v3(20, 34, -52), v3(15, 30, -59), v3(4, 23, -74), v3(5, 23, -73), 46)],
		// из-за спин ждущих: четверо вылетают из-за башни
		[4.6, fixed(v3(8.6, 26.3, -82.2), v3(8.6, 26.2, -81.6), v3(11.5, 23.4, -69.5), v3(10.6, 23.6, -70), 46)],
		// четверо спереди
		[8.2, fn((s, k) => cam(v3(lerp(6.0, 5.8, k), 24.5, lerp(-68.3, -68.1, k)), headAt(rider('nefor'), s).add(v3(0, -0.4, -1.2)), 48))],
		// обратная точка: из-за спин четверых — девять поднимают оружие
		[11.5, fixed(v3(15.5, 25.8, -68.0), v3(15.6, 25.9, -67.7), v3(4.5, 23.6, -75), v3(4.5, 23.7, -75), 46)],
		// 1DEX1: «Все в сборе. Погнали!» — и конь на дыбы
		[16.2, fn((s, k) => cam(v3(lerp(6.3, 6.1, k), 24.4, lerp(-72.4, -72.6, k)), headAt(rider('me'), s).add(v3(0, -0.3, 0)), 40))],
	]);
	return scene('gather', end - off, b, {shots, mood, world: 'field', frozenT: 0, mounts: C.mounts, hide});
})();

// ------------------------------------------------------------------ 2. Скачка вниз по склону (16 с)
const sRide = (() => {
	const [off, end] = WIN.ride;
	const b = windowOf(C.b, off, end - off);
	const camLow = v3(-2.0, G(-2, -62) + 1.5, -62);
	const shots = cuts(b, end - off, [
		// низко у начала спуска: колонна проносится мимо
		[20, fn((s) => cam(camLow, atHorse('me', s), 44))],
		// сверху за 1DEX1 вниз по склону, к полю с ПК
		[
			23.2,
			fn((s) => {
				const h = horseAt(horse('me'), s).pos;
				return cam(h.clone().add(v3(4, 14, -9)), h.clone().add(v3(0, 0, 6)), 50);
			}),
		],
		// у края поля: всадники вылетают из леса и расходятся
		[28.4, fixed(v3(-1.5, 1.3, -26.2), v3(-1.6, 1.35, -26.4), v3(1.0, 2.6, -35), v3(0.5, 2.0, -33), 44)],
		// с запада: кони встают, все спешиваются
		[31.6, fixed(v3(-24, 2.6, -21), v3(-23.6, 2.7, -21.4), v3(4, 1.6, -27.5), v3(4, 1.5, -27), 46)],
	]);
	return scene('ride', end - off, b, {shots, mood, world: 'field', frozenT: 0, mounts: C.mounts});
})();

// ------------------------------------------------------------------ 3. Медленно выходят на поле и встают в строй (14 с)
const sArrive = (() => {
	const [off, end] = WIN.arrive;
	const b = windowOf(C.b, off, end - off);
	const y0 = G(1.5, -39) + 2.8;
	const shots = cuts(b, end - off, [
		// со склона за спинами: идут по обе стороны постамента с ПК
		[36, fixed(v3(1.5, y0, -39), v3(1.5, y0 + 0.2, -38), v3(1.5, 1.5, -18), v3(1.5, 1.6, -17), 44)],
		// сбоку, низко: западная группа идёт мимо постамента
		[40.5, fn((s, k) => cam(v3(-25, 1.5, lerp(-20, -13, k)), v3(-10, 1.7, lerp(-17, -10.5, k)), 44))],
		// спереди: встают в строй
		[45, fixed(v3(0.5, 2.3, 4), v3(0.3, 2.2, 1.5), v3(0, 1.8, -9), v3(0, 1.9, -9), 46)],
	]);
	return scene('arrive', end - off, b, {shots, mood, world: 'field', frozenT: 0, mounts: C.mounts});
})();

export const INTRO_C: SceneDef[] = [sGather, sRide, sArrive];
