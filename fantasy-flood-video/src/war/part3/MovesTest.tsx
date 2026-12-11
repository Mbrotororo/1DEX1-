import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx} from '../Sfx';
import {SceneView} from '../film/View';
import {scene} from '../film/scene';
import {cam, cuts, fixed, fn} from '../film/common';
import {v3} from '../film/kit';
import {DAY, END_T} from '../part2/common';
import {HURT} from '../anim';
import {chestAt} from '../stage';
import type {FighterDef} from '../roster';
import {P3_ARMY, P3_FUNTIME, P3_HOLYWORLD} from './army';
import {calmActor, calmPair, smooth} from './calm';
import {LiveStage} from './live';
import {LIVE_FPS, LIVE_H, LIVE_W} from './LiveTest';

// Пробный ролик новых приёмов третьей части: выбитое оружие (крутится,
// втыкается в снег, его подбирают) и прыжок Аквыча с крыши с булавой.

const melee = (d: FighterDef): FighterDef => (d.left === 'bow' ? {...d, right: 'netherite_sword', left: undefined} : d);
const HW = P3_HOLYWORLD.slice(1, 8).map(melee);
const FT = P3_FUNTIME.map(melee);
const HWX = P3_HOLYWORLD.slice(8).map(melee);

const LEN = 13.3;

const build = () => {
	const st = new LiveStage();
	const E = Math.PI / 2;
	// ---- выбили меч: наш (слева) против FunTime (справа)
	const [h, f] = st.duo(HW[1], FT[8], v3(-3, 0, 6), E + 0.1);
	st.clash(h, f, 0.7, {style: 'h'});
	const DIS = 1.55;
	st.disarm(f, h, DIS, {side: 1, slow: 0.5});
	st.dodge(f, h, 2.45, {...h.guard, lean: -0.45, twist: -0.3, hp: -0.25, lRf: -0.35, kR: 0.65, lLf: 0.4, kL: 0.3, aRf: 0.9, eR: 1.6, aLf: 0.9, eL: 1.7}, {style: 'h'});
	const PICK = 3.9;
	st.pickUp(h, f, 2.85, PICK);
	st.clash(f, h, PICK + 0.75, {style: 'o', big: true});
	st.kill(h, f, PICK + 1.7, {fall: 'back', crit: true, slow: 0.6});

	// ---- фон: дальние схватки без звука
	const far: [number, number, number][] = [
		[-9, -2, E + 0.2],
		[5, -4, E - 0.3],
		[3, 13, E + 0.4],
		[-12, 12, E - 0.2],
	];
	far.forEach(([x, z, ang], i) => {
		const [a, b] = st.duo(HWX[i], FT[20 + i], v3(x, 0, z), ang);
		st.brawl(a, b, 0, LEN, 30 + i * 7, undefined, {quiet: true});
	});
	// ---- Аквыч с крыши жёлтого дома бьёт булавой в гущу боя
	const L = v3(29.8, 0, -1);
	const ak = st.add('akvych', L, -Math.PI / 2);
	const V: [FighterDef, FighterDef, number, number, number][] = [
		[HW[2], FT[9], 26.7, 0, -Math.PI / 2],
		[HW[3], FT[10], 28.5, -3.7, -2.137],
		[HW[4], FT[11], 31.7, 1.7, 0.785],
	];
	const duos = V.map(([a, b, x, z, ang], i) => {
		const d = st.duo(a, b, v3(x, 0, z), ang);
		st.brawl(d[0], d[1], 6.4, 9.75, 40 + i * 5);
		return d;
	});
	const JUMP = 9.0;
	const {tSmash} = st.roofSlam(ak, JUMP, v3(35.5, 7, -1), {slow: 0.55});
	st.watch(ak, 0, duos[0][0]);
	duos.forEach(([hw, ft], i) => {
		st.blast(hw, tSmash, L, {die: i < 2, dist: i === 0 ? 3.4 : i === 1 ? 3.0 : 2.2, look: ak});
		ft.hold(tSmash);
		st.shove(ft, tSmash, Math.atan2(ft.spot().x - L.x, ft.spot().z - L.z), 0.9);
		ft.key(tSmash + 0.25, HURT, 'out').key(tSmash + 0.9, ft.guard, 'io');
		st.watch(ft, tSmash - 0.6, ak);
	});
	st.watch(ak, tSmash + 0.8, duos[2][0]);
	return {b: st.build(LEN), h, f, DIS, PICK, ak, tSmash, L};
};

const S = build();
const B = S.b;

export const MOVES_SCENE = scene('p3-moves', LEN, B, {
	mood: () => DAY({snow: 0.55}),
	frozenT: END_T,
	world: 'spawn3',
	shots: cuts(B, LEN, [
		[0, calmPair(S.h.a, S.f.a, {from: [-0.4, 3.6, -0.4], to: [0.2, 3.4, -0.45], fov: 44})],
		// клинок взлетает: камера чуть выше и дальше, видно, куда он воткнётся
		[S.DIS - 0.35, calmPair(S.h.a, S.f.a, {from: [-1.2, 4.6, 0.2], to: [-1.6, 4.9, 0.5], fov: 46, lookK: 0.3, lookY: 0.4})],
		// сбоку: подбегает, приседает и выдёргивает меч из снега
		[S.PICK - 1.05, fixed(v3(-9.9, 1.2, 7.6), v3(-9.6, 1.05, 7.3), v3(-5.7, 1.0, 4.7), v3(-6.4, 0.8, 4.0), 40)],
		[S.PICK + 0.5, calmPair(S.h.a, S.f.a, {from: [-0.6, 3.8, -0.3], to: [0.0, 3.5, -0.4], fov: 44, lookK: 0.4})],
		// бой у жёлтого дома, на краю крыши — Аквыч
		[6.8, fixed(v3(22.5, 1.0, -2.5), v3(23.0, 1.05, -2.3), v3(31.5, 3.8, -1.2), v3(32.0, 4.2, -1.1), 50)],
		// снизу на Аквыча: приседает перед прыжком
		[8.3, fixed(v3(31.5, 3.2, -1.6), v3(31.7, 3.1, -1.5), v3(35.5, 8.2, -1), v3(35.5, 8.0, -1), 40)],
		// прыжок: камера с земли ведёт его по небу
		[
			8.95,
			fn((s) =>
				cam(
					v3(25.0, 1.2, 1.5),
					smooth((x) => chestAt(S.ak.a, x), s, 0.12),
					50,
				),
			),
		],
		// удар: низко, слоу-мо, людей раскидывает
		[S.tSmash - 0.12, fixed(v3(23.0, 0.8, 5.5), v3(23.5, 0.85, 5.0), v3(29.8, 1.0, -1.2), v3(29.8, 1.0, -1.2), 52)],
		[S.tSmash + 1.7, calmActor(S.ak.a, [4.0, 1.3, 0.2], [3.6, 1.2, 0.1], 40)],
	]),
});

export const MOVES_FRAMES = Math.ceil(MOVES_SCENE.clock.F(LEN) * LIVE_FPS) + 15;

export const WarMoves3: React.FC = () => {
	const assets = useWarAssets(P3_ARMY);
	const frame = useCurrentFrame();
	const ft = frame / LIVE_FPS;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={LIVE_W} height={LIVE_H} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
					<SceneView def={MOVES_SCENE} ft={ft} T={ft} assets={assets} />
				</ThreeCanvas>
			) : null}
			<Sfx events={MOVES_SCENE.sfx} fps={LIVE_FPS} />
		</AbsoluteFill>
	);
};
