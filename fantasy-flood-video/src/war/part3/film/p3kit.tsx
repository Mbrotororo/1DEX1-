import React, {useLayoutEffect, useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {radialTexture} from '../../../dance/textures';
import type {WarAssets} from '../../assets';
import type {Shot} from '../../camera';
import type {Clock} from '../../clock';
import {FreeItem} from '../../Fighter';
import type {Mk} from '../../film/common';
import type {FxProps, OverlayProps, SceneDef} from '../../film/scene';
import type {WeaponId} from '../../roster';
import {matsAt, type Actor} from '../../stage';
import {Anchor3, mcBox} from '../extras3';
import {p3tex, type P3TexName} from '../p3tex';

// Инструменты сцен третьей части: вставки-воспоминания (кусок готовой сцены),
// фиолетовые искры между руками, лучи телепорта (/spawn), подвал бара с якорем,
// предметы, которые крутятся над снегом, как выпавшие в игре.

// ---------------------------------------------------------------- вставка из готовой сцены
// Кусок сцены def от s0 до s1 (время той сцены) как отдельная сцена: свой id,
// свой фильтр картинки (воспоминание), свои планы камеры (если заданы), свои
// эффекты поверх. Звуки — те же, что были в этом куске, тише на gain.
export type Excerpt = {
	filter?: string;
	cams?: [number, Mk][]; // планы в осях времени исходной сцены (как в cuts)
	fx?: React.FC<FxProps>;
	overlay?: React.FC<OverlayProps>;
	gain?: number;
	flash?: number; // белая вспышка на входе и выходе (секунды)
};
export const excerpt = (def: SceneDef, id: string, s0: number, s1: number, o: Excerpt = {}): SceneDef => {
	const f0 = def.clock.F(s0);
	const f1 = def.clock.F(s1);
	const len = Math.round((f1 - f0) * 30) / 30;
	const clock: Clock = {S: (ft) => def.clock.S(ft + f0), F: (s) => def.clock.F(s) - f0, speed: (ft) => def.clock.speed(ft + f0)};
	const shift = (s: Shot): Shot => (s.kind === 'fn' ? {...s, t0: s.t0 - f0, t1: s.t1 - f0, f: (ft, st, k) => s.f(ft + f0, st, k)} : {...s, t0: s.t0 - f0, t1: s.t1 - f0});
	const shots: Shot[] = o.cams ? o.cams.map(([s, mk], i) => mk(i === 0 ? 0 : clock.F(s), i + 1 < o.cams!.length ? clock.F(o.cams![i + 1][0]) : len)) : def.shots.map(shift);
	const Fx0 = def.fx;
	const Fx1 = o.fx;
	const Fx: React.FC<FxProps> | undefined =
		Fx0 || Fx1
			? (p) => (
					<>
						{Fx0 ? <Fx0 {...p} ft={p.ft + f0} /> : null}
						{Fx1 ? <Fx1 {...p} /> : null}
					</>
				)
			: undefined;
	const Ov0 = def.overlay;
	const Ov1 = o.overlay;
	const fl = o.flash ?? 0.35;
	const Overlay: React.FC<OverlayProps> = (p) => {
		const k = fl > 0 ? Math.max(0, 1 - p.ft / fl, 1 - (len - p.ft) / fl) : 0;
		return (
			<>
				{Ov0 ? <Ov0 {...p} ft={p.ft + f0} /> : null}
				{Ov1 ? <Ov1 {...p} /> : null}
				{k > 0.005 ? <AbsoluteFill style={{backgroundColor: '#fbf7ff', opacity: k * k}} /> : null}
			</>
		);
	};
	return {
		...def,
		id,
		len,
		clock,
		shots,
		shakes: [],
		sfx: def.sfx.filter((e) => e.t >= f0 && e.t < f1).map((e) => ({...e, t: e.t - f0, v: (e.v ?? 1) * (o.gain ?? 1)})),
		mood: (t, ft) => def.mood(t, ft + f0),
		town: def.town ? (t, ft) => def.town!(t, ft + f0) : undefined,
		spawn3: def.spawn3 ? (t, ft) => def.spawn3!(t, ft + f0) : undefined,
		audio: def.audio ? (ft) => def.audio!(ft + f0) : undefined,
		filter: (t, ft) => [def.filter?.(t, ft + f0), o.filter].filter(Boolean).join(' ') || undefined,
		fx: Fx,
		overlay: Overlay,
	};
};
// цвет воспоминания: блёкло, холодно, чуть размыто
export const MEMORY = 'saturate(0.35) contrast(1.12) brightness(0.92) sepia(0.15) blur(0.4px)';

// ---------------------------------------------------------------- фиолетовые искры
// Поток искр из точки from в точку to (обе меняются со временем) с t0 по t1
export const SparkStream: React.FC<{t: number; t0: number; t1: number; from: (t: number) => THREE.Vector3; to: (t: number) => THREE.Vector3; n?: number; color?: string; size?: number}> = ({
	t,
	t0,
	t1,
	from,
	to,
	n = 60,
	color = '#c060ff',
	size = 0.09,
}) => {
	const geo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
		return g;
	}, [n]);
	const tex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(200,120,255,0)', 32, 0.15), []);
	const mat = useMemo(() => new THREE.PointsMaterial({size, map: tex, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}), [size, tex, color]);
	const fade = Math.min(1, (t - t0) / 0.3, (t1 - t) / 0.3);
	useLayoutEffect(() => {
		const a = from(t);
		const b = to(t);
		const pos = geo.getAttribute('position') as THREE.BufferAttribute;
		for (let i = 0; i < n; i++) {
			const u = ((((t - t0) * 0.9 + i / n) % 1) + 1) % 1;
			const w = 0.06 * Math.sin(Math.PI * u);
			const p = a.clone().lerp(b, u);
			pos.setXYZ(i, p.x + w * Math.sin(i * 7.1 + t * 9), p.y + w * Math.cos(i * 3.3 + t * 7) + 0.05 * Math.sin(Math.PI * u), p.z + w * Math.sin(i * 5.7 + t * 8));
		}
		pos.needsUpdate = true;
	});
	if (t < t0 || t > t1) return null;
	mat.opacity = Math.max(0, fade);
	const c = from(t).lerp(to(t), 0.5);
	return (
		<group>
			<points geometry={geo} material={mat} frustumCulled={false} />
			<pointLight position={c} color="#b04cff" intensity={2.5 * fade} distance={3} decay={1.5} />
		</group>
	);
};

