import {Stage, v3} from '../film/kit';
import {SOUTH, breathe, cuts, fixed} from '../film/common';
import {scene, type SceneDef} from '../film/scene';
import {AFTER, STEP_Y, hideSet, memorial} from './common';

// Заглушка сцены, пока она не поставлена: трое у ПК, общий план
export const stub = (id: string, len: number): SceneDef => {
	const st = new Stage();
	const me = st.add('me', v3(-0.4, STEP_Y, -12.6), SOUTH);
	const smy = st.add('smyrf', v3(-2.3, STEP_Y, -12.9), SOUTH);
	const bl = st.add('bloodu', v3(1.6, STEP_Y, -12.9), SOUTH);
	[me, smy, bl].forEach((p, i) => breathe(p, 0, len, i));
	const ghosts = memorial(st);
	const b = st.build(len);
	const shots = cuts(b, len, [[0, fixed(v3(6, 2.2, 2), v3(4, 2.6, -2), v3(0, 2, -13), v3(0, 2.4, -14), 44)]]);
	return scene(id, len, b, {shots, mood: () => AFTER, hide: hideSet(ghosts)});
};
