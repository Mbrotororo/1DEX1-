import React from 'react';
import {Audio, Sequence, getStaticFiles, staticFile} from 'remotion';
import {insertFile} from './Insert';
import {insertSfx} from './inserts/sfx';
import {TL} from './timeline';

// Звук ролика. Голос 1DEX1 — файлы public/video2/voice/<id клипа>.(wav|mp3|m4a|ogg):
// каждый ставится на начало речи своего клипа. Музыка — public/video2/music.(mp3|wav|m4a),
// тихо, под голосом. Эффекты — звуки Minecraft из public/sounds (npm run war:sounds),
// их моменты берутся из таймлайна: щелчок лампы, предмет лёг в ячейку, шаги, склейки, сценки-вставки.
// Ничего из этого в репозитории нет; если файла нет — просто тишина на его месте.

const FILES = new Set(getStaticFiles().map((f) => f.name));
const has = (name: string) => FILES.has(name);
const firstOf = (base: string, exts: string[]) => exts.map((e) => `${base}.${e}`).find(has) ?? null;

type Ev = {t: number; s: string; v: number; pitch?: number};

const build = (): Ev[] => {
	const ev: Ev[] = [];
	const add = (t: number, s: string, v: number, pitch = 1) => ev.push({t, s, v, pitch});
	for (const g of TL.gests) {
		if (g.g === 'lamp') add(g.t + 0.93, 'random/click', 0.9, 1.1);
		else if (g.g === 'fist') add(g.t + 0.45, 'block/wooden_door/close1', 0.32, 0.8);
		else if (g.g === 'chop') add(g.t + 0.41, 'step/wood2', 0.3, 0.9);
		else if (g.g === 'showE' || g.g === 'showC' || g.g === 'fetch') add(g.t + 0.47, 'random/pop', 0.28, g.g === 'showC' || (g.g === 'fetch' && g.kind === 'coal') ? 0.8 : 1.25);
		else if (g.g === 'winner') {
			add(g.t + 0.25, 'random/levelup', 0.6);
			add(g.t + 0.3, 'ui/toast/challenge_complete', 0.35);
		} else if (g.g === 'count') for (let k = 0; k < g.n; k++) add(g.t + 0.35 + (k + 0.3) * 0.42, 'step/cloth1', 0.16, 1.3);
	}
	for (const s of TL.scores) {
		if (s.toss) add(s.t - 0.68, 'random/bow', 0.3, 0.7); // бросок из-за стола
		if (s.kind === 'emerald') {
			add(s.t, 'random/orb', 0.6, 1.0);
			add(s.t + 0.04, 'note/pling', 0.3, 1.35);
		} else {
			add(s.t, 'step/stone3', 0.6, 0.7);
			add(s.t + 0.04, 'note/bass', 0.45, 0.7);
		}
	}
	for (const i of TL.inserts) {
		add(i.t0 - 0.08, 'entity/player/attack/weak1', 0.35, 0.7);
		add(i.t1 - 0.08, 'entity/player/attack/weak1', 0.25, 0.9);
		// у вставки-сценки (когда нет готового видео) свои звуки
		if (!insertFile(i.id)) for (const e of insertSfx(i.id, i.t1 - i.t0)) add(i.t0 + e.dt, e.s, e.v, e.pitch);
	}
	for (const l of TL.lights) if (l.set.neon !== undefined && l.set.neon >= 1 && l.fade > 0.2) add(l.t, 'block/amethyst/break1', 0.22, 0.6);
	// шаги к доске и обратно
	for (const w of TL.locs)
		if (w.from) {
			const n = Math.max(3, Math.round((w.dur - 1.3) / 0.42));
			for (let k = 0; k < n; k++) add(w.t + 0.85 + k * 0.42, `step/wood${1 + (k % 6)}`, 0.22, 0.95 + 0.1 * (k % 2));
		}
	return ev.filter((e) => has(`sounds/${e.s}.ogg`));
};
const EVENTS = build();
const MUSIC = firstOf('video2/music', ['mp3', 'wav', 'm4a', 'ogg']);
const VOICES = TL.clips.map((c) => ({t: c.s0, file: firstOf(`video2/voice/${c.clip.id}`, ['wav', 'mp3', 'm4a', 'ogg'])})).filter((v) => v.file);

export const V2Sound: React.FC<{start: number; fps: number; frames: number}> = ({start, fps, frames}) => {
	const fr = (t: number) => Math.round((t - start) * fps);
	return (
		<>
			{MUSIC ? <Audio src={staticFile(MUSIC)} startFrom={Math.round(start * fps)} volume={0.13} loop /> : null}
			{VOICES.filter((v) => fr(v.t) < frames && fr(v.t) > -fps * 60).map((v) =>
				fr(v.t) >= 0 ? (
					<Sequence key={v.file} from={fr(v.t)} layout="none">
						<Audio src={staticFile(v.file!)} />
					</Sequence>
				) : (
					<Audio key={v.file} src={staticFile(v.file!)} startFrom={-fr(v.t)} />
				),
			)}
			{EVENTS.filter((e) => fr(e.t) >= 0 && fr(e.t) < frames).map((e, i) => (
				<Sequence key={i} from={fr(e.t)} layout="none">
					<Audio src={staticFile(`sounds/${e.s}.ogg`)} volume={e.v} playbackRate={e.pitch ?? 1} />
				</Sequence>
			))}
		</>
	);
};
