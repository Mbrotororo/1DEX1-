import {useEffect, useState} from 'react';
import * as THREE from 'three';
import {staticFile, useDelayRender} from 'remotion';
import {imageTexture} from '../lib/textures';
import type {FighterAssets} from './Fighter';
import type {WindAssets} from './Wind';
import {ANIM_TEX, BLOCK_TEX, buildAtlas} from './blocks';
import type {BattlefieldAssets} from './Battlefield';
import {MC_GRIP, artFromImage, blockItem, buildItem, shieldModel, spriteItem, tridentModel, type ItemModel} from './items';
import {ALL_FIGHTERS, WEAPONS, type FighterDef, type WeaponId} from './roster';
import {DAGGER_ART, DAGGER_GRIP, MUG_ART, MUG_DEPTH, MUG_GRIP, MUG_SCALE, PHONE_ART, PHONE_GRIP} from './intro/art';

export type WarAssets = FighterAssets &
	WindAssets &
	BattlefieldAssets & {snowTex: THREE.Texture; ftLogo: THREE.Texture} & {
		logo: THREE.Texture;
		letters: THREE.Texture;
		hwLogoImg: HTMLImageElement;
		totem: ItemModel;
		arrow: ItemModel;
		pearl: HTMLImageElement;
		// начало фильма: кони (текстуры игры) и еда на столе
		horses: Record<HorseCoat, THREE.Texture>;
		food: Record<(typeof FOOD)[number], ItemModel>;
	};

export const HORSE_COATS = ['brown', 'black', 'white', 'chestnut', 'darkbrown', 'gray', 'creamy'] as const;
export type HorseCoat = (typeof HORSE_COATS)[number];
const FOOD = ['cooked_chicken', 'bread', 'apple', 'baked_potato', 'cooked_beef'] as const;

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

// Снежинка: маленький квадрат с мягкими краями
// эмблема FunTime для парашютов: сжата до 40×40, чтобы была пиксельной, как в игре
const pixelLogo = (img: HTMLImageElement) => {
	const c = document.createElement('canvas');
	c.width = 40;
	c.height = 40;
	const g = c.getContext('2d')!;
	g.imageSmoothingEnabled = true;
	g.imageSmoothingQuality = 'high';
	g.drawImage(img, 0, 0, 40, 40);
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return tex;
};

const flakeTexture = () => {
	const c = document.createElement('canvas');
	c.width = 8;
	c.height = 8;
	const g = c.getContext('2d')!;
	g.fillStyle = 'rgba(255,255,255,0.55)';
	g.fillRect(1, 1, 6, 6);
	g.fillStyle = '#fff';
	g.fillRect(2, 2, 4, 4);
	const tex = new THREE.CanvasTexture(c);
	tex.magFilter = THREE.NearestFilter;
	tex.minFilter = THREE.NearestFilter;
	tex.generateMipmaps = false;
	return tex;
};

// Ванильные предметы Minecraft (public/war/mc, npm run war:textures)
const MC_FILES = ['mace', 'netherite_sword', 'netherite_axe', 'bow', 'arrow', 'totem_of_undying', 'trident', 'shield', 'wind_charge', 'ender_pearl'] as const;
const GUST = Array.from({length: 12}, (_, i) => `gust_${i}`);
const SMALL_GUST = Array.from({length: 7}, (_, i) => `small_gust_${i}`);
const SPRITE_SCALE = 1.1;

