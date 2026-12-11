import React from 'react';
import * as THREE from 'three';
import {BOW_AIM, BOW_DOWN} from '../anim';
import type {Mood} from '../Battlefield';
import type {CamState, Shot} from '../camera';
import {skydive} from '../moves';
import {REST, type FPose} from '../rig';
import {RIFT, RIFT_ROWS} from '../Rift';
import {FUNTIME, PLAYERS, type FighterDef} from '../roster';
import {mulberry32} from '../../lib/rng';
import {chestAt, headAt, weaponPoint, type Actor} from '../stage';
import {Stage, guardOf, v3, type Puppet} from './kit';
import {lerp, scene, sm, type FxProps, type SceneDef} from './scene';

// Акт 1 — «Противостояние» (0:00–1:01): ночь у постамента, сияние краснеет,
// раскрывается разлом, по полю бежит трещина, FunTime сыплется из разлома
// на парашютах, приземления героев, две линии друг против друга.

const SOUTH = 0; // лицом к разлому
const NORTH = Math.PI; // лицом к постаменту
const NIGHT: Mood = {dawn: 0, rift: 0, snow: 0.6, aurora: 1, red: 0, scar: 0};

// наша линия перед постаментом: слева направо (если смотреть с поля)
const HW_ORDER = ['new4', 'new3', 'new2', 'drevchik', 'bloodu', 'smyrf', 'me', 'nefor', 'zako', 'bain', 'deadlonely', 'vasabi', 'new1'];
const hwLine = (st: Stage, z: number, pose: (id: string, def: FighterDef) => FPose) => {
	const out: Record<string, Puppet> = {};
	HW_ORDER.forEach((id, i) => {
		const x = (i - 6) * 2.05;
		const p = st.add(id, v3(x, 0, z - Math.abs(x) * 0.07), SOUTH);
		p.a.keys[0].p = pose(id, p.a.def);
		out[id] = p;
	});
	return out;
};

// дыхание: еле заметно качается, чтобы стоящие не были статуями
const breathe = (p: Puppet, t0: number, t1: number, seed: number) => {
	const base = p.last.p;
	for (let t = t0 + 0.4 + (seed % 5) * 0.13, i = 0; t < t1; t += 1.05, i++) p.key(t, {...base, lean: base.lean + (i % 2 ? 0.035 : -0.01), hp: base.hp + (i % 2 ? 0.03 : -0.02)});
};

const cam = (pos: THREE.Vector3, look: THREE.Vector3, fov = 40): CamState => ({pos, look, fov});
const glide = (t0: number, t1: number, a: THREE.Vector3, b: THREE.Vector3, la: THREE.Vector3, lb: THREE.Vector3, fov = 40): Shot => ({
	kind: 'fn',
	t0,
	t1,
	f: (_ft, _st, k) => cam(a.clone().lerp(b, sm(0, 1, k)), la.clone().lerp(lb, sm(0, 1, k)), fov),
});

// вспышка молнии в небе: белый заполняющий свет на миг
const skyFlash = (at: number[]) => {
	const Flash: React.FC<FxProps> = ({t}) => {
		let k = 0;
		for (const a of at) if (t >= a && t < a + 0.5) k = Math.max(k, (1 - (t - a) / 0.5) ** 2 * (0.6 + 0.4 * Math.sin((t - a) * 60)));
		return k > 0.01 ? <ambientLight color="#dfe8ff" intensity={k * 4} /> : null;
	};
	return Flash;
};

