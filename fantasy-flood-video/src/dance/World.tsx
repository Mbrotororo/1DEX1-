import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {mulberry32} from '../lib/rng';
import {beatAt, kickPulse} from './timeline';
import {blockTextures, floorTextures, radialTexture, starsTexture} from './textures';

// Новогодний мир: ночное небо с сиянием, пол из плит, ёлки с гирляндами,
// подарки, дальний лес, снег. Плюс неоновые панели света для «тёмных» кадров.

const dummy = new THREE.Object3D();
const tmpColor = new THREE.Color();

// ---------------------------------------------------------------- небо
const skyVertex = /* glsl */ `
varying vec3 vDir;
void main() {
	vDir = normalize(position);
	gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;

const skyFragment = /* glsl */ `
uniform float uTime;
uniform float uDim;
uniform sampler2D uStars;
varying vec3 vDir;
void main() {
	vec3 d = normalize(vDir);
	float h = d.y;
	vec3 horizon = vec3(0.07, 0.24, 0.30);
	vec3 mid = vec3(0.03, 0.10, 0.17);
	vec3 zenith = vec3(0.012, 0.025, 0.07);
	vec3 col = mix(horizon, mid, smoothstep(-0.02, 0.18, h));
	col = mix(col, zenith, smoothstep(0.18, 0.7, h));
	if (h < 0.0) col = mix(horizon, vec3(0.02, 0.06, 0.09), smoothstep(0.0, -0.2, h));

	// северное сияние: несколько колышущихся лент
	float az = atan(d.z, d.x);
	float a = 0.0;
	for (int i = 0; i < 3; i++) {
		float fi = float(i);
		float y0 = 0.16 + fi * 0.07 + 0.03 * sin(az * (3.0 + fi) + uTime * (0.25 + fi * 0.07));
		float band = exp(-pow((h - y0) / (0.035 + 0.012 * fi), 2.0));
		float flick = 0.6 + 0.4 * sin(az * (11.0 + fi * 5.0) - uTime * (0.6 + fi * 0.2));
		a += band * flick * (0.55 - fi * 0.12);
	}
	vec3 aur = mix(vec3(0.15, 1.0, 0.65), vec3(0.25, 0.65, 1.0), smoothstep(0.15, 0.35, h));
	col += aur * a * 0.55 * smoothstep(-0.3, 0.6, sin(az * 0.8 + 0.6));

	// звёзды
	vec2 uv = vec2(az / 6.2831853 + 0.5, clamp(1.0 - h, 0.0, 1.0));
	float s = texture2D(uStars, uv * vec2(2.0, 1.0)).r;
	float tw = 0.65 + 0.35 * sin(uTime * 3.0 + uv.x * 400.0);
	col += vec3(s * tw) * smoothstep(0.1, 0.45, h);

	gl_FragColor = vec4(col * uDim, 1.0);
}`;

export const Sky: React.FC<{t: number; dim: number}> = ({t, dim}) => {
	const stars = useMemo(() => starsTexture(), []);
	const mat = useMemo(
		() =>
			new THREE.ShaderMaterial({
				vertexShader: skyVertex,
				fragmentShader: skyFragment,
				uniforms: {uTime: {value: 0}, uDim: {value: 1}, uStars: {value: stars}},
				side: THREE.BackSide,
				depthWrite: false,
				fog: false,
			}),
		[stars],
	);
	mat.uniforms.uTime.value = t;
	mat.uniforms.uDim.value = dim;
	return (
		<mesh material={mat} renderOrder={-10}>
			<sphereGeometry args={[300, 48, 24]} />
		</mesh>
	);
};

// ---------------------------------------------------------------- пол
export const Floor: React.FC<{t: number; neon: number}> = ({t, neon}) => {
	const tex = useMemo(() => {
		const f = floorTextures();
		f.map.repeat.set(16, 16);
		f.emissive.repeat.set(16, 16);
		return f;
	}, []);
	const mat = useMemo(
		() => new THREE.MeshLambertMaterial({map: tex.map, emissiveMap: tex.emissive, emissive: new THREE.Color('#55d8ff')}),
		[tex],
	);
	mat.emissiveIntensity = 0.9 + kickPulse(t) * 1.4 + neon * 0.6;
	return (
		<mesh material={mat} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}>
			<planeGeometry args={[128, 128]} />
		</mesh>
	);
};

// ---------------------------------------------------------------- ёлки
const V = 0.5; // размер вокселя ёлки

type Tree = {x: number; z: number; tiers: number; seed: number};

const buildTree = (tree: Tree) => {
	const leaves: [number, number, number][] = [];
	const trunk: [number, number, number][] = [];
	const set = new Set<string>();
	for (let y = 0; y < 3; y++) trunk.push([0, y, 0]);
	let y = 2;
	let r = tree.tiers + 2.6;
	for (let tier = 0; tier < tree.tiers; tier++) {
		const rows = 4;
		for (let i = 0; i < rows; i++) {
			const rr = r - i * 0.75;
			const ir = Math.ceil(rr);
			for (let x = -ir; x <= ir; x++) {
				for (let z = -ir; z <= ir; z++) {
					if (x * x + z * z <= rr * rr) {
						leaves.push([x, y, z]);
						set.add(`${x},${y},${z}`);
					}
				}
			}
			y++;
		}
		r -= 1.3;
	}
	// верхушка
	for (let i = 0; i < 2; i++) {
		leaves.push([0, y, 0]);
		set.add(`0,${y},0`);
		y++;
	}
	const top = y;
	const isTop = (p: [number, number, number]) => !set.has(`${p[0]},${p[1] + 1},${p[2]}`);
	// лампочки гирлянды — на внешних кубиках по спирали
	const rnd = mulberry32(tree.seed);
	const lights: {p: [number, number, number]; c: number}[] = [];
	const outer = leaves.filter(
		(p) =>
			!set.has(`${p[0] + 1},${p[1]},${p[2]}`) ||
			!set.has(`${p[0] - 1},${p[1]},${p[2]}`) ||
			!set.has(`${p[0]},${p[1]},${p[2] + 1}`) ||
			!set.has(`${p[0]},${p[1]},${p[2] - 1}`),
	);
	for (const p of outer) {
		const ang = Math.atan2(p[2], p[0]);
		const spiral = (ang / (Math.PI * 2) + p[1] / 5) % 1;
		if ((Math.abs(spiral) < 0.12 || Math.abs(spiral) > 0.88) && rnd() < 0.85) {
			const len = Math.hypot(p[0], p[2]) || 1;
			lights.push({
				p: [p[0] + (p[0] / len) * 0.55, p[1] - 0.25, p[2] + (p[2] / len) * 0.55],
				c: Math.floor(rnd() * 5),
			});
		}
	}
	return {
		snowy: leaves.filter(isTop),
		green: leaves.filter((p) => !isTop(p)),
		trunk,
		lights,
		top,
	};
};

const TREES: Tree[] = [
	{x: -7.6, z: -5.2, tiers: 3, seed: 1},
	{x: 7.8, z: -5.6, tiers: 3, seed: 2},
	{x: -11.5, z: -10.5, tiers: 3, seed: 3},
	{x: 12, z: -11, tiers: 3, seed: 4},
	{x: -5.2, z: -13.5, tiers: 2, seed: 5},
	{x: 5.6, z: -14, tiers: 2, seed: 6},
];

const LIGHT_COLORS = ['#ff3b4a', '#ffd23b', '#3bd8ff', '#ff5ad8', '#6dff7a'];

const Instanced: React.FC<{
	positions: [number, number, number][];
	size: number;
	material: THREE.Material;
}> = ({positions, size, material}) => {
	const ref = useRef<THREE.InstancedMesh>(null);
	const geo = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	useLayoutEffect(() => {
		const m = ref.current;
		if (!m) return;
		positions.forEach((p, i) => {
			dummy.position.set(p[0], p[1], p[2]);
			dummy.scale.setScalar(size);
			dummy.updateMatrix();
			m.setMatrixAt(i, dummy.matrix);
		});
		m.instanceMatrix.needsUpdate = true;
	}, [positions, size]);
	return <instancedMesh ref={ref} args={[geo, material, positions.length]} />;
};

// Светящиеся точки (ореолы лампочек, звёзд): одна сетка точек с цветами
const GlowPoints: React.FC<{
	positions: [number, number, number][];
	colors: string[];
	size: number;
	intensities: number[];
}> = ({positions, colors, size, intensities}) => {
	const tex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)', 64, 0.15), []);
	const geo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		g.setAttribute('position', new THREE.Float32BufferAttribute(positions.flat(), 3));
		g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(positions.length * 3), 3));
		return g;
	}, [positions]);
	const mat = useMemo(
		() =>
			new THREE.PointsMaterial({
				size,
				map: tex,
				vertexColors: true,
				transparent: true,
				blending: THREE.AdditiveBlending,
				depthWrite: false,
				sizeAttenuation: true,
				fog: false,
			}),
		[size, tex],
	);
	useLayoutEffect(() => {
		const attr = geo.getAttribute('color') as THREE.BufferAttribute;
		for (let i = 0; i < positions.length; i++) {
			tmpColor.set(colors[i]).multiplyScalar(intensities[i]);
			attr.setXYZ(i, tmpColor.r, tmpColor.g, tmpColor.b);
		}
		attr.needsUpdate = true;
	});
	return <points geometry={geo} material={mat} />;
};

export const Trees: React.FC<{t: number}> = ({t}) => {
	const tex = useMemo(() => blockTextures(), []);
	const mats = useMemo(
		() => ({
			leaves: new THREE.MeshLambertMaterial({map: tex.leaves}),
			snowy: new THREE.MeshLambertMaterial({map: tex.snowLeaves}),
			bark: new THREE.MeshLambertMaterial({map: tex.bark}),
			star: new THREE.MeshBasicMaterial({color: '#ffd84a'}),
			bulb: LIGHT_COLORS.map((c) => new THREE.MeshBasicMaterial({color: c})),
		}),
		[tex],
	);
	const data = useMemo(() => {
		const green: [number, number, number][] = [];
		const snowy: [number, number, number][] = [];
		const trunk: [number, number, number][] = [];
		const bulbs: [number, number, number][][] = LIGHT_COLORS.map(() => []);
		const glowPos: [number, number, number][] = [];
		const glowCol: string[] = [];
		const glowPhase: number[] = [];
		const stars: [number, number, number][] = [];
		for (const tree of TREES) {
			const b = buildTree(tree);
			const w = (p: [number, number, number]): [number, number, number] => [
				tree.x + p[0] * V,
				p[1] * V + V / 2,
				tree.z + p[2] * V,
			];
			b.green.forEach((p) => green.push(w(p)));
			b.snowy.forEach((p) => snowy.push(w(p)));
			b.trunk.forEach((p) => trunk.push(w(p)));
			b.lights.forEach((l, i) => {
				const p = w(l.p);
				bulbs[l.c].push(p);
				glowPos.push(p);
				glowCol.push(LIGHT_COLORS[l.c]);
				glowPhase.push((i * 7 + tree.seed * 3) % 5);
			});
			stars.push([tree.x, b.top * V + V * 0.9, tree.z]);
		}
		return {green, snowy, trunk, bulbs, glowPos, glowCol, glowPhase, stars};
	}, []);

	// гирлянда мигает волной по долям
	const beat = beatAt(t);
	const intens = data.glowPhase.map((ph) => {
		const k = Math.sin((beat * 0.5 + ph * 0.4) * Math.PI);
		return 0.35 + 0.65 * Math.max(0, k);
	});
	const starGlow = data.stars.map(() => 0.9 + kickPulse(t) * 0.6);

	return (
		<group>
			<Instanced positions={data.green} size={V} material={mats.leaves} />
			<Instanced positions={data.snowy} size={V} material={mats.snowy} />
			<Instanced positions={data.trunk} size={V} material={mats.bark} />
			{data.bulbs.map((list, i) => (
				<Instanced key={i} positions={list} size={0.2} material={mats.bulb[i]} />
			))}
			{data.stars.map((p, i) => (
				<group key={i} position={p} rotation={[0, t * 0.8 + i, 0]}>
					<mesh material={mats.star}>
						<boxGeometry args={[0.3, 0.9, 0.3]} />
					</mesh>
					<mesh material={mats.star}>
						<boxGeometry args={[0.9, 0.3, 0.3]} />
					</mesh>
					<mesh material={mats.star}>
						<boxGeometry args={[0.3, 0.3, 0.9]} />
					</mesh>
				</group>
			))}
			<GlowPoints positions={data.glowPos} colors={data.glowCol} size={0.85} intensities={intens} />
			<GlowPoints positions={data.stars} colors={data.stars.map(() => '#ffcf4a')} size={3.2} intensities={starGlow} />
		</group>
	);
};

// ---------------------------------------------------------------- подарки
const GIFTS: {p: [number, number, number]; s: number; box: string; ribbon: string; r: number}[] = [
	{p: [-6.0, 0, -3.6], s: 0.8, box: '#d42332', ribbon: '#ffd34a', r: 0.3},
	{p: [-5.1, 0, -4.4], s: 0.55, box: '#1fa0c9', ribbon: '#ffffff', r: -0.4},
	{p: [-6.4, 0, -2.7], s: 0.45, box: '#f2f2f2', ribbon: '#d42332', r: 0.8},
	{p: [6.1, 0, -3.9], s: 0.85, box: '#7a3cff', ribbon: '#ffd34a', r: -0.25},
	{p: [5.2, 0, -4.8], s: 0.5, box: '#d42332', ribbon: '#ffffff', r: 0.5},
	{p: [6.8, 0, -2.9], s: 0.5, box: '#2fbf6a', ribbon: '#d42332', r: 0.1},
];

export const Gifts: React.FC = () => (
	<group>
		{GIFTS.map((g, i) => (
			<group key={i} position={[g.p[0], g.s / 2, g.p[2]]} rotation={[0, g.r, 0]}>
				<mesh>
					<boxGeometry args={[g.s, g.s, g.s]} />
					<meshLambertMaterial color={g.box} />
				</mesh>
				<mesh>
					<boxGeometry args={[g.s * 1.02, g.s * 1.02, g.s * 0.16]} />
					<meshLambertMaterial color={g.ribbon} />
				</mesh>
				<mesh>
					<boxGeometry args={[g.s * 0.16, g.s * 1.02, g.s * 1.02]} />
					<meshLambertMaterial color={g.ribbon} />
				</mesh>
				<mesh position={[0, g.s * 0.58, 0]} rotation={[0, 0.78, 0]}>
					<boxGeometry args={[g.s * 0.42, g.s * 0.16, g.s * 0.16]} />
					<meshLambertMaterial color={g.ribbon} />
				</mesh>
			</group>
		))}
	</group>
);

// ---------------------------------------------------------------- дальний лес
export const Backdrop: React.FC = () => {
	const data = useMemo(() => {
		const rnd = mulberry32(55);
		const dark: [number, number, number, number, number][] = [];
		const snow: [number, number, number, number, number][] = [];
		for (let i = 0; i < 70; i++) {
			const ang = -Math.PI / 2 + (rnd() - 0.5) * Math.PI * 1.5;
			const r = 26 + rnd() * 26;
			const x = Math.sin(ang + Math.PI / 2) * r * 1.3;
			const z = -Math.abs(Math.cos(ang + Math.PI / 2)) * r - 8;
			const h = 4 + rnd() * 6;
			for (let k = 0; k < 4; k++) {
				const w = (1 - k * 0.22) * h * 0.45;
				const y = k * h * 0.24;
				dark.push([x, y + h * 0.12, z, w, h * 0.26]);
				snow.push([x, y + h * 0.26, z, w * 0.82, h * 0.05]);
			}
		}
		return {dark, snow};
	}, []);
	const darkMat = useMemo(() => new THREE.MeshLambertMaterial({color: '#123341'}), []);
	const snowMat = useMemo(() => new THREE.MeshLambertMaterial({color: '#dfeef7'}), []);
	const refDark = useRef<THREE.InstancedMesh>(null);
	const refSnow = useRef<THREE.InstancedMesh>(null);
	const geo = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	useLayoutEffect(() => {
		const fill = (m: THREE.InstancedMesh | null, list: [number, number, number, number, number][]) => {
			if (!m) return;
			list.forEach((p, i) => {
				dummy.position.set(p[0], p[1], p[2]);
				dummy.scale.set(p[3], p[4], p[3]);
				dummy.updateMatrix();
				m.setMatrixAt(i, dummy.matrix);
			});
			m.instanceMatrix.needsUpdate = true;
		};
		fill(refDark.current, data.dark);
		fill(refSnow.current, data.snow);
	}, [data]);
	return (
		<group>
			<instancedMesh ref={refDark} args={[geo, darkMat, data.dark.length]} />
			<instancedMesh ref={refSnow} args={[geo, snowMat, data.snow.length]} />
		</group>
	);
};

// ---------------------------------------------------------------- снег
const FLAKES = 2600;
// в общем танце (heavy -> 1) добавляются ещё хлопья, в том числе ближе к камере
const FLAKES_HEAVY = 6400;
const FLAKES_ALL = FLAKES + FLAKES_HEAVY;
export const Snow: React.FC<{t: number; heavy?: number}> = ({t, heavy = 0}) => {
	const tex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)', 64, 0.3), []);
	const seeds = useMemo(() => {
		const rnd = mulberry32(5150);
		return Array.from({length: FLAKES_ALL}, (_, i) => ({
			x: (rnd() - 0.5) * 34,
			y: rnd() * 14,
			z: i < FLAKES ? 8 - rnd() * 26 : 13 - rnd() * 31,
			v: 0.45 + rnd() * 0.7,
			ph: rnd() * Math.PI * 2,
			sw: 0.2 + rnd() * 0.5,
		}));
	}, []);
	const geo = useMemo(() => {
		const g = new THREE.BufferGeometry();
		g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(FLAKES_ALL * 3), 3));
		return g;
	}, []);
	const mat = useMemo(
		() =>
			new THREE.PointsMaterial({
				size: 0.09,
				map: tex,
				transparent: true,
				depthWrite: false,
				color: '#f2f8ff',
				opacity: 0.95,
			}),
		[tex],
	);
	const count = FLAKES + Math.round(FLAKES_HEAVY * heavy);
	mat.size = 0.09 + 0.03 * heavy;
	useLayoutEffect(() => {
		const a = geo.getAttribute('position') as THREE.BufferAttribute;
		geo.setDrawRange(0, count);
		for (let i = 0; i < count; i++) {
			const s = seeds[i];
			let y = (s.y - s.v * t) % 14;
			if (y < 0) y += 14;
			a.setXYZ(i, s.x + Math.sin(t * 0.8 + s.ph) * s.sw + t * 0.12, y, s.z + Math.cos(t * 0.6 + s.ph) * s.sw * 0.5);
		}
		a.needsUpdate = true;
	}, [t, geo, seeds, count]);
	return <points geometry={geo} material={mat} frustumCulled={false} />;
};

// Крупные размытые хлопья у самой камеры — дают глубину кадра
const BOKEH = 26;
const BOKEH_HEAVY = 34;
export const Bokeh: React.FC<{t: number; camPos: THREE.Vector3; camQuat: THREE.Quaternion; heavy?: number}> = ({t, camPos, camQuat, heavy = 0}) => {
	const tex = useMemo(() => radialTexture('rgba(255,255,255,0.9)', 'rgba(255,255,255,0)', 64, 0.5), []);
	const seeds = useMemo(() => {
		const rnd = mulberry32(808);
		return Array.from({length: BOKEH + BOKEH_HEAVY}, () => ({
			x: (rnd() - 0.5) * 3.4,
			y: rnd() * 2.4,
			d: 1.3 + rnd() * 1.6,
			v: 0.12 + rnd() * 0.2,
			s: 0.06 + rnd() * 0.1,
			ph: rnd() * 6,
		}));
	}, []);
	return (
		<group position={camPos} quaternion={camQuat}>
			{seeds.slice(0, BOKEH + Math.round(BOKEH_HEAVY * heavy)).map((s, i) => {
				let y = (s.y - s.v * t) % 2.4;
				if (y < 0) y += 2.4;
				return (
					<mesh key={i} position={[s.x + Math.sin(t * 0.5 + s.ph) * 0.15, y - 1.2, -s.d]}>
						<planeGeometry args={[s.s, s.s]} />
						<meshBasicMaterial map={tex} transparent opacity={0.55} depthWrite={false} fog={false} />
					</mesh>
				);
			})}
		</group>
	);
};

// ---------------------------------------------------------------- неоновая сцена
// Панели белого света за танцорами (как в эдитах) и лучи прожекторов сверху
const PILLARS: [number, number, number][] = [
	// x, высота, ширина
	[-4.8, 1.6, 0.7],
	[-3.3, 3.0, 0.6],
	[-1.15, 2.1, 0.55],
	[0, 4.2, 0.7],
	[1.15, 2.1, 0.55],
	[3.3, 3.0, 0.6],
	[4.8, 1.6, 0.7],
];

export const NeonStage: React.FC<{t: number; on: number; low?: boolean}> = ({t, on, low = false}) => {
	const glow = useMemo(() => radialTexture('rgba(190,120,255,1)', 'rgba(120,60,255,0)', 128, 0.25), []);
	const square = useMemo(() => {
		const c = document.createElement('canvas');
		c.width = 128;
		c.height = 128;
		const g = c.getContext('2d')!;
		g.shadowColor = 'rgba(200,140,255,1)';
		g.shadowBlur = 14;
		g.strokeStyle = 'rgba(255,255,255,1)';
		g.lineWidth = 6;
		g.strokeRect(22, 22, 84, 84);
		const tx = new THREE.CanvasTexture(c);
		tx.colorSpace = THREE.SRGBColorSpace;
		return tx;
	}, []);
	const beamMat = useMemo(
		() =>
			new THREE.ShaderMaterial({
				uniforms: {uColor: {value: new THREE.Color('#c38bff')}, uAlpha: {value: 0.3}},
				vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
				fragmentShader: `uniform vec3 uColor; uniform float uAlpha; varying vec2 vUv;
				void main(){ float edge = 1.0 - abs(vUv.x - 0.5) * 2.0; float a = pow(vUv.y, 1.6) * pow(edge, 0.6) * uAlpha; gl_FragColor = vec4(uColor * a, a); }`,
				transparent: true,
				blending: THREE.AdditiveBlending,
				depthWrite: false,
				side: THREE.DoubleSide,
				fog: false,
			}),
		[],
	);
	if (on <= 0.01) return null;
	const k = kickPulse(t);
	beamMat.uniforms.uAlpha.value = 0.22 * on;
	return (
		<group>
			{PILLARS.map(([x, h, w], i) => {
				const hh = h * (low && Math.abs(x) < 2 ? 0.42 : 1) * (1 + k * 0.08 * ((i % 2) + 1));
				return (
					<group key={i} position={[x, 0, -2.7 - Math.abs(x) * 0.12]}>
						<mesh position={[0, hh / 2, 0]}>
							<boxGeometry args={[w, hh, 0.22]} />
							<meshBasicMaterial color="#f3fbff" fog={false} transparent opacity={0.92 * on} />
						</mesh>
						<mesh position={[0, hh / 2, -0.2]}>
							<planeGeometry args={[w * 4.5, hh * 1.8]} />
							<meshBasicMaterial map={glow} transparent opacity={0.85 * on} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
						</mesh>
					</group>
				);
			})}
			{/* квадраты света под ногами */}
			{[-1.75, 0, 1.75].map((x, i) => (
				<mesh key={`sq${i}`} position={[x, 0.02, i === 1 ? 0 : -0.55]} rotation={[-Math.PI / 2, 0, 0]}>
					<planeGeometry args={[1.5, 1.5]} />
					<meshBasicMaterial map={square} transparent opacity={(0.7 + k * 0.3) * on} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
				</mesh>
			))}
			{/* лучи прожекторов */}
			{[-3.5, -1.2, 1.2, 3.5].map((x, i) => (
				<mesh
					key={`beam${i}`}
					position={[x, 4.6, -1.5]}
					rotation={[0.15, 0, Math.sin(t * 0.9 + i * 1.7) * 0.35 + (x > 0 ? -0.2 : 0.2)]}
					material={beamMat}
				>
					<planeGeometry args={[1.6, 9.5]} />
				</mesh>
			))}
		</group>
	);
};
