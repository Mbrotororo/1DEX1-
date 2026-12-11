import * as THREE from 'three';
import {CROUCH, DODGE, FALL_BACK, FALL_FWD, FALL_SIDE, GUARD_HEAVY, HURT, KNEEL, LAUNCH, MACE_SLAM, MACE_UP, PIERCED, RUN_A, RUN_B, SLASH_H, TUCK, WIND_H, at, sample, type Key} from '../anim';
import {Puppet, Stage, faceTo, v3, type Fall, type Style} from '../film/kit';
import {P, type FPose} from '../rig';
import type {FighterDef} from '../roster';
import {looseAt, stumpOnBody, stumpOnPart, type SeverPart} from '../sever';
import {chestAt, clashBurst, droppedAt, placeAt, rootAt, type Actor, type PathKey} from '../stage';
import {EYE_Y, type LookTarget} from '../vivid';
import type {Solid3} from './solid3';
import {footY3} from './world3';

// Постановка «живого» боя третьей части. Поверх обычной сцены:
//  • все бойцы живые — дышат, моргают, следят глазами за противником,
//    оглядываются на соседние схватки, после победы смотрят на убитого;
//  • удары отдаются по телу (толчок пружиной), клинки — по рукам;
//  • смерти разные: падает лицом, навзничь, на бок, пятится и падает,
//    разворачивается от удара, стоит на коленях, отлетает, хватается за горло;
//  • можно отрубить голову или руку: часть летит и катится по снегу, из среза
//    бьёт кровь, на снегу остаются капли и лужи.

export type Death = Fall | 'stagger' | 'spin' | 'knees' | 'fly' | 'clutch' | 'headless';
export type Finish = Death | 'behead' | 'armR' | 'armL';

// куда смотреть на другого бойца: в лицо, а если он уже лежит — вниз на тело
export const eyesOf =
	(a: Actor) =>
	(t: number): THREE.Vector3 => {
		const pl = rootAt(a, t);
		const h = EYE_Y * (a.def.scale ?? 1) - 0.08;
		const down = a.deadAt === undefined ? 0 : Math.min(1, Math.max(0, (t - a.deadAt - 0.7) / 1.0));
		return v3(pl.x, pl.y + h * (1 - down) + 0.25 * down, pl.z);
	};

const pick = (base: string, n: number, i: number) => `${base}${(i % n) + 1}`;
// оружие уже выбито к моменту t и ещё не поднято — второй раз ронять нечего
const disarmed = (a: Actor, t: number) => Boolean(a.drop && a.drop.t <= t && (a.drop.until === undefined || a.drop.until > t));

// схватился за горло / грудь
const CLUTCH: FPose = P({lRf: 0.15, kR: 0.35, lLf: -0.1, kL: 0.3, lRo: 0.08, lLo: 0.08, lean: 0.3, hp: 0.35, aRf: 1.35, aRo: -0.3, eR: 1.95, wpR: 1.2, aLf: 1.3, aLo: -0.3, eL: 2.0, wpL: 1.2});
// пятится: шаги назад, руки в стороны
const STAG_A: FPose = P({lRf: -0.45, kR: 0.3, lLf: 0.35, kL: 0.55, lean: -0.3, hp: -0.3, hy: 0.25, aRf: 0.6, aRo: 0.8, eR: 0.5, wpR: 1.6, aLf: 0.5, aLo: 0.9, eL: 0.4, wpL: 1.4});
const STAG_B: FPose = P({lRf: 0.4, kR: 0.6, lLf: -0.5, kL: 0.3, lean: -0.4, hp: -0.45, hy: -0.2, aRf: 0.7, aRo: 1.0, eR: 0.3, wpR: 1.6, aLf: 0.7, aLo: 1.05, eL: 0.3, wpL: 1.4});
// без головы: тело ещё стоит, руки обмякли
const SLACK: FPose = P({lRf: 0.1, kR: 0.25, lLf: -0.05, kL: 0.2, lRo: 0.1, lLo: 0.1, lean: 0.08, aRf: 0.15, aRo: 0.25, eR: 0.2, wpR: 1.1, aLf: 0.1, aLo: 0.25, eL: 0.2, wpL: 1.0});
// держится за обрубок правой (R) или левой (L) руки
const HOLD_STUMP = {
	R: P({lRf: 0.3, kR: 0.55, lLf: -0.3, kL: 0.45, lRo: 0.1, lLo: 0.12, lean: 0.35, twist: -0.35, hp: 0.3, hy: -0.6, aRf: 0, aRo: 0.2, eR: 0, wpR: 1.2, aLf: 1.2, aLo: -0.75, eL: 1.55, wpL: 1.2}),
	L: P({lRf: 0.3, kR: 0.45, lLf: -0.3, kL: 0.55, lRo: 0.12, lLo: 0.1, lean: 0.35, twist: 0.35, hp: 0.3, hy: 0.6, aRf: 1.2, aRo: -0.75, eR: 1.55, wpR: 1.2, aLf: 0, aLo: 0.2, eL: 0, wpL: 1.2}),
};

// оружие выбито: рука отлетает вверх, кисть пустая
const FLUNG: FPose = P({
	lRf: 0.45,
	kR: 0.45,
	lRo: 0.12,
	lLf: -0.15,
	kL: 0.3,
	lLo: 0.16,
	lean: -0.35,
	twist: 0.3,
	hp: -0.3,
	hy: 0.15,
	aRf: 2.5,
	aRo: 0.55,
	eR: 0.25,
	wpR: 1.2,
	aLf: 0.5,
	aLo: 0.7,
	eL: 0.5,
	wpL: 1.6,
});
// без оружия: кулаки у лица
const FISTS: FPose = P({
	lRf: 0.25,
	kR: 0.35,
	lRo: 0.12,
	lLf: -0.2,
	kL: 0.3,
	lLo: 0.16,
	lean: 0.12,
	twist: 0.15,
	hy: -0.1,
	aRf: 1.0,
	aRo: 0.15,
	eR: 1.75,
	wpR: 1.5,
	aLf: 0.9,
	aLo: 0.2,
	eL: 1.8,
	wpL: 1.4,
});
// присел и тянется правой к рукояти в снегу
const PICK: FPose = P({lRf: 0.8, kR: 1.25, lRo: 0.1, lLf: 0.15, kL: 1.0, lLo: 0.12, lean: 0.45, hp: 0.3, aRf: 1.15, aRo: 0.05, eR: 0.1, wpR: 1.5, aLf: 0.25, aLo: 0.35, eL: 0.6, wpL: 1.4});

