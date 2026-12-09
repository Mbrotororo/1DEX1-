import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Title} from './config';
import {titleTexture} from './textures';
import {easeIn} from './timeline';

// Табличка с титулом над головой: выпрыгивает, покачивается, исчезает.
const backOut = (x: number) => {
	const k = Math.min(1, Math.max(0, x)) - 1;
	return 1 + 2.4 * k * k * k + 1.4 * k * k;
};

export const TitleCard: React.FC<{
	title: Title;
	t: number;
	from: number; // сек
	to: number;
	position: [number, number, number];
	quaternion: THREE.Quaternion;
	width?: number;
}> = ({title, t, from, to, position, quaternion, width = 1.9}) => {
	const {texture, aspect} = useMemo(() => titleTexture(title), [title]);
	if (t < from || t > to + 0.3) return null;
	const inK = backOut((t - from) / 0.4);
	const outK = 1 - easeIn((t - to) / 0.3);
	const s = Math.max(0, inK * outK);
	const bob = Math.sin((t - from) * 2.6) * 0.05;
	const rise = (1 - Math.min(1, (t - from) / 0.4)) * -0.25;
	return (
		<group position={[position[0], position[1] + bob + rise, position[2]]} quaternion={quaternion} scale={s}>
			<mesh renderOrder={30} rotation={[0, 0, Math.sin((t - from) * 1.7) * 0.03]}>
				<planeGeometry args={[width, width / aspect]} />
				<meshBasicMaterial map={texture} transparent depthWrite={false} toneMapped={false} fog={false} />
			</mesh>
		</group>
	);
};
