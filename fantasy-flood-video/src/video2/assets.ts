import {useEffect, useState} from 'react';
import {staticFile, useDelayRender} from 'remotion';
import {makeHeroSkin, type HeroSkin} from './Hero';
import {sheetTexture, type StudioAssets} from './Studio';

// Загрузка картинок второго ролика: скин 1DEX1 и логотипы серверов. Логотипы лежат только
// локально (public/video2/logos, в репозиторий не кладём); если их нет — на листах будут
// простые цветные заглушки, и ролик всё равно соберётся.

export type V2Assets = StudioAssets & {skin: HeroSkin};

const load = (src: string) =>
	new Promise<HTMLImageElement>((resolve, reject) => {
		const img = new Image();
		img.onload = () => resolve(img);
		img.onerror = () => reject(new Error(`Не удалось загрузить ${src}`));
		img.src = src;
	});
const tryLoad = (src: string) => load(src).catch(() => null);

const LOGOS: [string, [string, string]][] = [
	['video2/logos/holyworld.png', ['#ff8a1e', '#2aa7e8']],
	['video2/logos/funtime.jpg', ['#7a0f1a', '#ffffff']],
	['video2/logos/reallyworld.png', ['#2b3140', '#ffa60c']],
];

export const useV2Assets = () => {
	const [assets, setAssets] = useState<V2Assets | null>(null);
	const {delayRender, continueRender, cancelRender} = useDelayRender();
	const [handle] = useState(() => delayRender('Загрузка скина и логотипов'));
	useEffect(() => {
		Promise.all([load(staticFile('skin.png')), ...LOGOS.map(([f]) => tryLoad(staticFile(f)))])
			.then(([skin, ...logos]) => {
				setAssets({skin: makeHeroSkin(skin, true), sheets: logos.map((img, i) => sheetTexture(img, LOGOS[i][1]))});
			})
			.catch((e) => cancelRender(e));
	}, [cancelRender]);
	useEffect(() => {
		if (assets) continueRender(handle);
	}, [assets, continueRender, handle]);
	return assets;
};