// где кисть в позе PICK относительно ног: [вперёд, вправо]
const PICK_REACH = [0.8, 0.43];
const Y = new THREE.Vector3(0, 1, 0);
// поставить куклу в мировую точку (сдвиг в осях её исходного разворота)
const placeLocal = (p: Puppet, w: THREE.Vector3) => {
	const v = w.clone().sub(p.a.pos).setY(0).applyAxisAngle(Y, -p.a.facing);
	p.x = v.x;
	p.z = v.z;
};

// на какой сцене стоит боец (бег по площади обходит препятствия этой сцены)
const stageOf = new WeakMap<Puppet, LiveStage>();
export const solidOf = (p: Puppet) => stageOf.get(p)?.solid ?? null;

export class LiveStage extends Stage {
	private k = 0;
	// препятствия площади (дома, ёлки, фонари, ПК…): поставленные внутрь сдвигаются, бегущие обходят
	solid: Solid3 | null = null;
	// живой (не лежащий) боец уже стоит ближе r к точке
	private crowded(q: THREE.Vector3, r: number) {
		return this.puppets.some((p) => {
			if (p.a.deadAt !== undefined) return false;
			const o = placeAt(p.a, 0).pos;
			return Math.hypot(o.x - q.x, o.z - q.z) < r;
		});
	}
	// свободное место: не в блоках и не внутри другого бойца
	private settle(pos: THREE.Vector3) {
		const sol = this.solid;
		if (!sol) return pos;
		let q = sol.nudge(pos);
		if (!this.crowded(q, 0.6)) return q;
		for (let r = 0.15; r <= 6; r += 0.15)
			for (let k = 0; k < 24; k++) {
				q = pos.clone().add(new THREE.Vector3(Math.cos((k / 24) * Math.PI * 2) * r, 0, Math.sin((k / 24) * Math.PI * 2) * r));
				if (sol.free(q.x, q.z) && !this.crowded(q, 0.6)) return q;
			}
		return sol.nudge(pos);
	}
	add(def: FighterDef | string, pos: THREE.Vector3, facing: number, pose?: FPose) {
		const p = super.add(def, this.settle(pos), facing, pose);
		stageOf.set(p, this);
		p.a.alive = true;
		p.a.soft = true;
		p.a.look = [];
		p.a.jolts = [];
		p.a.track = [];
		return p;
	}
	// Перед сборкой: прибежавший не встаёт внутрь того, кто уже стоит на месте.
	// Если после конца пути боец долго (больше секунды) стоит впритык к другому,
	// точка прибытия плавно сдвигается в сторону — туда, где свободно.
	override build(len: number) {
		this.spread(len);
		return super.build(len);
	}
	private spread(len: number) {
		const acts = this.puppets.map((p) => p.a);
		for (const a of acts) a.keys.sort((x, y) => x.t - y.t);
		const DT = 0.1;
		const n = Math.ceil(len / DT) + 1;
		const live = (a: Actor, t: number) => !(a.deadAt !== undefined && t > a.deadAt);
		const fill = (a: Actor, g: Float32Array, from = 0) => {
			for (let k = from; k < n; k++) {
				const r = rootAt(a, k * DT);
				g[k * 3] = r.x;
				g[k * 3 + 1] = r.y;
				g[k * 3 + 2] = r.z;
			}
			return g;
		};
		const grid = acts.map((a) => fill(a, new Float32Array(n * 3)));
		acts.forEach((a, i) => {
			const ps = a.path;
			if (!ps || ps.length < 2) return;
			const tEnd = ps[ps.length - 1].t;
			const k0 = Math.ceil(tEnd / DT);
			for (let iter = 0; iter < 3 && k0 < n; iter++) {
				const push = new THREE.Vector3();
				let hits = 0;
				for (let k = k0; k < n && live(a, k * DT); k++) {
					const t = k * DT;
					const g = grid[i];
					acts.forEach((b, j) => {
						if (j === i || !live(b, t)) return;
						const h = grid[j];
						if (Math.abs(g[k * 3 + 1] - h[k * 3 + 1]) > 1.2) return;
						const dx = g[k * 3] - h[k * 3];
						const dz = g[k * 3 + 2] - h[k * 3 + 2];
						const d = Math.hypot(dx, dz);
						if (d >= 0.65) return;
						hits++;
						if (d < 1e-3) push.x += 0.75;
						else push.add(new THREE.Vector3((dx / d) * (0.8 - d), 0, (dz / d) * (0.8 - d)));
					});
				}
				if (hits * DT < 1.2) break; // мимолётное касание — не повод сдвигать место
				const off = push.divideScalar(hits).clampLength(0, 1);
				if (off.length() < 0.05) break;
				const end = ps[ps.length - 1].p;
				if (this.solid && !this.solid.free(end.x + off.x, end.z + off.z)) break;
				const ramp = 0.6;
				for (const key of ps) {
					if (key.t < tEnd - ramp) continue;
					key.p = key.p.clone().addScaledVector(off, Math.min(1, (key.t - (tEnd - ramp)) / ramp));
				}
				fill(a, grid[i], Math.max(0, Math.floor((tEnd - ramp) / DT)));
			}
		});
		// На бегу: двое не проходят друг сквозь друга — бегущий чуть сворачивает в сторону и возвращается на линию
		const sm = (e0: number, e1: number, x: number) => {
			const k = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
			return k * k * (3 - 2 * k);
		};
		acts.forEach((a, i) => {
			const ps = a.path;
			if (!ps || ps.length < 2) return;
			if (ps.some((k) => Math.abs(k.p.y) > 0.01)) return; // по склону и ступенькам — как поставлено (там прыжки по блокам)
			const t0 = ps[0].t;
			const tEnd = ps[ps.length - 1].t;
			type Ep = {k0: number; k1: number; j: number; dmin: number};
			const find = () => {
				const eps: Ep[] = [];
				const g = grid[i];
				for (let k = Math.max(0, Math.ceil(t0 / DT)); k * DT <= tEnd && k < n; k++) {
					const t = k * DT;
					if (!live(a, t)) break;
					acts.forEach((b, j) => {
						if (j === i || !live(b, t)) return;
						const h = grid[j];
						if (Math.abs(g[k * 3 + 1] - h[k * 3 + 1]) > 1.2) return;
						const d = Math.hypot(g[k * 3] - h[k * 3], g[k * 3 + 2] - h[k * 3 + 2]);
						if (d >= 0.6) return;
						const e = eps.find((x) => x.j === j && (k - x.k1) * DT <= 0.25);
						if (e) {
							e.k1 = k;
							e.dmin = Math.min(e.dmin, d);
						} else eps.push({k0: k, k1: k, j, dmin: d});
					});
				}
				return eps;
			};
			let keys: PathKey[] | null = null;
			// несколько проходов: обошёл одного — проверяет, не налетел ли на другого
			for (let iter = 0; iter < 4; iter++) {
				const eps = find();
				if (!eps.length) break;
				if (!keys) {
					// путь — плотно (как шёл), потом сдвиги
					keys = [];
					for (let t = t0; t < tEnd; t += 1 / 30) {
						const pl = placeAt(a, t);
						keys.push({t, p: pl.pos.clone(), f: pl.facing, e: 'lin'});
					}
					const pe = placeAt(a, tEnd);
					keys.push({t: tEnd, p: pe.pos.clone(), f: pe.facing, e: 'lin'});
				}
				const ks = keys;
				let moved = false;
				for (const e of eps) {
					const tc = ((e.k0 + e.k1) / 2) * DT;
					const pa = placeAt(a, tc - 0.15).pos;
					const pb = placeAt(a, tc + 0.15).pos;
					const dir = pb.clone().sub(pa).setY(0);
					if (dir.lengthSq() < 1e-6) continue; // стоит — это не встречный на бегу
					dir.normalize();
					const nrm = new THREE.Vector3(-dir.z, 0, dir.x);
					const kc = Math.round(tc / DT);
					const away = (grid[i][kc * 3] - grid[e.j][kc * 3]) * nrm.x + (grid[i][kc * 3 + 2] - grid[e.j][kc * 3 + 2]) * nrm.z;
					const amp = Math.min(0.6, 0.8 - e.dmin);
					const e0 = e.k0 * DT;
					const e1 = e.k1 * DT;
					const hit = ks.map((key) => (key.t < tEnd - 0.05 ? sm(e0 - 0.55, e0 - 0.05, key.t) * (1 - sm(e1 + 0.05, e1 + 0.55, key.t)) : 0));
					// в свою сторону, а если там стена или ёлка — в другую; некуда — бежит как бежал
					const sign = [away >= 0 ? 1 : -1, away >= 0 ? -1 : 1].find(
						(sg) => !this.solid || ks.every((key, m) => hit[m] <= 0 || this.solid!.free(key.p.x + nrm.x * sg * amp * hit[m], key.p.z + nrm.z * sg * amp * hit[m])),
					);
					if (sign === undefined) continue;
					ks.forEach((key, m) => {
						if (hit[m] > 0) key.p.addScaledVector(nrm, sign * amp * hit[m]);
					});
					moved = true;
				}
				a.path = [...ps.filter((k) => k.t < t0), ...ks];
				fill(a, grid[i], Math.max(0, Math.floor(t0 / DT)));
				if (!moved) break;
			}
		});
	}
	// камера в третьей части плавная: удары её не трясут
	override shake(_t: number, _power: number, _len?: number) {
		return this;
	}
	// после всех ключей (позы известны целиком)
	private defer(fn: () => void) {
		this.burst(() => {
			fn();
			return [];
		});
	}
	// смотреть на бойца, в точку или как в позе (null)
	watch(p: Puppet, t: number, at: Puppet | THREE.Vector3 | LookTarget | null) {
		p.a.look!.push({t, at: at instanceof Puppet ? eyesOf(at.a) : at});
		p.a.look!.sort((x, y) => x.t - y.t);
		return this;
	}
	// корпусом к цели: с t боец всё время доворачивается к ней (null — как в позе)
	track(p: Puppet, t: number, at: Puppet | THREE.Vector3 | LookTarget | null) {
		p.a.track!.push({t, at: at instanceof Puppet ? (tt: number) => rootAt(at.a, tt) : at});
		p.a.track!.sort((x, y) => x.t - y.t);
		return this;
	}
	// и глазами, и корпусом
	face(p: Puppet, t: number, at: Puppet | null) {
		return this.watch(p, t, at).track(p, t, at);
	}
	// оглянуться на цель на len секунд и вернуться к прежней
	glance(p: Puppet, t: number, at: Puppet | THREE.Vector3 | LookTarget, len = 0.6) {
		const keys = p.a.look!;
		let back: LookTarget | null = null;
		for (const k of keys) if (k.t <= t) back = k.at;
		this.watch(p, t, at);
		keys.push({t: t + len, at: back});
		keys.sort((x, y) => x.t - y.t);
		return this;
	}
	// толчок в сторону от from (или по углу dir)
	shove(p: Puppet, t: number, from: Puppet | number, power: number) {
		this.defer(() => {
			const dir = typeof from === 'number' ? from : faceTo(chestAt(from.a, t), chestAt(p.a, t));
			p.a.jolts!.push({t, dir, power});
		});
		return this;
	}
	pair(a: string, b: string, c: THREE.Vector3, ang: number, d = 2.6) {
		const r = super.pair(a, b, c, ang, d);
		this.face(r[0], 0, r[1]).face(r[1], 0, r[0]);
		return r;
	}
	duo(a: FighterDef, b: FighterDef, c0: THREE.Vector3, ang: number, d = 2.6) {
		const dir = new THREE.Vector3(Math.sin(ang), 0, Math.cos(ang));
		// пара целиком — подальше от ёлок и стен (головы не в хвое, место для шагов)
		let c = c0;
		const sol = this.solid;
		if (sol) {
			const ok = (q: THREE.Vector3, m: number) =>
				[-1, 1].every((sg) => {
					const e = q.clone().addScaledVector(dir, (sg * d) / 2);
					return sol.free(e.x, e.z, m) && !this.crowded(e, 1.0);
				});
			// ближайшее место, где оба стоят свободно (под нижними ветками большой ёлки — нельзя)
			if (!ok(c, 0.65))
				found: for (const m of [0.65, 0.5])
					for (let r = 0.25; r <= 12; r += 0.25)
						for (let k = 0; k < 32; k++) {
							const q = c0.clone().add(new THREE.Vector3(Math.cos((k / 32) * Math.PI * 2) * r, 0, Math.sin((k / 32) * Math.PI * 2) * r));
							if (ok(q, m)) {
								c = q;
								break found;
							}
						}
		}
		const pa = this.add(a, c.clone().addScaledVector(dir, -d / 2), ang);
		const pb = this.add(b, c.clone().addScaledVector(dir, d / 2), ang + Math.PI);
		this.face(pa, 0, pb).face(pb, 0, pa);
		return [pa, pb] as const;
	}

