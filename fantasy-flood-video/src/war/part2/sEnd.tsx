import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {FPose} from '../rig';
import {chestAt, headAt, matsAt, placeAt, poseAt, weaponSeg, type Actor} from '../stage';
import {Stage, v3, who, type Puppet} from '../film/kit';
import {cam, cuts, fixed, fn} from '../film/common';
import {scene, type FxProps} from '../film/scene';
import {PcBody} from '../../dance/Pc';
import {radialTexture} from '../../dance/textures';
import {NIGHT2, bodiesFrom, hideSet, memorial, turn, walkPath} from './common';
import {sBetray} from './sBetray';
import {sRevenge} from './sRevenge';
import {PANT, sStorm} from './sStorm';

// 12. Финал (7:35–8:00). Bloodu поднимается к постаменту и выбивает ПК, как блок
// в Minecraft: ПК выпадает маленьким предметом, Bloodu подбирает его и уносит
// в метель — голубой огонёк экрана тает в снегу. Позади, под снегом, лежит Кислота:
// снег над ним вздрагивает, пальцы сжимают кинжал, он открывает глаза — опять возрождается.

const NORTH = Math.PI;
const SOUTH = 0;

const ITEM_K = 0.12; // ПК-предмет: 0.41 × 0.47 × 0.40
const ITEM_H = 3.9 * ITEM_K;

// Bloodu: усталый, лук SMYRF в левой руке; правая пустая (меч убрал)
const CARRY: FPose = {...PANT, lean: 0.16, aRf: 0.06, aRo: 0.26, eR: 0.12, wpR: 0};
const MINE_UP: FPose = {...PANT, lean: 0.1, hp: -0.3, aRf: 2.15, aRo: 0.04, eR: 0.35};
const MINE_HIT: FPose = {...PANT, lean: 0.22, hp: -0.2, aRf: 1.15, aRo: 0.02, eR: 0.1};

const SWINGS = [6.6, 6.9, 7.2, 7.5, 7.8, 8.1];
export const BRK = 8.3; // ПК выбит
const LAND = BRK + 0.5;
const PICK = 9.4; // предмет летит в руку
const GOT = PICK + 0.22;
const WAKE = 23.6; // Кислота открывает глаза
const GRIP = 22.2;
const LEN = 25;

const sstep = (a: number, b: number, t: number) => {
	const k = Math.max(0, Math.min(1, (t - a) / (b - a)));
	return k * k * (3 - 2 * k);
};