// ---------------------------------------------------------------- лучи телепорта
// /spawn: столб бело-бирюзового света бьёт в землю, игрок проявляется в нём
export type Beam = {t: number; pos: THREE.Vector3};
export const TP_LEN = 1.4;
export const TpBeams: React.FC<{t: number; beams: Beam[]}> = ({t, beams}) => {
	const glow = useMemo(() => radialTexture('rgba(230,255,255,1)', 'rgba(80,220,255,0)', 64, 0.2), []);
	const geo = useMemo(() => new THREE.CylinderGeometry(1, 1, 1, 16, 1, true), []);
	const live = beams.filter((b) => t >= b.t - 0.15 && t < b.t + TP_LEN);
	return (
		<group>
			{live.map((b, i) => {
				const u = (t - b.t + 0.15) / (TP_LEN + 0.15);
				const k = u < 0.12 ? u / 0.12 : Math.max(0, 1 - (u - 0.12) / 0.88) ** 1.5;
				const r = 0.55 * (1 - 0.5 * u);
				return (
					<group key={i} position={b.pos}>
						<mesh geometry={geo} position={[0, 20, 0]} scale={[r, 40, r]} renderOrder={5}>
							<meshBasicMaterial color="#dffcff" transparent opacity={0.85 * k} blending={THREE.AdditiveBlending} depthWrite={false} side={THREE.DoubleSide} fog={false} />
						</mesh>
						<sprite position={[0, 1.0, 0]} scale={2.6 + 1.5 * k}>
							<spriteMaterial map={glow} transparent opacity={k} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
						</sprite>
					</group>
				);
			})}
		</group>
	);
};
// виден ли игрок, пришедший лучом в момент tb (до луча — нет)
export const arrived = (tb: number, t: number) => t >= tb + 0.18;