	clash(a: Puppet, b: Puppet, t: number, o: {style?: Style; power?: number; slow?: number; big?: boolean} = {}) {
		super.clash(a, b, t, o);
		this.shove(a, t, b, 0.3 * (o.power ?? 1)).shove(b, t, a, 0.3 * (o.power ?? 1));
	}
	block(a: Puppet, b: Puppet, t: number, o: {style?: Style; slow?: number} = {}) {
		super.block(a, b, t, o);
		this.shove(b, t, a, 0.5).shove(a, t, b, 0.18);
	}
	hit(a: Puppet, b: Puppet, t: number, o: {style?: Style; crit?: boolean; knock?: number; slow?: number; heavy?: boolean} = {}) {
		super.hit(a, b, t, o);
		this.shove(b, t, a, o.crit ? 1.25 : 0.85);
		this.bleed(b, t, 0.35);
	}
	// кровь на скине растёт с каждым ранением
	bleed(b: Puppet, t: number, add: number) {
		const keys = (b.a.blood ??= [{t: 0, level: 0}]);
		const last = keys[keys.length - 1].level;
		keys.push({t, level: Math.min(1, last + add)});
		keys.sort((x, y) => x.t - y.t);
		this.burst(() => {
			const c = rootAt(b.a, t);
			return [
				{
					t,
					pos: v3(c.x, placeAt(b.a, t).pos.y + 1.3, c.z),
					dir: v3(Math.sin(b.a.facing + Math.PI), 0.6, Math.cos(b.a.facing + Math.PI)).normalize(),
					kind: 'blood',
					power: 0.35 + add,
					seed: 5000 + this.k++,
				},
			];
		});
	}
	kill(a: Puppet, b: Puppet, t: number, o: {style?: Style; fall?: Death; stick?: boolean; slow?: number; crit?: boolean} = {}) {
		super.kill(a, b, t, o as {fall?: Fall});
		this.shove(b, t, a, 1.4);
		this.bleed(b, t, 0.4);
		// победитель смотрит на убитого
		this.watch(a, t + 0.9, b);
	}

