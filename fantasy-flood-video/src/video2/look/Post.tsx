import {useFrame, useThree} from '@react-three/fiber';
import {N8AOPostPass} from 'n8ao';
import {
	BlendFunction,
	BloomEffect,
	BrightnessContrastEffect,
	ChromaticAberrationEffect,
	DepthOfFieldEffect,
	Effect,
	EffectComposer,
	EffectPass,
	HueSaturationEffect,
	Pass,
	RenderPass,
	SMAAEffect,
	SMAAPreset,
	TextureEffect,
	ToneMappingEffect,
	ToneMappingMode,
	VignetteEffect,
} from 'postprocessing';
import React, {useEffect, useMemo} from 'react';
import * as THREE from 'three';

// Киношная картинка второго ролика: всё, что происходит с кадром после рендера.
//  • затенение в углах и стыках (N8AO);
//  • малая глубина резкости: резко только там, куда наведён фокус;
//  • анаморфотные блики: от неона и лампы тянутся горизонтальные голубые лучи, как в кино;
//  • свечение ярких мест (неон, лампа, изумруды), лёгкая хроматическая аберрация;
//  • тональная кривая ACES, цвет, контраст, раздельное тонирование (холодные тени,
//    тёплые света), виньетка, зерно плёнки, сглаживание.
// Композер собирается сразу (useMemo), а не в эффектах React: Remotion снимает
// кадр после первого же advance(), и к этому моменту всё должно быть готово
// (готовый <EffectComposer> из @react-three/postprocessing из-за этого даёт чёрный кадр).

export type PostCfg = {
	focus: number; // до чего резко (метры от камеры)
	focusRange: number; // глубина резкой зоны (метры)
	bokeh: number; // сила размытия вне фокуса
	bloom: number;
	bloomThreshold: number;
	ao: number;
	aoRadius: number;
	saturation: number;
	contrast: number;
	brightness: number;
	vignette: number;
	grain: number;
	aberration: number;
	streak: number; // сила анаморфотных бликов
	tone: number; // сила раздельного тонирования
	exposure: number;
	seed: number; // номер кадра — зерно своё на каждом кадре, но повторяемое
};

export const POST_DEFAULT: PostCfg = {
	focus: 3,
	focusRange: 1.2,
	bokeh: 3.5,
	bloom: 0.75,
	bloomThreshold: 0.95,
	ao: 2.4,
	aoRadius: 0.5,
	saturation: 0.1,
	contrast: 0.12,
	brightness: -0.01,
	vignette: 0.55,
	grain: 0.022,
	aberration: 0.0006,
	streak: 0.5,
	tone: 0.6,
	exposure: 1,
	seed: 0,
};

// зерно плёнки: мелкий шум, сильнее в полутенях; экспозиция — множитель до тональной кривой
const GRADE_FRAG = /* glsl */ `
uniform float uGrain;
uniform float uSeed;
uniform float uExposure;
float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
	vec3 c = inputColor.rgb * uExposure;
	outputColor = vec4(c, inputColor.a);
}
`;
const GRAIN_FRAG = /* glsl */ `
uniform float uGrain;
uniform float uSeed;
float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
	vec2 px = floor(uv * resolution);
	float n = hash(px + uSeed * vec2(17.13, 31.71)) + hash(px * 1.37 + uSeed * vec2(5.91, 11.3)) - 1.0;
	float l = dot(inputColor.rgb, vec3(0.299, 0.587, 0.114));
	float k = uGrain * (0.55 + 0.45 * (1.0 - smoothstep(0.0, 0.8, l)));
	outputColor = vec4(inputColor.rgb + n * k, inputColor.a);
}
`;

