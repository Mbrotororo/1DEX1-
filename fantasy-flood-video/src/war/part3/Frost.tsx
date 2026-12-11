import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {radialTexture} from '../../dance/textures';
import {idHash} from '../life';
import {KNEE_Y} from '../rig';
import {matsAt, poseAt, type Actor} from '../stage';
import {groundAt} from './Spawn3';

// Мороз на спавне (третья часть):
//  • пар изо рта — на каждом выдохе у живого бойца облачко, его относит вперёд
//    и вверх, оно растёт и тает;
//  • следы на снегу — где нога встала на снег, остаётся отпечаток (на камне и
//    золоте площади следов нет).

const fighters = (actors: Actor[]) => actors.filter((a) => a.soft);

// ------------------------------------------------------------------ пар изо рта
const PUFF_LIFE = 1.4;
const PER_PUFF = 6;
const breathEvery = (id: string) => 1.05 + ((idHash(id) >>> 7) % 40) / 100; // в бою дышат часто: выдох каждые 1.05…1.45 с
const breathPhase = (id: string) => ((idHash(id) >>> 13) % 1000) / 1000;

const rnd = (n: number) => {
	const x = Math.sin(n * 12.9898) * 43758.5453;
	return x - Math.floor(x);
};

// рот и направление лица в момент t
const mouth = (a: Actor, t: number) => {
	const m = matsAt(a, t).head;
	const p = new THREE.Vector3(0, 1.6, 4.4).applyMatrix4(m);
	const f = new THREE.Vector3(0, 1.6, 5.4).applyMatrix4(m).sub(p).normalize();
	return {p, f};
};

type Puff = {x: number; y: number; z: number; size: number; alpha: number};
export const puffsAt = (actors: Actor[], t: number): Puff[] => {
	const out: Puff[] = [];
	for (const a of actors) {
		const id = a.def.id;
		const every = breathEvery(id);
		const ph = breathPhase(id) * every;
		// последние выдохи, чьё облачко ещё видно
		const k1 = Math.floor((t - ph) / every);
		for (let k = k1; k >= 0 && t - (ph + k * every) < PUFF_LIFE; k--) {
			const te = ph + k * every;
			if (te < 0 || te > t) continue;
			if (a.deadAt !== undefined && te > a.deadAt) continue;
			if (a.sever?.some((s) => s.part === 'head' && s.t <= te)) continue;
			const age = t - te;
			const {p, f} = mouth(a, te);
			const fade = Math.min(1, age / 0.08) * Math.pow(1 - age / PUFF_LIFE, 1.25);
			for (let i = 0; i < PER_PUFF; i++) {
				const s = (idHash(id) % 997) + k * 31 + i * 7;
				const go = 0.42 * (1 - Math.exp(-2.6 * age)) * (0.75 + 0.5 * rnd(s));
				out.push({
					x: p.x + f.x * go + (rnd(s + 1) - 0.5) * 0.22 * age,
					y: p.y + f.y * go + 0.1 * age + (rnd(s + 2) - 0.3) * 0.12 * age,
					z: p.z + f.z * go + (rnd(s + 3) - 0.5) * 0.22 * age,
					size: 0.1 + 0.46 * Math.min(1, age / 0.9) * (0.7 + 0.6 * rnd(s + 4)),
					alpha: Math.min(1, 1.1 * fade * (0.65 + 0.35 * rnd(s + 5))),
				});
			}
		}
	}
	return out;
};

const Breath: React.FC<{actors: Actor[]; t: number}> = ({actors, t}) => {
	const tex = useMemo(() => radialTexture('rgba(236,242,252,1)', 'rgba(236,242,252,0)', 64, 0.45), []);
	const puffs = puffsAt(actors, t);
	return (
		<>
			{puffs.map((p, i) => (
				<sprite key={i} position={[p.x, p.y, p.z]} scale={[p.size, p.size, 1]} renderOrder={5}>
					<spriteMaterial map={tex} transparent opacity={p.alpha} depthWrite={false} />
				</sprite>
			))}
		</>
	);
};

// ------------------------------------------------------------------ следы
type Print = {t: number; x: number; z: number; yaw: number};
const cache = new WeakMap<Actor[], Print[]>();
const STEP = 0.05;

// подошва ноги: бедро до колена, голень согнута назад на k
const sole = (leg: THREE.Matrix4, k: number) => new THREE.Vector3(0, KNEE_Y - 6 * Math.cos(k), -6 * Math.sin(k)).applyMatrix4(leg);

const printsOf = (actors: Actor[], len: number): Print[] => {
	const hit = cache.get(actors);
	if (hit) return hit;
	const out: Print[] = [];
	for (const a of fighters(actors)) {
		const last: (THREE.Vector3 | null)[] = [null, null];
		let prev: THREE.Vector3[] | null = null;
		for (let t = 0; t <= len; t += STEP) {
			if (a.deadAt !== undefined && t > a.deadAt + 0.2) break;
			const m = matsAt(a, t);
			const p = poseAt(a, t);
			const feet = [sole(m.legR, p.kR), sole(m.legL, p.kL)];
			feet.forEach((s, i) => {
				if (s.y > 0.17 || !prev) return;
				// стоит, а не скользит и не в воздухе
				if (Math.hypot(s.x - prev[i].x, s.z - prev[i].z) > 0.04) return;
				const l = last[i];
				if (l && Math.hypot(s.x - l.x, s.z - l.z) < 0.2) return;
				const g = groundAt(Math.floor(s.x), Math.floor(s.z));
				last[i] = s.clone();
				if (g !== 'snow' && g !== 'packed') return;
				const leg = i === 0 ? m.legR : m.legL;
				const fwd = new THREE.Vector3(0, 0, 1).transformDirection(leg);
				out.push({t, x: s.x, z: s.z, yaw: Math.atan2(fwd.x, fwd.z)});
			});
			prev = feet;
		}
	}
	out.sort((x, y) => x.t - y.t);
	cache.set(actors, out);
	return out;
};

const PRINT_W = 0.24;
const PRINT_L = 0.3;

const Prints: React.FC<{actors: Actor[]; len: number; t: number}> = ({actors, len, t}) => {
	const prints = useMemo(() => printsOf(actors, len), [actors, len]);
	const ref = useRef<THREE.InstancedMesh>(null);
	const {geo, mat} = useMemo(() => {
		const g = new THREE.PlaneGeometry(PRINT_W, PRINT_L);
		g.rotateX(-Math.PI / 2);
		const m = new THREE.MeshBasicMaterial({color: '#7d93ad', transparent: true, opacity: 0.42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
		return {geo: g, mat: m};
	}, []);
	useLayoutEffect(() => {
		const mesh = ref.current;
		if (!mesh) return;
		const o = new THREE.Object3D();
		prints.forEach((p, i) => {
			o.position.set(p.x, 0.012, p.z);
			o.rotation.set(0, p.yaw, 0);
			o.updateMatrix();
			mesh.setMatrixAt(i, o.matrix);
		});
		mesh.instanceMatrix.needsUpdate = true;
	}, [prints]);
	let n = 0;
	while (n < prints.length && prints[n].t <= t) n++;
	if (!prints.length) return null;
	return <instancedMesh ref={ref} args={[geo, mat, prints.length]} count={n} frustumCulled={false} renderOrder={1} />;
};

export const Frost: React.FC<{actors: Actor[]; len: number; t: number}> = ({actors, len, t}) => {
	const live = useMemo(() => fighters(actors), [actors]);
	return (
		<>
			<Prints actors={actors} len={len} t={t} />
			<Breath actors={live} t={t} />
		</>
	);
};
