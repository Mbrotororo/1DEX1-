import React, {useMemo} from 'react';
import * as THREE from 'three';
import {handPos, heroMats} from '../Hero';
import {Kit} from '../kit';
import {Boxes, Built, Guy, LightBeam, Spot, Sprite, Sun, cheerPose, cl, crowdSkin, lerp, pop, pulse, rnd, skinOf, sm, stand, up, type BoxInst, type V3} from './mini';
import {THEORY_SERVER} from '../script';
import type {V2Assets} from '../assets';
import {chestGeo, type MiniCam, type MiniScene, type SceneProps} from './scenesA';
import {GAVEL_HIT, GAVEL_PERIOD, GAVEL_T0, KISS_T, SWINGS, WAVE_T0, WAVE_V, WAVE_X0, WIPE_HERO_X, cheaterBeats, waveAt} from './timing';

// Вставки, часть 2: риллики и аукцион, свадьба, вайп, читер и спящий античит.

const mixV = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const dist = (a: V3, b: V3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const PLANE = new THREE.PlaneGeometry(1, 1);
const BOX = new THREE.BoxGeometry(1, 1, 1);
const BALL = new THREE.SphereGeometry(1, 20, 14);
const glowPlane = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd070').multiplyScalar(3), toneMapped: false});
const add = (hex: string, k: number) =>
	new THREE.MeshBasicMaterial({color: new THREE.Color(hex).multiplyScalar(k), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false});

// ------------------------------------------------------------------ риллики и аукцион
const RAIN = 30;
const BIDDERS = [
	{x: -2.45, z: 2.2},
	{x: -1.5, z: 2.75},
	{x: 1.5, z: 2.65},
	{x: 2.45, z: 2.1},
];
const RillikiScene: React.FC<SceneProps> = ({t}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('darkStone', [0, -0.25, 0], [26, 0.5, 26]);
		k.box('red', [0, 0.012, 2.2], [2.2, 0.03, 8]);
		// помост и трибуна
		k.box('darkPlanks', [0, 0.2, -2.7], [6.6, 0.4, 2.6]);
		k.box('gold', [0, 0.41, -1.42], [6.6, 0.03, 0.05]);
		k.box('planks', [0, 0.78, -2.05], [1.0, 0.76, 0.55]);
		k.box('gold', [0, 1.18, -2.05], [1.12, 0.05, 0.66]);
		k.box('darkPlanks', [0.12, 1.225, -1.95], [0.3, 0.04, 0.3]);
		// задняя стена: колонны, полотнища, золотой щит
		k.box('darkStone', [0, 3.5, -4.3], [18, 7, 0.4]);
		for (const x of [-5.6, -2.8, 2.8, 5.6]) {
			k.box('stone', [x, 3, -4.0], [0.6, 6, 0.3]);
			k.box('gold', [x, 5.9, -3.95], [0.8, 0.2, 0.4]);
			k.box('gold', [x, 0.2, -3.95], [0.8, 0.4, 0.4]);
		}
		for (const x of [-4.2, 4.2]) k.box('purple', [x, 3.6, -4.05], [1.4, 3.6, 0.06]);
		k.box('gold', [0, 4.3, -4.05], [1.7, 1.7, 0.08], {rot: [0, 0, Math.PI / 4]});
		k.box('darkStone', [0, 4.3, -4.0], [1.0, 1.0, 0.08], {rot: [0, 0, Math.PI / 4]});
		for (const x of [-2.8, 2.8]) k.box('glowWarm', [x, 4.7, -3.7], [0.3, 0.4, 0.3]);
		// постамент под сундук
		k.box('stone', [0, 0.15, 0.3], [1.7, 0.3, 1.4]);
		// штабели слитков по бокам
		for (const [px, pz, ry] of [
			[-1.9, -0.3, 0.3],
			[1.9, -0.2, -0.4],
			[-2.9, 0.6, 1.1],
			[2.8, 0.7, 0.8],
		] as V3[]) {
			k.push([px, 0, pz], [0, ry, 0]);
			for (let lv = 0; lv < 3; lv++) for (let j = 0; j < 3 - lv; j++) k.box('gold', [(j - (2 - lv) / 2) * 0.42, 0.075 + 0.15 * lv, 0], [0.38, 0.14, 0.24]);
			k.pop();
		}
		return k.build();
	}, []);
	const chest = useMemo(chestGeo, []);
	const gavel = useMemo(() => {
		const k = new Kit();
		k.box('planks', [0, 0.16, 0], [0.05, 0.36, 0.05]);
		k.box('darkPlanks', [0, 0.36, 0], [0.24, 0.13, 0.13]);
		for (const x of [-0.1, 0.1]) k.box('gold', [x, 0.36, 0], [0.03, 0.15, 0.15]);
		return k.build();
	}, []);
	const boss = skinOf('auctioneer', {top: '#2a2a36', bottom: '#22222a', tie: '#c02030', hair: '#d8d0c0', eyes: '#1c1c1c'}, 21);
	// молоток: замах и удар раз в 0.9 с
	const b = t < GAVEL_T0 ? 0 : (t - GAVEL_T0) / GAVEL_PERIOD - Math.floor((t - GAVEL_T0) / GAVEL_PERIOD);
	const arm = t < GAVEL_T0 ? 0.95 : b < GAVEL_HIT - 0.1 ? lerp(0.95, 2.15, sm(b / (GAVEL_HIT - 0.1))) : lerp(2.15, 0.95, up((b - GAVEL_HIT + 0.1) / 0.1));
	const bossPose = stand({aRf: arm, eR: 0.08, aRo: 0.02, aLf: 0.55, eL: 0.7, lean: 0.06, hp: 0.12, hy: 0.25 * Math.sin(t * 1.3)});
	const bossPos: V3 = [0.12, 0.4, -2.72];
	const hand = handPos(heroMats(new THREE.Vector3(...bossPos), 0, bossPose, false), 'R');
	const coins: React.ReactNode[] = [];
	for (let i = 0; i < RAIN; i++) {
		const ph = t / 1.15 + rnd(i, 1);
		const u = ph - Math.floor(ph);
		if (u > 0.965) continue;
		coins.push(
			<Sprite
				key={i}
				art="coin"
				size={0.2}
				position={[0.55 * (rnd(i, 2) - 0.5) * (1 - 0.4 * u), lerp(4.8, 0.84, u * u), 0.3 + 0.34 * (rnd(i, 3) - 0.5)]}
				rotation={[u * 9 + i, u * 7 + i * 2, 0]}
				glow="#ffb020"
				power={0.5}
				shadow={false}
			/>,
		);
	}
	return (
		<>
			<hemisphereLight args={['#8a80a8', '#241a24', 1.1]} />
			<Sun from={[4, 9, 6]} color="#ffd9b0" power={0.9} sky="#3a3048" ground="#120e12" amb={0.2} size={8} />
			<Spot from={[0, 6.5, 1.5]} to={[0, 0.6, 0.3]} color="#ffe8c0" angle={0.3} power={70} reach={16} />
			<Spot from={[0.5, 6, 0.5]} to={[0.1, 1.6, -2.7]} angle={0.26} power={110} reach={16} />
			<pointLight position={[0, 1.2, 0.5]} color="#ffc850" intensity={5} distance={5} decay={1.5} />
			<pointLight position={[-2.8, 4.4, -3.2]} color="#ffc890" intensity={9} distance={8} decay={1.6} />
			<pointLight position={[2.8, 4.4, -3.2]} color="#ffc890" intensity={9} distance={8} decay={1.6} />
			<Built geo={set} />
			<group position={[0, 0.3, 0.3]}>
				<Built geo={chest.body} />
				<Built geo={chest.lid} position={[0, 0.5, -0.3]} rotation={[-1.9, 0, 0]} />
				<mesh position={[0, 0.49, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glowPlane} geometry={PLANE} scale={[0.82, 0.52, 1]} />
			</group>
			<LightBeam from={[0, 6.5, 0.3]} to={[0, 0.5, 0.3]} radius={1.3} color="#ffc850" power={0.32} />
			{coins}
			<Guy skin={boss} pos={bossPos} facing={0} pose={bossPose} />
			<Built geo={gavel} position={[hand.x, hand.y, hand.z]} rotation={[Math.PI - arm, 0, 0]} />
			{BIDDERS.map((p, i) => {
				const r = sm((Math.sin(t * 2.5 + i * 1.9) - 0.05) / 0.5);
				const pose = stand({aRf: 0.2 + 2.6 * r, aRo: 0.12, eR: 0.35 - 0.2 * r, hp: -0.1, hy: -p.x * 0.12, y: 0.06 * r * Math.abs(Math.sin(t * 8 + i))});
				const pos: V3 = [p.x, 0, p.z];
				const h = handPos(heroMats(new THREE.Vector3(...pos), Math.PI, pose, false), 'R');
				return (
					<React.Fragment key={i}>
						<Guy skin={crowdSkin(10 + i)} pos={pos} facing={Math.PI} pose={pose} />
						{r > 0.4 ? <Sprite art="coin" size={0.2 * sm((r - 0.4) / 0.3)} position={[h.x, h.y + 0.14, h.z]} rotation={[0, t * 3 + i, 0]} glow="#ffb020" power={0.5} /> : null}
					</React.Fragment>
				);
			})}
		</>
	);
};
const rillikiCam = (t: number, len: number): MiniCam => {
	const k = sm((t - 0.8) / (len - 1.5));
	const pos = mixV([0.6, 1.75, 2.8], [0.5, 2.3, 6.8], k);
	const look = mixV([0, 0.95, 0.3], [0, 1.35, -1.0], k);
	return {pos, look, fov: 32, focus: dist(pos, mixV([0, 0.8, 0.3], [0, 1.5, -1.5], k)), range: lerp(1.2, 4, k), bokeh: 3};
};