// extra — бойцы сверх общего состава (армии 3 части), их скины грузятся только там
const NO_EXTRA: FighterDef[] = [];
export const useWarAssets = (extra: FighterDef[] = NO_EXTRA) => {
	const [assets, setAssets] = useState<WarAssets | null>(null);
	const {delayRender, continueRender, cancelRender} = useDelayRender();
	const [handle] = useState(() => delayRender('Загрузка скинов и оружия'));

	useEffect(() => {
		const skinFiles = [...new Set([...ALL_FIGHTERS, ...extra].map((f) => f.skin))];
		const imageWeapons = (Object.keys(WEAPONS) as WeaponId[]).filter((w) => WEAPONS[w].image);
		Promise.all([
			Promise.all(skinFiles.map((f) => loadImage(staticFile(f)))),
			Promise.all(imageWeapons.map((w) => loadImage(staticFile(`war/weapons/${w}.png`)))),
			Promise.all(MC_FILES.map((f) => loadImage(staticFile(`war/mc/${f}.png`)))),
			Promise.all([...GUST, ...SMALL_GUST].map((f) => loadImage(staticFile(`war/mc/${f}.png`)))),
			Promise.all([...BLOCK_TEX, ...ANIM_TEX].map((f) => loadImage(staticFile(`war/mc/block/${f}.png`)))),
			Promise.all(['moon', 'sun', 'clouds'].map((f) => loadImage(staticFile(`war/mc/env/${f}.png`)))),
			loadImage(staticFile('dance/hw-logo.png')),
			loadImage(staticFile('dance/hw-letters.png')),
			loadImage(staticFile('war/players/funtime-logo.jpg')),
			Promise.all(HORSE_COATS.map((c) => loadImage(staticFile(`war/mc/entity/horse_${c}.png`)))),
			Promise.all(FOOD.map((f) => loadImage(staticFile(`war/mc/${f}.png`)))),
		])
			.then(([skinImgs, weaponImgs, mcImgs, gustImgs, blockImgs, envImgs, logo, letters, ftLogo, horseImgs, foodImgs]) => {
				const blockImg = Object.fromEntries(BLOCK_TEX.map((f, i) => [f, blockImgs[i]])) as Record<(typeof BLOCK_TEX)[number], HTMLImageElement>;
				const animTex = (i: number) => {
					const tx = imageTexture(blockImgs[BLOCK_TEX.length + i], true);
					tx.wrapT = THREE.RepeatWrapping;
					return tx;
				};
				const mc = Object.fromEntries(MC_FILES.map((f, i) => [f, mcImgs[i]])) as Record<(typeof MC_FILES)[number], HTMLImageElement>;
				const sprite = (f: keyof typeof MC_GRIP, diag = true) => spriteItem(artFromImage(mc[f]), [...MC_GRIP[f]], diag, SPRITE_SCALE);
				const skins: Record<string, THREE.Texture> = {};
				skinFiles.forEach((f, i) => (skins[f] = imageTexture(normalizeSkin(skinImgs[i]), true)));
				const items: Partial<Record<WeaponId, ItemModel>> = {};
				imageWeapons.forEach((w, i) => (items[w] = buildItem(artFromImage(weaponImgs[i]), WEAPONS[w].length, WEAPONS[w].grip, WEAPONS[w].thick)));
				items.mace = sprite('mace');
				items.netherite_sword = sprite('netherite_sword');
				// у ванильного топора лезвие на картинке с другой стороны рукояти, чем
				// у топоров из тир-листа: разворачиваем вокруг рукояти, чтобы лезвие
				// смотрело вперёд, по ходу удара
				items.netherite_axe = sprite('netherite_axe');
				items.netherite_axe.geo.rotateY(Math.PI);
				items.bow = sprite('bow');
				const tridentTex = imageTexture(mc.trident, true);
				items.trident = tridentModel(tridentTex);
				items.trident_blue = tridentModel(tridentTex);
				items.shield = shieldModel(imageTexture(mc.shield, true));
				items.dagger = spriteItem(DAGGER_ART, DAGGER_GRIP, true, 0.8);
				items.mug = blockItem(MUG_ART, MUG_GRIP, MUG_SCALE, MUG_DEPTH);
				items.phone = spriteItem(PHONE_ART, PHONE_GRIP, false, 0.42, 1.2);
				const food = Object.fromEntries(FOOD.map((f, i) => [f, spriteItem(artFromImage(foodImgs[i]), [8, 12], false, 0.55)])) as WarAssets['food'];
				items.chicken = food.cooked_chicken;
				items.bread = food.bread;
				items.totem = sprite('totem_of_undying', false);
				setAssets({
					skins,
					items,
					logo: imageTexture(logo, false),
					letters: imageTexture(letters, false),
					hwLogoImg: logo,
					totem: sprite('totem_of_undying', false),
					arrow: sprite('arrow'),
					pearl: mc.ender_pearl,
					gust: gustImgs.slice(0, GUST.length).map((im) => imageTexture(im, true)),
					smallGust: gustImgs.slice(GUST.length).map((im) => imageTexture(im, true)),
					windCharge: spriteItem(artFromImage(mc.wind_charge), [8, 8], false),
					atlas: buildAtlas(blockImg),
					portalTex: animTex(ANIM_TEX.indexOf('nether_portal')),
					fireTex: animTex(ANIM_TEX.indexOf('campfire_fire')),
					moon: imageTexture(envImgs[0], true),
					sun: imageTexture(envImgs[1], true),
					clouds: imageTexture(envImgs[2], true),
					flake: flakeTexture(),
					snowTex: imageTexture(blockImg.snow, true),
					ftLogo: pixelLogo(ftLogo),
					horses: Object.fromEntries(HORSE_COATS.map((c, i) => [c, imageTexture(horseImgs[i], true)])) as WarAssets['horses'],
					food,
				});
			})
			.catch((err) => cancelRender(err));
	}, [cancelRender, extra]);

	useEffect(() => {
		if (assets) continueRender(handle);
	}, [assets, continueRender, handle]);

	return assets;
};
