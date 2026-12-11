import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {mulberry32} from '../../lib/rng';
import {PcBody} from '../../dance/Pc';
import {radialTexture} from '../../dance/textures';
import type {WarAssets} from '../assets';
import {Snowfall} from '../Battlefield';
import {animFrame} from '../blocks';
import {RIFT, RIFT_ROWS, Rift, RiftLights} from '../Rift';
import {makeCrownScreen} from '../film/fx';
import {p3tex} from './p3tex';
import {ANCHOR_AT, BELL, BLAST, CRATER, HILL, HILL_TOP, PC3, PC3_K, POND, groundY3} from './world3';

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
const crackTexture = () => {
	const c = document.createElement('canvas');
	c.width = 512;
	c.height = 384;
	const g = c.getContext('2d')!;
	const rnd = mulberry32(77);
	// трещины только на льду: эллипс пруда во весь холст
	g.beginPath();
	g.ellipse(256, 192, 250, 186, 0, 0, Math.PI * 2);
	g.clip();
	g.strokeStyle = 'rgba(40,70,100,0.9)';
	g.lineCap = 'round';
	// несколько центров, от каждого — ломаные лучи с ветками
	const ray = (x: number, y: number, a: number, len: number, w: number, depth: number) => {
		g.lineWidth = w;
		g.beginPath();
		g.moveTo(x, y);
		let px = x;
		let py = y;
		const n = 6 + Math.floor(rnd() * 5);
		for (let i = 0; i < n; i++) {
			a += (rnd() - 0.5) * 0.9;
			px += (Math.cos(a) * len) / n;
			py += (Math.sin(a) * len) / n;
			g.lineTo(px, py);
			if (depth < 2 && rnd() < 0.25) {
				g.stroke();
				ray(px, py, a + (rnd() < 0.5 ? 1 : -1) * (0.6 + rnd() * 0.6), len * 0.45, w * 0.6, depth + 1);
				g.lineWidth = w;
				g.beginPath();
				g.moveTo(px, py);
			}
		}
		g.stroke();
	};
	for (const [x, y] of [
		[180, 170],
		[330, 210],
		[260, 120],
	]) {
		const m = 7 + Math.floor(rnd() * 4);
		for (let i = 0; i < m; i++) ray(x, y, (i / m) * Math.PI * 2 + rnd() * 0.4, 120 + rnd() * 120, 2.4, 0);
	}
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	return tex;
};
const Ice3: React.FC<{t: number; crack: number; holes: [number, number, number, number][]}> = ({t, crack, holes}) => {
	const tex = useMemo(crackTexture, []);
	const water = useMemo(() => new THREE.MeshBasicMaterial({color: '#0f2a3e'}), []);
	const disc = useMemo(() => new THREE.CircleGeometry(1, 20), []);
	return (
		<group>
			{crack > 0.001 ? (
				<mesh position={[POND.x, 0.012, POND.z]} rotation={[-Math.PI / 2, 0, 0]}>
					<planeGeometry args={[POND.rx * 2, POND.rz * 2]} />
					<meshBasicMaterial map={tex} transparent opacity={Math.min(1, crack)} depthWrite={false} polygonOffset polygonOffsetFactor={-2} />
				</mesh>
			) : null}
			{holes.map(([x, z, t0, r], i) => {
				const k = t < t0 ? 0 : Math.min(1, (t - t0) / 0.18);
				if (k <= 0) return null;
				return <mesh key={i} geometry={disc} material={water} position={[x, 0.016, z]} rotation={[-Math.PI / 2, 0, i * 0.7]} scale={[r * k, r * k * 0.8, 1]} />;
			})}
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
