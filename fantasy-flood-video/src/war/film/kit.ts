import * as THREE from 'three';
import {
	CHOP,
	FALL_BACK,
	FALL_FWD,
	FALL_SIDE,
	GUARD,
	GUARD_HEAVY,
	GUARD_SHIELD,
	HURT,
	KNEEL,
	PIERCED,
	RECOIL,
	RUN_A,
	RUN_B,
	SHIELD_BLOCK,
	SLASH_H,
	THRUST,
	THRUST_WIND,
	WIND_H,
	WIND_O,
	at,
	type Ease,
	type Key,
} from '../anim';
import type {Shake} from '../camera';
import {makeClock, type Clock, type Slow} from '../clock';
import type {Charge, Gust} from '../moves';
import {mixP, type FPose} from '../rig';
import {ALL_FIGHTERS, WEAPONS, type FighterDef} from '../roster';
import type {SfxEvent} from '../Sfx';
import type {Burst} from '../Sparks';
import {chestAt, clashBurst, hitBurst, shieldFace, type Actor, type PathKey} from '../stage';

// Инструменты постановки: актёр с ключами позы и сцена, в которой удары
// двух актёров сразу дают ключи обоим, искры, звуки, слоу-мо и встряску.
// Время здесь — время сцены (в слоу-мо оно идёт медленнее времени фильма).

export const who = (id: string): FighterDef => {
	const d = ALL_FIGHTERS.find((f) => f.id === id);
	if (!d) throw new Error(`нет бойца ${id}`);
	return d;
};

// стойка по оружию
export const guardOf = (d: FighterDef): FPose => (d.left === 'shield' ? GUARD_SHIELD : d.right && WEAPONS[d.right].kind === 'heavy' ? GUARD_HEAVY : GUARD);

// угол, чтобы из from смотреть на to (facing 0 — на +z)
export const faceTo = (from: THREE.Vector3, to: THREE.Vector3) => Math.atan2(to.x - from.x, to.z - from.z);
export const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export class Puppet {
	a: Actor;
	z = 0; // сдвиг вперёд от исходной точки (шаги, отбросы)
	x = 0;
	guard: FPose;
	constructor(def: FighterDef, pos: THREE.Vector3, facing: number, pose?: FPose) {
		this.guard = guardOf(def);
		this.a = {def, pos, facing, keys: [{t: 0, p: pose ?? this.guard}], hits: []};
	}
	get last() {
		return this.a.keys[this.a.keys.length - 1];
	}
	// ключ позы со сдвигом корня; время не может идти назад
	key(t: number, p: FPose, e?: Ease) {
		const tt = Math.max(t, this.last.t + 0.02);
		this.a.keys.push({t: tt, p: at(p, {x: this.x + p.x, z: this.z + p.z}), e});
		return this;
	}
	// держать текущую позу до t
	hold(t: number) {
		if (t > this.last.t) this.a.keys.push({t, p: this.last.p});
		return this;
	}
	step(dz: number, dx = 0) {
		this.z += dz;
		this.x += dx;
		return this;
	}
	hit(t: number) {
		this.a.hits!.push(t);
		return this;
	}
	// где сейчас стоит (с учётом сдвигов), мировые координаты
	spot(dz = 0) {
		return new THREE.Vector3(this.x, 0, this.z + dz).applyAxisAngle(new THREE.Vector3(0, 1, 0), this.a.facing).add(this.a.pos);
	}
}

// Бег по пути: позы шагов сменяются каждые period секунд
export const runKeys = (p: Puppet, t0: number, t1: number, period = 0.19, armsPose?: FPose) => {
	let i = 0;
	for (let t = t0; t < t1; t += period, i++) {
		const leg = i % 2 ? RUN_B : RUN_A;
		p.key(t, armsPose ? {...leg, aRf: armsPose.aRf, aRo: armsPose.aRo, eR: armsPose.eR, wpR: armsPose.wpR} : leg, 'lin');
	}
};

