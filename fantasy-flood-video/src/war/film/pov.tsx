import React from 'react';
import {AbsoluteFill} from 'remotion';
import {hash3} from '../../lib/rng';

// Вид глазами 1DEX1 (один раз за фильм): всё поверх картинки, без интерфейса
// игры. Веки (моргание и долгое закрытие), темнота по краям, которая дышит
// в такт сердцу, красная вспышка урона, снежинки, которые падают прямо в
// глаз и тают каплями. Размытие и цвет самой картинки — povFilter.

export type PovPlan = {
	lids: [number, number][]; // [время, закрыто 0…1]
	blur: [number, number][]; // [время, px]
	dark: [number, number][]; // [время, сила виньетки 0…1]
	hurt: number[]; // красная вспышка урона
	white: number[]; // белая вспышка удара
	beats: number[]; // удары сердца (тук — тук)
	flakes: number[]; // когда снежинка долетает до глаза
	end: number; // после этого — обычный кадр
};

const sm = (x: number) => {
	const k = Math.min(1, Math.max(0, x));
	return k * k * (3 - 2 * k);
};
// ключи с плавными переходами
export const track = (keys: [number, number][], t: number) => {
	if (t <= keys[0][0]) return keys[0][1];
	for (let i = 1; i < keys.length; i++) {
		const [t1, v1] = keys[i];
		const [t0, v0] = keys[i - 1];
		if (t <= t1) return v0 + (v1 - v0) * sm((t - t0) / (t1 - t0));
	}
	return keys[keys.length - 1][1];
};
// пульс сердца: «тук» и через 0.24 с «тук» потише
export const pulse = (beats: number[], t: number) => {
	let p = 0;
	for (const b of beats) {
		const a = t - b;
		if (a < -0.1 || a > 0.7) continue;
		p += Math.exp(-((a / 0.07) ** 2)) + 0.6 * Math.exp(-(((a - 0.24) / 0.07) ** 2));
	}
	return Math.min(1.2, p);
};

export const povFilter = (plan: PovPlan, t: number) => {
	if (t >= plan.end) return undefined;
	const p = pulse(plan.beats, t);
	const b = track(plan.blur, t) + p * 1.5;
	const hurt = plan.hurt.reduce((s, h) => (t >= h && t < h + 1.2 ? Math.max(s, 1 - (t - h) / 1.2) : s), 0);
	return `blur(${b.toFixed(2)}px) saturate(${(0.62 - hurt * 0.2).toFixed(3)}) contrast(${(1.06 + p * 0.05).toFixed(3)}) brightness(${(0.9 + p * 0.08).toFixed(3)})`;
};

const Lid: React.FC<{k: number; top: boolean}> = ({k, top}) => {
	// веко — огромный эллипс: край изогнут, как у настоящего глаза, и мягкий
	const h = k * 62; // % высоты кадра
	return (
		<div
			style={{
				position: 'absolute',
				left: '-25%',
				width: '150%',
				height: '120%',
				[top ? 'bottom' : 'top']: `${100 - h}%`,
				background: '#000',
				borderRadius: '50%',
				boxShadow: `0 0 ${60 + 80 * (1 - k)}px ${40 + 50 * (1 - k)}px rgba(0,0,0,0.96)`,
			}}
		/>
	);
};

export const PovOverlay: React.FC<{plan: PovPlan; t: number}> = ({plan, t}) => {
	if (t >= plan.end) return null;
	const p = pulse(plan.beats, t);
	const dark = track(plan.dark, t);
	const lids = track(plan.lids, t);
	const hurt = plan.hurt.reduce((s, h) => (t >= h && t < h + 0.9 ? Math.max(s, (1 - (t - h) / 0.9) ** 1.6) : s), 0);
	const white = plan.white.reduce((s, h) => (t >= h && t < h + 0.4 ? Math.max(s, (1 - (t - h) / 0.4) ** 2) : s), 0);
	const inner = 30 - dark * 14 - p * 7;
	return (
		<AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
			{/* края темнеют и чуть краснеют; на ударе сердца темнота подступает */}
			<AbsoluteFill style={{background: `radial-gradient(ellipse 78% 72% at 50% 48%, rgba(0,0,0,0) ${inner}%, rgba(20,0,0,${0.55 + dark * 0.35}) 78%, rgba(0,0,0,${0.86 + dark * 0.12}) 100%)`}} />
			<AbsoluteFill style={{background: `radial-gradient(ellipse 90% 80% at 50% 50%, rgba(0,0,0,0) 45%, rgba(140,0,0,${0.18 + p * 0.22 + hurt * 0.3}) 100%)`, mixBlendMode: 'screen'}} />
			{/* красная вспышка урона, как в игре */}
			{hurt > 0.01 ? <AbsoluteFill style={{background: `rgba(190,0,0,${0.42 * hurt})`}} /> : null}
			{white > 0.01 ? <AbsoluteFill style={{background: `rgba(255,245,240,${0.7 * white})`}} /> : null}
			{/* снежинки: подлетают к глазу (растут и расплываются), касаются и тают каплей */}
			{plan.flakes.map((f, i) => {
				const a = t - f;
				if (a < -1.0 || a > 1.8) return null;
				const x = 12 + hash3(i, 1, 3, 9) * 76;
				const y = 8 + hash3(i, 2, 3, 9) * 60;
				const drift = hash3(i, 3, 3, 9) - 0.5;
				if (a < 0) {
					// подлёт: из точки в кадре, всё ближе
					const k = 1 + a; // 0…1
					const s = 6 + 70 * k * k;
					return (
						<div
							key={i}
							style={{
								position: 'absolute',
								left: `${x + drift * 6 * (1 - k)}%`,
								top: `${y - 7 * (1 - k)}%`,
								width: s,
								height: s,
								marginLeft: -s / 2,
								marginTop: -s / 2,
								borderRadius: '50%',
								background: 'radial-gradient(circle, rgba(255,255,255,0.95) 0%, rgba(235,242,255,0.75) 38%, rgba(235,242,255,0) 70%)',
								filter: `blur(${(1 + 9 * k * k).toFixed(1)}px)`,
								opacity: 0.45 + 0.5 * k,
							}}
						/>
					);
				}
				// капля на глазу: светлый ободок, медленно тает
				const k = a / 1.8;
				const s = 120 + 40 * k;
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: `${x}%`,
							top: `${y + k * 3}%`,
							width: s,
							height: s * 1.08,
							marginLeft: -s / 2,
							marginTop: -s / 2,
							borderRadius: '50%',
							background: 'radial-gradient(circle, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0.1) 55%, rgba(255,255,255,0.32) 68%, rgba(255,255,255,0) 74%)',
							filter: 'blur(3px)',
							opacity: (1 - k) ** 1.5,
						}}
					/>
				);
			})}
			{/* веки */}
			{lids > 0.003 ? (
				<>
					<Lid k={lids} top />
					<Lid k={lids} top={false} />
				</>
			) : null}
		</AbsoluteFill>
	);
};
