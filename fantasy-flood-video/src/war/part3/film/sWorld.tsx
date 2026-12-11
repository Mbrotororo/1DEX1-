import {Stage, v3} from '../../film/kit';
import {cuts, fixed} from '../../film/common';
import {scene} from '../../film/scene';
import {DAY} from '../../part2/common';
import {ANCHOR_AT, BELL, BLAST, HILL_TOP, POND} from '../world3';

// Проверка мира третьей части: ПК, колокол, холм с якорем, пруд, ворота, разлом на площади.
export const sWorld = (() => {
	const st = new Stage();
	const LEN = 8;
	const b = st.build(LEN);
	const shots = cuts(b, LEN, [
		[0, fixed(v3(0, 9, 34), v3(0, 9, 34), v3(0, 4, -10), v3(0, 4, -10), 50)],
		[1, fixed(v3(-14, 3, 14), v3(-14, 3, 14), v3(0, 2, 0), v3(0, 2, 0), 40)],
		[2, fixed(v3(BELL.x - 2.2, 2.2, BELL.z + 4.2), v3(BELL.x - 2.2, 2.2, BELL.z + 4.2), v3(BELL.x, 2.0, BELL.z), v3(BELL.x, 2.0, BELL.z), 40)],
		[3, fixed(v3(0, 6, 8), v3(0, 6, 8), HILL_TOP, HILL_TOP, 45)],
		[4, fixed(ANCHOR_AT.clone().add(v3(-4, 2, 5)), ANCHOR_AT.clone().add(v3(-4, 2, 5)), ANCHOR_AT, ANCHOR_AT, 45)],
		[5, fixed(v3(POND.x + 8, 5, POND.z + 10), v3(POND.x + 8, 5, POND.z + 10), v3(POND.x, 0, POND.z), v3(POND.x, 0, POND.z), 50)],
		[6, fixed(v3(BLAST.x - 12, 6, BLAST.z + 16), v3(BLAST.x - 12, 6, BLAST.z + 16), BLAST, BLAST, 50)],
		[7, fixed(v3(30, 40, 40), v3(30, 40, 40), v3(30, 0, -30), v3(30, 0, -30), 60)],
	]);
	return scene('p3-world', LEN, b, {
		shots,
		mood: () => DAY(),
		world: 'spawn3',
		spawn3: (t) => ({pc: 1, bell: [1.2, 2.2], anchor: 4, crack: 1, holes: [[POND.x + 2, POND.z, 0, 1.2]], rift: 1, blast: t > 6 ? t - 6 : -1, snow: 0.5}),
	});
})();
