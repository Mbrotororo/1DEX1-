import React, {useMemo} from 'react';
import * as THREE from 'three';
import {radialTexture} from './textures';
import {PC_FROM, PC_TO, easeOut, kickPulse} from './timeline';

// Игровой ПК по фото: алюминиевая рама, стеклянные стенки, голубой неон,
// вентиляторы с подсветкой, видеокарта, СВО с экранчиком (на нём логотип HW).
// Начало координат — центр дна корпуса.

export const PC_POS = new THREE.Vector3(0, 2.75, -8.6);
export const PC_SCALE = 1.12;
export const PC_SIZE: [number, number, number] = [3.4, 3.9, 3.3]; // ширина, высота, глубина

const NEON = '#43e4ff';

const Box: React.FC<{
	size: [number, number, number];
	pos: [number, number, number];
	mat: THREE.Material;
	rot?: [number, number, number];
}> = ({size, pos, mat, rot}) => (
	<mesh position={pos} rotation={rot} material={mat}>
		<boxGeometry args={size} />
	</mesh>
);

const Fan: React.FC<{t: number; speed: number; mats: Record<string, THREE.Material>; r?: number}> = ({t, speed, mats, r = 0.5}) => (
	<group>
		{/* рамка вентилятора */}
		<Box size={[r * 2.15, r * 2.15, 0.12]} pos={[0, 0, -0.02]} mat={mats.dark} />
		{/* светящееся кольцо */}
		<mesh material={mats.neon} position={[0, 0, 0.05]}>
			<torusGeometry args={[r * 0.9, 0.045, 8, 40]} />
		</mesh>
		{/* лопасти */}
		<group rotation={[0, 0, t * speed]} position={[0, 0, 0.06]}>
			<mesh material={mats.hub}>
				<cylinderGeometry args={[r * 0.22, r * 0.22, 0.08, 16]} />
			</mesh>
			{Array.from({length: 7}, (_, i) => (
				<group key={i} rotation={[0, 0, (i / 7) * Math.PI * 2]}>
					<mesh position={[r * 0.5, 0, 0]} rotation={[0.5, 0, 0.25]} material={mats.blade}>
						<boxGeometry args={[r * 0.6, r * 0.24, 0.02]} />
					</mesh>
				</group>
			))}
		</group>
	</group>
);

// Насколько ПК виден: появляется в конце сборки из кубиков
export const pcAppear = (t: number, showAt: number) => {
	if (t < PC_FROM + showAt - 0.05 || t >= PC_TO) return 0;
	return easeOut((t - PC_FROM - showAt + 0.05) / 0.35);
};

