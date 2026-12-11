import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {mulberry32} from '../lib/rng';

// Искры и частицы ударов. Всё считается от момента удара: где и куда летит
// каждая искра, знает только номер вспышки и её зерно — кадры детерминированы.
//
//  clash  — металл о металл: сноп раскалённых искр во все стороны + вспышка
//  armor  — удар по броне: искры веером от брони + крит-частицы Minecraft
//  shield — удар в щит: искры + щепки
//  magic  — зачарованное оружие: голубые «магические криты»
//  smash  — удар булавой с высоты: снег кольцом во все стороны
//  blood  — брызги крови (пиксельные капли, падают и остаются на снегу)
//  gush   — струя из раны: узкий пучок капель
//  pool   — лужа крови на снегу: растёт и лежит до конца сцены
export type BurstKind = 'clash' | 'armor' | 'shield' | 'magic' | 'smash' | 'portal' | 'totem' | 'shieldbreak' | 'fire' | 'bolt' | 'crumbs' | 'blood' | 'gush' | 'pool';
export type Burst = {t: number; pos: THREE.Vector3; dir: THREE.Vector3; kind: BurstKind; power?: number; seed: number};

const G = 15; // гравитация искр, блоков/с²
const LIFE = 1.0; // сколько живёт вспышка целиком

type Particle = {
	v: THREE.Vector3; // начальная скорость
	life: number;
	type: 'streak' | 'crit' | 'chip' | 'magic' | 'snow' | 'portal' | 'totem' | 'ember' | 'plank' | 'drop' | 'pool';
	hue?: number;
	size: number;
	drag: number;
	grav: number;
};

type Recipe = {
	streak: number;
	crit: number;
	chip: number;
	magic: number;
	snow?: number;
	portal?: number;
	totem?: number;
	ember?: number;
	plank?: number;
	crumb?: number;
	drop?: number;
	pool?: number;
	life?: number;
	cone: number;
	speed: [number, number];
	flash: number;
};
const recipe: Record<BurstKind, Recipe> = {
	clash: {streak: 70, crit: 10, chip: 0, magic: 0, cone: 1.6, speed: [4, 12], flash: 1.3},
	armor: {streak: 38, crit: 16, chip: 0, magic: 0, cone: 0.9, speed: [3, 9], flash: 0.8},
	shield: {streak: 34, crit: 0, chip: 14, magic: 0, cone: 1.0, speed: [3, 9], flash: 0.9},
	magic: {streak: 0, crit: 0, chip: 0, magic: 26, cone: 1.4, speed: [1.2, 3.5], flash: 0},
	smash: {streak: 0, crit: 0, chip: 0, magic: 0, snow: 110, cone: 1.35, speed: [2.5, 8], flash: 0},
	// эндер-жемчуг: фиолетовые частицы портала облаком
	portal: {streak: 0, crit: 0, chip: 0, magic: 0, portal: 90, life: 1.8, cone: 3.1, speed: [0.4, 2.2], flash: 0},
	// тотем бессмертия: зелёно-жёлтый вихрь вверх
	totem: {streak: 0, crit: 0, chip: 0, magic: 0, totem: 260, life: 2.4, cone: 1.9, speed: [2, 7], flash: 0.8},
	// щит раскололся: доски и железная окантовка
	shieldbreak: {streak: 20, crit: 0, chip: 0, magic: 0, plank: 46, life: 1.6, cone: 1.3, speed: [3, 8], flash: 0.7},
	// горящая стрела попала: искры и угли
	fire: {streak: 26, crit: 0, chip: 0, magic: 0, ember: 50, life: 1.4, cone: 1.4, speed: [2, 6], flash: 1.0},
	// удар молнии в землю
	bolt: {streak: 90, crit: 20, chip: 0, magic: 0, ember: 70, snow: 80, life: 1.6, cone: 1.2, speed: [3, 11], flash: 3.0},
	// еда: крошки изо рта, как частицы предмета в Minecraft
	crumbs: {streak: 0, crit: 0, chip: 0, magic: 0, crumb: 7, life: 1.0, cone: 0.7, speed: [0.5, 1.4], flash: 0},
	// кровь: капли летят веером, падают и лежат на снегу ещё пару секунд
	blood: {streak: 0, crit: 0, chip: 0, magic: 0, drop: 46, life: 4.5, cone: 0.95, speed: [1.5, 5.5], flash: 0},
	gush: {streak: 0, crit: 0, chip: 0, magic: 0, drop: 16, life: 3.5, cone: 0.28, speed: [2.2, 4.2], flash: 0},
	pool: {streak: 0, crit: 0, chip: 0, magic: 0, pool: 7, life: 60, cone: 0, speed: [0, 0], flash: 0},
};

