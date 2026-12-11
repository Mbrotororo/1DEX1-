import React, {useMemo} from 'react';
import * as THREE from 'three';
import {armorMaterial, armorTexture, glintMaterial} from './armor';
import {bloodStage, bloodTextures} from './blood';
import {eyesCanvas, eyesFor} from './face';
import {imageTexture} from '../lib/textures';
import {bendable, limbBox, type BendU} from './body';
import type {ItemModel} from './items';
import {ELBOW_Y, KNEE_Y, trs, type RigMats} from './rig';
import {WEAPONS, spinFor, type FighterDef, type WeaponId} from './roster';

// Боец: части тела с двумя слоями скина, броня, оружие в руках.
// Каждая часть ставится по своей мировой матрице из rig.ts, руки и ноги
// сгибаются в локте и колене.

type PartGeo = {base: THREE.BufferGeometry; over: THREE.BufferGeometry; armor: THREE.BufferGeometry};

const part = (w: number, h: number, d: number, u: number, v: number, ou: number, ov: number, dy: number, armorInflate: number, armorW = w, segs = 1): PartGeo => {
	const base = limbBox(w, h, d, u, v, 0, segs);
	const over = limbBox(w, h, d, ou, ov, w >= 8 && h >= 8 && d >= 8 ? 0.5 : 0.26, segs);
	// броня всегда в «широкой» развёртке
	const armor = limbBox(armorW, h, d, u, v, armorInflate, segs);
	for (const g of [base, over, armor]) g.translate(0, dy, 0);
	return {base, over, armor};
};

const SEGS = 12;
const makeParts = (slim: boolean) => {
	const aw = slim ? 3 : 4;
	return {
		head: part(8, 8, 8, 0, 0, 32, 0, 4, 1.0),
		body: part(8, 12, 4, 16, 16, 16, 32, 6, 1.0),
		armR: part(aw, 12, 4, 40, 16, 40, 32, -4, 1.0, 4, SEGS),
		armL: part(aw, 12, 4, 32, 48, 48, 48, -4, 1.0, 4, SEGS),
		legR: part(4, 12, 4, 0, 16, 0, 32, -6, 0.6, 4, SEGS),
		legL: part(4, 12, 4, 16, 48, 0, 48, -6, 0.6, 4, SEGS),
	};
};

export type FighterAssets = {skins: Record<string, THREE.Texture>; items: Partial<Record<WeaponId, ItemModel>>};

export type FighterLook = {
	hurt: number; // 0..1 красная вспышка
	glow: number; // 0..1 свечение оружия
	alpha: number; // 0..1 видимость
	gold?: number; // золотое сияние (тотем)
	blood?: number; // 0..1 кровь на скине и броне
	eyes?: number; // 0 — глаза открыты, 1 — прикрыты, 2 — закрыты (моргание)
	time: number;
};

type Lit = THREE.MeshLambertMaterial | THREE.MeshPhongMaterial;
type MatSet = {base: Lit; over: Lit; armor: Lit; glint: THREE.ShaderMaterial | null};

const Part: React.FC<{m: THREE.Matrix4; geo: PartGeo; mats: MatSet; armored: boolean}> = ({m, geo, mats, armored}) => {
	const x = trs(m);
	return (
		<group position={x.position} quaternion={x.quaternion} scale={x.scale}>
			<mesh geometry={geo.base} material={mats.base} />
			<mesh geometry={geo.over} material={mats.over} />
			{armored ? <mesh geometry={geo.armor} material={mats.armor} /> : null}
			{armored && mats.glint ? <mesh geometry={geo.armor} material={mats.glint} /> : null}
		</group>
	);
};

