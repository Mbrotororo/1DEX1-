import React, {useMemo} from 'react';
import * as THREE from 'three';
import {Extruded} from '../dance/Logo';
import {PcBody} from '../dance/Pc';
import {radialTexture} from '../dance/textures';

// Верх постамента: ПК, который защищает HolyWorld, и над ним небольшой
// объёмный логотип HW. Стоят лицом к полю (+z), поэтому в кадрах, где камера
// смотрит на наших с юга, оба видны у них за спиной.

export const PC_AT = new THREE.Vector3(0, 3, -18.3); // низ корпуса на верхней ступени
const PC_K = 0.72; // ПК в масштабе поля: ~2.4 × 2.8 блока
export const HW_LOGO_AT = new THREE.Vector3(0, 7.9, -19.6);
export const HW_LOGO_W = 4.2;
// куда бьёт булава Аквыча (2:26): спереди, чуть левее и ниже центра
export const LOGO_HIT = new THREE.Vector3(-0.4, 7.3, -18.7);

export type ShrineAssets = {logo: THREE.Texture; letters: THREE.Texture};

// screen — что на экране ПК (по умолчанию логотип HW); logo: false — логотип разбит (кубики рисует fx.LogoPieces)
export const ShrineTop: React.FC<{t: number; assets: ShrineAssets; dim: number; screen?: THREE.Texture; logo?: boolean; pc?: boolean}> = ({t, assets, dim, screen, logo = true, pc = true}) => {
	const img = assets.logo.image as {width: number; height: number};
	const h = (HW_LOGO_W * img.height) / img.width;
	const glow = useMemo(() => radialTexture('rgba(255,150,60,1)', 'rgba(255,90,20,0)', 128, 0.3), []);
	const bob = Math.sin(t * 1.1) * 0.08;
	return (
		<group>
			{pc ? (
				<group position={PC_AT} scale={PC_K}>
					<PcBody t={t} screen={screen ?? assets.logo} appear={1} pulse={0.25 + 0.15 * Math.sin(t * 2.2)} flash={0} standH={0} />
				</group>
			) : null}
			{/* голубая подсветка ПК на ступенях и спинах наших (ПК унесли — гаснет) */}
			<pointLight position={[PC_AT.x, PC_AT.y + 1.6, PC_AT.z + 2.2]} color="#43e4ff" intensity={pc ? 10 * dim : 0} distance={9} decay={1.6} />
			{logo ? (
				<group position={[HW_LOGO_AT.x, HW_LOGO_AT.y + bob, HW_LOGO_AT.z]} rotation={[0, Math.sin(t * 0.5) * 0.12, 0]}>
					<mesh position={[0, 0, -0.8]}>
						<planeGeometry args={[HW_LOGO_W * 2, h * 2]} />
						<meshBasicMaterial map={glow} transparent opacity={0.45 * dim} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} />
					</mesh>
					<Extruded map={assets.logo} w={HW_LOGO_W} h={h} layers={10} step={0.035} side="#7a2c0c" brightness={dim} />
					<group position={[0, 0, 0.26]}>
						<Extruded map={assets.letters} w={HW_LOGO_W} h={h} layers={8} step={0.035} side="#0f2f66" brightness={dim} />
					</group>
				</group>
			) : null}
		</group>
	);
};
