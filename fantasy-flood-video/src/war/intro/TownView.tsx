import React, {useMemo} from 'react';
import * as THREE from 'three';
import {hash3} from '../../lib/rng';
import {Aurora} from '../../dance/Aurora';
import type {WarAssets} from '../assets';
import {Backdrop} from '../Backdrop';
import {CURTAINS, Snowfall, skyFragment, skyVertex} from '../Battlefield';
import {animFrame, type Atlas, type Faces, type TexName} from '../blocks';
import {K} from '../rig';
import {MUG_BASE} from './art';
import {DOORS, LIGHTS, SPOTS, STREET_LAMPS, TOWN_EXT, buildProps, buildTown, lampLantern, townGround, type PropBox} from './town';

// Городок ночью: мир из блоков, мебель, двери, лампы, камин в баре, монитор
// Зако с роликом и телефоны героев (экран загорается, телефон вибрирует).

export type PhoneId = 'me' | 'zako' | 'dead';
export type TownState = {
	lights?: string[]; // какие лампы горят (по умолчанию все)
	doors?: Record<string, number>; // насколько открыта дверь, 0…1
	phones?: Partial<Record<PhoneId, number>>; // звонок: 0 — тёмный экран, 1 — горит и вибрирует; нет ключа — телефона на месте нет
	night?: number; // сила лунного света (в комнатах меньше)
	snow?: number;
	mugs?: number; // сколько кружек на столе героев (0…4)
	video?: boolean; // ролик на мониторе Зако идёт
};

// ------------------------------------------------------------------ мебель: коробки в атласе
const SHADE = {top: 1, bottom: 0.55, x: 0.72, z: 0.86};
const propGeometry = (list: PropBox[], atlas: Atlas) => {
	const pos: number[] = [];
	const nor: number[] = [];
	const uv: number[] = [];
	const col: number[] = [];
	const glw: number[] = [];
	const idx: number[] = [];
	const A = atlas.size;
	for (const b of list) {
		const f: Faces = typeof b.tex === 'string' ? {top: b.tex, side: b.tex, bottom: b.tex} : b.tex;
		const [x0, y0, z0] = b.a;
		const [x1, y1, z1] = b.b;
		// доля текстуры по оси: короткие куски — своя часть блока, длинные — растянуто
		const frac = (v: number, a: number, c: number) => (c - a <= 1.001 ? v - Math.floor(a + 1e-6) : (v - a) / (c - a));
		const quad = (pts: number[][], n: number[], tex: TexName, uvs: [number, number][], shade: number) => {
			const [tx, ty] = atlas.tile[tex];
			const base = pos.length / 3;
			pts.forEach((p, i) => {
				pos.push(p[0], p[1], p[2]);
				nor.push(n[0], n[1], n[2]);
				const e = 0.002;
				const u = Math.min(1 - e, Math.max(e, uvs[i][0]));
				const v = Math.min(1 - e, Math.max(e, uvs[i][1]));
				uv.push((tx + u * 16) / A, 1 - (ty + v * 16) / A);
				const s = b.glow ? 1 : shade;
				col.push(s, s, s);
				glw.push(b.glow ? 1 : 0);
			});
			idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
		};
		const fx = (v: number) => frac(v, x0, x1);
		const fy = (v: number) => 1 - frac(v, y0, y1);
		const fz = (v: number) => frac(v, z0, z1);
		// верх и низ
		quad(
			[
				[x0, y1, z1],
				[x1, y1, z1],
				[x1, y1, z0],
				[x0, y1, z0],
			],
			[0, 1, 0],
			f.top,
			[
				[fx(x0), fz(z1)],
				[fx(x1), fz(z1)],
				[fx(x1), fz(z0)],
				[fx(x0), fz(z0)],
			],
			SHADE.top,
		);
		quad(
			[
				[x0, y0, z0],
				[x1, y0, z0],
				[x1, y0, z1],
				[x0, y0, z1],
			],
			[0, -1, 0],
			f.bottom,
			[
				[fx(x0), fz(z0)],
				[fx(x1), fz(z0)],
				[fx(x1), fz(z1)],
				[fx(x0), fz(z1)],
			],
			SHADE.bottom,
		);
		// бока: +x, -x, +z, -z (низ-лево, низ-право, верх-право, верх-лево)
		quad(
			[
				[x1, y0, z1],
				[x1, y0, z0],
				[x1, y1, z0],
				[x1, y1, z1],
			],
			[1, 0, 0],
			f.side,
			[
				[fz(z1), fy(y0)],
				[fz(z0), fy(y0)],
				[fz(z0), fy(y1)],
				[fz(z1), fy(y1)],
			],
			SHADE.x,
		);
		quad(
			[
				[x0, y0, z0],
				[x0, y0, z1],
				[x0, y1, z1],
				[x0, y1, z0],
			],
			[-1, 0, 0],
			f.side,
			[
				[fz(z0), fy(y0)],
				[fz(z1), fy(y0)],
				[fz(z1), fy(y1)],
				[fz(z0), fy(y1)],
			],
			SHADE.x,
		);
		quad(
			[
				[x0, y0, z1],
				[x1, y0, z1],
				[x1, y1, z1],
				[x0, y1, z1],
			],
			[0, 0, 1],
			f.side,
			[
				[fx(x0), fy(y0)],
				[fx(x1), fy(y0)],
				[fx(x1), fy(y1)],
				[fx(x0), fy(y1)],
			],
			SHADE.z,
		);
		quad(
			[
				[x1, y0, z0],
				[x0, y0, z0],
				[x0, y1, z0],
				[x1, y1, z0],
			],
			[0, 0, -1],
			f.side,
			[
				[fx(x1), fy(y0)],
				[fx(x0), fy(y0)],
				[fx(x0), fy(y1)],
				[fx(x1), fy(y1)],
			],
			SHADE.z,
		);
	}
	const geo = new THREE.BufferGeometry();
	geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
	geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
	geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
	geo.setAttribute('glow', new THREE.Float32BufferAttribute(glw, 1));
	geo.setIndex(idx);
	geo.computeBoundingSphere();
	return geo;
};

