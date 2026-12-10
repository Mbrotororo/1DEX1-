import React, {useMemo} from 'react';
import * as THREE from 'three';
import {pcTextures, radialTexture} from './textures';
import {PC_FROM, PC_TO, easeOut, kickPulse} from './timeline';

// Игровой ПК по фото: алюминиевая рама с фасками и винтами, стекло спереди и
// справа, толстые голубые LED-полосы, плата с радиаторами VRM, кожухом I/O,
// RGB-оперативкой и M.2, видеокарта с рёбрами и подсветкой, СВО с экранчиком
// (на нём логотип HW) и оплётёнными трубками к радиатору справа, вентиляторы
// с подсветкой, сотовая решётка, кабели в оплётке и резиновые проходы.
// Начало координат — центр дна корпуса. Спереди +z, справа +x, сзади плата.

export const PC_POS = new THREE.Vector3(0, 2.75, -8.6);
export const PC_SCALE = 1.12;
export const PC_SIZE: [number, number, number] = [3.4, 3.9, 3.3]; // ширина, высота, глубина

const NEON = '#43e4ff';
const PI = Math.PI;

type Mats = ReturnType<typeof makeMats>;

const makeMats = (screen: THREE.Texture) => {
	const tex = pcTextures();
	const lambert = (color: string, extra: THREE.MeshLambertMaterialParameters = {}) => new THREE.MeshLambertMaterial({color, ...extra});
	return {
		alu: lambert('#c9c8dc', {emissive: '#2a2a3a'}),
		aluDark: lambert('#9897ae', {emissive: '#1c1c28'}),
		aluBevel: lambert('#f2f2ff', {emissive: '#4a4a5c'}),
		rock: lambert('#2a3a4c'),
		snow: lambert('#e8f3fa'),
		dark: lambert('#14171e'),
		black: lambert('#0b0d11'),
		wall: lambert('#10141b'),
		board: lambert('#ffffff', {map: tex.pcb}),
		gpu: lambert('#1a1c22'),
		gpuPlate: lambert('#2b2f39'),
		silver: lambert('#aab2c4', {emissive: '#202430'}),
		hub: lambert('#2a2f3a'),
		blade: lambert('#24384c', {transparent: true, opacity: 0.88, side: THREE.DoubleSide}),
		fanHole: lambert('#05070a'),
		screw: lambert('#55596a'),
		rubber: lambert('#07080b'),
		slot: lambert('#2e323d'),
		finsGpu: lambert('#ffffff', {map: tex.finsV(28, 1)}),
		finsRad: lambert('#ffffff', {map: tex.finsH(1, 36)}),
		finsVrm: lambert('#ffffff', {map: tex.finsV(14, 1)}),
		finsGrille: lambert('#ffffff', {map: tex.finsV(8, 1)}),
		honey: lambert('#ffffff', {map: tex.honey}),
		braidTube: lambert('#ffffff', {map: tex.braid(14, 1)}),
		braidCable: lambert('#ffffff', {map: tex.braid(10, 1)}),
		neon: new THREE.MeshBasicMaterial({color: NEON, toneMapped: false}),
		halo: new THREE.MeshBasicMaterial({color: NEON, transparent: true, opacity: 0.1, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}),
		pink: new THREE.MeshBasicMaterial({color: '#ff4fd8', toneMapped: false}),
		red: new THREE.MeshBasicMaterial({color: '#ff3030', toneMapped: false}),
		white: new THREE.MeshBasicMaterial({color: '#eaf6ff', toneMapped: false}),
		rgb: new THREE.MeshBasicMaterial({map: tex.rgb, toneMapped: false}),
		glass: lambert('#bfe8ff', {transparent: true, opacity: 0.12, depthWrite: false}),
		screen: new THREE.MeshBasicMaterial({map: screen, toneMapped: false}),
		screenBg: new THREE.MeshBasicMaterial({color: '#3a1006', toneMapped: false}),
	};
};

type V3 = [number, number, number];

