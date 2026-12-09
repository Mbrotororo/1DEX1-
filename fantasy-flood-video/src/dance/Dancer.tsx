import React, {useMemo} from 'react';
import * as THREE from 'three';
import {PLAYER_SCALE, skinBox} from '../scene/Player';
import type {Pose} from './moves';

// Танцор Minecraft: ноги отдельно, корпус (тело, голова, руки) вращается
// вокруг таза. Размеры внутри — в пикселях скина.

type Part = {
	geo: THREE.BufferGeometry;
	over: THREE.BufferGeometry;
	size: [number, number, number];
};

const makeParts = (slim: boolean) => {
	const aw = slim ? 3 : 4;
	const part = (w: number, h: number, d: number, u: number, v: number, ou: number, ov: number): Part => ({
		geo: skinBox(w, h, d, u, v),
		over: skinBox(w, h, d, ou, ov, w >= 8 && h >= 8 && d >= 8 ? 0.5 : 0.26),
		size: [w, h, d],
	});
	return {
		aw,
		head: part(8, 8, 8, 0, 0, 32, 0),
		body: part(8, 12, 4, 16, 16, 16, 32),
		armR: part(aw, 12, 4, 40, 16, 40, 32),
		armL: part(aw, 12, 4, 32, 48, 48, 48),
		legR: part(4, 12, 4, 0, 16, 0, 32),
		legL: part(4, 12, 4, 16, 48, 0, 48),
	};
};

const OUTLINE_PX = 0.85;

const Piece: React.FC<{
	part: Part;
	base: THREE.Material;
	over: THREE.Material;
	outline: THREE.Material | null;
	position: [number, number, number];
}> = ({part, base, over, outline, position}) => {
	const [w, h, d] = part.size;
	return (
		<group position={position}>
			<mesh geometry={part.geo} material={base} />
			<mesh geometry={part.over} material={over} />
			{outline ? (
				<mesh
					geometry={part.geo}
					material={outline}
					scale={[(w + OUTLINE_PX * 2) / w, (h + OUTLINE_PX * 2) / h, (d + OUTLINE_PX * 2) / d]}
				/>
			) : null}
		</group>
	);
};

// Новогодняя шапка из кубиков, «висит» на голове и чуть отстаёт при движении
const SantaHat: React.FC<{sway: number; outline: THREE.Material | null}> = ({sway, outline}) => {
	const red = useMemo(() => new THREE.MeshLambertMaterial({color: '#d4202c'}), []);
	const redDark = useMemo(() => new THREE.MeshLambertMaterial({color: '#a5141f'}), []);
	const white = useMemo(() => new THREE.MeshLambertMaterial({color: '#f6f6f6'}), []);
	const box = (args: [number, number, number], pos: [number, number, number], mat: THREE.Material, key: string) => (
		<group key={key} position={pos}>
			<mesh material={mat}>
				<boxGeometry args={args} />
			</mesh>
			{outline ? (
				<mesh material={outline} scale={[1 + 1.4 / args[0], 1 + 1.4 / args[1], 1 + 1.4 / args[2]]}>
					<boxGeometry args={args} />
				</mesh>
			) : null}
		</group>
	);
	return (
		<group position={[0, 8.1, 0]}>
			{box([9.4, 2, 9.4], [0, 0.6, 0], white, 'brim')}
			<group position={[0, 1.6, 0]} rotation={[-0.35 + sway * 0.25, 0, 0.12 + sway * 0.4]}>
				{box([7.6, 2.4, 7.6], [0, 1.2, 0], red, 'a')}
				<group position={[0, 2.4, -0.4]} rotation={[-0.35, 0, 0.18 + sway * 0.3]}>
					{box([5.8, 2.4, 5.8], [0, 1.2, 0], red, 'b')}
					<group position={[0, 2.4, -0.4]} rotation={[-0.45, 0, 0.25 + sway * 0.3]}>
						{box([4, 2.2, 4], [0, 1.1, 0], redDark, 'c')}
						<group position={[0, 2.2, -0.3]} rotation={[-0.6, 0, 0.3]}>
							{box([2.6, 2, 2.6], [0, 1, 0], redDark, 'd')}
							{box([3, 3, 3], [0, 3, -0.4], white, 'pom')}
						</group>
					</group>
				</group>
			</group>
		</group>
	);
};

export const Dancer: React.FC<{
	skin: THREE.Texture;
	slim: boolean;
	pose: Pose;
	position: [number, number, number];
	scale?: number;
	squash?: number;
	// 0..1 — неоновая обводка
	glow?: number;
	glowColor?: string;
	hat?: boolean;
	hatSway?: number;
}> = ({skin, slim, pose, position, scale = 1, squash = 1, glow = 0, glowColor = '#b45cff', hat = true, hatSway = 0}) => {
	const parts = useMemo(() => makeParts(slim), [slim]);
	const base = useMemo(() => new THREE.MeshLambertMaterial({map: skin}), [skin]);
	const over = useMemo(
		() => new THREE.MeshLambertMaterial({map: skin, alphaTest: 0.5, side: THREE.DoubleSide}),
		[skin],
	);
	const outlineMat = useMemo(
		() =>
			new THREE.MeshBasicMaterial({
				color: glowColor,
				side: THREE.BackSide,
				transparent: true,
				blending: THREE.AdditiveBlending,
				depthWrite: false,
				fog: false,
			}),
		[glowColor],
	);
	outlineMat.opacity = glow;
	const outline = glow > 0.01 ? outlineMat : null;

	const k = PLAYER_SCALE * scale;
	const armX = 4 + parts.aw / 2;
	const p = pose;

	return (
		<group
			position={[position[0] + p.x, position[1] + p.y, position[2] + p.z]}
			rotation={[0, p.yaw, 0]}
			scale={[k, k * squash, k]}
		>
			{/* ноги */}
			<group position={[-1.99, 12, 0]} rotation={[-p.lRf, 0, -p.lRo]}>
				<Piece part={parts.legR} base={base} over={over} outline={outline} position={[0, -6, 0]} />
			</group>
			<group position={[1.99, 12, 0]} rotation={[-p.lLf, 0, p.lLo]}>
				<Piece part={parts.legL} base={base} over={over} outline={outline} position={[0, -6, 0]} />
			</group>
			{/* корпус */}
			<group position={[0, 12, 0]} rotation={[p.lean, p.twist, p.roll, 'YXZ']}>
				<Piece part={parts.body} base={base} over={over} outline={outline} position={[0, 6, 0]} />
				<group position={[0, 12, 0]} rotation={[p.hp, p.hy, p.hr, 'YXZ']}>
					<Piece part={parts.head} base={base} over={over} outline={outline} position={[0, 4, 0]} />
					{hat ? <SantaHat sway={hatSway} outline={outline} /> : null}
				</group>
				<group position={[-armX, 10, 0]} rotation={[-p.aRf, 0, -p.aRo]}>
					<Piece part={parts.armR} base={base} over={over} outline={outline} position={[0, -4, 0]} />
				</group>
				<group position={[armX, 10, 0]} rotation={[-p.aLf, 0, p.aLo]}>
					<Piece part={parts.armL} base={base} over={over} outline={outline} position={[0, -4, 0]} />
				</group>
			</group>
		</group>
	);
};

// Высота макушки над полом (блоки) — для титула над головой
export const DANCER_TOP = 32 * PLAYER_SCALE;