// материал блоков (как у поля): свет плюс самосвечение фонарей и окон
const voxelMat = (atlas: Atlas) => {
	const m = new THREE.MeshLambertMaterial({map: atlas.tex, vertexColors: true, alphaTest: 0.5, side: THREE.FrontSide});
	m.onBeforeCompile = (sh) => {
		sh.vertexShader = sh.vertexShader
			.replace('#include <common>', '#include <common>\nattribute float glow;\nvarying float vGlow;')
			.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = glow;');
		sh.fragmentShader = sh.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying float vGlow;')
			.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vGlow * 0.8;');
	};
	m.customProgramCacheKey = () => 'voxel-glow';
	return m;
};

// ------------------------------------------------------------------ ролик на мониторе Зако
// Обычный видеоплеер без надписей и логотипов: в кадре мир из блоков, по нему
// бегает игрок, внизу полоса прокрутки.
const makeVideo = () => {
	const c = document.createElement('canvas');
	c.width = 192;
	c.height = 108;
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	const g = c.getContext('2d')!;
	const draw = (t: number, on: boolean) => {
		g.fillStyle = '#0f0f12';
		g.fillRect(0, 0, 192, 108);
		if (!on) {
			tex.needsUpdate = true;
			return;
		}
		// окно плеера
		const X = 6;
		const Y = 6;
		const W = 180;
		const H = 88;
		const sky = g.createLinearGradient(0, Y, 0, Y + H);
		sky.addColorStop(0, '#5f9cff');
		sky.addColorStop(1, '#b8d6ff');
		g.fillStyle = sky;
		g.fillRect(X, Y, W, H);
		// облака плывут
		g.fillStyle = '#ffffff';
		for (let i = 0; i < 4; i++) {
			const cx = X + ((((i * 61 - t * 6) % (W + 40)) + W + 40) % (W + 40)) - 20;
			g.fillRect(cx, Y + 8 + (i % 2) * 9, 26, 6);
		}
		// холмы из блоков, камера едет вправо
		const scroll = t * 22;
		for (let i = -1; i < W / 8 + 2; i++) {
			const col = Math.floor(scroll / 8) + i;
			const hgt = 3 + Math.floor(hash3(col, 1, 2, 3) * 3 + Math.sin(col * 0.4) * 1.5);
			const x = X + i * 8 - (scroll % 8);
			for (let k = 0; k < hgt; k++) {
				const y = Y + H - (k + 1) * 8;
				g.fillStyle = k === hgt - 1 ? '#5aa83a' : k === hgt - 2 ? '#7a5534' : '#8a8a8a';
				g.fillRect(Math.max(X, x), y, Math.min(8, X + W - x), 8);
			}
			// ёлки
			if (hash3(col, 5, 6, 7) > 0.8 && x > X && x < X + W - 8) {
				const base = Y + H - hgt * 8;
				g.fillStyle = '#6b4a2b';
				g.fillRect(x + 3, base - 12, 3, 12);
				g.fillStyle = '#2f7a32';
				g.fillRect(x - 2, base - 22, 13, 11);
			}
		}
		// игрок прыгает по холмам
		const px = X + 70;
		const jump = Math.abs(Math.sin(t * 3.2)) * 10;
		const py = Y + H - 5 * 8 - 16 - jump;
		g.fillStyle = '#3a6ed8';
		g.fillRect(px, py + 6, 6, 6);
		g.fillStyle = '#e0b48c';
		g.fillRect(px, py, 6, 6);
		g.fillStyle = '#2a2a6a';
		g.fillRect(px, py + 12, 6, 5);
		// полоса прокрутки
		g.fillStyle = '#3a3a40';
		g.fillRect(X, Y + H + 5, W, 3);
		const k = 0.18 + ((t * 0.01) % 0.8);
		g.fillStyle = '#ff2d2d';
		g.fillRect(X, Y + H + 5, W * k, 3);
		g.beginPath();
		g.arc(X + W * k, Y + H + 6.5, 3, 0, Math.PI * 2);
		g.fill();
		tex.needsUpdate = true;
	};
	return {tex, draw};
};

