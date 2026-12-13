import {CLIPS, SCORES, SERVER_KEYS, type At, type Clip, type GestId, type InsertId, type LightSet, type LookId, type Mark, type ShotId} from './script';
import {estimate, speechOf, type Speech} from './speech';
import {VOICE_DUR} from './voice';

// Таймлайн ролика: клипы сценария разложены по времени, метки превращены в события.
// Всё считается один раз; дальше любое состояние (свет, взгляд, оценки на доске) —
// чистая функция времени, потому что Remotion рендерит кадры не по порядку.

export type ClipT = {clip: Clip; i: number; t0: number; s0: number; s1: number; t1: number; d: number; sp: Speech};
export type GestEv = {t: number; g: GestId | 'fetch'; dur: number; n: number; s: number; kind: Mark; clip: number};
export type CamEv = {t: number; shot: ShotId; s: number; clip: number};
export type LookEv = {t: number; to: LookId};
export type ScoreEv = {t: number; server: number; cell: number; kind: Mark; clip: number; toss: boolean}; // toss — бросает из-за стола, а не кладёт рукой
export type InsertEv = {t0: number; t1: number; id: InsertId};
export type LightEv = {t: number; set: Partial<LightSet>; fade: number};
export type Loc = {kind: 'desk'} | {kind: 'board'; s: number};
export type LocEv = {t: number; loc: Loc; from: Loc | null; dur: number}; // from — если пришёл пешком

// сколько длится жест, если в сценарии не сказано
const GEST_DUR: Partial<Record<GestId | 'fetch', number>> = {
	open: 1.35,
	openSmall: 1.15,
	point: 1.7,
	self: 1.25,
	shrug: 1.25,
	headHold: 1.8,
	laugh: 1.4,
	leanIn: 1.8,
	leanBack: 1.5,
	whistle: 1.3,
	wave: 2.2,
	lamp: 1.45,
	mic: 1.1,
	showE: 2.2,
	showC: 2.0,
	nod: 0.9,
	no: 1.1,
	think: 1.4,
	chop: 0.95,
	fist: 1.05,
	lookAround: 1.3,
	present: 1.5,
	tap: 1.3,
	sweep: 1.6,
	winner: 3.0,
	down: 1.3,
	fetch: 1.25,
};

// момент на шкале ролика
export const SCORE_IN = 0.42; // за сколько до «положил» включается крупный план ячейки
export const SCORE_OUT = 0.8; // и сколько держится после
const FETCH = 1.65; // за сколько до «положил» рука идёт за предметом (у доски)
const TOSS = 1.95; // то же за столом: берёт из лотка и бросает через плечо