// Снег на лежащем теле: «сугроб» из ступенек 15 см (как в Minecraft) повторяет
// форму тела — сверху слой снега, по бокам наметено от земли.
export type Part = 'body' | 'head' | 'armR' | 'armL' | 'legR' | 'legL';
const PARTS: [Part, number, number, number, number][] = [
	// часть, центр по Y (пиксели), длина, ширина, половина толщины
	['body', 6, 12, 8, 2],
	['head', 4, 8, 8, 4],
	['armR', -4, 12, 4, 2],
	['armL', -4, 12, 4, 2],
	['legR', -6, 12, 4, 2],
	['legL', -6, 12, 4, 2],
];
type Foot = {part: Part; cx: number; cz: number; ux: number; uz: number; hl: number; hw: number; top: number};
const footprint = (a: Actor, t: number): Foot[] => {
	const m = matsAt(a, t);
	const out: Foot[] = [];
	for (const [part, cy, len, wid, half] of PARTS) {
		const mm = m[part];
		const s = new THREE.Vector3().setFromMatrixScale(mm).x;
		const c = new THREE.Vector3(0, cy, 0).applyMatrix4(mm);
		const o = new THREE.Vector3().setFromMatrixPosition(mm);
		const u = new THREE.Vector3(0, 1, 0).applyMatrix4(mm).sub(o).normalize();
		if (Math.abs(u.y) > 0.55 || c.y > 0.6) continue; // конечность поднята — снег не лежит
		const h = Math.hypot(u.x, u.z);
		out.push({part, cx: c.x, cz: c.z, ux: u.x / h, uz: u.z / h, hl: (len * s) / 2, hw: (wid * s) / 2, top: c.y + half * s});
	}
	return out;
};
const GROUND = 0.06;
const CELL = 0.15;
const DRIFT = 0.3;
const LAYER = 0.04; // высота слоя снега (как snow layer в Minecraft)
const q = (y: number) => GROUND + Math.max(1, Math.round((y - GROUND) / LAYER)) * LAYER;
export type Cell = {x: number; z: number; y0: number; top: number; k: number; n: number; owner: Part};
const hash = (i: number, j: number, s: number) => {
	let h = Math.imul(i * 374761393 + j * 668265263 + s * 2147483647, 1274126177);
	h = Math.imul(h ^ (h >>> 13), 1103515245);
	return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
export const snowField = (a: Actor, seed: number): Cell[] => {
	const fs = footprint(a, 0);
	if (fs.length === 0) return [];
	const r = 1.3;
	const x0 = Math.min(...fs.map((f) => f.cx)) - r;
	const x1 = Math.max(...fs.map((f) => f.cx)) + r;
	const z0 = Math.min(...fs.map((f) => f.cz)) - r;
	const z1 = Math.max(...fs.map((f) => f.cz)) + r;
	const xs: number[] = [];
	const zs: number[] = [];
	for (let x = Math.floor(x0 / CELL) * CELL; x < x1; x += CELL) xs.push(x + CELL / 2);
	for (let z = Math.floor(z0 / CELL) * CELL; z < z1; z += CELL) zs.push(z + CELL / 2);
	const nx = xs.length;
	const nz = zs.length;
	// высота «под снегом»: верх тела или нанос у его края
	let H = new Float32Array(nx * nz).fill(GROUND);
	const IN = new Float32Array(nx * nz).fill(-1);
	const own: Part[] = [];
	xs.forEach((px, i) =>
		zs.forEach((pz, j) => {
			let top = -1;
			let owner: Part = 'body';
			let dmin = 9;
			let near: Foot = fs[0];
			for (const f of fs) {
				const dx = px - f.cx;
				const dz = pz - f.cz;
				const ea = Math.max(0, Math.abs(dx * f.ux + dz * f.uz) - f.hl);
				const eb = Math.max(0, Math.abs(-dx * f.uz + dz * f.ux) - f.hw);
				const d = Math.hypot(ea, eb);
				if (d === 0 && f.top > top) {
					top = f.top;
					owner = f.part;
				}
				if (d < dmin) {
					dmin = d;
					near = f;
				}
			}
			const id = i * nz + j;
			if (top > 0) {
				H[id] = top;
				IN[id] = top;
				own[id] = owner;
			} else {
				const e = Math.max(0, 1 - dmin / DRIFT);
				H[id] = GROUND + (near.top - GROUND) * e * e * (3 - 2 * e);
				own[id] = near.part;
			}
		}),
	);
	// сглаживание: сугроб без резких ям и зубцов
	for (let pass = 0; pass < 2; pass++) {
		const B = new Float32Array(H);
		for (let i = 1; i < nx - 1; i++)
			for (let j = 1; j < nz - 1; j++) {
				let sum = 0;
				for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) sum += H[(i + di) * nz + j + dj];
				B[i * nz + j] = Math.max(sum / 9, IN[i * nz + j]);
			}
		H = B;
	}
	const out: Cell[] = [];
	xs.forEach((px, i) =>
		zs.forEach((pz, j) => {
			const id = i * nz + j;
			const top = H[id];
			if (top - GROUND < 0.03) return;
			const inside = IN[id] > 0;
			const k = inside ? 1 : Math.min(1, (top - GROUND) / 0.18);
			out.push({x: px, z: pz, y0: inside ? IN[id] - 0.06 : GROUND - 0.03, top, k, n: hash(Math.round(px / CELL), Math.round(pz / CELL), seed), owner: own[id]});
		}),
	);
	return out;
};

