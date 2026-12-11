import {BOW_AIM, BOW_DOWN} from '../../anim';
import {cam, cuts, fixed, fn} from '../../film/common';
import {faceTo, v3, type Puppet} from '../../film/kit';
import {scene, sm} from '../../film/scene';
import {DAY} from '../../part2/common';
import {headAt} from '../../stage';
import {calmActor, calmPair, smooth} from '../calm';
import {RIFT3} from '../extras3';
import {solid3} from '../solid3';
import {LiveStage} from '../live';
import {GATE, PC3} from '../world3';
import {BL3, CALM3, HWS, ME3, NORTH, SOUTH, walk3} from './common3';

// 6. Шпион (3:20–3:50). 1DEX1 один подходит к воротам спавна — его послал
// Кислота. Свои узнают его и опускают оружие: про предательство они не знают.
// Bloodu знает: выходит вперёд и натягивает лук, целясь ему в лицо, стрела
// дрожит. 1DEX1 втыкает меч в снег: «Они идут. Их сотня.» Предупреждение это
// или ловушка — непонятно. Спавн темнеет, и прямо на площади, между ПК и
// воротами, раскрывается разлом. Bloodu отводит лук от 1DEX1 и целится в небо.

const LEN = 30;
const STOP = 11.4; // 1DEX1 остановился перед воротами
const DRAW = 12.6; // Bloodu натянул лук
const PLANT = 17.0; // меч в снег
const SPEAK = 18.4;
const OPEN = 21.4; // разлом на площади
const SKY = 25.8; // Bloodu целится в небо

