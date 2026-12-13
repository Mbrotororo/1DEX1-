import React, {useMemo} from 'react';
import * as THREE from 'three';
import {limbBox} from '../war/body';
import {ELBOW_Y, K, KNEE_Y, rigMatrices, rootMatrix, trs, type FPose, type RigMats} from '../war/rig';
import {fancy, fancyDepth, type FancyU} from './mats';
import {shellGeo, skinPixels, type SkinPixels} from './skin3d';

// Персонаж второго ролика. Кинематика — та же, что у бойцов фильма (rig.ts), а вид другой:
//  • физический материал: мягкие блики, тени, скруглённые рёбра;
//  • второй слой скина объёмный (чёлка и волосы отбрасывают тень на лицо);
//  • рот открывается по громкости голоса, глаза моргают.

export const V2_K = 1.8 / 32; // метров в пикселе скина: рост персонажа 1.8 м
export const HERO_SCALE = V2_K / K;

export type HeroSkin = {img: CanvasImageSource; px: SkinPixels; maps: THREE.Texture[]; slim: boolean; skinTone: THREE.Color};

const UP = 8;
// копия скина ×8 (чёткие пиксели вблизи, без ряби вдали); level — насколько закрыты глаза
const skinMap = (img: CanvasImageSource, paint?: (g: CanvasRenderingContext2D) => void) => {
	const small = document.createElement('canvas');
	small.width = 64;
	small.height = 64;
	const g = small.getContext('2d')!;
	g.drawImage(img, 0, 0, 64, 64);
	paint?.(g);
	const big = document.createElement('canvas');
	big.width = 64 * UP;
	big.height = 64 * UP;
	const b = big.getContext('2d')!;
	b.imageSmoothingEnabled = false;
	b.drawImage(small, 0, 0, 64 * UP, 64 * UP);
	const t = new THREE.CanvasTexture(big);
	t.colorSpace = THREE.SRGBColorSpace;
	t.magFilter = THREE.NearestFilter;
	t.minFilter = THREE.LinearMipmapLinearFilter;
	t.generateMipmaps = true;
	t.anisotropy = 4;
	t.needsUpdate = true;
	return t;
};

// Глаза 1DEX1 (лицо 8×8 начинается в (8, 8) развёртки): зрачки в ряду 4, под чёлкой видны
// нижние половинки глаз в ряду 5. Веко — цвет кожи чуть темнее.
const EYE_PX: [number, number][] = [
	[2, 4],
	[5, 4],
	[1, 5],
	[2, 5],
	[5, 5],
	[6, 5],
];
export const makeHeroSkin = (img: CanvasImageSource, slim: boolean): HeroSkin => {
	const px = skinPixels(img);
	const at = (x: number, y: number) => {
		const i = ((8 + y) * 64 + 8 + x) * 4;
		return [px.data[i], px.data[i + 1], px.data[i + 2]];
	};
	const skin = at(3, 4);
	const lid = skin.map((v) => Math.round(v * 0.86));
	const lash = skin.map((v) => Math.round(v * 0.55));
	const open = skinMap(img);
	const half = skinMap(img, (g) => {
		for (const [x, y] of EYE_PX) {
			const e = at(x, y);
			g.fillStyle = y === 4 ? `rgb(${lid.join(',')})` : `rgb(${e.map((v, k) => Math.round((v + lash[k]) / 2)).join(',')})`;
			g.fillRect(8 + x, 8 + y, 1, 1);
		}
	});
	const shut = skinMap(img, (g) => {
		for (const [x, y] of EYE_PX) {
			g.fillStyle = y === 4 ? `rgb(${lid.join(',')})` : `rgb(${lash.join(',')})`;
			g.fillRect(8 + x, 8 + y, 1, 1);
		}
	});
	return {img, px, maps: [open, half, shut], slim, skinTone: new THREE.Color().setRGB(skin[0] / 255, skin[1] / 255, skin[2] / 255, THREE.SRGBColorSpace)};
};

