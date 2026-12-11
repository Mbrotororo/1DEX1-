import * as THREE from 'three';
import {ease} from './anim';
import {K, type FPose} from './rig';

// «Живые» бойцы третьей части поверх ключевых поз:
//  • взгляд — голова (и чуть-чуть корпус) поворачивается к тому, на кого
//    боец смотрит: к противнику, к взрыву, к камере; взгляд переводит быстро,
//    как человек, а не плавно, как камера;
//  • толчок — удар отдаётся по телу затухающей пружиной: голову откидывает,
//    корпус качает в сторону удара, руки разлетаются и возвращаются.

// куда смотреть: точка или точка, которая движется (другой боец)
export type LookTarget = THREE.Vector3 | ((t: number) => THREE.Vector3);
export type LookKey = {t: number; at: LookTarget | null}; // null — смотреть как в позе
export type Jolt = {t: number; dir: number; power: number}; // dir — куда толкнуло (мировой угол, как facing)

const wrapA = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));
export const EYE_Y = 28 * K; // глаза над землёй
const TURN = 0.22; // за сколько секунд переводит взгляд
const MAX_YAW = 1.25; // дальше головой не повернуть — доворачивает корпус
const MAX_TWIST = 0.4;

const targetPos = (at: LookTarget, t: number) => (at instanceof THREE.Vector3 ? at : at(t));

// поворот головы к цели относительно корпуса: [yaw, pitch]
const aim = (at: LookTarget, t: number, from: THREE.Vector3, bodyYaw: number, lean: number): [number, number] => {
	const tp = targetPos(at, t);
	const dx = tp.x - from.x;
	const dz = tp.z - from.z;
	const dy = tp.y - (from.y + EYE_Y);
	const yaw = wrapA(Math.atan2(dx, dz) - bodyYaw);
	const pitch = -Math.atan2(dy, Math.max(0.3, Math.hypot(dx, dz))) - lean;
	return [yaw, Math.max(-0.7, Math.min(0.8, pitch))];
};

// keys — по времени; place — где стоит и куда смотрит боец; alive — 0..1 (мёртвые не смотрят)
export const gaze = (p: FPose, keys: LookKey[], t: number, place: {pos: THREE.Vector3; facing: number}, alive: number): FPose => {
	let i = -1;
	for (let k = 0; k < keys.length && keys[k].t <= t; k++) i = k;
	if (i < 0 || alive <= 0) return p;
	const bodyYaw = place.facing + p.yaw + p.twist;
	const angles = (at: LookTarget | null): [number, number, number] => (at ? [...aim(at, t, place.pos, bodyYaw, p.lean), 1] : [p.hy, p.hp, 0]);
	const cur = angles(keys[i].at);
	const prev = i > 0 ? angles(keys[i - 1].at) : ([p.hy, p.hp, 0] as [number, number, number]);
	const k = ease('io', Math.min(1, (t - keys[i].t) / TURN));
	const yaw = prev[0] + wrapA(cur[0] - prev[0]) * k;
	const pitch = prev[1] + (cur[1] - prev[1]) * k;
	const w = (prev[2] + (cur[2] - prev[2]) * k) * alive * 0.9;
	if (w <= 0.001) return p;
	// что не повернуть головой — доворачивает корпус
	const over = Math.sign(yaw) * Math.max(0, Math.abs(yaw) - 0.9);
	const twist = Math.max(-MAX_TWIST, Math.min(MAX_TWIST, over));
	const hy = Math.max(-MAX_YAW, Math.min(MAX_YAW, yaw - twist));
	return {...p, hy: p.hy + (hy - p.hy) * w, hp: p.hp + (pitch - p.hp) * w, twist: p.twist + twist * w};
};

// отклик пружины на удар: пик ~0.09 с, лёгкий перехлёст назад, затухает за ~0.7 с
const spring = (tau: number) => (tau < 0 || tau > 1.2 ? 0 : Math.exp(-6.3 * tau) * Math.sin(12.5 * tau) * 1.75);

export const jolt = (p: FPose, jolts: Jolt[], t: number, facing: number): FPose => {
	let fwd = 0;
	let side = 0;
	let arms = 0;
	for (const j of jolts) {
		const e = spring(t - j.t) * j.power;
		if (e === 0) continue;
		const rel = j.dir - facing - p.yaw;
		fwd += Math.cos(rel) * e; // толкнуло вперёд (+) или назад (−)
		side += Math.sin(rel) * e; // к левой руке (+) или к правой (−)
		arms += Math.abs(e);
	}
	if (fwd === 0 && side === 0) return p;
	return {
		...p,
		lean: p.lean + 0.32 * fwd,
		roll: p.roll - 0.22 * side,
		twist: p.twist + 0.25 * side,
		hp: p.hp + 0.55 * fwd,
		hy: p.hy + 0.35 * side,
		hr: p.hr - 0.25 * side,
		aRo: p.aRo + 0.3 * arms,
		aLo: p.aLo + 0.3 * arms,
		aRf: p.aRf + 0.2 * arms,
		aLf: p.aLf + 0.2 * arms,
	};
};

// насколько боец «жив» для взгляда: после смерти гаснет за 0.3 с, после возрождения возвращается
export const aliveK = (t: number, deadAt?: number, wakeAt?: number) =>
	wakeAt !== undefined && t >= wakeAt ? Math.min(1, (t - wakeAt) / 0.8) : deadAt === undefined ? 1 : Math.max(0, Math.min(1, 1 - (t - deadAt) / 0.3));
