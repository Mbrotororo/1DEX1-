import {K, P, POSE_KEYS, mixP, wrap, type FPose} from './rig';

// Ключевые кадры поз. Между ключами — смешивание с переходом:
//  io  — плавно разогнаться и плавно остановиться (обычные движения)
//  in  — разгон к ключу (удар: клинок быстрее всего в момент попадания)
//  out — резкий старт и мягкая остановка (отдача, отскок, проводка удара)
//  lin — равномерно
export type Ease = 'io' | 'in' | 'out' | 'lin';
export type Key = {t: number; p: FPose; e?: Ease};

export const ease = (e: Ease, k: number) => {
	if (k <= 0) return 0;
	if (k >= 1) return 1;
	if (e === 'in') return k * k * k;
	if (e === 'out') return 1 - Math.pow(1 - k, 3);
	if (e === 'lin') return k;
	return k * k * (3 - 2 * k);
};

export const sample = (keys: Key[], t: number): FPose => {
	if (t <= keys[0].t) return keys[0].p;
	for (let i = 1; i < keys.length; i++) {
		const b = keys[i];
		if (t <= b.t) {
			const a = keys[i - 1];
			return mixP(a.p, b.p, ease(b.e ?? 'io', (t - a.t) / (b.t - a.t)));
		}
	}
	return keys[keys.length - 1].p;
};

// Плавная выборка (живые герои): на участках 'io' поза идёт по кубическому
// сплайну через соседние ключи, без перелёта (касательные Фрича–Батленда), —
// движение не замирает на каждом ключе, а перетекает в следующее. Удары и
// рывки ('in', 'out', 'lin') — как раньше; на задержках (hold) поза стоит.
const slope = (y0: number, y1: number, y2: number, h0: number, h1: number) => {
	const s0 = (y1 - y0) / h0;
	const s1 = (y2 - y1) / h1;
	if (s0 * s1 <= 0) return 0;
	return (3 * (h0 + h1)) / ((2 * h1 + h0) / s0 + (h1 + 2 * h0) / s1);
};

export const sampleSmooth = (keys: Key[], t: number): FPose => {
	if (t <= keys[0].t) return keys[0].p;
	for (let i = 1; i < keys.length; i++) {
		const b = keys[i];
		if (t <= b.t) {
			const a = keys[i - 1];
			const e = b.e ?? 'io';
			const h = b.t - a.t;
			if (e !== 'io' || h < 1e-3) return mixP(a.p, b.p, ease(e, (t - a.t) / Math.max(1e-6, h)));
			const u = (t - a.t) / h;
			const pre = i >= 2 && (a.e ?? 'io') === 'io' && a.t - keys[i - 2].t > 1e-3 ? keys[i - 2] : undefined;
			const nxt = i + 1 < keys.length && (keys[i + 1].e ?? 'io') === 'io' && keys[i + 1].t - b.t > 1e-3 ? keys[i + 1] : undefined;
			const u2 = u * u;
			const u3 = u2 * u;
			const h00 = 2 * u3 - 3 * u2 + 1;
			const h10 = u3 - 2 * u2 + u;
			const h01 = -2 * u3 + 3 * u2;
			const h11 = u3 - u2;
			const o = {} as FPose;
			for (const key of POSE_KEYS) {
				const y1 = a.p[key];
				const y2 = key === 'yaw' ? y1 + wrap(b.p.yaw - y1) : b.p[key];
				const m1 = pre ? slope(pre.p[key], y1, y2, a.t - pre.t, h) : 0;
				const m2 = nxt ? slope(y1, y2, nxt.p[key], h, nxt.t - b.t) : 0;
				o[key] = h00 * y1 + h10 * h * m1 + h01 * y2 + h11 * h * m2;
			}
			return o;
		}
	}
	return keys[keys.length - 1].p;
};

// Сдвиг позы корнем (шаг, отлёт) — поверх любой позы
export const at = (p: FPose, d: Partial<Pick<FPose, 'x' | 'y' | 'z' | 'yaw'>>): FPose => ({...p, ...d});

