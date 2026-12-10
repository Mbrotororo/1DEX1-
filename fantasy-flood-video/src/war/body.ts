import * as THREE from 'three';

// Части тела бойца с плавным сгибом (локоть, колено), как в Mine-imator.
// Коробка конечности разбита по высоте на ряды, развёртка скина та же, что в
// игре. Сгиб делает вершинный шейдер: нижняя половина поворачивается вокруг
// сустава, а у самого сустава угол нарастает плавно — без щелей и изломов.

// Углы прямоугольника развёртки: левый верх, правый верх, левый низ, правый низ
// Края чуть внутрь (EDGE тексела): иначе на краях граней сглаживание берёт
// соседний пиксель развёртки и вокруг бойца видны тонкие линии.
const EDGE = 0.08;
const rect = (x: number, y: number, rw: number, rh: number, flipY = false, tw = 64, th = 64): [number, number][] => {
	const x1 = (x + EDGE) / tw;
	const x2 = (x + rw - EDGE) / tw;
	const y1 = 1 - (y + EDGE) / th;
	const y2 = 1 - (y + rh - EDGE) / th;
	return flipY
		? [
				[x1, y2],
				[x2, y2],
				[x1, y1],
				[x2, y1],
			]
		: [
				[x1, y1],
				[x2, y1],
				[x1, y2],
				[x2, y2],
			];
};

// Коробка со скином (как skinBox), но с segs рядами по высоте. Развёртка —
// стандартная для моделей Minecraft, поэтому годится и для трезубца, и для щита
// (tw, th — размер их текстуры).
export const limbBox = (w: number, h: number, d: number, u: number, v: number, inflate = 0, segs = 1, tw = 64, th = 64) => {
	const geo = new THREE.BoxGeometry(w + inflate * 2, h + inflate * 2, d + inflate * 2, 1, segs, 1);
	const faces = [
		rect(u + d + w, v + d, d, h, false, tw, th), // +x — левая сторона персонажа
		rect(u, v + d, d, h, false, tw, th), // -x — правая сторона
		rect(u + d, v, w, d, false, tw, th), // верх
		rect(u + d + w, v, w, d, true, tw, th), // низ
		rect(u + d, v + d, w, h, false, tw, th), // перед
		rect(u + d + w + d, v + d, w, h, false, tw, th), // спина
	];
	const uv = geo.getAttribute('uv') as THREE.BufferAttribute;
	const index = geo.getIndex()!;
	const done = new Set<number>();
	geo.groups.forEach((g, f) => {
		const [tl, tr, bl, br] = faces[f];
		for (let i = g.start; i < g.start + g.count; i++) {
			const vi = index.getX(i);
			if (done.has(vi)) continue;
			done.add(vi);
			const a = uv.getX(vi);
			const b = uv.getY(vi);
			// билинейно: по a — слева направо, по b — снизу вверх
			const bu = bl[0] + (br[0] - bl[0]) * a;
			const bv = bl[1] + (br[1] - bl[1]) * a;
			const tu = tl[0] + (tr[0] - tl[0]) * a;
			const tv = tl[1] + (tr[1] - tl[1]) * a;
			uv.setXY(vi, bu + (tu - bu) * b, bv + (tv - bv) * b);
		}
	});
	uv.needsUpdate = true;
	return geo;
};

// ------------------------------------------------------------------ сгиб
// Поворот вокруг оси X через сустав (0, uJoint, 0). Ниже сустава — на полный
// угол uBend (как в риге), в зоне ±ZONE у сустава — плавно.
export const BEND_GLSL = /* glsl */ `
uniform float uBend;
uniform float uJoint;
float bendK(float y) { return smoothstep(uJoint + 1.3, uJoint - 1.3, y); }
vec3 bendP(vec3 p) {
	float a = uBend * bendK(p.y);
	float c = cos(a);
	float s = sin(a);
	vec3 q = p - vec3(0.0, uJoint, 0.0);
	q = vec3(q.x, q.y * c - q.z * s, q.y * s + q.z * c);
	return q + vec3(0.0, uJoint, 0.0);
}
vec3 bendN(vec3 n, float y) {
	float a = uBend * bendK(y);
	float c = cos(a);
	float s = sin(a);
	return vec3(n.x, n.y * c - n.z * s, n.y * s + n.z * c);
}
`;

export type BendU = {uBend: {value: number}; uJoint: {value: number}};

// Подключить сгиб к стандартному материалу three (Lambert, Phong)
export const bendable = <M extends THREE.Material>(mat: M, joint: number): M & {userData: {bend: BendU}} => {
	const u: BendU = {uBend: {value: 0}, uJoint: {value: joint}};
	mat.userData.bend = u;
	mat.onBeforeCompile = (shader) => {
		shader.uniforms.uBend = u.uBend;
		shader.uniforms.uJoint = u.uJoint;
		shader.vertexShader = BEND_GLSL + shader.vertexShader;
		shader.vertexShader = shader.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = bendN(objectNormal, position.y);');
		shader.vertexShader = shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = bendP(transformed);');
	};
	mat.customProgramCacheKey = () => 'war-bend';
	return mat as M & {userData: {bend: BendU}};
};
