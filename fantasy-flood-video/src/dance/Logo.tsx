import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {mulberry32} from '../lib/rng';
import {radialTexture} from './textures';
import {PC_FROM, PC_TO, easeInOut, easeOut, kickPulse} from './timeline';
import {PC_POS, PC_SIZE} from './Pc';

// 3D-логотип HolyWorld: взрыв и буквы HW — два объёмных слоя друг перед другом.
// Когда появляется ПК, логотип рассыпается на кубики, и из них собирается ПК;
// когда ПК исчезает — наоборот.

export const LOGO_POS = new THREE.Vector3(0, 4.75, -8.6);
export const LOGO_W = 7.4;

// Тайминг превращения (сек от начала смены)
const BURST = 0.45; // кубики разлетаются
const FLY = 1.05; // кубики летят к новой форме
export const MORPH_LEN = BURST + FLY;
export const SHOW_NEW_AT = BURST + FLY - 0.12;

export type LogoAssets = {logo: THREE.Texture; letters: THREE.Texture};

const Extruded: React.FC<{
	map: THREE.Texture;
	w: number;
	h: number;
	layers: number;
	step: number;
	side: string;
	brightness: number;
}> = ({map, w, h, layers, step, side, brightness}) => {
	const sideMat = useMemo(
		() => new THREE.MeshBasicMaterial({map, color: side, alphaTest: 0.5, side: THREE.DoubleSide, fog: false}),
		[map, side],
	);
	const faceMat = useMemo(
		() => new THREE.MeshBasicMaterial({map, transparent: true, depthWrite: false, toneMapped: false, fog: false}),
		[map],
	);
	faceMat.color.setScalar(brightness);
	sideMat.color.set(side).multiplyScalar(brightness);
	return (
		<group>
			{Array.from({length: layers}, (_, i) => (
				<mesh key={i} position={[0, 0, -(i + 1) * step]} material={sideMat}>
					<planeGeometry args={[w, h]} />
				</mesh>
			))}
			<mesh material={faceMat} renderOrder={2}>
				<planeGeometry args={[w, h]} />
			</mesh>
		</group>
	);
};

// Состояние логотипа во времени: видимость и «заряд» перед распадом
export const logoState = (t: number) => {
	const out = t >= PC_FROM && t < PC_TO + SHOW_NEW_AT;
	const charge = Math.max(0, 1 - Math.abs(t - PC_FROM + 0.18) / 0.18);
	const back = Math.max(0, Math.min(1, (t - PC_TO - SHOW_NEW_AT) / 0.25));
	return {visible: !out, charge, popIn: t >= PC_TO ? back : 1};
};

export const HwLogo: React.FC<{t: number; assets: LogoAssets; dim: number}> = ({t, assets, dim}) => {
	const img = assets.logo.image as {width: number; height: number};
	const h = (LOGO_W * img.height) / img.width;
	const glow = useMemo(() => radialTexture('rgba(255,150,60,1)', 'rgba(255,90,20,0)', 128, 0.3), []);
	const st = logoState(t);
	if (!st.visible) return null;
	const k = kickPulse(t);
	const pop = st.popIn < 1 ? 0.6 + 0.4 * easeOut(st.popIn) + Math.sin(st.popIn * Math.PI) * 0.08 : 1;
	const shake = st.charge * 0.08;
	const scale = (1 + k * 0.035) * pop;
	return (
		<group
			position={[LOGO_POS.x + Math.sin(t * 47) * shake, LOGO_POS.y + Math.sin(t * 1.1) * 0.14, LOGO_POS.z]}
			rotation={[Math.sin(t * 0.7) * 0.05, Math.sin(t * 0.55) * 0.2, Math.sin(t * 0.9) * 0.03]}
			scale={scale}
		>
			<mesh position={[0, 0, -1.2]}>
				<planeGeometry args={[LOGO_W * 2.1, h * 2.1]} />
				<meshBasicMaterial
					map={glow}
					transparent
					opacity={(0.55 + k * 0.35 + st.charge) * dim}
					blending={THREE.AdditiveBlending}
					depthWrite={false}
					fog={false}
				/>
			</mesh>
			<Extruded map={assets.logo} w={LOGO_W} h={h} layers={16} step={0.035} side="#7a2c0c" brightness={dim * (1 + st.charge * 0.6)} />
			<group position={[0, 0, 0.42]}>
				<Extruded map={assets.letters} w={LOGO_W} h={h} layers={12} step={0.035} side="#0f2f66" brightness={dim * (1 + st.charge * 0.6)} />
			</group>
		</group>
	);
};

