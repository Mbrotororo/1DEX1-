import React, {useMemo} from 'react';
import * as THREE from 'three';
import {hash3, mulberry32} from '../../lib/rng';
import type {WarAssets} from '../assets';
import type {ItemModel} from '../items';
import type {WeaponId} from '../roster';
import {K} from '../rig';

// Эффекты фильма: летящие предметы (горящая стрела, трезубец, эндер-жемчуг,
// тотем), молния «Громовержца» и экран ПК, который захватывает FunTime.

const Y = new THREE.Vector3(0, 1, 0);

// ------------------------------------------------------------------ полёт предмета
export type FlyKind = 'arrow' | 'trident' | 'pearl' | 'totem';
export type Flight = {
	kind: FlyKind;
	t0: number;
	t1: number;
	from: THREE.Vector3;
	to: THREE.Vector3;
	arc?: number; // высота дуги, блоков
	fire?: boolean; // горит (стрела)
	glow?: string; // светящийся след (трезубец с «Верностью»)
	stay?: number; // сколько секунд остаётся в цели после попадания
	item?: WeaponId; // модель из оружия бойцов (синий трезубец Древчика)
};

export const flightPos = (f: Flight, t: number) => {
	const u = Math.min(1, Math.max(0, (t - f.t0) / (f.t1 - f.t0)));
	return f.from
		.clone()
		.lerp(f.to, u)
		.add(new THREE.Vector3(0, (f.arc ?? 0) * 4 * u * (1 - u), 0));
};
const flightDir = (f: Flight, t: number) => {
	const dt = (f.t1 - f.t0) * 0.01;
	const a = flightPos(f, Math.min(t, f.t1 - dt));
	const b = flightPos(f, Math.min(t, f.t1 - dt) + dt);
	return b.sub(a).normalize();
};

const pearlTexture = (img: HTMLImageElement | undefined) => {
	if (!img) return null;
	const tex = new THREE.Texture(img);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.needsUpdate = true;
	return tex;
};

const Item: React.FC<{model: ItemModel; pos: THREE.Vector3; dir: THREE.Vector3; scale: number; spin?: number}> = ({model, pos, dir, scale, spin = 0}) => {
	const q = new THREE.Quaternion().setFromUnitVectors(Y, dir).multiply(new THREE.Quaternion().setFromAxisAngle(Y, spin));
	const mat = useMemo(() => (model.map ? new THREE.MeshLambertMaterial({map: model.map, alphaTest: 0.5}) : new THREE.MeshLambertMaterial({vertexColors: true})), [model]);
	return <mesh geometry={model.geo} material={mat} position={pos} quaternion={q} scale={scale} />;
};

// огонь на стреле: спрайт костра + угли следом
const Flame: React.FC<{pos: THREE.Vector3; tex: THREE.Texture; size: number}> = ({pos, tex, size}) => (
	<sprite position={pos} scale={[size, size * 1.3, 1]}>
		<spriteMaterial map={tex} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} fog={false} />
	</sprite>
);

const Trail: React.FC<{f: Flight; t: number; color: string; n?: number}> = ({f, t, color, n = 14}) => {
	const mat = useMemo(() => new THREE.MeshBasicMaterial({color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false}), [color]);
	const geo = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	const out: React.ReactNode[] = [];
	for (let i = 1; i <= n; i++) {
		const tt = t - i * 0.018;
		if (tt < f.t0) break;
		const k = 1 - i / (n + 1);
		const s = 0.13 * k;
		out.push(
			<mesh
				key={i}
				geometry={geo}
				material={mat}
				position={flightPos(f, tt).add(new THREE.Vector3(hash3(i, 1, Math.floor(tt * 60), 2) - 0.5, hash3(i, 2, Math.floor(tt * 60), 2) - 0.5, 0).multiplyScalar(0.08))}
				scale={s}
			/>,
		);
	}
	return <>{out}</>;
};

