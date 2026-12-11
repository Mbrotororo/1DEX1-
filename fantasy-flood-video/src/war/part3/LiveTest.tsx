import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {useWarAssets} from '../assets';
import {Sfx} from '../Sfx';
import {SceneView} from '../film/View';
import {scene} from '../film/scene';
import {cam, cuts, fn, goTo} from '../film/common';
import {v3} from '../film/kit';
import {DAY, END_T} from '../part2/common';
import type {FighterDef} from '../roster';
import {looseAt} from '../sever';
import {chestAt, headAt} from '../stage';
import {P3_ARMY, P3_FUNTIME, P3_HOLYWORLD} from './army';
import {calmPair, smooth} from './calm';
import {LiveStage} from './live';

// Пробный ролик «живого» боя третьей части (≈18 с, 720p): семь схваток
// HolyWorld против FunTime на спавне HolyWorld (площадь из ролика с танцем,
// за спинами — лиса на постаменте и надпись HOLY WORLD). Бойцы следят друг за другом глазами,
// моргают, удары отдаются по телу, умирают по-разному; одному отрубают руку
// (топор улетает вместе с ней), другому — голову.

export const LIVE_FPS = 30;
export const LIVE_W = 1280;
export const LIVE_H = 720;

// лучники в рукопашной — с мечом
const melee = (d: FighterDef): FighterDef => (d.left === 'bow' ? {...d, right: 'netherite_sword', left: undefined} : d);
const HW = P3_HOLYWORLD.slice(1, 8).map(melee); // семь скинов от 1DEX1
const FT = P3_FUNTIME.map(melee);
const HWX = P3_HOLYWORLD.slice(8).map(melee);

const LEN = 18;