// ---------------------------------------------------------------- кубики
type Voxel = {a: THREE.Vector3; b: THREE.Vector3; e: THREE.Vector3; e2: THREE.Vector3; ca: THREE.Color; cb: THREE.Color; spin: number};

const voxelizeLogo = (assets: LogoAssets, grid: number) => {
	const imgL = assets.logo.image as HTMLImageElement;
	const imgW = assets.letters.image as HTMLImageElement;
	const gx = grid;
	const gy = Math.round((grid * imgL.height) / imgL.width);
	const c = document.createElement('canvas');
	c.width = gx;
	c.height = gy;
	const g = c.getContext('2d', {willReadFrequently: true})!;
	g.drawImage(imgL, 0, 0, gx, gy);
	const base = g.getImageData(0, 0, gx, gy).data;
	g.clearRect(0, 0, gx, gy);
	g.drawImage(imgW, 0, 0, gx, gy);
	const lett = g.getImageData(0, 0, gx, gy).data;
	const cell = LOGO_W / gx;
	const out: {p: THREE.Vector3; c: THREE.Color}[] = [];
	for (let y = 0; y < gy; y++) {
		for (let x = 0; x < gx; x++) {
			const i = (y * gx + x) * 4;
			if (base[i + 3] < 128) continue;
			const isL = lett[i + 3] > 128;
			const src = isL ? lett : base;
			const col = new THREE.Color(`rgb(${src[i]},${src[i + 1]},${src[i + 2]})`);
			out.push({
				p: new THREE.Vector3(
					LOGO_POS.x + (x + 0.5 - gx / 2) * cell,
					LOGO_POS.y + (gy / 2 - y - 0.5) * cell,
					LOGO_POS.z + (isL ? 0.42 : 0),
				),
				c: col,
			});
		}
	}
	return {list: out, cell};
};

// Точки на корпусе ПК: рёбра рамы и стенки
const pcPoints = (n: number, rnd: () => number) => {
	const pts: THREE.Vector3[] = [];
	const [w, h, d] = PC_SIZE;
	for (let i = 0; i < n; i++) {
		const r = rnd();
		let x = (rnd() - 0.5) * w;
		let y = rnd() * h;
		let z = (rnd() - 0.5) * d;
		if (r < 0.55) {
			// рёбра рамы
			const axis = Math.floor(rnd() * 3);
			const sx = rnd() < 0.5 ? -w / 2 : w / 2;
			const sy = rnd() < 0.5 ? 0 : h;
			const sz = rnd() < 0.5 ? -d / 2 : d / 2;
			if (axis === 0) {
				y = sy;
				z = sz;
			} else if (axis === 1) {
				x = sx;
				z = sz;
			} else {
				x = sx;
				y = sy;
			}
		} else {
			// стенки
			const face = Math.floor(rnd() * 3);
			if (face === 0) z = -d / 2 + 0.1;
			else if (face === 1) x = w / 2 - 0.1;
			else y = 0.05;
		}
		pts.push(new THREE.Vector3(PC_POS.x + x, PC_POS.y + y, PC_POS.z + z));
	}
	return pts;
};

const PC_COLORS = ['#b9b8cc', '#43e4ff', '#1b2130', '#8fa3c8', '#43e4ff'];
const dummy = new THREE.Object3D();
const tmp = new THREE.Color();

