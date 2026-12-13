import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {V2Assets} from '../assets';
import {handPos, heroMats} from '../Hero';
import {Kit} from '../kit';
import {Item} from '../Studio';
import {BUYER_T0, CASE_OPEN, buyerPeriod} from './timing';
import {ART, Built, Guy, LightBeam, Spot, Sprite, Sun, cheerPose, cl, crowdSkin, lerp, noise, pop, pulse, rnd, skinOf, sm, stand, up, type ArtId, type V3} from './mini';

// Вставки, часть 1: кейс, скупщик, клоны, ютубер с толпой.
// Каждая сценка — декорация (собирается один раз), актёры и камера как функции времени t (секунды
// от начала вставки). len — сколько вставка длится: движение подстраивается под длину фразы.

export type MiniCam = {pos: V3; look: V3; fov: number; focus?: number; range?: number; bokeh?: number; roll?: number};
export type SceneProps = {t: number; len: number; assets: V2Assets};
export type MiniScene = {bg: string; fog?: [string, number, number]; cam: (t: number, len: number) => MiniCam; Scene: React.FC<SceneProps>; exposure?: number};

const mixV = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const dist = (a: V3, b: V3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
void ART;

// сундук-кейс: корпус и крышка отдельно (крышка откидывается на петлях у задней стенки)
export const chestGeo = () => {
	const body = new Kit();
	body.box('darkPlanks', [0, 0.25, 0], [0.9, 0.5, 0.6]);
	for (const x of [-0.3, 0.3]) body.box('gold', [x, 0.25, 0.305], [0.08, 0.5, 0.02]);
	for (const x of [-0.45, 0.45]) body.box('gold', [x, 0.25, 0], [0.03, 0.52, 0.62]);
	body.box('gold', [0, 0.4, 0.33], [0.14, 0.18, 0.05]);
	const lid = new Kit();
	lid.box('darkPlanks', [0, 0.11, 0.3], [0.92, 0.22, 0.62]);
	for (const x of [-0.3, 0.3]) lid.box('gold', [x, 0.11, 0.3], [0.08, 0.24, 0.64]);
	lid.box('gold', [0, 0.03, 0.62], [0.14, 0.08, 0.04]);
	return {body: body.build(), lid: lid.build()};
};

// ------------------------------------------------------------------ кейс
const LOOT: {art: ArtId | 'emerald'; size: number; glow?: string}[] = [
	{art: 'coin', size: 0.3, glow: '#ffb020'},
	{art: 'potion', size: 0.3, glow: '#b040ff'},
	{art: 'gem', size: 0.34, glow: '#30c0ff'},
	{art: 'coin', size: 0.3, glow: '#ffb020'},
	{art: 'star', size: 0.52, glow: '#ffd040'},
	{art: 'sword', size: 0.46, glow: '#30d0e0'},
	{art: 'emerald', size: 0.34},
	{art: 'heart', size: 0.3, glow: '#ff2040'},
	{art: 'coin', size: 0.3, glow: '#ffb020'},
];
const CaseScene: React.FC<SceneProps> = ({t, assets}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('cobble', [0, -0.25, 0], [22, 0.5, 22]);
		k.box('darkStone', [0, 0.1, 0], [2.8, 0.2, 2.4]);
		k.box('stone', [0, 0.3, 0], [1.9, 0.2, 1.5]);
		// фонари по углам площадки
		for (const sx of [-1, 1])
			for (const sz of [-1, 1]) {
				k.box('darkIron', [sx * 2.6, 1.0, sz * 2.0 - 0.6], [0.12, 2.0, 0.12]);
				k.box('glowWarm', [sx * 2.6, 2.1, sz * 2.0 - 0.6], [0.26, 0.26, 0.26]);
			}
		// дома вдали: тёмные силуэты с окнами
		for (let i = 0; i < 9; i++) {
			const x = -12 + i * 3 + rnd(i, 1);
			const h = 3 + 4 * rnd(i, 2);
			const z = -7 - 3 * rnd(i, 3);
			k.box('darkStone', [x, h / 2, z], [2.4, h, 2.4]);
			for (let w = 0; w < 4; w++)
				if (rnd(i * 7 + w, 4) > 0.35) k.box(w % 2 ? 'glowWarm' : 'glowPurple', [x - 0.6 + (w % 2) * 1.2, 1.2 + Math.floor(w / 2) * 1.4 + rnd(i, 5), z + 1.22], [0.4, 0.5, 0.04]);
		}
		return k.build();
	}, []);
	const chest = useMemo(chestGeo, []);
	const open = up((t - CASE_OPEN) / 0.22);
	const rattle = sm((t - 0.3) / 0.5) * (1 - open);
	// ведущий: наклонился к кейсу, а когда тот открылся — отпрыгнул и вскинул руки
	const k = sm((t - CASE_OPEN) / 0.3);
	const hop = Math.sin(Math.PI * cl((t - CASE_OPEN) / 0.5));
	const pose = stand({
		lean: lerp(0.3, -0.1, k),
		hy: lerp(0.55, 0.35, k),
		hp: lerp(0.12, -0.2, k),
		aRf: lerp(1.0, 2.7, k) + 0.08 * Math.sin(t * 9) * k,
		aLf: lerp(0.9, 2.6, k) - 0.08 * Math.sin(t * 9) * k,
		aRo: 0.1 + 0.3 * k,
		aLo: 0.1 + 0.3 * k,
		eR: 0.5 - 0.3 * k,
		eL: 0.5 - 0.3 * k,
		y: 0.22 * hop,
		kR: 0.35 * (1 - k),
		kL: 0.35 * (1 - k),
	});
	return (
		<>
			<Sun from={[-6, 9, 5]} color="#8ea4ff" power={0.85} sky="#3c3c72" ground="#1a1422" amb={0.6} size={8} />
			<pointLight position={[2.6, 2.1, 1.4]} color="#ffc890" intensity={6} distance={7} decay={1.6} />
			<pointLight position={[-2.6, 2.1, 1.4]} color="#ffc890" intensity={6} distance={7} decay={1.6} />
			<pointLight position={[0, 1.3, 0.3]} color="#ffe2a8" intensity={11 * open} distance={7} decay={1.5} />
			<pointLight position={[-0.6, 2.2, 3.2]} color="#c8d0ff" intensity={9} distance={9} decay={1.6} />
			<Built geo={set} />
			<group position={[0, 0.4 + 0.03 * rattle * Math.abs(Math.sin(t * 31)), 0]} rotation={[0, 0, 0.045 * rattle * Math.sin(t * 43)]}>
				<Built geo={chest.body} />
				<Built geo={chest.lid} position={[0, 0.5, -0.3]} rotation={[-1.85 * open * (1 + 0.12 * Math.sin(Math.min(1, (t - CASE_OPEN) / 0.5) * Math.PI)), 0, 0]} />
				{open > 0.02 ? <mesh position={[0, 0.49, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glowPlane} geometry={PLANE} scale={[0.82, 0.52, 1]} /> : null}
			</group>
			{open > 0.02 ? <LightBeam from={[0, 0.9, 0]} to={[0, 5.2, 0]} radius={1.0} color="#ffc850" power={0.42 * open * (0.85 + 0.15 * Math.sin(t * 7))} /> : null}
			{LOOT.map((it, i) => {
				const u = up((t - CASE_OPEN - 0.04 - 0.045 * i) / 0.75);
				if (u <= 0) return null;
				const a = (i - 4) / 4;
				const target: V3 = [a * 1.95, 2.25 - 0.55 * a * a + (i === 4 ? 0.25 : 0), 0.12 * (i % 2 ? 1 : -1)];
				const p = mixV([0, 0.95, 0], target, u);
				p[1] += 0.35 * Math.sin(Math.PI * u) * (1 - u) + 0.06 * Math.sin(t * 2.3 + i * 1.7) * u;
				const size = it.size * pop(u * 1.15);
				const rot: V3 = [0, t * 1.7 + i * 0.9, 0.12 * Math.sin(t * 1.9 + i)];
				return it.art === 'emerald' ? (
					<Item key={i} kind="emerald" size={size} position={p} rotation={rot} />
				) : (
					<Sprite key={i} art={it.art} size={size} position={p} rotation={rot} glow={it.glow} power={0.7} />
				);
			})}
			<Guy skin={assets.skin} pos={[-1.45, 0, 0.75]} facing={1.05} pose={pose} mouth={0.15 + 0.75 * k} />
		</>
	);
};
const PLANE = new THREE.PlaneGeometry(1, 1);
const glowPlane = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd070').multiplyScalar(1.8), toneMapped: false});
const caseCam = (t: number): MiniCam => {
	const k = sm((t - 1.0) / 1.1);
	const pos = mixV([1.7, 1.15, 3.7], [1.0, 1.55, 4.9], k);
	pos[0] += 0.12 * t;
	const look = mixV([-0.45, 0.95, 0], [-0.1, 1.6, 0], k);
	return {pos, look, fov: 31, focus: dist(pos, [0, 1.2, 0]), range: 2.4, bokeh: 3};
};

