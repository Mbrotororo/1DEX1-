import React from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {mulberry32} from '../../../lib/rng';
import {BOW_DOWN, CROUCH, FALL_BACK, HURT, SHIELD_BLOCK} from '../../anim';
import {cuts, fixed, fn, cam} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, type OverlayProps} from '../../film/scene';
import {DAY} from '../../part2/common';
import {calmActor} from '../calm';
import {RIFT3} from '../extras3';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {ANCHOR_AT, CRATER, HILL, HILL_TOP, PC3, blockY3, footY3} from '../world3';
import {BL3, CALM3, FTS, HWS, onGround} from './common3';
import {slot} from './sBreak';
import {BL_NEXT} from './sLast';

// 14. Взрыв (8:50–9:20). Белая вспышка. Тишина, только звон в ушах.
// Сверхмедленное слоу-мо: с вершины раздувается шар бело-фиолетового огня, холм
// разлетается блоками, воинов FunTime поднимает в воздух и раскидывает по
// склону, вниз к спавну катится снежная волна. Разлом на площади закручивается,
// втягивается в точку и схлопывается вторым ударом. На спавне Bloodu закрывает
// ПК собой, защитники приседают за щитами; волна проходит над ними. Время
// возвращается к обычной скорости, и звук тоже: осыпаются блоки, трещит огонь,
// воет ветер.

const LEN = 9.5;
const SPIN0 = 2.0;
const SPIN1 = 3.2;
const WAVE = 3.7; // снежная волна доходит до площади
const NORMAL = 4.2;
const dirOf = (a: number) => v3(Math.sin(a), 0, Math.cos(a));