// ------------------------------------------------------------------ экран телефона: входящий звонок
// Лицо Нефора (передняя сторона головы со скина), зелёная и красная кнопки.
const makePhoneScreen = (skin: THREE.Texture | undefined) => {
	const c = document.createElement('canvas');
	c.width = 32;
	c.height = 64;
	const g = c.getContext('2d')!;
	g.imageSmoothingEnabled = false;
	const bg = g.createLinearGradient(0, 0, 0, 64);
	bg.addColorStop(0, '#1d3557');
	bg.addColorStop(1, '#0b1220');
	g.fillStyle = bg;
	g.fillRect(0, 0, 32, 64);
	const img = skin?.image as CanvasImageSource | undefined;
	if (img) {
		g.fillStyle = '#ffffff';
		g.fillRect(7, 9, 18, 18);
		g.drawImage(img, 8, 8, 8, 8, 8, 10, 16, 16);
		g.drawImage(img, 40, 8, 8, 8, 8, 10, 16, 16);
	}
	g.fillStyle = '#2fd15a';
	g.fillRect(4, 48, 9, 9);
	g.fillStyle = '#ff3b3b';
	g.fillRect(19, 48, 9, 9);
	g.fillStyle = '#ffffff';
	g.fillRect(6, 52, 5, 1);
	g.fillRect(21, 52, 5, 1);
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return tex;
};

const PHONE_SPOTS: Record<PhoneId, {p: THREE.Vector3; rot: number}> = {me: {p: SPOTS.nightstand, rot: 0.3}, zako: {p: SPOTS.zakoPhone, rot: -0.2}, dead: {p: SPOTS.deadPhone, rot: 0.5}};

