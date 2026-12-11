import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useWarAssets} from '../assets';
import {Sfx} from '../Sfx';
import {SceneView} from '../film/View';
import {scene} from '../film/scene';
import {cuts, fixed} from '../film/common';
import {v3} from '../film/kit';
import {DAY, END_T} from '../part2/common';
import type {FighterDef} from '../roster';
import {P3_ARMY, P3_FUNTIME, P3_HOLYWORLD} from './army';
import {calmPair} from './calm';
import {LiveStage} from './live';
import {LIVE_FPS, LIVE_H, LIVE_W} from './LiveTest';

// Пробный ролик новых приёмов третьей части: выбитое оружие (крутится,
// втыкается в снег, его подбирают).

const melee = (d: FighterDef): FighterDef => (d.left === 'bow' ? {...d, right: 'netherite_sword', left: undefined} : d);
const HW = P3_HOLYWORLD.slice(1, 8).map(melee);
const FT = P3_FUNTIME.map(melee);
const HWX = P3_HOLYWORLD.slice(8).map(melee);

const LEN = 7;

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
	return {b: st.build(LEN), h, f, DIS, PICK};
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