// ------------------------------------------------------------------ позы
// Угол клинка от вертикали (вид сбоку) = wp - aRf - eR: 0 — вверх, PI/2 —
// вперёд, PI — вниз, отрицательный — за спину. wp = PI — клинок продолжает
// предплечье. Колени: голень назад на kR/kL, корпус сам опускается до земли.

// Полуприсед: передняя нога впереди, задняя отставлена, колени согнуты
const STANCE = {lRf: 0.45, kR: 0.55, lRo: 0.06, lLf: -0.25, kL: 0.5, lLo: 0.1};

// Боевая стойка с одноручным оружием: клинок стоит перед грудью
export const GUARD = P({...STANCE, lean: 0.15, twist: 0.18, hy: -0.16, hp: 0.04, aRf: 0.55, aRo: 0.12, eR: 0.75, wpR: 1.55, aLf: 0.35, aLo: 0.28, eL: 0.9, wpL: 1.4});

// Стойка с тяжёлым оружием: булава/молот поднят у плеча
export const GUARD_HEAVY = P({...STANCE, lean: 0.16, twist: 0.12, hy: -0.12, aRf: 0.35, aRo: 0.2, eR: 1.0, wpR: 1.45, aLf: 0.5, aLo: -0.12, eL: 1.1, wpL: 1.4});

// Стойка со щитом: щит перед корпусом лицом к врагу, оружие наготове
export const GUARD_SHIELD = P({
	lRf: -0.25,
	kR: 0.5,
	lRo: 0.08,
	lLf: 0.45,
	kL: 0.55,
	lLo: 0.06,
	lean: 0.14,
	twist: -0.12,
	hy: 0.1,
	aRf: 0.4,
	aRo: 0.16,
	eR: 0.8,
	wpR: 1.5,
	aLf: 0.5,
	aLo: -0.15,
	eL: 0.95,
	wpL: 1.45,
});

// Блок щитом: присел, щит выставлен вперёд
export const SHIELD_BLOCK = P({
	lRf: -0.35,
	kR: 0.75,
	lRo: 0.1,
	lLf: 0.55,
	kL: 0.8,
	lLo: 0.08,
	lean: 0.26,
	twist: -0.22,
	hy: 0.2,
	hp: 0.12,
	aRf: 0.3,
	aRo: 0.25,
	eR: 0.8,
	wpR: 1.4,
	aLf: 0.95,
	aLo: -0.42,
	eL: 0.6,
	wpL: 1.55,
});

// Горизонтальный удар справа налево: замах и проводка (клинок продолжает руку)
export const WIND_H = P({
	lRf: 0.3,
	kR: 0.45,
	lRo: 0.1,
	lLf: -0.4,
	kL: 0.4,
	lLo: 0.1,
	lean: 0.06,
	twist: -0.6,
	hy: 0.5,
	aRf: 1.3,
	aRo: 1.25,
	eR: 0.2,
	wpR: 2.95,
	aLf: 0.9,
	aLo: -0.35,
	eL: 0.5,
	wpL: 1.4,
});
export const SLASH_H = P({
	lRf: 0.65,
	kR: 0.8,
	lRo: 0.06,
	lLf: -0.38,
	kL: 0.35,
	lLo: 0.1,
	lean: 0.24,
	twist: 0.62,
	hy: -0.5,
	aRf: 1.45,
	aRo: -0.8,
	eR: 0.2,
	wpR: 2.95,
	aLf: 0.35,
	aLo: 0.75,
	eL: 0.4,
	wpL: 1.4,
});