const Phone: React.FC<{at: {p: THREE.Vector3; rot: number}; ring: number; t: number; screen: THREE.Texture}> = ({at, ring, t, screen}) => {
	// вибрация: мелкая дрожь, пока звонит
	const buzz = ring > 0.5 && Math.sin(t * 9) > -0.2 ? 1 : 0;
	const jx = buzz * Math.sin(t * 160) * 0.012;
	const jz = buzz * Math.cos(t * 137) * 0.01;
	const rot = at.rot + buzz * Math.sin(t * 90) * 0.03;
	return (
		<group position={[at.p.x + jx, at.p.y, at.p.z + jz]} rotation={[0, rot, 0]}>
			<mesh position={[0, 0.025, 0]}>
				<boxGeometry args={[0.3, 0.05, 0.58]} />
				<meshLambertMaterial color="#1b1c22" />
			</mesh>
			<mesh position={[0, 0.052, 0]} rotation={[-Math.PI / 2, 0, 0]}>
				<planeGeometry args={[0.26, 0.52]} />
				{ring > 0.01 ? <meshBasicMaterial map={screen} toneMapped={false} color={new THREE.Color(ring, ring, ring)} /> : <meshLambertMaterial color="#07080b" />}
			</mesh>
			<pointLight position={[0, 0.25, 0]} color="#8fc4ff" intensity={1.6 * ring} distance={2.5} decay={1.6} />
		</group>
	);
};

// мягкое пятно света: ореол у фонаря и тёплый круг на снегу под ним (без лишних источников света)
const glowTexture = () => {
	const c = document.createElement('canvas');
	c.width = c.height = 64;
	const g = c.getContext('2d')!;
	const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
	r.addColorStop(0, 'rgba(255,255,255,1)');
	r.addColorStop(0.25, 'rgba(255,255,255,0.55)');
	r.addColorStop(0.6, 'rgba(255,255,255,0.15)');
	r.addColorStop(1, 'rgba(255,255,255,0)');
	g.fillStyle = r;
	g.fillRect(0, 0, 64, 64);
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = THREE.SRGBColorSpace;
	return t;
};

const StreetGlow: React.FC<{t: number}> = ({t}) => {
	const tex = useMemo(glowTexture, []);
	const halo = useMemo(() => new THREE.SpriteMaterial({map: tex, color: '#ffb35c', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}), [tex]);
	const pool = useMemo(
		() => new THREE.MeshBasicMaterial({map: tex, color: '#ff9a48', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.3, polygonOffset: true, polygonOffsetFactor: -4}),
		[tex],
	);
	halo.opacity = 0.75 + 0.08 * Math.sin(t * 9.1) * Math.sin(t * 5.3);
	return (
		<group>
			{STREET_LAMPS.map((l, i) => {
				const c = lampLantern(l);
				return (
					<group key={i}>
						<sprite material={halo} position={c} scale={2.3} />
						<mesh material={pool} position={[c.x, townGround(c.x, c.z) + 0.04, c.z]} rotation={[-Math.PI / 2, 0, 0]}>
							<planeGeometry args={[5.5, 5.5]} />
						</mesh>
					</group>
				);
			})}
		</group>
	);
};

