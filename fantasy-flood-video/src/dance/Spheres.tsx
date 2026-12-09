import React, {useMemo} from 'react';
import * as THREE from 'three';
import {mulberry32} from '../lib/rng';
import {PC_POS, PC_SIZE} from './Pc';
import {SPHERE_COUNT, radialTexture, sphereTextures} from './textures';
import {PC_FROM, PC_TO, easeOut, kickPulse} from './timeline';

// Сферы с картинки (I–V) — кубы-головы с объёмным внешним слоем.
// Всё время парят вокруг сцены, а пока стоит ПК — кружат вокруг него хороводом.

type SphereMats = {inner: THREE.Material; outer: THREE.Material; glow: string};

const SphereHead: React.FC<{
	mats: SphereMats;
	glowTex: THREE.Texture;
	position: [number, number, number];
	rotation: [number, number, number];
	size: number;
	glow: number;
}> = ({mats, glowTex, position, rotation, size, glow}) => (
	<group position={position}>
		<mesh scale={size * 3.2} renderOrder={1}>
			<planeGeometry args={[1, 1]} />
			<meshBasicMaterial
				map={glowTex}
				color={mats.glow}
				transparent
				opacity={0.5 * glow}
				blending={THREE.AdditiveBlending}
				depthWrite={false}
				fog={false}
			/>
		</mesh>
		<group rotation={rotation} scale={size}>
			<mesh material={mats.inner}>
				<boxGeometry args={[1, 1, 1]} />
			</mesh>
			<mesh material={mats.outer} scale={1.125}>
				<boxGeometry args={[1, 1, 1]} />
			</mesh>
		</group>
	</group>
);

const FLOATERS = (() => {
	const rnd = mulberry32(2026);
	const spots: [number, number, number][] = [
		[-5.2, 3.6, -4.5],
		[5.4, 4.1, -4.8],
		[-3.6, 5.8, -7.5],
		[3.9, 6.2, -7.2],
		[-8.8, 2.6, -7.5],
		[9.2, 3.0, -8.2],
		[-2.6, 3.9, -3.4],
		[2.8, 3.5, -3.1],
		[-6.6, 6.6, -10.5],
		[6.8, 7.0, -11],
		[-6.2, 1.6, -1.2],
		[6.4, 1.9, -1.6],
	];
	return spots.map((p, i) => ({
		p,
		kind: i % SPHERE_COUNT,
		size: 0.42 + rnd() * 0.32,
		ph: rnd() * Math.PI * 2,
		spin: [(rnd() - 0.5) * 1.6, 0.4 + rnd() * 0.9, (rnd() - 0.5) * 1.2] as [number, number, number],
	}));
})();

export const Spheres: React.FC<{t: number}> = ({t}) => {
	const tex = useMemo(() => sphereTextures(), []);
	const glowTex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)', 64, 0.2), []);
	const mats = useMemo<SphereMats[]>(
		() =>
			tex.map((s) => ({
				inner: new THREE.MeshLambertMaterial({map: s.inner}),
				outer: new THREE.MeshLambertMaterial({map: s.outer, alphaTest: 0.5, side: THREE.DoubleSide}),
				glow: s.glow,
			})),
		[tex],
	);
	const k = kickPulse(t);

	// хоровод вокруг ПК
	const orbitOn = t >= PC_FROM + 1.3 && t < PC_TO;
	const orbitK = orbitOn ? easeOut((t - PC_FROM - 1.3) / 0.6) * (1 - easeOut((t - PC_TO + 0.35) / 0.35)) : 0;
	const center = new THREE.Vector3(PC_POS.x, PC_POS.y + PC_SIZE[1] * 0.55, PC_POS.z);

	return (
		<group>
			{FLOATERS.map((f, i) => {
				const bob = Math.sin(t * 1.2 + f.ph) * 0.25;
				// во время ПК парящие сферы поднимаются выше, чтобы не мешать хороводу
				return (
					<SphereHead
						key={i}
						mats={mats[f.kind]}
						glowTex={glowTex}
						position={[f.p[0] + Math.sin(t * 0.4 + f.ph) * 0.3, f.p[1] + bob, f.p[2]]}
						rotation={[t * f.spin[0] + f.ph, t * f.spin[1], t * f.spin[2]]}
						size={f.size * (1 + k * 0.06)}
						glow={0.8 + k * 0.6}
					/>
				);
			})}
			{orbitK > 0
				? Array.from({length: SPHERE_COUNT}, (_, i) => {
						const a = (t - PC_FROM) * 0.9 + (i / SPHERE_COUNT) * Math.PI * 2;
						const r = 3.2 * orbitK;
						return (
							<SphereHead
								key={`orbit${i}`}
								mats={mats[i]}
								glowTex={glowTex}
								position={[center.x + Math.cos(a) * r, center.y + Math.sin(a * 2) * 0.5, center.z + Math.sin(a) * r * 0.75]}
								rotation={[t * 0.8 + i, t * 1.3, 0]}
								size={0.75 * orbitK}
								glow={1 + k}
							/>
						);
					})
				: null}
		</group>
	);
};