const pick = (base: string, n: number, i: number) => `${base}${(i % n) + 1}`;

export type Style = 'h' | 'o' | 'thrust';
const WIND: Record<Style, FPose> = {h: WIND_H, o: WIND_O, thrust: THRUST_WIND};
const STRIKE: Record<Style, FPose> = {h: SLASH_H, o: CHOP, thrust: THRUST};
const WIND_T: Record<Style, number> = {h: 0.3, o: 0.34, thrust: 0.26};
export const CLASH_F = 0.68;

export type Fall = 'fwd' | 'back' | 'side';

export class Stage {
	puppets: Puppet[] = [];
	extra: Actor[] = [];
	bursts: Burst[] = [];
	sfx: SfxEvent[] = [];
	gusts: Gust[] = [];
	charges: Charge[] = [];
	slows: [number, number, number][] = [];
	shakes: [number, number, number][] = [];
	private later: (() => void)[] = [];
	private n = 0;
	private muted = false;
	// фоновые бои: без звука и без тряски камеры
	quiet(fn: () => void) {
		this.muted = true;
		fn();
		this.muted = false;
	}

	add(def: FighterDef | string, pos: THREE.Vector3, facing: number, pose?: FPose) {
		const p = new Puppet(typeof def === 'string' ? who(def) : def, pos, facing, pose);
		this.puppets.push(p);
		return p;
	}
	// пара лицом друг к другу на расстоянии d, центр в c, линия боя под углом ang
	pair(a: string, b: string, c: THREE.Vector3, ang: number, d = 2.6) {
		const dir = new THREE.Vector3(Math.sin(ang), 0, Math.cos(ang));
		const pa = c.clone().addScaledVector(dir, -d / 2);
		const pb = c.clone().addScaledVector(dir, d / 2);
		return [this.add(a, pa, ang), this.add(b, pb, ang + Math.PI)] as const;
	}
	sound(t: number, s: string, v = 1, pitch?: number) {
		if (this.muted) return;
		this.sfx.push({t, s, v, pitch});
	}
	slow(t: number, len: number, speed = 0.2) {
		this.slows.push([t, len, speed]);
	}
	shake(t: number, power: number, len = 0.4) {
		if (this.muted) return;
		this.shakes.push([t, power, len]);
	}
	burst(fn: () => Burst | Burst[]) {
		this.later.push(() => {
			const b = fn();
			this.bursts.push(...(Array.isArray(b) ? b : [b]));
		});
	}
	private swingSound(t: number, heavy: boolean) {
		this.sound(t - 0.06, heavy ? pick('item/mace/smash_air', 3, this.n++) : pick('entity/player/attack/sweep', 7, this.n++), 0.55);
	}

	// Обмен ударами: a бьёт, b парирует своим оружием — клинки сталкиваются
	clash(a: Puppet, b: Puppet, t: number, o: {style?: Style; power?: number; slow?: number; big?: boolean} = {}) {
		const st = o.style ?? 'h';
		const w = WIND_T[st];
		const mid = mixP(WIND[st], STRIKE[st], CLASH_F);
		for (const p of [a, b]) {
			p.key(t - w - 0.08, p.guard);
			p.key(t - w + 0.04, WIND[st]);
			p.key(t, mid, 'in');
			p.key(t + 0.28, at(RECOIL, {z: -0.15}), 'out');
			p.key(t + 0.62, p.guard);
		}
		this.clashFx(a, b, t, o.power ?? 1, o.big);
		if (o.slow) this.slow(t - 0.12, o.slow, 0.2);
	}
	// только искры, звон и тряска (позы задаёт сам вызывающий)
	clashFx(a: Puppet, b: Puppet, t: number, power = 1, big?: boolean) {
		this.burst(() => clashBurst(a.a, b.a, t, power));
		this.swingSound(t, false);
		this.sound(t, pick('entity/player/attack/strong', 6, this.n++), 0.9);
		this.sound(t, pick('block/chain/break', 4, this.n++), 0.7, 0.8);
		if (big) this.sound(t, 'random/anvil_land', 0.35, 1.4);
		this.shake(t, power * 0.7);
	}

