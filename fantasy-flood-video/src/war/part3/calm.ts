import * as THREE from 'three';
import {cam, type Mk, type PairCam} from '../film/common';
import {chestAt, headAt, type Actor} from '../stage';

// Плавная камера третьей части. Точка, за которой следит камера, — среднее
// её положений за окно ±w секунд (веса по Гауссу): толчки корпуса от ударов,
// шаги и рывки не дёргают кадр, камера ведёт бойцов как оператор со стедикамом.
// Встряски от ударов в третьей части нет совсем (см. LiveStage.shake).

const N = 15;
export const smooth = (f: (t: number) => THREE.Vector3, t: number, w = 0.6) => {
	const out = new THREE.Vector3();
	let sw = 0;
	for (let i = 0; i < N; i++) {
		const u = (i / (N - 1)) * 2 - 1;
		const wt = Math.exp(-u * u * 3);
		out.addScaledVector(f(t + u * w), wt);
		sw += wt;
	}
	return out.divideScalar(sw);
};

const sm = (k: number) => k * k * (3 - 2 * k);

// как pairShot, но точки пары сглажены; сдвиг [вдоль, вбок, вверх] от середины
export const calmPair =
	(a: Actor, b: Actor, o: PairCam, w = 0.6): Mk =>
	(t0, t1) => ({
		kind: 'fn',
		t0,
		t1,
		f: (_ft, s, k) => {
			const ca = smooth((x) => chestAt(a, x), s, w);
			const cb = smooth((x) => chestAt(b, x), s, w);
			const d = cb.clone().sub(ca).setY(0);
			if (d.lengthSq() < 1e-4) d.set(0, 0, 1);
			d.normalize();
			const n = new THREE.Vector3(-d.z, 0, d.x);
			const mid = ca.clone().lerp(cb, 0.5);
			const e = sm(Math.min(1, Math.max(0, k)));
			const [al, si, up] = o.from.map((v, i) => v + (o.to[i] - v) * e);
			const pos = mid.clone().addScaledVector(d, al).addScaledVector(n, si);
			pos.y = Math.max(0.3, mid.y + up);
			const look = ca
				.clone()
				.lerp(cb, o.lookK ?? 0.5)
				.add(new THREE.Vector3(0, o.lookY ?? 0, 0));
			return cam(pos, look, o.fov ?? 40, o.roll ?? 0);
		},
	});

// камера на одного бойца: [вперёд, вбок, вверх] в осях его взгляда (сглаженных)
export const calmActor =
	(a: Actor, from: [number, number, number], to: [number, number, number], fov = 40, lookY = 0, w = 0.7): Mk =>
	(t0, t1) => ({
		kind: 'fn',
		t0,
		t1,
		f: (_ft, s, k) => {
			const h = smooth((x) => headAt(a, x), s, w);
			const c = smooth((x) => chestAt(a, x), s, w);
			const f = new THREE.Vector3(Math.sin(a.facing), 0, Math.cos(a.facing));
			const n = new THREE.Vector3(-f.z, 0, f.x);
			const e = sm(Math.min(1, Math.max(0, k)));
			const [fw, si, up] = from.map((v, i) => v + (to[i] - v) * e);
			const pos = c.clone().addScaledVector(f, fw).addScaledVector(n, si);
			pos.y = Math.max(0.3, c.y + up);
			return cam(pos, h.clone().add(new THREE.Vector3(0, lookY, 0)), fov);
		},
	});