// сугроб: кубики растут (снег идёт), над спиной вздрагивают, над рукой и головой разлетаются
export const SnowHeap: React.FC<{cells: Cell[]; t: number; tex: THREE.Texture; heave?: (t: number) => number; gone?: Partial<Record<Part, number>>}> = ({cells, t, tex, heave, gone}) => {
	const mesh = useMemo(() => {
		const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial({map: tex}), cells.length);
		m.frustumCulled = false;
		return m;
	}, [cells, tex]);
	const depth = 0.06 + 0.002 * t;
	const hv = heave ? heave(t) : 0;
	cells.forEach((c, i) => {
		const g = gone?.[c.owner];
		if (g !== undefined && t >= g) {
			M4.makeScale(0, 0, 0);
		} else {
			const lift = c.owner === 'body' ? hv * c.k : c.owner === 'legR' || c.owner === 'legL' || c.owner === 'armL' ? hv * 0.35 * c.k : 0;
			const y1 = q(c.top + depth * (c.n < 0.85 ? 1 : 1.5) * c.k) + lift;
			const y0 = c.y0 + lift * 0.5;
			M4.compose(V3.set(c.x, (y0 + y1) / 2, c.z), Q0, S3.set(CELL, y1 - y0, CELL));
		}
		mesh.setMatrixAt(i, M4);
	});
	mesh.instanceMatrix.needsUpdate = true;
	return <primitive object={mesh} />;
};
const M4 = new THREE.Matrix4();
const V3 = new THREE.Vector3();
const S3 = new THREE.Vector3();
const Q0 = new THREE.Quaternion();

