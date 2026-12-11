import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {hash3, mulberry32} from '../../lib/rng';
import {PcBody} from '../../dance/Pc';
import {radialTexture} from '../../dance/textures';
import type {WarAssets} from '../assets';
import {Snowfall} from '../Battlefield';
import {animFrame} from '../blocks';
import {RIFT, RIFT_ROWS, Rift, RiftLights} from '../Rift';
import {makeCrownScreen} from '../film/fx';
import {p3tex} from './p3tex';
import {ANCHOR_AT, BELL, BLAST, CRATER, HILL, HILL_TOP, PC3, PC3_K, POND, groundY3, inPond} from './world3';

// Третья часть: что меняется на спавне по ходу фильма (время сцены t).
export type Spawn3State = {
	pc?: number; // ПК на площади: 0 — нет, 0…1 — вырастает из предмета, 1 — стоит
	crown?: number; // на экране ПК лицо 1DEX1 в короне (0…1)
	bell?: number[]; // удары колокола (время сцены)
	anchor?: number; // якорь на холме: сколько делений светится (дробное — гаснет, мерцая); нет — якоря нет
	anchorAt?: THREE.Vector3; // якорь не на вершине (несут охранники): центр блока
	crack?: number; // трещины на льду пруда 0…1
	holes?: [number, number, number, number][]; // проломы во льду: x, z, когда, радиус
	rift?: number; // разлом на площади: 0 — нет, 1 — раскрыт (схлопывание — назад к 0)
	riftSpin?: number; // разлом закручивается и втягивается в точку (0…1)
	dark?: number; // спавн темнеет (под разломом)
	red?: number; // красный отсвет разлома
	dawn?: number; // рассвет
	snow?: number; // снегопад
	ash?: number; // пепел
	fog?: number; // во сколько раз гуще дымка
	blast?: number; // секунды после взрыва ТНТ у ворот (<0 или нет — целы)
	boom?: number; // секунды после взрыва якоря (<0 или нет — холм цел)
	smoke?: number; // дым над воронкой (0…1)
};

// ---------------------------------------------------------------- разлом на площади
// Тот же разлом, что в первой части, только меньше: стоит на северной половине
// площади (между ПК и воротами), смотрит на юг — искры летят к ПК.
export const RIFT3 = {x: 0, z: -17, s: 0.4};
const RIFT3_P = new THREE.Vector3(RIFT3.x, 0, RIFT3.z + RIFT.z * RIFT3.s);
// точка в разломе в мире: y — высота в мире, dx — сдвиг поперёк (мир, по x)
export const rift3Exit = (y: number, dx = 0) => {
	const ly = y / RIFT3.s;
	const r = RIFT_ROWS[Math.max(0, Math.min(RIFT_ROWS.length - 1, Math.round((ly - RIFT.y0) / RIFT.step)))];
	return new THREE.Vector3(RIFT3.x - (r.cx - RIFT.x) * RIFT3.s + dx, y, RIFT3.z + 0.3);
};
const PlazaRift: React.FC<{t: number; open: number; spin: number; assets: WarAssets; cam: THREE.Vector3}> = ({t, open, spin, assets, cam}) => {
	animFrame(assets.portalTex, 32, t);
	const s = RIFT3.s * (1 - spin * spin);
	if (open <= 0.001 || s <= 0.002) return null;
	// камера в осях разлома (повёрнут на 180°, уменьшен)
	const P = RIFT3_P.clone().setZ(RIFT3.z + RIFT.z * s);
	const lc = cam.clone().sub(P).divideScalar(s);
	lc.set(-lc.x, lc.y, -lc.z);
	// схлопывание: крутится вокруг своей оси и сжимается к точке у земли посередине высоты
	const lift = spin * 18;
	return (
		<group position={[P.x, P.y + lift * (1 - s / RIFT3.s), P.z]} rotation={[0, Math.PI, spin * spin * 9]} scale={s}>
			<Rift t={t} open={open} pulse={0.5 + 0.5 * Math.sin(t * 2.4)} front={1000} cam={lc} assets={assets} />
			<RiftLights open={open} pulse={0.5 + 0.5 * Math.sin(t * 2.4)} />
		</group>
	);
};