const Box: React.FC<{size: V3; pos: V3; mat: THREE.Material; rot?: V3}> = ({size, pos, mat, rot}) => (
	<mesh position={pos} rotation={rot} material={mat}>
		<boxGeometry args={size} />
	</mesh>
);

// Светящаяся LED-полоса с мягким ореолом вокруг
const Led: React.FC<{size: V3; pos: V3; mats: Mats; rot?: V3}> = ({size, pos, mats, rot}) => (
	<group position={pos} rotation={rot}>
		<Box size={size} pos={[0, 0, 0]} mat={mats.neon} />
		<Box size={size.map((s) => (s < 0.3 ? s + 0.1 : s + 0.04)) as V3} pos={[0, 0, 0]} mat={mats.halo} />
	</group>
);

// Винт на раме: смотрит вдоль +z
const Screw: React.FC<{pos: V3; mats: Mats; r?: number}> = ({pos, mats, r = 0.03}) => (
	<mesh position={pos} rotation={[PI / 2, 0, 0]} material={mats.screw}>
		<cylinderGeometry args={[r, r, 0.02, 10]} />
	</mesh>
);

// Ребро рамы с фаской: профиль — квадрат e×e со срезанным внешним углом.
// Строится вдоль локальной оси Y; угол рамы — в начале координат, профиль
// уходит в −x и −z. Ориентацию и зеркалирование задаёт родительская группа.
const ChamferEdge: React.FC<{len: number; e: number; mats: Mats; mat: THREE.Material}> = ({len, e, mats, mat}) => {
	const c = e * 0.5;
	return (
		<group>
			<Box size={[e - c, len, e]} pos={[-(e + c) / 2, 0, -e / 2]} mat={mat} />
			<Box size={[c, len, e - c]} pos={[-c / 2, 0, -(e + c) / 2]} mat={mat} />
			<Box size={[c * Math.SQRT2, len, 0.02]} pos={[-c / 2, 0, -c / 2]} rot={[0, PI / 4, 0]} mat={mats.aluBevel} />
		</group>
	);
};

const Fan: React.FC<{t: number; speed: number; mats: Mats; r?: number; lite?: boolean}> = ({t, speed, mats, r = 0.5, lite}) => (
	<group>
		{/* рамка, тёмный проём и винты по углам */}
		<Box size={[r * 2.15, r * 2.15, 0.12]} pos={[0, 0, -0.02]} mat={mats.dark} />
		<mesh material={mats.fanHole} position={[0, 0, 0.042]}>
			<circleGeometry args={[r * 0.98, 32]} />
		</mesh>
		{!lite &&
			[
				[-1, -1],
				[1, -1],
				[-1, 1],
				[1, 1],
			].map(([a, b]) => <Screw key={`${a}${b}`} pos={[a * r * 0.9, b * r * 0.9, 0.045]} mats={mats} r={r * 0.055} />)}
		{/* светящиеся кольца: внешнее и вокруг втулки */}
		<mesh material={mats.neon} position={[0, 0, 0.05]}>
			<torusGeometry args={[r * 0.96, r * 0.05, 8, 48]} />
		</mesh>
		<mesh material={mats.halo} position={[0, 0, 0.05]}>
			<torusGeometry args={[r * 0.96, r * 0.16, 8, 48]} />
		</mesh>
		{!lite && (
			<mesh material={mats.neon} position={[0, 0, 0.11]}>
				<torusGeometry args={[r * 0.29, r * 0.025, 6, 32]} />
			</mesh>
		)}
		{/* втулка и изогнутые лопасти */}
		<group rotation={[0, 0, t * speed]} position={[0, 0, 0.07]}>
			<mesh material={mats.hub} rotation={[PI / 2, 0, 0]}>
				<cylinderGeometry args={[r * 0.24, r * 0.24, 0.07, 20]} />
			</mesh>
			{!lite && (
				<mesh material={mats.silver} position={[0, 0, 0.036]}>
					<circleGeometry args={[r * 0.12, 20]} />
				</mesh>
			)}
			{Array.from({length: lite ? 7 : 9}, (_, i) => (
				<group key={i} rotation={[0, 0, (i / (lite ? 7 : 9)) * PI * 2]}>
					<mesh position={[r * 0.42, 0, 0]} rotation={[0.45, 0, 0.12]} material={mats.blade}>
						<boxGeometry args={[r * 0.34, r * 0.2, 0.014]} />
					</mesh>
					{!lite && (
						<mesh position={[r * 0.72, r * 0.07, 0]} rotation={[0.45, 0, 0.42]} material={mats.blade}>
							<boxGeometry args={[r * 0.32, r * 0.22, 0.014]} />
						</mesh>
					)}
				</group>
			))}
		</group>
	</group>
);