	// Смерть — разная. Обычные (fwd, back, side) — как раньше
	// куда упасть, чтобы тело легло на свободное место, а не в ёлку, подарок или стену
	private room(b: Puppet, t: number, fall: Fall): {fall: Fall; yaw: number} {
		const sol = this.solid;
		if (!sol) return {fall, yaw: 0};
		const pl = placeAt(b.a, t);
		const root = new THREE.Vector3(b.x, 0, b.z).applyAxisAngle(Y, pl.facing).add(pl.pos);
		// и не головой в ступеньку склона: на холме — вниз или вдоль
		const line = (d: THREE.Vector3) => {
			for (let s = 0.3; s <= 1.9; s += 0.2) {
				const x = root.x + d.x * s;
				const z = root.z + d.z * s;
				if (!sol.free(x, z, 0.3) || footY3(x, z, false, 0.2) > pl.pos.y + 0.05) return false;
			}
			return true;
		};
		const ok = (f: Fall, yaw: number) => {
			const fwd = new THREE.Vector3(0, 0, 1).applyAxisAngle(Y, pl.facing + yaw);
			if (f === 'fwd') return line(fwd);
			if (f === 'back') return line(fwd.negate());
			const side = new THREE.Vector3(1, 0, 0).applyAxisAngle(Y, pl.facing + yaw);
			return line(side) && line(side.clone().negate());
		};
		// сперва как задумано (чуть довернувшись), потом другой стороной, потом — куда угодно, где есть место
		const cands: [Fall, number][] = [
			[fall, 0],
			[fall, 0.5],
			[fall, -0.5],
			[fall, 1.0],
			[fall, -1.0],
			['back', 0],
			['fwd', 0],
			['side', 0],
		];
		for (const y of [1.5, -1.5, 2.0, -2.0, 2.5, -2.5, Math.PI]) for (const f of [fall, ...(['back', 'fwd'] as Fall[]).filter((x) => x !== fall)]) cands.push([f, y]);
		const hit = cands.find(([f, y]) => ok(f, y));
		return hit ? {fall: hit[0], yaw: hit[1]} : {fall, yaw: 0};
	}
	die(b: Puppet, t: number, fall: Death = 'fwd', stick?: boolean) {
		if (fall === 'fwd' || fall === 'back' || fall === 'side') {
			const r = this.room(b, t, fall);
			const n = b.a.keys.length;
			super.die(b, t, r.fall, stick);
			// падает с доворотом: поворачивается тело, место (корень) остаётся
			if (r.yaw)
				for (const k of b.a.keys.slice(n + 1)) {
					const o = new THREE.Vector3(k.p.x, 0, k.p.z).applyAxisAngle(Y, -r.yaw);
					k.p = {...k.p, yaw: (k.p.yaw ?? 0) + r.yaw, x: o.x, z: o.z};
				}
		} else {
			b.key(t, b.last.p);
			b.hit(t);
			let down = t + 1.2;
			if (fall === 'stagger') {
				b.step(-0.25).key(t + 0.2, HURT, 'out');
				b.step(-0.4).key(t + 0.55, STAG_A, 'io');
				b.step(-0.4).key(t + 0.92, STAG_B, 'io');
				b.step(-0.25).key(t + 1.4, FALL_BACK, 'in');
				down = t + 1.4;
				b.a.deadAt = t + 0.7;
			} else if (fall === 'spin') {
				b.key(t + 0.28, {...PIERCED, yaw: 1.5}, 'out');
				b.key(t + 0.7, {...KNEEL, yaw: 2.5}, 'io');
				b.key(t + 1.15, {...FALL_SIDE, yaw: 3.0}, 'in');
				down = t + 1.15;
				b.a.deadAt = t;
			} else if (fall === 'knees') {
				b.key(t + 0.25, at(PIERCED, {z: -0.2}), 'out');
				b.key(t + 0.85, at(KNEEL, {z: -0.2}), 'io');
				b.key(t + 1.6, at({...KNEEL, lean: 0.4, hp: 0.85, aRo: 0.25, aLo: 0.25}, {z: -0.2}), 'io');
				b.key(t + 2.5, at(FALL_FWD, {z: 0.1}), 'in');
				down = t + 2.5;
				b.a.deadAt = t + 0.85;
				this.sound(t + 0.85, pick('step/snow', 4, this.k++), 0.7);
			} else if (fall === 'fly') {
				b.step(-0.9).key(t + 0.22, {...HURT, air: 1, y: 0.5, pitch: -0.55, lean: -0.5}, 'out');
				b.step(-1.2).key(t + 0.62, FALL_BACK, 'in');
				b.step(-0.25).key(t + 0.95, FALL_BACK, 'out');
				down = t + 0.62;
				b.a.deadAt = t;
			} else if (fall === 'clutch') {
				b.key(t + 0.25, CLUTCH, 'out');
				b.step(-0.2).key(t + 0.75, {...CLUTCH, lean: 0.5, hp: 0.55}, 'io');
				b.key(t + 1.25, {...KNEEL, aRf: CLUTCH.aRf, aRo: CLUTCH.aRo, eR: CLUTCH.eR, aLf: CLUTCH.aLf, aLo: CLUTCH.aLo, eL: CLUTCH.eL}, 'io');
				b.key(t + 1.95, FALL_SIDE, 'in');
				down = t + 1.95;
				b.a.deadAt = t + 1.0;
			} else {
				// без головы: тело ещё мгновение стоит, руки падают, колени, лицом в снег
				b.key(t + 0.35, SLACK, 'out');
				b.key(t + 1.0, at(KNEEL, {z: -0.1}), 'in');
				b.hold(t + 1.35);
				b.key(t + 1.95, at(FALL_FWD, {z: 0.0}), 'in');
				down = t + 1.95;
				b.a.deadAt = t;
				this.sound(t + 1.0, pick('step/snow', 4, this.k++), 0.7);
			}
			if (!disarmed(b.a, t)) b.a.drop = {t: t + 0.2, stick};
			this.sound(t, pick('damage/hit', 3, this.k++), 0.9);
			this.sound(down, 'damage/fallbig', 0.5);
			this.sound(down, pick('dig/snow', 4, this.k++), 0.8);
		}
		// отрубленная рука унесла оружие — из кисти выпадать нечему
		if (b.a.sever?.some((s) => s.part === 'armR' && s.t <= t + 0.2)) b.a.drop = undefined;
	}