const build = () => {
	const clips: ClipT[] = [];
	let t = 0;
	CLIPS.forEach((clip, i) => {
		const d = VOICE_DUR[clip.id] ?? estimate(clip.text);
		const pre = clip.pre ?? 0.15;
		const post = clip.post ?? 0.3;
		clips.push({clip, i, t0: t, s0: t + pre, s1: t + pre + d, t1: t + pre + d + post, d, sp: speechOf(clip.text, d, i + 1)});
		t += pre + d + post;
	});
	const at = (c: ClipT, a: At) => (typeof a === 'number' ? c.s0 + a * c.d : 's' in a ? c.s0 + a.s : c.s1 + a.e);

	const gests: GestEv[] = [];
	const cams: CamEv[] = [];
	const looks: LookEv[] = [];
	const scores: ScoreEv[] = [];
	const inserts: InsertEv[] = [];
	const lights: LightEv[] = [];
	const squints: [number, number][] = [];
	const locs: LocEv[] = [];
	let loc: Loc = {kind: 'desk'};
	const same = (a: Loc, b: Loc) => a.kind === b.kind && (a.kind !== 'board' || a.s === (b as {s: number}).s);

	for (const c of clips) {
		const sheet = c.clip.sheet ?? 0;
		// у доски без указанного листа остаёмся там, где стояли
		const want: Loc = c.clip.stance === 'desk' ? {kind: 'desk'} : {kind: 'board', s: c.clip.sheet ?? (loc.kind === 'board' ? loc.s : 0)};
		// к началу клипа ведущий уже на месте: если не дошёл пешком — склейка
		if (!same(loc, want)) {
			loc = want;
			locs.push({t: c.t0, loc, from: null, dur: 0});
		}
		let hasLook = false;
		if (c.clip.sheet !== undefined) lights.push({t: c.t0, set: {sheet: c.clip.sheet}, fade: 0.5});
		for (const cue of c.clip.cues) {
			const tt = at(c, cue.at);
			if (cue.k === 'g')
				gests.push({t: tt, g: cue.g, dur: cue.dur ?? (cue.g === 'count' ? 0.55 + 0.42 * (cue.n ?? 3) : (GEST_DUR[cue.g] ?? 1.2)), n: cue.n ?? 3, s: cue.s ?? sheet, kind: 'emerald', clip: c.i});
			else if (cue.k === 'cam') cams.push({t: tt, shot: cue.shot, s: cue.s ?? sheet, clip: c.i});
			else if (cue.k === 'look') {
				looks.push({t: tt, to: cue.to});
				if (tt <= c.s0 + 0.05 * c.d) hasLook = true;
			} else if (cue.k === 'score') {
				const kind = SCORES[SERVER_KEYS[cue.server]][cue.cell];
				scores.push({t: tt, server: cue.server, cell: cue.cell, kind, clip: c.i, toss: false});
			} else if (cue.k === 'insert') inserts.push({t0: tt, t1: at(c, cue.to), id: cue.id});
			else if (cue.k === 'squint') squints.push([tt, at(c, cue.to)]);
			else if (cue.k === 'light') lights.push({t: tt, set: cue.set, fade: cue.fade ?? 0.4});
			else if (cue.k === 'walk') {
				const to: Loc = cue.to === 'seat' ? {kind: 'desk'} : {kind: 'board', s: cue.s ?? sheet};
				locs.push({t: tt, loc: to, from: loc, dur: Math.max(1.6, Math.min(3.3, c.t1 - tt))});
				loc = to;
			}
		}
		if (!hasLook) looks.push({t: c.t0, to: 'cam'});
	}
	const byT = <T extends {t: number}>(a: T[]) => a.sort((x, y) => x.t - y.t);
	// оценка: у доски предмет кладут рукой, из-за стола — бросают. От этого зависит и жест перед ней.
	byT(locs);
	for (const sc of scores) {
		let at2: Loc = {kind: 'desk'};
		for (const l of locs) if (l.t <= sc.t) at2 = l.loc;
		sc.toss = at2.kind === 'desk';
		const lead = sc.toss ? TOSS : FETCH;
		gests.push({t: sc.t - lead, g: 'fetch', dur: lead - SCORE_IN, n: sc.cell, s: sc.server, kind: sc.kind, clip: sc.clip});
	}
	return {clips, gests: byT(gests), cams: byT(cams), looks: byT(looks), scores: byT(scores), inserts: inserts.sort((a, b) => a.t0 - b.t0), lights: byT(lights), squints, locs: byT(locs), total: t};
};

export const TL = build();
export const TOTAL = TL.total;

// последний элемент с t <= now (массив отсортирован)
const last = <T extends {t: number}>(a: T[], now: number): number => {
	let lo = 0;
	let hi = a.length - 1;
	let r = -1;
	while (lo <= hi) {
		const m = (lo + hi) >> 1;
		if (a[m].t <= now) {
			r = m;
			lo = m + 1;
		} else hi = m - 1;
	}
	return r;
};

export const clipAt = (t: number): ClipT => {
	const c = TL.clips;
	for (let i = c.length - 1; i >= 0; i--) if (t >= c[i].t0) return c[i];
	return c[0];
};
export const clipById = (id: string) => TL.clips.find((c) => c.clip.id === id)!;

