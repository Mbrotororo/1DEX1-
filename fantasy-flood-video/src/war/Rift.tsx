import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {hash3, mulberry32} from '../lib/rng';
import {BLOCKS, type Atlas, type BlockId} from './blocks';

// Разлом FunTime: огромная рваная трещина в пространстве от земли до облаков.
// Края — ступеньками по полблока, как пиксели в игре; внутри клубится
// текстура незер-портала, перекрашенная в малиновый, по центру — раскалённый
// шов. Из основания по полю идёт трещина в земле с магмой, вокруг разлома
// висят и всплывают вырванные блоки, к полю летят искры.
//
// open: 0 — разлома нет, 0.2 — тонкая трещина бежит вверх и вниз,
// 1 — разлом раскрыт полностью. Схлопывание — то же в обратную сторону.

export const RIFT = {x: 0, z: 68, y0: -4, rows: 224, step: 0.5, maxW: 13};
const TEX_W = 256;

// кусочно-линейный шум: даёт ломаную линию, как у молнии
const jag = (i: number, cell: number, seed: number) => {
	const k = Math.floor(i / cell);
	const f = i / cell - k;
	const a = hash3(k, seed, 3, 7) * 2 - 1;
	const b = hash3(k + 1, seed, 3, 7) * 2 - 1;
	return a + (b - a) * f;
};

// Ряды разлома снизу вверх (по полблока): центр трещины и ширина влево/вправо
export type RiftRow = {y: number; cx: number; wl: number; wr: number};
export const RIFT_ROWS: RiftRow[] = Array.from({length: RIFT.rows}, (_, i) => {
	const s = (i + 0.5) / RIFT.rows;
	const cx = RIFT.x + jag(i, 26, 1) * 4.2 + jag(i, 8, 2) * 1.4 + jag(i, 2.5, 3) * 0.45;
	// у земли разлом уже широкий (вырывается из земли), шире всего на трети высоты, кверху сходится в иглу
	const prof = s < 0.34 ? 0.5 + 0.5 * Math.sin((Math.PI / 2) * (s / 0.34)) : Math.pow(Math.cos((Math.PI / 2) * ((s - 0.34) / 0.66)), 0.85);
	const w = RIFT.maxW * prof * (0.8 + 0.2 * jag(i, 12, 4));
	const edge = (seed: number) => Math.max(0, w * (0.85 + 0.15 * jag(i, 5, seed)) + (hash3(i, seed, 1, 1) - 0.5) * 0.9);
	return {y: RIFT.y0 + (i + 0.5) * RIFT.step, cx, wl: edge(5), wr: edge(6)};
});
const MID = 0.4; // отсюда трещина начинает бежать вверх и вниз

// сколько разлома видно при данном open: длина и ширина
export const riftShape = (open: number) => {
	const sm = (a: number, b: number, x: number) => {
		const k = Math.min(1, Math.max(0, (x - a) / (b - a)));
		return k * k * (3 - 2 * k);
	};
	return {len: sm(0, 0.45, open), wid: sm(0.2, 1, open)};
};

// ------------------------------------------------------------------ трещина в земле
// Ломаная от подножия разлома на север, в поле. Ширина сужается к концу.
type Seg = {ax: number; az: number; bx: number; bz: number; wa: number; wb: number};
const crackLine = (x0: number, z0: number, dirX: number, dirZ: number, n: number, w0: number, seed: number): Seg[] => {
	const pts: [number, number, number][] = [];
	for (let k = 0; k <= n; k++) {
		const side = jag(k, 3, seed) * 2.2 + jag(k, 1, seed + 1) * 0.7;
		pts.push([x0 + dirX * 2 * k - dirZ * side, z0 + dirZ * 2 * k + dirX * side, w0 * (1 - k / (n + 1)) + 0.35]);
	}
	return pts.slice(1).map((p, k) => ({ax: pts[k][0], az: pts[k][1], bx: p[0], bz: p[1], wa: pts[k][2], wb: p[2]}));
};
const MAIN = crackLine(RIFT_ROWS[8].cx, RIFT.z - 1, 0, -1, 16, 2.6, 31);
export const FISSURE: Seg[] = [
	...MAIN,
	...crackLine(MAIN[5].bx, MAIN[5].bz, 0.75, -0.66, 6, 1.1, 41),
	...crackLine(MAIN[9].bx, MAIN[9].bz, -0.8, -0.6, 5, 0.9, 51),
	...crackLine(MAIN[1].bx, MAIN[1].bz, -0.9, 0.2, 5, 1.2, 61),
];