export const Flyers: React.FC<{flights: Flight[]; t: number; assets: WarAssets}> = ({flights, t, assets}) => {
	const pearl = useMemo(() => pearlTexture(assets.pearl), [assets.pearl]);
	return (
		<>
			{flights.map((f, i) => {
				if (t < f.t0 || t > f.t1 + (f.stay ?? 0)) return null;
				const tt = Math.min(t, f.t1);
				const pos = flightPos(f, tt);
				const dir = flightDir(f, tt);
				const flying = t < f.t1;
				if (f.kind === 'pearl') {
					if (!flying || !pearl) return null;
					return (
						<sprite key={i} position={pos} scale={0.32}>
							<spriteMaterial map={pearl} transparent alphaTest={0.4} />
						</sprite>
					);
				}
				const model = f.item ? assets.items[f.item] : f.kind === 'arrow' ? assets.arrow : f.kind === 'totem' ? assets.totem : assets.items.trident;
				if (!model) return null;
				const sc = f.kind === 'trident' || f.item ? K : K * 1.1;
				// стрела и трезубец летят остриём вперёд; остриё модели — по +Y
				const tipBack = f.kind === 'arrow' ? model.tip * sc : model.tip * sc * 0.9;
				const at = pos.clone().addScaledVector(dir, -tipBack);
				return (
					<group key={i}>
						<Item model={model} pos={at} dir={dir} scale={sc} spin={f.kind === 'totem' ? t * 6 : 0} />
						{f.fire ? (
							<Flame
								pos={pos
									.clone()
									.addScaledVector(dir, -0.25)
									.add(new THREE.Vector3(0, 0.08, 0))}
								tex={assets.fireTex}
								size={0.55}
							/>
						) : null}
						{flying && f.fire ? <Trail f={f} t={t} color="#ff8a2a" /> : null}
						{flying && f.glow ? <Trail f={f} t={t} color={f.glow} n={20} /> : null}
					</group>
				);
			})}
		</>
	);
};

// ------------------------------------------------------------------ молния
// Ломаная с неба до цели и пара отростков; за 0.45 с мигает три раза и
// каждый раз немного меняет форму, как в игре. Плюс вспышка света.
export type Bolt = {t: number; at: THREE.Vector3; seed: number};
const BOLT_LIFE = 0.5;
const STROBE = [
	[0, 0.09],
	[0.14, 0.24],
	[0.3, 0.42],
];
const boltPath = (b: Bolt, flick: number) => {
	const rnd = mulberry32(b.seed * 31 + flick * 7);
	const pts: THREE.Vector3[] = [];
	const top = b.at.clone().add(new THREE.Vector3((rnd() - 0.5) * 14, 70, (rnd() - 0.5) * 14));
	const N = 16;
	for (let i = 0; i <= N; i++) {
		const k = i / N;
		const p = top.clone().lerp(b.at, k);
		const j = (1 - k * k) * 3.2;
		if (i > 0 && i < N) p.add(new THREE.Vector3((rnd() - 0.5) * j, (rnd() - 0.5) * 1.5, (rnd() - 0.5) * j));
		pts.push(p);
	}
	const branches: THREE.Vector3[][] = [];
	for (let k = 0; k < 3; k++) {
		const s = 3 + Math.floor(rnd() * 9);
		const br = [pts[s].clone()];
		for (let i = 1; i < 5; i++) br.push(br[i - 1].clone().add(new THREE.Vector3((rnd() - 0.5) * 5, -2.5 - rnd() * 3, (rnd() - 0.5) * 5)));
		branches.push(br);
	}
	return {pts, branches};
};

const Segs: React.FC<{pts: THREE.Vector3[]; w: number; mat: THREE.Material; geo: THREE.BufferGeometry}> = ({pts, w, mat, geo}) => (
	<>
		{pts.slice(1).map((b, i) => {
			const a = pts[i];
			const d = b.clone().sub(a);
			const len = d.length();
			const q = new THREE.Quaternion().setFromUnitVectors(Y, d.normalize());
			return <mesh key={i} geometry={geo} material={mat} position={a.clone().lerp(b, 0.5)} quaternion={q} scale={[w, len + w, w]} />;
		})}
	</>
);

