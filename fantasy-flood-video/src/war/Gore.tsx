import React from 'react';
import * as THREE from 'three';
import {Fighter, type FighterAssets, type FighterLook} from './Fighter';
import {matsAt, type Actor} from './stage';
import {looseMats, severedAt, type Sever, type SeverPart} from './sever';
import {trs} from './rig';

// Отрубленные части и срезы (третья часть). Отрубленная часть — второй
// «боец», у которого видна только она (со своим скином, бронёй и оружием в
// кисти). Срез — тёмно-красный квадрат с белой точкой кости, как пиксели.

// крошечный масштаб под снегом: нулевую матрицу three (0.187) при разборе
// превращает в масштаб 1 — часть стала бы огромной в центре мира
export const HIDDEN = new THREE.Matrix4().compose(new THREE.Vector3(0, -60, 0), new THREE.Quaternion(), new THREE.Vector3(1e-4, 1e-4, 1e-4));
const NO = HIDDEN;

// спрятать у тела то, что уже отрублено
export const withoutSevered = <M extends {head: THREE.Matrix4; armR: THREE.Matrix4; armL: THREE.Matrix4}>(a: Actor, t: number, mats: M): M => {
	const off = severedAt(a, t);
	if (!off.length) return mats;
	const out = {...mats};
	for (const s of off) out[s.part] = NO;
	return out;
};

const meat = new THREE.MeshLambertMaterial({color: '#6e0a0c'});
const flesh = new THREE.MeshLambertMaterial({color: '#a3161a'});
const bone = new THREE.MeshLambertMaterial({color: '#ece4d2'});
const box = new THREE.BoxGeometry(1, 1, 1);

// срез в осях части (пиксели скина): центр, размер, ось нормали
type Cut = {c: [number, number, number]; s: [number, number, number]};
const BODY_CUT: Record<SeverPart, Cut> = {head: {c: [0, 12.12, 0], s: [8.3, 0.3, 4.3]}, armR: {c: [-4.12, 9, 0], s: [0.3, 5.5, 4.3]}, armL: {c: [4.12, 9, 0], s: [0.3, 5.5, 4.3]}};
const PART_CUT = (part: SeverPart, slim: boolean): Cut => (part === 'head' ? {c: [0, -0.12, 0], s: [8.3, 0.3, 4.3]} : {c: [0, 2.12, 0], s: [(slim ? 3 : 4) + 0.3, 0.3, 4.3]});

const Slab: React.FC<{m: THREE.Matrix4; cut: Cut}> = ({m, cut}) => {
	const x = trs(m);
	const [cx, cy, cz] = cut.c;
	const [sx, sy, sz] = cut.s;
	// внутри: светлее мясо и кость посередине
	const thin = (v: number) => (v < 1 ? v + 0.02 : v * 0.62);
	return (
		<group position={x.position} quaternion={x.quaternion} scale={x.scale}>
			<mesh geometry={box} material={meat} position={[cx, cy, cz]} scale={[sx, sy, sz]} />
			<mesh geometry={box} material={flesh} position={[cx, cy, cz]} scale={[thin(sx), thin(sy), thin(sz)]} />
			<mesh geometry={box} material={bone} position={[cx, cy, cz]} scale={[sx < 1 ? sx + 0.04 : 1.3, sy < 1 ? sy + 0.04 : 1.3, sz < 1 ? sz + 0.04 : 1.3]} />
		</group>
	);
};

export const Gore: React.FC<{a: Actor; t: number; assets: FighterAssets; look: FighterLook}> = ({a, t, assets, look}) => {
	const off = severedAt(a, t);
	const body = off.length ? matsAt(a, t).body : null;
	return (
		<>
			{body && off.map((s, i) => <Slab key={`b${i}`} m={body} cut={BODY_CUT[s.part]} />)}
			{off.map((s, i) => (
				<Loose key={`l${i}`} a={a} s={s} t={t} assets={assets} look={look} />
			))}
		</>
	);
};

const Loose: React.FC<{a: Actor; s: Sever; t: number; assets: FighterAssets; look: FighterLook}> = ({a, s, t, assets, look}) => {
	const lm = looseMats(a, s, t);
	if (!lm) return null;
	const m = lm.mats[s.part];
	return (
		<>
			<Fighter def={a.def} assets={assets} mats={lm.mats} look={{...look, hurt: 0}} right={s.part === 'armR' ? (lm.item ?? null) : null} left={s.part === 'armL' ? (lm.item ?? null) : null} />
			<Slab m={m} cut={PART_CUT(s.part, Boolean(a.def.slim))} />
		</>
	);
};