// Удар сверху: замах за голову и рубящий удар вперёд
export const WIND_O = P({
	lRf: 0.35,
	kR: 0.4,
	lRo: 0.06,
	lLf: -0.34,
	kL: 0.35,
	lLo: 0.08,
	lean: -0.12,
	twist: 0.22,
	hy: -0.2,
	hp: -0.12,
	aRf: 2.75,
	aRo: 0.1,
	eR: 0.5,
	wpR: 1.35,
	aLf: 0.9,
	aLo: 0.3,
	eL: 0.6,
	wpL: 1.4,
});
export const CHOP = P({
	lRf: 0.7,
	kR: 0.8,
	lRo: 0.06,
	lLf: -0.45,
	kL: 0.35,
	lLo: 0.08,
	lean: 0.3,
	twist: 0.32,
	hy: -0.28,
	hp: 0.15,
	aRf: 1.2,
	aRo: -0.06,
	eR: 0.1,
	wpR: 2.7,
	aLf: 0.3,
	aLo: 0.55,
	eL: 0.5,
	wpL: 1.4,
});

// Булава: прыжок с замахом из-за спины и удар сверху вниз
export const MACE_UP = P({
	lRf: 0.5,
	kR: 0.9,
	lRo: 0.12,
	lLf: 0.2,
	kL: 1.1,
	lLo: 0.12,
	air: 1,
	lean: -0.22,
	twist: 0.15,
	hp: -0.25,
	aRf: 2.9,
	aRo: 0.12,
	eR: 0.6,
	wpR: 1.3,
	aLf: 2.5,
	aLo: -0.15,
	eL: 0.3,
	wpL: 1.4,
});
export const MACE_SLAM = P({
	lRf: 0.6,
	kR: 0.65,
	lRo: 0.08,
	lLf: -0.4,
	kL: 0.4,
	lLo: 0.08,
	lean: 0.25,
	twist: 0.25,
	hp: 0.25,
	hy: -0.2,
	aRf: 1.3,
	aRo: -0.05,
	eR: 0.05,
	wpR: 2.7,
	aLf: 0.7,
	aLo: 0.4,
	eL: 0.4,
	wpL: 1.4,
});

// Удар булавой как в игре: заряд ветра под ноги — вихрь подбрасывает вверх —
// сальто — падение с булавой над головой — удар (moves.ts, maceJump).
// Замах левой рукой (заряд ветра у плеча), булава в правой отведена
export const THROW_UP = P({lRf: 0.3, kR: 0.5, lLf: -0.2, kL: 0.45, lean: 0.05, twist: -0.25, hp: 0.15, aRf: 0.35, aRo: 0.25, eR: 1.1, wpR: 1.45, aLf: 2.3, aLo: 0.1, eL: 1.7, wpL: 1.4});
// Бросок вниз, к своим ногам: взгляд в снег
export const THROW_DOWN = P({lRf: 0.45, kR: 0.8, lLf: -0.1, kL: 0.75, lean: 0.42, twist: 0.2, hp: 0.6, aRf: 0.25, aRo: 0.3, eR: 1.2, wpR: 1.45, aLf: 0.55, aLo: 0.05, eL: 0.05, wpL: 1.2});
// Присел за миг до взлёта: вихрь бьёт под ноги
export const CROUCH = P({lRf: 1.0, kR: 1.6, lRo: 0.1, lLf: 0.9, kL: 1.55, lLo: 0.1, lean: 0.5, hp: 0.2, aRf: -0.35, aRo: 0.2, eR: 0.6, wpR: 1.5, aLf: -0.5, aLo: 0.2, eL: 0.4, wpL: 1.4});
// Взлёт: вытянулся струной, руки вверх
export const LAUNCH = P({air: 1, lRf: -0.1, kR: 0.15, lLf: 0.12, kL: 0.25, lean: -0.12, hp: -0.35, aRf: 2.6, aRo: 0.15, eR: 0.3, wpR: 1.3, aLf: 2.4, aLo: -0.15, eL: 0.3, wpL: 1.4});
// Группировка в сальто: колени к груди, булава прижата
export const TUCK = P({air: 1, lRf: 1.7, kR: 2.2, lRo: 0.1, lLf: 1.6, kL: 2.2, lLo: 0.1, lean: 0.5, hp: 0.35, aRf: 0.9, aRo: 0.2, eR: 1.3, wpR: 1.6, aLf: 1.0, aLo: -0.1, eL: 1.5, wpL: 1.4});
// Смотрит вверх на прыгнувшего, клинок поднят навстречу
export const LOOK_UP = P({lRf: 0.4, kR: 0.6, lLf: -0.3, kL: 0.55, lean: -0.1, hp: -0.55, aRf: 1.6, aRo: 0.1, eR: 0.6, wpR: 1.1, aLf: 0.8, aLo: 0.3, eL: 1.2, wpL: 1.4});