export const Lightning: React.FC<{bolts: Bolt[]; t: number}> = ({bolts, t}) => {
	const geo = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	const core = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffffff', toneMapped: false, fog: false}), []);
	const glow = useMemo(() => new THREE.MeshBasicMaterial({color: '#7fa8ff', transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false}), []);
	const active = bolts.filter((b) => t >= b.t && t < b.t + BOLT_LIFE);
	const lit = bolts.filter((b) => t >= b.t && t < b.t + 0.7)[0];
	const la = lit ? 1 - (t - lit.t) / 0.7 : 0;
	return (
		<>
			{active.map((b) => {
				const a = t - b.t;
				const s = STROBE.findIndex(([x, y]) => a >= x && a < y);
				if (s < 0) return null;
				const {pts, branches} = boltPath(b, s);
				return (
					<group key={b.seed}>
						<Segs pts={pts} w={0.16} mat={core} geo={geo} />
						<Segs pts={pts} w={0.7} mat={glow} geo={geo} />
						{branches.map((br, i) => (
							<Segs key={i} pts={br} w={0.08} mat={core} geo={geo} />
						))}
					</group>
				);
			})}
			{/* свет молнии: всегда смонтирован, чтобы не пересобирались шейдеры */}
			<pointLight position={lit ? lit.at.clone().add(new THREE.Vector3(0, 3, 0)) : [0, -50, 0]} color="#cfe0ff" intensity={lit ? 260 * la * la : 0} distance={40} decay={1.3} />
			<ambientLight color="#cfe0ff" intensity={lit ? 2.4 * la * la * (0.6 + 0.4 * Math.sin((t - lit.t) * 70)) : 0} />
		</>
	);
};

// ------------------------------------------------------------------ экран ПК
// 46×36 «пикселей» по 3 px. take — доля экрана, которую захватил FunTime
// (красный логотип наползает справа рваной кромкой, с помехами);
// evap — FunTime испаряется: пиксели отрываются и улетают вверх.
const GW = 46; // экран 0.82×0.64 — те же пропорции
const GH = 36;
const CELL = 3;
export type PcScreenState = {take: number; evap: number; t: number};

const sample = (img: CanvasImageSource, w: number, h: number, fit: 'contain' | 'square') => {
	const c = document.createElement('canvas');
	c.width = GW;
	c.height = GH;
	const g = c.getContext('2d', {willReadFrequently: true})!;
	g.fillStyle = '#05070c';
	g.fillRect(0, 0, GW, GH);
	g.imageSmoothingEnabled = true;
	g.imageSmoothingQuality = 'high';
	if (fit === 'square') g.drawImage(img, (GW - GH) / 2, 0, GH, GH);
	else {
		const k = Math.min(GW / w, GH / h);
		g.drawImage(img, (GW - w * k) / 2, (GH - h * k) / 2, w * k, h * k);
	}
	return g.getImageData(0, 0, GW, GH).data;
};

export const makePcScreen = (hw: HTMLImageElement, ft: CanvasImageSource) => {
	const c = document.createElement('canvas');
	c.width = GW * CELL;
	c.height = GH * CELL;
	const g = c.getContext('2d')!;
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.LinearFilter;
	tex.colorSpace = THREE.SRGBColorSpace;
	const H = sample(hw, hw.width, hw.height, 'contain');
	const F = sample(ft, 1, 1, 'square');
	// порог захвата клетки: справа налево, с рваной кромкой
	const order = new Float32Array(GW * GH);
	for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) order[y * GW + x] = (1 - x / GW) * 0.78 + hash3(x >> 1, y >> 1, 5, 1) * 0.16 + hash3(x, y, 6, 1) * 0.06;
	let last = '';
	const draw = (s: PcScreenState) => {
		const key = `${s.take.toFixed(3)}|${s.evap.toFixed(3)}|${s.take > 0 && s.evap < 1 ? Math.floor(s.t * 15) : 0}`;
		if (key === last) return;
		last = key;
		g.fillStyle = '#05070c';
		g.fillRect(0, 0, c.width, c.height);
		const tick = Math.floor(s.t * 15);
		const shift = new Int8Array(GH);
		if (s.take > 0.02 && s.evap < 0.5) for (let y = 0; y < GH; y++) if (hash3(y, tick, 7, 1) > 0.9) shift[y] = Math.round((hash3(y, tick, 8, 1) - 0.5) * 6);
		const flyers: [number, number, number, number, number, number][] = [];
		// HolyWorld вспыхивает, когда FunTime уходит, и гаснет до обычного
		const glow = 1 + 0.7 * Math.sin(Math.PI * Math.min(1, Math.max(0, (s.evap - 0.55) / 0.45)));
		for (let y = 0; y < GH; y++)
			for (let x = 0; x < GW; x++) {
				const i = (y * GW + x) * 4;
				const o = order[y * GW + x];
				const taken = o < s.take;
				// где FunTime уже испарился — снова HolyWorld
				const q = taken ? Math.min(1, Math.max(0, (s.evap - hash3(x, y, 9, 1) * 0.55) / 0.45)) : 0;
				let r = H[i];
				let gg = H[i + 1];
				let b = H[i + 2];
				if (taken && q < 1) {
					r = F[i];
					gg = F[i + 1];
					b = F[i + 2];
					if (q > 0) flyers.push([x, y, r, gg, b, q]);
					if (q > 0) {
						r = H[i];
						gg = H[i + 1];
						b = H[i + 2];
					}
				}
				// кромка захвата искрит красным и белым
				const edge = taken ? s.take - o : o - s.take;
				if (s.take > 0.02 && s.evap <= 0 && edge < 0.035) {
					const n = hash3(x, y, tick, 3);
					if (n > 0.55) [r, gg, b] = n > 0.85 ? [255, 255, 255] : [255, 40, 60];
				}
				const sx = (x + shift[y] + GW) % GW;
				g.fillStyle = `rgb(${Math.min(255, r * glow)},${Math.min(255, gg * glow)},${Math.min(255, b * glow)})`;
				g.fillRect(sx * CELL, y * CELL, CELL, CELL);
			}
		// красные строки помех поверх захваченного
		if (s.take > 0.02 && s.evap < 0.3) {
			g.fillStyle = 'rgba(255,20,50,0.18)';
			for (let y = tick % 4; y < GH; y += 4) g.fillRect(0, y * CELL, GW * CELL, 1);
		}
		// испарение: пиксели FunTime улетают вверх и гаснут
		for (const [x, y, r, gg, b, q] of flyers) {
			const dy = q * q * (10 + hash3(x, y, 10, 1) * 18);
			const dx = (hash3(x, y, 11, 1) - 0.5) * 6 * q;
			g.fillStyle = `rgba(${r},${gg},${b},${1 - q})`;
			g.fillRect((x + dx) * CELL, (y - dy) * CELL, CELL, CELL);
		}
		tex.needsUpdate = true;
	};
	return {tex, draw};
};

