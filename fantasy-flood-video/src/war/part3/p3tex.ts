import {useEffect, useState} from 'react';
import * as THREE from 'three';
import {staticFile, useDelayRender} from 'remotion';
import {imageTexture} from '../../lib/textures';

// Текстуры игры только для третьей части: якорь возрождения (5 ступеней заряда),
// ТНТ, колокол, подвал бара. Лежат в public/war/mc (npm run war:textures), в репозиторий не кладутся.
const FILES = [
	'block/respawn_anchor_top',
	'block/respawn_anchor_top_off',
	'block/respawn_anchor_bottom',
	'block/respawn_anchor_side0',
	'block/respawn_anchor_side1',
	'block/respawn_anchor_side2',
	'block/respawn_anchor_side3',
	'block/respawn_anchor_side4',
	'block/tnt_side',
	'block/tnt_top',
	'block/tnt_bottom',
	'block/glowstone',
	'block/obsidian',
	'block/crying_obsidian',
	'block/spruce_log',
	'block/stone_bricks',
	'block/stone',
	'block/dark_oak_planks',
	'entity/bell_body',
	// подвал бара: сундук, люк, лестница, стены
	'entity/chest_normal',
	'block/oak_trapdoor',
	'block/ladder',
	'block/cobblestone',
	'block/mossy_cobblestone',
	'block/oak_planks',
	'block/torch',
] as const;
export type P3TexName = (typeof FILES)[number];
export type P3Tex = Record<P3TexName, THREE.Texture>;

let loaded: P3Tex | null = null;
// уже загруженные текстуры (или null — тогда эффекты рисуются цветом)
export const p3tex = () => loaded;

const load = (src: string) =>
	new Promise<HTMLImageElement>((ok, fail) => {
		const im = new Image();
		im.onload = () => ok(im);
		im.onerror = () => fail(new Error(`не загрузилось: ${src}`));
		im.src = src;
	});

export const useP3Tex = () => {
	const {delayRender, continueRender, cancelRender} = useDelayRender();
	const [handle] = useState(() => delayRender('Текстуры третьей части'));
	const [tex, setTex] = useState<P3Tex | null>(loaded);
	useEffect(() => {
		if (loaded) {
			continueRender(handle);
			return;
		}
		Promise.all(FILES.map((f) => load(staticFile(`war/mc/${f}.png`))))
			.then((imgs) => {
				const out = Object.fromEntries(FILES.map((f, i) => [f, imageTexture(imgs[i], true)])) as P3Tex;
				const top = out['block/respawn_anchor_top'];
				top.wrapT = THREE.RepeatWrapping;
				loaded = out;
				setTex(out);
				continueRender(handle);
			})
			.catch((e) => cancelRender(e));
	}, [cancelRender, continueRender, handle]);
	return tex;
};