// Вылет из разлома, как прыжок из самолёта в Free Fire.
// Пике головой вперёд: руки прижаты вдоль тела, ноги вместе (наклон тела — pitch задаёт полёт)
export const DIVE = P({
	air: 1,
	lRf: -0.06,
	kR: 0.12,
	lRo: 0.04,
	lLf: 0.04,
	kL: 0.2,
	lLo: 0.04,
	lean: -0.1,
	hp: -0.55,
	aRf: -0.3,
	aRo: 0.32,
	eR: 0.15,
	wpR: 1.6,
	aLf: -0.25,
	aLo: 0.3,
	eL: 0.2,
	wpL: 1.4,
});
// Парение «звездой»: на животе, руки и ноги в стороны, голени вверх, взгляд вперёд
export const SKYDIVE = P({
	air: 1,
	lRf: -0.25,
	kR: 0.95,
	lRo: 0.38,
	lLf: -0.2,
	kL: 0.85,
	lLo: 0.38,
	lean: -0.22,
	hp: -1.05,
	aRf: 0.25,
	aRo: 1.85,
	eR: 0.55,
	wpR: 1.5,
	aLf: 0.25,
	aLo: 1.85,
	eL: 0.6,
	wpL: 1.4,
});
// Под куполом: висит на стропах, руки вверх, ноги свободно, смотрит вниз на место посадки
export const CHUTE = P({air: 1, lRf: 0.22, kR: 0.35, lRo: 0.06, lLf: 0.08, kL: 0.5, lLo: 0.06, hp: 0.3, aRf: 2.55, aRo: 0.38, eR: 0.55, wpR: 1.5, aLf: 2.55, aLo: 0.38, eL: 0.55, wpL: 1.4});
// Приземление героя: колено в снег, ладонь об землю, голова вниз, оружие отведено назад
export const LAND = P({
	lRf: 1.25,
	kR: 1.95,
	lRo: 0.12,
	lLf: -0.45,
	kL: 1.85,
	lLo: 0.1,
	lean: 0.72,
	twist: 0.12,
	hp: 0.4,
	aRf: -0.45,
	aRo: 0.7,
	eR: 0.35,
	wpR: 1.5,
	aLf: 0.6,
	aLo: 0.2,
	eL: 0.05,
	wpL: 1.4,
});

// Попадание: отброс назад, руки разлетаются
export const HURT = P({
	lRf: 0.55,
	kR: 0.5,
	lRo: 0.12,
	lLf: -0.12,
	kL: 0.3,
	lLo: 0.16,
	lean: -0.42,
	twist: -0.2,
	hp: -0.4,
	hy: 0.2,
	aRf: 0.5,
	aRo: 0.65,
	eR: 0.6,
	wpR: 1.9,
	aLf: 0.55,
	aLo: 0.7,
	eL: 0.5,
	wpL: 1.6,
});

// Отдача после столкновения клинков
export const RECOIL = P({
	lRf: 0.25,
	kR: 0.45,
	lRo: 0.08,
	lLf: -0.5,
	kL: 0.4,
	lLo: 0.12,
	lean: -0.2,
	twist: -0.15,
	hp: -0.15,
	aRf: 1.0,
	aRo: 0.55,
	eR: 0.4,
	wpR: 1.9,
	aLf: 0.6,
	aLo: 0.45,
	eL: 0.6,
	wpL: 1.5,
});

// ------------------------------------------------------------------ смерть
// Не по-майнкрафтовски, а как в кино: боец замирает, роняет оружие, падает на
// колени и только потом валится в снег. Тело остаётся лежать.