export const sEnd = (() => {
	const st = new Stage();
	const mem = memorial(st);
	bodiesFrom(st, sStorm, ['samurai', 'wolf', 'ronin', 'reaper', 'assassin', 'psycho']);
	bodiesFrom(st, sBetray, ['deadlonely']);
	bodiesFrom(st, sRevenge, ['me']);
	const covered = st.extra.filter((a) => ['deadlonely', 'me'].includes(a.def.id));

	// ---- Кислота: лежит лицом в снег, кинжал выпал рядом с рукой
	const kb = sBetray.actors.find((a) => a.def.id === 'kislota_p2')!;
	const kEnd = sBetray.len + 30;
	const kpl = placeAt(kb, kEnd);
	const K0 = poseAt(kb, kEnd);
	const kis = st.add(kb.def, kpl.pos.clone(), kpl.facing, K0);
	kis.a.blood = [{t: 0, level: 1}];
	kis.a.drop = {t: -10, until: GRIP};
	kis.a.deadAt = -10;
	kis.a.wakeAt = WAKE;
	// снег над спиной вздрагивает — раз, другой
	kis
		.key(19.6, K0, 'io')
		.key(19.85, {...K0, lean: K0.lean - 0.1}, 'io')
		.key(20.3, K0, 'io')
		.key(21.1, K0, 'io')
		.key(21.35, {...K0, lean: K0.lean - 0.14}, 'io')
		.key(21.8, {...K0, lean: K0.lean - 0.04}, 'io')
		// пальцы находят кинжал — рука приподнимается из снега вместе с ним
		.key(GRIP - 0.3, {...K0, lean: K0.lean - 0.04, aRf: K0.aRf + 0.05}, 'io')
		.key(GRIP + 0.12, {...K0, lean: K0.lean - 0.04, aRf: K0.aRf - 0.25, eR: K0.eR + 0.15}, 'out')
		.hold(23.0)
		// голова поворачивается и приподнимается из снега
		.key(23.5, {...K0, lean: K0.lean - 0.06, aRf: K0.aRf - 0.25, eR: K0.eR + 0.15, hy: 1.4, hp: -0.45}, 'io')
		.hold(LEN);
	const kCells = snowField(kis.a, 100);
	const bodyCells = covered.map((a, i) => snowField(a, 200 + i));
	const bump = (t: number, t0: number) => Math.max(0, Math.sin(Math.PI * Math.min(1, Math.max(0, (t - t0) / 0.6))));
	const heave = (t: number) => bump(t, 19.6) * 0.04 + bump(t, 21.1) * 0.065;
	const goneAt: Partial<Record<Part, number>> = {armR: GRIP, head: 23.1};

	const hk = () => chestAt(kis.a, 21.3).add(v3(0, 0.12, 0));
	st.burst(() => [
		{t: 19.75, pos: hk(), dir: v3(0, 1, 0), kind: 'smash', power: 0.22, seed: 9501},
		{t: 21.3, pos: hk(), dir: v3(0, 1, 0), kind: 'smash', power: 0.35, seed: 9502},
		{t: GRIP, pos: weaponSeg(kis.a, GRIP)[0].add(v3(0, 0.1, 0)), dir: v3(0, 1, 0), kind: 'smash', power: 0.3, seed: 9503},
		{t: 23.15, pos: headAt(kis.a, 23.15).add(v3(0, 0.15, 0)), dir: v3(0, 1, 0), kind: 'smash', power: 0.28, seed: 9504},
		// возрождение: фиолетовые искры, как у эндер-жемчуга
		{t: WAKE, pos: chestAt(kis.a, WAKE).add(v3(0, 0.2, 0)), dir: v3(0, 1, 0), kind: 'portal', power: 0.3, seed: 9505},
	]);
	st.sound(19.75, 'dig/snow3', 0.35);
	st.sound(21.3, 'dig/snow1', 0.5);
	st.sound(GRIP, 'dig/snow4', 0.6);
	st.sound(GRIP + 0.05, 'step/cloth2', 0.6);
	st.sound(23.15, 'dig/snow2', 0.45);
	st.sound(WAKE, 'portal/trigger', 0.12, 1.6);

	// ================= Bloodu =================
	const B0 = v3(1.6, 0, -8.9);
	const bl = st.add({...who('bloodu'), left: 'bow'}, B0.clone(), NORTH, PANT);
	bl.a.swaps = [{t: -100, right: null}];
	bl.a.blood = [{t: 0, level: 0.6}];
	// по ступеням к ПК
	walkPath(
		bl,
		0,
		[
			[1.2, v3(1.0, 0, -10.4)],
			[1.9, v3(1.0, 1, -11.5)],
			[2.5, v3(1.0, 1, -12.5)],
			[3.2, v3(0.9, 2, -13.5)],
			[3.6, v3(0.8, 2, -14.0)],
			[4.5, v3(0.5, 3, -15.4)],
			[5.2, v3(0.25, 3, -16.3)],
		],
		{face: NORTH, arms: PANT},
	);
	for (let t = 0.2, i = 0; t < 5.2; t += 0.32, i++) st.sound(t, t < 1.2 ? `step/snow${(i % 4) + 1}` : `step/stone${(i % 6) + 1}`, 0.4);
	// смотрит на экран
	bl.key(5.9, {...PANT, hp: -0.32, lean: 0.08}, 'io').hold(6.3);
	// выбивает ПК — как блок: удар за ударом
	SWINGS.forEach((s, i) => {
		bl.key(s - 0.13, MINE_UP, 'out').key(s, MINE_HIT, 'in');
		st.sound(s, `step/stone${(i % 6) + 1}`, 0.75, 0.8);
	});
	const crack = v3(0.12, 4.35, -17.1);
	st.burst(() =>
		SWINGS.map((s, i) => ({t: s, pos: crack.clone().add(v3((i % 3) * 0.1 - 0.1, (i % 2) * 0.12, 0)), dir: v3(0, 0.4, 1).normalize(), kind: 'armor' as const, power: 0.3 + i * 0.05, seed: 9510 + i})),
	);
	bl.key(BRK + 0.1, {...PANT, hp: -0.1, lean: 0.12}, 'io');
	st.burst(() => [
		{t: BRK, pos: v3(0, 4.3, -18.3), dir: v3(0, 0.5, 1).normalize(), kind: 'clash', power: 1.5, seed: 9520},
		{t: BRK, pos: v3(0, 3.4, -18.3), dir: v3(0, 1, 0), kind: 'smash', power: 0.9, seed: 9521},
	]);
	st.sound(BRK, 'random/glass2', 1);
	st.sound(BRK, 'random/break', 0.8);
	st.sound(BRK + 0.02, 'random/explode2', 0.35, 1.4);
	st.shake(BRK, 0.35);
	// шаг к предмету — тот прыгает в руку
	bl.key(9.0, {...PANT, hp: 0.25, lean: 0.12}, 'io');
	st.sound(GOT, 'random/pop', 0.8);
	bl.key(GOT + 0.15, CARRY, 'io');
	// поворачивается, бросает взгляд на ПК в руке
	turn(bl, 9.8, 10.4, SOUTH);
	bl.key(10.2, {...CARRY, hp: 0.4, hy: -0.25, aRf: 0.35, eR: 0.45}, 'io').key(10.8, CARRY, 'io');
	// вниз и прочь, в метель (в обход тел)
	walkPath(
		bl,
		10.9,
		[
			[11.6, v3(0.5, 3, -15.4)],
			[12.5, v3(0.8, 2, -14.0)],
			[12.9, v3(0.9, 2, -13.5)],
			[13.6, v3(1.0, 1, -12.5)],
			[14.2, v3(1.0, 1, -11.5)],
			[14.9, v3(1.0, 0, -10.4)],
			[17.6, v3(4.9, 0, -8.8)],
			[18.9, v3(5.0, 0, -6.8)],
			[22.8, v3(4.9, 0, -1.0)],
			[27.5, v3(4.6, 0, 6.0)],
		],
		{arms: CARRY},
	);
	for (let t = 11.1, i = 0; t < LEN; t += 0.32, i++) st.sound(t, t < 14.9 ? `step/stone${(i % 6) + 1}` : `step/snow${(i % 4) + 1}`, t < 19 ? 0.4 : Math.max(0.05, 0.4 - (t - 19) * 0.06));

	// ветер
	st.sound(0.1, 'ambient/nether/soulsand_valley/wind2', 0.45);
	st.sound(12, 'ambient/nether/soulsand_valley/wind1', 0.5);
	st.sound(19, 'ambient/nether/soulsand_valley/wind3', 0.55);

	const b = st.build(LEN);

	// ---- где ПК-предмет: выпал, лежит и покачивается, прыгает в руку, в руке
	const P0 = v3(0, 3.5, -18.2);
	const P1 = v3(0.15, 3.08, -17.5);
	const inHand = (t: number) => {
		const pl = placeAt(bl.a, t);
		const fist = weaponSeg(bl.a, t)[0];
		const n = v3(-Math.cos(pl.facing), 0, Math.sin(pl.facing));
		return {pos: fist.addScaledVector(n, 0.05).add(v3(0, 0.04 - ITEM_H, 0)), yaw: pl.facing - Math.PI / 2};
	};
	const bobAt = (t: number) => P1.clone().add(v3(0, 0.08 + 0.05 * Math.sin(2.6 * (t - LAND)), 0));
	const itemAt = (t: number): {pos: THREE.Vector3; yaw: number} | null => {
		if (t < BRK) return null;
		if (t < LAND) {
			const k = (t - BRK) / (LAND - BRK);
			return {
				pos: P0.clone()
					.lerp(P1, k)
					.add(v3(0, 0.55 * 4 * k * (1 - k), 0)),
				yaw: 3 * (t - BRK),
			};
		}
		if (t < PICK) return {pos: bobAt(t), yaw: 1.5 + 1.2 * (t - LAND)};
		const h = inHand(t);
		if (t < GOT) {
			const k = sstep(PICK, GOT, t);
			const y0 = 1.5 + 1.2 * (PICK - LAND);
			return {pos: bobAt(PICK).lerp(h.pos, k), yaw: y0 + (h.yaw - y0) * k};
		}
		return h;
	};
	const itemC = (t: number) => {
		const it = itemAt(t);
		return it ? it.pos.clone().add(v3(0, ITEM_H / 2, 0)) : v3(0, 4.4, -18.3);
	};

	const Fx: React.FC<FxProps> = ({t, assets, cam: camera}) => {
		const glow = useMemo(() => radialTexture('rgba(90,230,255,1)', 'rgba(40,160,255,0)', 128, 0.25), []);
		const it = itemAt(t);
		const c = itemC(t);
		const d = camera.position.distanceTo(c);
		return (
			<group>
				<SnowHeap cells={kCells} t={t} tex={assets.snowTex} heave={heave} gone={goneAt} />
				{bodyCells.map((cs, i) => (
					<SnowHeap key={i} cells={cs} t={t} tex={assets.snowTex} />
				))}
				{it ? (
					<group position={it.pos} rotation={[0, it.yaw, 0]} scale={ITEM_K}>
						<PcBody t={t} screen={assets.logo} appear={1} pulse={0.3 + 0.15 * Math.sin(t * 2.2)} flash={0} standH={0} />
					</group>
				) : null}
				<pointLight position={c} color="#43e4ff" intensity={it ? 5 : 0} distance={6} decay={1.6} />
				{it ? (
					<sprite position={c} scale={1.3}>
						<spriteMaterial map={glow} transparent opacity={0.5 * Math.exp(-d / 16)} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
					</sprite>
				) : null}
			</group>
		);
	};

	const hd = (p: Puppet) => (t: number) => headAt(p.a, t);
	const hBl = hd(bl);
	const eyeAt = (t: number) => new THREE.Vector3(0, 4, 4.2).applyMatrix4(matsAt(kis.a, t).head);
	const shots = cuts(b, LEN, [
		// с верхнего яруса: Bloodu поднимается по ступеням, позади — тела в снегу
		[0, fn((t) => cam(v3(-1.7, 4.5, -16.4), hBl(t), 40))],
		// сбоку: постамент, светится ПК
		[2.4, fixed(v3(6.4, 3.0, -11.0), v3(6.2, 3.1, -11.3), v3(0.6, 3.4, -14.8), v3(0.4, 3.8, -15.6), 42)],
		// из-за спины: перед ним ПК
		[4.2, fn((t) => cam(hBl(t).add(v3(1.25, 0.3, 2.0)), v3(-0.2, 4.4, -18.0), 42))],
		// лицо в голубом свете экрана — сверху, из-за ПК
		[
			5.6,
			fn((t) => {
				const h = hBl(t);
				return cam(v3(h.x - 0.25, 6.2, -17.35), h, 40);
			}),
		],
		// выбивает ПК
		[6.4, fixed(v3(-3.3, 4.7, -15.0), v3(-3.2, 4.7, -15.1), v3(0.0, 4.2, -17.0), v3(0.0, 4.1, -17.1), 42)],
		// предмет на камне — прыгает в руку
		[BRK + 0.6, fn((t) => cam(v3(-1.9, 3.5, -17.95), itemC(t).lerp(v3(0.15, 3.35, -17.5), 0.5), 40))],
		// оборачивается с ПК в руке; позади пустой постамент и логотип
		[9.9, fn((t) => cam(v3(1.1, 4.2, -13.9), hBl(t).lerp(itemC(t), 0.4), 38))],
		// общий план с поля: спускается
		[11.4, fixed(v3(7.0, 1.7, -3.6), v3(6.8, 1.75, -3.9), v3(0.9, 2.4, -13.0), v3(1.2, 1.9, -12.0), 42)],
		// проходит мимо тела Дедлонели
		[14.6, fn((t) => cam(v3(8.2, 1.3, -4.2), hBl(t), 40))],
		// от Кислоты: Bloodu уходит в метель — а снег над Кислотой вздрагивает, раз, другой
		[18.4, fixed(v3(-1.7, 1.7, -10.8), v3(-1.62, 1.66, -10.7), v3(3.0, 0.5, -3.9), v3(3.1, 0.5, -3.6), 40)],
		// рука сжимает кинжал
		[21.7, fixed(v3(1.45, 0.85, -9.55), v3(1.42, 0.82, -9.5), v3(0.95, 0.12, -8.5), v3(0.95, 0.14, -8.5), 36)],
		// глаза открываются
		[22.9, fn((t) => cam(v3(-0.75, 0.42, -6.75), eyeAt(t), 36))],
	]);
	const mood = (t: number) => {
		const k = sstep(14, LEN, t);
		return NIGHT2({snow: 1.6 + 0.6 * k, aurora: 0.1, fog: 8 + 10 * k, pcGone: t >= BRK ? 1 : 0});
	};
	return scene('p2-end', LEN, b, {shots, mood, fx: Fx, hide: hideSet(mem)});
})();