const build = () => {
	const st = new LiveStage();
	// главная пара и шесть вокруг: [наш, их, центр, угол линии]. Линии боя —
	// поперёк тропы (вдоль x): камеры стоят южнее пар (+z) и смотрят на север,
	// на лису и надпись HOLY WORLD. Перед камерами (южнее каждой пары на 4 м) пусто.
	const E = Math.PI / 2;
	const [h1, f1] = st.duo(HW[0], FT[0], v3(0, 0, 3), E + 0.12);
	const [h5, f2] = st.duo(HW[4], FT[1], v3(6.0, 0, -2.5), E - 0.3);
	const [h2, f3] = st.duo(HW[1], FT[2], v3(-6.0, 0, -4.0), E + 0.4);
	const [h3, f4] = st.duo(HW[2], FT[3], v3(-5.0, 0, 9.0), E - 0.1);
	const [h7, f5] = st.duo(HW[6], FT[4], v3(6.5, 0, 8.0), E + 0.3);
	const [h6, f6] = st.duo(HW[5], FT[5], v3(-2.5, 0, -11.5), E + 0.1);
	const [h4, f7] = st.duo(HW[3], FT[6], v3(4.0, 0, -12.0), E - 0.25);
	const near = [h1, f1, h5, f2, h2, f3];
	// дальние схватки — без звука
	const far: [number, number, number][] = [
		[-11.5, 12, E + 0.2],
		[11.5, 13, E - 0.3],
		[-8.0, -18, E + 0.15],
		[0.5, -20, E + 0.5],
		[14.0, -2, E - 0.4],
		[1.0, 15, E],
	];
	far.forEach(([x, z, ang], i) => {
		const [a, b] = st.duo(HWX[i], FT[12 + i], v3(x, 0, z), ang);
		st.brawl(a, b, 0, LEN, 20 + i * 7, i % 3 === 1 ? {loser: i % 2 ? 'a' : 'b', how: i % 2 ? 'back' : 'side'} : undefined, {quiet: true});
	});

	// ---- главная пара: 1-й скин 1DEX1 против Blaze
	st.clash(h1, f1, 1.0, {style: 'h'});
	st.clash(f1, h1, 1.85, {style: 'o', big: true});
	st.block(f1, h1, 2.7);
	h1.step(0, 0.4).key(3.4, h1.guard, 'io');
	f1.step(0, 0.4).key(3.4, f1.guard, 'io');
	st.dodge(f1, h1, 4.2, {...h1.guard, lean: -0.35, twist: 0.5, hy: 0.3, lRf: -0.4, kR: 0.4, lLf: 0.3, kL: 0.6}, {style: 'thrust'});
	st.hit(h1, f1, 5.1, {style: 'h', knock: 0.35});
	st.clash(f1, h1, 6.0, {style: 'h', big: true});
	st.clash(h1, f1, 6.9, {style: 'o'});
	// крик рядом — оглянулся, и тут же пропустил удар
	st.glance(h1, 8.3, f2, 0.6);
	st.hit(f1, h1, 9.0, {style: 'o', crit: true, knock: 0.45});
	st.clash(h1, f1, 9.95, {style: 'h', big: true});
	const BEHEAD = 10.8;
	st.behead(h1, f1, BEHEAD, {slow: 1.2});

	// ---- 5-й скин рубит Frost руку с топором
	st.brawl(h5, f2, 0.1, 7.5, 11, undefined, {around: [h1, f1]});
	const ARM = 8.2;
	st.cutArm(h5, f2, ARM, 'R', {slow: 0.7});
	st.kill(h5, f2, 10.2, {fall: 'knees'});

	// ---- остальные: разные смерти
	st.brawl(h2, f3, 0.2, 6.6, 3, {loser: 'b', how: 'spin'}, {around: near});
	st.brawl(h3, f4, 0.4, 12.0, 5, {loser: 'a', how: 'stagger'}, {around: near});
	st.brawl(h7, f5, 0.1, 13.2, 9, {loser: 'b', how: 'fly'}, {around: near});
	st.brawl(h6, f6, 0.3, 9.9, 13, {loser: 'b', how: 'knees'}, {around: near});
	st.brawl(h4, f7, 0.2, 13.6, 17, {loser: 'b', how: 'clutch'}, {around: near});

	// ---- к герою от лисы бежит следующий
	const nx = st.add(FT[7], v3(1.0, 0, -24), 0);
	st.watch(nx, 0, h1).track(nx, 15.0, h1);
	goTo(nx, 12.6, 15.0, v3(-0.6, 0, -0.9), {face: 0.15});
	st.face(h1, 14.2, nx);
	h1.key(14.6, {...h1.guard, lean: 0.25}, 'io').hold(16);

	return {b: st.build(LEN), h1, f1, h2, f3, h4, f7, h5, f2, h6, f6, h7, f5, nx, BEHEAD, ARM};
};

const S = build();
const B = S.b;
const head = (t: number) => {
	const sv = S.f1.a.sever?.find((s) => s.part === 'head');
	const m = sv ? looseAt(S.f1.a, sv, t) : null;
	return m ? new THREE.Vector3().setFromMatrixPosition(m) : headAt(S.f1.a, t);
};

