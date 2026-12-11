import {KNEEL} from '../anim';
import {groundHeight} from '../Battlefield';
import {headAt} from '../stage';
import {Stage, faceTo, v3, who} from '../film/kit';
import {cam, cuts, fixed, fn} from '../film/common';
import {scene} from '../film/scene';
import {CALM, NIGHT2, turn, walkPath} from './common';
import {Footprints, trail} from './prints';

// 8. Лук (4:45–5:10): ночь, кромка леса. Bloodu идёт по следам к месту, где
// погиб SMYRF. В снегу — лук SMYRF. Bloodu поднимает его. От лука в лес уходит
// цепочка следов 1DEX1 — на них мерцают фиолетовые искры его меча. Bloodu
// смотрит в лес, потом оборачивается к постаменту — и уходит туда с луком.

const g = (x: number, z: number) => v3(x, groundHeight(x, z), z);
const SHRINE = v3(0, 4.5, -16);

// следы: 1DEX1 из-за ели к SMYRF и от тела в лес; SMYRF — с поляны к 1DEX1
const ME_PRINTS = [
	...trail([v3(-39.3, 0, 26.6), v3(-37.6, 0, 26.6), v3(-37.3, 0, 26.5)], {glint: true}),
	...trail([v3(-37.1, 0, 26.3), v3(-38.2, 0, 30.4), v3(-39.2, 0, 34.5), v3(-39.9, 0, 38.5)], {glint: true}),
];
const SMYRF_PRINTS = trail([v3(-33.0, 0, 23.5), v3(-34.8, 0, 24.7), v3(-36.3, 0, 25.7)], {stride: 0.9, half: 0.13});

export const BOW_AT = v3(-35.6, 0, 26.4); // где стоял SMYRF с луком (лук падает к ногам)
const B0 = g(-33.9, 15.0);
const B1 = g(-35.0, 23.6);