// Материалы предметов с текстурой (трезубец, щит) — по одному на текстуру
const texMats = new Map<THREE.Texture, {item: THREE.MeshLambertMaterial; aura: THREE.MeshBasicMaterial}>();
const texMat = (map: THREE.Texture) => {
	let m = texMats.get(map);
	if (!m) {
		m = {
			item: new THREE.MeshLambertMaterial({map, alphaTest: 0.5}),
			aura: new THREE.MeshBasicMaterial({map, color: '#5fb8ff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthFunc: THREE.LessEqualDepth, fog: false}),
		};
		texMats.set(map, m);
	}
	return m;
};

const Held: React.FC<{m: THREE.Matrix4; id: WeaponId; assets: FighterAssets; look: FighterLook; mats: {item: THREE.Material; aura: THREE.MeshBasicMaterial; glint: THREE.Material | null}}> = ({
	m,
	id,
	assets,
	look,
	mats,
}) => {
	const def = WEAPONS[id];
	const model = assets.items[id];
	if (!model) return null;
	const x = trs(m);
	const tm = model.map ? texMat(model.map) : null;
	if (tm) tm.aura.opacity = mats.aura.opacity;
	return (
		<group position={x.position} quaternion={x.quaternion} scale={x.scale}>
			<group rotation={[0, spinFor(def), 0]}>
				<mesh geometry={model.geo} material={tm ? tm.item : mats.item} />
				{def.aura && look.glow > 0.01 ? <mesh geometry={model.geo} material={tm ? tm.aura : mats.aura} /> : null}
				{mats.glint && def.kind !== 'shield' ? <mesh geometry={model.geo} material={mats.glint} /> : null}
			</group>
		</group>
	);
};

const LIMBS = ['armR', 'armL', 'legR', 'legL'] as const;

// Телефон у уха: когда кулак у щеки, телефон прижат к голове сбоку (экраном к уху,
// верх — назад к уху, низ — ко рту) и двигается вместе с головой; вдали от уха —
// просто в руке. Между ними — плавный переход по расстоянию кулака до уха.
const EAR_TILT = -0.55;
const earHold = (side: 1 | -1) =>
	new THREE.Matrix4()
		.makeTranslation(-4.85 * side, 1.2, 2.2)
		.multiply(new THREE.Matrix4().makeRotationX(EAR_TILT))
		.multiply(new THREE.Matrix4().makeRotationY((side * Math.PI) / 2));
const EAR_HOLD = {R: earHold(1), L: earHold(-1)};
const EAR_AT = {R: new THREE.Vector3(-4.5, 3, 0.8), L: new THREE.Vector3(4.5, 3, 0.8)};
const phoneAt = (hand: THREE.Matrix4, head: THREE.Matrix4, side: 'R' | 'L') => {
	const inv = head.clone().invert();
	const fist = new THREE.Vector3().applyMatrix4(hand).applyMatrix4(inv);
	const d = fist.distanceTo(EAR_AT[side]);
	const k = Math.min(1, Math.max(0, (7.5 - d) / 3.5));
	const w = k * k * (3 - 2 * k);
	if (w <= 0) return hand;
	const ear = head.clone().multiply(EAR_HOLD[side]);
	if (w >= 1) return ear;
	const a = trs(hand);
	const b = trs(ear);
	return new THREE.Matrix4().compose(a.position.clone().lerp(b.position, w), a.quaternion.clone().slerp(b.quaternion, w), a.scale.clone().lerp(b.scale, w));
};

// Кружка и еда. Кружка стоит ровно, как бы ни была повёрнута кисть: ручка в кулаке,
// корпус — внутрь, к середине груди; у рта наклоняется к губам. Еда у рта — перед ртом
// вполоборота, как в Minecraft; вдали — просто в руке, чуть наклонена к себе.
const MOUTH = new THREE.Vector3(0, 1.5, 4.2); // рот в системе головы (пиксели скина)
const sstep = (a: number, b: number, x: number) => {
	const k = Math.min(1, Math.max(0, (x - a) / (b - a)));
	return k * k * (3 - 2 * k);
};
const FOOD_HELD = new Set<WeaponId>(['bread']);
const heldAt = (id: WeaponId, hand: THREE.Matrix4, head: THREE.Matrix4, body: THREE.Matrix4, side: 'R' | 'L') => {
	if (id === 'phone') return phoneAt(hand, head, side);
	const food = FOOD_HELD.has(id);
	if (id !== 'mug' && !food) return hand;
	const h = trs(hand);
	const fist = h.position.clone().applyMatrix4(head.clone().invert());
	const w = sstep(10, 6, fist.distanceTo(MOUTH));
	const fwd = new THREE.Vector3(0, 0, 1).transformDirection(body).setY(0).normalize();
	const out = new THREE.Vector3(side === 'R' ? -1 : 1, 0, 0).transformDirection(body).setY(0).normalize();
	const tilt = food ? 0.3 + 0.4 * w : 1.0 * w;
	const up = new THREE.Vector3(0, 1, 0).multiplyScalar(Math.cos(tilt)).addScaledVector(fwd, -Math.sin(tilt));
	const x = out.clone().addScaledVector(up, -out.dot(up)).normalize();
	if (food) x.applyAxisAngle(up, side === 'R' ? 0.7 : -0.7);
	const z = new THREE.Vector3().crossVectors(x, up);
	const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, up, z));
	return new THREE.Matrix4().compose(h.position, q, h.scale);
};