// ------------------------------------------------------------------ 1. ПК и герои (0:00–0:08)
const s1 = (() => {
	const st = new Stage();
	const L = hwLine(st, -8, (id, d) => (id === 'smyrf' ? BOW_DOWN : id === 'me' || id === 'nefor' ? REST : guardOf(d)));
	for (const [id, p] of Object.entries(L)) if (id !== 'me' && id !== 'nefor' && id !== 'smyrf') breathe(p, 0, 8, id.length);
	// 1DEX1 сжимает рукоять и поднимает меч, Нефор — косу, SMYRF натягивает лук
	L.me.key(3.05, REST).key(3.5, L.me.guard, 'out');
	breathe(L.me, 3.6, 8, 1);
	L.nefor.key(5.05, REST).key(5.55, L.nefor.guard, 'out');
	breathe(L.nefor, 5.6, 8, 2);
	L.smyrf.key(6.95, BOW_DOWN).key(7.45, BOW_AIM, 'out');
	st.sound(3.1, 'item/armor/equip_netherite1', 0.9);
	st.sound(5.1, 'item/armor/equip_netherite2', 0.8);
	st.sound(6.95, 'item/armor/equip_leather2', 0.8);
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind1', 0.25);
	st.sound(0.3, 'block/campfire/crackle1', 0.4);
	st.sound(2.8, 'block/campfire/crackle3', 0.35);
	const b = st.build(8);
	const me = L.me.a;
	const nef = L.nefor.a;
	const smy = L.smyrf.a;
	const shots: Shot[] = [
		glide(0, 2.6, v3(1.5, 4.9, -11.4), v3(0.5, 4.5, -13.5), v3(0, 4.5, -18.3), v3(0, 4.6, -18.3), 38),
		// 1DEX1 спереди-справа (меч в правой руке), за спиной ПК
		{kind: 'fn', t0: 2.6, t1: 4.8, f: (_ft, st2, k) => cam(v3(lerp(-1.15, -0.85, k), lerp(1.35, 1.45, k), lerp(-4.5, -4.95, k)), headAt(me, st2).add(v3(0.05, -0.3, 0)), 38)},
		// Нефор снизу, коса над головой
		{kind: 'fn', t0: 4.8, t1: 6.5, f: (_ft, st2, k) => cam(v3(lerp(1.0, 1.25, k), lerp(0.7, 0.6, k), lerp(-5.2, -5.5, k)), chestAt(nef, st2).add(v3(0, 0.35, 0)), 40)},
		// SMYRF натягивает лук, вид на три четверти
		{kind: 'fn', t0: 6.5, t1: 8, f: (_ft, st2, k) => cam(v3(lerp(-3.1, -2.9, k), 1.55, lerp(-5.1, -5.4, k)), chestAt(smy, st2).add(v3(0.15, 0.1, 0.45)), 38)},
	];
	return scene('pc-heroes', 8, b, {shots, mood: () => NIGHT});
})();

// ------------------------------------------------------------------ 2. Сияние краснеет, трещина в небе (0:08–0:20)
const S2_THUNDER = 4.0;
const s2 = (() => {
	const st = new Stage();
	const L = hwLine(st, -8, (id, d) => (id === 'smyrf' ? BOW_AIM : guardOf(d)));
	Object.values(L).forEach((p, i) => {
		breathe(p, 0, S2_THUNDER, i);
		// гром: все разом поднимают головы
		const g = p.last.p;
		p.key(S2_THUNDER + 0.15 + (i % 4) * 0.07, g);
		p.key(S2_THUNDER + 0.7 + (i % 4) * 0.07, {...g, hp: -0.5, lean: g.lean - 0.08}, 'out');
		p.hold(7);
		p.key(8.2, {...g, hp: -0.15});
		breathe(p, 8.3, 12, i);
	});
	st.sound(0.5, 'ambient/nether/soulsand_valley/wind2', 0.35);
	st.sound(S2_THUNDER, 'ambient/weather/thunder1', 1);
	st.sound(S2_THUNDER + 0.05, 'ambient/weather/thunder3', 0.6, 0.8);
	st.sound(6.4, 'portal/trigger', 0.55);
	st.sound(9.2, 'block/respawn_anchor/charge1', 0.6);
	st.sound(10.6, 'block/respawn_anchor/charge2', 0.7);
	const b = st.build(12);
	const me = L.me.a;
	const shots: Shot[] = [
		glide(0, 3.5, v3(1.6, 1.0, 4.5), v3(0.8, 1.35, 2.8), v3(0, 9, -40), v3(0, 10, -40), 50),
		// 1DEX1 и Нефор поднимают головы — снизу, над ними краснеет небо
		{
			kind: 'fn',
			t0: 3.5,
			t1: 6.0,
			f: (_ft, st2, k) =>
				cam(
					v3(lerp(1.1, 0.9, k), 0.5, lerp(-4.4, -4.8, k)),
					headAt(me, st2)
						.lerp(headAt(L.nefor.a, st2), 0.5)
						.add(v3(0, 0.9, 0)),
					48,
				),
		},
		glide(6.0, 12, v3(-1.7, 2.3, -10.4), v3(-1.2, 2.7, -11.6), v3(0, 13, 68), v3(0, 15, 68), 46),
	];
	return scene('red-sky', 12, b, {shots, mood: (t) => ({...NIGHT, red: sm(0.3, 5.5, t), rift: 0.2 * sm(6.4, 11.8, t)}), fx: skyFlash([S2_THUNDER, S2_THUNDER + 0.35])});
})();