// ---------------------------------------------------------------- ПК и колокол
const Pc3: React.FC<{t: number; k: number; crown: number; assets: WarAssets}> = ({t, k, crown, assets}) => {
	const meSkin = assets.skins['skin.png'];
	const cr = useMemo(() => (meSkin ? makeCrownScreen(assets.logo.image as HTMLImageElement, meSkin.image as CanvasImageSource) : null), [assets.logo, meSkin]);
	if (cr && crown > 0.001) cr.draw(crown, t);
	if (k <= 0.001) return null;
	const grow = k < 1 ? 0.12 + 0.88 * (1 - Math.pow(1 - k, 3)) : 1;
	return (
		<group>
			<group position={PC3} scale={PC3_K * grow}>
				<PcBody t={t} screen={cr && crown > 0.001 ? cr.tex : assets.logo} appear={1} pulse={0.25 + 0.15 * Math.sin(t * 2.2)} flash={k < 1 ? 1 - k : 0} standH={0} />
			</group>
			<pointLight position={[PC3.x, PC3.y + 1.8, PC3.z + 2.4]} color="#43e4ff" intensity={14 * k} distance={12} decay={1.5} />
		</group>
	);
};

const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
// Колокол как в игре: золотой колокол (текстура entity/bell/bell_body, развёртка
// модели игры) под перекладиной из тёмного дуба между двумя каменными столбами.
// Размер — вдвое больше игрового, чтобы читался рядом с бойцами.
const BELL_PX = 0.11; // метров на пиксель модели
// коробка с развёрткой, как у моделей сущностей Minecraft (текстура 32×32)
export const mcBox = (w: number, h: number, d: number, u0: number, v0: number, tw = 32, th = 32, px = BELL_PX) => {
	const g = new THREE.BoxGeometry(w * px, h * px, d * px);
	// порядок граней BoxGeometry: +x, −x, +y, −y, +z, −z
	const rects: [number, number, number, number][] = [
		[u0 + d + w, v0 + d, u0 + 2 * d + w, v0 + d + h],
		[u0, v0 + d, u0 + d, v0 + d + h],
		[u0 + d, v0, u0 + d + w, v0 + d],
		[u0 + d + w, v0, u0 + d + 2 * w, v0 + d],
		[u0 + 2 * d + w, v0 + d, u0 + 2 * d + 2 * w, v0 + d + h],
		[u0 + d, v0 + d, u0 + d + w, v0 + d + h],
	];
	const uv = g.getAttribute('uv') as THREE.BufferAttribute;
	rects.forEach(([a, b, c, e], f) => {
		for (let k = 0; k < 4; k++) {
			const ix = k % 2;
			const iy = Math.floor(k / 2);
			uv.setXY(f * 4 + k, (ix ? c : a) / tw, 1 - (iy ? e : b) / th);
		}
	});
	uv.needsUpdate = true;
	return g;
};
const BELL_BODY = mcBox(6, 7, 6, 0, 0);
const BELL_LIP = mcBox(8, 2, 8, 0, 13);
const POST = new THREE.BoxGeometry(0.34, 0.63, 0.6);
const Bell3: React.FC<{t: number; rings: number[]}> = ({t, rings}) => {
	const tx = p3tex();
	const mats = useMemo(() => {
		const m = (k: 'block/stone' | 'block/dark_oak_planks', c: string) => (tx ? new THREE.MeshLambertMaterial({map: tx[k]}) : new THREE.MeshLambertMaterial({color: c}));
		const bell = tx ? new THREE.MeshLambertMaterial({map: tx['entity/bell_body'], color: '#d8d0c0', emissive: '#140e00'}) : new THREE.MeshLambertMaterial({color: '#e8b830', emissive: '#4a3000'});
		return {stone: m('block/stone', '#8a8b8f'), bar: m('block/dark_oak_planks', '#3d2a1a'), bell};
	}, [tx]);
	// качается после удара, затухая
	let sw = 0;
	for (const r of rings) if (t >= r) sw += 0.45 * Math.exp(-(t - r) * 1.4) * Math.sin((t - r) * 8);
	const {x, z} = BELL;
	const top = 3.15;
	return (
		<group position={[x, 0, z]}>
			{/* столбы сложены из кусков по 0.6 м — текстура камня не растягивается */}
			{[-1.0, 1.0].map((dx) => [0, 1, 2, 3, 4].map((i) => <mesh key={`${dx}-${i}`} material={mats.stone} geometry={POST} position={[dx, 0.315 + i * 0.63, 0]} />))}
			<mesh material={mats.bar} geometry={box(1.66, 0.26, 0.26)} position={[0, top - 0.25, 0]} />
			<group position={[0, top - 0.38, 0]} rotation={[sw, 0, 0]}>
				<mesh material={mats.bell} geometry={BELL_BODY} position={[0, -3.5 * BELL_PX, 0]} />
				<mesh material={mats.bell} geometry={BELL_LIP} position={[0, -8 * BELL_PX, 0]} />
			</group>
			<pointLight position={[0, 2.0, 1.2]} color="#ffd88a" intensity={1.2} distance={4} decay={1.5} />
		</group>
	);
};

