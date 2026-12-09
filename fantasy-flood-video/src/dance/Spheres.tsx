import React, {useMemo} from 'react';
import * as THREE from 'three';
import {mulberry32} from '../lib/rng';
import {PC_POS, PC_SIZE} from './Pc';
import {SPHERE_COUNT, sphereGeometry, sphereMaterials} from './sphereModels';
import {radialTexture} from './textures';
import {PC_FROM, PC_TO, easeOut, kickPulse} from './timeline';

// Сферы с картинки (I–V) — воксельные головы (src/dance/sphereModels.ts):
// ядро и внешний слой из отдельных кубиков, жилы II–IV светятся.
// Всё время парят вокруг сцены, а пока стоит ПК — кружат вокруг него хороводом.

type SphereMats = ReturnType<typeof sphereMaterials>;

const SphereHead: React.FC<{
	kind: number;
	mats: SphereMats;
	glowTex: THREE.Texture;
	position: [number, number, number];
	rotation: [number, number, number];
	size: number;
	glow: number;
}> = ({kind, mats, glowTex, position, rotation, size, glow}) => (
	<group position={position}>
		<mesh scale={size * 3.2} renderOrder={1}>
			<planeGeometry args={[1, 1]} />
			<meshBasicMaterial
				map={glowTex}
				color={mats.glow}
				transparent
				opacity={(mats.glowI > 0 ? 0.55 : 0.3) * glow}
				blending={THREE.AdditiveBlending}
				depthWrite={false}
				fog={false}
			/>
		</mesh>
		<mesh geometry={sphereGeometry(kind)} material={mats.list} rotation={rotation} scale={size} />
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
		[-7.1, 1.7, -1.7],
		[7.3, 2.0, -2.1],
	];
	return spots.map((p, i) => ({
		p,
		kind: i % SPHERE_COUNT,
		size: 0.42 + rnd() * 0.32,
		ph: rnd() * Math.PI * 2,
		spin: [(rnd() - 0.5) * 1.6, 0.4 + rnd() * 0.9, (rnd() - 0.5) * 1.2] as [number, number, number],
	}));
})();

// кольцо хоровода наклонено: спереди сферы проходят над крышей ПК, сзади — за ним,
// чтобы не закрывать стекло
const ORBIT_R = 3.8;
const ORBIT_SQUASH = 0.92; // кольцо чуть сплюснуто по глубине
const ORBIT_TILT = 3.2;
const ORBIT_CLEAR = 6.4; // радиус, ближе которого парящие сферы не подходят к хороводу

export const Spheres: React.FC<{t: number}> = ({t}) => {
	const glowTex = useMemo(() => radialTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)', 64, 0.2), []);
	const mats = useMemo(() => Array.from({length: SPHERE_COUNT}, (_, i) => sphereMaterials(i)), []);
	const k = kickPulse(t);
	// жилы вспыхивают на бочку
	for (const m of mats) m.vein.emissiveIntensity = m.glowI * (1 + k * 0.8);

	// хоровод вокруг ПК
	const orbitOn = t >= PC_FROM + 1.3 && t < PC_TO;
	const orbitK = orbitOn ? easeOut((t - PC_FROM - 1.3) / 0.6) * (1 - easeOut((t - PC_TO + 0.35) / 0.35)) : 0;
	const center = new THREE.Vector3(PC_POS.x, PC_POS.y + PC_SIZE[1] * 0.55, PC_POS.z);

	return (
		<group>
			{FLOATERS.map((f, i) => {
				const bob = Math.sin(t * 1.2 + f.ph) * 0.25;
				let x = f.p[0] + Math.sin(t * 0.4 + f.ph) * 0.3;
				let y = f.p[1] + bob;
				let z = f.p[2];
				// во время ПК парящие сферы рядом с хороводом отходят наружу и чуть вверх,
				// чтобы не пересекаться с кружащими сферами
				if (orbitK > 0) {
					const dx = x - center.x;
					const dz = (z - center.z) / ORBIT_SQUASH;
					const d = Math.hypot(dx, dz);
					if (d < ORBIT_CLEAR && Math.abs(y - center.y) < ORBIT_TILT + 1) {
						const push = (ORBIT_CLEAR - d) * orbitK;
						x += (dx / d) * push;
						z += (dz / d) * push * ORBIT_SQUASH;
						y += 0.5 * orbitK;
					}
				}
				return (
					<SphereHead
						key={i}
						kind={f.kind}
						mats={mats[f.kind]}
						glowTex={glowTex}
						position={[x, y, z]}
						rotation={[t * f.spin[0] + f.ph, t * f.spin[1], t * f.spin[2]]}
						size={f.size * (1 + k * 0.06)}
						glow={0.8 + k * 0.6}
					/>
				);
			})}
			{orbitK > 0
				? Array.from({length: SPHERE_COUNT}, (_, i) => {
						const a = (t - PC_FROM) * 0.9 + (i / SPHERE_COUNT) * Math.PI * 2;
						const r = ORBIT_R * orbitK;
						return (
							<SphereHead
								key={`orbit${i}`}
								kind={i}
								mats={mats[i]}
								glowTex={glowTex}
								position={[center.x + Math.cos(a) * r, center.y + Math.sin(a) * ORBIT_TILT * orbitK, center.z + Math.sin(a) * r * ORBIT_SQUASH]}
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