// ------------------------------------------------------------------ 3. Разлом раскрывается, трещина бежит по полю (0:20–0:32)
const s3 = (() => {
	const st = new Stage();
	const L = hwLine(st, -8, (id, d) => (id === 'smyrf' ? BOW_AIM : guardOf(d)));
	Object.values(L).forEach((p, i) => breathe(p, 0, 12, i));
	st.sound(0.1, 'mob/warden/sonic_boom1', 0.55);
	st.sound(1.4, 'portal/travel', 0.35);
	st.sound(3.0, 'mob/wither/spawn', 0.75);
	st.sound(3.0, 'random/explode2', 0.6);
	st.sound(3.6, 'mob/enderdragon/growl1', 0.45);
	for (let t = 5.0, i = 0; t < 9.2; t += 0.33, i++) st.sound(t, `block/powder_snow/break${(i % 4) + 1}`, 0.55);
	for (let t = 5.2, i = 0; t < 9; t += 0.9, i++) st.sound(t, 'random/fizz', 0.3, 0.8 + (i % 3) * 0.1);
	st.sound(6.0, 'mob/blaze/breathe1', 0.4);
	st.sound(9.4, 'ambient/weather/thunder2', 0.6);
	const b = st.build(12);
	const shots: Shot[] = [
		glide(0, 5, v3(-6, 18, -27), v3(-3, 19, -22.5), v3(0, 18, 68), v3(0, 20, 68), 55),
		// трещина бежит по полю прямо на камеру
		glide(5, 9, v3(3.2, 3.0, 25.5), v3(2.6, 2.4, 27.0), v3(0.5, 0, 52), v3(0.5, 0, 42), 50),
		glide(9, 12, v3(-10, 6.5, 63), v3(-7, 5, 57), v3(0, 3, -8), v3(0, 2.5, -8), 48),
	];
	return scene('rift-opens', 12, b, {shots, mood: (t) => ({...NIGHT, red: 1, rift: 0.2 + 0.8 * sm(0, 5.5, t), pulse: 0.5 + 0.5 * Math.sin(t * 2.4), scar: sm(4.6, 9.0, t)})});
})();

// ------------------------------------------------------------------ 4. Вылет из разлома (Free Fire) и приземления героев (0:32–0:54)
const rowAt = (y: number) => RIFT_ROWS[Math.round((y - RIFT.y0) / RIFT.step)];
const exitAt = (y: number, dx = 0) => {
	const r = rowAt(y);
	return new THREE.Vector3(r.cx + dx, r.y, RIFT.z - 0.6);
};
const afterFor = (d: FighterDef) => guardOf(d);

