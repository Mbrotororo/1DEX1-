import {headAt, weaponSeg} from '../stage';
import {Stage, faceTo, v3} from '../film/kit';
import {actor, cam, cuts, fixed, fn} from '../film/common';
import {scene} from '../film/scene';
import type {FPose} from '../rig';
import {CALM, NIGHT2, calm, hideSet, memorial, turn, walkPath} from './common';
import {SIT_AT, SIT_TIRED} from './sNight';

// 7. Ложь (4:15–4:45): та же ночь. Из темноты поля к постаменту возвращается
// 1DEX1. У ступеней ждёт Bloodu, на краю яруса сидит раненый Дедлонели.
// «SMYRF… FunTime достали.» Дедлонели роняет голову. Bloodu молчит и смотрит —
// сначала в лицо, потом на меч: с клинка срывается фиолетовая искра. 1DEX1
// проходит мимо него к ПК. Bloodu оборачивается к лесу и уходит в темноту.

const NORTH = Math.PI;
const SOUTH = 0;
const BL_AT = v3(-0.9, 0, -9.4);
const ME_STOP = v3(-0.8, 0, -7.2);
const ME_PC = v3(0.4, 3, -16.3);
const FOREST = v3(-39, 0, 26);
// меч опущен остриём к снегу
const LOW: FPose = {...CALM, wpR: 2.95};