// Экран «короля» (вторая часть, сделка): лицо 1DEX1 со скина и пиксельная
// золотая корона на тёмном фоне с золотыми лучами. k — доля экрана, которую
// заняла картинка (логотип HW рассыпается по клеткам, кромка искрит золотом).
const CROWN = ['G...G...GG...G...G', 'GG.GGG..GG..GGG.GG', 'LLLLLL.LLLL.LLLLLL', 'GGGGGGGGGGGGGGGGGG', 'GGRGGGGBGGBGGGGRGG', 'GGGGGGGGGGGGGGGGGG', 'DDDDDDDDDDDDDDDDDD'];
const CROWN_C: Record<string, [number, number, number]> = {G: [255, 196, 46], L: [255, 236, 150], D: [176, 118, 20], R: [227, 38, 58], B: [63, 169, 255]};
export const makeCrownScreen = (hw: HTMLImageElement, skin: CanvasImageSource) => {
	const c = document.createElement('canvas');
	c.width = GW * CELL;
	c.height = GH * CELL;
	const g = c.getContext('2d')!;
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.LinearFilter;
	tex.colorSpace = THREE.SRGBColorSpace;
	const H = sample(hw, hw.width, hw.height, 'contain');
	// лицо: 8×8 пикселей скина (база + внешний слой), по 2 клетки на пиксель
	const sc = document.createElement('canvas');
	sc.width = 64;
	sc.height = 64;
	const sg = sc.getContext('2d', {willReadFrequently: true})!;
	sg.drawImage(skin, 0, 0, 64, 64);
	const sd = sg.getImageData(0, 0, 64, 64).data;
	const face = (u: number, v: number): [number, number, number] => {
		const o = ((8 + v) * 64 + 40 + u) * 4;
		const b = ((8 + v) * 64 + 8 + u) * 4;
		return sd[o + 3] > 128 ? [sd[o], sd[o + 1], sd[o + 2]] : [sd[b], sd[b + 1], sd[b + 2]];
	};
	const X0 = 15;
	const Y0 = 14; // голова 16×16 клеток: x 15..30, y 14..29; корона над ней
	const pic = (x: number, y: number, t: number): [number, number, number] => {
		if (x >= X0 && x < X0 + 16 && y >= Y0 && y < Y0 + 16) return face((x - X0) >> 1, (y - Y0) >> 1);
		const cx = x - (X0 - 1);
		const cy = y - (Y0 - CROWN.length);
		if (cy >= 0 && cy < CROWN.length && cx >= 0 && cx < 18) {
			const ch = CROWN[cy][cx];
			if (ch !== '.') {
				const col = CROWN_C[ch];
				// камни и блики мерцают
				const tw = hash3(x, y, Math.floor(t * 6), 21);
				return tw > 0.93 ? [255, 255, 230] : col;
			}
		}
		// фон: тёмно-фиолетовый, золотые лучи от короны медленно вращаются
		const dx = x - 23;
		const dy = y - 14;
		const a = Math.atan2(dy, dx) + t * 0.25;
		const ray = Math.pow(Math.max(0, Math.cos(a * 6)), 6) * Math.max(0, 1 - Math.hypot(dx, dy) / 30);
		return [Math.round(22 + 150 * ray), Math.round(10 + 100 * ray), Math.round(40 + 10 * ray)];
	};
	const order = new Float32Array(GW * GH);
	for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) order[y * GW + x] = Math.min(1, Math.hypot(x - 23, y - 18) / 30) * 0.75 + hash3(x, y, 12, 1) * 0.25;
	let last = '';
	const draw = (k: number, t: number) => {
		const key = `${k.toFixed(3)}|${Math.floor(t * 12)}`;
		if (key === last) return;
		last = key;
		const tick = Math.floor(t * 12);
		for (let y = 0; y < GH; y++)
			for (let x = 0; x < GW; x++) {
				const i = (y * GW + x) * 4;
				const o = order[y * GW + x];
				let col: [number, number, number] = o < k ? pic(x, y, t) : [H[i], H[i + 1], H[i + 2]];
				const edge = Math.abs(o - k);
				if (k > 0.01 && k < 0.99 && edge < 0.04 && hash3(x, y, tick, 13) > 0.5) col = hash3(x, y, tick, 14) > 0.7 ? [255, 255, 255] : [255, 200, 60];
				g.fillStyle = `rgb(${col[0]},${col[1]},${col[2]})`;
				g.fillRect(x * CELL, y * CELL, CELL, CELL);
			}
		tex.needsUpdate = true;
	};
	return {tex, draw};
};