// Пронзён: выгнулся, голова запрокинута, руки опустились
export const PIERCED = P({
	lRf: 0.15,
	kR: 0.3,
	lLf: -0.1,
	kL: 0.25,
	lRo: 0.08,
	lLo: 0.08,
	lean: -0.28,
	hp: -0.5,
	hy: 0.1,
	aRf: 0.3,
	aRo: 0.35,
	eR: 0.2,
	wpR: 1.2,
	aLf: 0.45,
	aLo: 0.32,
	eL: 0.35,
	wpL: 1.2,
});

// На коленях: бёдра вертикально, голени лежат на снегу, голова опущена
export const KNEEL = P({lRf: 0.05, kR: 1.55, lLf: 0.0, kL: 1.55, lRo: 0.1, lLo: 0.1, lean: 0.22, hp: 0.55, aRf: 0.05, aRo: 0.14, eR: 0.1, wpR: 1.1, aLf: 0.05, aLo: 0.14, eL: 0.1, wpL: 1.0});

// Лицом в снег: всё тело лежит, голова повёрнута набок
export const FALL_FWD = P({
	pitch: Math.PI / 2,
	air: 1,
	y: -12 * K,
	z: 0.35,
	lRf: 0,
	kR: 0.15,
	lLf: 0.05,
	kL: 0.1,
	lRo: 0.06,
	lLo: 0.1,
	hy: 1.1,
	hp: -0.2,
	aRf: 0.25,
	aRo: 0.5,
	eR: 0.3,
	aLf: 0.1,
	aLo: 0.25,
	eL: 0.2,
});

// На бок (вправо): медленное падение с колен
export const FALL_SIDE = P({
	bank: Math.PI / 2,
	air: 1,
	y: -10 * K,
	x: -0.15,
	lRf: 0.35,
	kR: 0.7,
	lLf: 0.15,
	kL: 0.4,
	lRo: 0,
	lLo: 0,
	hr: 0.25,
	hp: 0.15,
	aRf: 0.9,
	aRo: 0.1,
	eR: 0.7,
	aLf: 0.35,
	aLo: 0.2,
	eL: 0.5,
});

// На спину: отброшен ударом булавы, руки раскинуты
export const FALL_BACK = P({
	pitch: -Math.PI / 2,
	air: 1,
	y: -12 * K,
	z: -0.4,
	lRf: 0.25,
	kR: 0.35,
	lLf: 0.05,
	kL: 0.15,
	lRo: 0.12,
	lLo: 0.18,
	hp: 0.2,
	hy: 0.4,
	aRf: 0.2,
	aRo: 1.3,
	eR: 0.3,
	aLf: 0.25,
	aLo: 1.1,
	eL: 0.4,
});

// ------------------------------------------------------------------ для фильма
// Лук как в игре: обе руки вперёд, правая чуть к центру (тетива у груди)
export const BOW_AIM = P({...STANCE, lean: 0.05, twist: 0.1, hy: 0.05, hp: 0.02, aRf: 1.5, aRo: -0.32, eR: 0.15, wpR: 1.0, aLf: 1.55, aLo: -0.04, eL: 0.05, wpL: 1.6});
// лук опущен, стрела ещё не наложена
export const BOW_DOWN = P({...STANCE, lean: 0.1, aRf: 0.2, aRo: 0.1, eR: 0.4, wpR: 1.0, aLf: 0.45, aLo: 0.05, eL: 0.4, wpL: 1.2});

// Бег: два крайних положения шага, оружие держит у груди
const RUN_ARMS = {aRf: 0.6, aRo: 0.15, eR: 1.1, wpR: 1.5};
export const RUN_A = P({lRf: 0.95, kR: 0.35, lLf: -0.75, kL: 1.25, lean: 0.38, hp: -0.18, ...RUN_ARMS, aLf: -0.55, aLo: 0.12, eL: 0.6, wpL: 1.4});
export const RUN_B = P({lRf: -0.75, kR: 1.25, lLf: 0.95, kL: 0.35, lean: 0.38, hp: -0.18, ...RUN_ARMS, aLf: 0.85, aLo: 0.1, eL: 0.9, wpL: 1.4});