export const sBow = (() => {
	const st = new Stage();
	const LEN = 25;
	const PICK = 9.0;

	// лук в снегу: невидимый держатель роняет его задолго до начала сцены
	const holder = st.add({...who('smyrf'), id: 'smyrf_bow', right: 'bow', left: undefined}, BOW_AT.clone(), 0, CALM);
	holder.a.drop = {t: -10, until: PICK};

	const bl = st.add('bloodu', B0, faceTo(B0, B1), CALM);
	const BOW = v3(-36.08, 0, 26.66); // где лежит лук (по droppedAt)
	const BK = g(-36.04, 25.92); // где Bloodu встаёт на колено: левая рука над луком
	const FACE_K = faceTo(v3(-35.35, 0, 25.95), v3(-35.95, 0, 26.6));
	const FOREST = v3(-39.4, 0, 35.5);

	// ---- идёт вдоль кромки леса
	walkPath(bl, 0.3, [[5.4, B1]], {face: faceTo(B1, BOW), arms: CALM});
	for (let t = 0.5, i = 0; t < 5.4; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	// видит лук
	bl.key(5.9, {...CALM, hp: 0.35, lean: 0.08}, 'io');
	walkPath(bl, 6.4, [[7.4, BK]], {face: FACE_K, arms: CALM});
	for (let t = 6.5, i = 0; t < 7.4; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	// ---- на колено, поднимает лук
	bl.key(7.9, {...KNEEL, hp: 0.35}, 'io')
		.key(8.6, {...KNEEL, hp: 0.45, lean: 0.55, aLf: 0.45, aLo: 0.05, eL: 0.1}, 'io')
		.key(PICK, {...KNEEL, hp: 0.45, lean: 0.58, aLf: 0.42, aLo: 0.05, eL: 0.1}, 'io')
		.key(9.9, {...KNEEL, hp: 0.3, lean: 0.1, aLf: 1.25, aLo: 0.15, eL: 0.9}, 'io')
		.hold(11.0);
	bl.a.swaps = [{t: PICK, left: 'bow'}];
	st.sound(8.0, 'dig/snow3', 0.6);
	st.sound(PICK, 'item/armor/equip_generic2', 0.45);
	// оборачивается к следам
	turn(bl, 11.2, 12.0, faceTo(BK, FOREST));
	bl.key(12.2, {...KNEEL, hp: 0.3, aLf: 0.5, eL: 0.6}, 'io').hold(15.4);
	// встаёт и смотрит в лес
	bl.key(16.2, {...CALM, hp: -0.04}, 'io').hold(19.0);
	// оборачивается к постаменту — и уходит туда
	turn(bl, 19.4, 20.2, faceTo(BK, SHRINE));
	bl.key(20.4, CALM, 'io');
	const AWAY = g(-30.4, 19.8);
	walkPath(bl, 20.8, [[25.6, AWAY]], {arms: CALM});
	for (let t = 21.0, i = 0; t < LEN; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3);

	// искры на следах 1DEX1
	st.burst(() =>
		Array.from({length: 14}, (_, i) => {
			const p = ME_PRINTS[(i * 5 + 3) % ME_PRINTS.length];
			return {t: 12.4 + i * 0.5, pos: v3(p.x, groundHeight(p.x, p.z) + 0.15, p.z), dir: v3(0, 1, 0), kind: 'magic' as const, power: 0.14, seed: 8101 + i};
		}),
	);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.4);
	st.sound(12.4, 'block/respawn_anchor/charge3', 0.1, 1.7);
	st.sound(13.5, 'ambient/nether/soulsand_valley/wind4', 0.3);

	const b = st.build(LEN);
	const hd = (s: number) => headAt(bl.a, s);
	const shots = cuts(b, LEN, [
		// у самого снега: лук в сугробе, издалека идёт Bloodu
		[0, fixed(v3(-36.6, 0.25, 28.2), v3(-36.5, 0.28, 28.0), v3(-34.8, 1.0, 20), v3(-34.9, 1.1, 21), 44)],
		// Bloodu идёт, смотрит по сторонам
		[4.0, fn((s) => cam(hd(s).add(v3(-0.5, 0.05, 2.1)), hd(s), 36))],
		// из-за его плеча: лук в снегу
		[6.2, fixed(v3(-34.4, 2.3, 22.7), v3(-34.5, 2.25, 22.9), BOW.clone().add(v3(0, 0.1, 0)), BOW.clone().add(v3(0, 0.2, 0)), 36)],
		// с другой стороны лука: рука поднимает его
		[7.6, fixed(v3(-36.9, 0.55, 27.2), v3(-36.85, 0.6, 27.15), v3(-35.7, 0.6, 26.2), v3(-35.6, 1.2, 26.1), 40)],
		// Bloodu с луком в руках
		[9.6, fn((s) => cam(v3(-36.7, 1.5, 27.2), hd(s), 32))],
		// следы уходят в лес, на них мерцают фиолетовые искры
		[12.2, fixed(v3(-36.8, 0.45, 25.7), v3(-37.4, 0.55, 28.0), v3(-38.4, 0.4, 31.0), v3(-39.3, 0.8, 35.0), 42)],
		// встаёт и смотрит в лес
		[15.4, fn((s) => cam(v3(-38.4, 1.9, 30.4), hd(s), 30))],
		// оборачивается: вдали постамент
		[19.2, fixed(v3(-36.3, 2.3, 27.0), v3(-36.25, 2.3, 26.9), SHRINE, SHRINE, 18)],
		// кран: Bloodu уходит с луком, за спиной — следы в лес
		[21.6, fixed(v3(-37.8, 1.8, 29.5), v3(-36.6, 9.0, 33.0), v3(-35.0, 0.8, 24.0), v3(-31.5, 0.5, 19.0), 44)],
	]);
	return scene('p2-bow', LEN, b, {shots, mood: () => NIGHT2({snow: 0.55, aurora: 0.3}), fx: Footprints([...ME_PRINTS, ...SMYRF_PRINTS]), hide: (_id, _t, a) => a === holder.a});
})();