export const scoreAt = (t: number): ScoreEv | null => {
	for (const s of TL.scores) if (t >= s.t - SCORE_IN && t < s.t + SCORE_OUT) return s;
	return null;
};
export const insertAt = (t: number): InsertEv | null => {
	for (const s of TL.inserts) if (t >= s.t0 && t < s.t1) return s;
	return null;
};
export const squintAt = (t: number) => TL.squints.some(([a, b]) => t >= a && t < b);

// кадр камеры: какой план сейчас и с какого момента он идёт
export type ShotNow = {shot: ShotId; s: number; cell: number; t0: number; id: number; toss: boolean};
export const shotAt = (t: number): ShotNow => {
	const sc = scoreAt(t);
	if (sc) return {shot: 'cells', s: sc.server, cell: sc.cell, t0: sc.t - SCORE_IN, id: 1000 + TL.scores.indexOf(sc), toss: sc.toss};
	const i = Math.max(0, last(TL.cams, t));
	const ev = TL.cams[i];
	let t0 = ev.t;
	// после крупного плана ячейки возвращаемся в прежний план — считаем его новым кадром
	for (const s of TL.scores) if (s.t + SCORE_OUT <= t && s.t + SCORE_OUT > t0) t0 = s.t + SCORE_OUT;
	return {shot: ev.shot, s: ev.s, cell: -1, t0, id: i, toss: false};
};

// куда смотрит ведущий: цель и насколько уже повернулся от прошлой
export const lookAt = (t: number): {to: LookId; from: LookId; k: number} => {
	const i = Math.max(0, last(TL.looks, t));
	const ev = TL.looks[i];
	const prev = TL.looks[Math.max(0, i - 1)];
	return {to: ev.to, from: prev.to, k: Math.min(1, Math.max(0, (t - ev.t) / 0.5))};
};

export const locAt = (t: number): {ev: LocEv; u: number} => {
	const i = last(TL.locs, t);
	if (i < 0) return {ev: {t: 0, loc: {kind: 'desk'}, from: null, dur: 0}, u: 1};
	const ev = TL.locs[i];
	return {ev, u: ev.from && ev.dur > 0 ? Math.min(1, (t - ev.t) / ev.dur) : 1};
};

// свет в момент t
const sm = (k: number) => {
	const x = Math.min(1, Math.max(0, k));
	return x * x * (3 - 2 * x);
};
const spotsOf = (sheet: number): [number, number, number] => (sheet < 0 ? [0.4, 0.4, 0.4] : sheet > 2 ? [0.62, 0.62, 0.62] : [sheet === 0 ? 1 : 0.2, sheet === 1 ? 1 : 0.2, sheet === 2 ? 1 : 0.2]);
export type LightNow = {neon: number; lamp: number; screen: number; spots: [number, number, number]};
export const lightAt = (t: number): LightNow => {
	const v: LightNow = {neon: 1, lamp: 1, screen: 1, spots: [0.4, 0.4, 0.4]};
	for (const ev of TL.lights) {
		if (ev.t > t) break;
		const k = ev.fade > 0 ? sm((t - ev.t) / ev.fade) : 1;
		if (ev.set.neon !== undefined) v.neon += (ev.set.neon - v.neon) * k;
		if (ev.set.lamp !== undefined) v.lamp += (ev.set.lamp - v.lamp) * k;
		if (ev.set.screen !== undefined) v.screen += (ev.set.screen - v.screen) * k;
		if (ev.set.sheet !== undefined) {
			const sp = spotsOf(ev.set.sheet);
			for (let i = 0; i < 3; i++) v.spots[i] += (sp[i] - v.spots[i]) * k;
		}
	}
	return v;
};

// что уже лежит на доске
export const placedAt = (t: number) => TL.scores.filter((s) => s.t <= t).map((s) => ({server: s.server, cell: s.cell, kind: s.kind, age: t - s.t}));

// жесты, которые сейчас идут (с запасом на затухание)
export const gestsAt = (t: number): GestEv[] => {
	const out: GestEv[] = [];
	for (const g of TL.gests) {
		if (g.t > t) break;
		if (t < g.t + g.dur + 0.05) out.push(g);
	}
	return out;
};
