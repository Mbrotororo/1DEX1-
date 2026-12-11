import * as THREE from 'three';
import type {Mood} from '../Battlefield';
import {MOVIE_LEN} from '../film/Movie';
import {Stage, v3} from '../film/kit';
import {SOUTH} from '../film/common';
import type {Actor} from '../stage';

// Вторая часть «Предатель»: всё в мире первой части — поле с ПК на постаменте,
// городок и бар. Поле — как после битвы: разлом закрыт, трещина выжжена,
// логотип HW собран, на экране ПК снова HW (время первой части — её конец).

export const END_T = MOVIE_LEN;

// после битвы: сияние бледное, разлома нет, трещина осталась
export const AFTER: Mood = {dawn: 0, rift: 0, red: 0, scar: 1, snow: 0.45, aurora: 0.45};
export const DAY = (o: Partial<Mood> = {}): Mood => ({...AFTER, dawn: 1, aurora: 0, ...o});
export const NIGHT2 = (o: Partial<Mood> = {}): Mood => ({...AFTER, ...o});

// Оружие павших в первой части воткнуто в снег по всему полю (бойцов не видно).
// skip — чьё оружие уже убрали. Возвращает актёров, которых надо прятать.
const STUCK: [string, number, number, number][] = [
	['zako', -9, 2, 0.4],
	['vasabi', -5, 11.5, 1.2],
	['new2', -4.2, -1.2, -0.6],
	['new3', 5.6, 0.4, 2.0],
	['new4', 9, 6, -1.4],
	['new1', 12, 14, 0.9],
	['bain', 4.4, -3.5, 2.6],
	['grin', 13, 24, -2.2],
	['plaid', -12, 20, 1.6],
	['leopard', 2, 17, -0.3],
	['chef', -7, 26, 2.9],
	['pioner', -3, 37, 0.7],
	['akvych', 0.5, -5.2, 3.0],
	['zombie', 7, 30, -1.0],
];
// коса Нефора у ступеней — память о нём
export const SCYTHE_AT = v3(-0.4, 0, -11.3);
export const memorial = (st: Stage, skip: string[] = []): Set<Actor> => {
	const out = new Set<Actor>();
	for (const [id, x, z, f] of STUCK) {
		if (skip.includes(id)) continue;
		const p = st.add(id, v3(x, 0, z), f);
		p.a.drop = {t: -10, stick: true};
		out.add(p.a);
	}
	if (!skip.includes('nefor')) {
		const s = st.add('nefor', SCYTHE_AT.clone(), SOUTH);
		s.a.drop = {t: -10, stick: true};
		out.add(s.a);
	}
	return out;
};

export const hideSet =
	(...sets: (Set<Actor> | Actor[])[]) =>
	(_id: string, _t: number, a: Actor) =>
		sets.some((s) => (s instanceof Set ? s.has(a) : s.includes(a)));

// на ступенях постамента (нижний ярус — высота 1)
export const STEP_Y = 1;
export const tmp = new THREE.Vector3();