// случайное направление в конусе вокруг dir
const inCone = (dir: THREE.Vector3, cone: number, rnd: () => number, out: THREE.Vector3) => {
	const up = Math.abs(dir.y) < 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0);
	const a = new THREE.Vector3().crossVectors(dir, up).normalize();
	const b = new THREE.Vector3().crossVectors(dir, a).normalize();
	const th = Math.acos(1 - rnd() * (1 - Math.cos(Math.min(Math.PI, cone))));
	const ph = rnd() * Math.PI * 2;
	return out
		.copy(dir)
		.multiplyScalar(Math.cos(th))
		.addScaledVector(a, Math.sin(th) * Math.cos(ph))
		.addScaledVector(b, Math.sin(th) * Math.sin(ph));
};

const build = (b: Burst): Particle[] => {
	const r = recipe[b.kind];
	const rnd = mulberry32(b.seed * 7919 + 17);
	const pw = b.power ?? 1;
	const dir = b.dir.clone().normalize();
	const list: Particle[] = [];
	const d = new THREE.Vector3();
	for (let i = 0; i < Math.round(r.streak * pw); i++) {
		inCone(dir, r.cone, rnd, d);
		const sp = r.speed[0] + (r.speed[1] - r.speed[0]) * Math.pow(rnd(), 0.7);
		list.push({v: d.clone().multiplyScalar(sp * (0.8 + 0.4 * pw)), life: 0.16 + 0.42 * rnd(), type: 'streak', size: 1, drag: 1.2, grav: G});
	}
	for (let i = 0; i < Math.round(r.crit * pw); i++) {
		inCone(dir, 1.3, rnd, d);
		list.push({v: d.clone().multiplyScalar(1.5 + 3 * rnd()), life: 0.35 + 0.35 * rnd(), type: 'crit', size: 0.06 + 0.05 * rnd(), drag: 3.5, grav: 2});
	}
	for (let i = 0; i < r.chip; i++) {
		inCone(dir, 1.1, rnd, d);
		list.push({v: d.clone().multiplyScalar(2 + 3 * rnd()), life: 0.5 + 0.4 * rnd(), type: 'chip', size: 0.05 + 0.04 * rnd(), drag: 1, grav: G * 0.8});
	}
	for (let i = 0; i < r.magic; i++) {
		inCone(new THREE.Vector3(0, 1, 0).add(dir).normalize(), 1.4, rnd, d);
		list.push({v: d.clone().multiplyScalar(r.speed[0] + (r.speed[1] - r.speed[0]) * rnd()), life: 0.6 + 0.5 * rnd(), type: 'magic', size: 0.05 + 0.05 * rnd(), drag: 2.5, grav: -0.6});
	}
	for (let i = 0; i < (r.portal ?? 0); i++) {
		inCone(dir, r.cone, rnd, d);
		list.push({v: d.clone().multiplyScalar(r.speed[0] + (r.speed[1] - r.speed[0]) * rnd()), life: 0.7 + 1.0 * rnd(), type: 'portal', size: 0.05 + 0.07 * rnd(), drag: 1.6, grav: -0.9, hue: rnd()});
	}
	for (let i = 0; i < (r.totem ?? 0); i++) {
		inCone(new THREE.Vector3(0, 1, 0), r.cone, rnd, d);
		list.push({v: d.clone().multiplyScalar(r.speed[0] + (r.speed[1] - r.speed[0]) * rnd()), life: 1.0 + 1.3 * rnd(), type: 'totem', size: 0.06 + 0.08 * rnd(), drag: 1.7, grav: -0.5, hue: rnd()});
	}
	for (let i = 0; i < (r.ember ?? 0); i++) {
		inCone(dir, r.cone, rnd, d);
		list.push({v: d.clone().multiplyScalar(1 + 4 * rnd()), life: 0.6 + 0.8 * rnd(), type: 'ember', size: 0.04 + 0.06 * rnd(), drag: 2, grav: -0.8, hue: rnd()});
	}
	for (let i = 0; i < (r.crumb ?? 0); i++) {
		inCone(dir, r.cone, rnd, d);
		list.push({
			v: d.clone().multiplyScalar(r.speed[0] + (r.speed[1] - r.speed[0]) * rnd()),
			life: 0.45 + 0.4 * rnd(),
			type: 'plank',
			size: 0.035 + 0.03 * rnd(),
			drag: 0.6,
			grav: G * 0.7,
			hue: 0.74 * rnd(),
		});
	}
	for (let i = 0; i < (r.plank ?? 0); i++) {
		inCone(dir, r.cone, rnd, d);
		list.push({v: d.clone().multiplyScalar(r.speed[0] + (r.speed[1] - r.speed[0]) * rnd()), life: 0.9 + 0.7 * rnd(), type: 'plank', size: 0.07 + 0.12 * rnd(), drag: 0.8, grav: G * 0.9, hue: rnd()});
	}
	for (let i = 0; i < Math.round((r.drop ?? 0) * pw); i++) {
		inCone(dir, r.cone, rnd, d);
		const sp = r.speed[0] + (r.speed[1] - r.speed[0]) * rnd();
		list.push({v: d.clone().multiplyScalar(sp), life: (r.life ?? LIFE) * (0.55 + 0.45 * rnd()), type: 'drop', size: 0.035 + 0.045 * Math.pow(rnd(), 1.5), drag: 0.5, grav: G, hue: rnd()});
	}
	// лужа: несколько плоских квадратов вокруг точки (v — сдвиг от центра)
	for (let i = 0; i < Math.round((r.pool ?? 0) * Math.max(0.4, pw)); i++) {
		const a = rnd() * Math.PI * 2;
		const rr = i === 0 ? 0 : (0.08 + 0.22 * rnd()) * pw;
		list.push({
			v: new THREE.Vector3(Math.cos(a) * rr, 0.012 + 0.001 * i, Math.sin(a) * rr),
			life: r.life ?? LIFE,
			type: 'pool',
			size: (i === 0 ? 0.32 : 0.12 + 0.16 * rnd()) * pw,
			drag: 0,
			grav: 0,
			hue: rnd(),
		});
	}
	// снег из-под булавы: кольцом в стороны и вверх, крупные и мелкие комья
	for (let i = 0; i < Math.round((r.snow ?? 0) * pw); i++) {
		inCone(dir, r.cone, rnd, d);
		d.y *= 0.75;
		const sp = r.speed[0] + (r.speed[1] - r.speed[0]) * rnd();
		list.push({v: d.clone().multiplyScalar(sp), life: 0.55 + 0.45 * rnd(), type: 'snow', size: 0.05 + 0.11 * Math.pow(rnd(), 2), drag: 1.6, grav: G * 0.9});
	}
	return list;
};