// ---------------------------------------------------------------- якорь возрождения
export const Anchor3: React.FC<{t: number; charges: number; at: THREE.Vector3}> = ({t, charges, at}) => {
	const tx = p3tex();
	// гаснет, мерцая: дробная часть — последнее деление ещё вспыхивает
	const whole = Math.floor(charges + 1e-6);
	const frac = charges - whole;
	const flick = frac > 0.001 ? (Math.sin(t * 37) * Math.sin(t * 23) > 0.1 - frac ? 1 : 0) : 0;
	const lvl = Math.max(0, Math.min(4, whole + flick));
	const mats = useMemo(() => {
		if (!tx) return null;
		const top = tx['block/respawn_anchor_top'].clone();
		top.wrapT = THREE.RepeatWrapping;
		top.needsUpdate = true;
		const side = [0, 1, 2, 3, 4].map(
			(i) =>
				new THREE.MeshLambertMaterial({
					map: tx[`block/respawn_anchor_side${i}` as 'block/respawn_anchor_side0'],
					emissive: '#ffffff',
					emissiveMap: tx[`block/respawn_anchor_side${i}` as 'block/respawn_anchor_side0'],
					emissiveIntensity: 0.25,
				}),
		);
		return {
			side,
			top: new THREE.MeshBasicMaterial({map: top}),
			off: new THREE.MeshLambertMaterial({map: tx['block/respawn_anchor_top_off']}),
			bottom: new THREE.MeshLambertMaterial({map: tx['block/respawn_anchor_bottom']}),
			topTex: top,
		};
	}, [tx]);
	const glow = useMemo(() => radialTexture('rgba(190,90,255,1)', 'rgba(120,40,255,0)', 64, 0.2), []);
	if (mats) animFrame(mats.topTex, 32, t);
	const geo = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	const s = mats ? mats.side[lvl] : null;
	const faces = mats && s ? [s, s, lvl > 0 ? mats.top : mats.off, mats.bottom, s, s] : new THREE.MeshLambertMaterial({color: '#2a1d3f'});
	const k = lvl / 4;
	return (
		<group position={at}>
			<mesh geometry={geo} material={faces} />
			{lvl > 0 ? (
				<>
					<pointLight position={[0, 1.2, 0]} color="#b04cff" intensity={6 + 14 * k} distance={10} decay={1.4} />
					<sprite position={[0, 0.7, 0]} scale={1.6 + 1.2 * k}>
						<spriteMaterial map={glow} transparent opacity={0.35 + 0.3 * k} blending={THREE.AdditiveBlending} depthWrite={false} />
					</sprite>
				</>
			) : null}
		</group>
	);
};