const s4 = (() => {
	const st = new Stage();
	const pioner = FUNTIME.find((f) => f.id === 'pioner')!;
	const akvych = FUNTIME.find((f) => f.id === 'akvych')!;
	const jump = (def: FighterDef, land: THREE.Vector3, t0: number, exitY: number, dx: number, seed: number) => {
		const exit = exitAt(exitY, dx);
		const dist = exit.distanceTo(land);
		const sd = skydive(def, land, NORTH, {t0, exit, fall: 1.7 + dist * 0.022, glide: 1.4, hOpen: 5, after: afterFor(def), wobble: seed});
		const p = st.add(def, land, NORTH);
		p.a.keys = sd.keys;
		p.a.chute = sd.chute;
		return {p, land: sd.tLand, open: sd.chute.t0};
	};
	const HERO_LAND = v3(1.5, 0, 30);
	const AK_LAND = v3(-2.5, 0, 32.5);
	const hero = jump(pioner, HERO_LAND, 5.2, 26, 0, 7);
	const ak = jump(akvych, AK_LAND, 9.6, 30, 1.5, 9);
	const rnd = mulberry32(2026);
	const crowd = [...FUNTIME.filter((f) => f !== pioner && f !== akvych), ...PLAYERS];
	const lands: THREE.Vector3[] = [HERO_LAND, AK_LAND];
	// точки, где стоят камеры: сюда никто не приземляется
	const camSpots = [HERO_LAND.clone().add(v3(-2.4, 0, -4.1)), AK_LAND.clone().add(v3(-2.2, 0, -3.5)), AK_LAND.clone().add(v3(3.2, 0, -4.6)), v3(0, 0, 27), v3(4, 0, 15), v3(3, 0, 13)];
	crowd.forEach((def, i) => {
		let land: THREE.Vector3;
		do land = v3(Math.round(-19 + rnd() * 38), 0, Math.round(22 + rnd() * 28));
		while (lands.some((o) => o.distanceTo(land) < 3.3) || camSpots.some((c) => c.distanceTo(land) < 2.8));
		lands.push(land);
		const j = jump(def, land, 0.25 + (i / crowd.length) * 7.2 + rnd() * 0.3, 12 + rnd() * 34, (rnd() - 0.5) * 3, i);
		st.burst(() => ({t: j.land, pos: land.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 0.35, seed: 300 + i}));
		if (i % 3 === 0) st.sound(j.land, `dig/snow${(i % 4) + 1}`, 0.25);
		if (i % 4 === 1) st.sound(j.open, `item/armor/equip_leather${(i % 6) + 1}`, 0.22);
	});
	// Пионер: хлопок купола и приземление в слоу-мо
	st.slow(hero.open - 0.12, 0.75, 0.22);
	st.slow(hero.land - 0.3, 0.9, 0.2);
	st.burst(() => ({t: hero.land, pos: HERO_LAND.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 0.9, seed: 71}));
	st.sound(hero.p.a.keys[1].t, 'item/elytra/elytra_loop', 0.6);
	st.sound(hero.open, 'mob/phantom/flap2', 0.75, 0.7);
	st.sound(hero.open, 'item/armor/equip_leather1', 1);
	st.sound(hero.land, 'damage/fallbig', 0.7);
	st.sound(hero.land, 'item/mace/smash_ground1', 0.5);
	st.sound(hero.land, 'dig/snow1', 1);
	st.shake(hero.land, 1.1, 0.5);
	// Аквыч: приземляется с ударом булавы — вихрь ветра и снег веером
	st.slow(ak.land - 0.25, 1.25, 0.17);
	st.burst(() => ({t: ak.land, pos: AK_LAND.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 1.4, seed: 72}));
	st.gusts.push({t: ak.land, pos: AK_LAND.clone().setY(0.4), size: 4.2, seed: 5});
	st.gusts.push({t: ak.land + 0.05, pos: AK_LAND.clone().add(v3(1.2, 0.3, 0.6)), size: 2.2, small: true, seed: 6});
	st.sound(ak.open, 'mob/phantom/flap1', 0.6, 0.75);
	st.sound(ak.land, 'item/mace/smash_ground_heavy', 1);
	st.sound(ak.land, 'entity/wind_charge/wind_burst1', 0.8);
	st.sound(ak.land, 'damage/fallbig', 0.7);
	st.shake(ak.land, 1.6, 0.7);
	// оба поднимают головы
	for (const j of [hero, ak]) {
		const g = guardOf(j.p.a.def);
		j.p.hold(j.land + 1.05);
		j.p.key(j.land + 1.6, {...g, hp: 0.35});
		j.p.key(j.land + 2.6, {...g, hp: -0.05}, 'out');
	}
	ak.p.hold(ak.land + 6);
	hero.p.hold(ak.land + 6);
	const b = st.build(22);
	const F = b.clock.F;
	const H = hero.p.a;
	const A = ak.p.a;
	const shots: Shot[] = [
		{kind: 'fn', t0: 0, t1: 4.5, f: (_ft, _st, k) => cam(v3(-7 + k * 2, 1.3 + k * 0.4, 12 + k * 4), v3(0, 15 - k * 2, 64), 52)},
		glide(4.5, F(hero.p.a.keys[1].t + 0.25), v3(-25, 2.4, 25), v3(-22, 3.2, 29), v3(0, 15, 52), v3(0, 13, 50), 50),
		// летим с Пионером
		{
			kind: 'fn',
			t0: F(H.keys[1].t + 0.25),
			t1: F(hero.open - 0.12),
			f: (_ft, s) => {
				const c = chestAt(H, s);
				return cam(c.clone().add(v3(-2.1, -0.5, -4.2)), c, 44);
			},
		},
		// хлопок купола сверху-сзади: эмблема FunTime на куполе
		{
			kind: 'fn',
			t0: F(hero.open - 0.12),
			t1: F(hero.land - 0.55),
			f: (_ft, s) => {
				const c = chestAt(H, s);
				const u = s - (hero.open - 0.12);
				return cam(c.clone().add(v3(-1.4 - u * 0.4, 7.6 - u * 0.6, 5.6 + u * 0.3)), c.clone().add(v3(0, 2.2, 0)), 50);
			},
		},
		// приземление Пионера: низко спереди
		{
			kind: 'fn',
			t0: F(hero.land - 0.55),
			t1: F(hero.land + 0.9),
			f: (_ft, s) => {
				const c = chestAt(H, s);
				return cam(HERO_LAND.clone().add(v3(-2.4, 0.55, -4.1)), c.lerp(HERO_LAND.clone().add(v3(0, 1, 0)), sm(hero.land - 0.3, hero.land + 0.3, s)), 44);
			},
		},
		// небо в куполах, сбоку
		glide(F(hero.land + 0.9), F(ak.open + 0.2), v3(14, 1.4, 20), v3(12, 1.8, 22), v3(-2, 11, 44), v3(-2, 8, 40), 52),
		// Аквыч падает под куполом — снизу
		{
			kind: 'fn',
			t0: F(ak.open + 0.2),
			t1: F(ak.land - 0.5),
			f: (_ft, s) => {
				const c = chestAt(A, s);
				return cam(AK_LAND.clone().add(v3(3.2, 0.6, -4.6)), c, 46);
			},
		},
		// удар булавой о землю: в упор, вихрь и снег
		{
			kind: 'fn',
			t0: F(ak.land - 0.5),
			t1: F(ak.land + 1.0),
			f: (_ft, s, k) => cam(AK_LAND.clone().add(v3(lerp(-2.0, -2.4, k), 0.45, lerp(-3.2, -3.8, k))), AK_LAND.clone().add(v3(0, lerp(1.6, 0.9, sm(ak.land - 0.2, ak.land + 0.2, s)), 0)), 46),
		},
		// оба поднимают головы
		{
			kind: 'fn',
			t0: F(ak.land + 1.0),
			t1: F(ak.land + 3.2),
			f: (_ft, s, k) => {
				const mid = chestAt(A, s).lerp(chestAt(H, s), 0.5);
				return cam(mid.clone().add(v3(lerp(0.8, 0.3, k), lerp(-0.6, -0.4, k), lerp(-4.6, -4.0, k))), mid.clone().add(v3(0, 0.25, 0)), 42);
			},
		},
		// армия FunTime в снегу, за ней разлом
		glide(F(ak.land + 3.2), 22, v3(4, 1.7, 15), v3(3, 2.4, 13), v3(-1, 4, 50), v3(-1, 8, 60), 50),
	];
	return scene('drop', 22, b, {shots, mood: (t) => ({...NIGHT, red: 1, rift: 1, scar: 1, snow: 0.5, aurora: 0.6, pulse: 0.5 + 0.5 * Math.sin(t * 2.4)})});
})();