// положение с сопротивлением воздуха: v·(1-e^(-k t))/k, гравитация — отдельно
const travel = (p: Particle, a: number, out: THREE.Vector3) => {
	const k = p.drag;
	const f = (1 - Math.exp(-k * a)) / k;
	out.copy(p.v).multiplyScalar(f);
	out.y -= 0.5 * p.grav * a * a;
	return out;
};
const speedAt = (p: Particle, a: number, out: THREE.Vector3) => {
	out.copy(p.v).multiplyScalar(Math.exp(-p.drag * a));
	out.y -= p.grav * a;
	return out;
};

// цвет раскалённой искры: белый -> жёлтый -> оранжевый -> тёмно-красный
const heat = (k: number, out: THREE.Color) => {
	if (k < 0.2) return out.setRGB(1, 1, 0.85).multiplyScalar(4);
	if (k < 0.5) return out.setRGB(1, 0.8 - (k - 0.2) * 0.8, 0.35 - (k - 0.2)).multiplyScalar(3);
	return out.setRGB(1, 0.5 - (k - 0.5) * 0.6, 0.05).multiplyScalar(2.2 * (1 - (k - 0.5) * 1.6));
};

const MAX = 1600;
const FLASH_MAX = 4;
const dummy = new THREE.Object3D();
const Z = new THREE.Vector3(0, 0, 1);