	// ------------------------------------------------------------------ отрубить
	// part отлетает от удара a (толчок — от a к b и вверх), из среза бьёт кровь
	private severPart(a: Puppet, b: Puppet, t: number, part: SeverPart, power = 1) {
		const sv = {t, part, push: new THREE.Vector3(), spin: new THREE.Vector3()};
		(b.a.sever ??= []).push(sv);
		this.defer(() => {
			const d = chestAt(b.a, t).sub(chestAt(a.a, t)).setY(0);
			if (d.lengthSq() < 1e-4) d.set(0, 0, 1);
			d.normalize();
			const side = new THREE.Vector3(-d.z, 0, d.x);
			const rnd = (i: number) => Math.sin((this.k + 1) * 12.9898 + i * 78.233) * 0.5;
			sv.push
				.copy(d)
				.multiplyScalar(2.2 * power)
				.addScaledVector(side, (part === 'armR' ? -1 : part === 'armL' ? 1 : rnd(1)) * 1.4)
				.add(v3(0, part === 'head' ? 3.6 : 2.8, 0));
			sv.spin
				.copy(side)
				.multiplyScalar(-9 * power)
				.add(v3(rnd(2) * 4, rnd(3) * 6, rnd(4) * 4));
		});
		// брызги в момент удара, струи из среза на теле и на отрубленной части, лужи
		this.burst(() => {
			const out = [];
			const s0 = stumpOnBody(b.a, part, t);
			out.push({
				t,
				pos: s0.pos,
				dir: s0.dir
					.clone()
					.add(v3(0, 0.4, 0))
					.normalize(),
				kind: 'blood' as const,
				power: 1.3,
				seed: 6000 + this.k++,
			});
			const len = part === 'head' ? 1.7 : 1.1;
			for (let i = 0, tt = t + 0.05; tt < t + len; tt += 0.08, i++) {
				const s = stumpOnBody(b.a, part, tt);
				// сердце толкает кровь рывками и всё слабее
				const beat = 0.6 + 0.4 * Math.cos(i * 1.9);
				out.push({t: tt, pos: s.pos, dir: s.dir, kind: 'gush' as const, power: (1 - (tt - t) / len) * beat * (part === 'head' ? 1.2 : 0.8), seed: 6000 + this.k++});
			}
			for (let tt = t + 0.04; tt < t + 0.6; tt += 0.1) {
				const s = stumpOnPart(b.a, b.a.sever!.find((x) => x.t === t && x.part === part)!, tt);
				if (s) out.push({t: tt, pos: s.pos, dir: s.dir, kind: 'gush' as const, power: 0.5 * (1 - (tt - t) / 0.6), seed: 6000 + this.k++});
			}
			// лужа там, где легла часть, и у обрубка, когда тело упало
			const sv2 = b.a.sever!.find((x) => x.t === t && x.part === part)!;
			const rest = looseAt(b.a, sv2, t + 2.5);
			if (rest) {
				const p = new THREE.Vector3().setFromMatrixPosition(rest);
				out.push({t: t + 0.9, pos: v3(p.x, 0, p.z), dir: v3(0, 1, 0), kind: 'pool' as const, power: part === 'head' ? 1 : 0.7, seed: 6000 + this.k++});
			}
			const lie = stumpOnBody(b.a, part, t + 3);
			out.push({t: t + 2.2, pos: v3(lie.pos.x, 0, lie.pos.z), dir: v3(0, 1, 0), kind: 'pool' as const, power: 1.3, seed: 6000 + this.k++});
			return out;
		});
		this.sound(t, pick('entity/player/attack/crit', 3, this.k++), 1);
		this.sound(t, pick('damage/hit', 3, this.k++), 1);
		this.sound(t + 0.02, pick('entity/player/attack/knockback', 4, this.k++), 0.8);
		this.sound(t + 0.7, pick('dig/snow', 4, this.k++), 0.6);
		return sv;
	}

	// Голову с плеч: горизонтальный удар a, голова летит, тело падает следом
	behead(a: Puppet, b: Puppet, t: number, o: {slow?: number; power?: number} = {}) {
		a.key(t - 0.36, a.guard);
		a.key(t - 0.26, WIND_H);
		a.step(0.25);
		a.key(t, SLASH_H, 'in');
		a.key(t + 0.35, {...SLASH_H, lean: SLASH_H.lean + 0.1}, 'out');
		a.key(t + 1.0, a.guard, 'io');
		this.sound(t - 0.06, pick('entity/player/attack/sweep', 7, this.k++), 0.7);
		this.severPart(a, b, t, 'head', o.power ?? 1);
		this.die(b, t, 'headless');
		this.shove(b, t, a, 0.9);
		const keys = (b.a.blood ??= [{t: 0, level: 0}]);
		keys.push({t, level: Math.max(0.6, keys[keys.length - 1].level)});
		this.watch(a, t + 0.15, (tt) => {
			const sv = b.a.sever!.find((s) => s.part === 'head' && s.t === t)!;
			const m = looseAt(b.a, sv, tt);
			return m ? new THREE.Vector3().setFromMatrixPosition(m) : eyesOf(b.a)(tt);
		});
		this.watch(a, t + 1.6, b);
		this.shake(t, 1.1);
		if (o.slow) this.slow(t - 0.12, o.slow, 0.15);
	}