// ------------------------------------------------------------------ скупщик
const TRADE = [
	{art: 'wheat' as ArtId, size: 0.34},
	{art: 'ingot' as ArtId, size: 0.36},
	{art: 'gem' as ArtId, size: 0.3},
];
const BuyerScene: React.FC<SceneProps> = ({t, len, assets}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('grass', [0, -0.25, 0], [44, 0.5, 44]);
		k.box('cobble', [0, 0.01, 1.6], [7, 0.04, 3.2]);
		// прилавок
		k.box('planks', [0, 0.5, 0], [2.6, 1.0, 0.7]);
		k.box('darkPlanks', [0, 1.03, 0], [2.8, 0.06, 0.9]);
		// стойки и полосатый навес
		for (const x of [-1.95, 1.95]) {
			k.box('log', [x, 1.5, -1.6], [0.16, 3.0, 0.16]);
			k.box('log', [x, 2.68, -0.6], [0.12, 0.12, 2.5], {rot: [0.21, 0, 0]});
		}
		k.box('awning', [0, 2.78, -0.6], [4.3, 0.08, 2.5], {rot: [0.21, 0, 0]});
		k.box('darkPlanks', [0, 1.5, -1.68], [4.0, 3.0, 0.1]);
		// товар за спиной продавца: полки, ящики, бочки, мешки
		k.box('darkPlanks', [0, 1.7, -1.5], [2.6, 0.06, 0.34]);
		k.box('darkPlanks', [0, 2.3, -1.5], [2.6, 0.06, 0.34]);
		for (let i = 0; i < 6; i++) k.box(['gold', 'iron', 'wheat', 'red', 'purple', 'iron'][i], [-1.05 + i * 0.42, 1.86 + (i % 2) * 0.6, -1.5], [0.26, 0.26, 0.26], {rot: [0, rnd(i, 2), 0]});
		k.box('planks', [-1.9, 0.4, -0.9], [0.8, 0.8, 0.8]);
		k.box('planks', [-1.85, 1.1, -0.95], [0.6, 0.6, 0.6], {rot: [0, 0.4, 0]});
		k.box('log', [2.0, 0.5, -0.8], [0.7, 1.0, 0.7]);
		k.box('wheat', [1.9, 0.3, 0.3], [0.6, 0.6, 0.5], {rot: [0, 0.3, 0.1]});
		k.box('glowWarm', [0, 2.35, 0.3], [0.2, 0.26, 0.2]);
		k.box('darkIron', [0, 2.6, 0.3], [0.03, 0.3, 0.03]);
		// деревья и забор вдали
		for (let i = 0; i < 7; i++) {
			const x = -13 + i * 4.2 + 2 * rnd(i, 3);
			const z = -7 - 5 * rnd(i, 4);
			const h = 2.6 + 1.6 * rnd(i, 5);
			k.box('log', [x, h / 2, z], [0.5, h, 0.5]);
			k.box('leaves', [x, h + 0.7, z], [2.6, 1.6, 2.6]);
			k.box('leaves', [x, h + 1.8, z], [1.5, 1.0, 1.5]);
		}
		for (let i = 0; i < 12; i++) k.box('log', [-9 + i * 1.6, 0.45, -4.4], [0.14, 0.9, 0.14]);
		k.box('planks', [0, 0.62, -4.4], [18, 0.1, 0.08]);
		return k.build();
	}, []);
	const period = buyerPeriod(len);
	const trader = skinOf('trader', {top: '#6a4a2c', hood: true, dress: true, skin: '#d8a078', eyes: '#1c1c1c'}, 11);
	// где сейчас сделка: r — номер, x — время внутри неё
	const r = Math.max(0, Math.min(2, Math.floor((t - BUYER_T0) / period)));
	const x = t - BUYER_T0 - r * period;
	const give = pulse((x - 0.42) / 0.22);
	const take = pulse((x - 0.95) / 0.2);
	const pay = pulse((x - 1.2) / 0.2);
	const done = sm((t - (len - 0.75)) / 0.3);
	const heroPose = stand({
		aRf: 0.25 + 0.95 * give,
		eR: 0.5 - 0.3 * give,
		lean: 0.05 + 0.12 * give,
		hp: 0.22 - 0.3 * done,
		aLf: 2.5 * done,
		aLo: 0.25 * done,
		eL: 0.3 + 0.3 * done,
		y: 0.12 * done * Math.abs(Math.sin(t * 9)),
	});
	const heroPos: V3 = [0.05, 0, 1.22];
	const hm = heroMats(new THREE.Vector3(...heroPos), Math.PI, heroPose, true);
	const hand = handPos(hm, 'R');
	const traderPose = stand({aRf: 0.3 + 0.9 * take, eR: 0.6 - 0.3 * take, aLf: 0.3 + 1.0 * pay, eL: 0.5, lean: 0.06 + 0.1 * take, hp: 0.2 + 0.12 * Math.sin(t * 2.2), hy: 0.1 * Math.sin(t * 0.9)});
	const items: React.ReactNode[] = [];
	for (let i = 0; i <= r; i++) {
		const xi = t - BUYER_T0 - i * period;
		const lane = (i - 1) * 0.5;
		const onDesk: V3 = [lane, 1.2, 0.28];
		const atTrader: V3 = [lane * 0.6, 1.2, -0.26];
		const put = sm((xi - 0.3) / 0.16);
		const slide = sm((xi - 0.55) / 0.35);
		const gone = sm((xi - 0.98) / 0.16);
		if (xi > 0.05 && gone < 1) {
			const p = mixV(mixV([hand.x, hand.y + 0.12, hand.z - 0.05], onDesk, put), atTrader, slide);
			items.push(<Sprite key={`g${i}`} art={TRADE[i].art} size={TRADE[i].size * (1 - gone)} position={p} rotation={[0, 0.5 + slide, 0]} />);
		}
		// монеты летят обратно и ложатся стопкой
		for (let j = 0; j < 3; j++) {
			const u = cl((xi - 1.12 - 0.07 * j) / 0.42);
			if (u <= 0) continue;
			const to: V3 = [0.62 - 0.3 * i, 1.085 + 0.045 * j, 0.3];
			const p = mixV([lane * 0.4, 1.5, -0.45], to, u);
			p[1] += 0.55 * Math.sin(Math.PI * u);
			const flat = sm((u - 0.7) / 0.3);
			items.push(<Sprite key={`c${i}${j}`} art="coin" size={0.2} position={p} rotation={[(Math.PI / 2) * flat + (1 - flat) * u * 9, (1 - flat) * u * 7, 0]} glow="#ffb020" power={0.35} />);
		}
	}
	return (
		<>
			<Sun from={[6, 10, 7]} power={2.7} amb={1.0} size={9} />
			<pointLight position={[0, 2.2, 0.2]} color="#ffc890" intensity={5} distance={5} decay={1.6} />
			<Built geo={set} />
			<Guy skin={trader} pos={[0, 0, -0.78]} facing={0} pose={traderPose} />
			<Guy skin={assets.skin} pos={heroPos} facing={Math.PI} pose={heroPose} mouth={0.1 + 0.7 * done} />
			{items}
		</>
	);
};
const buyerCam = (t: number, len: number): MiniCam => {
	const k = t / len;
	const pos: V3 = [3.5 - 0.5 * k, 2.0 - 0.1 * k, 3.6 - 0.5 * k];
	return {pos, look: [0.1, 1.2, 0.0], fov: 30, focus: dist(pos, [0, 1.2, 0.1]), range: 2.6, bokeh: 3};
};