// ------------------------------------------------------------------ свадьба
const GUESTS = (() => {
	const out: {x: number; z: number; i: number}[] = [];
	let i = 0;
	for (const side of [-1, 1]) for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) out.push({x: side * (1.75 + c * 0.82 + 0.2 * rnd(i, 1)), z: 0.7 + r * 1.0 + 0.3 * rnd(i, 2), i: i++});
	return out;
})();
const PETALS = 90;
const WeddingScene: React.FC<SceneProps> = ({t}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('grass', [0, -0.25, 0], [60, 0.5, 60]);
		k.box('red', [0, 0.012, 3.2], [1.5, 0.03, 9]);
		k.box('white', [0, 0.06, -0.2], [3.6, 0.12, 2.2]);
		// арка: белые столбы, зелень и цветы
		for (const x of [-1.6, 1.6]) {
			k.box('white', [x, 1.5, -0.6], [0.44, 2.9, 0.44]);
			k.box('leaves', [x, 2.75, -0.6], [0.62, 0.6, 0.62]);
		}
		k.box('leaves', [0, 3.15, -0.6], [3.9, 0.56, 0.7]);
		k.box('leaves', [0, 3.6, -0.6], [2.2, 0.4, 0.6]);
		const fl = ['pink', 'white', 'red', 'pink'];
		for (let i = 0; i < 22; i++) {
			const onTop = i < 14;
			const x = onTop ? -1.8 + (3.6 * i) / 13 : (i % 2 ? 1.6 : -1.6) + 0.2 * (rnd(i, 1) - 0.5);
			const y = onTop ? 3.1 + 0.5 * rnd(i, 2) : 0.7 + 1.9 * rnd(i, 3);
			k.box(fl[i % 4], [x, y, -0.24 - (onTop ? 0 : 0.14) + 0.06 * rnd(i, 4)], [0.2, 0.2, 0.12], {rot: [0, 0, rnd(i, 5)]});
		}
		// клумбы вдоль дорожки
		for (let j = 0; j < 4; j++)
			for (const s of [-1, 1]) {
				k.box('leaves', [s * 1.05, 0.2, 1.0 + j * 1.5], [0.42, 0.4, 0.42]);
				k.box(j % 2 ? 'pink' : 'white', [s * 1.05, 0.46, 1.0 + j * 1.5], [0.3, 0.16, 0.3]);
			}
		// часовня вдали
		k.box('white', [0, 2.2, -11], [6.5, 4.4, 5]);
		k.box('red', [-1.75, 5.1, -11], [4.4, 0.3, 5.4], {rot: [0, 0, 0.62]});
		k.box('red', [1.75, 5.1, -11], [4.4, 0.3, 5.4], {rot: [0, 0, -0.62]});
		k.box('white', [0, 5.6, -9.2], [1.8, 4.6, 1.8]);
		k.box('red', [0, 8.2, -9.2], [2.2, 0.7, 2.2]);
		k.box('gold', [0, 8.9, -9.2], [0.4, 0.8, 0.4]);
		k.box('darkPlanks', [0, 1.1, -8.48], [1.3, 2.2, 0.08]);
		// деревья и забор
		for (let i = 0; i < 8; i++) {
			const x = (i < 4 ? -1 : 1) * (5.5 + 2.6 * (i % 4) + rnd(i, 3));
			const z = -3 - 6 * rnd(i, 4);
			const h = 2.6 + 1.6 * rnd(i, 5);
			k.box('log', [x, h / 2, z], [0.5, h, 0.5]);
			k.box('leaves', [x, h + 0.7, z], [2.6, 1.6, 2.6]);
			k.box('leaves', [x, h + 1.8, z], [1.5, 1.0, 1.5]);
		}
		return k.build();
	}, []);
	const groom = skinOf('groom', {top: '#1c1c26', bottom: '#1a1a22', tie: '#f0f0f4', hair: '#2a1c12', eyes: '#1c2a4a'}, 31);
	const bride = skinOf('bride', {top: '#f6f6fa', dress: true, veil: true, hair: '#c89a3c', skin: '#f4d4b4', eyes: '#2a5a3a', sleeves: 4}, 32);
	const kiss = sm((t - 1.5) / 0.5);
	const sway = 0.03 * Math.sin(t * 2.2);
	const couple = (side: number) => stand({aRf: 0.85, aLf: 0.85, eR: 0.3, eL: 0.3, aRo: 0.02, aLo: 0.02, lean: 0.03 + 0.13 * kiss, hp: 0.04 + 0.1 * kiss, hr: side * (sway + 0.14 * kiss), y: 0.12});
	const petals: BoxInst[][] = [[], []];
	for (let i = 0; i < PETALS; i++) {
		const v = 0.8 + 0.7 * rnd(i, 1);
		const ph = t * v + 6 * rnd(i, 2);
		const y = 5.6 - (ph - 6 * Math.floor(ph / 6));
		if (y < 0.03) continue;
		petals[i % 2].push({p: [7 * (rnd(i, 3) - 0.5) + 0.3 * Math.sin(t * 1.3 + i), y, 5 * (rnd(i, 4) - 0.4) + 0.2 * Math.cos(t * 1.1 + i)], s: [0.09, 0.015, 0.07], r: [t * 2 + i, t * 1.4 + i * 2, i]});
	}
	const hearts: React.ReactNode[] = [];
	for (let i = 0; i < 9; i++) {
		const u = cl((t - 1.75 - 0.24 * i) / 1.7);
		if (u <= 0 || u >= 1) continue;
		const a = i * 2.4;
		hearts.push(
			<Sprite
				key={i}
				art="heart"
				size={0.26 * pop(u * 4) * (1 - sm((u - 0.7) / 0.3))}
				position={[0.9 * Math.sin(a) * (0.4 + u), 2.2 + 1.9 * u, 0.2 + 0.3 * Math.cos(a)]}
				rotation={[0, 0.5 * Math.sin(t * 2 + i), 0.2 * Math.sin(t * 3 + i)]}
				glow="#ff2040"
				power={0.7}
				shadow={false}
			/>,
		);
	}
	const big = pop((t - KISS_T) / 0.4);
	return (
		<>
			<Sun from={[1.5, 10, 9]} power={2.9} amb={1.05} size={9} />
			<Built geo={set} />
			<Guy skin={groom} pos={[-0.5, 0, 0]} facing={0.8} pose={couple(1)} />
			<Guy skin={bride} pos={[0.5, 0, 0]} facing={-0.8} pose={couple(-1)} />
			{big > 0 ? <Sprite art="heart" size={0.8 * big * (1 + 0.08 * Math.sin(t * 9))} position={[0, 2.75, 0.1]} glow="#ff2040" power={0.9} thick={2.4} shadow={false} /> : null}
			{hearts}
			{GUESTS.map((g) => (
				<Guy key={g.i} skin={crowdSkin(20 + g.i)} pos={[g.x, 0, g.z]} facing={Math.atan2(-g.x, -g.z)} pose={cheerPose(t * 0.8, 40 + g.i, 0.55)} />
			))}
			<Boxes material="pink" items={petals[0]} max={PETALS} shadow={false} />
			<Boxes material="white" items={petals[1]} max={PETALS} shadow={false} />
		</>
	);
};
const weddingCam = (t: number, len: number): MiniCam => {
	const k = sm(t / len);
	const pos = mixV([0.9, 1.2, 8.6], [0.3, 1.55, 6.2], k);
	return {pos, look: [0, 1.75, 0], fov: 36, focus: dist(pos, [0, 1.5, 0]), range: 3.4, bokeh: 2.6};
};