// ---------------------------------------------------------------- подвал бара
// Комната под баром (в пустоте под землёй городка): пол из булыжника, стены из
// каменного кирпича, потолок из досок с люком, ступени вниз, факел, сундук
// со светокамнем и якорь возрождения у дальней стены.
export const CELLAR = {x0: -4, x1: 4, z0: -18, z1: -10, y: -14, h: 4};
export const CELLAR_ANCHOR = new THREE.Vector3(0.5, CELLAR.y + 0.5, -17.0);
export const CELLAR_CHEST = new THREE.Vector3(2.6, CELLAR.y, -17.0);
// проём в потолке над лестницей: от z = STAIRWELL до стены z1
export const STAIRWELL = -13;
// ступени у западной стены: [верх ступени, z от, z до]
export const CELLAR_STEPS: [number, number, number][] = [
	[CELLAR.y + 3, -11, -10],
	[CELLAR.y + 2, -12, -11],
	[CELLAR.y + 1, -13, -12],
];
const CHEST_PX = 1 / 16;
const CHEST_BASE = mcBox(14, 10, 14, 0, 19, 64, 64, CHEST_PX);
const CHEST_LID = mcBox(14, 5, 14, 0, 0, 64, 64, CHEST_PX);
const CHEST_LOCK = mcBox(2, 4, 1, 0, 0, 64, 64, CHEST_PX);
const tiled = (tex: THREE.Texture | undefined, w: number, h: number) => {
	if (!tex) return null;
	const c = tex.clone();
	c.wrapS = THREE.RepeatWrapping;
	c.wrapT = THREE.RepeatWrapping;
	c.repeat.set(w, h);
	c.needsUpdate = true;
	return c;
};
const wallMat = (name: P3TexName, w: number, h: number, col: string) => {
	const tx = p3tex();
	const m = tiled(tx?.[name], w, h);
	return new THREE.MeshLambertMaterial(m ? {map: m} : {color: col});
};
export const Cellar: React.FC<{t: number; charges: number; lid: number; glow: number; hatch: number; stones?: number}> = ({t, charges, lid, glow, hatch, stones = 3}) => {
	const {x0, x1, z0, z1, y, h} = CELLAR;
	const W = x1 - x0;
	const D = z1 - z0;
	const mats = useMemo(
		() => ({
			floor: wallMat('block/cobblestone', W, D, '#777'),
			back: wallMat('block/stone_bricks', W, h, '#888'),
			side: wallMat('block/stone_bricks', D, h, '#888'),
			mossy: wallMat('block/mossy_cobblestone', D, h, '#676'),
			ceil: wallMat('block/oak_planks', W, D, '#9a7a4a'),
			step: wallMat('block/cobblestone', 1.5, 1, '#777'),
			stepTop: wallMat('block/cobblestone', 1.5, 1, '#777'),
		}),
		[W, D, h],
	);
	const tx = p3tex();
	const chest = useMemo(() => new THREE.MeshLambertMaterial(tx ? {map: tx['entity/chest_normal']} : {color: '#9a6a2a'}), [tx]);
	const glowMat = useMemo(() => new THREE.MeshBasicMaterial(tx ? {map: tx['block/glowstone']} : {color: '#ffd36a'}), [tx]);
	const trap = useMemo(() => new THREE.MeshLambertMaterial(tx ? {map: tx['block/oak_trapdoor'], transparent: true, alphaTest: 0.5} : {color: '#9a7a4a'}), [tx]);
	const torch = useMemo(() => new THREE.MeshBasicMaterial(tx ? {map: tx['block/torch'], transparent: true, alphaTest: 0.5, side: THREE.DoubleSide} : {color: '#ffbb44'}), [tx]);
	const sky = useMemo(() => new THREE.MeshBasicMaterial({color: '#f3c27a'}), []);
	const flick = 0.85 + 0.15 * Math.sin(t * 13) * Math.sin(t * 7.3);
	return (
		<group>
			{/* пол, потолок, стены (толщина 0.5 — видно с обеих сторон) */}
			<mesh material={mats.floor} position={[(x0 + x1) / 2, y - 0.25, (z0 + z1) / 2]}>
				<boxGeometry args={[W + 1, 0.5, D + 1]} />
			</mesh>
			<mesh material={mats.back} position={[(x0 + x1) / 2, y + h / 2, z0 - 0.25]}>
				<boxGeometry args={[W + 1, h, 0.5]} />
			</mesh>
			<mesh material={mats.back} position={[(x0 + x1) / 2, y + h / 2, z1 + 0.25]}>
				<boxGeometry args={[W + 1, h, 0.5]} />
			</mesh>
			<mesh material={mats.mossy} position={[x0 - 0.25, y + h / 2, (z0 + z1) / 2]}>
				<boxGeometry args={[0.5, h, D + 1]} />
			</mesh>
			<mesh material={mats.side} position={[x1 + 0.25, y + h / 2, (z0 + z1) / 2]}>
				<boxGeometry args={[0.5, h, D + 1]} />
			</mesh>
			{/* потолок; над лестницей — проём во всю её длину (как в жизни: голова не задевает доски) */}
			<mesh material={mats.ceil} position={[(x0 + 1.5 + x1) / 2, y + h + 0.25, (z0 + z1) / 2]}>
				<boxGeometry args={[W - 1.5, 0.5, D + 1]} />
			</mesh>
			<mesh material={mats.ceil} position={[x0 + 0.75, y + h + 0.25, (z0 - 0.5 + STAIRWELL) / 2]}>
				<boxGeometry args={[1.5, 0.5, STAIRWELL - z0 + 0.5]} />
			</mesh>
			{/* в проёме — тёплый свет бара; крышка люка откинута */}
			<mesh material={sky} position={[x0 + 0.75, y + h + 0.6, (STAIRWELL + z1) / 2]} rotation={[Math.PI / 2, 0, 0]}>
				<planeGeometry args={[1.5, z1 - STAIRWELL]} />
			</mesh>
			<group position={[x0 + 0.75, y + h + 0.5, z1 - 1]} rotation={[(-Math.PI / 2) * hatch, 0, 0]}>
				<mesh material={trap} position={[0, 0.05, 0.5]}>
					<boxGeometry args={[1.5, 0.1, 1]} />
				</mesh>
			</group>
			{CELLAR_STEPS.map(([top, za, zb], i) => (
				<mesh key={i} material={mats.step} position={[x0 + 0.75, (y + top) / 2, (za + zb) / 2]}>
					<boxGeometry args={[1.5, top - y, zb - za]} />
				</mesh>
			))}
			{/* факел на стене и его свет */}
			<group position={[x1 - 0.05, y + 2.4, -13.5]} rotation={[0, 0, 0.35]}>
				<mesh material={torch} rotation={[0, Math.PI / 2, 0]}>
					<planeGeometry args={[0.6, 0.6]} />
				</mesh>
			</group>
			<pointLight position={[x1 - 0.8, y + 2.8, -13.5]} color="#ffb860" intensity={9 * flick} distance={11} decay={1.4} />
			<pointLight position={[x0 + 0.8, y + 3.4, z1 - 0.6]} color="#f3c27a" intensity={3 * hatch} distance={6} decay={1.5} />
			{/* якорь и сундук */}
			<Anchor3 t={t} charges={charges} at={CELLAR_ANCHOR} />
			<group position={CELLAR_CHEST} rotation={[0, 0, 0]}>
				<mesh material={chest} geometry={CHEST_BASE} position={[0, 5 * CHEST_PX * 1, 0]} scale={16 / 14} />
				<group position={[0, 10 * CHEST_PX * (16 / 14), -7 * CHEST_PX * (16 / 14)]} rotation={[-lid * 1.35, 0, 0]}>
					<mesh material={chest} geometry={CHEST_LID} position={[0, 2.5 * CHEST_PX * (16 / 14), 7 * CHEST_PX * (16 / 14)]} scale={16 / 14} />
					<mesh material={chest} geometry={CHEST_LOCK} position={[0, 1 * CHEST_PX, 14.5 * CHEST_PX * (16 / 14)]} scale={16 / 14} />
				</group>
				{/* светокамень внутри: виден, когда крышка поднята */}
				{lid > 0.05
					? [
							[-0.2, -0.15],
							[0.15, -0.1],
							[-0.05, 0.2],
						]
							.slice(0, stones)
							.map(([dx, dz], i) => (
								<mesh key={i} material={glowMat} position={[dx, 0.55, dz]} rotation={[0, i * 0.7, 0]}>
									<boxGeometry args={[0.24, 0.24, 0.24]} />
								</mesh>
							))
					: null}
				{lid > 0.05 ? <pointLight position={[0, 1.0, 0.2]} color="#ffcf6a" intensity={4 * lid * glow} distance={4} decay={1.5} /> : null}
			</group>
		</group>
	);
};