// ------------------------------------------------------------------ клоны
const COLS = 23;
const ROWS = 9;
const STEP = 0.66;
const TINTS = ['#ffffff', '#ffb8b8', '#b8ffc8', '#c0d0ff', '#fff0a8', '#f0b8ff', '#ffd0a0', '#a8f0f0'];
const ClonesScene: React.FC<SceneProps> = ({t, len, assets}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('black', [0, 0, -0.08], [20, 9, 0.1]);
		k.box('glowPurple', [0, 3.6, 0.02], [18, 0.05, 0.04]);
		k.box('glowPurple', [0, -3.6, 0.02], [18, 0.05, 0.04]);
		// рамка настоящего листа
		for (const s of [-1, 1]) {
			k.box('gold', [s * 0.31, 0, 0.02], [0.04, 0.66, 0.04]);
			k.box('gold', [0, s * 0.31, 0.02], [0.66, 0.04, 0.04]);
		}
		return k.build();
	}, []);
	const mesh = useMemo(() => {
		const m = new THREE.InstancedMesh(PLANE, new THREE.MeshStandardMaterial({map: assets.sheets[1], roughness: 0.75}), COLS * ROWS);
		m.frustumCulled = false;
		const c = new THREE.Color();
		for (let i = 0; i < COLS * ROWS; i++) m.setColorAt(i, c.set(i === Math.floor((COLS * ROWS) / 2) ? '#ffffff' : TINTS[1 + (Math.floor(rnd(i, 3) * 97) % (TINTS.length - 1))]));
		m.instanceColor!.needsUpdate = true;
		return m;
	}, [assets]);
	const d = useMemo(() => new THREE.Object3D(), []);
	const wave = (len - 1.2) / 12; // чтобы последние клоны появились до конца вставки
	for (let i = 0; i < COLS * ROWS; i++) {
		const cx = (i % COLS) - (COLS - 1) / 2;
		const cy = Math.floor(i / COLS) - (ROWS - 1) / 2;
		const orig = cx === 0 && cy === 0;
		const far = Math.hypot(cx, cy * 1.15);
		const k = orig ? 1 : pop((t - 0.45 - far * wave - 0.18 * rnd(i, 1)) / 0.24);
		const glitch = !orig && rnd(i, 5) > 0.72 ? 0.02 * Math.sin(t * 47 + i) * sm((t - len * 0.6) / 0.5) : 0;
		d.position.set(cx * STEP + (orig ? 0 : 0.05 * (rnd(i, 6) - 0.5)) + glitch, cy * STEP + (orig ? 0 : 0.05 * (rnd(i, 7) - 0.5)), orig ? 0.012 : 0.004);
		d.rotation.set(0, 0, orig ? 0 : 0.3 * (rnd(i, 2) - 0.5));
		d.scale.setScalar(Math.max(0.0001, orig ? 0.56 : 0.5 * k));
		d.updateMatrix();
		mesh.setMatrixAt(i, d.matrix);
	}
	mesh.instanceMatrix.needsUpdate = true;
	return (
		<>
			<hemisphereLight args={['#6a6a8a', '#1a1420', 0.9]} />
			<Spot from={[0, 3, 9]} to={[0, 0, 0]} angle={0.9} soft={0.8} power={260} reach={30} />
			<pointLight position={[0, 0, 1.2]} color="#ffc850" intensity={3 + 1.5 * Math.sin(t * 5)} distance={3} decay={1.6} />
			<Built geo={set} />
			<primitive object={mesh} />
		</>
	);
};
const clonesCam = (t: number, len: number): MiniCam => {
	const k = sm(cl((t - 0.3) / (len - 0.8)));
	const z = lerp(1.35, 8.6, k * k * (3 - 2 * k) * 0.6 + k * 0.4);
	return {pos: [0.25 * Math.sin(t * 0.7), 0.1 * Math.sin(t * 0.9), z], look: [0, 0, 0], fov: 34, focus: z, range: 6, bokeh: 1.5, roll: 0.03 * Math.sin(t * 0.8)};
};