// ---------------------------------------------------------------- лёд пруда
// Как в Minecraft: лёд — блоки 1×1. Трещины — пиксельные стадии ломания на каждом блоке,
// пролом — блоки льда пропадают по одному (с осколками), под ними вода.
type IceCell = {cx: number; cz: number};
const ICE_PX = 16;
const iceGrid = (() => {
	const x0 = Math.floor(POND.x - POND.rx) - 1;
	const x1 = Math.ceil(POND.x + POND.rx) + 1;
	const z0 = Math.floor(POND.z - POND.rz) - 1;
	const z1 = Math.ceil(POND.z + POND.rz) + 1;
	const cells: IceCell[] = [];
	for (let cx = x0; cx < x1; cx++) for (let cz = z0; cz < z1; cz++) if (inPond(cx + 0.5, cz + 0.5)) cells.push({cx, cz});
	return {x0, z0, nx: x1 - x0, nz: z1 - z0, cells};
})();
// трещины блока: ломаные пиксельные линии от середины, с каждой стадией их больше и они длиннее
const crackWalks = (seed: number) => {
	const rnd = mulberry32(seed);
	const dirs = [
		[1, 0],
		[1, 1],
		[0, 1],
		[-1, 1],
		[-1, 0],
		[-1, -1],
		[0, -1],
		[1, -1],
	];
	return Array.from({length: 8}, (_, i) => {
		let x = 7 + Math.floor(rnd() * 3) - 1;
		let y = 7 + Math.floor(rnd() * 3) - 1;
		let d = (i * 3 + Math.floor(rnd() * 2)) % 8;
		const px: [number, number][] = [];
		const len = 4 + Math.floor(rnd() * 6);
		for (let j = 0; j < len; j++) {
			if (rnd() < 0.3) d = (d + (rnd() < 0.5 ? 1 : 7)) % 8;
			x = Math.max(0, Math.min(15, x + dirs[d][0]));
			y = Math.max(0, Math.min(15, y + dirs[d][1]));
			px.push([x, y]);
		}
		return px;
	});
};
// сколько стадий (0..4) у блока при общей силе трещин k: у проломов сильнее
const crackTexture = (k: number, near: (c: IceCell) => number) => {
	const c = document.createElement('canvas');
	c.width = iceGrid.nx * ICE_PX;
	c.height = iceGrid.nz * ICE_PX;
	const g = c.getContext('2d')!;
	for (const cell of iceGrid.cells) {
		const h = hash3(cell.cx, cell.cz, 7, 77);
		const stage = Math.min(4, Math.floor(k * (1.2 + 3.2 * near(cell) + h * 1.6)));
		if (stage <= 0) continue;
		const ox = (cell.cx - iceGrid.x0) * ICE_PX;
		const oy = (cell.cz - iceGrid.z0) * ICE_PX;
		const walks = crackWalks(Math.floor(h * 1e6));
		for (let w = 0; w < stage * 2; w++) {
			const px = walks[w];
			const n = Math.ceil((px.length * stage) / 4);
			for (let j = 0; j < n; j++) {
				const [x, y] = px[j];
				g.fillStyle = 'rgba(24,46,72,0.85)';
				g.fillRect(ox + x, oy + y, 1, 1);
				if (y > 0) {
					g.fillStyle = 'rgba(235,246,255,0.55)';
					g.fillRect(ox + x, oy + y - 1, 1, 1);
				}
			}
		}
	}
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return tex;
};
// вода в проломе: синие пиксели, у краёв темнее — видно толщину льда вокруг
const waterTexture = () => {
	const c = document.createElement('canvas');
	c.width = 16;
	c.height = 16;
	const g = c.getContext('2d')!;
	const rnd = mulberry32(31);
	for (let y = 0; y < 16; y++)
		for (let x = 0; x < 16; x++) {
			const edge = Math.min(x, y, 15 - x, 15 - y);
			const v = rnd();
			const k = edge === 0 ? 0.45 : edge === 1 ? 0.7 : 1;
			const r = Math.round((22 + v * 10) * k);
			const gg = Math.round((52 + v * 18) * k);
			const b = Math.round((104 + v * 30) * k);
			g.fillStyle = `rgb(${r},${gg},${b})`;
			g.fillRect(x, y, 1, 1);
		}
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return tex;
};
// какие блоки льда ломаются у каждого пролома и когда: сначала тот, на котором стоял, потом соседи
const breakCells = (holes: [number, number, number, number][]) => {
	const at = new Map<string, number>();
	for (const [x, z, t0, r] of holes) {
		const hx = Math.floor(x);
		const hz = Math.floor(z);
		for (let cx = hx - 2; cx <= hx + 2; cx++)
			for (let cz = hz - 2; cz <= hz + 2; cz++) {
				if (!inPond(cx + 0.5, cz + 0.5)) continue;
				const d = Math.hypot(cx + 0.5 - x, cz + 0.5 - z);
				const own = cx === hx && cz === hz;
				if (!own && d > r * (0.7 + 0.45 * hash3(cx, cz, 3, 91))) continue;
				const tb = t0 + (own ? 0 : 0.05 + d * 0.1 + hash3(cx, cz, 4, 92) * 0.06);
				const key = `${cx},${cz}`;
				at.set(key, Math.min(at.get(key) ?? Infinity, tb));
			}
	}
	return [...at.entries()].map(([k, tb]) => {
		const [cx, cz] = k.split(',').map(Number);
		return {cx, cz, tb};
	});
};
const SHARDS = 7;
const Ice3: React.FC<{t: number; crack: number; holes: [number, number, number, number][]}> = ({t, crack, holes}) => {
	const key = JSON.stringify(holes);
	const broken = useMemo(() => breakCells(holes), [key]); // eslint-disable-line react-hooks/exhaustive-deps
	const near = useMemo(() => {
		const hs = holes.map(([x, z]) => [x, z]);
		return (c: IceCell) => Math.max(0, ...hs.map(([x, z]) => 1 - Math.hypot(c.cx + 0.5 - x, c.cz + 0.5 - z) / 3.5));
	}, [key]); // eslint-disable-line react-hooks/exhaustive-deps
	// трещины растут ступенями, как стадии ломания блока
	const step = Math.round(Math.min(1, crack) * 8);
	const cracks = useMemo(() => new Map<number, THREE.Texture>(), [key]); // eslint-disable-line react-hooks/exhaustive-deps
	let tex = cracks.get(step);
	if (!tex && step > 0) cracks.set(step, (tex = crackTexture(step / 8, near)));
	const water = useMemo(() => new THREE.MeshBasicMaterial({map: waterTexture()}), []);
	const quad = useMemo(() => new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), []);
	// осколки льда при ломании блока
	const shards = useMemo(() => {
		const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial({color: '#cfe6ff'}), Math.max(1, broken.length * SHARDS));
		m.frustumCulled = false;
		const cols = ['#d8ecff', '#a9cdf0', '#eef7ff', '#8fb9e3'];
		for (let i = 0; i < m.count; i++) m.setColorAt(i, new THREE.Color(cols[i % cols.length]));
		return m;
	}, [broken]);
	useLayoutEffect(() => {
		const M = new THREE.Matrix4();
		const q = new THREE.Quaternion();
		const e = new THREE.Euler();
		const p = new THREE.Vector3();
		const s = new THREE.Vector3();
		broken.forEach((b, i) => {
			const rnd = mulberry32(b.cx * 73856093 + b.cz * 19349663);
			for (let j = 0; j < SHARDS; j++) {
				const vx = (rnd() - 0.5) * 1.6;
				const vz = (rnd() - 0.5) * 1.6;
				const vy = 1.2 + rnd() * 1.4;
				const size = 0.05 + rnd() * 0.06;
				const ox = 0.15 + rnd() * 0.7;
				const oz = 0.15 + rnd() * 0.7;
				const dt = t - b.tb;
				const y = vy * dt - 6 * dt * dt;
				const on = dt > 0 && y > -0.05;
				p.set(b.cx + ox + vx * dt, 0.05 + Math.max(0, y), b.cz + oz + vz * dt);
				e.set(dt * 9 * (j + 1), dt * 7, dt * 5);
				q.setFromEuler(e);
				s.setScalar(on ? size : 0);
				M.compose(p, q, s);
				shards.setMatrixAt(i * SHARDS + j, M);
			}
		});
		shards.instanceMatrix.needsUpdate = true;
	});
	return (
		<group>
			{tex ? (
				<mesh position={[iceGrid.x0 + iceGrid.nx / 2, 0.012, iceGrid.z0 + iceGrid.nz / 2]} rotation={[-Math.PI / 2, 0, 0]}>
					<planeGeometry args={[iceGrid.nx, iceGrid.nz]} />
					<meshBasicMaterial map={tex} transparent depthWrite={false} polygonOffset polygonOffsetFactor={-2} />
				</mesh>
			) : null}
			{broken.map((b, i) => (t >= b.tb ? <mesh key={i} geometry={quad} material={water} position={[b.cx + 0.5, 0.016, b.cz + 0.5]} /> : null))}
			<primitive object={shards} />
		</group>
	);
};

