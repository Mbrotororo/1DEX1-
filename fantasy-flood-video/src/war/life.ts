import type {FPose} from './rig';

// «Живые» герои: поверх любой позы — дыхание (грудь и плечи), еле заметные
// движения головы и рук, перенос веса. У каждого свой ритм (от id). После
// смерти всё затихает за треть секунды.

export const idHash = (id: string) => {
	let h = 2166136261;
	for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 16777619);
	return h >>> 0;
};
const ph = (h: number, k: number) => (((h >>> (k * 3)) & 1023) / 1023) * Math.PI * 2;

// плавный шум: две синусоиды с несоизмеримыми частотами
const wob = (t: number, f: number, p: number) => 0.62 * Math.sin(Math.PI * 2 * f * t + p) + 0.38 * Math.sin(Math.PI * 2 * f * 1.73 * t + p * 2.1);

export const life = (p: FPose, id: string, t: number, deadAt?: number, wakeAt?: number): FPose => {
	const w =
		wakeAt !== undefined && t >= wakeAt
			? Math.min(1, (t - wakeAt) / 0.8) // ожил: дыхание возвращается за 0.8 с
			: deadAt === undefined
				? 1
				: Math.max(0, Math.min(1, 1 - (t - deadAt) / 0.3));
	if (w <= 0) return p;
	const h = idHash(id);
	const period = 3.1 + ((h >>> 5) % 100) / 100; // вдох-выдох 3.1…4.1 с
	const br = Math.sin((Math.PI * 2 * t) / period + ph(h, 0));
	return {
		...p,
		lean: p.lean + w * (0.014 * br + 0.01 * wob(t, 0.06, ph(h, 1))),
		twist: p.twist + w * 0.018 * wob(t, 0.05, ph(h, 2)),
		hp: p.hp + w * (0.024 * wob(t, 0.11, ph(h, 3)) - 0.008 * br),
		hy: p.hy + w * 0.055 * wob(t, 0.07, ph(h, 4)),
		hr: p.hr + w * 0.02 * wob(t, 0.09, ph(h, 5)),
		aRo: p.aRo + w * 0.018 * br,
		aLo: p.aLo + w * 0.018 * br,
		aRf: p.aRf + w * 0.014 * wob(t, 0.13, ph(h, 6)),
		aLf: p.aLf + w * 0.014 * wob(t, 0.12, ph(h, 7)),
	};
};