// Экран ПК по времени фильма T (с): FunTime захватывает с 1:40, к 2:38 —
// половина, к 4:00 — почти весь; победа HolyWorld — испаряется (4:16).
// логотип над ПК: разбит в 2:26, собирается обратно после победы
export const LOGO_TL = {brk: 146, fix0: 263.5, fix1: 267.8};
export const PC_TAKE = {start: 100, half: 158.3, most: 240, evap0: 260.8, evap1: 266};
export const pcAt = (T: number) => {
	const sm = (a: number, b: number) => {
		const k = Math.min(1, Math.max(0, (T - a) / (b - a)));
		return k * k * (3 - 2 * k);
	};
	return {take: 0.5 * sm(PC_TAKE.start, PC_TAKE.half) + 0.36 * sm(PC_TAKE.half, PC_TAKE.most), evap: sm(PC_TAKE.evap0, PC_TAKE.evap1)};
};

// ------------------------------------------------------------------ логотип HW вдребезги
// Объёмный логотип над ПК разбивается на кубики: удар из точки hit, кубики
// летят, падают на ярусы постамента и лежат. fix — собираются обратно.
export const LOGO_GRID = 34;
const shrineTopY = (x: number, z: number) => {
	const m = Math.max(Math.abs(Math.floor(x + 0.5)), Math.abs(Math.floor(z + 0.5) + 18));
	return m <= 2 ? 3 : m <= 4 ? 2 : m <= 6 ? 1 : 0;
};
type Piece = {p0: THREE.Vector3; c: THREE.Color; v: THREE.Vector3; spin: THREE.Vector3; tl: number; pl: THREE.Vector3; rl: THREE.Euler; delay: number};
const G = 22;