// ---------------------------------------------------------------- обломки от ТНТ
const DEBRIS = 140;
const BlastDebris: React.FC<{dt: number}> = ({dt}) => {
	const parts = useMemo(() => {
		const rnd = mulberry32(919);
		const cols = ['#5d7a3a', '#688642', '#f1efe8', '#2f4a63', '#36546e', '#8a8b8f', '#7c7d81', '#4a3322', '#b8322e', '#e9e9e9'];
		return Array.from({length: DEBRIS}, () => {
			const a = rnd() * Math.PI * 2;
			const up = 4 + rnd() * 12;
			const sp = 3 + rnd() * 9;
			return {
				v: new THREE.Vector3(Math.cos(a) * sp, up, Math.sin(a) * sp),
				p: new THREE.Vector3((rnd() - 0.5) * 3, rnd() * 3, (rnd() - 0.5) * 3),
				spin: new THREE.Vector3(rnd() * 8, rnd() * 8, rnd() * 8),
				size: 0.35 + rnd() * 0.6,
				col: cols[Math.floor(rnd() * cols.length)],
			};
		});
	}, []);
	const mesh = useMemo(() => {
		const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial(), DEBRIS);
		parts.forEach((p, i) => m.setColorAt(i, new THREE.Color(p.col)));
		m.frustumCulled = false;
		return m;
	}, [parts]);
	useLayoutEffect(() => {
		const M = new THREE.Matrix4();
		const q = new THREE.Quaternion();
		const e = new THREE.Euler();
		const pos = new THREE.Vector3();
		const sc = new THREE.Vector3();
		parts.forEach((p, i) => {
			// летит по параболе, падает и лежит
			const g = 22;
			const tl = (p.v.y + Math.sqrt(p.v.y * p.v.y + 2 * g * (BLAST.y + p.p.y))) / g;
			const s = Math.min(dt, tl);
			pos.copy(BLAST).add(p.p).addScaledVector(p.v, s);
			pos.y = Math.max(p.size / 2, BLAST.y + p.p.y + p.v.y * s - 0.5 * g * s * s);
			e.set(p.spin.x * s, p.spin.y * s, p.spin.z * s);
			q.setFromEuler(e);
			sc.setScalar(p.size);
			M.compose(pos, q, sc);
			mesh.setMatrixAt(i, M);
		});
		mesh.instanceMatrix.needsUpdate = true;
	});
	return <primitive object={mesh} />;
};