export const sLie = (() => {
	const st = new Stage();
	const LEN = 30;
	const mem = memorial(st);

	const bl = st.add('bloodu', BL_AT.clone(), SOUTH);
	const dead = st.add('deadlonely', SIT_AT.clone(), SOUTH, SIT_TIRED);
	dead.a.blood = [{t: 0, level: 0.75}];
	const ME0 = v3(-3.0, 0, 0.4);
	const me = st.add('me', ME0, faceTo(ME0, ME_STOP), LOW);
	calm(bl);

	// ---- 1DEX1 выходит из темноты, меч опущен
	walkPath(me, 0.3, [[5.2, ME_STOP]], {face: NORTH, arms: LOW});
	for (let t = 0.5, i = 0; t < 5.2; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3 + 0.25 * Math.min(1, t / 4));
	// Bloodu поднимает голову навстречу
	bl.key(1.0, {...CALM, hp: 0.06}, 'io')
		.key(2.9, {...CALM, hp: -0.06}, 'io')
		.key(4.4, CALM, 'io');
	// ---- «SMYRF… FunTime достали.» (6.0)
	me.key(5.8, {...LOW, hp: 0.3, lean: 0.08}, 'io')
		.key(7.2, {...LOW, hp: 0.38, lean: 0.1}, 'io')
		.key(8.6, {...LOW, hp: 0.12, lean: 0.06}, 'io')
		.hold(17.6);
	// Дедлонели поднимает голову на имя — и роняет её
	dead
		.hold(6.2)
		.key(6.8, {...SIT_TIRED, hp: -0.12, lean: 0.1}, 'io')
		.hold(8.9)
		.key(9.9, {...SIT_TIRED, hp: 0.62, lean: 0.34}, 'io');
	for (let t = 11.0; t < LEN; t += 1.9) dead.key(t, {...SIT_TIRED, hp: 0.66, lean: 0.36}, 'io').key(t + 0.95, {...SIT_TIRED, hp: 0.6, lean: 0.33}, 'io');
	// ---- Bloodu молчит: смотрит в лицо, потом на меч, потом снова в лицо
	bl.hold(13.4)
		.key(14.0, {...CALM, hp: 0.24}, 'io')
		.hold(15.4)
		.key(16.0, CALM, 'io');
	const tip = (t: number) => weaponSeg(me.a, t)[1];
	st.burst(() => [{t: 14.9, pos: tip(14.9), dir: v3(0, -1, 0), kind: 'magic' as const, power: 0.22, seed: 7101}]);
	// ---- 1DEX1 проходит мимо него к ПК
	walkPath(
		me,
		18.0,
		[
			[19.9, v3(1.0, 0, -10.4)],
			[20.6, v3(1.0, 1, -11.5)],
			[21.2, v3(1.0, 1, -12.5)],
			[21.9, v3(0.9, 2, -13.5)],
			[22.5, v3(0.8, 2, -14.5)],
			[23.2, v3(0.6, 3, -15.5)],
			[23.8, ME_PC],
		],
		{face: NORTH, arms: LOW},
	);
	for (let t = 18.2, i = 0; t < 23.8; t += 0.32, i++) st.sound(t, t < 19.9 ? `step/snow${(i % 4) + 1}` : `step/stone${(i % 2) + 1}`, 0.35);
	me.key(24.4, {...LOW, hp: 0.08}, 'io');
	// ---- Bloodu не оборачивается ему вслед: смотрит туда, откуда тот пришёл
	turn(bl, 23.8, 24.6, faceTo(BL_AT, FOREST));
	bl.key(24.8, CALM, 'io');
	walkPath(bl, 25.4, [[30.0, v3(-5.9, 0, -4.6)]], {arms: CALM});
	for (let t = 25.6, i = 0; t < LEN; t += 0.32, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.3);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind3', 0.35);
	st.sound(0.4, 'fire/fire', 0.3);
	st.sound(14.9, 'block/respawn_anchor/charge1', 0.12, 1.6);
	st.sound(16, 'ambient/nether/soulsand_valley/wind1', 0.3);

	const b = st.build(LEN);
	const hd = (a: typeof me.a, s: number) => headAt(a, s);
	const shots = cuts(b, LEN, [
		// из-за его спины: тёмное поле, впереди костры постамента
		[0, fixed(v3(-4.6, 1.9, 4.6), v3(-3.6, 1.9, 2.4), v3(-0.9, 1.6, -9), v3(-0.9, 1.8, -9), 40)],
		// Bloodu видит, кто идёт
		[2.6, fn((s) => cam(v3(0.7, 2.0, -7.6), hd(bl.a, s), 34))],
		// из-за плеча Bloodu: «SMYRF… FunTime достали.»
		[4.6, fn((s) => cam(v3(0.1, 1.8, -10.1), hd(me.a, s), 30))],
		// Дедлонели роняет голову
		[9.2, actor(dead.a, [2.2, 0.4, 0.05], [2.0, 0.35, 0.0], 34, 'head')],
		// из-за плеча 1DEX1: Bloodu молчит
		[11.6, fn((s) => cam(v3(-2.0, 1.85, -6.7), hd(bl.a, s), 28))],
		// меч: с клинка срывается фиолетовая искра
		[
			14.0,
			fn((s) => {
				const [a, c] = weaponSeg(me.a, s);
				const m = a.clone().lerp(c, 0.55);
				return cam(m.clone().add(v3(0.75, 0.3, 0.55)), m, 32);
			}),
		],
		// Bloodu вблизи
		[16.2, fn((s) => cam(v3(0.2, 2.0, -7.7), hd(bl.a, s), 32))],
		// 1DEX1 проходит мимо него, мимо косы Нефора и Дедлонели — наверх
		[18.0, fixed(v3(-4.6, 2.0, -6.8), v3(-4.4, 2.6, -8.0), v3(-0.4, 1.7, -8.8), v3(0.5, 3.8, -14.6), 42)],
		// Bloodu смотрит в темноту, к лесу, и уходит
		[23.4, fixed(v3(0.2, 2.9, -11.8), v3(0.1, 2.85, -11.6), v3(-8, 1.2, 0), v3(-9, 1.0, 1), 40)],
		// сбоку от ПК: лицо 1DEX1 в свете экрана, внизу Bloodu уходит в ночь
		[26.6, fixed(v3(1.6, 5.4, -17.0), v3(1.7, 5.45, -16.9), v3(-5.2, 2.7, -10.2), v3(-5.6, 2.6, -9.6), 44)],
	]);
	return scene('p2-lie', LEN, b, {shots, mood: () => NIGHT2({snow: 0.45, aurora: 0.35}), hide: hideSet(mem)});
})();