	// Руку долой: b хватается за обрубок, смотрит, куда она упала; потом — die (или живёт)
	cutArm(a: Puppet, b: Puppet, t: number, side: 'R' | 'L', o: {slow?: number; die?: Death | false; dieAt?: number} = {}) {
		a.key(t - 0.4, a.guard);
		a.key(t - 0.3, {...WIND_H, aRf: 2.2, eR: 1.4});
		a.step(0.2);
		a.key(t, {...SLASH_H, aRf: 0.3, lean: 0.4}, 'in');
		a.key(t + 0.9, a.guard, 'io');
		this.sound(t - 0.06, pick('entity/player/attack/sweep', 7, this.k++), 0.7);
		const sv = this.severPart(a, b, t, side === 'R' ? 'armR' : 'armL', 0.8);
		b.key(t, b.last.p);
		b.hit(t);
		b.step(-0.3).key(t + 0.3, HOLD_STUMP[side], 'out');
		b.step(-0.15).key(t + 0.9, {...HOLD_STUMP[side], lean: 0.45, hp: 0.4}, 'io');
		this.shove(b, t, a, 1.0);
		this.bleed(b, t, 0.45);
		// смотрит на свою руку в снегу
		this.watch(b, t + 0.25, (tt) => {
			const m = looseAt(b.a, sv, tt);
			return m ? new THREE.Vector3().setFromMatrixPosition(m) : eyesOf(a.a)(tt);
		});
		this.watch(b, t + 1.4, a);
		if (side === 'R') b.a.drop = undefined;
		this.shake(t, 0.9);
		if (o.slow) this.slow(t - 0.12, o.slow, 0.18);
		if (o.die) this.die(b, o.dieAt ?? t + 1.1, o.die);
	}

	// ------------------------------------------------------------------ обезоружить
	// a снизу вверх бьёт по клинку b: оружие, крутясь, взлетает и втыкается в снег
	// за спиной b сбоку (side: 1 — слева от b, -1 — справа). b провожает его глазами.
	// Возвращает точку, куда оно воткнётся.
	disarm(a: Puppet, b: Puppet, t: number, o: {side?: 1 | -1; dist?: number; slow?: number} = {}) {
		a.key(t - 0.36, a.guard);
		a.key(t - 0.24, {...WIND_H, aRf: 0.15, eR: 0.45, lean: 0.35});
		a.step(0.25);
		a.key(t, {...SLASH_H, aRf: 2.2, eR: 0.35, lean: -0.15, hp: -0.2}, 'in');
		a.key(t + 0.55, a.guard, 'io');
		b.key(t - 0.04, b.guard);
		b.step(-0.35);
		b.key(t + 0.18, FLUNG, 'out');
		b.key(t + 0.75, FISTS, 'io');
		const fwd = new THREE.Vector3(Math.sin(b.a.facing), 0, Math.cos(b.a.facing));
		const left = new THREE.Vector3(fwd.z, 0, -fwd.x);
		const d = o.dist ?? 3.2;
		const to = b
			.spot()
			.addScaledVector(fwd, -0.55 * d)
			.addScaledVector(left, (o.side ?? 1) * 0.8 * d);
		b.a.drop = {t: t + 0.03, stick: true, to, up: 5.4, spin: 15};
		this.burst(() => clashBurst(a.a, b.a, t, 1.3));
		this.sound(t - 0.06, pick('entity/player/attack/sweep', 7, this.k++), 0.6);
		this.sound(t, pick('entity/player/attack/knockback', 4, this.k++), 1);
		this.sound(t, pick('block/chain/break', 4, this.k++), 0.8, 1.2);
		// падение: звук втыкания там, где клинок остановился
		this.defer(() => {
			let prev = droppedAt(b.a, t + 0.05);
			for (let tt = t + 0.1; tt < t + 3 && prev; tt += 0.02) {
				const m = droppedAt(b.a, tt);
				if (!m) break;
				const y0 = new THREE.Vector3().setFromMatrixPosition(prev).y;
				const y1 = new THREE.Vector3().setFromMatrixPosition(m).y;
				if (Math.abs(y1 - y0) < 1e-6 && tt > t + 0.3) {
					this.sound(tt, pick('item/trident/ground_impact', 4, this.k++), 0.9);
					this.sound(tt, pick('dig/snow', 4, this.k++), 0.8);
					break;
				}
				prev = m;
			}
		});
		// глаза за летящим клинком
		const mine = b.a.drop;
		this.watch(b, t + 0.08, (tt) => {
			// если оружие потом выпало ещё раз (поднял и снова уронил) — смотреть уже некуда
			const m = b.a.drop === mine ? droppedAt(b.a, tt) : null;
			return m ? new THREE.Vector3().setFromMatrixPosition(m) : to;
		});
		this.watch(b, t + 1.0, a);
		if (o.slow) this.slow(t - 0.1, o.slow, 0.2);
		return to;
	}