// right/left — оружие в руках сейчас (если боец подобрал чужое), иначе из def
export const Fighter: React.FC<{def: FighterDef; assets: FighterAssets; mats: RigMats; look: FighterLook; dropped?: boolean; right?: WeaponId | null; left?: WeaponId | null}> = ({
	def,
	assets,
	mats,
	look,
	dropped,
	right = def.right,
	left = def.left,
}) => {
	const parts = useMemo(() => makeParts(def.slim), [def.slim]);
	const skin = assets.skins[def.skin];
	const m = useMemo(() => {
		const armorTex = armorTexture(def.armor);
		// свой набор материалов у каждой конечности: у каждой свой угол сгиба
		const set = (joint: number): MatSet => ({
			base: bendable(new THREE.MeshLambertMaterial({map: skin}), joint),
			over: bendable(new THREE.MeshLambertMaterial({map: skin, alphaTest: 0.5, side: THREE.DoubleSide}), joint),
			armor: bendable(armorMaterial(def.armor, armorTex), joint),
			glint: def.armor.enchanted ? glintMaterial('#8a4dff', armorTex, 0.24, joint) : null,
		});
		const sets = {core: set(0), armR: set(ELBOW_Y), armL: set(ELBOW_Y), legR: set(KNEE_Y), legL: set(KNEE_Y)};
		const item = new THREE.MeshLambertMaterial({vertexColors: true});
		const aura = new THREE.MeshBasicMaterial({vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthFunc: THREE.LessEqualDepth, fog: false});
		const itemGlint = def.enchant ? glintMaterial('#8a4dff', null, 0.4) : null;
		return {sets, item, aura, itemGlint, armorTex, tex: new Map<string, {skin: THREE.Texture; armor: THREE.Texture}>()};
	}, [skin, def]);

	// кровь и моргание: копии скина (и брони) на каждую ступень крови и положение век
	const bs = bloodStage(look.blood ?? 0);
	const eyeSpec = eyesFor(def.skin, skin?.image as CanvasImageSource | undefined);
	const ev = eyeSpec ? Math.round(look.eyes ?? 0) : 0;
	let skinMap: THREE.Texture = skin;
	let armorMap: THREE.Texture = m.armorTex;
	if (bs > 0 || ev > 0) {
		const key = `${bs}:${ev}`;
		let b = m.tex.get(key);
		if (!b) {
			const src: CanvasImageSource = ev > 0 ? eyesCanvas(skin.image as CanvasImageSource, eyeSpec!, ev) : (skin.image as CanvasImageSource);
			if (bs > 0) b = bloodTextures(src, m.armorTex.image as CanvasImageSource, def.slim, def.id, bs);
			else {
				const t = imageTexture(src as HTMLImageElement, true);
				t.needsUpdate = true;
				b = {skin: t, armor: m.armorTex};
			}
			m.tex.set(key, b);
		}
		skinMap = b.skin;
		armorMap = b.armor;
	}

	// красная вспышка урона и золото тотема
	const red = look.hurt;
	const gold = look.gold ?? 0;
	for (const s of Object.values(m.sets)) {
		s.base.map = skinMap;
		s.over.map = skinMap;
		s.armor.map = armorMap;
		for (const mat of [s.base, s.over, s.armor]) {
			mat.color.setRGB(1, 1 - 0.28 * red, 1 - 0.28 * red);
			mat.emissive.setRGB(0.14 * red + 0.55 * gold, 0.42 * gold, 0.08 * gold);
			mat.opacity = look.alpha;
			mat.transparent = look.alpha < 0.999;
		}
		if (s.glint) s.glint.uniforms.uTime.value = look.time;
	}
	for (const limb of LIMBS) {
		const s = m.sets[limb];
		for (const mat of [s.base, s.over, s.armor]) (mat.userData.bend as BendU).uBend.value = mats.bend[limb];
		if (s.glint) s.glint.uniforms.uBend.value = mats.bend[limb];
	}
	m.aura.opacity = look.glow * 0.65;
	if (m.itemGlint) (m.itemGlint as THREE.ShaderMaterial).uniforms.uTime.value = look.time;
	if (look.alpha <= 0.01) return null;

	const a = def.armor;
	const itemMats = {item: m.item, aura: m.aura, glint: m.itemGlint};
	return (
		<group>
			<Part m={mats.legR} geo={parts.legR} mats={m.sets.legR} armored={Boolean(a.legs || a.boots)} />
			<Part m={mats.legL} geo={parts.legL} mats={m.sets.legL} armored={Boolean(a.legs || a.boots)} />
			<Part m={mats.body} geo={parts.body} mats={m.sets.core} armored={Boolean(a.chest || a.legs)} />
			<Part m={mats.head} geo={parts.head} mats={{...m.sets.core, glint: null}} armored={false} />
			<Part m={mats.armR} geo={parts.armR} mats={m.sets.armR} armored={Boolean(a.chest)} />
			<Part m={mats.armL} geo={parts.armL} mats={m.sets.armL} armored={Boolean(a.chest)} />
			{right && !dropped ? <Held m={heldAt(right, mats.handR, mats.head, mats.body, 'R')} id={right} assets={assets} look={look} mats={itemMats} /> : null}
			{left ? <Held m={heldAt(left, mats.handL, mats.head, mats.body, 'L')} id={left} assets={assets} look={look} mats={itemMats} /> : null}
		</group>
	);
};

// Оружие отдельно от бойца (выпало из руки, лежит или воткнуто в снег).
// Матрица уже включает разворот предмета (spinFor), см. stage.droppedAt.
export const FreeItem: React.FC<{m: THREE.Matrix4; id: WeaponId; assets: FighterAssets}> = ({m, id, assets}) => {
	const model = assets.items[id];
	const mat = useMemo(() => new THREE.MeshLambertMaterial({vertexColors: true}), []);
	if (!model) return null;
	const x = trs(m);
	return <mesh geometry={model.geo} material={model.map ? texMat(model.map).item : mat} position={x.position} quaternion={x.quaternion} scale={x.scale} />;
};
