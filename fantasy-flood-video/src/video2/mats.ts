import * as THREE from 'three';
import {BEND_GLSL} from '../war/body';

// Материалы второго ролика: обычный физический материал three (свет, тени, блики),
// к которому добавлены две вещи:
//  • сгиб конечности в локте/колене (как в фильме, вершинный шейдер);
//  • «скруглённые рёбра»: у края коробки нормаль плавно поворачивается к соседней
//    грани, и на рёбрах появляется тонкий блик — блоки выглядят как игрушка, а не
//    как плоская коробка. Геометрия при этом остаётся простой.

export type FancyU = {uBend: {value: number}; uJoint: {value: number}; uHalf: {value: THREE.Vector3}; uCenter: {value: THREE.Vector3}; uBevel: {value: number}};

export type FancyOpts = {joint?: number; half?: [number, number, number]; center?: [number, number, number]; bevel?: number};

const FRAG_HEAD = /* glsl */ `
uniform float uBend;
uniform float uJoint;
uniform vec3 uHalf;
uniform vec3 uCenter;
uniform float uBevel;
varying vec3 vBoxPos;
vec3 bendNf(vec3 n, float y) {
	float a = uBend * smoothstep(uJoint + 1.3, uJoint - 1.3, y);
	float c = cos(a);
	float s = sin(a);
	return vec3(n.x, n.y * c - n.z * s, n.y * s + n.z * c);
}
`;

const FRAG_NORMAL = /* glsl */ `
#include <normal_fragment_begin>
if (uBevel > 0.0) {
	vec3 bq = abs(vBoxPos) - (uHalf - uBevel);
	vec3 rn = max(bq, 0.0) * sign(vBoxPos);
	float rl = length(rn);
	if (rl > 0.00001) {
		rn = bendNf(rn / rl, vBoxPos.y + uCenter.y);
		normal = normalize(normalMatrix * rn) * faceDirection;
		nonPerturbedNormal = normal;
	}
}
`;

const makeU = (o: FancyOpts): FancyU => ({
	uBend: {value: 0},
	uJoint: {value: o.joint ?? 0},
	uHalf: {value: new THREE.Vector3(...(o.half ?? [1, 1, 1]))},
	uCenter: {value: new THREE.Vector3(...(o.center ?? [0, 0, 0]))},
	uBevel: {value: o.bevel ?? 0},
});

const patchVertex = (shader: {vertexShader: string}) => {
	shader.vertexShader = BEND_GLSL + 'uniform vec3 uCenter;\nvarying vec3 vBoxPos;\n' + shader.vertexShader;
	shader.vertexShader = shader.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = bendN(objectNormal, position.y);');
	shader.vertexShader = shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvBoxPos = position - uCenter;\ntransformed = bendP(transformed);');
};

// Подключить сгиб и скруглённые рёбра к MeshStandardMaterial / MeshPhysicalMaterial
export const fancy = <M extends THREE.MeshStandardMaterial>(mat: M, o: FancyOpts = {}): M & {userData: {fancy: FancyU}} => {
	const u = makeU(o);
	mat.userData.fancy = u;
	mat.onBeforeCompile = (shader) => {
		Object.assign(shader.uniforms, u);
		patchVertex(shader);
		shader.fragmentShader = 'uniform mat3 normalMatrix;\n' + FRAG_HEAD + shader.fragmentShader;
		shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_begin>', FRAG_NORMAL);
	};
	mat.customProgramCacheKey = () => 'v2-fancy';
	return mat as M & {userData: {fancy: FancyU}};
};

// Материал глубины для теней: тень от согнутой руки тоже согнута. Юниформы общие с основным материалом.
export const fancyDepth = (u: FancyU, alphaTest = 0) => {
	const mat = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, alphaTest});
	mat.onBeforeCompile = (shader) => {
		Object.assign(shader.uniforms, u);
		patchVertex(shader);
	};
	mat.customProgramCacheKey = () => 'v2-fancy-depth';
	return mat;
};

// Простой материал предмета студии со скруглёнными рёбрами (без сгиба): half — половины размеров коробки
export const boxMat = (params: THREE.MeshStandardMaterialParameters, half: [number, number, number], bevel = 0.012) => fancy(new THREE.MeshStandardMaterial(params), {half, bevel});

// ------------------------------------------------------------------ предметы студии
// Много коробок в одной геометрии (Kit): размеры и поворот каждой коробки лежат в атрибутах
// вершин, поэтому скруглённые рёбра работают одним материалом на всю студию.
const ATTR_VERT = /* glsl */ `
attribute vec3 aLocal;
attribute vec3 aHalf;
attribute vec4 aQuat;
varying vec3 vBoxPos;
varying vec3 vBoxHalf;
varying vec4 vBoxQuat;
`;
const ATTR_FRAG_HEAD = /* glsl */ `
uniform float uBevel;
varying vec3 vBoxPos;
varying vec3 vBoxHalf;
varying vec4 vBoxQuat;
vec3 qrot(vec3 v, vec4 q) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
`;
const ATTR_FRAG_NORMAL = /* glsl */ `
#include <normal_fragment_begin>
{
	vec3 bq = abs(vBoxPos) - (vBoxHalf - min(vec3(uBevel), vBoxHalf * 0.45));
	vec3 rn = max(bq, 0.0) * sign(vBoxPos);
	float rl = length(rn);
	if (rl > 0.00001) {
		normal = normalize(normalMatrix * qrot(rn / rl, vBoxQuat)) * faceDirection;
		nonPerturbedNormal = normal;
	}
}
`;
export const kitMat = (params: THREE.MeshStandardMaterialParameters, bevel = 0.012) => {
	const mat = new THREE.MeshStandardMaterial(params);
	const u = {uBevel: {value: bevel}};
	mat.onBeforeCompile = (shader) => {
		Object.assign(shader.uniforms, u);
		shader.vertexShader = ATTR_VERT + shader.vertexShader;
		shader.vertexShader = shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvBoxPos = aLocal;\nvBoxHalf = aHalf;\nvBoxQuat = aQuat;');
		shader.fragmentShader = 'uniform mat3 normalMatrix;\n' + ATTR_FRAG_HEAD + shader.fragmentShader;
		shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_begin>', ATTR_FRAG_NORMAL);
	};
	mat.customProgramCacheKey = () => 'v2-kit';
	return mat;
};