	// Удар в щит: b прикрывается щитом (левая рука)
	block(a: Puppet, b: Puppet, t: number, o: {style?: Style; slow?: number} = {}) {
		const st = o.style ?? 'o';
		const w = WIND_T[st];
		a.key(t - w - 0.06, a.guard);
		a.key(t - w + 0.04, WIND[st]);
		a.key(t, STRIKE[st], 'in');
		a.key(t + 0.3, at(RECOIL, {z: -0.2}), 'out');
		a.key(t + 0.62, a.guard);
		b.key(t - 0.3, b.guard);
		b.key(t - 0.08, SHIELD_BLOCK);
		b.key(t + 0.14, at(SHIELD_BLOCK, {z: -0.16}), 'out');
		b.key(t + 0.55, b.guard);
		this.burst(() => ({
			t,
			pos: shieldFace(b.a, t),
			dir: chestAt(a.a, t)
				.sub(chestAt(b.a, t))
				.setY(0)
				.normalize()
				.add(v3(0, 0.6, 0))
				.normalize(),
			kind: 'shield',
			power: 1,
			seed: 900 + this.n++,
		}));
		this.swingSound(t, false);
		this.sound(t, pick('item/shield/block', 5, this.n++), 1);
		this.shake(t, 0.5);
		if (o.slow) this.slow(t - 0.12, o.slow, 0.2);
	}

	// Попадание: b не успел — отброс, красная вспышка
	hit(a: Puppet, b: Puppet, t: number, o: {style?: Style; crit?: boolean; knock?: number; slow?: number; heavy?: boolean} = {}) {
		const st = o.style ?? 'h';
		const w = WIND_T[st];
		const knock = o.knock ?? 0.45;
		a.key(t - w - 0.06, a.guard);
		a.key(t - w + 0.04, WIND[st]);
		a.step(0.25);
		a.key(t, mixP(WIND[st], STRIKE[st], 0.66), 'in');
		a.key(t + 0.22, STRIKE[st], 'out');
		a.key(t + 0.65, a.guard);
		b.key(t, b.guard);
		b.step(-knock);
		b.key(t + 0.24, HURT, 'out');
		b.key(t + 0.75, b.guard);
		b.hit(t);
		this.burst(() => hitBurst(a.a, b.a, t, 'armor', 0.75, undefined, o.crit ? 1.4 : 1));
		this.swingSound(t, Boolean(o.heavy));
		this.sound(t, pick(o.crit ? 'entity/player/attack/crit' : 'entity/player/attack/strong', o.crit ? 3 : 6, this.n++), 1);
		this.sound(t, pick('damage/hit', 3, this.n++), 0.8);
		this.shake(t, o.crit ? 1 : 0.6);
		if (o.slow) this.slow(t - 0.12, o.slow, 0.18);
	}

	// Уклон: a промахивается, b откидывается назад
	dodge(a: Puppet, b: Puppet, t: number, dodgePose: FPose, o: {style?: Style; slow?: number} = {}) {
		const st = o.style ?? 'h';
		const w = WIND_T[st];
		a.key(t - w - 0.06, a.guard);
		a.key(t - w + 0.04, WIND[st]);
		a.key(t + 0.1, STRIKE[st], 'in');
		a.key(t + 0.55, a.guard);
		b.key(t - 0.2, b.guard);
		b.key(t + 0.05, dodgePose, 'out');
		b.key(t + 0.5, b.guard);
		this.swingSound(t, false);
		if (o.slow) this.slow(t - 0.15, o.slow, 0.2);
	}