// ------------------------------------------------------------------ вайп
const B = 0.5;
type Blk = {p: V3; m: string; i: number};
const WIPE_MATS = ['cobble', 'planks', 'darkPlanks', 'log', 'leaves', 'wheat', 'goldBlock'];
const BASE: Blk[] = (() => {
	const out: Blk[] = [];
	let i = 0;
	const put = (m: string, x: number, y: number, z: number) => out.push({p: [x * B, (y + 0.5) * B, z * B], m, i: i++});
	// дом: стены, дверь, окна, крыша ступеньками
	for (let y = 0; y < 4; y++)
		for (let x = -7; x <= -2; x++)
			for (let z = -5; z <= -1; z++) {
				if (!(x === -7 || x === -2 || z === -5 || z === -1)) continue;
				if (z === -1 && x === -4 && y < 2) continue;
				if (z === -1 && (x === -6 || x === -3) && y === 2) continue;
				put(y === 0 ? 'cobble' : (x === -7 || x === -2) && (z === -5 || z === -1) ? 'log' : 'planks', x, y, z);
			}
	for (let lv = 0; lv < 3; lv++)
		for (let x = -8 + lv; x <= -1 - lv; x++) for (let z = -6 + lv; z <= -lv; z++) if (lv === 2 || x === -8 + lv || x === -1 - lv || z === -6 + lv || z === -lv) put('darkPlanks', x, 4 + lv, z);
	// башня
	for (let y = 0; y < 9; y++) for (let x = 5; x <= 6; x++) for (let z = -5; z <= -4; z++) put('cobble', x, y, z);
	for (const [x, z] of [
		[4, -6],
		[7, -6],
		[4, -3],
		[7, -3],
	])
		put('cobble', x, 9, z);
	for (let x = 4; x <= 7; x++) for (let z = -6; z <= -3; z++) put('cobble', x, 8.999, z);
	put('goldBlock', 5.5, 10, -4.5);
	// дерево
	for (let y = 0; y < 4; y++) put('log', 1, y, -6);
	for (let y = 3; y < 5; y++) for (let x = 0; x <= 2; x++) for (let z = -7; z <= -5; z++) if (!(x === 1 && z === -6 && y === 3)) put('leaves', x, y, z);
	put('leaves', 1, 5, -6);
	// грядка и сундуки с добром
	for (let x = 1; x <= 4; x++) for (let z = -2; z <= -1; z++) put('wheat', x, -0.25, z);
	for (const [x, y, z] of [
		[-1, 0, 1],
		[-2, 0, 1],
		[-1.5, 1, 1],
		[7, 0, 0],
		[8, 0, 0],
	])
		put('goldBlock', x, y, z);
	return out;
})();
const waveMat = new THREE.MeshBasicMaterial({color: '#ff3858', transparent: true, opacity: 0.24, depthWrite: false, toneMapped: false, side: THREE.DoubleSide});
const waveCore = new THREE.MeshBasicMaterial({color: new THREE.Color('#ff90a8').multiplyScalar(2.4), toneMapped: false});
const WipeScene: React.FC<SceneProps> = ({t, assets}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('grass', [0, -0.25, 0], [60, 0.5, 60]);
		// голая земля там, где стояли постройки
		k.box('dirt', [-2.25, 0.004, -1.5], [3.6, 0.02, 3.1]);
		k.box('dirt', [2.75, 0.004, -2.25], [1.6, 0.02, 1.6]);
		k.box('dirt', [1.25, 0.004, -0.75], [2.2, 0.02, 1.2]);
		// холмы вдали
		for (let i = 0; i < 9; i++) {
			const x = -24 + i * 6 + 3 * rnd(i, 1);
			const h = 2 + 3.5 * rnd(i, 2);
			k.box('grass', [x, h / 2, -17 - 5 * rnd(i, 3)], [8, h, 6]);
		}
		return k.build();
	}, []);
	const groups: Record<string, BoxInst[]> = {};
	for (const m of WIPE_MATS) groups[m] = [];
	for (const b of BASE) {
		const u = cl((t - waveAt(b.p[0]) - 0.12 * rnd(b.i, 1)) / 0.5);
		if (u >= 1) continue;
		const e = u * u;
		groups[b.m].push({
			p: [b.p[0] + 0.5 * e * (rnd(b.i, 2) - 0.3), b.p[1] + 1.1 * e, b.p[2] + 0.4 * e * (rnd(b.i, 3) - 0.5)],
			s: B * (1 - e) * (b.m === 'wheat' ? 0.9 : 1),
			r: [3 * e * (rnd(b.i, 4) - 0.5), 3 * e * (rnd(b.i, 5) - 0.5), 3 * e * (rnd(b.i, 6) - 0.5)],
		});
	}
	const wx = WAVE_X0 + (t - WAVE_T0) * WAVE_V;
	const waveOn = t > WAVE_T0 - 0.2 && wx < 9;
	const fade = sm((t - WAVE_T0 + 0.2) / 0.3) * (1 - sm((wx - 6.5) / 2.5));
	// ведущий: гордо держит меч → волна проходит → меча нет, оглядывается, сникает
	const heroPos: V3 = [WIPE_HERO_X, 0, 2.3];
	const hit = waveAt(heroPos[0]);
	const lost = sm((t - hit) / 0.25);
	const look = Math.sin(Math.PI * cl((t - hit - 0.35) / 1.5) * 2) * (t > hit + 0.35 && t < hit + 1.85 ? 1 : 0);
	const sad = sm((t - hit - 1.85) / 0.5);
	const pose = stand({
		aRf: lerp(2.55, 0.1, lost) + 0.5 * lost * (1 - sad) * 0.6,
		aRo: 0.2 * (1 - lost) + 0.25 * lost * (1 - sad),
		eR: 0.15 + 0.5 * lost * (1 - sad),
		aLf: 0.1 + 0.4 * lost * (1 - sad),
		aLo: 0.1 + 0.3 * lost * (1 - sad),
		eL: 0.3 + 0.4 * lost * (1 - sad),
		hy: 0.75 * look,
		twist: 0.3 * look,
		hp: lerp(-0.12, 0.05, lost) + 0.18 * sad,
		lean: 0.02 + 0.12 * sad,
		y: 0.08 * (1 - lost) * Math.abs(Math.sin(t * 6)),
	});
	const hand = handPos(heroMats(new THREE.Vector3(...heroPos), 0.15, pose, true), 'R');
	return (
		<>
			<Sun from={[6, 10, 7]} power={2.8} amb={1.0} size={10} />
			<pointLight position={[1.0, 1.2, 4.6]} color="#fff4e6" intensity={7} distance={5} decay={1.6} />
			<Built geo={set} />
			{WIPE_MATS.map((m) => (
				<Boxes key={m} material={m} items={groups[m]} max={BASE.length} />
			))}
			{waveOn ? (
				<>
					<mesh geometry={PLANE} material={waveMat} position={[wx, 4.5, -3.5]} rotation={[0, Math.PI / 2, 0]} scale={[18, 9, 1]} renderOrder={5} />
					<mesh geometry={PLANE} material={waveMat} position={[wx - 0.45, 4.5, -3.5]} rotation={[0, Math.PI / 2, 0]} scale={[18, 9, 1]} renderOrder={5} />
					<mesh geometry={BOX} material={waveCore} position={[wx, 0.05, -3.5]} scale={[0.1, 0.1, 18]} />
					<pointLight position={[wx, 1.5, 1.5]} color="#ff4060" intensity={22 * fade} distance={6} decay={1.5} />
				</>
			) : null}
			<Guy skin={assets.skin} pos={heroPos} facing={0.15} pose={pose} mouth={0.25 + 0.5 * lost * (1 - sad) + 0.1 * sad} eyes={0.25 * sad} />
			{lost < 1 ? (
				<Sprite art="sword" size={0.62 * (1 - lost)} position={[hand.x - 0.02, hand.y + 0.3 + 0.5 * lost, hand.z + 0.05]} rotation={[0, 0, Math.PI / 4 + 4 * lost]} glow="#30d0e0" power={0.5} />
			) : null}
		</>
	);
};
const wipeCam = (t: number, len: number): MiniCam => {
	const k = sm((t - 2.4) / (len - 3.0));
	const pos = mixV([3.6, 2.3, 9.4], [2.1, 1.3, 6.4], k);
	pos[0] -= 0.1 * t;
	const look = mixV([-0.4, 1.7, -1.0], [0.1, 1.3, 1.4], k);
	return {pos, look, fov: 34, focus: dist(pos, [0.35, 1.3, 2.3]), range: lerp(6, 2.4, k), bokeh: 2.6};
};