// ---------------------------------------------------------------- выпавший предмет
// Как в игре: предмет висит над землёй, медленно крутится и покачивается
export const FloatItem: React.FC<{id: WeaponId; at: THREE.Vector3; t: number; scale: number; assets: WarAssets; phase?: number; k?: number}> = ({id, at, t, scale, assets, phase = 0, k = 1}) => {
	const m = useMemo(() => new THREE.Matrix4(), []);
	if (k <= 0.001) return null;
	const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, t * 1.4 + phase, 0));
	const tilt = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, Math.PI * 0.75));
	q.multiply(tilt);
	m.compose(at.clone().add(new THREE.Vector3(0, 0.25 + 0.08 * Math.sin(t * 2.2 + phase), 0)), q, new THREE.Vector3(scale * k, scale * k, scale * k));
	return <FreeItem m={m} id={id} assets={assets} />;
};

// ---------------------------------------------------------------- ТНТ
// Блок ТНТ (низ — в at). С lit подожжён: подпрыгивает, мигает белым, перед
// взрывом чуть раздувается; в boom исчезает.
export const Tnt: React.FC<{at: THREE.Vector3; t: number; lit: number; boom: number}> = ({at, t, lit, boom}) => {
	const tx = p3tex();
	const mats = useMemo(() => {
		const m = (n: P3TexName) => new THREE.MeshLambertMaterial(tx ? {map: tx[n]} : {color: '#c83a2a'});
		const side = m('block/tnt_side');
		return [side, side, m('block/tnt_top'), m('block/tnt_bottom'), side, side];
	}, [tx]);
	if (t >= boom) return null;
	const dt = t - lit;
	const on = dt >= 0;
	const hop = on ? Math.max(0, 2.2 * dt - 5.5 * dt * dt) : 0;
	const flash = on && Math.floor(dt * 5) % 2 === 0 ? 0.6 : 0;
	const s = on ? 1 + 0.15 * Math.max(0, 1 - (boom - t) / 0.3) : 1;
	return (
		<group position={[at.x, at.y + 0.5 + hop, at.z]} scale={s}>
			<mesh material={mats}>
				<boxGeometry args={[1, 1, 1]} />
			</mesh>
			{flash > 0 ? (
				<mesh>
					<boxGeometry args={[1.02, 1.02, 1.02]} />
					<meshBasicMaterial color="#ffffff" transparent opacity={flash} depthWrite={false} />
				</mesh>
			) : null}
		</group>
	);
};

// ---------------------------------------------------------------- фиолетовые глаза
// Кислота встаёт без заряда: глаза светятся фиолетовым (k — яркость 0…1, мерцает)
export const PurpleEyes: React.FC<{a: Actor; t: number; k: number}> = ({a, t, k}) => {
	const tex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(190,90,255,0)', 32, 0.2), []);
	if (k <= 0.01) return null;
	const head = matsAt(a, t).head;
	const f = k * (0.8 + 0.2 * Math.sin(t * 23) * Math.sin(t * 7.7));
	// зрачки скина Кислоты: третья строка сверху, второй и седьмой столбец
	const eyes = [-2.5, 2.5].map((x) => new THREE.Vector3(x, 4.5, 4.25).applyMatrix4(head));
	const glow = new THREE.Vector3(0, 4.5, 9).applyMatrix4(head);
	return (
		<group>
			{eyes.map((p, i) => (
				<sprite key={i} position={p} scale={0.2 + 0.06 * f}>
					<spriteMaterial map={tex} color="#d27bff" transparent opacity={f} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
				</sprite>
			))}
			<pointLight position={glow} color="#b04cff" intensity={0.7 * f} distance={2.2} decay={1.6} />
		</group>
	);
};
