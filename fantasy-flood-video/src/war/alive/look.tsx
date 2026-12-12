import {useFrame, useThree} from '@react-three/fiber';
import {Bloom, EffectComposer, N8AO, SMAA, ToneMapping, Vignette, HueSaturation, BrightnessContrast} from '@react-three/postprocessing';
import {ToneMappingMode} from 'postprocessing';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';

// «Живая» картинка поверх любого мира (opt-in: фильм её не использует).
// Ставится внутрь <ThreeCanvas shadows> рядом со сценой:
//  • солнце даёт мягкие тени, рамка теней ездит за камерой;
//  • рассеянный свет слабее, солнце сильнее — у блоков появляется объём;
//  • затенение в углах и стыках блоков (N8AO), свечение ярких мест (Bloom),
//    киношная тональная кривая (ACES), чуть сочнее цвет, виньетка, сглаживание.
// Пресеты: day — дневной снег, night — ночь с фонарями (сильнее свечение).

export type LookPreset = 'day' | 'night' | 'golden';
type Cfg = {hemi: number; sun: number; ambient: number; ao: number; aoRadius: number; bloom: number; bloomThr: number; sat: number; contrast: number; vignette: number; exposure: number};
const PRESETS: Record<LookPreset, Cfg> = {
	day: {hemi: 0.62, sun: 1.45, ambient: 0.7, ao: 2.2, aoRadius: 1.6, bloom: 0.45, bloomThr: 0.82, sat: 0.12, contrast: 0.08, vignette: 0.42, exposure: 1.0},
	golden: {hemi: 0.55, sun: 1.6, ambient: 0.65, ao: 2.4, aoRadius: 1.8, bloom: 0.6, bloomThr: 0.75, sat: 0.18, contrast: 0.1, vignette: 0.5, exposure: 1.05},
	night: {hemi: 0.75, sun: 1.2, ambient: 0.8, ao: 2.6, aoRadius: 1.4, bloom: 1.1, bloomThr: 0.55, sat: 0.1, contrast: 0.1, vignette: 0.55, exposure: 1.1},
};

const SHADOW_BOX = 26; // полуширина рамки теней, м
const SHADOW_MAP = 2048;

// интенсивность, выставленную сценой, запоминаем, чтобы не умножать каждый кадр заново
const scaleLight = (l: THREE.Light, k: number) => {
	const u = l.userData as {aliveBase?: number; aliveSet?: number};
	if (u.aliveSet === undefined || Math.abs(l.intensity - u.aliveSet) > 1e-6) u.aliveBase = l.intensity;
	l.intensity = (u.aliveBase ?? l.intensity) * k;
	u.aliveSet = l.intensity;
};

const fixed = new WeakSet<THREE.Material>();
const tmp = new THREE.Vector3();
const fwd = new THREE.Vector3();

// тени, свет: каждый кадр (сцена меняет состав объектов между планами)
const Rig: React.FC<{cfg: Cfg}> = ({cfg}) => {
	const scene = useThree((s) => s.scene);
	const gl = useThree((s) => s.gl);
	const camera = useThree((s) => s.camera);
	useLayoutEffect(() => {
		gl.shadowMap.enabled = true;
		gl.shadowMap.type = THREE.PCFSoftShadowMap;
	}, [gl]);
	const apply = () => {
		// фокус — точка на земле перед камерой: туда смотрит рамка теней
		camera.getWorldDirection(fwd);
		const focus = tmp.copy(camera.position).addScaledVector(fwd, 12);
		focus.y = Math.max(0, Math.min(focus.y, camera.position.y));
		scene.traverse((o) => {
			const m = o as THREE.Mesh;
			if (m.isMesh || (o as THREE.InstancedMesh).isInstancedMesh) {
				const mat = m.material as THREE.Material | THREE.Material[];
				const mats = Array.isArray(mat) ? mat : [mat];
				// прозрачное (снег, искры, свечение) тень не отбрасывает
				const solid = mats.every((x) => x && !x.transparent && (x as THREE.MeshBasicMaterial).blending !== THREE.AdditiveBlending);
				m.castShadow = solid;
				m.receiveShadow = solid;
				for (const x of mats)
					if (x && !fixed.has(x)) {
						fixed.add(x);
						x.needsUpdate = true;
					}
				return;
			}
			const l = o as THREE.Light;
			if ((l as THREE.HemisphereLight).isHemisphereLight) scaleLight(l, cfg.hemi);
			else if ((l as THREE.AmbientLight).isAmbientLight) scaleLight(l, cfg.ambient);
			else if ((l as THREE.DirectionalLight).isDirectionalLight) {
				const d = l as THREE.DirectionalLight;
				scaleLight(d, cfg.sun);
				const u = d.userData as {aliveDir?: THREE.Vector3};
				if (!u.aliveDir) u.aliveDir = d.position.clone().sub(d.target.position).normalize();
				d.castShadow = true;
				d.position.copy(focus).addScaledVector(u.aliveDir, 60);
				d.target.position.copy(focus);
				d.target.updateMatrixWorld();
				const sc = d.shadow.camera as THREE.OrthographicCamera;
				sc.left = -SHADOW_BOX;
				sc.right = SHADOW_BOX;
				sc.top = SHADOW_BOX;
				sc.bottom = -SHADOW_BOX;
				sc.near = 1;
				sc.far = 140;
				sc.updateProjectionMatrix();
				d.shadow.mapSize.set(SHADOW_MAP, SHADOW_MAP);
				d.shadow.bias = -0.0004;
				d.shadow.normalBias = 0.035;
				d.shadow.radius = 3;
			}
		});
	};
	// до рендера кадра (композер рисует с приоритетом 1)
	useFrame(apply, -1);
	return null;
};

export const AliveLook: React.FC<{preset?: LookPreset; dof?: boolean}> = ({preset = 'day'}) => {
	const cfg = PRESETS[preset];
	return (
		<>
			<Rig cfg={cfg} />
			<EffectComposer multisampling={0}>
				<N8AO aoRadius={cfg.aoRadius} intensity={cfg.ao} distanceFalloff={0.6} quality="medium" halfRes />
				<Bloom intensity={cfg.bloom} luminanceThreshold={cfg.bloomThr} luminanceSmoothing={0.2} mipmapBlur />
				<HueSaturation saturation={cfg.sat} />
				<BrightnessContrast contrast={cfg.contrast} brightness={0} />
				<ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
				<Vignette offset={0.32} darkness={cfg.vignette} />
				<SMAA />
			</EffectComposer>
		</>
	);
};