// ------------------------------------------------------------------ части тела
type PartDef = {w: number; h: number; d: number; u: number; v: number; ou: number; ov: number; dy: number; t: number; segs: number; joint: number; bevel: number};
const partDefs = (slim: boolean): Record<'head' | 'body' | 'armR' | 'armL' | 'legR' | 'legL', PartDef> => {
	const aw = slim ? 3 : 4;
	return {
		head: {w: 8, h: 8, d: 8, u: 0, v: 0, ou: 32, ov: 0, dy: 4, t: 0.55, segs: 1, joint: 0, bevel: 0.4},
		body: {w: 8, h: 12, d: 4, u: 16, v: 16, ou: 16, ov: 32, dy: 6, t: 0.3, segs: 1, joint: 0, bevel: 0.32},
		armR: {w: aw, h: 12, d: 4, u: 40, v: 16, ou: 40, ov: 32, dy: -4, t: 0.3, segs: 12, joint: ELBOW_Y, bevel: 0.3},
		armL: {w: aw, h: 12, d: 4, u: 32, v: 48, ou: 48, ov: 48, dy: -4, t: 0.3, segs: 12, joint: ELBOW_Y, bevel: 0.3},
		legR: {w: 4, h: 12, d: 4, u: 0, v: 16, ou: 0, ov: 32, dy: -6, t: 0.3, segs: 12, joint: KNEE_Y, bevel: 0.3},
		legL: {w: 4, h: 12, d: 4, u: 16, v: 48, ou: 0, ov: 48, dy: -6, t: 0.3, segs: 12, joint: KNEE_Y, bevel: 0.3},
	};
};
type PartKey = keyof ReturnType<typeof partDefs>;
const PART_KEYS: PartKey[] = ['head', 'body', 'armR', 'armL', 'legR', 'legL'];
const LIMBS = ['armR', 'armL', 'legR', 'legL'] as const;

type Built = {base: THREE.BufferGeometry; shell: THREE.BufferGeometry | null; baseMat: THREE.MeshStandardMaterial; shellMat: THREE.MeshStandardMaterial; depth: THREE.Material; u: FancyU; us: FancyU};

const buildParts = (skin: HeroSkin): Record<PartKey, Built> => {
	const defs = partDefs(skin.slim);
	const out = {} as Record<PartKey, Built>;
	for (const key of PART_KEYS) {
		const p = defs[key];
		const base = limbBox(p.w, p.h, p.d, p.u, p.v, 0, p.segs);
		base.translate(0, p.dy, 0);
		const shell = shellGeo(skin.px, p.w, p.h, p.d, p.ou, p.ov, p.t, p.dy);
		const baseMat = fancy(new THREE.MeshStandardMaterial({map: skin.maps[0], roughness: 0.58, metalness: 0}), {
			joint: p.joint,
			half: [p.w / 2, p.h / 2, p.d / 2],
			center: [0, p.dy, 0],
			bevel: p.bevel,
		});
		const shellMat = fancy(new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.66, metalness: 0, side: THREE.DoubleSide}), {joint: p.joint});
		out[key] = {base, shell, baseMat, shellMat, depth: fancyDepth(baseMat.userData.fancy), u: baseMat.userData.fancy, us: shellMat.userData.fancy};
	}
	return out;
};

// ------------------------------------------------------------------ положение
// Мировые матрицы частей тела: pos — где стоит (или сидит), facing — куда смотрит
export const heroMats = (pos: THREE.Vector3, facing: number, pose: FPose, slim = true): RigMats => rigMatrices(rootMatrix(pos, facing, pose, HERO_SCALE), pose, slim ? 3 : 4);
const tmp = new THREE.Vector3();
export const headCenter = (m: RigMats, out = new THREE.Vector3()) => out.set(0, 4, 0).applyMatrix4(m.head);
export const mouthPoint = (m: RigMats, out = new THREE.Vector3()) => out.set(0, 1, 5).applyMatrix4(m.head);
export const handPos = (m: RigMats, side: 'R' | 'L', out = new THREE.Vector3()) => out.set(0, 0, 0).applyMatrix4(side === 'R' ? m.handR : m.handL);
void tmp;