export const sSpy = (() => {
	const st = new LiveStage();
	st.solid = solid3(false);
	const ME_STOP = v3(0.3, 0, GATE.z - 3.0);
	const me = st.add(ME3, v3(0.5, 0, -73), 0, CALM3);
	me.a.blood = [{t: 0, level: 0.25}];
	const BL_STOP = v3(0.25, 0, GATE.z + 1.8);
	const bl = st.add(BL3, v3(0.2, 0, -41.5), NORTH, CALM3);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.45}];

	// ---- 1DEX1 идёт по тропе к воротам
	walk3(me, 0.3, [[STOP, ME_STOP]], {arms: CALM3, face: SOUTH});
	for (let t = 0.6, i = 0; t < STOP; t += 0.36, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.35);
	st.watch(me, 4.0, v3(0, 2.0, GATE.z + 2));
	st.watch(me, 11.0, bl);

	// ---- стража у ворот: узнают, опускают оружие
	const gate: Puppet[] = [];
	const spots = [
		[-3.4, -47.4],
		[-1.6, -46.7],
		[2.1, -47.1],
		[3.3, -46.4],
		[-4.4, -45.0],
		[1.2, -45.3],
		[-2.6, -44.0],
	];
	let k = 0;
	for (const [x, z] of spots) {
		const p = st.add(HWS[k++ * 3], v3(x, 0, z), NORTH);
		st.watch(p, 0, me);
		p.hold(5.5 + k * 0.2).key(8.4 + k * 0.15, CALM3, 'io');
		gate.push(p);
	}
	// ---- на площади — остальные: ждут
	const plaza: Puppet[] = [];
	for (let i = 0; i < 16; i++) {
		const a = (i / 16) * Math.PI * 2;
		const r = 6.5 + (i % 3) * 1.6;
		const pos = PC3.clone().add(v3(Math.sin(a) * r, 0, Math.cos(a) * r));
		const p = st.add(HWS[(i * 5 + 2) % HWS.length], pos, faceTo(pos, v3(0, 0, -60)), CALM3);
		plaza.push(p);
	}

	// ---- Bloodu проходит вперёд и целится в лицо
	walk3(bl, 8.6, [[11.6, BL_STOP]], {arms: CALM3, face: NORTH});
	for (let t = 8.8, i = 0; t < 11.6; t += 0.34, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.4);
	st.face(bl, 9.0, me);
	bl.hold(11.8)
		.key(DRAW - 0.3, BOW_DOWN, 'io')
		.key(DRAW, BOW_AIM, 'io');
	st.sound(DRAW - 0.15, 'item/armor/equip_leather2', 0.5);
	// стрела дрожит
	for (let t = DRAW + 0.2, i = 0; t < 21.6; t += 0.11, i++) bl.key(t, {...BOW_AIM, aLf: BOW_AIM.aLf + (i % 2 ? 0.018 : -0.012), hp: BOW_AIM.hp + (i % 3 === 0 ? 0.01 : 0)}, 'io');
	gate.forEach((p, i) => st.glance(p, DRAW + 0.3 + i * 0.1, bl, 1.4));

	// ---- меч в снег
	me.hold(PLANT - 0.6)
		.key(PLANT - 0.2, {...CALM3, lean: 0.35, hp: 0.25, aRf: 0.75, aRo: 0.05, eR: 0.15, wpR: 2.6}, 'io')
		.key(PLANT + 0.15, {...CALM3, lean: 0.42, hp: 0.3, aRf: 0.45, eR: 0.1, wpR: 2.6}, 'in')
		.key(PLANT + 0.8, {...CALM3, aRf: 0.12}, 'io');
	me.a.drop = {t: PLANT + 0.12, stick: true};
	st.sound(PLANT + 0.15, 'item/trident/ground_impact1', 0.8);
	st.sound(PLANT + 0.16, 'dig/snow2', 0.6);

	// ---- разлом на площади: все оборачиваются
	st.sound(OPEN - 1.2, 'ambient/cave/cave2', 0.5);
	st.sound(OPEN, 'mob/warden/sonic_boom2', 0.75);
	st.sound(OPEN + 0.3, 'mob/wither/spawn', 0.55);
	st.sound(OPEN + 0.5, 'portal/trigger', 0.4);
	st.sound(OPEN + 1.5, 'ambient/weather/thunder1', 0.5);
	const RIFT_C = v3(RIFT3.x, 6, RIFT3.z);
	[...gate, ...plaza].forEach((p, i) => {
		st.watch(p, OPEN + 0.3 + (i % 5) * 0.08, RIFT_C);
		st.track(p, OPEN + 0.5 + (i % 5) * 0.08, RIFT_C.clone().setY(0));
		p.hold(OPEN + 0.9 + (i % 4) * 0.1).key(OPEN + 1.4 + (i % 4) * 0.1, p.guard, 'io');
	});
	st.watch(me, OPEN + 0.4, RIFT_C);
	st.watch(bl, OPEN + 0.5, RIFT_C);
	st.glance(bl, OPEN + 2.2, me, 1.0);
	// отводит лук от 1DEX1 и целится в небо над разломом
	st.track(bl, SKY - 0.8, RIFT_C.clone().setY(0));
	bl.hold(SKY - 0.9)
		.key(SKY - 0.4, BOW_DOWN, 'io')
		.key(SKY + 0.3, {...BOW_AIM, lean: -0.32, aLf: BOW_AIM.aLf + 0.5, aRf: BOW_AIM.aRf + 0.5}, 'io');
	st.watch(bl, SKY, RIFT_C.clone().setY(16));
	st.sound(SKY + 0.2, 'item/armor/equip_leather3', 0.5);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind1', 0.3);
	st.sound(12.6, 'ambient/nether/soulsand_valley/wind3', 0.25);
	const b = st.build(LEN);

	const meH = (t: number) => headAt(me.a, t);
	const G = v3(0, 0, GATE.z);
	const shots = cuts(b, LEN, [
		// из-за ворот: по тропе идёт одинокая фигура
		[0, fixed(v3(-4.0, 3.2, -40), v3(-3.6, 3.0, -41), v3(0.4, 1.5, -66), v3(0.4, 1.5, -58), 34)],
		// стража узнаёт его
		[5.4, calmPair(gate[1].a, me.a, {from: [-2.4, 1.0, 0.6], to: [-2.2, 0.9, 0.55], fov: 34, lookK: 0.85})],
		// оружие опускается
		[7.8, fixed(G.clone().add(v3(5.5, 1.6, 7.5)), G.clone().add(v3(5.2, 1.6, 7.1)), G.clone().add(v3(-0.5, 1.2, 3)), G.clone().add(v3(-0.5, 1.2, 3)), 42)],
		// Bloodu проходит вперёд
		[9.6, calmActor(bl.a, [-2.4, 1.1, 0.4], [-2.2, 1.0, 0.35], 40)],
		// стрела у его лица — из-за плеча Bloodu
		[DRAW - 0.2, calmPair(bl.a, me.a, {from: [-1.6, -0.45, 0.55], to: [-1.45, -0.42, 0.5], fov: 30, lookK: 0.95})],
		// лицо Bloodu над стрелой
		[14.4, calmActor(bl.a, [1.2, 0.25, 0.1], [1.1, 0.22, 0.08], 30)],
		// 1DEX1 втыкает меч в снег
		[16.2, calmActor(me.a, [2.2, 0.9, -0.2], [2.0, 0.8, -0.25], 40, -0.3)],
		// «Они идут. Их сотня.»
		[SPEAK - 0.2, calmActor(me.a, [1.25, -0.3, 0.05], [1.15, -0.28, 0.03], 32)],
		// темнеет — все оборачиваются
		[OPEN - 0.6, fixed(G.clone().add(v3(-6.5, 1.8, 4.0)), G.clone().add(v3(-6.2, 1.9, 4.4)), G.clone().add(v3(0, 1.6, 3)), G.clone().add(v3(0, 2.4, 6)), 44)],
		// из ворот: на площади, между ПК и воротами — разлом
		[OPEN + 1.0, fn((s, k) => cam(smooth(meH, s, 0.5).add(v3(0.6, 0.8 + 1.2 * k, -1.4)), v3(0, 5 + 3 * k, RIFT3.z), 46))],
		// Bloodu целится в небо
		[SKY - 1.0, fixed(BL_STOP.clone().add(v3(2.2, 0.6, -2.6)), BL_STOP.clone().add(v3(2.0, 0.55, -2.4)), BL_STOP.clone().add(v3(0, 2.0, 0)), BL_STOP.clone().add(v3(0, 2.6, 2)), 44)],
		// за ним — разлом, позади — 1DEX1 без меча
		[27.8, fixed(G.clone().add(v3(1.5, 1.4, -6.5)), G.clone().add(v3(1.4, 1.6, -6.2)), v3(0, 6, RIFT3.z), v3(0, 7, RIFT3.z), 46)],
	]);
	const spawn3 = (t: number) => {
		const k = sm(OPEN - 1.2, OPEN + 2.2, t);
		return {pc: 1, rift: sm(OPEN, OPEN + 3, t), dark: 0.1 + 0.45 * k, red: 0.45 * k, snow: 0.35 + 0.2 * k};
	};
	return scene('p3-spy', LEN, b, {shots, mood: () => DAY(), world: 'spawn3', spawn3});
})();
