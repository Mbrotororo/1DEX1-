import React from 'react';
import {AbsoluteFill} from 'remotion';
import {CROUCH, FALL_BACK, HURT, KNEEL} from '../anim';
import {P, type FPose} from '../rig';
import {Stage, v3} from '../film/kit';
import {WAR, cuts, fixed, gait, goTo, pair} from '../film/common';
import {scene, sm, type OverlayProps} from '../film/scene';
import {DAY, slide, turn} from './common';

// 2. Флешбэк (0:35–1:05): ночь битвы, метель, красное небо. Дедлонели добивает
// Грина на краю трещины — тот срывается в магму. Из метели выходят трое FunTime,
// Дедлонели убивает одного, но его сбивают в трещину. Он висит на серпах,
// вбитых в край; FunTime уходят. Под утро он вылезает и бредёт к постаменту.

const EAST = Math.PI / 2;
const WEST = -Math.PI / 2;
const NORTH = Math.PI;
const Z = 58; // поперёк трещины, где она широкая (центр x ≈ 2.45, край x ≈ 4.7)
const EDGE = 4.7;

// висит на краю: руки вверх (серпы вбиты в снег), ноги болтаются
const HANG: FPose = P({air: 1, lRf: 0.2, kR: 0.35, lLf: -0.08, kL: 0.25, lean: -0.08, hp: -0.55, aRf: 2.85, aRo: 0.2, eR: 0.15, wpR: 0.7, aLf: 2.85, aLo: 0.2, eL: 0.15, wpL: 0.7});
// подтягивается
const PULL: FPose = {...HANG, lRf: 0.9, kR: 1.3, lLf: 0.4, kL: 0.9, lean: 0.35, hp: -0.2, aRf: 2.2, eR: 1.6, aLf: 2.2, eL: 1.6};
const LOOK_DOWN: FPose = P({lRf: 0.25, kR: 0.4, lLf: -0.15, kL: 0.3, lean: 0.5, hp: 0.75, aRf: 0.25, aRo: 0.2, eR: 0.6, wpR: 1.3, aLf: 0.25, aLo: 0.2, eL: 0.6, wpL: 1.3});
const LIMP: FPose = P({lRo: 0.05, lLo: 0.05, lean: 0.12, aRf: 0.12, aRo: 0.14, eR: 0.35, wpR: 1.2, aLf: 0.55, aLo: -0.1, eL: 1.6, wpL: 1.3});