// ------------------------------------------------------------------ сцена
export const Town: React.FC<{t: number; assets: WarAssets; state: TownState; cam: THREE.Vector3}> = ({t, assets, state, cam}) => {
	const geo = useMemo(() => buildTown().build(assets.atlas), [assets.atlas]);
	const props = useMemo(() => propGeometry(buildProps(), assets.atlas), [assets.atlas]);
	const mat = useMemo(() => voxelMat(assets.atlas), [assets.atlas]);
	const doorGeo = useMemo(
		() =>
			propGeometry(
				[
					{a: [0, 0, -0.09], b: [1, 1.5, 0.09], tex: {top: 'spruce_planks', side: 'spruce_door_bottom', bottom: 'spruce_planks'}},
					{a: [0, 1.5, -0.09], b: [1, 3, 0.09], tex: {top: 'spruce_planks', side: 'spruce_door_top', bottom: 'spruce_planks'}},
				],
				assets.atlas,
			),
		[assets.atlas],
	);
	const lanternGeo = useMemo(
		() =>
			propGeometry(
				[
					{a: [-0.19, -0.22, -0.19], b: [0.19, 0.2, 0.19], tex: {top: 'lantern_top', side: 'lantern_side', bottom: 'lantern_top'}, glow: true},
					{a: [-0.03, 0.2, -0.03], b: [0.03, 1.8, 0.03], tex: 'blackstone'},
				],
				assets.atlas,
			),
		[assets.atlas],
	);
	const plateGeo = useMemo(() => propGeometry([{a: [-0.42, 0, -0.32], b: [0.42, 0.05, 0.32], tex: 'smooth_stone'}], assets.atlas), [assets.atlas]);
	const skyMat = useMemo(
		() =>
			new THREE.ShaderMaterial({
				vertexShader: skyVertex,
				fragmentShader: skyFragment,
				uniforms: {uDawn: {value: 0}, uRift: {value: 0}, uRed: {value: 0}},
				side: THREE.BackSide,
				depthWrite: false,
				fog: false,
			}),
		[],
	);
	const fireMat = useMemo(() => new THREE.MeshBasicMaterial({map: assets.fireTex, transparent: true, alphaTest: 0.1, side: THREE.DoubleSide, depthWrite: false, toneMapped: false}), [assets.fireTex]);
	const itemMat = useMemo(() => new THREE.MeshLambertMaterial({vertexColors: true}), []);
	const video = useMemo(() => makeVideo(), []);
	const screen = useMemo(() => makePhoneScreen(assets.skins['dance/friends/nefor.png']), [assets.skins]);
	video.draw(t, state.video ?? true);
	animFrame(assets.fireTex, 8, t);
	const on = (id: string) => !state.lights || state.lights.includes(id);
	const flick = (i: number) => 0.85 + 0.15 * Math.sin(t * 11 + i * 2.1) * Math.sin(t * 7.3 + i);
	const night = state.night ?? 1;
	const T = SPOTS.barTable;
	const seats = SPOTS.barSeats;
	const mugAt = [seats.n, seats.e, seats.s, seats.w].map((s) => s.clone().lerp(T, 0.62));
	const mug = assets.items.mug;
	return (
		<group>
			<hemisphereLight args={['#7f9cff', '#202838', 0.55 * night * Math.PI]} />
			<directionalLight position={[-30, 60, 40]} intensity={0.85 * night * Math.PI} color="#c4d4ff" />
			<fogExp2 attach="fog" args={[new THREE.Color('#121c33'), 0.0075]} />
			<mesh material={skyMat} renderOrder={-10} frustumCulled={false}>
				<sphereGeometry args={[480, 32, 16]} />
			</mesh>
			<sprite position={[-160, 210, 330]} scale={58}>
				<spriteMaterial map={assets.moon} fog={false} depthWrite={false} transparent blending={THREE.AdditiveBlending} />
			</sprite>
			<Aurora t={t} curtains={CURTAINS} dim={0.7} red={0} />
			<mesh geometry={geo} material={mat} />
			<mesh geometry={props} material={mat} />
			<Backdrop assets={assets} near={TOWN_EXT} groundHeight={townGround} dawn={0} red={0} />
			{DOORS.map((d) => {
				const k = state.doors?.[d.id] ?? 0;
				return <mesh key={d.id} geometry={doorGeo} material={mat} position={d.hinge} rotation={[0, d.face + d.dir * k * 1.75, 0]} />;
			})}
			{/* лампы в баре висят на цепях */}
			{LIGHTS.filter((l) => l.id.startsWith('bar_')).map((l) => (
				<mesh key={l.id} geometry={lanternGeo} material={mat} position={l.p} />
			))}
			{/* число ламп не меняется (иначе шейдеры пересобираются): выключенная — с нулевой силой */}
			{LIGHTS.map((l, i) => (
				<pointLight key={l.id} position={l.p} color={l.color} intensity={on(l.id) ? l.i * (l.id.startsWith('bar') || l.id === 'street' ? flick(i) : 1) : 0} distance={l.d} decay={1.5} />
			))}
			<StreetGlow t={t} />
			{/* камин */}
			<group position={SPOTS.fire}>
				{[0, Math.PI / 2].map((r) => (
					<mesh key={r} material={fireMat} rotation={[0, r + Math.PI / 4, 0]} position={[0, 0.55, 0]}>
						<planeGeometry args={[1.1, 1.1]} />
					</mesh>
				))}
				<pointLight position={[0.9, 1.0, 0]} color="#ff8a3a" intensity={on('bar_a') ? 10 * flick(7) : 0} distance={9} decay={1.5} />
			</group>
			{/* монитор Зако: рамка, подставка, экран с роликом; холодный свет на лицо */}
			<group position={SPOTS.monitor} rotation={[0, Math.PI, 0]}>
				<mesh position={[0, 0, -0.04]}>
					<boxGeometry args={[1.42, 0.86, 0.06]} />
					<meshLambertMaterial color="#141418" />
				</mesh>
				<mesh position={[0, -0.6, -0.08]}>
					<boxGeometry args={[0.12, 0.42, 0.08]} />
					<meshLambertMaterial color="#141418" />
				</mesh>
				<mesh position={[0, -0.74, -0.1]}>
					<boxGeometry args={[0.5, 0.04, 0.3]} />
					<meshLambertMaterial color="#141418" />
				</mesh>
				<mesh position={[0, 0, -0.005]}>
					<planeGeometry args={[1.32, 0.76]} />
					<meshBasicMaterial map={video.tex} toneMapped={false} />
				</mesh>
				<pointLight position={[0, 0, 0.9]} color="#9cc8ff" intensity={(state.video ?? true) && on('zako_lamp') ? 3.2 : 0} distance={5} decay={1.4} />
			</group>
			{/* клавиатура */}
			<mesh position={[SPOTS.monitor.x, 1.02, 13.25]}>
				<boxGeometry args={[0.9, 0.04, 0.3]} />
				<meshLambertMaterial color="#1e1f26" />
			</mesh>
			{/* ужин Дедлонели: тарелка, хлеб, яблоко, картошка */}
			<group position={SPOTS.deadPlate}>
				<mesh geometry={plateGeo} material={mat} />
				{(
					[
						// не внахлёст и на разной высоте: плоские спрайты не мерцают друг в друге
						['bread', -0.2, -0.02, 0.4, 0.07],
						['apple', 0.24, 0.13, -0.3, 0.095],
						['baked_potato', 0.17, -0.17, 1.2, 0.12],
					] as const
				).map(([f, x, z, r, y]) => (
					<mesh key={f} geometry={assets.food[f].geo} material={itemMat} position={[x, y, z]} rotation={[-Math.PI / 2, 0, r]} scale={K * 0.62} />
				))}
			</group>
			{/* кружки на столе героев */}
			{mug
				? mugAt.slice(0, state.mugs ?? 0).map((p, i) => <mesh key={i} geometry={mug.geo} material={itemMat} position={[p.x, 1.0 + MUG_BASE * K, p.z]} rotation={[0, i * 1.3, 0]} scale={K} />)
				: null}
			{/* кружки на других столах и на стойке */}
			{mug
				? [
						[-5.7, -7.3],
						[-5.2, -7.8],
						[6.4, -9.3],
						[-3, -13.4],
						[2.6, -13.5],
					].map(([x, z], i) => <mesh key={`m${i}`} geometry={mug.geo} material={itemMat} position={[x, (z < -13 ? 1.14 : 1.0) + MUG_BASE * K, z]} rotation={[0, i * 2.1, 0]} scale={K} />)
				: null}
			{(Object.keys(PHONE_SPOTS) as PhoneId[]).map((id) =>
				state.phones && id in state.phones ? <Phone key={id} at={PHONE_SPOTS[id]} ring={state.phones[id] ?? 0} t={t} screen={screen} /> : <pointLight key={id} intensity={0} />,
			)}
			<Snowfall t={t} cam={cam} amount={state.snow ?? 0.6} tex={assets.flake} />
		</group>
	);
};
