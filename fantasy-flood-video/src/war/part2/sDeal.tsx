import {BOW_DOWN, HURT} from '../anim';
import {P, type FPose} from '../rig';
import {Stage, faceTo, v3, who} from '../film/kit';
import {actor, cuts, fixed, goTo, pair} from '../film/common';
import {scene, sm} from '../film/scene';
import {CALM, NIGHT2, hideSet, memorial, turn, walkPath} from './common';

// 5. Сделка (2:35–3:25): ночь, 1DEX1 один у ПК. По ступеням поднимается Кислота,
// убирает кинжал и показывает пустые руки. «Помоги убрать Дедлонели — и сервер
// наш.» 1DEX1 отворачивается к экрану — логотип HW рассыпается, на экране его
// лицо в короне. Он перекладывает меч в левую руку и жмёт Кислоте руку. Внизу,
// у терема, это видит SMYRF и бежит в лес; Кислота замечает его и бросается следом.

const NORTH = Math.PI;
const SOUTH = 0;
const ME_AT = v3(0.4, 3, -16.3); // перед ПК на верхнем ярусе
// рукопожатие: правые плечи на одной линии, ладони сходятся посередине
const KIS_SHAKE = v3(-0.44, 3, -15.06);
const SMYRF_AT = v3(-37.2, 0, 4.0); // у подножия склона под теремом (ровный снег)
const SCREEN = v3(0.216, 4.85, -19.02); // центр экрана ПК

// открытые ладони — «я без оружия»
const PEACE: FPose = P({lRo: 0.06, lLo: 0.06, lean: 0.02, hp: -0.12, aRf: 0.85, aRo: 0.45, eR: 1.15, wpR: 1.2, aLf: 0.85, aLo: 0.45, eL: 1.15, wpL: 1.2});
// показывает левой рукой на ПК над головой 1DEX1
const POINT: FPose = {...PEACE, hp: -0.25, aLf: 2.0, aLo: 0.12, eL: 0.08, aRf: 0.3, aRo: 0.15, eR: 0.6};
const SHAKE: FPose = {...CALM, aRf: 1.0, aRo: 0.0, eR: 0.15, wpR: 1.0};
const SHAKE_UP: FPose = {...SHAKE, aRf: 1.12};
const SHAKE_DN: FPose = {...SHAKE, aRf: 0.88};