export const sGrin = (() => {
	const st = new Stage();
	const LEN = 30;
	const [dead, gr] = st.pair('deadlonely', 'grin', v3(6.75, 0, Z), WEST, 2.5);
	// кровь: царапины с начала боя, раны от Жнеца и Самурая, к утру — весь в крови
	dead.a.blood = [
		{t: 0, level: 0.25},
		{t: 12.3, level: 0.5},
		{t: 13.1, level: 0.75},
		{t: 23.2, level: 1},
	];

	// ---- Дедлонели против Грина
	st.clash(gr, dead, 0.7, {style: 'h'});
	st.clash(dead, gr, 1.55, {style: 'o'});
	st.clash(gr, dead, 2.4, {style: 'thrust'});
	st.hit(dead, gr, 3.3, {style: 'h', crit: true, knock: 0.55, slow: 0.5});
	// Грин шатается на краю и падает спиной в трещину
	gr.key(3.95, {...HURT, lean: -0.35, aRf: 1.6, aRo: 0.9, aLf: 1.4, aLo: 0.9}, 'out');
	gr.key(4.35, {...HURT, lean: -0.55, hp: -0.5, aRf: 2.2, aRo: 1.1, aLf: 2.0, aLo: 1.1});
	slide(gr, 4.35, 4.75, v3(4.2, 0.3, Z), {e: 'in'});
	gr.key(4.75, {...FALL_BACK, air: 1});
	slide(gr, 4.75, 5.45, v3(2.6, -4.9, Z + 0.2), {e: 'in'});
	st.sound(4.45, 'damage/hit2', 0.7);
	st.sound(5.45, 'random/fizz', 1);
	st.sound(5.5, 'fire/ignite', 0.8);
	st.burst(() => [{t: 5.45, pos: v3(2.6, -4.7, Z + 0.2), dir: v3(0, 1, 0), kind: 'fire', power: 1.6, seed: 1201}]);

	// Дедлонели подходит к краю и смотрит вниз
	dead.step(1.2).key(4.9, dead.guard).key(5.6, LOOK_DOWN, 'io');
	dead.hold(6.9);
	// разворачивается на шаги за спиной
	turn(dead, 6.95, 7.45, EAST);
	dead.key(7.45, dead.guard);

	// ---- трое FunTime выходят из метели
	const sam = st.add('samurai', v3(22, 0, Z - 1.5), WEST);
	const rea = st.add('reaper', v3(23.5, 0, Z + 1.6), WEST);
	const tox = st.add('toxik', v3(21, 0, Z + 0.2), WEST);
	goTo(tox, 6.4, 9.1, v3(9.0, 0, Z), {face: WEST, period: 0.21});
	goTo(sam, 6.6, 9.6, v3(9.1, 0, Z - 1.3), {face: WEST, period: 0.21});
	goTo(rea, 6.8, 9.9, v3(9.0, 0, Z + 1.3), {face: WEST, period: 0.21});
	for (let t = 7.0, i = 0; t < 9.8; t += 0.2, i++) st.sound(t, `step/snow${(i % 4) + 1}`, 0.25 + 0.04 * i);

	// Токсика — с одного удара; Самурай и Жнец берут в клещи
	st.kill(dead, tox, 9.6, {style: 'h', fall: 'side', crit: true});
	st.clash(sam, dead, 10.75, {style: 'h'});
	st.clash(dead, sam, 11.5, {style: 'o'});
	st.hit(rea, dead, 12.25, {style: 'o', knock: 0.35, heavy: true});
	st.hit(sam, dead, 13.05, {style: 'thrust', knock: 0.5, slow: 0.5});
	// сорвался за край — серпы вбиты в снег, висит
	dead.key(13.45, {...HURT, lean: -0.5, hp: -0.4, aRf: 2.3, aRo: 0.5, aLf: 2.3, aLo: 0.5});
	slide(dead, 13.35, 13.95, v3(EDGE - 0.3, -2.05, Z + 0.1), {e: 'in'});
	dead.key(13.95, HANG, 'in');
	st.sound(13.9, 'dig/snow3', 1);
	st.sound(13.95, 'block/chain/break1', 0.6, 0.7);
	st.shake(13.95, 0.6);
	st.burst(() => [{t: 13.95, pos: v3(EDGE, 0.05, Z + 0.1), dir: v3(-0.3, 1, 0), kind: 'smash', power: 0.6, seed: 1202}]);
	dead.key(14.6, {...HANG, lRf: 0.4, kR: 0.6, lLf: -0.2}, 'io').key(15.3, HANG, 'io');
	for (let t = 15.8; t < 23; t += 1.3) dead.key(t, {...HANG, lean: -0.04, lRf: 0.25}, 'io').key(t + 0.65, HANG, 'io');

	// Самурай и Жнец смотрят вниз — в метели только магма; уходят
	goTo(sam, 14.3, 15.4, v3(EDGE + 0.9, 0, Z - 0.6), {face: WEST, walk: true});
	goTo(rea, 14.4, 15.6, v3(EDGE + 1.1, 0, Z + 1.1), {face: WEST, walk: true});
	sam.key(16.0, LOOK_DOWN, 'io').hold(17.4);
	rea.key(16.1, LOOK_DOWN, 'io').hold(17.3);
	goTo(sam, 17.8, 22.5, v3(18, 0, Z - 3), {walk: true});
	goTo(rea, 17.7, 22.5, v3(18.5, 0, Z + 2), {walk: true});

	// ---- рассвет: вылезает и бредёт к постаменту
	dead.key(24.5, HANG);
	slide(dead, 24.6, 25.7, v3(EDGE - 0.15, -1.0, Z + 0.1), {e: 'io'});
	dead.key(25.6, PULL, 'io');
	slide(dead, 25.7, 26.6, v3(EDGE + 0.6, 0, Z + 0.1), {e: 'out'});
	dead.key(26.5, {...CROUCH, aLf: 0.6, aLo: -0.1, eL: 1.5}, 'out');
	dead.key(27.4, {...KNEEL, aRf: 0.15, eR: 0.3, aLf: 0.55, aLo: -0.1, eL: 1.6});
	dead.key(28.2, LIMP, 'io');
	turn(dead, 28.2, 28.9, NORTH);
	const steps = gait(dead, 29.0, LEN, (t) => 1.1 * (t - 29), LIMP);
	steps.forEach((t, i) => st.sound(t, `step/snow${(i % 4) + 1}`, 0.5));
	st.sound(25.0, 'dig/snow1', 0.8);
	st.sound(26.3, 'dig/snow4', 0.9);

	st.sound(0.1, 'ambient/nether/soulsand_valley/wind4', 0.7);
	st.sound(10, 'ambient/nether/soulsand_valley/wind2', 0.6);
	st.sound(18, 'ambient/nether/soulsand_valley/wind1', 0.6);
	st.sound(24.2, 'ambient/nether/soulsand_valley/wind3', 0.35);

	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		// сбоку с севера: за бойцами — раскрытый разлом
		[0, pair(dead.a, gr.a, {from: [0.2, 4.2, 0.9], to: [-0.3, 3.6, 0.6], fov: 44})],
		[3.1, pair(dead.a, gr.a, {from: [-0.4, 2.6, 0.3], to: [-0.6, 2.4, 0.25], lookK: 0.6, fov: 40})],
		// сверху в трещину: Грин падает в магму
		[4.3, fixed(v3(7.2, 3.2, Z + 2.6), v3(6.9, 3.0, Z + 2.2), v3(3.6, -1.5, Z), v3(2.8, -4.5, Z), 48)],
		// из трещины вверх: Дедлонели на краю на фоне красного неба
		[5.9, fixed(v3(3.0, -3.2, Z - 1.0), v3(3.1, -3.0, Z - 0.8), v3(5.4, 1.6, Z), v3(5.5, 1.7, Z), 50)],
		// из-за его спины: трое выходят из метели
		[6.95, fixed(v3(2.0, 2.6, Z + 1.8), v3(2.3, 2.5, Z + 1.5), v3(14, 1.2, Z), v3(10, 1.2, Z), 40)],
		[9.2, pair(dead.a, sam.a, {from: [-0.8, -3.6, 0.5], to: [-0.5, -3.1, 0.4], fov: 46})],
		// сбит за край: с поля, чуть сверху
		[12.9, fixed(v3(9.6, 2.4, Z - 5.6), v3(9.3, 2.2, Z - 5.1), v3(5.8, 0.4, Z), v3(4.8, -0.8, Z), 40)],
		// висит над магмой: через трещину, с западного края
		[14.1, fixed(v3(-1.2, 1.0, Z + 2.6), v3(-1.0, 0.9, Z + 2.2), v3(EDGE - 0.3, -0.9, Z + 0.1), v3(EDGE - 0.3, -0.8, Z + 0.1), 44)],
		// снизу, от его рук: двое смотрят вниз и уходят
		[16.0, fixed(v3(EDGE - 0.6, -0.15, Z - 1.4), v3(EDGE - 0.55, -0.1, Z - 1.2), v3(6.0, 1.7, Z), v3(6.6, 1.6, Z), 44)],
		// висит, метель; затемнение
		[19.5, fixed(v3(-2.5, 3.2, Z + 5.0), v3(-2.0, 3.0, Z + 4.2), v3(EDGE - 0.3, -0.9, Z + 0.1), v3(EDGE - 0.3, -0.7, Z + 0.1), 40)],
		// рассвет: серпы в снегу, он подтягивается и вылезает
		[23.6, fixed(v3(EDGE + 3.4, 1.0, Z + 2.4), v3(EDGE + 3.1, 1.0, Z + 2.1), v3(EDGE, -0.4, Z), v3(EDGE + 0.4, 0.6, Z), 42)],
		// встаёт и бредёт на север, к далёкому постаменту
		[26.9, fixed(v3(EDGE + 4.6, 1.0, Z + 3.4), v3(EDGE + 4.0, 1.5, Z + 2.6), v3(EDGE + 0.7, 1.1, Z), v3(EDGE + 0.4, 1.5, Z - 4), 44)],
	]);
	const Fade: React.FC<OverlayProps> = ({ft}) => {
		const k = sm(21.3, 23.0, ft) * (1 - sm(23.3, 24.8, ft));
		return k > 0.001 ? <AbsoluteFill style={{backgroundColor: '#000', opacity: k}} /> : null;
	};
	return scene('p2-grin', LEN, b, {
		shots,
		mood: (t) => (t < 23.2 ? WAR(t, {snow: 1.8}) : DAY({dawn: 0.45, snow: 0.6})),
		hide: (_id, t, a) => (a === gr.a && t > 5.5) || (t < 6.3 && (a === sam.a || a === rea.a || a === tox.a)),
		overlay: Fade,
	});
})();