	// b бежит к выбитому оружию (с t0), к tp присел и поднял; a идёт следом
	pickUp(b: Puppet, a: Puppet, t0: number, tp: number) {
		const to = b.a.drop?.to;
		if (!to) return this;
		const here = b.spot();
		const dir = to.clone().sub(here).setY(0);
		dir.normalize();
		const left = new THREE.Vector3(dir.z, 0, -dir.x);
		// правая кисть — на рукояти: тело левее клинка и не доходя до него,
		// корпус смотрит вдоль пути (на точку за клинком), глаза — на рукоять
		const stand = to.clone().addScaledVector(dir, -PICK_REACH[0]).addScaledVector(left, PICK_REACH[1]);
		const run = Math.max(1, Math.round((tp - 0.3 - t0) / 0.2));
		this.track(b, t0, stand.clone().addScaledVector(dir, 3)).watch(b, t0, to.clone().setY(0.9));
		b.key(t0, FISTS);
		for (let i = 1; i <= run; i++) {
			const k = i / run;
			placeLocal(b, here.clone().lerp(stand, k));
			b.key(t0 + (tp - 0.3 - t0) * k, i % 2 ? RUN_A : RUN_B, i === run ? 'out' : 'lin');
		}
		b.key(tp - 0.04, PICK, 'io');
		b.a.drop!.until = tp;
		this.sound(tp, 'random/pop', 0.6);
		this.sound(tp, pick('dig/snow', 4, this.k++), 0.5);
		b.key(tp + 0.4, b.guard, 'io');
		this.face(b, tp + 0.15, a);
		// a не торопясь идёт следом и встаёт в паре шагов
		const ah = a.spot();
		const ad = stand.clone().sub(ah).setY(0);
		const keep = Math.max(0, ad.length() - 2.5);
		ad.normalize();
		const steps = 3;
		for (let i = 1; i <= steps; i++) {
			placeLocal(a, ah.clone().addScaledVector(ad, (keep * i) / steps));
			a.key(t0 + 0.2 + ((tp - t0) * i) / steps, i % 2 ? {...a.guard, lRf: a.guard.lRf + 0.3, lLf: a.guard.lLf - 0.25} : a.guard, 'io');
		}
		return this;
	}

	// ------------------------------------------------------------------ булава с крыши
	// p стоит на крыше в точке roof (мировая, с высотой) и в t0 прыгает вниз —
	// туда, где кукла стоит по своим ключам (обычно её pos). Без сальто: присел,
	// оттолкнулся, в верхней точке занёс булаву, падает и бьёт в землю. Ударная
	// волна — вихри и снег; кого раскидать, решает вызывающий (blast).
	roofSlam(p: Puppet, t0: number, roof: THREE.Vector3, o: {up?: number; g?: number; slow?: number} = {}) {
		const land = p.spot();
		const lf = roof.clone().sub(p.a.pos).setY(0).applyAxisAngle(Y, -p.a.facing);
		const ll = land.clone().sub(p.a.pos).setY(0).applyAxisAngle(Y, -p.a.facing);
		const y0 = roof.y;
		const g = o.g ?? 24;
		const up = o.up ?? 1.6;
		const v = Math.sqrt(2 * g * up);
		const T = v / g + Math.sqrt((2 * (y0 + up)) / g);
		const onRoof = (f: FPose) => ({...f, x: lf.x + f.x, y: y0, z: lf.z + f.z});
		p.a.keys = [{t: 0, p: onRoof(GUARD_HEAVY)}];
		p.x = 0;
		p.z = 0;
		p.a.keys.push({t: t0 - 0.4, p: onRoof(GUARD_HEAVY)});
		p.a.keys.push({t: t0, p: onRoof(CROUCH), e: 'io'});
		// поза в полёте: струна — группировка — булава над головой — удар
		const ta = v / g;
		const pk: Key[] = [
			{t: 0, p: CROUCH},
			{t: 0.1, p: LAUNCH, e: 'out'},
			{t: 0.26, p: TUCK},
			{t: ta + 0.05, p: TUCK},
			{t: ta + 0.25, p: MACE_UP},
			{t: T - 0.1, p: MACE_UP},
			{t: T, p: MACE_SLAM, e: 'in'},
		];
		for (let s = 1 / 30; s < T + 1e-6; s += 1 / 30) {
			const k = Math.min(1, s / T);
			const base = sample(pk, Math.min(s, T));
			const y = Math.max(0, y0 + v * s - 0.5 * g * s * s);
			// корпус чуть вперёд, к цели; у земли выпрямляется для удара
			const pitch = base.pitch + 0.35 * Math.sin(Math.PI * k);
			p.a.keys.push({t: t0 + s, p: {...base, x: lf.x + (ll.x - lf.x) * k, y, z: lf.z + (ll.z - lf.z) * k, pitch}, e: 'lin'});
		}
		const tS = t0 + T;
		p.x = ll.x;
		p.z = ll.z;
		p.a.keys.push({t: tS + 0.01, p: at(MACE_SLAM, {x: ll.x, z: ll.z})});
		p.a.keys.push({t: tS + 0.35, p: at(MACE_SLAM, {x: ll.x, z: ll.z + 0.04}), e: 'out'});
		p.a.keys.push({t: tS + 1.1, p: at(GUARD_HEAVY, {x: ll.x, z: ll.z}), e: 'io'});
		// ударная волна: большой вихрь, кольцо малых, снег во все стороны
		const seed = Math.round(tS * 1000);
		this.gusts.push({t: tS, pos: land.clone().setY(0.4), size: 4.2, seed});
		for (let i = 0; i < 8; i++) {
			const ang = (i / 8) * Math.PI * 2 + 0.3;
			this.gusts.push({t: tS + 0.03 + 0.02 * i, pos: land.clone().add(v3(Math.cos(ang) * 1.6, 0.3 + 0.15 * (i % 3), Math.sin(ang) * 1.6)), size: 1.1, small: true, seed: seed + i + 1});
		}
		this.burst(() => [{t: tS, pos: land.clone().setY(0.05), dir: v3(0, 1, 0), kind: 'smash', power: 1.8, seed: 7000 + this.k++}]);
		this.sound(t0, pick('step/snow', 4, this.k++), 0.6);
		this.sound(t0 + ta, 'item/mace/smash_air3', 0.8);
		this.sound(tS, 'item/mace/smash_ground_heavy', 1);
		this.sound(tS, 'entity/wind_charge/wind_burst3', 0.9);
		this.sound(tS, 'entity/player/attack/crit2', 0.8);
		this.sound(tS + 0.05, pick('dig/snow', 4, this.k++), 0.9);
		if (o.slow) this.slow(tS - 0.1, o.slow, 0.2);
		return {tSmash: tS, land};
	}