export const LIVE_SCENE = scene('p3-live', LEN, B, {
	mood: () => DAY({snow: 0.55}),
	frozenT: END_T,
	world: 'spawn3',
	shots: cuts(B, LEN, [
		// как в первой и второй частях: крупно одна пара, за ней — немного площади.
		// Камера низко (чуть ниже груди) и южнее пары, смотрит на север.
		[0, calmPair(S.h1.a, S.f1.a, {from: [-1.5, 4.2, -0.3], to: [0.4, 3.8, -0.4], fov: 46})],
		[1.7, calmPair(S.h2.a, S.f3.a, {from: [-0.6, 3.6, -0.45], to: [0.6, 3.4, -0.5], fov: 44})],
		// из-за плеча нашего на Blaze
		[3.0, calmPair(S.h1.a, S.f1.a, {from: [-3.6, 1.75, 0.55], to: [-3.4, 1.85, 0.5], fov: 34, lookK: 0.75})],
		[4.5, calmPair(S.h6.a, S.f6.a, {from: [0.3, 3.6, -0.45], to: [-0.3, 3.4, -0.5], fov: 44})],
		// FunTime с косой крутится и падает
		[5.3, calmPair(S.h2.a, S.f3.a, {from: [0.5, 3.6, -0.3], to: [0.3, 3.4, -0.25], fov: 44, lookK: 0.6})],
		// три четверти на лицо нашего: глаза следят за Blaze, моргает
		[6.6, calmPair(S.h1.a, S.f1.a, {from: [1.7, 2.9, 0.35], to: [1.5, 2.6, 0.3], fov: 30, lookK: 0.2, lookY: 0.3})],
		[7.6, calmPair(S.h5.a, S.f2.a, {from: [0.3, 3.5, -0.3], to: [0.1, 3.3, -0.35], fov: 44, lookK: 0.6})],
		[8.9, calmPair(S.h1.a, S.f1.a, {from: [-0.6, 3.2, -0.3], to: [-0.3, 2.9, -0.35], fov: 44})],
		[S.BEHEAD - 0.5, calmPair(S.h1.a, S.f1.a, {from: [0.6, 3.5, -0.2], to: [1.1, 3.9, 0.15], fov: 34, lookK: 0.6, lookY: 0.2})],
		// голова в снегу, за ней — тело падает на колени
		[
			S.BEHEAD + 0.55,
			fn((s, k) => {
				const rest = head(S.BEHEAD + 4);
				const body = chestAt(S.f1.a, S.BEHEAD + 0.6).setY(0);
				const away = rest.clone().setY(0).sub(body);
				if (away.lengthSq() < 1e-3) away.set(0, 0, 1);
				away.normalize();
				const side = v3(-away.z, 0, away.x);
				const h = smooth(head, s, 0.18);
				const look = h.clone().lerp(chestAt(S.f1.a, s), 0.35 * k);
				return cam(
					rest
						.clone()
						.addScaledVector(away, 2.5 - 0.35 * k)
						.addScaledVector(side, 0.6)
						.add(v3(0, 0.7, 0)),
					look,
					38,
				);
			}),
		],
		// Joker улетает от удара
		[12.25, calmPair(S.h7.a, S.f5.a, {from: [0.4, 3.4, -0.3], to: [0.9, 3.9, -0.1], fov: 46, lookK: 0.6})],
		// Psycho держится за рану и падает
		[13.35, calmPair(S.h4.a, S.f7.a, {from: [0.3, 3.5, -0.4], to: [-0.2, 3.3, -0.45], fov: 44, lookK: 0.6})],
		// наш поворачивает голову к бегущему с севера
		[
			14.45,
			fn((s, k) => {
				// с юго-востока: наш в три четверти лицом, за ним слева прибегает FunTime,
				// внизу — тело Blaze
				const look = chestAt(S.h1.a, s)
					.lerp(v3(-0.6, 1.3, -0.9), 0.35)
					.add(v3(0, 0.15, 0));
				return cam(v3(2.7, 1.65, 5.4).lerp(v3(2.45, 1.6, 5.0), k), look, 38);
			}),
		],
	]),
});

// длина ролика — по времени фильма (замедления растягивают сцену)
export const LIVE_FRAMES = Math.ceil(LIVE_SCENE.clock.F(LEN) * LIVE_FPS) + 15;

export const WarLive3: React.FC = () => {
	const assets = useWarAssets(P3_ARMY);
	const frame = useCurrentFrame();
	const ft = frame / LIVE_FPS;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{assets ? (
				<ThreeCanvas width={LIVE_W} height={LIVE_H} flat camera={{fov: 40, near: 0.1, far: 900}} gl={{antialias: true}}>
					<SceneView def={LIVE_SCENE} ft={ft} T={ft} assets={assets} />
				</ThreeCanvas>
			) : null}
			<Sfx events={LIVE_SCENE.sfx} fps={LIVE_FPS} />
		</AbsoluteFill>
	);
};