// ------------------------------------------------------------------ читер
// три коротких кадра: летает, бьёт сквозь стену, а «охрана» спит под зелёной лампой
const cheaterSkin = () => skinOf('cheater', {top: '#2a2a38', bottom: '#1c1c26', shoes: '#101016', hood: true, mask: '#d02838', eyes: '#ff5050', skin: '#d8b090'}, 41);
const nightSky = (k: Kit, moon: V3) => {
	k.box('glowWhite', moon, [2.0, 2.0, 0.2]);
	for (let i = 0; i < 46; i++) {
		const d = 0.07 + 0.1 * rnd(i, 61);
		k.box('glowWhite', [-30 + 60 * rnd(i, 62), 5 + 13 * rnd(i, 63), moon[2] - 2], [d, d, 0.05]);
	}
};
const flyPose = (t: number) => stand({pitch: 1.28, air: 1, aRf: 3.0, aRo: 0.04, eR: 0.04, aLf: 0.25, aLo: 0.1, eL: 0.6, hp: -0.95, lRf: 0.06 + 0.05 * Math.sin(t * 9), lLf: -0.1, kL: 0.3, lean: 0});
const Trail: React.FC<{at: (dt: number) => V3; n?: number}> = ({at, n = 16}) => {
	const items: BoxInst[] = [];
	for (let i = 1; i <= n; i++) {
		const p = at(-0.035 * i);
		items.push({p: [p[0], p[1] + 0.9, p[2]], s: 0.2 * (1 - i / (n + 1)), r: [i, i * 2, i * 3]});
	}
	return <Boxes material="glowRed" items={items} max={n} shadow={false} />;
};
const FlyBeat: React.FC<{u: number; len: number}> = ({u, len}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('grass', [0, -0.25, 0], [60, 0.5, 60]);
		// развалины и факелы
		k.box('cobble', [-3.6, 0.6, -2.8], [1.6, 1.2, 0.6]);
		k.box('cobble', [-4.1, 1.5, -2.8], [0.6, 0.6, 0.6]);
		k.box('cobble', [3.9, 0.45, -3.2], [2.0, 0.9, 0.6]);
		k.box('cobble', [4.6, 1.2, -3.2], [0.6, 0.6, 0.6]);
		for (const x of [-2.6, 2.9]) {
			k.box('log', [x, 0.5, -1.6], [0.12, 1.0, 0.12]);
			k.box('glowWarm', [x, 1.08, -1.6], [0.16, 0.2, 0.16]);
		}
		for (let i = 0; i < 8; i++) {
			const x = -16 + i * 4.4 + 2 * rnd(i, 3);
			const z = -8 - 5 * rnd(i, 4);
			const h = 2.6 + 2 * rnd(i, 5);
			k.box('log', [x, h / 2, z], [0.5, h, 0.5]);
			k.box('leaves', [x, h + 0.7, z], [2.6, 1.6, 2.6]);
		}
		nightSky(k, [-8, 9.5, -19]);
		return k.build();
	}, []);
	const at = (dt: number): V3 => {
		const k = (u + dt) / len;
		return [lerp(-7.2, 7.2, k), 2.9 + 0.35 * Math.sin((u + dt) * 3.1), -1.6 + 1.3 * Math.sin(Math.PI * k)];
	};
	const c = at(0);
	return (
		<>
			<Sun from={[-5, 9, 6]} color="#9fb0ff" power={1.2} sky="#4a4a8a" ground="#1a1826" amb={0.75} size={9} />
			<pointLight position={[-2.6, 1.3, -1.3]} color="#ffb060" intensity={8} distance={6} decay={1.6} />
			<pointLight position={[2.9, 1.3, -1.3]} color="#ffb060" intensity={8} distance={6} decay={1.6} />
			<pointLight position={[c[0], c[1] + 0.6, c[2] + 0.8]} color="#ff3040" intensity={3.5} distance={4} decay={1.6} />
			<pointLight position={[0.5, 2.2, 3.5]} color="#c8d0ff" intensity={10} distance={9} decay={1.6} />
			<Built geo={set} />
			<Guy skin={cheaterSkin()} pos={c} facing={Math.PI / 2} pose={flyPose(u)} />
			<Trail at={at} />
			{[
				{x: -0.95, z: 0.1, i: 1, point: true},
				{x: 0.85, z: 0.45, i: 4, point: false},
			].map((p) => (
				<Guy
					key={p.i}
					skin={crowdSkin(p.i)}
					pos={[p.x, 0, p.z]}
					facing={0}
					pose={stand({
						hp: -0.6,
						hy: cl((c[0] - p.x) * 0.22, -0.85, 0.85),
						twist: cl((c[0] - p.x) * 0.06, -0.25, 0.25),
						aRf: p.point ? 2.45 : 0.3,
						aRo: p.point ? 0.15 + cl((p.x - c[0]) * 0.08, -0.4, 0.4) : 0.5,
						eR: p.point ? 0.1 : 0.9,
						aLf: p.point ? 0.1 : 0.3,
						aLo: p.point ? 0.1 : 0.5,
						eL: p.point ? 0.3 : 0.9,
						lean: -0.05,
					})}
				/>
			))}
		</>
	);
};
const swingArm = (x: number) => (x < -0.3 || x > 0.45 ? 1.2 : x < 0 ? lerp(1.2, 2.55, sm((x + 0.3) / 0.3)) : x < 0.09 ? lerp(2.55, 0.5, x / 0.09) : lerp(0.5, 1.2, sm((x - 0.09) / 0.36)));
const slashMat = add('#ff3048', 2.2);
const WallBeat: React.FC<{u: number; len: number}> = ({u, len}) => {
	const set = useMemo(() => {
		const k = new Kit();
		k.box('grass', [0, -0.25, 0], [60, 0.5, 60]);
		k.box('cobble', [0, 1.4, -2.0], [0.7, 2.8, 5.4]);
		k.box('cobble', [0, 2.95, -2.0], [0.9, 0.3, 5.6]);
		k.box('glowWarm', [1.6, 2.2, -4.0], [0.2, 0.26, 0.2]);
		k.box('darkIron', [1.6, 1.1, -4.0], [0.1, 2.2, 0.1]);
		// грядка у мирного игрока
		for (let i = 0; i < 6; i++) k.box('wheat', [1.4 + (i % 3) * 0.6, 0.15, -2.4 - Math.floor(i / 3) * 0.6], [0.4, 0.3, 0.4]);
		k.box('dirt', [2.0, 0.01, -2.7], [2.2, 0.02, 1.6]);
		for (let i = 0; i < 7; i++) {
			const x = -15 + i * 5 + 2 * rnd(i, 3);
			const z = -9 - 4 * rnd(i, 4);
			const h = 2.6 + 2 * rnd(i, 5);
			k.box('log', [x, h / 2, z], [0.5, h, 0.5]);
			k.box('leaves', [x, h + 0.7, z], [2.6, 1.6, 2.6]);
		}
		return k.build();
	}, []);
	const times = SWINGS.map((s) => s * len);
	let x = 9;
	for (const s of times) if (Math.abs(u - s) < Math.abs(x)) x = u - s;
	const a = swingArm(x);
	const cheatPos: V3 = [-1.3, 0, -0.5];
	const cheatPose = stand({aRf: a, eR: 0.15, aRo: 0.05, aLf: 0.4, eL: 0.6, lean: 0.1 + 0.12 * pulse((x - 0.05) / 0.12), lLf: 0.25, lRf: -0.2, hp: 0.05});
	const hand = handPos(heroMats(new THREE.Vector3(...cheatPos), Math.PI / 2, cheatPose, false), 'R');
	const phi = a - Math.PI / 2 + 0.65;
	// мирный игрок за стеной: каждый удар отбрасывает его и отнимает сердце; после третьего падает
	let push = 0;
	let hop = 0;
	let flinch = 0;
	let red = 0;
	for (const s of times) {
		push += sm((u - s - 0.04) / 0.25);
		hop += Math.sin(Math.PI * cl((u - s - 0.04) / 0.32));
		flinch += pulse((u - s - 0.16) / 0.17);
		red += pulse((u - s - 0.08) / 0.1);
	}
	const fall = sm((u - times[2] - 0.2) / 0.4);
	const vPos: V3 = [1.3 + 0.24 * push + 0.5 * fall, 0.2 * hop * (1 - fall) - 0.7 * fall, -0.5];
	const vPose = stand({
		pitch: -1.45 * fall,
		air: fall,
		lean: -0.22 * flinch,
		hp: -0.3 * flinch + 0.1,
		hy: -0.35 * (1 - flinch),
		aRo: 0.1 + 0.9 * flinch + 0.9 * fall,
		aLo: 0.1 + 0.9 * flinch + 0.9 * fall,
		aRf: 0.3 * flinch,
		aLf: 0.3 * flinch,
		eR: 0.3,
		eL: 0.3,
		lRf: 0.3 * fall,
		lLf: -0.2 * fall,
	});
	return (
		<>
			<Sun from={[-4, 9, 7]} color="#9fb0ff" power={1.25} sky="#4a4a8a" ground="#1a1826" amb={0.8} size={8} />
			<pointLight position={[1.6, 2.3, -3.6]} color="#ffb060" intensity={9} distance={7} decay={1.6} />
			<pointLight position={[vPos[0], 1.3, 0.2]} color="#ff2030" intensity={34 * red} distance={4} decay={1.5} />
			<Built geo={set} />
			<Guy skin={cheaterSkin()} pos={cheatPos} facing={Math.PI / 2} pose={cheatPose} />
			<Sprite art="sword" size={0.6} position={[hand.x + 0.32 * Math.cos(phi), hand.y + 0.32 * Math.sin(phi), hand.z + 0.06]} rotation={[0, 0, phi - Math.PI / 4]} glow="#ff3040" power={0.6} />
			{times.map((s, i) => {
				const k = cl((u - s) / 0.14);
				if (u < s || k >= 1) return null;
				return (
					<mesh key={i} geometry={BOX} material={slashMat} position={[lerp(-0.7, 0.5, k), 1.25, -0.5]} scale={[1.9 * (1 - 0.4 * k), 0.07, 0.07]} rotation={[0, 0, -0.25 + 0.5 * k]} renderOrder={5} />
				);
			})}
			<Guy skin={crowdSkin(7)} pos={vPos} facing={0.25} pose={vPose} />
			{times.map((s, i) => {
				const k = cl((u - s - 0.06) / 0.8);
				if (k <= 0 || k >= 1) return null;
				return (
					<Sprite
						key={i}
						art="heart"
						size={0.3 * pop(k * 5) * (1 - sm((k - 0.6) / 0.4))}
						position={[vPos[0] + 0.25 * k, 2.15 + 0.9 * k, -0.4]}
						rotation={[0, 0, 0.9 * k]}
						glow="#ff2040"
						power={0.8}
						shadow={false}
					/>
				);
			})}
		</>
	);
};
const bubbleMat = new THREE.MeshStandardMaterial({color: '#cfeaff', transparent: true, opacity: 0.45, roughness: 0.05, metalness: 0.1});
const GuardBeat: React.FC<{u: number; len: number; assets: V2Assets}> = ({u, len, assets}) => {
	// лист сервера, про который теория, висит на будке спящего охранника
	const sheetMat = useMemo(() => new THREE.MeshStandardMaterial({map: assets.sheets[THEORY_SERVER], roughness: 0.9}), [assets]);
	const set = useMemo(() => {
		const k = new Kit();
		k.box('cobble', [0, -0.25, 0], [60, 0.5, 60]);
		// будка, ворота со шлагбаумом, стена
		k.box('darkPlanks', [-1.75, 1.2, -0.7], [1.4, 2.4, 1.2]);
		k.box('red', [-1.75, 2.48, -0.7], [1.7, 0.15, 1.5]);
		k.box('glass', [-1.75, 1.6, -0.08], [0.8, 0.7, 0.04]);
		for (const s of [-1, 1]) {
			k.box('stone', [s * 3.6, 1.6, -2.4], [0.8, 3.2, 0.8]);
			k.box('darkStone', [s * 8.1, 1.2, -2.4], [8.2, 2.4, 0.5]);
		}
		k.box('awning', [-2.2, 2.6, -2.2], [0.14, 3.0, 0.14], {rot: [0, 0, -0.5]});
		// фонарь с зелёной лампой: «всё чисто»
		k.box('darkIron', [1.35, 1.5, -0.5], [0.1, 3.0, 0.1]);
		k.box('darkIron', [1.35, 3.05, -0.5], [0.5, 0.1, 0.5]);
		k.box('glowGreen', [1.35, 2.82, -0.5], [0.34, 0.34, 0.34]);
		// табурет
		k.box('darkPlanks', [0, 0.25, 0], [0.7, 0.5, 0.7]);
		for (let i = 0; i < 7; i++) {
			const x = -15 + i * 5 + 2 * rnd(i, 3);
			const z = -10 - 4 * rnd(i, 4);
			const h = 2.6 + 2 * rnd(i, 5);
			k.box('log', [x, h / 2, z], [0.5, h, 0.5]);
			k.box('leaves', [x, h + 0.7, z], [2.6, 1.6, 2.6]);
		}
		nightSky(k, [6.5, 7.6, -19]);
		return k.build();
	}, []);
	// робот-охранник: сидит, свесив руки
	const robot = useMemo(() => {
		const body = new Kit();
		for (const s of [-1, 1]) {
			body.box('iron', [s * 0.22, 0.62, 0.38], [0.26, 0.26, 0.72]);
			body.box('darkIron', [s * 0.22, 0.31, 0.76], [0.24, 0.6, 0.24]);
			body.box('darkIron', [s * 0.22, 0.06, 0.84], [0.3, 0.12, 0.42]);
			body.box('iron', [s * 0.6, 1.18, 0.06], [0.26, 0.9, 0.26]);
			body.box('darkIron', [s * 0.6, 0.66, 0.06], [0.3, 0.2, 0.3]);
			body.box('darkIron', [s * 0.6, 1.66, 0.02], [0.34, 0.16, 0.34]);
		}
		body.box('iron', [0, 1.2, 0], [0.9, 0.96, 0.56]);
		body.box('darkIron', [0, 1.3, 0.29], [0.5, 0.4, 0.04]);
		body.box('glowGreen', [0.14, 1.38, 0.315], [0.09, 0.09, 0.02]);
		body.box('darkIron', [0, 0.7, 0], [0.7, 0.14, 0.5]);
		const head = new Kit();
		head.box('darkIron', [0, 0.03, 0], [0.24, 0.1, 0.24]);
		head.box('iron', [0, 0.32, 0], [0.62, 0.5, 0.56]);
		head.box('black', [0, 0.34, 0.285], [0.5, 0.14, 0.03]);
		for (const s of [-1, 1]) head.box('darkIron', [s * 0.35, 0.3, 0], [0.08, 0.22, 0.22]);
		head.box('black', [0, 0.62, 0], [0.68, 0.12, 0.62]);
		head.box('black', [0, 0.57, 0.38], [0.54, 0.04, 0.2]);
		head.box('gold', [0, 0.63, 0.315], [0.14, 0.09, 0.02]);
		return {body: body.build(), head: head.build()};
	}, []);
	const breathe = Math.sin(u * 1.7);
	const nod = 0.42 + 0.07 * breathe;
	const bub = 0.07 + 0.06 * (0.5 + 0.5 * Math.sin(u * 1.7 - 1.2));
	// читер пролетает через ворота за спиной охранника
	const at = (dt: number): V3 => {
		const k = (u + dt - 0.25 * len) / (0.45 * len);
		return [lerp(-9, 9, k), 1.5 + 0.25 * Math.sin((u + dt) * 4), -2.6 + 0.6 * Math.sin(Math.PI * cl(k))];
	};
	const c = at(0);
	return (
		<>
			<Sun from={[4, 9, 7]} color="#9fb0ff" power={1.1} sky="#4a4a8a" ground="#1a1826" amb={0.75} size={8} />
			<pointLight position={[1.35, 2.5, -0.1]} color="#40ff70" intensity={9} distance={6} decay={1.5} />
			<pointLight position={[1.5, 2.4, 4.5]} color="#c8d0ff" intensity={12} distance={9} decay={1.6} />
			<pointLight position={[-0.6, 2.0, 2.2]} color="#ffd0a0" intensity={7} distance={7} decay={1.6} />
			<pointLight position={[c[0], c[1] + 0.6, c[2] + 0.6]} color="#ff3040" intensity={9} distance={5} decay={1.6} />
			<Built geo={set} />
			<mesh geometry={PLANE} material={sheetMat} position={[-1.75, 0.82, -0.085]} rotation={[0, 0, 0.04]} scale={[0.5, 0.5, 1]} />
			<group rotation={[0.06 + 0.012 * breathe, 0, 0.05]}>
				<Built geo={robot.body} />
				<Built geo={robot.head} position={[0, 1.7, 0.02]} rotation={[nod, 0.12, 0.1]} />
				<mesh geometry={BALL} material={bubbleMat} position={[0.1, 1.86 - 0.02 * breathe, 0.5 + bub]} scale={bub} />
			</group>
			<Guy skin={cheaterSkin()} pos={c} facing={Math.PI / 2} pose={flyPose(u)} />
			<Trail at={at} />
		</>
	);
};
const CheaterScene: React.FC<SceneProps> = ({t, len, assets}) => {
	const [b1, b2] = cheaterBeats(len);
	return t < b1 ? <FlyBeat u={t} len={b1} /> : t < b2 ? <WallBeat u={t - b1} len={b2 - b1} /> : <GuardBeat u={t - b2} len={len - b2} assets={assets} />;
};
const cheaterCam = (t: number, len: number): MiniCam => {
	const [b1, b2] = cheaterBeats(len);
	if (t < b1) {
		const k = t / b1;
		const cx = lerp(-7.2, 7.2, k);
		const pos: V3 = [0.9, 0.85, 5.8];
		return {pos, look: [0.42 * cx, 2.25, -0.6], fov: 40, focus: dist(pos, [0, 1.5, 0.2]), range: 5, bokeh: 2};
	}
	if (t < b2) {
		const k = (t - b1) / (b2 - b1);
		const pos: V3 = [0.5 + 0.3 * k, 4.5 - 0.3 * k, 5.6 - 0.5 * k];
		return {pos, look: [0.15, 0.95, -0.9], fov: 34, focus: dist(pos, [0, 1.2, -0.5]), range: 3.4, bokeh: 2.4};
	}
	const k = (t - b2) / (len - b2);
	const pos: V3 = [2.5 - 0.4 * k, 1.75, 6.9 - 0.8 * k];
	return {pos, look: [0.35, 1.65, -0.6], fov: 36, focus: dist(pos, [0, 1.4, 0.2]), range: 3.2, bokeh: 2.6};
};

export const SCENES_B: Record<string, MiniScene> = {
	rilliki: {bg: '#0e0a14', fog: ['#0e0a14', 10, 30], cam: rillikiCam, Scene: RillikiScene, exposure: 1.35},
	wedding: {bg: '#93c8ff', fog: ['#a9d5ff', 18, 50], cam: weddingCam, Scene: WeddingScene},
	wipe: {bg: '#93c8ff', fog: ['#a9d5ff', 18, 50], cam: wipeCam, Scene: WipeScene},
	cheater: {bg: '#20244e', fog: ['#20244e', 12, 36], cam: cheaterCam, Scene: CheaterScene, exposure: 1.55},
};