export const buildLogoPieces = (logo: HTMLImageElement, letters: HTMLImageElement, at: THREE.Vector3, width: number, hit: THREE.Vector3) => {
	const gx = LOGO_GRID;
	const gy = Math.round((gx * logo.height) / logo.width);
	const c = document.createElement('canvas');
	c.width = gx;
	c.height = gy;
	const g = c.getContext('2d', {willReadFrequently: true})!;
	g.drawImage(logo, 0, 0, gx, gy);
	const base = g.getImageData(0, 0, gx, gy).data;
	g.clearRect(0, 0, gx, gy);
	g.drawImage(letters, 0, 0, gx, gy);
	const lett = g.getImageData(0, 0, gx, gy).data;
	const cell = width / gx;
	const rnd = mulberry32(146);
	const pieces: Piece[] = [];
	for (let y = 0; y < gy; y++)
		for (let x = 0; x < gx; x++) {
			const i = (y * gx + x) * 4;
			if (base[i + 3] < 128) continue;
			const isL = lett[i + 3] > 128;
			const src = isL ? lett : base;
			const p0 = new THREE.Vector3(at.x + (x + 0.5 - gx / 2) * cell, at.y + (gy / 2 - y - 0.5) * cell, at.z + (isL ? 0.26 : 0));
			const away = p0.clone().sub(hit);
			const d = away.length();
			away.normalize();
			const sp = (9 / (0.8 + d)) * (0.6 + rnd() * 0.8);
			const v = away.multiplyScalar(sp).add(new THREE.Vector3((rnd() - 0.5) * 2.5, 1.5 + rnd() * 3.5, (rnd() - 0.5) * 2.5));
			// где упадёт: шагаем по траектории до пола постамента
			let tl = 0;
			const pl = p0.clone();
			for (let k = 1; k < 400; k++) {
				const tt = k / 120;
				const px = p0.x + v.x * tt;
				const pz = p0.z + v.z * tt;
				const py = p0.y + v.y * tt - 0.5 * G * tt * tt;
				const floor = shrineTopY(px, pz) + cell / 2;
				if (py <= floor && v.y - G * tt < 0) {
					tl = tt;
					pl.set(px, floor, pz);
					break;
				}
			}
			const col = new THREE.Color(`rgb(${src[i]},${src[i + 1]},${src[i + 2]})`);
			col.convertSRGBToLinear();
			pieces.push({p0, c: col, v, spin: new THREE.Vector3((rnd() - 0.5) * 18, (rnd() - 0.5) * 18, (rnd() - 0.5) * 18), tl, pl, rl: new THREE.Euler(0, rnd() * Math.PI, 0), delay: rnd()});
		}
	return {pieces, cell};
};

const M4 = new THREE.Matrix4();
const QQ = new THREE.Quaternion();
const EE = new THREE.Euler();
const SS = new THREE.Vector3();
const PP = new THREE.Vector3();

// brk — секунды после удара (меньше 0 — логотип целый, рисует ShrineTop);
// fix — 0…1 сборка обратно (кубики по очереди взлетают на место)
export const LogoPieces: React.FC<{logo: THREE.Texture; letters: THREE.Texture; at: THREE.Vector3; width: number; hit: THREE.Vector3; brk: number; fix: number}> = ({
	logo,
	letters,
	at,
	width,
	hit,
	brk,
	fix,
}) => {
	const data = useMemo(() => buildLogoPieces(logo.image as HTMLImageElement, letters.image as HTMLImageElement, at, width, hit), [logo, letters, at, width, hit]);
	const mesh = useMemo(() => {
		const geo = new THREE.BoxGeometry(1, 1, 1);
		const mat = new THREE.MeshLambertMaterial({emissive: '#ff7a2a', emissiveIntensity: 0});
		const m = new THREE.InstancedMesh(geo, mat, data.pieces.length);
		data.pieces.forEach((pc, i) => m.setColorAt(i, pc.c));
		m.frustumCulled = false;
		return m;
	}, [data]);
	const {pieces, cell} = data;
	pieces.forEach((pc, i) => {
		const t = Math.max(0, brk);
		if (t < pc.tl) {
			PP.copy(pc.p0).addScaledVector(pc.v, t);
			PP.y -= 0.5 * G * t * t;
			EE.set(pc.spin.x * t, pc.spin.y * t, pc.spin.z * t);
		} else {
			PP.copy(pc.pl);
			EE.copy(pc.rl);
		}
		// сборка: каждый кубик в своё время взлетает по дуге на место
		const f = Math.min(1, Math.max(0, (fix - pc.delay * 0.55) / 0.45));
		if (f > 0) {
			const e = f * f * (3 - 2 * f);
			PP.lerp(pc.p0, e);
			PP.y += Math.sin(Math.PI * e) * 1.4;
			EE.set(EE.x * (1 - e), EE.y * (1 - e), EE.z * (1 - e));
		}
		QQ.setFromEuler(EE);
		SS.set(cell * 0.96, cell * 0.96, cell * 2.2);
		M4.compose(PP, QQ, SS);
		mesh.setMatrixAt(i, M4);
	});
	mesh.instanceMatrix.needsUpdate = true;
	(mesh.material as THREE.MeshLambertMaterial).emissiveIntensity = fix > 0 ? 0.9 * Math.sin(Math.PI * Math.min(1, fix)) : 0;
	return <primitive object={mesh} />;
};