	// ударная волна из from отбрасывает p: заранее повернулся к удару (смотрит
	// вверх на летящего), отлетает назад; die — не встаёт
	blast(p: Puppet, t: number, from: THREE.Vector3, o: {dist?: number; die?: boolean; up?: number; look?: Puppet} = {}) {
		const here = p.spot();
		const away = here.clone().sub(from).setY(0);
		if (away.lengthSq() < 1e-4) away.set(1, 0, 0);
		away.normalize();
		let d = o.dist ?? 2.6;
		// не в ёлку и не в стену: полёт и лежащее тело (ещё ~1.6 м за точкой падения) — по свободному месту
		const sol = this.solid;
		if (sol) {
			const ok = (dir: THREE.Vector3, dd: number) => {
				for (let s = 0.3; s <= dd + 1.6; s += 0.25) if (!sol.free(here.x + dir.x * s, here.z + dir.z * s, 0.3)) return false;
				return true;
			};
			found: for (const k of [1, 0.75, 0.5])
				for (const da of [0, 0.35, -0.35, 0.7, -0.7, 1.05, -1.05]) {
					const dir = away.clone().applyAxisAngle(Y, da);
					if (ok(dir, d * k)) {
						away.copy(dir);
						d *= k;
						break found;
					}
				}
		}
		this.track(p, t - 0.5, from);
		if (o.look) this.watch(p, t - 0.75, o.look);
		p.hold(t);
		p.hit(t);
		placeLocal(p, here.clone().addScaledVector(away, d * 0.55));
		p.key(t + 0.22, {...HURT, air: 1, y: o.up ?? 0.75, pitch: -0.55, lean: -0.5}, 'out');
		placeLocal(p, here.clone().addScaledVector(away, d));
		p.key(t + 0.6, FALL_BACK, 'in');
		this.shove(p, t, Math.atan2(away.x, away.z), 1.2);
		this.bleed(p, t, 0.3);
		this.sound(t + 0.6, 'damage/fallbig', 0.6);
		this.sound(t + 0.6, pick('dig/snow', 4, this.k++), 0.7);
		if (o.die) {
			p.a.deadAt = t;
			if (!disarmed(p.a, t)) p.a.drop = {t: t + 0.1};
		} else {
			// очухался: на колено, встал
			p.key(t + 1.4, FALL_BACK);
			p.key(t + 2.0, KNEEL, 'io');
			p.key(t + 2.6, p.guard, 'io');
		}
		return this;
	}

	// ------------------------------------------------------------------ схватка
	// Живая схватка a против b с t0 до t1: удары, блоки, уклоны, отскоки, шаги по
	// кругу; бойцы всё время смотрят друг на друга (глазами и корпусом), на соседей
	// не оглядываются; в конце (если задано) — добивание как в finish.
	brawl(a: Puppet, b: Puppet, t0: number, t1: number, seed: number, end?: {loser: 'a' | 'b'; how: Finish; slow?: number}, o: {quiet?: boolean; around?: Puppet[]; keep?: THREE.Vector3[]} = {}) {
		const run = () => {
			let t = t0 + 0.3 + (seed % 7) * 0.08;
			let i = seed;
			// препятствия: пара не уползает в ёлки и стены, а при упоре возвращается к месту начала схватки
			const sol = this.solid;
			// где стоит к началу схватки (прибежавшие — в конце своего пути) с учётом шагов
			const spotAt = (p: Puppet) => {
				const pl = placeAt(p.a, t0);
				return new THREE.Vector3(p.x, 0, p.z).applyAxisAngle(Y, pl.facing).add(pl.pos).setY(0);
			};
			const mid = () => spotAt(a).lerp(spotAt(b), 0.5);
			const home = mid();
			// соседи (строй, чужие схватки, ждущие): в них не наступают
			const near = this.puppets.filter((p) => p !== a && p !== b && !(p.a.deadAt !== undefined && p.a.deadAt < t0) && spotAt(p).distanceTo(home) < 4.5);
			// сосед в момент tt: уже поставленные — где они тогда будут (со своими шагами), остальные — на месте
			const there = (p: Puppet, tt: number) => {
				const last = p.a.keys[p.a.keys.length - 1].t;
				return last > t0 + 0.5 ? rootAt(p.a, Math.min(tt, last)) : spotAt(p);
			};
			const clear = () => {
				const others = [...near.filter((p) => !(p.a.deadAt !== undefined && p.a.deadAt < t)).map((p) => there(p, t + 0.4)), ...(o.keep ?? [])];
				return [spotAt(a), spotAt(b)].every((q) => (!sol || sol.free(q.x, q.z, 0.55)) && others.every((n) => Math.hypot(n.x - q.x, n.z - q.z) > 0.8));
			};
			const shift = (d: THREE.Vector3) => {
				for (const p of [a, b]) {
					const l = d.clone().applyAxisAngle(Y, -placeAt(p.a, t0).facing);
					p.step(l.z, l.x);
				}
			};
			const r = (k: number) => ((Math.sin((i + 1) * 91.17 + k * 13.3) + 1) / 2) % 1;
			while (t < t1 - 0.9) {
				const x = r(1);
				const [p, q] = r(2) < 0.5 ? [a, b] : [b, a];
				if (x < 0.32) this.clash(p, q, t, {style: r(3) < 0.4 ? 'o' : r(3) < 0.75 ? 'h' : 'thrust', power: 0.7});
				else if (x < 0.46 && q.a.def.left === 'shield') this.block(p, q, t);
				else if (x < 0.6) this.dodge(p, q, t, DODGE, {style: r(4) < 0.5 ? 'h' : 'thrust'});
				else if (x < 0.82) this.hit(p, q, t, {style: r(5) < 0.5 ? 'h' : 'o', knock: 0.2 + 0.2 * r(6), crit: r(7) < 0.2});
				else {
					// оба смещаются вбок (в одну сторону), не сводя глаз
					const s = r(8) < 0.5 ? 0.45 : -0.45;
					// в свободную сторону; если тесно с обеих — стоят на месте
					const side = [s, -s, 0].find((v) => {
						a.step(0, v);
						b.step(0, -v);
						const ok = v === 0 || clear();
						a.step(0, -v);
						b.step(0, v);
						return ok;
					})!;
					a.step(0, side);
					b.step(0, -side);
					a.key(t + 0.35, a.guard, 'io');
					b.key(t + 0.35, b.guard, 'io');
				}
				t += 0.8 + 0.45 * r(12);
				i++;
				// разошлись или сблизились после ударов — подтягиваются обратно
				const gap = -(a.z + b.z);
				if (Math.abs(gap) > 0.2) {
					a.step(gap / 2);
					b.step(gap / 2);
				}
				if (!clear()) shift(home.clone().sub(mid()).multiplyScalar(0.7));
			}
			if (end) {
				const [w, l] = end.loser === 'a' ? [b, a] : [a, b];
				const te = Math.max(t, t1 - 0.6);
				if (end.how === 'behead') this.behead(w, l, te, {slow: end.slow});
				else if (end.how === 'armR' || end.how === 'armL') this.cutArm(w, l, te, end.how === 'armR' ? 'R' : 'L', {slow: end.slow, die: 'clutch', dieAt: te + 1.3});
				else this.kill(w, l, te, {fall: end.how, slow: end.slow, crit: true});
			}
		};
		if (o.quiet) this.quiet(run);
		else run();
	}
}
