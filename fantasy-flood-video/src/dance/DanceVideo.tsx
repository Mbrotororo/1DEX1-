import {ThreeCanvas} from '@remotion/three';
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useDelayRender} from 'remotion';
import {imageTexture} from '../lib/textures';
import {DANCE_DURATION_S, DANCE_FPS, DANCE_HEIGHT, DANCE_WIDTH, ME, MUSIC_FILE, MUSIC_VOLUME, NEW_FRIENDS, PAIRS} from './config';
import {DanceScene, type DanceAssets} from './DanceScene';
import {flashAt, kickPulse} from './timeline';

const loadImage = (src: string) =>
	new Promise<HTMLImageElement>((resolve, reject) => {
		const img = new Image();
		img.onload = () => resolve(img);
		img.onerror = () => reject(new Error(`Не удалось загрузить ${src}`));
		img.src = src;
	});

// Старые скины 64x32: дорисовываем левые руку и ногу копией правых
const normalizeSkin = (img: HTMLImageElement): HTMLImageElement | HTMLCanvasElement => {
	if (img.height !== 32) return img;
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	g.drawImage(img, 0, 0);
	g.drawImage(img, 0, 16, 16, 16, 16, 48, 16, 16);
	g.drawImage(img, 40, 16, 16, 16, 32, 48, 16, 16);
	return c;
};

const useAssets = () => {
	const [assets, setAssets] = useState<DanceAssets | null>(null);
	const {delayRender, continueRender, cancelRender} = useDelayRender();
	const [handle] = useState(() => delayRender('Загрузка скинов и логотипа'));

	useEffect(() => {
		const files = [ME.skin, ...PAIRS.flatMap((p) => [p[0].skin, p[1].skin]), ...NEW_FRIENDS.map((f) => f.skin), 'dance/hw-logo.png', 'dance/hw-letters.png'];
		Promise.all(files.map((f) => loadImage(staticFile(f))))
			.then((imgs) => {
				const skin = (img: HTMLImageElement) => imageTexture(normalizeSkin(img) as HTMLImageElement, true);
				const friends = PAIRS.map((_, i) => [skin(imgs[1 + i * 2]), skin(imgs[2 + i * 2])] as [ReturnType<typeof skin>, ReturnType<typeof skin>]);
				setAssets({
					me: skin(imgs[0]),
					friends,
					extra: NEW_FRIENDS.map((_, i) => skin(imgs[1 + PAIRS.length * 2 + i])),
					logo: imageTexture(imgs[imgs.length - 2], false),
					letters: imageTexture(imgs[imgs.length - 1], false),
				});
			})
			.catch((err) => cancelRender(err));
	}, [cancelRender]);

	useEffect(() => {
		if (assets) continueRender(handle);
	}, [assets, continueRender, handle]);

	return assets;
};

// Плоские эффекты поверх 3D: вспышки на склейках, виньетка, затемнение в конце
const Overlay: React.FC = () => {
	const frame = useCurrentFrame();
	const t = frame / DANCE_FPS;
	const flash = flashAt(t);
	const k = kickPulse(t);
	const fadeIn = interpolate(t, [0, 0.6], [1, 0], {extrapolateRight: 'clamp'});
	const fadeOut = interpolate(t, [DANCE_DURATION_S - 0.9, DANCE_DURATION_S], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			{/* виньетка дышит в такт */}
			<AbsoluteFill
				style={{
					background: `radial-gradient(ellipse at center, rgba(0,0,0,0) ${58 - k * 4}%, rgba(2,6,16,0.62) 100%)`,
				}}
			/>
			{/* вспышка: белое ядро с холодным краем */}
			<AbsoluteFill
				style={{
					opacity: flash,
					background:
						'radial-gradient(ellipse at 50% 55%, rgba(255,255,255,1) 0%, rgba(225,240,255,0.92) 38%, rgba(150,200,255,0.55) 75%, rgba(120,90,255,0.35) 100%)',
					mixBlendMode: 'screen',
				}}
			/>
			<AbsoluteFill style={{backgroundColor: '#000', opacity: Math.max(fadeIn, fadeOut)}} />
		</AbsoluteFill>
	);
};

export const DanceVideo: React.FC = () => {
	const assets = useAssets();
	return (
		<AbsoluteFill style={{backgroundColor: '#050a14'}}>
			{assets ? (
				<ThreeCanvas width={DANCE_WIDTH} height={DANCE_HEIGHT} flat camera={{fov: 38, near: 0.1, far: 800}} gl={{antialias: true}}>
					<DanceScene assets={assets} />
				</ThreeCanvas>
			) : null}
			<Overlay />
			<Audio src={staticFile(MUSIC_FILE)} volume={MUSIC_VOLUME} />
		</AbsoluteFill>
	);
};