// Трубка/кабель в оплётке по точкам
const Tube: React.FC<{points: V3[]; r: number; mat: THREE.Material}> = ({points, r, mat}) => {
	const geo = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p))), 48, r, 10, false), [points, r]);
	return <mesh geometry={geo} material={mat} />;
};

// Насколько ПК виден: появляется в конце сборки из кубиков
export const pcAppear = (t: number, showAt: number) => {
	if (t < PC_FROM + showAt - 0.05 || t >= PC_TO) return 0;
	return easeOut((t - PC_FROM - showAt + 0.05) / 0.35);
};

const [W, H, D] = PC_SIZE;
const E = 0.2; // толщина рамы
const BACK = -D / 2 + 0.22; // передняя плоскость задней стенки
const BOARD_Z = BACK + 0.04; // лицевая сторона платы

// трубки СВО: от водоблока к радиатору справа, и кабели в оплётке
const TUBE_A: V3[] = [
	[0.72, 2.72, BOARD_Z + 0.25],
	[0.95, 2.9, -0.75],
	[1.1, 3.25, -0.05],
	[1.22, 3.34, 0.42],
];
const TUBE_B: V3[] = [
	[0.72, 2.42, BOARD_Z + 0.25],
	[1.0, 2.55, -0.6],
	[1.14, 3.0, -0.08],
	[1.22, 3.3, 0.16],
];
const CABLE_GPU: V3[] = [
	[0.55, 1.58, -0.45],
	[0.85, 1.85, -0.75],
	[1.3, 1.9, -1.15],
	[1.4, 1.85, BACK + 0.02],
];
const CABLE_24: V3[] = [
	[1.28, 2.35, BOARD_Z + 0.06],
	[1.34, 2.42, BOARD_Z + 0.12],
	[1.4, 2.6, BACK + 0.03],
];

export const Pc: React.FC<{t: number; screen: THREE.Texture; showAt: number}> = ({t, screen, showAt}) => {
	const appear = pcAppear(t, showAt);
	if (appear <= 0) return null;
	const flash = Math.max(0, 1 - (t - PC_FROM - showAt) / 0.5);
	const scale = PC_SCALE * (0.85 + 0.15 * appear);
	const yaw = -0.5 + Math.sin((t - PC_FROM) * 0.4) * 0.3;
	return (
		<group position={PC_POS} rotation={[0, yaw, 0]} scale={scale}>
			<PcBody t={t} screen={screen} appear={appear} pulse={kickPulse(t)} flash={flash} standH={PC_POS.y / PC_SCALE} />
		</group>
	);
};

