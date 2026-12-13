import * as THREE from 'three';
import type {FPose} from '../war/rig';
import {heroMats} from './Hero';

// Рука тянется к точке. У рига три угла на руку (плечо вперёд, плечо в сторону, локоть);
// подбираем их так, чтобы кисть пришла в цель: несколько шагов метода Гаусса—Ньютона
// с затуханием. Работает и когда цель недостижима — рука просто тянется в её сторону.

type Side = 'R' | 'L';
const KEYS: Record<Side, [keyof FPose, keyof FPose, keyof FPose]> = {R: ['aRf', 'aRo', 'eR'], L: ['aLf', 'aLo', 'eL']};
const LIMITS: [number, number][] = [
	[-1.2, 3.3],
	[-1.3, 1.9],
	[0.04, 2.55],
];

const hand = (pose: FPose, side: Side, pos: THREE.Vector3, facing: number, out: THREE.Vector3) => {
	const m = heroMats(pos, facing, pose);
	return out.set(0, 0, 0).applyMatrix4(side === 'R' ? m.handR : m.handL);
};

const p0 = new THREE.Vector3();
const p1 = new THREE.Vector3();
const err = new THREE.Vector3();

export const reach = (pose: FPose, side: Side, target: THREE.Vector3, pos: THREE.Vector3, facing: number, weight = 1, iters = 10): FPose => {
	if (weight <= 0) return pose;
	const keys = KEYS[side];
	const cur = {...pose};
	const H = 0.002;
	for (let it = 0; it < iters; it++) {
		hand(cur, side, pos, facing, p0);
		err.copy(target).sub(p0);
		if (err.lengthSq() < 1e-7) break;
		// якобиан 3×3: столбец — как сдвигается кисть при изменении угла
		const J: number[][] = [
			[0, 0, 0],
			[0, 0, 0],
			[0, 0, 0],
		];
		for (let c = 0; c < 3; c++) {
			const trial = {...cur, [keys[c]]: (cur[keys[c]] as number) + H};
			hand(trial, side, pos, facing, p1);
			J[0][c] = (p1.x - p0.x) / H;
			J[1][c] = (p1.y - p0.y) / H;
			J[2][c] = (p1.z - p0.z) / H;
		}
		// затухающие наименьшие квадраты: (JᵀJ + λI) Δ = Jᵀ e
		const A = [
			[0, 0, 0],
			[0, 0, 0],
			[0, 0, 0],
		];
		const b = [0, 0, 0];
		const e = [err.x, err.y, err.z];
		for (let r = 0; r < 3; r++) {
			for (let c = 0; c < 3; c++) A[r][c] = J[0][r] * J[0][c] + J[1][r] * J[1][c] + J[2][r] * J[2][c] + (r === c ? 0.002 : 0);
			b[r] = J[0][r] * e[0] + J[1][r] * e[1] + J[2][r] * e[2];
		}
		const d = solve3(A, b);
		for (let c = 0; c < 3; c++) {
			const step = Math.max(-0.35, Math.min(0.35, d[c]));
			(cur[keys[c]] as number) = Math.max(LIMITS[c][0], Math.min(LIMITS[c][1], (cur[keys[c]] as number) + step));
		}
	}
	if (weight >= 1) return cur;
	const out = {...pose};
	for (const k of keys) (out[k] as number) = (pose[k] as number) + ((cur[k] as number) - (pose[k] as number)) * weight;
	return out;
};

const solve3 = (A: number[][], b: number[]) => {
	const det = (m: number[][]) => m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
	const D = det(A);
	if (Math.abs(D) < 1e-12) return [0, 0, 0];
	const col = (i: number) => A.map((row, r) => row.map((v, c) => (c === i ? b[r] : v)));
	return [det(col(0)) / D, det(col(1)) / D, det(col(2)) / D];
};
