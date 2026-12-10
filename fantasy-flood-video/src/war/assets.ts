import {useEffect, useState} from 'react';
import * as THREE from 'three';
import {staticFile, useDelayRender} from 'remotion';
import {imageTexture} from '../lib/textures';
import type {FighterAssets} from './Fighter';
import {MC_GRIP, artFromImage, buildItem, shieldModel, spriteItem, tridentModel, type ItemModel} from './items';
import {ALL_FIGHTERS, WEAPONS, type WeaponId} from './roster';

export type WarAssets = FighterAssets & {logo: THREE.Texture; letters: THREE.Texture; hwLogoImg: HTMLImageElement; totem: ItemModel; arrow: ItemModel};

const loadImage = (src: string) =>
	new Promise<HTMLImageElement>((resolve, reject) => {
		const img = new Image();
		img.onload = () => resolve(img);
		img.onerror = () => reject(new Error(`Не удалось загрузить ${src}`));
		img.src = src;
	});

// Старые скины 64x32: дорисовываем левые руку и ногу копией правых
const normalizeSkin = (img: HTMLImageElement) => {
	if (img.height !== 32) return img;
	const c = document.createElement('canvas');
	c.width = 64;
	c.height = 64;
	const g = c.getContext('2d')!;
	g.drawImage(img, 0, 0);
	g.drawImage(img, 0, 16, 16, 16, 16, 48, 16, 16);
	g.drawImage(img, 40, 16, 16, 16, 32, 48, 16, 16);
	return c as unknown as HTMLImageElement;
};

// Ванильные предметы Minecraft (public/war/mc, npm run war:textures)
const MC_FILES = ['mace', 'netherite_sword', 'netherite_axe', 'bow', 'arrow', 'totem_of_undying', 'trident', 'shield'] as const;
const SPRITE_SCALE = 1.1;

export const useWarAssets = () => {
	const [assets, setAssets] = useState<WarAssets | null>(null);
	const {delayRender, continueRender, cancelRender} = useDelayRender();
	const [handle] = useState(() => delayRender('Загрузка скинов и оружия'));

	useEffect(() => {
		const skinFiles = [...new Set(ALL_FIGHTERS.map((f) => f.skin))];
		const imageWeapons = (Object.keys(WEAPONS) as WeaponId[]).filter((w) => WEAPONS[w].image);
		Promise.all([
			Promise.all(skinFiles.map((f) => loadImage(staticFile(f)))),
			Promise.all(imageWeapons.map((w) => loadImage(staticFile(`war/weapons/${w}.png`)))),
			Promise.all(MC_FILES.map((f) => loadImage(staticFile(`war/mc/${f}.png`)))),
			loadImage(staticFile('dance/hw-logo.png')),
			loadImage(staticFile('dance/hw-letters.png')),
		])
			.then(([skinImgs, weaponImgs, mcImgs, logo, letters]) => {
				const mc = Object.fromEntries(MC_FILES.map((f, i) => [f, mcImgs[i]])) as Record<(typeof MC_FILES)[number], HTMLImageElement>;
				const sprite = (f: keyof typeof MC_GRIP, diag = true) => spriteItem(artFromImage(mc[f]), [...MC_GRIP[f]], diag, SPRITE_SCALE);
				const skins: Record<string, THREE.Texture> = {};
				skinFiles.forEach((f, i) => (skins[f] = imageTexture(normalizeSkin(skinImgs[i]), true)));
				const items: Partial<Record<WeaponId, ItemModel>> = {};
				imageWeapons.forEach((w, i) => (items[w] = buildItem(artFromImage(weaponImgs[i]), WEAPONS[w].length, WEAPONS[w].grip, WEAPONS[w].thick)));
				items.mace = sprite('mace');
				items.netherite_sword = sprite('netherite_sword');
				items.netherite_axe = sprite('netherite_axe');
				items.bow = sprite('bow');
				const tridentTex = imageTexture(mc.trident, true);
				items.trident = tridentModel(tridentTex);
				items.trident_blue = tridentModel(tridentTex);
				items.shield = shieldModel(imageTexture(mc.shield, true));
				setAssets({skins, items, logo: imageTexture(logo, false), letters: imageTexture(letters, false), hwLogoImg: logo, totem: sprite('totem_of_undying', false), arrow: sprite('arrow')});
			})
			.catch((err) => cancelRender(err));
	}, [cancelRender]);

	useEffect(() => {
		if (assets) continueRender(handle);
	}, [assets, continueRender, handle]);

	return assets;
};