// Сам ПК (в своих единицах, низ корпуса в нуле); standH — высота скалы-подставки
export const PcBody: React.FC<{t: number; screen: THREE.Texture; appear: number; pulse: number; flash: number; standH: number}> = ({
	t,
	screen,
	appear,
	pulse,
	flash,
	standH,
}) => {
	const mats = useMemo(() => makeMats(screen), [screen]);
	const glow = useMemo(() => radialTexture('rgba(80,220,255,1)', 'rgba(40,160,255,0)', 128, 0.25), []);
	const k = pulse;
	mats.neon.color.set(NEON).multiplyScalar(1 + k * 0.5);
	mats.halo.opacity = 0.09 + k * 0.07;
	// RGB-оперативка «переливается»
	const rgbTex = mats.rgb.map!;
	rgbTex.wrapT = THREE.RepeatWrapping;
	rgbTex.offset.y = (t * 0.35) % 1;

	// 12 рёбер рамы: [ось, позиция угла, знаки по двум другим осям]
	const edges: {rot: V3; pos: V3; scl: V3; len: number; mat: THREE.Material}[] = [];
	for (const sx of [-1, 1])
		for (const sz of [-1, 1]) edges.push({rot: [0, 0, 0], pos: [(sx * W) / 2, H / 2, (sz * D) / 2], scl: [sx, 1, sz], len: H, mat: mats.alu});
	for (const sy of [0, 1])
		for (const sz of [-1, 1])
			edges.push({rot: [0, 0, PI / 2], pos: [0, sy * H, (sz * D) / 2], scl: [sy ? 1 : -1, 1, sz], len: W, mat: mats.aluDark});
	for (const sy of [0, 1])
		for (const sx of [-1, 1])
			edges.push({rot: [-PI / 2, 0, 0], pos: [(sx * W) / 2, sy * H, 0], scl: [sx, 1, sy ? 1 : -1], len: D, mat: mats.aluDark});

	return (
		<group>
			{/* подставка: скала со снегом, как на фото */}
			{standH > 0 ? <Box size={[W + 1.2, standH, D + 1.2]} pos={[0, -standH / 2, 0]} mat={mats.rock} /> : null}
			{standH > 0 ? <Box size={[W + 1.35, 0.22, D + 1.35]} pos={[0, -0.1, 0]} mat={mats.snow} /> : null}

			{/* рама с фасками */}
			{edges.map((ed, i) => (
				<group key={i} position={ed.pos} rotation={ed.rot}>
					<group scale={ed.scl}>
						<ChamferEdge len={ed.len} e={E} mats={mats} mat={ed.mat} />
					</group>
				</group>
			))}
			{/* винты на лицевой стороне рамы */}
			{[-1, 1].map((sx) =>
				[0.45, H / 2, H - 0.45].map((y) => <Screw key={`v${sx}${y}`} pos={[sx * (W / 2 - E * 0.55), y, D / 2 + 0.005]} mats={mats} />),
			)}
			{[-W / 4, W / 4].map((x) =>
				[E * 0.5, H - E * 0.5].map((y) => <Screw key={`h${x}${y}`} pos={[x, y, D / 2 + 0.005]} mats={mats} />),
			)}
			{/* щели-ручки сверху и табличка снизу (без надписей) */}
			{[-0.9, 0.9].map((x) => (
				<Box key={x} size={[0.42, 0.035, 0.03]} pos={[x, H - E * 0.5, D / 2 + 0.005]} mat={mats.slot} />
			))}
			<Box size={[0.6, 0.07, 0.02]} pos={[-W / 2 + 0.75, E * 0.5, D / 2 + 0.01]} mat={mats.slot} />
			{/* ножки */}
			{[-1, 1].map((sx) =>
				[-1, 1].map((sz) => <Box key={`${sx}${sz}`} size={[0.3, 0.12, 0.3]} pos={[sx * (W / 2 - 0.3), -0.06, sz * (D / 2 - 0.3)]} mat={mats.dark} />),
			)}

			{/* задняя стенка, дно и верх */}
			<Box size={[W - E * 2, H - E * 2, 0.08]} pos={[0, H / 2, BACK - 0.04]} mat={mats.wall} />
			<Box size={[W - E, 0.06, D - E]} pos={[0, E, 0]} mat={mats.dark} />
			<Box size={[W - E, 0.06, D - E]} pos={[0, H - E, 0]} mat={mats.dark} />

			{/* ---------------- материнская плата ---------------- */}
			<group>
				<Box size={[2.0, 3.12, 0.04]} pos={[0.28, 1.98, BACK + 0.02]} mat={mats.board} />
				{/* кожух I/O с тонкой подсветкой */}
				<Box size={[0.42, 1.15, 0.24]} pos={[-0.4, 2.88, BOARD_Z + 0.12]} mat={mats.gpu} />
				<Box size={[0.03, 1.0, 0.02]} pos={[-0.24, 2.88, BOARD_Z + 0.245]} mat={mats.silver} />
				<Led size={[0.025, 0.7, 0.02]} pos={[-0.52, 2.88, BOARD_Z + 0.245]} mats={mats} />
				{/* радиатор VRM над процессором: рёбра */}
				<Box size={[1.15, 0.3, 0.18]} pos={[0.42, 3.33, BOARD_Z + 0.09]} mat={mats.gpu} />
				<mesh position={[0.42, 3.33, BOARD_Z + 0.185]} material={mats.finsVrm}>
					<planeGeometry args={[1.1, 0.26]} />
				</mesh>
				{/* дебаг-индикатор */}
				<Box size={[0.16, 0.1, 0.03]} pos={[1.12, 3.33, BOARD_Z + 0.03]} mat={mats.black} />
				<Box size={[0.05, 0.07, 0.01]} pos={[1.09, 3.33, BOARD_Z + 0.05]} mat={mats.red} />
				<Box size={[0.05, 0.07, 0.01]} pos={[1.15, 3.33, BOARD_Z + 0.05]} mat={mats.red} />
				{/* конденсаторы у VRM */}
				{[0.0, 0.12, 0.24, 0.36, 0.48, 0.6].map((x) => (
					<mesh key={x} position={[x, 3.08, BOARD_Z + 0.05]} rotation={[PI / 2, 0, 0]} material={mats.silver}>
						<cylinderGeometry args={[0.035, 0.035, 0.1, 10]} />
					</mesh>
				))}
				{/* RGB-оперативка справа от процессора */}
				{[0.88, 0.97, 1.06, 1.15].map((x) => (
					<group key={x} position={[x, 2.62, BOARD_Z + 0.14]}>
						<Box size={[0.07, 0.82, 0.26]} pos={[0, 0, 0]} mat={mats.gpu} />
						<Box size={[0.075, 0.78, 0.04]} pos={[0, 0, 0.14]} mat={mats.rgb} />
						<Box size={[0.075, 0.05, 0.26]} pos={[0, 0.43, 0]} mat={mats.silver} />
					</group>
				))}
				{/* 24-pin и кабель от него */}
				<Box size={[0.08, 0.55, 0.1]} pos={[1.24, 2.35, BOARD_Z + 0.05]} mat={mats.black} />
				<Tube points={CABLE_24} r={0.07} mat={mats.braidCable} />
				{/* слоты PCIe и M.2 с радиатором под видеокартой */}
				{[0.98, 0.62].map((y) => (
					<group key={y}>
						<Box size={[1.45, 0.06, 0.08]} pos={[0.2, y, BOARD_Z + 0.04]} mat={mats.black} />
						<Box size={[0.08, 0.07, 0.09]} pos={[0.95, y, BOARD_Z + 0.045]} mat={mats.silver} />
					</group>
				))}
				<Box size={[0.95, 0.18, 0.05]} pos={[0.35, 0.8, BOARD_Z + 0.03]} mat={mats.gpuPlate} />
				<Box size={[0.9, 0.02, 0.01]} pos={[0.35, 0.86, BOARD_Z + 0.06]} mat={mats.silver} />
				{/* радиатор чипсета */}
				<Box size={[0.42, 0.36, 0.08]} pos={[1.0, 0.62, BOARD_Z + 0.04]} mat={mats.gpu} />
				<Led size={[0.3, 0.02, 0.02]} pos={[1.0, 0.73, BOARD_Z + 0.085]} mats={mats} />
			</group>

			{/* резиновые проходы для кабелей справа от платы */}
			{[1.0, 1.85, 2.7].map((y) => (
				<group key={y} position={[1.4, y, BACK + 0.01]}>
					<Box size={[0.16, 0.62, 0.03]} pos={[0, 0, 0]} mat={mats.rubber} />
					<Box size={[0.05, 0.5, 0.035]} pos={[0, 0, 0]} mat={mats.gpu} />
				</group>
			))}

			{/* ---------------- слева сзади: два вентилятора и соты ---------------- */}
			{[2.92, 1.98].map((y) => (
				<group key={y} position={[-1.08, y, BACK + 0.06]}>
					<Fan t={t} speed={8} mats={mats} r={0.38} />
				</group>
			))}
			<mesh position={[-1.08, 0.92, BACK + 0.01]} material={mats.honey}>
				<planeGeometry args={[0.8, 0.95]} />
			</mesh>
			{/* LED-обводка вокруг задних вентиляторов */}
			<Led size={[0.06, 2.0, 0.06]} pos={[-1.52, 2.45, BACK + 0.1]} mats={mats} />
			<Led size={[0.06, 2.0, 0.06]} pos={[-0.645, 2.45, BACK + 0.1]} mats={mats} />
			<Led size={[0.94, 0.06, 0.06]} pos={[-1.08, 3.45, BACK + 0.1]} mats={mats} />
			<Led size={[0.94, 0.06, 0.06]} pos={[-1.08, 1.45, BACK + 0.1]} mats={mats} />

			{/* ---------------- видеокарта ---------------- */}
			<group position={[-0.1, 1.35, BOARD_Z + 0.66]}>
				<Box size={[2.5, 0.42, 1.25]} pos={[0, 0, 0]} mat={mats.gpu} />
				{/* рёбра радиатора сверху */}
				<mesh position={[0.05, 0.212, 0]} rotation={[-PI / 2, 0, 0]} material={mats.finsGpu}>
					<planeGeometry args={[2.3, 1.15]} />
				</mesh>
				<Box size={[2.5, 0.03, 0.06]} pos={[0, 0.2, 0.6]} mat={mats.silver} />
				{/* лицевая сторона: грани кожуха, подсвеченная плашка, решётка */}
				<Box size={[1.25, 0.22, 0.04]} pos={[-0.55, -0.02, 0.63]} rot={[0, 0, 0.06]} mat={mats.gpuPlate} />
				<Box size={[1.1, 0.2, 0.04]} pos={[0.6, -0.04, 0.63]} rot={[0, 0, -0.05]} mat={mats.gpuPlate} />
				<Led size={[0.62, 0.05, 0.02]} pos={[-0.7, -0.12, 0.66]} mats={mats} />
				<mesh position={[0.7, 0.06, 0.656]} material={mats.finsGrille}>
					<planeGeometry args={[0.7, 0.14]} />
				</mesh>
				<Box size={[2.3, 0.03, 0.02]} pos={[0, -0.19, 0.64]} mat={mats.neon} />
				{/* три вентилятора снизу */}
				{[-0.8, 0, 0.8].map((x) => (
					<group key={x} position={[x, -0.23, 0]} rotation={[PI / 2, 0, 0]}>
						<Fan t={t} speed={14} mats={mats} r={0.36} lite />
					</group>
				))}
				{/* планка крепления у задней стенки */}
				<Box size={[0.04, 0.6, 0.55]} pos={[-1.27, 0, -0.35]} mat={mats.silver} />
			</group>
			<Tube points={CABLE_GPU} r={0.06} mat={mats.braidCable} />

			{/* ---------------- СВО: водоблок с экраном, трубки, радиатор ---------------- */}
			<group position={[0.3, 2.57, BOARD_Z + 0.2]}>
				<Box size={[0.9, 0.78, 0.36]} pos={[0, 0, 0]} mat={mats.black} />
				<Box size={[0.92, 0.04, 0.37]} pos={[0, 0.4, 0]} mat={mats.silver} />
				<Box size={[0.82, 0.64, 0.02]} pos={[0, 0, 0.18]} mat={mats.screenBg} />
				<mesh position={[0, 0, 0.195]} material={mats.screen}>
					<planeGeometry args={[0.76, 0.58]} />
				</mesh>
			</group>
			<Tube points={TUBE_A} r={0.075} mat={mats.braidTube} />
			<Tube points={TUBE_B} r={0.075} mat={mats.braidTube} />
			{/* стяжка трубок */}
			<Box size={[0.12, 0.42, 0.18]} pos={[1.02, 2.78, -0.62]} rot={[0, 0, 0.25]} mat={mats.gpuPlate} />
			{/* радиатор у правой стенки, вентиляторы на нём смотрят наружу */}
			<Box size={[0.22, 3.1, 1.25]} pos={[W / 2 - 0.36, H / 2, 0.12]} mat={mats.gpu} />
			<mesh position={[W / 2 - 0.475, H / 2, 0.12]} rotation={[0, -PI / 2, 0]} material={mats.finsRad}>
				<planeGeometry args={[1.15, 3.0]} />
			</mesh>
			<Box size={[0.24, 0.2, 1.3]} pos={[W / 2 - 0.36, H / 2 + 1.6, 0.12]} mat={mats.silver} />
			<Box size={[0.24, 0.2, 1.3]} pos={[W / 2 - 0.36, H / 2 - 1.6, 0.12]} mat={mats.silver} />
			{[0.85, 1.95, 3.05].map((y) => (
				<group key={y} position={[W / 2 - 0.12, y, 0.12]} rotation={[0, PI / 2, 0]}>
					<Fan t={t} speed={9} mats={mats} r={0.5} />
				</group>
			))}

			{/* три вентилятора снизу */}
			{[-0.95, 0, 0.95].map((x) => (
				<group key={x} position={[x, E + 0.1, 0.4]} rotation={[-PI / 2, 0, 0]}>
					<Fan t={t} speed={11} mats={mats} r={0.42} lite />
				</group>
			))}

			{/* ---------------- LED: толстые полосы по передней раме, как на фото ---------------- */}
			<Led size={[W - 0.75, 0.08, 0.08]} pos={[0, H - 0.42, D / 2 - 0.38]} mats={mats} />
			<Led size={[W - 0.75, 0.08, 0.08]} pos={[0, 0.42, D / 2 - 0.38]} mats={mats} />
			<Led size={[0.08, H - 0.75, 0.08]} pos={[-W / 2 + 0.36, H / 2, D / 2 - 0.38]} mats={mats} />
			<Led size={[0.07, H - 0.6, 0.07]} pos={[W / 2 - 0.12, H / 2, D / 2 - 0.25]} mats={mats} />
			<Led size={[0.07, H - 0.6, 0.07]} pos={[W / 2 - 0.12, H / 2, -D / 2 + 0.25]} mats={mats} />
			<Led size={[0.07, 0.07, D - 0.5]} pos={[W / 2 - 0.12, H - 0.3, 0]} mats={mats} />
			<Led size={[0.07, 0.07, D - 0.5]} pos={[W / 2 - 0.12, 0.3, 0]} mats={mats} />
			<Led size={[0.06, 0.06, D - 0.6]} pos={[-W / 2 + 0.28, H - 0.3, 0]} mats={mats} />
			<Led size={[0.06, 0.06, D - 0.6]} pos={[-W / 2 + 0.28, 0.3, 0]} mats={mats} />

			{/* стекло спереди и справа + блики */}
			<mesh position={[0.2, H / 2, D / 2 + 0.01]} rotation={[0, 0, -0.5]}>
				<planeGeometry args={[0.5, H * 1.05]} />
				<meshBasicMaterial color="#ffffff" transparent opacity={0.08} depthWrite={false} />
			</mesh>
			<mesh position={[-0.55, H / 2, D / 2 + 0.01]} rotation={[0, 0, -0.5]}>
				<planeGeometry args={[0.18, H * 1.05]} />
				<meshBasicMaterial color="#ffffff" transparent opacity={0.06} depthWrite={false} />
			</mesh>
			<Box size={[W - E * 2, H - E * 2, 0.03]} pos={[0, H / 2, D / 2 - 0.05]} mat={mats.glass} />
			<Box size={[0.03, H - E * 2, D - E * 2]} pos={[W / 2 - 0.02, H / 2, 0]} mat={mats.glass} />

			{/* свечение изнутри и вспышка при появлении */}
			<mesh position={[0, H / 2, 0]}>
				<planeGeometry args={[W * 2.6, H * 2.2]} />
				<meshBasicMaterial
					map={glow}
					transparent
					opacity={0.4 + k * 0.22 + flash * 1.2}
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