// ------------------------------------------------------------------ ютубер и толпа
const FANS = (() => {
	const out: {x: number; z: number; i: number}[] = [];
	let i = 0;
	for (let row = 0; row < 5; row++) for (let c = -5; c <= 5; c++) out.push({x: c * 0.92 + (row % 2) * 0.45 + 0.25 * (rnd(i, 1) - 0.5), z: 0.9 + row * 1.05 + 0.3 * (rnd(i, 2) - 0.5), i: i++});
	return out;
})();
const YoutuberScene: React.FC<SceneProps> = ({t}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('darkStone', [0, -0.25, 2], [40, 0.5, 40]);
		// сцена, экран, фермы с прожекторами
		k.box('darkPlanks', [0, 0.5, -2.2], [8.4, 1.0, 3.4]);
		k.box('glowPurple', [0, 0.92, -0.48], [8.4, 0.06, 0.04]);
		k.box('glass', [0, 3.5, -4.05], [6.6, 3.8, 0.2]);
		k.box('glowPurple', [0, 5.45, -3.95], [6.8, 0.08, 0.06]);
		k.box('glowCyan', [0, 1.55, -3.95], [6.8, 0.08, 0.06]);
		for (const s of [-1, 1]) {
			k.box('darkIron', [s * 4.0, 3.1, -3.4], [0.22, 6.2, 0.22]);
			k.box('glowWhite', [s * 3.8, 5.9, -3.2], [0.3, 0.3, 0.3]);
			k.box('glowWhite', [s * 2.0, 6.0, -3.2], [0.3, 0.3, 0.3]);
			// колонки
			k.box('black', [s * 3.3, 1.7, -1.2], [0.9, 1.4, 0.8]);
		}
		k.box('darkIron', [0, 6.15, -3.4], [8.2, 0.2, 0.22]);
		return k.build();
	}, []);
	const star = skinOf('youtuber', {top: '#22242e', bottom: '#1a1a22', hair: '#2a1c12', band: '#ff3040', stripe: '#ffffff'}, 5);
	const bounce = Math.abs(Math.sin(t * 5.4));
	const starPose = stand({
		y: 0.1 * bounce,
		aRf: 2.75 + 0.15 * Math.sin(t * 5.4),
		aLf: 2.75 - 0.15 * Math.sin(t * 5.4),
		aRo: 0.55,
		aLo: 0.55,
		eR: 0.2,
		eL: 0.2,
		hp: -0.12,
		kR: 0.2 * (1 - bounce),
		kL: 0.2 * (1 - bounce),
	});
	const beams: {from: V3; to: V3; color: string}[] = [
		{from: [-3.8, 5.9, -3.2], to: [-2 + 3 * Math.sin(t * 1.3), 0, 2.5 + 2 * Math.cos(t * 0.9)], color: '#9a60ff'},
		{from: [3.8, 5.9, -3.2], to: [2 + 3 * Math.sin(t * 1.1 + 2), 0, 2.5 + 2 * Math.cos(t * 1.2 + 1)], color: '#40d8ff'},
		{from: [-2.0, 6.0, -3.2], to: [0, 1.6, -1.7], color: '#fff1dc'},
		{from: [2.0, 6.0, -3.2], to: [0, 1.6, -1.7], color: '#fff1dc'},
	];
	return (
		<>
			<Sun from={[2, 9, 8]} color="#9aa4ff" power={1.5} sky="#34346a" ground="#16121e" amb={0.7} size={9} />
			<Spot from={[0, 6.2, 2.5]} to={[0, 1.8, -1.7]} angle={0.42} power={55} reach={20} />
			<pointLight position={[0, 3.4, -3.3]} color="#ff3040" intensity={30} distance={9} decay={1.6} />
			<pointLight position={[-4, 2.5, 1.5]} color="#9a60ff" intensity={26} distance={10} decay={1.6} />
			<pointLight position={[4, 2.5, 1.5]} color="#40d8ff" intensity={26} distance={10} decay={1.6} />
			<Built geo={set} />
			<Sprite art="play" size={3.4} position={[0, 3.5, -3.9]} glow="#ff2030" power={0.3 + 0.08 * Math.sin(t * 5.4)} thick={0.6} shadow={false} />
			{beams.map((b, i) => (
				<LightBeam key={i} from={b.from} to={b.to} radius={i < 2 ? 1.3 : 0.8} color={b.color} power={i < 2 ? 0.5 : 0.13} />
			))}
			<Guy skin={star} pos={[0, 1.0, -1.7]} facing={0} pose={starPose} />
			{FANS.map((f) => (
				<Guy key={f.i} skin={crowdSkin(f.i % 9)} pos={[f.x, 0, f.z]} facing={Math.PI + 0.2 * (rnd(f.i, 8) - 0.5) - f.x * 0.05} pose={cheerPose(t + 0.3 * noise(t, f.i), f.i)} />
			))}
		</>
	);
};
const youtuberCam = (t: number, len: number): MiniCam => {
	const k = t / len;
	const pos: V3 = [1.6 - 1.6 * k, 5.9 - 0.4 * k, 10.6 - 1.2 * k];
	return {pos, look: [0, 1.5, -0.6], fov: 32, focus: dist(pos, [0, 2, -1.7]), range: 6, bokeh: 2.5};
};

export const SCENES_A: Record<string, MiniScene> = {
	case: {bg: '#161331', fog: ['#161331', 9, 30], cam: caseCam, Scene: CaseScene},
	buyer: {bg: '#93c8ff', fog: ['#a9d5ff', 16, 46], cam: buyerCam, Scene: BuyerScene},
	clones: {bg: '#06060a', cam: clonesCam, Scene: ClonesScene},
	youtuber: {bg: '#07060f', fog: ['#0b0818', 12, 34], cam: youtuberCam, Scene: YoutuberScene},
};
