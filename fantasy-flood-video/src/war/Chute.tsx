import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import type {Chute as ChuteSpan} from './moves';
import type {RigMats} from './rig';

// Парашют FunTime из пиксельных кубиков: дуга полосками красного и
// тёмно-бордового (цвета FunTime), сверху и снизу — их эмблема, стропы к
// плечам. Хлопок при раскрытии, после посадки купол опадает вперёд и
// пропадает (как в Free Fire).

const CELL = 0.3;
const NX = 15;
const NZ = 9;
const RED = new THREE.Color('#c8142c');
const WINE = new THREE.Color('#3a0a12');
const EDGE = new THREE.Color('#7c0a1a');
const half = (NX - 1) / 2;
// высота столбика дуги: края опущены
const colY = (i: number) => {
	const u = (i - half) / half;
	return 1.15 - Math.round((u * u * 1.15) / CELL) * CELL;
};
const colX = (i: number) => (i - half) * CELL;
const rowZ = (j: number) => (j - (NZ - 1) / 2) * CELL;

// купол в своих осях: центр нижней кромки — (0, 0, 0), стропы сходятся внизу
const canopyGeometry = () => {
	const pos: number[] = [];
	const nor: number[] = [];
	const col: number[] = [];
	const idx: number[] = [];
	const box = new THREE.BoxGeometry(CELL, CELL, CELL);
	const bp = box.getAttribute('position') as THREE.BufferAttribute;
	const bn = box.getAttribute('normal') as THREE.BufferAttribute;
	const bi = box.getIndex()!;
	const add = (x: number, y: number, z: number, c: THREE.Color) => {
		const base = pos.length / 3;
		for (let i = 0; i < bp.count; i++) {
			pos.push(bp.getX(i) + x, bp.getY(i) + y, bp.getZ(i) + z);
			nor.push(bn.getX(i), bn.getY(i), bn.getZ(i));
			col.push(c.r, c.g, c.b);
		}
		for (let i = 0; i < bi.count; i++) idx.push(base + bi.getX(i));
	};
	for (let i = 0; i < NX; i++) {
		const stripe = Math.floor((i + 1) / 2) % 2 === 0 ? RED : WINE;
		for (let j = 0; j < NZ; j++) {
			add(colX(i), colY(i), rowZ(j), j === 0 || j === NZ - 1 ? EDGE : stripe);
			// крайние ряды — бортик вниз
			if (i === 0 || i === NX - 1) add(colX(i), colY(i) - CELL, rowZ(j), EDGE);
		}
	}
	const g = new THREE.BufferGeometry();
	g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
	g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
	g.setIndex(idx);
	return g;
};

// Эмблема поверх клеток середины купола: квадрат 9×9 клеток, сверху — для
// вида сверху сзади, снизу — чтобы читалась с земли
const LOGO_COLS = NZ;
const logoGeometry = () => {
	const pos: number[] = [];
	const nor: number[] = [];
	const uv: number[] = [];
	const idx: number[] = [];
	const S = LOGO_COLS * CELL;
	const i0 = half - (LOGO_COLS - 1) / 2;
	const h = CELL / 2;
	const e = 0.006;
	for (let i = i0; i < i0 + LOGO_COLS; i++)
		for (let j = 0; j < NZ; j++) {
			const x = colX(i);
			const z = rowZ(j);
			const y = colY(i);
			for (const top of [true, false]) {
				const yy = top ? y + h + e : y - h - e;
				const base = pos.length / 3;
				const cs = top
					? [
							[x - h, z + h],
							[x + h, z + h],
							[x + h, z - h],
							[x - h, z - h],
						]
					: [
							[x - h, z - h],
							[x + h, z - h],
							[x + h, z + h],
							[x - h, z + h],
						];
				for (const [cx, cz] of cs) {
					pos.push(cx, yy, cz);
					nor.push(0, top ? 1 : -1, 0);
					uv.push(top ? 0.5 - cx / S : 0.5 + cx / S, 0.5 + cz / S);
				}
				idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
			}
		}
	const g = new THREE.BufferGeometry();
	g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
	g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
	g.setIndex(idx);
	return g;
};

// углы купола, куда крепятся стропы (в осях купола)
const HW = half * CELL;
const HD = ((NZ - 1) / 2) * CELL;
const ANCHORS = [
	[-HW, -0.35, -HD],
	[-HW, -0.35, HD],
	[HW, -0.35, -HD],
	[HW, -0.35, HD],
	[-HW * 0.45, 0.6, 0],
	[HW * 0.45, 0.6, 0],
].map(([x, y, z]) => new THREE.Vector3(x, y, z));

const backOut = (k: number) => {
	const c = 2.2;
	return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2);
};

const HEIGHT = 3.2; // от шеи до кромки купола

export const Chute: React.FC<{span: ChuteSpan; t: number; mats: RigMats; facing: number; logo: THREE.Texture}> = ({span, t, mats, facing, logo}) => {
	const geo = useMemo(canopyGeometry, []);
	const mat = useMemo(() => new THREE.MeshLambertMaterial({vertexColors: true}), []);
	const logoGeo = useMemo(logoGeometry, []);
	const logoMat = useMemo(() => new THREE.MeshLambertMaterial({map: logo}), [logo]);
	const lineGeo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(ANCHORS.length * 6), 3));
		return g;
	}, []);
	const lineMat = useMemo(() => new THREE.LineBasicMaterial({color: '#3a3330'}), []);

	const open = Math.min(1, Math.max(0, (t - span.t0) / 0.32));
	const gone = Math.max(0, (t - span.t1) / 0.45);
	const visible = t >= span.t0 && gone < 1;

	// шея бойца и плечи
	const neck = new THREE.Vector3(0, 24, 0).applyMatrix4(mats.body);
	const shR = new THREE.Vector3(0, 0, 0).applyMatrix4(mats.armR);
	const shL = new THREE.Vector3(0, 0, 0).applyMatrix4(mats.armL);
	// хлопок: купол раскрывается с перехлёстом
	const s = open < 1 ? Math.max(0.02, backOut(open)) : 1;
	// после посадки опадает вперёд и сплющивается
	const fwd = new THREE.Vector3(Math.sin(facing), 0, Math.cos(facing));
	const center = neck
		.clone()
		.add(new THREE.Vector3(0, HEIGHT * (0.35 + 0.65 * Math.min(1, open * 1.4)) * (1 - gone * 0.75), 0))
		.addScaledVector(fwd, gone * 1.6);
	const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(gone * 1.1, facing, 0, 'YXZ'));
	const scale = new THREE.Vector3(s * (1 - gone * 0.4), s * (1 - gone * 0.9), s);
	const m = new THREE.Matrix4().compose(center, q, scale);

	useLayoutEffect(() => {
		const a = lineGeo.getAttribute('position') as THREE.BufferAttribute;
		ANCHORS.forEach((v, i) => {
			const top = v.clone().applyMatrix4(m);
			const sh = v.x < 0 ? shR : shL;
			a.setXYZ(i * 2, top.x, top.y, top.z);
			a.setXYZ(i * 2 + 1, sh.x, sh.y, sh.z);
		});
		a.needsUpdate = true;
		lineGeo.computeBoundingSphere();
	});
	if (!visible) return null;
	return (
		<group>
			<mesh geometry={geo} material={mat} position={center} quaternion={q} scale={scale} />
			<mesh geometry={logoGeo} material={logoMat} position={center} quaternion={q} scale={scale} />
			{gone < 0.3 ? <lineSegments geometry={lineGeo} material={lineMat} /> : null}
		</group>
	);
};