// ---------------------------------------------------------------- взрыв якоря
// Шар бело-фиолетового огня с вершины, холм разлетается блоками, вниз к спавну
// катится снежная волна. b — секунды (время сцены) после клика по якорю.
const HILL_DEBRIS = 320;
const DEBRIS_G = 20;
const DEBRIS_RANGE = 50; // дальше всего от якоря, м (до площади ~90)
const HillDebris: React.FC<{b: number}> = ({b}) => {
	const parts = useMemo(() => {
		const rnd = mulberry32(4242);
		const cols = ['#f4f7fb', '#e9eef5', '#7a5a3c', '#6a4c31', '#8a8b8f', '#77787c', '#1d1430', '#2a1d3f', '#f4f7fb'];
		// когда блок падает на землю (шаг по времени до касания)
		const landAt = (v: THREE.Vector3, p: THREE.Vector3, size: number) => {
			for (let s = 0.4; s < 8; s += 0.03) {
				const y = ANCHOR_AT.y + p.y + v.y * s - 0.5 * DEBRIS_G * s * s;
				if (y < groundY3(ANCHOR_AT.x + p.x + v.x * s, ANCHOR_AT.z + p.z + v.z * s, true) + size / 2) return s;
			}
			return 8;
		};
		return Array.from({length: HILL_DEBRIS}, () => {
			const a = rnd() * Math.PI * 2;
			const up = 6 + rnd() * 26;
			const sp = 4 + rnd() * 24;
			const v = new THREE.Vector3(Math.cos(a) * sp, up, Math.sin(a) * sp);
			const p = new THREE.Vector3((rnd() - 0.5) * 10, -rnd() * 6, (rnd() - 0.5) * 10);
			const spin = new THREE.Vector3(rnd() * 6, rnd() * 6, rnd() * 6);
			const size = 0.6 + rnd() * 1.4;
			const col = cols[Math.floor(rnd() * cols.length)];
			// падают на холм и вокруг, но не долетают до площади с людьми
			let land = landAt(v, p, size);
			for (let k = 0; k < 3 && sp * land > DEBRIS_RANGE; k++) {
				const f = DEBRIS_RANGE / (sp * land);
				v.x *= f;
				v.z *= f;
				land = landAt(v, p, size);
			}
			return {v, p, spin, size, col, land};
		});
	}, []);
	const mesh = useMemo(() => {
		const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial(), HILL_DEBRIS);
		parts.forEach((p, i) => m.setColorAt(i, new THREE.Color(p.col)));
		m.frustumCulled = false;
		return m;
	}, [parts]);
	useLayoutEffect(() => {
		const M = new THREE.Matrix4();
		const q = new THREE.Quaternion();
		const e = new THREE.Euler();
		const pos = new THREE.Vector3();
		const sc = new THREE.Vector3();
		parts.forEach((p, i) => {
			const s = Math.max(0, b);
			// после падения блок не едет дальше: короткий занос, потом рассыпается
			const after = Math.max(0, s - p.land);
			const go = Math.min(s, p.land) + (1 - Math.exp(-after * 4)) * 0.08;
			pos.copy(ANCHOR_AT).add(p.p).addScaledVector(p.v, go);
			pos.y = ANCHOR_AT.y + p.p.y + p.v.y * s - 0.5 * DEBRIS_G * s * s;
			const floor = groundY3(pos.x, pos.z, true) + p.size / 2;
			const left = Math.min(1, Math.max(0, 1 - (after - 0.6) / 1.0));
			if (after > 0) pos.y = floor - (1 - left) * p.size * 0.5;
			const spun = Math.min(s, p.land + 0.15);
			e.set(p.spin.x * spun, p.spin.y * spun, p.spin.z * spun);
			q.setFromEuler(e);
			sc.setScalar(b < 0 ? 0 : p.size * left);
			M.compose(pos, q, sc);
			mesh.setMatrixAt(i, M);
		});
		mesh.instanceMatrix.needsUpdate = true;
	});
	return <primitive object={mesh} />;
};
const Fireball: React.FC<{b: number}> = ({b}) => {
	const glow = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(170,80,255,0)', 128, 0.35), []);
	const core = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffffff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false}), []);
	const shell = useMemo(() => new THREE.MeshBasicMaterial({color: '#b04cff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide}), []);
	if (b < 0 || b > 4.5) return null;
	const r = 30 * (1 - Math.exp(-b * 1.8));
	const fade = b < 1.1 ? 1 : Math.max(0, 1 - (b - 1.1) / 3.2);
	const white = Math.max(0, 1 - b / 1.4);
	core.opacity = fade * (0.55 + 0.45 * white);
	core.color.setRGB(1, 0.85 + 0.15 * white, 1);
	shell.opacity = fade * 0.55;
	return (
		<group position={ANCHOR_AT}>
			<mesh material={core} scale={r * 0.62}>
				<sphereGeometry args={[1, 32, 16]} />
			</mesh>
			<mesh material={shell} scale={r}>
				<sphereGeometry args={[1, 32, 16]} />
			</mesh>
			<sprite scale={r * 4.5}>
				<spriteMaterial map={glow} transparent opacity={fade * 0.9} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
			</sprite>
			<pointLight color="#e6c8ff" intensity={900 * fade} distance={260} decay={1.2} />
		</group>
	);
};
// снежная волна: кольцо снежной пыли катится от холма во все стороны — клубы, а не стена:
// мягкие белые облака по фронту, задние бледнее, каждый клуб перекатывается и идёт по рельефу
const WAVE_PUFFS = 240;
const SnowWave: React.FC<{b: number}> = ({b}) => {
	const tex = useMemo(() => radialTexture('rgba(255,255,255,0.95)', 'rgba(240,246,255,0)', 64, 0.25), []);
	const puffs = useMemo(() => {
		const rnd = mulberry32(5150);
		return Array.from({length: WAVE_PUFFS}, (_, i) => ({
			a: (i / WAVE_PUFFS) * Math.PI * 2 + (rnd() - 0.5) * 0.04,
			back: rnd() * 8, // насколько клуб отстаёт от фронта
			up: rnd(),
			s: 0.7 + rnd() * 0.6,
			ph: rnd() * Math.PI * 2,
			col: rnd() < 0.5 ? '#ffffff' : '#e6edf7',
		}));
	}, []);
	if (b < 0.25 || b > 9) return null;
	const R = 6 + 24 * (b - 0.25);
	const h = Math.max(1.2, 9 - b * 0.9);
	const k = Math.min(1, (b - 0.25) * 3) * Math.min(1, Math.max(0, 1 - (b - 5.5) / 3.5));
	return (
		<group>
			{puffs.map((p, i) => {
				const r = Math.max(2, R - p.back * Math.min(1, R / 24));
				const x = HILL.x + Math.sin(p.a) * r;
				const z = HILL.z + Math.cos(p.a) * r;
				const roll = Math.sin(b * 2.2 + p.ph);
				const size = (3 + h * 0.9) * p.s * (1 + 0.15 * roll);
				const y = groundY3(x, z, true) + size * 0.3 + p.up * h * 0.55;
				return (
					<sprite key={i} position={[x, y, z]} scale={size}>
						<spriteMaterial map={tex} color={p.col} transparent opacity={k * 0.5 * (1 - p.back / 12)} depthWrite={false} />
					</sprite>
				);
			})}
		</group>
	);
};
// дым над воронкой: столб серых клубов
const SMOKE = 14;
const Smoke: React.FC<{t: number; k: number}> = ({t, k}) => {
	const tex = useMemo(() => radialTexture('rgba(70,66,70,0.9)', 'rgba(70,66,70,0)', 64, 0.1), []);
	return (
		<group position={[HILL.x + 0.5, HILL_TOP.y - CRATER.depth + 2, HILL.z + 0.5]}>
			{Array.from({length: SMOKE}, (_, i) => {
				const u = (t * 0.06 + i / SMOKE) % 1;
				return (
					<sprite key={i} position={[Math.sin(i * 2.3 + u * 3) * (1 + 4 * u), u * 40, Math.cos(i * 1.7) * (1 + 3 * u)]} scale={6 + 18 * u}>
						<spriteMaterial map={tex} transparent opacity={k * 0.55 * Math.sin(Math.PI * u)} depthWrite={false} />
					</sprite>
				);
			})}
		</group>
	);
};

// ---------------------------------------------------------------- небо и погода
const ashTexture = () => {
	const c = document.createElement('canvas');
	c.width = 16;
	c.height = 16;
	const g = c.getContext('2d')!;
	g.fillStyle = 'rgba(70,66,64,1)';
	g.fillRect(5, 5, 6, 6);
	g.fillStyle = 'rgba(110,104,100,1)';
	g.fillRect(6, 6, 3, 3);
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	return tex;
};

export const P3Extras: React.FC<{t: number; state: Spawn3State; assets: WarAssets; cam: THREE.Vector3}> = ({t, state, assets, cam}) => {
	const ash = useMemo(ashTexture, []);
	const tint = useMemo(() => new THREE.MeshBasicMaterial({side: THREE.BackSide, transparent: true, depthWrite: false, fog: false}), []);
	const dark = state.dark ?? 0;
	const red = state.red ?? 0;
	const dawn = state.dawn ?? 0;
	tint.color.setRGB(0.05 + 0.5 * red + 1.0 * dawn, 0.03 + 0.05 * red + 0.55 * dawn, 0.08 + 0.1 * red + 0.25 * dawn);
	tint.opacity = Math.min(0.85, dark * 0.7 + red * 0.3 + dawn * 0.25);
	const boomed = (state.boom ?? -1) >= 0.35;
	return (
		<group>
			{tint.opacity > 0.005 ? (
				<mesh material={tint} renderOrder={-9}>
					<sphereGeometry args={[470, 24, 12]} />
				</mesh>
			) : null}
			<Pc3 t={t} k={state.pc ?? 0} crown={state.crown ?? 0} assets={assets} />
			<Bell3 t={t} rings={state.bell ?? []} />
			{state.anchor !== undefined && !boomed ? <Anchor3 t={t} charges={state.anchor} at={state.anchorAt ?? ANCHOR_AT} /> : null}
			{(state.boom ?? -1) >= 0 ? (
				<>
					<Fireball b={state.boom!} />
					<HillDebris b={state.boom!} />
					<SnowWave b={state.boom!} />
				</>
			) : null}
			{(state.smoke ?? 0) > 0 ? <Smoke t={t} k={state.smoke!} /> : null}
			<Ice3 t={t} crack={state.crack ?? 0} holes={state.holes ?? []} />
			{(state.blast ?? -1) >= 0 ? <BlastDebris dt={state.blast!} /> : null}
			<PlazaRift t={t} open={state.rift ?? 0} spin={state.riftSpin ?? 0} assets={assets} cam={cam} />
			{(state.snow ?? 0) > 0 ? <Snowfall t={t} cam={cam} amount={state.snow!} tex={assets.flake} /> : null}
			{(state.ash ?? 0) > 0 ? <Snowfall t={t * 0.7 + 13} cam={cam} amount={state.ash!} tex={ash} /> : null}
			{dawn > 0.01 ? (
				<sprite position={[200, -20 + 120 * dawn, 260]} scale={80}>
					<spriteMaterial map={assets.sun} fog={false} depthWrite={false} blending={THREE.AdditiveBlending} transparent opacity={dawn} />
				</sprite>
			) : null}
		</group>
	);
};
