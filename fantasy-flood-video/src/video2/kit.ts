import * as THREE from 'three';

// Конструктор студии: коробки складываются в одну геометрию на материал (мало вызовов
// отрисовки). У каждой вершины записано, какой коробке она принадлежит (размер, поворот) —
// по этим данным шейдер kitMat рисует скруглённые рёбра. Развёртка — в метрах: 1 блок
// текстуры (16 пикселей) на 1 метр, если не задан свой масштаб.

type V3 = [number, number, number];
export type BoxOpts = {rot?: V3; q?: THREE.Quaternion; uv?: number; uvOff?: [number, number]; order?: THREE.EulerOrder};

type Buf = {pos: number[]; nor: number[]; uv: number[]; local: number[]; half: number[]; quat: number[]};
const FACES: {n: V3; a: V3; b: V3}[] = [
	{n: [1, 0, 0], a: [0, 0, -1], b: [0, 1, 0]},
	{n: [-1, 0, 0], a: [0, 0, 1], b: [0, 1, 0]},
	{n: [0, 1, 0], a: [1, 0, 0], b: [0, 0, -1]},
	{n: [0, -1, 0], a: [1, 0, 0], b: [0, 0, 1]},
	{n: [0, 0, 1], a: [1, 0, 0], b: [0, 1, 0]},
	{n: [0, 0, -1], a: [-1, 0, 0], b: [0, 1, 0]},
];

export class Kit {
	private bufs = new Map<string, Buf>();
	private m = new THREE.Matrix4();
	private stack: THREE.Matrix4[] = [];

	// временный сдвиг/поворот для группы коробок (например, всё кресло)
	push(pos: V3, rot: V3 = [0, 0, 0]) {
		this.stack.push(this.m.clone());
		this.m.multiply(new THREE.Matrix4().compose(new THREE.Vector3(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)), new THREE.Vector3(1, 1, 1)));
		return this;
	}
	pop() {
		this.m.copy(this.stack.pop()!);
		return this;
	}

	// коробка: центр c, размеры s (метры)
	box(mat: string, c: V3, s: V3, o: BoxOpts = {}) {
		let b = this.bufs.get(mat);
		if (!b) {
			b = {pos: [], nor: [], uv: [], local: [], half: [], quat: []};
			this.bufs.set(mat, b);
		}
		const local = new THREE.Matrix4().compose(
			new THREE.Vector3(...c),
			o.q ?? new THREE.Quaternion().setFromEuler(new THREE.Euler(...(o.rot ?? [0, 0, 0]), o.order ?? 'XYZ')),
			new THREE.Vector3(1, 1, 1),
		);
		const world = this.m.clone().multiply(local);
		const q = new THREE.Quaternion().setFromRotationMatrix(world);
		const h: V3 = [s[0] / 2, s[1] / 2, s[2] / 2];
		const k = o.uv ?? 1;
		const off = o.uvOff ?? [0, 0];
		const v = new THREE.Vector3();
		const n = new THREE.Vector3();
		for (const f of FACES) {
			const corner = (sa: number, sb: number): V3 => [0, 1, 2].map((i) => (f.n[i] + f.a[i] * sa + f.b[i] * sb) * h[i]) as V3;
			const pts: [V3, number, number][] = [
				[corner(-1, -1), -1, -1],
				[corner(1, -1), 1, -1],
				[corner(1, 1), 1, 1],
				[corner(-1, -1), -1, -1],
				[corner(1, 1), 1, 1],
				[corner(-1, 1), -1, 1],
			];
			const lenA = Math.abs(f.a[0]) * h[0] + Math.abs(f.a[1]) * h[1] + Math.abs(f.a[2]) * h[2];
			const lenB = Math.abs(f.b[0]) * h[0] + Math.abs(f.b[1]) * h[1] + Math.abs(f.b[2]) * h[2];
			n.set(...f.n).applyQuaternion(q);
			for (const [p, sa, sb] of pts) {
				v.set(...p).applyMatrix4(world);
				b.pos.push(v.x, v.y, v.z);
				b.nor.push(n.x, n.y, n.z);
				b.uv.push((sa * lenA + lenA) * k + off[0], (sb * lenB + lenB) * k + off[1]);
				b.local.push(p[0], p[1], p[2]);
				b.half.push(h[0], h[1], h[2]);
				b.quat.push(q.x, q.y, q.z, q.w);
			}
		}
		return this;
	}

	// балка квадратного сечения от точки a до точки b
	beam(mat: string, a: V3, b: V3, thick: number, thick2 = thick) {
		const va = new THREE.Vector3(...a);
		const vb = new THREE.Vector3(...b);
		const dir = vb.clone().sub(va);
		const len = dir.length();
		const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
		const c = va.clone().add(vb).multiplyScalar(0.5);
		return this.box(mat, [c.x, c.y, c.z], [thick, len, thick2], {q});
	}

	build(): Record<string, THREE.BufferGeometry> {
		const out: Record<string, THREE.BufferGeometry> = {};
		for (const [key, b] of this.bufs) {
			const g = new THREE.BufferGeometry();
			g.setAttribute('position', new THREE.Float32BufferAttribute(b.pos, 3));
			g.setAttribute('normal', new THREE.Float32BufferAttribute(b.nor, 3));
			g.setAttribute('uv', new THREE.Float32BufferAttribute(b.uv, 2));
			g.setAttribute('aLocal', new THREE.Float32BufferAttribute(b.local, 3));
			g.setAttribute('aHalf', new THREE.Float32BufferAttribute(b.half, 3));
			g.setAttribute('aQuat', new THREE.Float32BufferAttribute(b.quat, 4));
			g.computeBoundingSphere();
			out[key] = g;
		}
		return out;
	}
}