export const sBoom = (() => {
	const st = new LiveStage();
	st.solid = solid3(true);
	const rnd = mulberry32(1401);
	let k = 0;
	const hw = () => HWS[k++ % HWS.length];
	let j = 13;
	const ft = () => FTS[j++ % FTS.length];
	const gone = new Set<object>();

	// ================= армия на вершине: ближних нет сразу, дальних раскидывает
	const C = v3(HILL.x + 0.5, 0, HILL.z + 0.5);
	for (let i = 0; i < 46; i++) {
		const a = (i / 46) * Math.PI * 2 + rnd() * 0.1;
		const r = 6.4 + (i % 4) * 1.8 + rnd() * 0.8;
		const at = onGround(C.clone().add(v3(Math.sin(a) * r, 0, Math.cos(a) * r)));
		const p = st.add(ft(), at, faceTo(at, HILL_TOP));
		st.watch(p, 0, ANCHOR_AT);
		if (r < 9) {
			gone.add(p.a);
			continue;
		}
		// полёт по дуге за край воронки
		const tb = 0.04 + (r - 9) * 0.012;
		const rEnd = CRATER.r + 3 + rnd() * 12;
		const end = C.clone().add(v3(Math.sin(a) * rEnd, 0, Math.cos(a) * rEnd));
		const up = 5 + rnd() * 5;
		const T = 0.75 + rnd() * 0.45;
		const f = faceTo(at, HILL_TOP);
		const ss: number[] = [];
		for (let s = 0.05; s <= 1.0001; s += 0.05) ss.push(s);
		const turn = ss.map((s) => s * (rnd() - 0.5) * 2);
		// ляжет на спину: голова — назад от взгляда; по ступенькам склона тело не проваливается
		const back = v3(-Math.sin(f + turn[turn.length - 1]), 0, -Math.cos(f + turn[turn.length - 1]));
		end.y = blockY3(end.x, end.z, true);
		for (let d = 0.2; d <= 1.8; d += 0.2) end.y = Math.max(end.y, footY3(end.x + back.x * d, end.z + back.z * d, true, 0.2));
		const path = [
			{t: 0, p: at.clone(), f, e: 'lin' as const},
			{t: tb, p: at.clone(), f, e: 'lin' as const},
		];
		ss.forEach((s, k) => {
			const q = at.clone().lerp(end, s);
			q.y = at.y + (end.y - at.y) * s + 4 * up * s * (1 - s);
			path.push({t: tb + T * s, p: q, f: f + turn[k], e: 'lin' as const});
		});
		p.a.path = path;
		p.hold(tb);
		p.hit(tb);
		p.key(tb + 0.12, {...HURT, air: 1, pitch: -0.6, lean: -0.5}, 'out');
		p.key(tb + T * 0.7, {...HURT, air: 1, pitch: -1.2, bank: 0.4}, 'io');
		p.key(tb + T, FALL_BACK, 'in');
		p.a.deadAt = tb;
		p.a.drop = {t: tb + 0.05};
		if (i % 5 === 0) st.sound(tb + T, 'damage/fallbig', 0.3);
	}

	// ================= площадь: Bloodu закрывает ПК, кольцо приседает за щитами
	const bl = st.add(BL3, BL_NEXT.clone(), faceTo(BL_NEXT, HILL_TOP), BOW_DOWN);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.6}];
	st.watch(bl, 0, HILL_TOP.clone().setY(HILL_TOP.y + 3));
	const COVER = PC3.clone().add(v3(0.6, 0, 2.2)); // вплотную, но не в корпусе: руки ложатся на стенку ПК
	st.track(bl, 0.25, PC3);
	st.watch(bl, 0.25, PC3.clone().setY(0.8));
	run3cover(bl, 0.3, 0.95, COVER);
	const OVER = {...CROUCH, lean: 0.85, hp: 0.5, aRf: 1.2, aRo: -0.4, eR: 0.6, aLf: 1.2, aLo: -0.4, eL: 0.6};
	bl.key(1.15, OVER, 'io')
		.hold(6.0)
		.key(6.8, {...CROUCH, lean: 0.4, hp: -0.1}, 'io')
		.key(7.8, CALM3, 'io');
	st.watch(bl, 6.2, HILL_TOP.clone().setY(HILL_TOP.y + 2));
	st.track(bl, 6.2, HILL_TOP);
	const DUCK = {...SHIELD_BLOCK, lRf: 1.0, kR: 1.6, lLf: 0.9, kL: 1.55, lean: 0.45, hp: 0.2};
	const ring: Puppet[] = [];
	for (let i = 0; i < 15; i++) {
		if (i === 6) continue;
		const d = i % 2 ? hw() : {...hw(), left: 'shield' as const};
		const p = st.add(d, slot(i), faceTo(slot(i), HILL_TOP));
		st.watch(p, 0, HILL_TOP.clone().setY(HILL_TOP.y + 3));
		p.hold(0.5 + (i % 4) * 0.08)
			.key(1.0 + (i % 4) * 0.1, DUCK, 'io')
			.hold(6.2 + (i % 5) * 0.2)
			.key(7.0 + (i % 5) * 0.2, p.guard, 'io');
		st.watch(p, 0.9, null);
		st.watch(p, 6.6, HILL_TOP.clone().setY(HILL_TOP.y + 2));
		st.shove(p, WAVE + 0.05 * (i % 3), faceTo(HILL_TOP, slot(i)), 0.5);
		ring.push(p);
	}
	// волна проходит над площадью
	for (let i = 0; i < 10; i++) {
		const a = (i / 10) * Math.PI * 2;
		st.gusts.push({
			t: WAVE + 0.04 * i,
			pos: PC3.clone()
				.addScaledVector(dirOf(a), 4 + (i % 3) * 3)
				.setY(0.6),
			size: 2.2,
			seed: 1400 + i,
		});
	}
	st.burst(() =>
		Array.from({length: 8}, (_, i) => ({
			t: WAVE + 0.05 * i,
			pos: PC3.clone()
				.addScaledVector(dirOf(i * 0.8), 6 + (i % 3) * 2)
				.setY(0.1),
			dir: v3(0, 1, 0),
			kind: 'smash' as const,
			power: 0.8,
			seed: 1410 + i,
		})),
	);

	// ================= слоу-мо: почти стоп, потом быстрее, потом как было
	st.slow(0, 10, 0.12);
	st.slow(1.2, 8.6, 0.35);

	// ================= звук: звон в ушах; второй удар; потом всё возвращается
	st.sound(0, 'custom/ring', 0.7);
	st.sound(0.02, 'random/explode2', 0.25, 0.5);
	st.sound(SPIN1, 'random/explode4', 0.35, 0.45);
	st.sound(SPIN1 + 0.02, 'portal/travel', 0.25, 0.6);
	st.sound(NORMAL, 'random/explode1', 0.5, 0.6);
	for (let i = 0; i < 16; i++) st.sound(NORMAL + 0.1 + i * 0.17 + (i % 3) * 0.05, `step/stone${(i % 6) + 1}`, 0.5 - i * 0.02, 0.8);
	st.sound(NORMAL + 0.3, 'fire/fire', 0.6);
	st.sound(NORMAL + 2.4, 'fire/fire', 0.5);
	st.sound(NORMAL + 0.2, 'ambient/nether/soulsand_valley/wind2', 0.5);
	st.sound(NORMAL + 2.6, 'ambient/nether/soulsand_valley/wind4', 0.45);

	const b = st.build(LEN + 4);
	const LENF = Math.round(b.clock.F(LEN) * 30) / 30;

	const riftAt = v3(RIFT3.x, 5, RIFT3.z);
	const shots = cuts(b, LENF, [
		// с площади: вершина вспыхивает, шар раздувается
		[0, fixed(v3(6, 1.8, 6), v3(6.3, 2.0, 6.2), HILL_TOP.clone().add(v3(0, 4, 0)), HILL_TOP.clone().add(v3(0, 8, 0)), 40)],
		// склон: холм разлетается блоками, воинов раскидывает
		[0.3, fixed(v3(HILL.x - 40, 9, HILL.z + 34), v3(HILL.x - 39, 10, HILL.z + 33), HILL_TOP.clone().add(v3(0, 2, 0)), HILL_TOP.clone().add(v3(0, 5, 0)), 46)], // не в кроне большой ёлки
		[0.75, fn((_s, kk) => cam(v3(HILL.x - 24 - 3 * kk, 5 + kk, HILL.z + 20), HILL_TOP.clone().add(v3(-6, 4, 6)), 50))],
		// снежная волна катится вниз
		[1.25, fixed(v3(22, 5, -12), v3(20, 5.5, -10), HILL_TOP.clone().add(v3(0, 2, 0)), v3(40, 3, -32), 50)],
		// разлом закручивается и схлопывается
		[SPIN0 - 0.1, fixed(v3(-4, 2.0, 7), v3(-3.6, 2.2, 6.4), riftAt, riftAt.clone().setY(6), 42)],
		// площадь: Bloodu над ПК, щиты, волна проходит над ними
		[SPIN1 + 0.2, fixed(v3(-11, 1.4, 11), v3(-10.5, 1.5, 10.5), PC3.clone().setY(1.0), PC3.clone().setY(1.6), 34)],
		// время вернулось: осыпаются блоки, дым над холмом
		[NORMAL, fixed(v3(13.5, 9, -38.2), v3(14.2, 9.4, -38.8), HILL_TOP.clone().add(v3(0, 2, 0)), HILL_TOP.clone().add(v3(0, 1, 0)), 46)], // холм виден поверх домов
		// Bloodu поднимает голову
		[6.0, calmActor(bl.a, [1.6, 0.5, 0.2], [1.4, 0.45, 0.15], 38)],
		// воронка дымится
		[7.8, fixed(v3(8.9, 7, -68.4), v3(9.3, 7.1, -68.2), HILL_TOP.clone().add(v3(0, 1, 0)), HILL_TOP.clone().add(v3(0, 2, 0)), 22)], // не в стене дома
	]);
	const Flash: React.FC<OverlayProps> = ({ft}) => {
		const k = ft < 0.2 ? 1 : Math.max(0, 1 - (ft - 0.2) / 1.8) ** 1.4;
		return k > 0.005 ? <AbsoluteFill style={{backgroundColor: '#fbf6ff', opacity: k}} /> : null;
	};
	const clamp = (x: number) => Math.max(0, Math.min(1, x));
	return scene('p3-boom', LENF, b, {
		shots,
		mood: () => DAY(),
		world: 'spawn3',
		spawn3: (t) => ({
			pc: 1,
			blast: 60,
			boom: t,
			riftSpin: clamp((t - SPIN0) / (SPIN1 - SPIN0)),
			rift: t < SPIN1 ? 1 : 0,
			dark: 0.45 * (1 - clamp((t - SPIN1) / 1.5)),
			red: 0.4 * (1 - clamp((t - SPIN1) / 1.5)),
			snow: 0.35,
			ash: clamp((t - 1.5) / 2),
			smoke: clamp((t - 3) / 2),
			crack: 1,
		}),
		overlay: Flash,
		hide: (_id, t, a) => t > 0.02 && gone.has(a),
	});
})();

// подбежать к ПК и накрыть его собой
function run3cover(p: Puppet, t0: number, t1: number, to: THREE.Vector3) {
	const from = p.a.pos.clone();
	p.a.path = [
		{t: 0, p: from.clone(), f: p.a.facing, e: 'lin'},
		{t: t0, p: from.clone(), f: p.a.facing, e: 'lin'},
		{t: t1, p: to.clone(), f: faceTo(to, PC3), e: 'io'},
	];
	p.hold(t0).key(t0 + (t1 - t0) * 0.5, {...CROUCH, lean: 0.6}, 'io');
}