export const Pc: React.FC<{t: number; screen: THREE.Texture; showAt: number}> = ({t, screen, showAt}) => {
	const mats = useMemo(
		() => ({
			frame: new THREE.MeshLambertMaterial({color: '#c9c8dc', emissive: '#2a2a3a'}),
			rock: new THREE.MeshLambertMaterial({color: '#2a3a4c'}),
			snow: new THREE.MeshLambertMaterial({color: '#e8f3fa'}),
			frameDark: new THREE.MeshLambertMaterial({color: '#9897ae', emissive: '#1c1c28'}),
			dark: new THREE.MeshLambertMaterial({color: '#14171e'}),
			board: new THREE.MeshLambertMaterial({color: '#1a2130'}),
			gpu: new THREE.MeshLambertMaterial({color: '#191b21'}),
			silver: new THREE.MeshLambertMaterial({color: '#9ea6b8'}),
			hub: new THREE.MeshLambertMaterial({color: '#2a2f3a'}),
			blade: new THREE.MeshLambertMaterial({color: '#1d2b3a', transparent: true, opacity: 0.9}),
			neon: new THREE.MeshBasicMaterial({color: NEON, toneMapped: false}),
			pink: new THREE.MeshBasicMaterial({color: '#ff4fd8', toneMapped: false}),
			glass: new THREE.MeshLambertMaterial({color: '#bfe8ff', transparent: true, opacity: 0.12, depthWrite: false}),
			screen: new THREE.MeshBasicMaterial({map: screen, toneMapped: false}),
			screenBg: new THREE.MeshBasicMaterial({color: '#3a1006', toneMapped: false}),
		}),
		[screen],
	);
	const glow = useMemo(() => radialTexture('rgba(80,220,255,1)', 'rgba(40,160,255,0)', 128, 0.25), []);
	const appear = pcAppear(t, showAt);
	if (appear <= 0) return null;

	const [W, H, D] = PC_SIZE;
	const e = 0.2; // толщина рамы
	const k = kickPulse(t);
	(mats.neon as THREE.MeshBasicMaterial).color.set(NEON).multiplyScalar(1 + k * 0.5);
	const flash = Math.max(0, 1 - (t - PC_FROM - showAt) / 0.5);
	const scale = PC_SCALE * (0.85 + 0.15 * appear);
	const yaw = -0.5 + Math.sin((t - PC_FROM) * 0.4) * 0.3;

	const edges: [number, number, number, number, number, number][] = [];
	for (const sx of [-1, 1])
		for (const sz of [-1, 1]) edges.push([sx * (W / 2 - e / 2), H / 2, sz * (D / 2 - e / 2), e, H, e]);
	for (const sy of [0, 1])
		for (const sz of [-1, 1]) edges.push([0, sy * (H - e) + e / 2, sz * (D / 2 - e / 2), W, e, e]);
	for (const sy of [0, 1])
		for (const sx of [-1, 1]) edges.push([sx * (W / 2 - e / 2), sy * (H - e) + e / 2, 0, e, e, D]);

	return (
		<group position={PC_POS} rotation={[0, yaw, 0]} scale={scale}>
			{/* подставка: скала со снегом, как на фото */}
			<Box size={[W + 1.2, PC_POS.y / PC_SCALE, D + 1.2]} pos={[0, -PC_POS.y / PC_SCALE / 2, 0]} mat={mats.rock} />
			<Box size={[W + 1.35, 0.22, D + 1.35]} pos={[0, -0.1, 0]} mat={mats.snow} />
			{/* рама */}
			{edges.map((b, i) => (
				<Box key={i} size={[b[3], b[4], b[5]]} pos={[b[0], b[1], b[2]]} mat={i < 4 ? mats.frame : mats.frameDark} />
			))}
			{/* ножки */}
			{[-1, 1].map((sx) =>
				[-1, 1].map((sz) => <Box key={`${sx}${sz}`} size={[0.3, 0.12, 0.3]} pos={[sx * (W / 2 - 0.3), -0.06, sz * (D / 2 - 0.3)]} mat={mats.dark} />),
			)}
			{/* задняя стенка с материнской платой */}
			<Box size={[W - e * 2, H - e * 2, 0.08]} pos={[0, H / 2, -D / 2 + 0.18]} mat={mats.board} />
			{/* дно и верх */}
			<Box size={[W - e, 0.06, D - e]} pos={[0, e, 0]} mat={mats.dark} />
			<Box size={[W - e, 0.06, D - e]} pos={[0, H - e, 0]} mat={mats.dark} />

			{/* видеокарта */}
			<group position={[-0.1, 1.35, -0.25]}>
				<Box size={[2.5, 0.42, 1.25]} pos={[0, 0, 0]} mat={mats.gpu} />
				<Box size={[2.5, 0.06, 1.27]} pos={[0, 0.2, 0]} mat={mats.silver} />
				<Box size={[2.2, 0.03, 0.05]} pos={[0, -0.05, 0.64]} mat={mats.neon} />
				{[-0.75, 0.15].map((x) => (
					<group key={x} position={[x, -0.23, 0]} rotation={[Math.PI / 2, 0, 0]}>
						<Fan t={t} speed={14} mats={mats} r={0.36} />
					</group>
				))}
			</group>

			{/* процессорный блок с экраном */}
			<group position={[0.15, 2.55, -D / 2 + 0.45]}>
				<Box size={[0.95, 0.75, 0.35]} pos={[0, 0, 0]} mat={mats.dark} />
				<Box size={[0.86, 0.62, 0.02]} pos={[0, 0, 0.18]} mat={mats.screenBg} />
				<mesh position={[0, 0, 0.195]} material={mats.screen}>
					<planeGeometry args={[0.78, 0.6]} />
				</mesh>
				{/* трубки к радиатору */}
				<mesh position={[0.7, 0.25, 0.05]} rotation={[0, 0, -1.1]} material={mats.dark}>
					<cylinderGeometry args={[0.06, 0.06, 1.2, 8]} />
				</mesh>
				<mesh position={[0.7, -0.05, 0.12]} rotation={[0, 0, -1.25]} material={mats.dark}>
					<cylinderGeometry args={[0.06, 0.06, 1.25, 8]} />
				</mesh>
			</group>

			{/* оперативка с подсветкой */}
			{[-0.75, -0.6, -0.45, -0.3].map((x, i) => (
				<group key={x} position={[x, 2.6, -D / 2 + 0.32]}>
					<Box size={[0.08, 0.75, 0.22]} pos={[0, 0, 0]} mat={mats.gpu} />
					<Box size={[0.09, 0.08, 0.23]} pos={[0, 0.4, 0]} mat={i % 2 ? mats.pink : mats.neon} />
				</group>
			))}

			{/* три вентилятора справа */}
			{[0.85, 1.95, 3.05].map((y) => (
				<group key={y} position={[W / 2 - 0.08, y, 0.1]} rotation={[0, Math.PI / 2, 0]}>
					<Fan t={t} speed={9} mats={mats} r={0.5} />
				</group>
			))}
			{/* три вентилятора снизу */}
			{[-0.95, 0, 0.95].map((x) => (
				<group key={x} position={[x, e + 0.1, 0.25]} rotation={[-Math.PI / 2, 0, 0]}>
					<Fan t={t} speed={11} mats={mats} r={0.42} />
				</group>
			))}

			{/* неоновые полосы по передней раме */}
			<Box size={[0.05, H - 0.6, 0.05]} pos={[-W / 2 + 0.28, H / 2, D / 2 - 0.3]} mat={mats.neon} />
			<Box size={[0.05, H - 0.6, 0.05]} pos={[W / 2 - 0.28, H / 2, D / 2 - 0.3]} mat={mats.neon} />
			<Box size={[W - 0.6, 0.05, 0.05]} pos={[0, H - 0.3, D / 2 - 0.3]} mat={mats.neon} />
			<Box size={[W - 0.6, 0.05, 0.05]} pos={[0, 0.32, D / 2 - 0.3]} mat={mats.neon} />
			<Box size={[0.05, 0.05, D - 0.6]} pos={[-W / 2 + 0.28, H - 0.3, 0]} mat={mats.neon} />
			<Box size={[0.05, 0.05, D - 0.6]} pos={[-W / 2 + 0.28, 0.32, 0]} mat={mats.neon} />

			{/* внутренняя неоновая рамка вокруг платы и по правой стенке, как на фото */}
			<Box size={[0.06, H - 0.9, 0.06]} pos={[-W / 2 + 0.45, H / 2, -D / 2 + 0.3]} mat={mats.neon} />
			<Box size={[0.06, H - 0.9, 0.06]} pos={[W / 2 - 0.45, H / 2, -D / 2 + 0.3]} mat={mats.neon} />
			<Box size={[W - 0.9, 0.06, 0.06]} pos={[0, H - 0.45, -D / 2 + 0.3]} mat={mats.neon} />
			<Box size={[W - 0.9, 0.06, 0.06]} pos={[0, 0.45, -D / 2 + 0.3]} mat={mats.neon} />
			<Box size={[0.06, H - 0.6, 0.06]} pos={[W / 2 - 0.12, H / 2, D / 2 - 0.25]} mat={mats.neon} />
			<Box size={[0.06, H - 0.6, 0.06]} pos={[W / 2 - 0.12, H / 2, -D / 2 + 0.25]} mat={mats.neon} />
			<Box size={[0.06, 0.06, D - 0.5]} pos={[W / 2 - 0.12, H - 0.3, 0]} mat={mats.neon} />
			<Box size={[0.06, 0.06, D - 0.5]} pos={[W / 2 - 0.12, 0.3, 0]} mat={mats.neon} />

			{/* стекло спереди и слева + блик */}
			<mesh position={[0.2, H / 2, D / 2 + 0.01]} rotation={[0, 0, -0.5]}>
				<planeGeometry args={[0.5, H * 1.05]} />
				<meshBasicMaterial color="#ffffff" transparent opacity={0.09} depthWrite={false} />
			</mesh>
			<mesh position={[-0.55, H / 2, D / 2 + 0.01]} rotation={[0, 0, -0.5]}>
				<planeGeometry args={[0.18, H * 1.05]} />
				<meshBasicMaterial color="#ffffff" transparent opacity={0.07} depthWrite={false} />
			</mesh>
			<Box size={[W - e * 2, H - e * 2, 0.03]} pos={[0, H / 2, D / 2 - 0.05]} mat={mats.glass} />
			<Box size={[0.03, H - e * 2, D - e * 2]} pos={[-W / 2 + 0.05, H / 2, 0]} mat={mats.glass} />

			{/* свечение изнутри и вспышка при появлении */}
			<mesh position={[0, H / 2, 0]}>
				<planeGeometry args={[W * 2.6, H * 2.2]} />
				<meshBasicMaterial
					map={glow}
					transparent
					opacity={0.45 + k * 0.25 + flash * 1.2}
					blending={THREE.AdditiveBlending}
					depthWrite={false}
					fog={false}
				/>
			</mesh>
			<pointLight position={[0, H / 2, 0.6]} color={NEON} intensity={(4 + k * 1.5 + flash * 6) * appear} distance={9} decay={1} />
			<pointLight position={[0, H * 0.7, D * 1.6]} color="#dfefff" intensity={2.4 * appear} distance={10} decay={1} />
		</group>
	);
};

export const pcVisibleWindow = {from: PC_FROM, to: PC_TO};