// Уклон назад: корпус откинут, шаг назад
export const DODGE = P({
	lRf: -0.35,
	kR: 0.65,
	lRo: 0.1,
	lLf: 0.4,
	kL: 0.3,
	lLo: 0.1,
	lean: -0.5,
	twist: -0.3,
	hp: -0.25,
	hy: 0.25,
	aRf: 0.7,
	aRo: 0.6,
	eR: 0.7,
	wpR: 1.6,
	aLf: 0.6,
	aLo: 0.7,
	eL: 0.6,
	wpL: 1.4,
});

// Укол: рука отведена назад и выброшена вперёд, клинок горизонтально
export const THRUST_WIND = P({
	lRf: 0.3,
	kR: 0.6,
	lRo: 0.08,
	lLf: -0.4,
	kL: 0.45,
	lLo: 0.1,
	lean: 0.05,
	twist: -0.45,
	hy: 0.35,
	aRf: 0.35,
	aRo: 0.35,
	eR: 1.55,
	wpR: 3.45,
	aLf: 0.9,
	aLo: 0.2,
	eL: 0.6,
	wpL: 1.4,
});
export const THRUST = P({
	lRf: 1.0,
	kR: 1.0,
	lRo: 0.06,
	lLf: -0.65,
	kL: 0.3,
	lLo: 0.1,
	lean: 0.38,
	twist: 0.35,
	hy: -0.3,
	hp: 0.08,
	aRf: 1.5,
	aRo: 0.02,
	eR: 0.05,
	wpR: 3.12,
	aLf: 0.25,
	aLo: 0.45,
	eL: 0.4,
	wpL: 1.4,
});

// Бросок правой рукой из-за головы (трезубец): замах и выброс
export const SPEAR_WIND = P({
	lRf: -0.35,
	kR: 0.4,
	lRo: 0.08,
	lLf: 0.4,
	kL: 0.35,
	lLo: 0.08,
	lean: -0.15,
	twist: -0.55,
	hy: 0.45,
	hp: -0.1,
	aRf: 2.6,
	aRo: 0.35,
	eR: 0.9,
	wpR: 4.9,
	aLf: 1.4,
	aLo: -0.1,
	eL: 0.2,
	wpL: 1.4,
});
export const SPEAR_THROW = P({
	lRf: 0.8,
	kR: 0.8,
	lRo: 0.06,
	lLf: -0.55,
	kL: 0.35,
	lLo: 0.08,
	lean: 0.42,
	twist: 0.45,
	hy: -0.35,
	hp: 0.15,
	aRf: 1.55,
	aRo: -0.1,
	eR: 0.1,
	wpR: 3.2,
	aLf: 0.2,
	aLo: 0.4,
	eL: 0.5,
	wpL: 1.4,
});

// Тотем: подброшен силой тотема — руки в стороны, голова запрокинута
export const TOTEM_RISE = P({lRf: 0.2, kR: 0.35, lLf: -0.15, kL: 0.3, lRo: 0.1, lLo: 0.1, lean: -0.32, hp: -0.6, aRf: 0.9, aRo: 1.0, eR: 0.3, wpR: 1.6, aLf: 0.9, aLo: 1.0, eL: 0.3, wpL: 1.4});

// Лежит на спине и тянет руку вперёд-вверх (к мечу, к Нефору)
export const LIE_REACH = P({
	pitch: -Math.PI / 2,
	air: 1,
	y: -12 * K,
	z: -0.4,
	lRf: 0.35,
	kR: 0.5,
	lLf: 0.1,
	kL: 0.2,
	lRo: 0.12,
	lLo: 0.18,
	hp: -0.25,
	hy: 0.2,
	aRf: 1.35,
	aRo: 0.35,
	eR: 0.25,
	aLf: 0.3,
	aLo: 0.9,
	eL: 0.4,
});