// расстояние до края трещины: < 0 — внутри
export const fissureDist = (x: number, z: number) => {
	let best = Infinity;
	for (const s of FISSURE) {
		const dx = s.bx - s.ax;
		const dz = s.bz - s.az;
		const k = Math.max(0, Math.min(1, ((x - s.ax) * dx + (z - s.az) * dz) / (dx * dx + dz * dz)));
		const d = Math.hypot(x - s.ax - dx * k, z - s.az - dz * k) - (s.wa + (s.wb - s.wa) * k);
		if (d < best) best = d;
	}
	return best;
};

// насколько близко к разлому (для выжженной земли): 0 — у самого подножия
export const nearRift = (x: number, z: number) => Math.min(Math.hypot((x - RIFT.x) * 0.75, z - RIFT.z) - 2, fissureDist(x, z) * 2.2 + 1);

// ------------------------------------------------------------------ шейдер разлома
const riftVertex = /* glsl */ `
varying vec2 vP;
void main() {
	vP = position.xy;
	gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;

const riftFragment = /* glsl */ `
uniform sampler2D uLine;
uniform sampler2D uSwirl;
uniform vec4 uSwirlUv;
uniform float uLen, uWid, uOpen, uTime, uPulse;
uniform vec4 uBranch[8];
varying vec2 vP;
const float ROWS = ${RIFT.rows}.0;
const float STEP = ${RIFT.step};
const float Y0 = ${RIFT.y0}.0;
const float MID = ${MID};
float h1(float n) { return fract(sin(n * 91.345) * 47453.5453); }
float jag(float x, float seed) { float i = floor(x); return mix(h1(i + seed * 17.0), h1(i + 1.0 + seed * 17.0), fract(x)) * 2.0 - 1.0; }
vec4 line(float row) { return texture2D(uLine, vec2((clamp(row, 0.0, ROWS - 1.0) + 0.5) / ${TEX_W}.0, 0.5)); }
void main() {
	// пиксели по полблока
	float row = floor((vP.y - Y0) / STEP);
	float px = (floor(vP.x / STEP) + 0.5) * STEP;
	float py = Y0 + (row + 0.5) * STEP;
	vec4 L = line(row);
	float s = (row + 0.5) / ROWS;
	// докуда добежала трещина; за кончиками — гаснет
	float over = max(0.0, abs(s - MID) - uLen * 0.62) * ROWS * STEP;
	float inLen = step(over, 0.0) * step(0.0, row) * step(row, ROWS - 1.0) * step(0.001, uLen);
	float dx = px - L.r;
	float w = (dx < 0.0 ? L.g : L.b) * uWid * inLen;
	float wt = max(w, 0.3 * inLen);
	float ad = abs(dx);
	float pulse = 0.88 + 0.25 * uPulse + 0.06 * sin(uTime * 3.1 + py * 0.15);
	vec3 col = vec3(0.0);
	float a = 0.0;
	if (ad < wt) {
		float e = 1.0 - ad / wt; // 1 — центр, 0 — край
		vec2 suv = fract(vec2(px, py) / 8.0 + vec2(0.0, -uTime * 0.03));
		vec3 sw = texture2D(uSwirl, uSwirlUv.xy + suv * uSwirlUv.zw).rgb;
		float lum = clamp(dot(sw, vec3(0.45, 0.25, 0.3)) * 1.6, 0.0, 1.0);
		// пустота другого мира, по ней ползут малиновые потоки — у краёв гуще
		vec3 deep = vec3(0.09, 0.0, 0.14);
		vec3 mag = vec3(0.98, 0.14, 0.58);
		float flow = smoothstep(0.25, 0.9, lum) * (0.35 + 0.65 * smoothstep(0.75, 0.15, e));
		vec3 c = mix(deep, mag, flow);
		// тонкий раскалённый шов — пока разлом только трескается
		c = mix(c, vec3(1.0, 0.86, 0.98), smoothstep(0.8, 0.97, e) * (1.0 - 0.85 * uWid));
		c += vec3(1.0, 0.32, 0.72) * smoothstep(0.22, 0.0, e) * 1.2;
		col = c * pulse;
		a = 1.0;
	} else {
		float o = ad - wt;
		float g = exp(-o / (0.7 + 0.18 * w)) * 0.95 + exp(-o / 7.0) * 0.13 * uWid;
		g *= exp(-over / 2.5) * step(0.001, uLen);
		col = vec3(1.0, 0.16, 0.48) * g * pulse;
	}
	// молнии-трещины от краёв разлома в небо, мерцают
	for (int i = 0; i < 8; i++) {
		vec4 b = uBranch[i];
		float side = sign(b.y);
		float len = abs(b.y) * uWid;
		if (len < 0.1) continue;
		vec4 Lb = line(floor((b.x - Y0) / STEP));
		float edge = Lb.r + side * (side < 0.0 ? Lb.g : Lb.b) * uWid;
		float u = side * (px - edge);
		if (u < -0.5 || u > len) continue;
		float yc = b.x + b.z * u + jag(u / 1.6, b.w) * 0.9 + jag(u / 0.6, b.w + 3.0) * 0.25;
		float d = abs(py - yc);
		float k = 1.0 - max(u, 0.0) / len;
		float flick = 0.55 + 0.45 * step(0.35, h1(floor(uTime * 14.0) + b.w * 7.0));
		float th = 0.12 + 0.3 * k;
		if (d < th) col += vec3(1.0, 0.6, 0.92) * 1.3 * flick;
		col += vec3(1.0, 0.15, 0.55) * exp(-d / 0.7) * 0.45 * k * flick;
	}
	gl_FragColor = vec4(col, a);
}`;

// таблица рядов для шейдера: R — центр, G/B — ширина влево/вправо
const lineTexture = () => {
	const data = new Float32Array(TEX_W * 4);
	RIFT_ROWS.forEach((r, i) => data.set([r.cx, r.wl, r.wr, 1], i * 4));
	const tex = new THREE.DataTexture(data, TEX_W, 1, THREE.RGBAFormat, THREE.FloatType);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.needsUpdate = true;
	return tex;
};

// ответвления: высота, сторона×длина, наклон, зерно
const BRANCHES = [
	[62, -14, 0.55, 1],
	[48, 12, 0.35, 2],
	[30, -10, -0.2, 3],
	[78, 9, 0.8, 4],
	[20, 8, 0.15, 5],
	[90, -6, 0.9, 6],
	[56, 7, -0.3, 7],
	[38, -16, 0.25, 8],
].map(([y, l, sl, sd]) => new THREE.Vector4(y, l, sl, sd));

const W = 64; // ширина плоскости с сиянием
const H = RIFT.rows * RIFT.step;

// ------------------------------------------------------------------ обломки вокруг
const DEBRIS_KINDS: BlockId[] = ['netherrack', 'obsidian', 'snow', 'stone', 'dirt', 'nylium', 'crying', 'magma'];
const DEBRIS_PER = 14;
type Piece = {ang: number; rad: number; y0: number; speed: number; size: number; spin: THREE.Vector3; phase: number};
const PIECES: Piece[][] = DEBRIS_KINDS.map((_, k) => {
	const rnd = mulberry32(900 + k * 31);
	return Array.from({length: DEBRIS_PER}, () => ({
		ang: rnd() * Math.PI * 2,
		rad: 5 + Math.pow(rnd(), 0.7) * 26,
		y0: rnd() * 70,
		speed: 0.25 + rnd() * 0.7,
		size: 0.45 + Math.pow(rnd(), 2.5) * 1.6,
		spin: new THREE.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).multiplyScalar(1.6),
		phase: rnd() * 10,
	}));
});

// куб блока с UV из атласа
const blockGeometry = (atlas: Atlas, id: BlockId) => {
	const g = new THREE.BoxGeometry(1, 1, 1);
	const uv = g.getAttribute('uv') as THREE.BufferAttribute;
	const f = BLOCKS[id];
	// порядок граней BoxGeometry: +x, -x, +y, -y, +z, -z
	const names = [f.side, f.side, f.top, f.bottom, f.side, f.side];
	const A = atlas.size;
	for (let face = 0; face < 6; face++) {
		const [tx, ty] = atlas.tile[names[face]];
		for (let v = 0; v < 4; v++) {
			const i = face * 4 + v;
			uv.setXY(i, (tx + uv.getX(i) * 16) / A, 1 - (ty + (1 - uv.getY(i)) * 16) / A);
		}
	}
	return g;
};

const Debris: React.FC<{t: number; open: number; atlas: Atlas}> = ({t, open, atlas}) => {
	const meshes = useMemo(() => {
		const mat = new THREE.MeshLambertMaterial({map: atlas.tex, emissive: '#2a0828'});
		return DEBRIS_KINDS.map((id) => new THREE.InstancedMesh(blockGeometry(atlas, id), mat, DEBRIS_PER));
	}, [atlas]);
	useLayoutEffect(() => {
		const m = new THREE.Matrix4();
		const q = new THREE.Quaternion();
		const e = new THREE.Euler();
		const p = new THREE.Vector3();
		const sc = new THREE.Vector3();
		meshes.forEach((mesh, k) => {
			PIECES[k].forEach((pc, i) => {
				// всплывают по спирали; уходя вверх, уменьшаются и возвращаются снизу
				const cyc = 70;
				const y = (pc.y0 + t * pc.speed * 1.4) % cyc;
				const a = pc.ang + t * 0.05 * (pc.rad < 14 ? 1.6 : 1) + Math.sin(t * 0.3 + pc.phase) * 0.05;
				p.set(RIFT.x + Math.cos(a) * pc.rad * 1.2, y - 1 + Math.sin(t * 0.8 + pc.phase) * 0.4, RIFT.z + Math.sin(a) * pc.rad * 0.55);
				e.set(pc.spin.x * t + pc.phase, pc.spin.y * t, pc.spin.z * t);
				q.setFromEuler(e);
				const grow = Math.min(1, Math.max(0, (open - 0.3) / 0.5 - (pc.rad / 30) * 0.4)) * Math.min(1, y / 3, (cyc - y) / 8);
				sc.setScalar(pc.size * Math.max(0, grow));
				m.compose(p, q, sc);
				mesh.setMatrixAt(i, m);
			});
			mesh.instanceMatrix.needsUpdate = true;
		});
	});
	return (
		<>
			{meshes.map((mesh, k) => (
				<primitive key={k} object={mesh} frustumCulled={false} />
			))}
		</>
	);
};

// ------------------------------------------------------------------ искры из разлома
const EMBERS = 900;
const Embers: React.FC<{t: number; open: number}> = ({t, open}) => {
	const seeds = useMemo(() => {
		const rnd = mulberry32(4242);
		return Array.from({length: EMBERS}, () => ({
			row: Math.floor(Math.pow(rnd(), 1.3) * RIFT.rows * 0.85),
			side: rnd() * 2 - 1,
			vx: (rnd() - 0.5) * 3,
			vy: 0.2 + rnd() * 1.8,
			vz: -(1.5 + rnd() * 4.5),
			life: 3 + rnd() * 5,
			phase: rnd(),
			hot: rnd(),
		}));
	}, []);
	const geo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(EMBERS * 3), 3));
		g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(EMBERS * 3), 3));
		return g;
	}, []);
	const mat = useMemo(() => new THREE.PointsMaterial({size: 0.22, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}), []);
	const {len, wid} = riftShape(open);
	useLayoutEffect(() => {
		const pos = geo.getAttribute('position') as THREE.BufferAttribute;
		const col = geo.getAttribute('color') as THREE.BufferAttribute;
		const hot = new THREE.Color('#fff0fa');
		const pink = new THREE.Color('#ff3fa8');
		const ember = new THREE.Color('#ff6a2a');
		const c = new THREE.Color();
		seeds.forEach((sd, i) => {
			const r = RIFT_ROWS[sd.row];
			const s = (sd.row + 0.5) / RIFT.rows;
			const alive = Math.abs(s - MID) < len * 0.62 && wid > 0.05;
			const age = (t / sd.life + sd.phase) % 1;
			const a = age * sd.life;
			const w = (sd.side < 0 ? r.wl : r.wr) * wid;
			pos.setXYZ(i, r.cx + sd.side * w * 0.8 + sd.vx * a + Math.sin(a * 2 + i) * 0.3, r.y + sd.vy * a + Math.sin(a * 1.3 + i) * 0.4, RIFT.z + sd.vz * a);
			const fade = alive ? Math.min(1, age * 6) * (1 - age) * open : 0;
			c.copy(sd.hot > 0.75 ? hot : sd.hot > 0.3 ? pink : ember).multiplyScalar(fade * 1.4);
			col.setXYZ(i, c.r, c.g, c.b);
		});
		pos.needsUpdate = true;
		col.needsUpdate = true;
	});
	return <points geometry={geo} material={mat} frustumCulled={false} />;
};

// ------------------------------------------------------------------ свечение трещины в земле
// Лента вдоль трещины: снизу яркая, кверху гаснет — свет из-под земли.
const glowVertex = /* glsl */ `
attribute float aK;
varying float vK;
varying vec3 vW;
void main() {
	vK = aK;
	vec4 w = modelMatrix * vec4(position, 1.0);
	vW = w.xyz;
	gl_Position = projectionMatrix * viewMatrix * w;
}`;
const glowFragment = /* glsl */ `
uniform float uOpen, uTime, uFront;
varying float vK;
varying vec3 vW;
void main() {
	float y = clamp((vW.y + 5.0) / 8.0, 0.0, 1.0);
	float flick = 0.8 + 0.2 * sin(uTime * 4.0 + vW.z * 0.7) * sin(uTime * 2.3 + vW.x);
	// трещина бежит от разлома на север: светится только позади фронта, у самого фронта — ярче
	float d = vW.z - uFront;
	if (d < 0.0) discard;
	float edge = 1.0 + 2.5 * exp(-d * 0.8);
	float g = (1.0 - y) * 1.4 * flick * uOpen * vK * edge;
	gl_FragColor = vec4(vec3(1.0, 0.22, 0.42) * g, 1.0);
}`;

const crackGlowGeometry = () => {
	const pos: number[] = [];
	const k: number[] = [];
	const idx: number[] = [];
	for (const s of FISSURE) {
		const b = pos.length / 3;
		pos.push(s.ax, -5, s.az, s.bx, -5, s.bz, s.bx, 3, s.bz, s.ax, 3, s.az);
		k.push(Math.min(1, s.wa), Math.min(1, s.wb), Math.min(1, s.wb), Math.min(1, s.wa));
		idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
	}
	const g = new THREE.BufferGeometry();
	g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
	g.setAttribute('aK', new THREE.Float32BufferAttribute(k, 1));
	g.setIndex(idx);
	return g;
};

// ------------------------------------------------------------------ всё вместе
export type RiftAssets = {atlas: Atlas; portalTex: THREE.Texture};

export const Rift: React.FC<{t: number; open: number; pulse?: number; front?: number; cam: THREE.Vector3; assets: RiftAssets}> = ({t, open, pulse = 0, front = -1000, cam, assets}) => {
	const mat = useMemo(
		() =>
			new THREE.ShaderMaterial({
				vertexShader: riftVertex,
				fragmentShader: riftFragment,
				uniforms: {
					uLine: {value: lineTexture()},
					uSwirl: {value: assets.portalTex},
					uSwirlUv: {value: new THREE.Vector4()},
					uLen: {value: 0},
					uWid: {value: 0},
					uOpen: {value: 0},
					uTime: {value: 0},
					uPulse: {value: 0},
					uBranch: {value: BRANCHES},
				},
				transparent: true,
				depthWrite: false,
				side: THREE.DoubleSide,
				blending: THREE.CustomBlending,
				blendSrc: THREE.OneFactor,
				blendDst: THREE.OneMinusSrcAlphaFactor,
				fog: false,
			}),
		[assets.portalTex],
	);
	const geo = useMemo(() => new THREE.PlaneGeometry(W, H, 1, 1).translate(0, RIFT.y0 + H / 2, 0), []);
	const glowMat = useMemo(
		() =>
			new THREE.ShaderMaterial({
				vertexShader: glowVertex,
				fragmentShader: glowFragment,
				uniforms: {uOpen: {value: 0}, uTime: {value: 0}, uFront: {value: -1000}},
				transparent: true,
				depthWrite: false,
				side: THREE.DoubleSide,
				blending: THREE.AdditiveBlending,
				fog: false,
			}),
		[],
	);
	const glowGeo = useMemo(crackGlowGeometry, []);
	const {len, wid} = riftShape(open);
	const tx = assets.portalTex;
	const u = mat.uniforms;
	u.uSwirlUv.value.set(tx.offset.x, tx.offset.y, tx.repeat.x, tx.repeat.y);
	u.uLen.value = len;
	u.uWid.value = wid;
	u.uOpen.value = open;
	u.uTime.value = t;
	u.uPulse.value = pulse;
	glowMat.uniforms.uOpen.value = wid;
	glowMat.uniforms.uTime.value = t;
	glowMat.uniforms.uFront.value = front;
	// плоскость поворачивается к камере вокруг вертикали
	const yaw = Math.atan2(cam.x - RIFT.x, cam.z - RIFT.z);
	if (open <= 0.001) return null;
	return (
		<group>
			<mesh geometry={geo} material={mat} position={[0, 0, RIFT.z]} rotation={[0, yaw, 0]} renderOrder={2} frustumCulled={false} />
			<mesh geometry={glowGeo} material={glowMat} renderOrder={3} />
			<Debris t={t} open={open} atlas={assets.atlas} />
			<Embers t={t} open={open} />
		</group>
	);
};

// Свет разлома: малиновый у подножия и контровой с юга на всё поле
export const RiftLights: React.FC<{open: number; pulse?: number}> = ({open, pulse = 0}) => {
	const {wid} = riftShape(open);
	const k = wid * (0.9 + 0.3 * pulse);
	if (k <= 0.001) return null;
	return (
		<>
			<pointLight position={[RIFT.x, 8, RIFT.z - 8]} color="#ff3cb4" intensity={420 * k} distance={70} decay={1.4} />
			<pointLight position={[RIFT.x, 0.5, RIFT.z - 24]} color="#ff4060" intensity={60 * k} distance={22} decay={1.4} />
			<directionalLight position={[RIFT.x, 40, RIFT.z + 60]} color="#d24cff" intensity={0.55 * k * Math.PI} />
		</>
	);
};