	// Смерть: удар, замер, колени, снег. Оружие выпадает (stick — втыкается)
	kill(a: Puppet, b: Puppet, t: number, o: {style?: Style; fall?: Fall; stick?: boolean; slow?: number; crit?: boolean} = {}) {
		const st = o.style ?? 'h';
		const w = WIND_T[st];
		a.key(t - w - 0.06, a.guard);
		a.key(t - w + 0.04, WIND[st]);
		a.step(0.25);
		a.key(t, mixP(WIND[st], STRIKE[st], 0.66), 'in');
		a.key(t + 0.25, STRIKE[st], 'out');
		a.key(t + 0.9, a.guard);
		this.die(b, t, o.fall ?? 'fwd', o.stick);
		this.burst(() => hitBurst(a.a, b.a, t, 'armor', 0.75, undefined, 1.3));
		this.swingSound(t, false);
		this.sound(t, pick(o.crit ? 'entity/player/attack/crit' : 'entity/player/attack/strong', 3, this.n++), 1);
		this.shake(t, 0.9);
		if (o.slow) this.slow(t - 0.12, o.slow, 0.18);
	}

	// только падение (удар уже нанесён кем-то/чем-то)
	die(b: Puppet, t: number, fall: Fall = 'fwd', stick?: boolean) {
		b.key(t, b.last.p);
		b.hit(t);
		b.key(t + 0.2, at(PIERCED, {z: -0.3}), 'out');
		if (fall === 'back') {
			b.key(t + 0.75, FALL_BACK, 'in');
		} else {
			b.key(t + 0.85, at(KNEEL, {z: -0.3}));
			b.hold(t + 1.25);
			b.key(t + 1.8, fall === 'side' ? FALL_SIDE : at(FALL_FWD, {z: 0.05}), 'in');
		}
		b.a.drop = {t: t + 0.2, stick};
		b.a.deadAt = t;
		this.sound(t, pick('damage/hit', 3, this.n++), 0.9);
		this.sound(t + 0.85, pick('step/snow', 4, this.n++), 0.7);
		this.sound(t + (fall === 'back' ? 0.75 : 1.8), 'damage/fallbig', 0.5);
		this.sound(t + (fall === 'back' ? 0.75 : 1.8), pick('dig/snow', 4, this.n++), 0.8);
	}

	// Тело уже лежит (погиб раньше) — для массовки
	corpse(def: FighterDef | string, pos: THREE.Vector3, facing: number, fall: Fall = 'fwd') {
		const p = this.add(def, pos, facing, fall === 'back' ? FALL_BACK : fall === 'side' ? FALL_SIDE : FALL_FWD);
		p.a.drop = {t: -10};
		p.a.deadAt = -10;
		return p;
	}

	// Сборка: часы со слоу-мо (окна по очереди, как в тесте), итоговые данные
	build(len: number) {
		for (const f of this.later) f();
		this.later = [];
		const slows: Slow[] = [];
		const sorted = [...this.slows].sort((a, b) => a[0] - b[0]);
		for (const [st, l, speed] of sorted) slows.push({at: makeClock(slows, len + 4).F(st), len: l, speed, ramp: 0.14});
		const clock: Clock = makeClock(slows, len + 4);
		const shakes: Shake[] = this.shakes.map(([t, power, l]) => ({t: clock.F(t), power, len: l}));
		const actors: Actor[] = [...this.puppets.map((p) => p.a), ...this.extra];
		for (const a of actors) a.keys.sort((x: Key, y: Key) => x.t - y.t);
		return {clock, actors, bursts: this.bursts, gusts: this.gusts, charges: this.charges, sfxScene: this.sfx, shakes};
	}
}

// путь бега для актёра: точки с временем, лицом по ходу
export const pathOf = (pts: [number, THREE.Vector3][], facing?: number): PathKey[] =>
	pts.map(([t, p], i) => {
		const nx = pts[Math.min(i + 1, pts.length - 1)][1];
		const pv = pts[Math.max(i - 1, 0)][1];
		const d = nx.clone().sub(pv);
		return {t, p, f: facing ?? Math.atan2(d.x, d.z), e: 'lin'};
	});