// мягкое пятно для вспышки
const flashTexture = () => {
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
	gr.addColorStop(0, 'rgba(255,255,255,1)');
	gr.addColorStop(0.2, 'rgba(255,240,200,0.9)');
	gr.addColorStop(0.5, 'rgba(255,170,60,0.35)');
	gr.addColorStop(1, 'rgba(255,120,0,0)');
	g.fillStyle = gr;
	g.fillRect(0, 0, 64, 64);
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	return tex;
};

// Комья снега — кубики с кусочком настоящей текстуры снега (4×4 пикселя из 16×16),
// как частицы разбитого блока в игре
const SNOW_MAX = 600;
const snowChunkMaterial = (map: THREE.Texture | undefined) => {
	const m = new THREE.MeshLambertMaterial({map: map ?? null, color: map ? '#ffffff' : '#e4ebf6'});
	m.onBeforeCompile = (sh) => {
		sh.vertexShader = sh.vertexShader
			.replace('#include <common>', '#include <common>\nattribute vec2 uvOff;')
			.replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv = vMapUv * 0.25 + uvOff;\n#endif');
	};
	m.customProgramCacheKey = () => 'snow-chunk';
	return m;
};

export const Sparks: React.FC<{bursts: Burst[]; t: number; snowTex?: THREE.Texture}> = ({bursts, t, snowTex}) => {
	const streakRef = useRef<THREE.InstancedMesh>(null);
	const bitRef = useRef<THREE.InstancedMesh>(null);
	const snowRef = useRef<THREE.InstancedMesh>(null);
	const snowGeo = useMemo(() => {
		const g = new THREE.BoxGeometry(1, 1, 1);
		const off = new Float32Array(SNOW_MAX * 2);
		for (let i = 0; i < SNOW_MAX; i++) {
			off[i * 2] = Math.floor(((i * 7919) % 13) * 0.999) / 16;
			off[i * 2 + 1] = Math.floor(((i * 104729) % 13) * 0.999) / 16;
		}
		g.setAttribute('uvOff', new THREE.InstancedBufferAttribute(off, 2));
		return g;
	}, []);
	const snowMat = useMemo(() => snowChunkMaterial(snowTex), [snowTex]);
	const built = useMemo(() => bursts.map((b) => ({b, ps: build(b)})), [bursts]);
	const geo = useMemo(() => {
		const g = new THREE.BoxGeometry(1, 1, 1);
		g.translate(0, 0, -0.5); // штрих тянется назад от головы искры
		return g;
	}, []);
	const cube = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
	const add = useMemo(() => new THREE.MeshBasicMaterial({blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false, fog: false}), []);
	const bitMat = useMemo(() => new THREE.MeshBasicMaterial({toneMapped: false, fog: false}), []);
	const flashTex = useMemo(flashTexture, []);
	const flashMats = useMemo(
		() => Array.from({length: FLASH_MAX}, () => new THREE.SpriteMaterial({map: flashTex, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false, fog: false})),
		[flashTex],
	);

	// цвета инстансов задаём сразу, чтобы шейдер с цветами собрался заранее
	useLayoutEffect(() => {
		for (const m of [streakRef.current, bitRef.current]) {
			if (!m) continue;
			for (let i = 0; i < MAX; i++) m.setColorAt(i, new THREE.Color(0, 0, 0));
			if (m.instanceColor) m.instanceColor.needsUpdate = true;
		}
	}, []);

	const active = built.filter(({b}) => t >= b.t && t < b.t + (recipe[b.kind].life ?? LIFE));
	const flashes = active.filter(({b}) => recipe[b.kind].flash > 0 && t - b.t < 0.16).slice(0, FLASH_MAX);

	useLayoutEffect(() => {
		const sm = streakRef.current;
		const bm = bitRef.current;
		const wm = snowRef.current;
		if (!sm || !bm || !wm) return;
		let ns = 0;
		let nb = 0;
		let nw = 0;
		const p = new THREE.Vector3();
		const v = new THREE.Vector3();
		const c = new THREE.Color();
		for (const {b, ps} of active) {
			const a = t - b.t;
			for (const pt of ps) {
				if (a > pt.life) continue;
				const k = a / pt.life;
				if (pt.type === 'pool') {
					// лужа растекается за 2 с
					if (nb >= MAX) continue;
					const g = 1 - Math.pow(1 - Math.min(1, a / 2), 2);
					dummy.position.set(b.pos.x + pt.v.x * g, pt.v.y, b.pos.z + pt.v.z * g);
					dummy.rotation.set(0, (pt.hue ?? 0) * 1.5, 0);
					dummy.scale.set(pt.size * g + 0.001, 0.004, pt.size * g + 0.001);
					dummy.updateMatrix();
					bm.setMatrixAt(nb, dummy.matrix);
					bm.setColorAt(nb, c.setRGB(0.36 + 0.08 * (pt.hue ?? 0), 0.015, 0.02));
					nb++;
					continue;
				}
				travel(pt, a, p).add(b.pos);
				if (pt.type === 'drop') {
					// капля: летит, падает на снег и лежит плоской точкой, потом тает
					if (nb >= MAX) continue;
					const lie = p.y <= 0.012;
					if (lie) {
						// где упала: момент касания снега (делением пополам)
						let lo = 0;
						let hi = a;
						for (let it = 0; it < 18; it++) {
							const mid = (lo + hi) / 2;
							if (travel(pt, mid, v).y + b.pos.y > 0.012) lo = mid;
							else hi = mid;
						}
						travel(pt, hi, p).add(b.pos);
					}
					dummy.position.copy(p);
					if (lie) dummy.position.y = 0.012;
					const s = pt.size * (k > 0.8 ? (1 - k) / 0.2 : 1);
					if (lie) {
						dummy.rotation.set(0, (pt.hue ?? 0) * 3, 0);
						dummy.scale.set(s * 1.6, 0.004, s * 1.6);
					} else {
						dummy.rotation.set(a * 9 + pt.size * 50, a * 7, 0);
						dummy.scale.setScalar(Math.max(0.001, s));
					}
					dummy.updateMatrix();
					bm.setMatrixAt(nb, dummy.matrix);
					bm.setColorAt(nb, c.setRGB(lie ? 0.42 : 0.62 + 0.18 * (pt.hue ?? 0), 0.02, 0.025));
					nb++;
					continue;
				}
				if (pt.type === 'streak') {
					if (ns >= MAX) continue;
					speedAt(pt, a, v);
					const sp = v.length();
					const len = Math.min(0.45, Math.max(0.04, sp * 0.028));
					dummy.position.copy(p);
					dummy.quaternion.setFromUnitVectors(Z, v.normalize());
					const th = 0.026 * (1 - k * 0.5);
					dummy.scale.set(th, th, len);
					dummy.updateMatrix();
					sm.setMatrixAt(ns, dummy.matrix);
					sm.setColorAt(ns, heat(k, c));
					ns++;
				} else if (pt.type === 'snow') {
					if (nw >= SNOW_MAX) continue;
					dummy.position.copy(p);
					// упавший ком лежит на снегу и тает
					if (dummy.position.y < pt.size * 0.5) dummy.position.y = pt.size * 0.5;
					dummy.rotation.set(a * 6 + pt.size * 40, a * 5, 0);
					dummy.scale.setScalar(Math.max(0.001, pt.size * (1 - k * k)));
					dummy.updateMatrix();
					wm.setMatrixAt(nw, dummy.matrix);
					nw++;
				} else {
					if (nb >= MAX) continue;
					dummy.position.copy(p);
					dummy.rotation.set(a * 9 + pt.size * 50, a * 7, 0);
					if (pt.type === 'plank' && dummy.position.y < pt.size * 0.3) dummy.position.y = pt.size * 0.3;
					const s = pt.size * (pt.type === 'magic' || pt.type === 'portal' || pt.type === 'totem' || pt.type === 'ember' ? 1 - k : pt.type === 'plank' ? 1 - k * k * k : 1 - k * k);
					dummy.scale.setScalar(Math.max(0.001, s));
					dummy.updateMatrix();
					bm.setMatrixAt(nb, dummy.matrix);
					if (pt.type === 'crit') c.setRGB(1, 0.92, 0.7).multiplyScalar(1.6 - k);
					else if (pt.type === 'chip') c.set('#8a6038');
					else if (pt.type === 'portal') c.setRGB(0.55 + 0.35 * (pt.hue ?? 0), 0.15, 0.95).multiplyScalar(1.8 - k);
					else if (pt.type === 'totem') ((pt.hue ?? 0) < 0.5 ? c.setRGB(0.35, 1, 0.25) : c.setRGB(1, 0.92, 0.25)).multiplyScalar(2.2 - 1.2 * k);
					else if (pt.type === 'ember') c.setRGB(1, 0.45 + 0.3 * (pt.hue ?? 0), 0.08).multiplyScalar(2.6 * (1 - k));
					else if (pt.type === 'plank') c.set((pt.hue ?? 0) < 0.75 ? ((pt.hue ?? 0) < 0.4 ? '#9a6a3a' : '#c49a62') : '#8c8c94');
					else
						c.setRGB(0.35, 0.85, 1)
							.lerp(new THREE.Color(0.75, 0.45, 1), k)
							.multiplyScalar(2 - k);
					bm.setColorAt(nb, c);
					nb++;
				}
			}
		}
		sm.count = ns;
		bm.count = nb;
		wm.count = nw;
		wm.instanceMatrix.needsUpdate = true;
		sm.instanceMatrix.needsUpdate = true;
		bm.instanceMatrix.needsUpdate = true;
		if (sm.instanceColor) sm.instanceColor.needsUpdate = true;
		if (bm.instanceColor) bm.instanceColor.needsUpdate = true;
	});

	return (
		<group>
			<instancedMesh ref={streakRef} args={[geo, add, MAX]} frustumCulled={false} />
			<instancedMesh ref={bitRef} args={[cube, bitMat, MAX]} frustumCulled={false} />
			<instancedMesh ref={snowRef} args={[snowGeo, snowMat, SNOW_MAX]} frustumCulled={false} />
			{flashMats.map((mat, i) => {
				const f = flashes[i];
				if (!f) return null;
				const a = (t - f.b.t) / 0.16;
				const r = recipe[f.b.kind].flash * (f.b.power ?? 1);
				mat.opacity = Math.pow(1 - a, 1.5);
				return <sprite key={i} material={mat} position={f.b.pos} scale={r * (0.6 + 0.8 * a)} />;
			})}
		</group>
	);
};

// Свет вспышки: тёплая подсветка бойцов в момент удара. Всегда 2 источника,
// чтобы шейдеры не пересобирались, когда вспышек нет.
export const FlashLights: React.FC<{bursts: Burst[]; t: number}> = ({bursts, t}) => {
	const lit = bursts.filter((b) => recipe[b.kind].flash > 0 && t >= b.t && t < b.t + 0.3).slice(0, 2);
	return (
		<>
			{[0, 1].map((i) => {
				const b = lit[i];
				const a = b ? (t - b.t) / 0.3 : 1;
				return <pointLight key={i} position={b ? b.pos : [0, -50, 0]} color="#ffb060" intensity={b ? 14 * Math.pow(1 - a, 2) * (b.power ?? 1) : 0} distance={4.5} decay={1.6} />;
			})}
		</>
	);
};
