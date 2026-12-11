import React, {useMemo} from 'react';
import * as THREE from 'three';
import {FALL_BACK, KNEEL, THROW_UP} from '../anim';
import {K, P, trs, type FPose} from '../rig';
import {headAt, matsAt, type Actor} from '../stage';
import {Stage, faceTo, v3, who} from '../film/kit';
import {NIGHT, cam, cuts, fixed, fn, goTo} from '../film/common';
import {scene, type FxProps} from '../film/scene';
import {STAND} from '../intro/kit';
import type {TownState} from '../intro/TownView';

// 3. Кислота возвращается (1:05–1:45): пустой бар, на полу Кислота с кинжалом
// Дедлонели в голове. Фиолетовые искры, звук якоря возрождения — он вдыхает,
// садится, выдёргивает кинжал и смотрит на него. Выходит на улицу, из переулков
// к нему стягиваются FunTime. Он поднимает кинжал — и все уходят к полю.

const KIS_AT = v3(2.4, 0, -7.0); // где упал в начале первой части
const F_K = faceTo(KIS_AT, v3(-2.2, 0, -9.0));
// сидит на полу: ноги вперёд
const FLOOR: FPose = P({air: 1, y: -10 * K, lRf: 1.5, kR: 0.08, lLf: 1.45, kL: 0.12, lRo: 0.1, lLo: 0.1, lean: 0.12, hp: 0.35, aRf: 0.3, aRo: 0.35, eR: 0.3, aLf: 0.3, aLo: 0.35, eL: 0.3});
// правая рука на рукояти кинжала во лбу (подобрано по ригу)
const GRAB: FPose = {...FLOOR, aRf: 1.75, aRo: -0.48, eR: 0.05, wpR: 1.0};
// кинжал перед лицом — разглядывает
const LOOK: FPose = {...FLOOR, hp: 0.15, hy: 0.1, aRf: 1.35, aRo: -0.35, eR: 1.3, wpR: 1.3};
const T_PULL = 12.25;

// Кинжал в голове: остриё во лбу (голова 8 px, лоб z = 4), рукоять торчит вперёд
const DaggerInHead = (a: Actor, until: number) => {
	const Fx: React.FC<FxProps> = ({t, assets}) => {
		const mat = useMemo(() => new THREE.MeshLambertMaterial({vertexColors: true}), []);
		const model = assets.items.dagger;
		if (!model || t >= until) return null;
		const tipLocal = v3(0, 4.6, 2.6);
		const dir = v3(0.12, -0.08, -1).normalize(); // от рукояти к острию
		const grip = tipLocal.clone().addScaledVector(dir, -model.tip);
		const x = v3(1, 0, 0).sub(dir.clone().multiplyScalar(dir.x)).normalize();
		const z = x.clone().cross(dir).normalize();
		const local = new THREE.Matrix4().compose(grip, new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, dir, z)), v3(1, 1, 1));
		const m = trs(matsAt(a, t).head.clone().multiply(local));
		return <mesh geometry={model.geo} material={mat} position={m.position} quaternion={m.quaternion} scale={m.scale} />;
	};
	return Fx;
};