export const CubeMorph: React.FC<{t: number; assets: LogoAssets}> = ({t, assets}) => {
	const ref = useRef<THREE.InstancedMesh>(null);
	const voxels = useMemo(() => {
		const {list, cell} = voxelizeLogo(assets, 58);
		const rnd = mulberry32(4242);
		const pts = pcPoints(list.length, rnd);
		const center = LOGO_POS.clone().lerp(PC_POS.clone().add(new THREE.Vector3(0, PC_SIZE[1] / 2, 0)), 0.5);
		const vox: Voxel[] = list.map((v, i) => {
			const dir = v.p.clone().sub(LOGO_POS).add(new THREE.Vector3((rnd() - 0.5) * 2, (rnd() - 0.5) * 2, 1.5 + rnd() * 2.5));
			dir.normalize().multiplyScalar(2.5 + rnd() * 4.5);
			const e = v.p.clone().add(dir);
			const dir2 = pts[i].clone().sub(center).normalize().multiplyScalar(3 + rnd() * 4);
			dir2.z += 1.5 + rnd() * 2;
			const e2 = pts[i].clone().add(dir2);
			return {
				a: v.p,
				b: pts[i],
				e,
				e2,
				ca: v.c,
				cb: new THREE.Color(PC_COLORS[Math.floor(rnd() * PC_COLORS.length)]),
				spin: (rnd() - 0.5) * 10,
			};
		});
		return {vox, cell};
	}, [assets]);
	const geo = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	const mat = useMemo(() => new THREE.MeshBasicMaterial({toneMapped: false}), []);
	// цвета задаём сразу, чтобы шейдер с цветами инстансов собрался заранее
	useLayoutEffect(() => {
		const m = ref.current;
		if (!m) return;
		voxels.vox.forEach((v, i) => m.setColorAt(i, v.ca));
		if (m.instanceColor) m.instanceColor.needsUpdate = true;
	}, [voxels]);

	// направление: 1 — логотип -> ПК, -1 — ПК -> логотип
	let dir = 0;
	let u = 0;
	if (t >= PC_FROM && t < PC_FROM + MORPH_LEN) {
		dir = 1;
		u = t - PC_FROM;
	} else if (t >= PC_TO && t < PC_TO + MORPH_LEN) {
		dir = -1;
		u = t - PC_TO;
	}
	const active = dir !== 0;

	useLayoutEffect(() => {
		const m = ref.current;
		if (!m || !active) return;
		const {vox, cell} = voxels;
		const p = new THREE.Vector3();
		for (let i = 0; i < vox.length; i++) {
			const v = vox[i];
			const from = dir === 1 ? v.a : v.b;
			const to = dir === 1 ? v.b : v.a;
			const mid = dir === 1 ? v.e : v.e2;
			// у каждого кубика небольшая задержка — форма собирается волной
			const delay = (i % 17) * 0.012;
			const k1 = easeOut((u - delay * 0.3) / BURST);
			const k2 = easeInOut((u - BURST - delay) / (FLY - 0.2));
			if (k2 <= 0) p.copy(from).lerp(mid, k1);
			else p.copy(mid).lerp(to, k2);
			// закручивание вокруг вертикали в полёте
			const swirl = Math.sin(Math.PI * Math.min(1, Math.max(0, k2))) * 1.4;
			p.x += Math.sin(i + u * 3) * swirl * 0.4;
			const s = cell * (1.05 + Math.sin(Math.PI * Math.min(1, k1 + k2)) * 0.6) * (1 - Math.max(0, (u - SHOW_NEW_AT) / 0.15));
			dummy.position.copy(p);
			dummy.rotation.set(u * v.spin, u * v.spin * 0.7, 0);
			dummy.scale.setScalar(Math.max(0, s));
			dummy.updateMatrix();
			m.setMatrixAt(i, dummy.matrix);
			const kc = Math.min(1, Math.max(0, k2));
			tmp.copy(dir === 1 ? v.ca : v.cb).lerp(dir === 1 ? v.cb : v.ca, kc);
			m.setColorAt(i, tmp);
		}
		m.instanceMatrix.needsUpdate = true;
		if (m.instanceColor) m.instanceColor.needsUpdate = true;
	}, [t, active, dir, u, voxels]);

	return <instancedMesh ref={ref} args={[geo, mat, voxels.vox.length]} visible={active} frustumCulled={false} />;
};