// Анаморфотный блик: яркие точки кадра размазываются по горизонтали. Считается отдельным
// проходом в половинном разрешении (в 8 раз дешевле, а блику резкость не нужна) и потом
// прибавляется к кадру.
const STREAK_VERT = /* glsl */ `
varying vec2 vUv;
void main() {
	vUv = position.xy * 0.5 + 0.5;
	gl_Position = vec4(position.xy, 1.0, 1.0);
}
`;
const STREAK_FRAG = /* glsl */ `
uniform sampler2D inputBuffer;
uniform float uStreak;
uniform float uThreshold;
varying vec2 vUv;
void main() {
	vec3 acc = vec3(0.0);
	float wsum = 0.0;
	for (int i = -10; i <= 10; i++) {
		float fi = float(i);
		float w = exp(-abs(fi) * 0.28);
		vec3 c = texture2D(inputBuffer, vUv + vec2(fi * 0.0054, 0.0)).rgb;
		float l = max(c.r, max(c.g, c.b));
		acc += c * smoothstep(uThreshold, uThreshold * 2.5, l) * w;
		wsum += w;
	}
	gl_FragColor = vec4(acc / wsum * uStreak * vec3(0.5, 0.68, 1.0), 1.0);
}
`;
class StreakPass extends Pass {
	target: THREE.WebGLRenderTarget;
	uniforms: {inputBuffer: {value: THREE.Texture | null}; uStreak: {value: number}; uThreshold: {value: number}};
	constructor() {
		super('StreakPass');
		this.needsSwap = false;
		this.target = new THREE.WebGLRenderTarget(1, 1, {type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
		this.uniforms = {inputBuffer: {value: null}, uStreak: {value: 0.5}, uThreshold: {value: 1.1}};
		this.fullscreenMaterial = new THREE.ShaderMaterial({uniforms: this.uniforms, vertexShader: STREAK_VERT, fragmentShader: STREAK_FRAG, depthTest: false, depthWrite: false, toneMapped: false});
	}
	render(renderer: THREE.WebGLRenderer, inputBuffer: THREE.WebGLRenderTarget) {
		this.uniforms.inputBuffer.value = inputBuffer.texture;
		renderer.setRenderTarget(this.target);
		renderer.render(this.scene, this.camera);
	}
	setSize(width: number, height: number) {
		this.target.setSize(Math.max(1, Math.round(width / 2)), Math.max(1, Math.round(height / 2)));
	}
	dispose() {
		this.target.dispose();
		super.dispose();
	}
}

// раздельное тонирование: тени уходят в холодный сине-фиолетовый, света — в тёплый
const TONE_FRAG = /* glsl */ `
uniform float uTone;
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
	vec3 c = inputColor.rgb;
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	vec3 t = mix(vec3(0.9, 0.98, 1.14), vec3(1.07, 1.0, 0.9), smoothstep(0.05, 0.75, l));
	outputColor = vec4(mix(c, c * t, uTone), inputColor.a);
}
`;

class SplitToneEffect extends Effect {
	constructor() {
		super('SplitToneEffect', TONE_FRAG, {uniforms: new Map<string, THREE.Uniform>([['uTone', new THREE.Uniform(0.6)]])});
	}
}
class ExposureEffect extends Effect {
	constructor() {
		super('ExposureEffect', GRADE_FRAG, {
			uniforms: new Map<string, THREE.Uniform>([
				['uGrain', new THREE.Uniform(0)],
				['uSeed', new THREE.Uniform(0)],
				['uExposure', new THREE.Uniform(1)],
			]),
		});
	}
}
class GrainEffect extends Effect {
	constructor() {
		super('GrainEffect', GRAIN_FRAG, {
			blendFunction: BlendFunction.NORMAL,
			uniforms: new Map<string, THREE.Uniform>([
				['uGrain', new THREE.Uniform(0.05)],
				['uSeed', new THREE.Uniform(0)],
			]),
		});
	}
}

export type PostFlags = {ao?: boolean; dof?: boolean; bloom?: boolean; smaa?: boolean; streak?: boolean};

export const Post: React.FC<{cfg: PostCfg; flags?: PostFlags}> = ({cfg, flags}) => {
	const gl = useThree((s) => s.gl);
	const scene = useThree((s) => s.scene);
	const camera = useThree((s) => s.camera);
	const size = useThree((s) => s.size);
	const useAo = flags?.ao !== false;
	const useDof = flags?.dof !== false;
	const useBloom = flags?.bloom !== false;
	const useSmaa = flags?.smaa !== false;
	const useStreak = flags?.streak !== false;

	const pipe = useMemo(() => {
		const composer = new EffectComposer(gl, {frameBufferType: THREE.HalfFloatType, multisampling: 0});
		composer.addPass(new RenderPass(scene, camera));
		const ao = useAo ? new N8AOPostPass(scene, camera, 1, 1) : null;
		if (ao) {
			ao.configuration.halfRes = true;
			ao.configuration.gammaCorrection = false;
			ao.setQualityMode('Low');
			composer.addPass(ao);
		}
		const dof = useDof ? new DepthOfFieldEffect(camera, {worldFocusDistance: 3, worldFocusRange: 1.2, bokehScale: 3.5, resolutionScale: 0.4}) : null;
		if (dof) composer.addPass(new EffectPass(camera, dof));
		const streak = useStreak ? new StreakPass() : null;
		if (streak) composer.addPass(streak);
		const streakAdd = streak ? new TextureEffect({texture: streak.target.texture, blendFunction: BlendFunction.ADD}) : null;
		const bloom = useBloom ? new BloomEffect({intensity: 0.9, luminanceThreshold: 0.9, luminanceSmoothing: 0.25, mipmapBlur: true, radius: 0.8, levels: 7}) : null;
		const aberration = new ChromaticAberrationEffect({offset: new THREE.Vector2(0.0007, 0.0004), radialModulation: true, modulationOffset: 0.25});
		const exposure = new ExposureEffect();
		const tone = new ToneMappingEffect({mode: ToneMappingMode.ACES_FILMIC});
		const hue = new HueSaturationEffect({saturation: 0.1});
		const bc = new BrightnessContrastEffect({contrast: 0.12, brightness: 0});
		const vignette = new VignetteEffect({offset: 0.3, darkness: 0.62});
		const grain = new GrainEffect();
		const split = new SplitToneEffect();
		// аберрация — свёрточный эффект, ей нужен свой проход
		composer.addPass(new EffectPass(camera, ...(streakAdd ? [streakAdd] : []), ...(bloom ? [bloom] : []), aberration));
		composer.addPass(new EffectPass(camera, exposure, tone, hue, bc, split, vignette, grain));
		if (useSmaa) composer.addPass(new EffectPass(camera, new SMAAEffect({preset: SMAAPreset.HIGH})));
		return {composer, ao, dof, bloom, streak, split, aberration, exposure, hue, bc, vignette, grain};
	}, [gl, scene, camera, useAo, useDof, useBloom, useSmaa, useStreak]);

	useEffect(() => () => pipe.composer.dispose(), [pipe]);

	useMemo(() => {
		pipe.composer.setSize(size.width, size.height, false);
	}, [pipe, size.width, size.height]);

	useFrame(() => {
		const p = pipe;
		if (p.ao) {
			p.ao.configuration.intensity = cfg.ao;
			p.ao.configuration.aoRadius = cfg.aoRadius;
			p.ao.configuration.distanceFalloff = 1;
		}
		if (p.dof) {
			p.dof.cocMaterial.worldFocusDistance = cfg.focus;
			p.dof.cocMaterial.worldFocusRange = cfg.focusRange;
			p.dof.bokehScale = cfg.bokeh;
		}
		if (p.bloom) {
			p.bloom.intensity = cfg.bloom;
			p.bloom.luminanceMaterial.threshold = cfg.bloomThreshold;
		}
		if (p.streak) p.streak.uniforms.uStreak.value = cfg.streak;
		(p.split.uniforms.get('uTone') as THREE.Uniform).value = cfg.tone;
		p.aberration.offset.set(cfg.aberration, cfg.aberration * 0.6);
		(p.exposure.uniforms.get('uExposure') as THREE.Uniform).value = cfg.exposure;
		p.hue.saturation = cfg.saturation;
		p.bc.contrast = cfg.contrast;
		p.bc.brightness = cfg.brightness;
		p.vignette.darkness = cfg.vignette;
		(p.grain.uniforms.get('uGrain') as THREE.Uniform).value = cfg.grain;
		(p.grain.uniforms.get('uSeed') as THREE.Uniform).value = cfg.seed % 1024;
		gl.autoClear = true;
		p.composer.render(1 / 30);
	}, 1);
	return null;
};