export const sKislota = (() => {
	const st = new Stage();
	const LEN = 40;
	const kis = st.add({...who('kislota'), id: 'kislota_p2'}, KIS_AT.clone(), F_K, FALL_BACK);
	kis.a.swaps = [{t: T_PULL, right: 'dagger'}];

	// ---- возрождение: искры, вдох, садится
	kis.hold(8.7);
	kis.key(9.25, {...FLOOR, lean: -0.15, hp: -0.25}, 'out');
	kis.key(9.9, FLOOR, 'io');
	st.sound(5.2, 'block/respawn_anchor/charge1', 0.7);
	st.sound(7.0, 'block/respawn_anchor/charge2', 0.8);
	st.sound(8.6, 'block/respawn_anchor/charge3', 1.0);
	st.sound(9.05, 'mob/endermen/portal', 0.8, 0.8);
	st.burst(() => {
		const out = [];
		for (let i = 0; i < 6; i++) {
			const tt = 5.2 + i * 0.65;
			out.push({t: tt, pos: headAt(kis.a, tt).add(v3(0, -0.4, 0)), dir: v3(0, 1, 0), kind: 'portal' as const, power: 0.5 + 0.12 * i, seed: 1300 + i});
		}
		out.push({t: 9.05, pos: headAt(kis.a, 9.05).add(v3(0, -0.5, 0)), dir: v3(0, 1, 0), kind: 'portal' as const, power: 1.6, seed: 1310});
		return out;
	});

	// ---- выдёргивает кинжал и разглядывает
	kis.key(11.3, GRAB, 'io');
	kis.hold(T_PULL - 0.05);
	kis.key(T_PULL + 0.18, {...FLOOR, hp: 0.1, lean: -0.08, aRf: 1.25, aRo: -0.1, eR: 0.15, wpR: 1.5}, 'out');
	kis.key(13.2, LOOK, 'io');
	kis.hold(14.2);
	st.slow(T_PULL - 0.25, 0.6, 0.3);
	st.sound(T_PULL, 'item/trident/pierce1', 0.8, 0.8);
	st.sound(T_PULL + 0.02, 'damage/hit3', 0.5);
	st.burst(() => ({t: T_PULL, pos: headAt(kis.a, T_PULL).add(v3(0, 0.08, 0)), dir: v3(Math.sin(F_K), 0.4, Math.cos(F_K)), kind: 'armor', power: 0.5, seed: 1320}));

	// ---- встаёт и идёт к двери
	kis.key(14.9, {...KNEEL, aRf: 0.3, aRo: 0.2, eR: 0.5, wpR: 1.4}, 'io');
	kis.key(15.8, {...STAND, aRf: 0.25, aRo: 0.15, eR: 0.45, wpR: 1.3}, 'io');
	goTo(kis, 16.4, 19.4, v3(0.3, 0, -4.7), {walk: true, period: 0.36, arms: {...STAND, aRf: 0.25, aRo: 0.15, eR: 0.45, wpR: 1.3}});
	goTo(kis, 19.6, 21.0, v3(0.1, 0, -0.9), {walk: true, period: 0.36, face: 0, arms: {...STAND, aRf: 0.25, aRo: 0.15, eR: 0.45, wpR: 1.3}});
	for (let t = 16.7, i = 0; t < 19.4; t += 0.36, i++) st.sound(t, `step/wood${(i % 4) + 1}`, 0.6);
	st.sound(19.2, 'block/wooden_door/open1', 0.9);
	for (let t = 19.8, i = 0; t < 21; t += 0.36, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.6);

	// ---- из переулков стягиваются FunTime
	const crew: [string, number, number, number, number][] = [
		['samurai', -19, 1.6, -2.6, 2.0],
		['reaper', 17, 2.2, 2.7, 2.1],
		['assassin', -13, 4.5, -1.2, 3.4],
		['ronin', 13, -0.6, 1.3, 3.5],
		['wolf', -24, 0.2, -3.6, 0.6],
		['psycho', 22, 0.8, 3.8, 0.9],
	];
	const ft = crew.map(([id, x0, z0, x1, z1], i) => {
		const p = st.add(id, v3(x0, 0, z0), x0 < 0 ? Math.PI / 2 : -Math.PI / 2);
		const to = v3(x1, 0, z1);
		goTo(p, 20.4 + i * 0.35, 26.4 + i * 0.4, to, {walk: true, period: 0.34, face: faceTo(to, v3(0.1, 0, -0.9))});
		return p;
	});
	for (let t = 21, i = 0; t < 28; t += 0.3, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3);

	// ---- кинжал вверх — и все уходят к полю (на восток)
	kis.key(28.6, {...THROW_UP, aLf: 0.3, aLo: 0.2, eL: 0.4}, 'out');
	kis.hold(29.8);
	kis.key(30.4, STAND, 'io');
	ft.forEach((p, i) => {
		p.key(28.8 + i * 0.05, {...THROW_UP, aLf: 0.3, aLo: 0.2, eL: 0.4}, 'out');
		p.hold(29.9);
		p.key(30.5, p.guard, 'io');
	});
	st.sound(28.7, 'item/armor/equip_netherite1', 0.8);
	st.sound(28.75, 'entity/player/attack/sweep1', 0.6);
	goTo(kis, 31.0, LEN, v3(22, 0, 0.6), {walk: true, period: 0.36});
	ft.forEach((p, i) => {
		const [, , , x1, z1] = crew[i];
		goTo(p, 31.4 + i * 0.2, LEN, v3(19 + x1 * 0.6, 0, z1 + 0.4), {walk: true, period: 0.34});
	});

	st.sound(0.2, 'fire/fire', 0.5);
	st.sound(4.5, 'fire/fire', 0.4);
	st.sound(20.5, 'ambient/nether/soulsand_valley/wind2', 0.45);
	st.sound(31, 'ambient/nether/soulsand_valley/wind1', 0.45);

	const b = st.build(LEN);
	const head = (s: number) => headAt(kis.a, s);
	// точка перед лицом сидящего: d — вперёд, side — вбок, y — высота
	const fw = v3(Math.sin(F_K), 0, Math.cos(F_K));
	const front = (d: number, side: number, y: number) =>
		KIS_AT.clone()
			.addScaledVector(fw, d)
			.add(v3(-fw.z * side, y, fw.x * side));
	const shots = cuts(b, LEN, [
		// пустой бар: кружки на столе, у камина огонь, на полу — Кислота
		[0, fixed(v3(6.8, 3.3, -12.6), v3(6.0, 3.0, -11.8), v3(3.0, 0.2, -6.8), v3(3.1, 0.2, -6.7), 44)],
		// над лицом: кинжал во лбу, вокруг — фиолетовые искры
		[5.0, fn((s, k) => cam(head(s).add(v3(0.7 - 0.15 * k, 1.25 - 0.2 * k, 0.55)), head(s), 40))],
		// вдох — садится
		[8.8, fn((s) => cam(front(1.9, 0.7, 0.95), head(s).add(v3(0, -0.05, 0)), 42))],
		// выдёргивает кинжал (слоу-мо) и смотрит на него
		[11.0, fn((s, k) => cam(front(1.6 - 0.3 * k, -0.5, 1.15), head(s).add(v3(0, -0.05, 0)), 38))],
		// встаёт, идёт к двери
		[14.3, fixed(v3(-2.6, 2.1, -12.4), v3(-2.2, 2.0, -11.6), v3(2.0, 1.2, -7.0), v3(0.3, 1.3, -4.6), 44)],
		// улица: двери распахиваются, он выходит под снег
		[19.0, fixed(v3(0.9, 1.6, 5.0), v3(0.7, 1.55, 4.4), v3(0, 1.6, -3.0), v3(0.1, 1.5, -1.0), 42)],
		// из переулков стягиваются FunTime
		[21.6, fixed(v3(0.4, 6.4, 11.5), v3(0.3, 5.2, 9.0), v3(0, 0.8, 0.5), v3(0, 1.0, 0.8), 46)],
		// кинжал вверх — снизу
		[28.0, fixed(v3(0.6, 0.45, 2.4), v3(0.5, 0.4, 2.2), v3(0.1, 2.0, -0.9), v3(0.1, 2.3, -0.9), 46)],
		// уходят к полю: кран над улицей
		[30.8, fixed(v3(-7, 2.0, 5.0), v3(-4, 9.0, 7.0), v3(4, 1.4, 1.0), v3(16, 1.0, 1.0), 46)],
	]);
	const town = (t: number): TownState =>
		t < 19.6
			? {night: 0.3, snow: 0, mugs: 4, lights: ['bar_c', 'street'], doors: {bar_l: Math.min(1, Math.max(0, (t - 19.0) / 0.5)), bar_r: Math.min(1, Math.max(0, (t - 19.05) / 0.5))}}
			: {night: 1, snow: 0.9, mugs: 4, doors: {bar_l: 1, bar_r: 1}};
	return scene('p2-kislota', LEN, b, {shots, mood: () => NIGHT, world: 'town', town, fx: DaggerInHead(kis.a, T_PULL)});
})();
