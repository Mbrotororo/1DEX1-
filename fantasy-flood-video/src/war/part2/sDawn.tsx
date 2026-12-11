import {BOW_AIM, BOW_DOWN, HURT, KNEEL} from '../anim';
import type {FPose} from '../rig';
import {Stage, v3} from '../film/kit';
import {NORTH, SOUTH, actor, breathe, cuts, fixed, gait, goTo, pair} from '../film/common';
import {lerp, scene, sm} from '../film/scene';
import {DAY, STEP_Y, calm, hideSet, memorial} from './common';

// 1. Рассвет после битвы (0:00–0:35): трое выживших у ПК среди воткнутого
// оружия. Из метели с поля бредёт раненый Дедлонели — его не было ни среди
// живых, ни среди павших. Bloodu сбегает к нему со ступеней, 1DEX1 не двигается.

// раненый: серп висит, левая рука прижата к боку
const LIMP: FPose = {...KNEEL, aRf: 0.12, aRo: 0.14, eR: 0.35, wpR: 1.2, aLf: 0.55, aLo: -0.1, eL: 1.6, wpL: 1.3};

export const sDawn = (() => {
	const st = new Stage();
	const LEN = 35;
	const me = st.add('me', v3(-0.4, STEP_Y, -12.6), SOUTH);
	const smy = st.add('smyrf', v3(-2.3, STEP_Y, -12.9), SOUTH);
	const bl = st.add('bloodu', v3(1.6, STEP_Y, -12.9), SOUTH);
	const dead = st.add('deadlonely', v3(-1.5, 0, 16), NORTH);
	dead.a.blood = [{t: 0, level: 1}]; // весь в крови после ночи в трещине
	const ghosts = memorial(st);
	calm(me, bl);

	// 1DEX1 смотрит на косу Нефора, потом — на поле; дальше стоит, не шелохнувшись
	breathe(me, 0, 7.4, 0);
	me.key(7.9, {...me.last.p, hp: 0.38, lean: 0.08}, 'io');
	breathe(me, 8, 14.6, 1);
	me.key(15.2, {...me.last.p, hp: -0.02, lean: 0.03}, 'io');
	breathe(me, 15.3, LEN, 2);

	// SMYRF первой видит фигуру в метели: лук наизготовку, потом узнаёт и опускает
	breathe(smy, 0, 13.4, 3);
	smy.key(14.0, BOW_AIM, 'out');
	smy.hold(17.8);
	smy.key(18.6, BOW_DOWN, 'io');
	breathe(smy, 18.7, LEN, 4);

	// Дедлонели бредёт по полю: медленно, с хромотой; у ступеней падает на колено
	const T0 = 10.5;
	const T1 = 26.5;
	const D = 22;
	const steps = gait(
		dead,
		T0,
		T1,
		(t) => {
			const u = Math.min(1, Math.max(0, (t - T0) / (T1 - T0)));
			return D * (u - (0.3 * Math.sin(2 * Math.PI * u)) / (2 * Math.PI));
		},
		LIMP,
	);
	steps.forEach((t, i) => st.sound(t, `step/snow${(i % 4) + 1}`, 0.35 + 0.3 * sm(10, 26, t)));
	dead.key(26.85, {...HURT, ...armsOf(LIMP), lean: 0.4}, 'out');
	dead.key(27.35, {...LIMP}, 'in');
	st.sound(27.35, 'dig/snow2', 0.8);
	dead.hold(29.8);
	// встаёт, опираясь на Bloodu
	dead.key(30.9, {...dead.guard, ...armsOf(LIMP), lean: 0.2, hp: -0.1}, 'io');
	breathe(dead, 31, LEN, 5);

	// Bloodu сбегает со ступеней и подхватывает его
	goTo(bl, 24.6, 26.9, v3(-1.15, 0, -7.1), {face: SOUTH});
	bl.key(27.5, {...KNEEL, aRf: 1.05, aRo: -0.15, eR: 0.5, wpR: 1.4}, 'io');
	bl.hold(29.8);
	bl.key(30.9, {...bl.guard, aRf: 0.8, aRo: -0.2, eR: 0.6}, 'io');
	breathe(bl, 31, LEN, 6);
	for (let t = 24.85, i = 0; t < 26.9; t += 0.2, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.7);
	st.sound(25.0, 'step/stone1', 0.5);

	// ветер: в метель громче
	st.sound(0.2, 'ambient/nether/soulsand_valley/wind1', 0.35);
	st.sound(11.0, 'ambient/nether/soulsand_valley/wind3', 0.55);
	st.sound(22.0, 'ambient/nether/soulsand_valley/wind2', 0.4);

	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		// у самой земли мимо воткнутого оружия — к постаменту, на нём трое
		[0, fixed(v3(5.5, 0.55, 9), v3(3.6, 0.75, 2.5), v3(0, 1.6, -12.5), v3(-0.2, 2.0, -13), 44)],
		// 1DEX1: взгляд на косу Нефора
		[7, actor(me.a, [2.3, -1.0, -0.3], [2.0, -0.9, -0.3], 32, 'head')], // слева: меч в правой руке не закрывает лицо
		// из-за плеча SMYRF: тёмная фигура в метели
		[12.8, fixed(v3(-3.1, 3.05, -14.2), v3(-3.0, 3.0, -14.0), v3(-1.5, 1.2, 12), v3(-1.5, 1.1, 8), 26)],
		// Дедлонели бредёт прямо на камеру
		[17.5, actor(dead.a, [3.4, 0.4, 0.05], [2.8, 0.35, 0.0], 42, 'chest')],
		// Bloodu подхватывает его
		[24.3, pair(dead.a, bl.a, {from: [-1.8, 4.6, 0.7], to: [-1.0, 4.0, 0.5], fov: 42})],
		// кран над Дедлонели: впереди ПК и логотип, на ступенях 1DEX1
		[30.2, fixed(v3(-1.6, 1.3, -2.5), v3(-1.2, 4.2, 0.5), v3(-0.8, 1.6, -8), v3(0, 3.8, -17), 42)],
	]);
	return scene('p2-dawn', LEN, b, {shots, mood: (t) => DAY({dawn: lerp(0.4, 0.72, sm(0, 14, t)), snow: 0.3 + 0.8 * sm(9, 13, t) * (1 - sm(23, 28, t))}), hide: hideSet(ghosts)});
})();

function armsOf(p: FPose): Partial<FPose> {
	return {aRf: p.aRf, aRo: p.aRo, eR: p.eR, wpR: p.wpR, aLf: p.aLf, aLo: p.aLo, eL: p.eL, wpL: p.wpL};
}