export type HeroFace = {
	eyes: number; // 0 — открыты, 1 — прикрыты, 2 — закрыты
	mouth: number; // 0..1 — насколько открыт рот
	wide?: number; // -1..1 — рот уже («о») или шире («а», улыбка)
};

const MOUTH_Z = 4.02;
const MOUTH_Y = 0.92;

// noMouth — не рисовать рот (у статистов во вставках рот нарисован на самом скине)
export const Hero: React.FC<{skin: HeroSkin; mats: RigMats; face: HeroFace; handR?: React.ReactNode; handL?: React.ReactNode; noMouth?: boolean}> = ({skin, mats, face, handR, handL, noMouth}) => {
	const parts = useMemo(() => buildParts(skin), [skin]);
	const mouth = useMemo(() => {
		const geo = new THREE.PlaneGeometry(1, 1);
		return {
			geo,
			cavity: new THREE.MeshStandardMaterial({color: '#1a0709', roughness: 0.9}),
			teeth: new THREE.MeshStandardMaterial({color: '#e9e4dc', roughness: 0.5}),
			tongue: new THREE.MeshStandardMaterial({color: '#a53a44', roughness: 0.6}),
			line: new THREE.MeshStandardMaterial({color: skin.skinTone.clone().multiplyScalar(0.5), roughness: 0.8}),
		};
	}, [skin]);

	// моргание — на лице (основной слой головы)
	parts.head.baseMat.map = skin.maps[Math.max(0, Math.min(2, Math.round(face.eyes)))];
	for (const limb of LIMBS) {
		parts[limb].u.uBend.value = mats.bend[limb];
		parts[limb].us.uBend.value = mats.bend[limb];
	}

	const part = (key: PartKey) => {
		const p = parts[key];
		const x = trs(mats[key]);
		return (
			<group key={key} position={x.position} quaternion={x.quaternion} scale={x.scale}>
				<mesh geometry={p.base} material={p.baseMat} customDepthMaterial={p.depth} castShadow receiveShadow />
				{p.shell ? <mesh geometry={p.shell} material={p.shellMat} customDepthMaterial={p.depth} castShadow receiveShadow /> : null}
			</group>
		);
	};

	// рот: тёмная полость, сверху зубы, снизу язык; закрытый — тонкая линия
	const open = Math.max(0, Math.min(1, face.mouth));
	const w = 2 * (1 + 0.16 * (face.wide ?? 0)) * (0.9 + 0.1 * open);
	const h = 0.13 + 1.05 * open;
	const head = trs(mats.head);
	const hx = trs(mats.handR);
	const lx = trs(mats.handL);
	return (
		<group>
			{PART_KEYS.map(part)}
			{noMouth ? null : (
				<group position={head.position} quaternion={head.quaternion} scale={head.scale}>
					<mesh geometry={mouth.geo} material={open > 0.06 ? mouth.cavity : mouth.line} position={[0, MOUTH_Y, MOUTH_Z]} scale={[w, h, 1]} />
					{open > 0.3 ? <mesh geometry={mouth.geo} material={mouth.teeth} position={[0, MOUTH_Y + h / 2 - 0.1, MOUTH_Z + 0.004]} scale={[w * 0.82, 0.2, 1]} /> : null}
					{open > 0.42 ? <mesh geometry={mouth.geo} material={mouth.tongue} position={[0, MOUTH_Y - h / 2 + h * 0.17, MOUTH_Z + 0.004]} scale={[w * 0.6, h * 0.34, 1]} /> : null}
				</group>
			)}
			{handR ? (
				<group position={hx.position} quaternion={hx.quaternion} scale={hx.scale}>
					{handR}
				</group>
			) : null}
			{handL ? (
				<group position={lx.position} quaternion={lx.quaternion} scale={lx.scale}>
					{handL}
				</group>
			) : null}
		</group>
	);
};