// ------------------------------------------------------------------ 5. Две линии (0:54–1:01)
const s5 = (() => {
	const st = new Stage();
	const L = hwLine(st, -4, (id, d) => (id === 'smyrf' ? BOW_AIM : guardOf(d)));
	Object.values(L).forEach((p, i) => breathe(p, 0, 7, i));
	const ft: Record<string, Puppet> = {};
	const defs = [...FUNTIME, ...PLAYERS];
	// главные — в середине первого ряда
	const order = ['akvych', 'pioner', ...defs.map((d) => d.id).filter((id) => id !== 'akvych' && id !== 'pioner')];
	order.forEach((id, i) => {
		const row = i < 13 ? 0 : 1;
		const k = row ? i - 13 : i;
		const slot = k % 2 ? Math.ceil(k / 2) : -k / 2; // от центра в стороны
		const x = slot * 2.4 + (row ? 1.2 : 0) + (id === 'akvych' ? -0.4 : 0);
		const p = st.add(id, v3(x, 0, 22 + row * 3 + Math.abs(slot) * 0.15), NORTH);
		breathe(p, 0, 7, i);
		ft[id] = p;
	});
	// 1DEX1 поднимает меч перед BIBLE
	const g = L.me.guard;
	L.me.key(5.9, g).key(6.5, {...g, aRf: g.aRf + 0.35, eR: g.eR - 0.2, hp: -0.05}, 'out');
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind3', 0.4);
	st.sound(1.6, 'item/armor/equip_netherite3', 0.6);
	st.sound(3.8, 'item/armor/equip_netherite4', 0.5);
	st.sound(5.95, 'item/armor/equip_netherite1', 0.9);
	const b = st.build(7);
	const ak = ft.akvych.a;
	const me = L.me.a;
	const nef = L.nefor.a;
	// крупно глаза: камера прямо перед лицом
	const eyes =
		(a: Actor, d: number) =>
		(_ft: number, s: number, k: number): CamState => {
			const h = headAt(a, s);
			const f = new THREE.Vector3(Math.sin(a.facing), 0, Math.cos(a.facing));
			return cam(
				h
					.clone()
					.addScaledVector(f, d - k * 0.18)
					.add(v3(0, -0.06, 0)),
				h.clone().add(v3(0, 0.02, 0)),
				26,
			);
		};
	const shots: Shot[] = [
		// из-за спин 1DEX1 и Нефора — через поле на армию FunTime и разлом
		glide(0, 1.6, v3(1.0, 1.25, -7.2), v3(1.0, 1.45, -6.4), v3(0, 1.7, 22), v3(0, 1.85, 22), 38),
		{kind: 'fn', t0: 1.6, t1: 2.7, f: eyes(ak, 1.75)},
		{kind: 'fn', t0: 2.7, t1: 3.8, f: eyes(me, 1.75)},
		{
			kind: 'fn',
			t0: 3.8,
			t1: 4.8,
			f: (_ft, s, k) => {
				const w = weaponPoint(nef, s, 0.8);
				return cam(w.clone().add(v3(lerp(-1.0, -0.85, k), -0.6, 1.15)), w.clone().add(v3(0, 0.15, 0)), 36);
			},
		},
		{
			kind: 'fn',
			t0: 4.8,
			t1: 5.8,
			f: (_ft, s, k) => {
				const w = weaponPoint(ak, s, 0.85);
				return cam(w.clone().add(v3(lerp(1.1, 0.95, k), -0.6, -1.15)), w.clone().add(v3(0, 0.15, 0)), 36);
			},
		},
		{kind: 'fn', t0: 5.8, t1: 7, f: (_ft, s, k) => cam(v3(lerp(0.9, 0.6, k), 0.7, lerp(-1.2, -1.6, k)), chestAt(me, s).add(v3(0, 0.3, 0)), 42)},
	];
	return scene('two-lines', 7, b, {shots, mood: (t) => ({...NIGHT, red: 1, rift: 1, scar: 1, snow: 0.5, aurora: 0.6, pulse: 0.5 + 0.5 * Math.sin(t * 2.4)})});
})();

export const ACT1: SceneDef[] = [s1, s2, s3, s4, s5];