export const sDeal = (() => {
	const st = new Stage();
	const LEN = 50;
	const mem = memorial(st);

	const me = st.add('me', ME_AT.clone(), NORTH, CALM);
	const KIS = {...who('kislota'), id: 'kislota_p2', right: 'dagger' as const};
	const kis = st.add(KIS, v3(7, 0, -2), NORTH);
	kis.a.blood = [{t: 0, level: 0.5}];
	const sm2 = st.add('smyrf', SMYRF_AT.clone(), faceTo(SMYRF_AT, ME_AT), BOW_DOWN);

	// ---- 1DEX1 смотрит на экран; дыхание
	for (let t = 0.6; t < 9.6; t += 1.8) me.key(t, {...CALM, hp: 0.04}, 'io').key(t + 0.9, CALM, 'io');
	// ---- Кислота поднимается по ступеням
	walkPath(
		kis,
		6.0,
		[
			[9.5, v3(1.0, 0, -10.4)],
			[10.2, v3(1.0, 1, -11.5)],
			[10.9, v3(1.0, 1, -12.5)],
			[11.7, v3(0.9, 2, -13.5)],
			[12.5, v3(0.8, 2, -14.0)],
		],
		{face: NORTH},
	);
	for (let t = 6.3, i = 0; t < 12.4; t += 0.32, i++) st.sound(t, i < 11 ? `step/snow${(i % 4) + 1}` : `step/stone${(i % 2) + 1}`, 0.35);
	// 1DEX1 слышит шаги и оборачивается, меч наготове
	turn(me, 10.4, 11.0, SOUTH);
	me.key(11.2, me.guard, 'out');
	// убирает кинжал, пустые ладони
	kis.key(13.3, PEACE, 'io');
	kis.a.swaps = [
		{t: 13.6, right: null},
		{t: 41.0, right: 'dagger'},
	];
	st.sound(13.6, 'item/armor/equip_generic1', 0.5);
	kis.hold(17.4).key(18.4, POINT, 'io').hold(19.9).key(20.7, PEACE, 'io');
	me.hold(20.6);
	// ---- отворачивается к экрану: на экране его лицо в короне
	turn(me, 20.9, 21.6, NORTH);
	me.key(21.6, CALM, 'io');
	for (let t = 22.4; t < 29.4; t += 1.8) me.key(t, {...CALM, hp: -0.06}, 'io').key(t + 0.9, {...CALM, hp: -0.02}, 'io');
	st.sound(21.4, 'block/respawn_anchor/charge1', 0.35, 0.8);
	st.sound(23.0, 'block/respawn_anchor/charge2', 0.3, 0.7);
	// ---- поворачивается обратно, меч в левую руку
	turn(me, 29.8, 30.4, SOUTH);
	me.a.swaps = [
		{t: 30.7, right: null, left: 'goated'},
		{t: 39.6, right: 'goated', left: null},
	];
	me.key(30.6, {...CALM, aLf: 0.5, eL: 0.8}, 'io').key(30.9, CALM, 'io');
	// Кислота поднимается на верхний ярус
	walkPath(
		kis,
		31.0,
		[
			[31.6, v3(-0.2, 2, -14.4)],
			[32.3, KIS_SHAKE],
		],
		{face: NORTH},
	);
	// ---- рукопожатие (замедление)
	me.key(32.9, SHAKE, 'io');
	kis.key(32.9, SHAKE, 'io');
	for (const p of [me, kis]) p.key(33.5, SHAKE_DN, 'io').key(33.9, SHAKE_UP, 'io').key(34.3, SHAKE_DN, 'io').key(34.7, SHAKE, 'io').hold(35.5).key(36.0, CALM, 'io');
	st.slow(33.2, 2.0, 0.45);
	// Кислота наклоняется к самому лицу — и уходит вниз
	kis.key(36.6, {...CALM, lean: 0.3, hp: 0.1}, 'io').key(37.5, CALM, 'io');
	walkPath(kis, 37.8, [
		[38.5, v3(-0.4, 2, -14.2)],
		[39.2, v3(-0.5, 1, -12.4)],
		[39.8, v3(-0.6, 0, -10.8)],
		[42.2, v3(-3.2, 0, -6.5)],
	]);
	turn(me, 38.2, 38.8, NORTH);
	me.key(39.0, CALM, 'io');
	// ---- у терема: SMYRF всё видел
	sm2.hold(41.6).key(42.4, {...BOW_DOWN, lean: -0.08, hp: -0.1}, 'io');
	sm2.step(-0.4).key(43.0, {...HURT, lean: -0.1}, 'out');
	goTo(sm2, 43.6, 47.4, v3(-37.8, 0, -11));
	// Кислота замечает его — и бросается следом
	kis.key(42.8, {...kis.guard, hy: 0.5}, 'io');
	turn(kis, 43.6, 44.1, faceTo(v3(-3.2, 0, -6.5), SMYRF_AT));
	goTo(kis, 44.4, 49.8, v3(-20, 0, 1.5));

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind1', 0.3);
	st.sound(0.3, 'fire/fire', 0.3);
	st.sound(25, 'fire/fire', 0.25);

	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		// ночь: на верхнем ярусе 1DEX1 один, перед ним светится экран
		[0, fixed(v3(5.5, 4.2, -6), v3(4.2, 4.4, -8.5), v3(0.3, 4.4, -17), v3(0.3, 4.6, -17.5), 38)],
		// профиль в свете экрана
		[5.0, fixed(v3(-1.35, 5.15, -16.75), v3(-1.25, 5.1, -16.8), v3(0.4, 5.0, -16.4), v3(0.4, 5.0, -16.4), 38)],
		// из-за его плеча: по ступеням поднимается Кислота
		[8.6, fixed(v3(-0.6, 5.6, -17.4), v3(-0.5, 5.4, -17.0), v3(1.0, 1.4, -10.6), v3(1.0, 2.6, -12.8), 40)],
		// оборачивается
		[10.6, fixed(v3(1.7, 4.6, -14.4), v3(1.6, 4.55, -14.5), v3(0.4, 4.55, -16.3), v3(0.4, 4.6, -16.3), 36)],
		// пустые ладони
		[13.0, pair(me.a, kis.a, {from: [0.2, 3.6, 0.2], to: [0.0, 3.3, 0.2], fov: 40})],
		// «Помоги убрать Дедлонели — и сервер наш.»
		[16.6, fixed(v3(4.3, 4.5, -15.0), v3(4.2, 4.45, -15.05), v3(0.6, 4.05, -15.2), v3(0.6, 4.1, -15.2), 40)],
		// отворачивается к экрану: из-за его правого плеча
		[20.8, fixed(v3(2.6, 5.0, -14.8), v3(2.45, 5.0, -15.0), v3(0.3, 4.9, -18.2), v3(0.25, 4.88, -18.5), 40)],
		// наезд мимо его головы на экран: его лицо в короне
		[22.6, fixed(v3(1.25, 5.35, -15.2), v3(0.65, 5.0, -16.9), SCREEN, SCREEN, 30)],
		// Кислота снизу смотрит на него
		[26.0, actor(kis.a, [1.6, 0.5, 0.4], [1.5, 0.45, 0.35], 36, 'head')],
		[29.6, fixed(v3(-4.5, 4.6, -14.2), v3(-4.2, 4.5, -14.4), v3(0.3, 4.3, -15.4), v3(0.2, 4.4, -15.6), 40)],
		// рукопожатие
		[32.6, fixed(v3(-2.1, 4.65, -17.0), v3(-2.0, 4.6, -16.9), v3(0, 4.45, -15.7), v3(0, 4.45, -15.7), 42)],
		// снизу: двое на фоне экрана с короной
		[35.6, fixed(v3(2.5, 1.2, -9.0), v3(2.3, 1.1, -9.4), v3(0.1, 4.6, -15.6), v3(0.1, 4.7, -15.7), 38)],
		// у терема: SMYRF смотрит на постамент
		[40.4, fixed(v3(-38.9, 2.2, 5.6), v3(-38.8, 2.2, 5.5), v3(0, 4.6, -16), v3(0, 4.6, -16), 14)],
		[42.2, actor(sm2.a, [2.0, 0.6, -0.1], [1.8, 0.5, -0.1], 34, 'head')],
		// Кислота внизу оглядывается на терем и бежит
		[44.0, fixed(v3(1.4, 5.8, -17.2), v3(1.2, 6.2, -17.0), v3(-4, 1.2, -6), v3(-9, 1, 0), 44)],
		// 1DEX1 один перед экраном с короной
		[47.0, fixed(v3(0.4, 5.4, -11.5), v3(0.4, 5.8, -9.8), v3(0.3, 4.6, -17.6), v3(0.3, 4.6, -17.6), 40)],
	]);
	return scene('p2-deal', LEN, b, {shots, mood: (t) => NIGHT2({snow: 0.25, aurora: 0.7, pcCrown: sm(21.4, 24.0, t)}), hide: (id, t, a) => hideSet(mem)(id, t, a) || (a === sm2.a && t < 39)});
})();
