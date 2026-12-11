import React, {useMemo} from 'react';
import * as THREE from 'three';
import {limbBox} from '../body';
import {trs} from '../rig';
import {horseAt, horseRoot, type Mount} from './horse';

// Отрисовка коня: части модели игры (развёртка текстуры как в игре) на своих
// осях вращения. Седло и уздечка — кожаные кубики (в текстуре коня их нет).

type Part = {geo: THREE.BufferGeometry};
// Коробка модели игры: addBox(x0, y0, z0, w, h, d) в системе части (y вниз,
// перёд в -z) → у нас центр коробки (x0 + w/2, -(y0 + h/2), -(z0 + d/2))
const mcBox = (x0: number, y0: number, z0: number, w: number, h: number, d: number, u: number, v: number, inflate = 0): Part => {
	const g = limbBox(w, h, d, u, v, inflate);
	g.translate(x0 + w / 2, -(y0 + h / 2), -(z0 + d / 2));
	return {geo: g};
};

const leather = new THREE.MeshLambertMaterial({color: '#6b3d1f'});
const leatherDark = new THREE.MeshLambertMaterial({color: '#3e2412'});
const iron = new THREE.MeshLambertMaterial({color: '#c9ccd2'});

const parts = (() => ({
	body: mcBox(-5, -8, -17, 10, 10, 22, 0, 32, 0.05),
	neck: mcBox(-2.05, -6, -2, 4, 12, 7, 0, 35),
	head: mcBox(-3, -11, -2, 6, 5, 7, 0, 13),
	mouth: mcBox(-2, -11, -7, 4, 5, 5, 0, 25),
	mane: mcBox(-1, -11, 5.01, 2, 16, 2, 56, 36),
	earL: mcBox(0.55, -13, 4, 2, 3, 1, 19, 16),
	earR: mcBox(-2.55, -13, 4, 2, 3, 1, 19, 16),
	legL: mcBox(-3, -1.01, -1, 4, 11, 4, 48, 21),
	legR: mcBox(-1, -1.01, -1, 4, 11, 4, 48, 21),
	legLF: mcBox(-3, -1.01, -1.9, 4, 11, 4, 48, 21),
	legRF: mcBox(-1, -1.01, -1.9, 4, 11, 4, 48, 21),
	tail: mcBox(-1.5, 0, 0, 3, 14, 4, 42, 36),
}))();

// Оси частей (PartPose.offset игры) → у нас (x, 24 - y, -z)
const P = (x: number, y: number, z: number) => new THREE.Vector3(x, 24 - y, -z);
const PIV = {body: P(0, 11, 5), neck: P(0, 4, -12), legLH: P(4, 14, 7), legRH: P(-4, 14, 7), legLF: P(4, 14, -12), legRF: P(-4, 14, -12), tail: P(0, 11 - 5, 5 + 2)};

const G: React.FC<{p: THREE.Vector3; rx?: number; children: React.ReactNode}> = ({p, rx = 0, children}) => (
	<group position={p} rotation={[rx, 0, 0]}>
		{children}
	</group>
);

export const Horse: React.FC<{m: Mount; t: number; tex: THREE.Texture; saddled?: boolean}> = ({m, t, tex, saddled = true}) => {
	const mat = useMemo(() => new THREE.MeshLambertMaterial({map: tex, alphaTest: 0.5}), [tex]);
	const h = horseAt(m, t);
	const x = trs(horseRoot(h));
	const [lh, lhl, lf, lfl] = h.legs;
	const M = (g: Part) => <mesh geometry={g.geo} material={mat} />;
	return (
		<group position={x.position} quaternion={x.quaternion} scale={x.scale}>
			<G p={PIV.body}>
				{M(parts.body)}
				{/* хвост — от крупа, развевается на скаку */}
				<G p={new THREE.Vector3(0, 5, -2)} rx={h.tail}>
					{M(parts.tail)}
				</G>
				{saddled ? (
					<>
						{/* седло: подушка, луки и стремена */}
						<mesh material={leather} position={[0, 8.6, 4.5]}>
							<boxGeometry args={[10.6, 1.4, 9]} />
						</mesh>
						<mesh material={leatherDark} position={[0, 9.8, 8.6]}>
							<boxGeometry args={[4, 1.8, 1.2]} />
						</mesh>
						<mesh material={leatherDark} position={[0, 9.6, 0.6]}>
							<boxGeometry args={[7, 1.6, 1.2]} />
						</mesh>
						{[-1, 1].map((s) => (
							<group key={s}>
								<mesh material={leatherDark} position={[s * 5.6, 4.5, 5]}>
									<boxGeometry args={[0.5, 8, 0.8]} />
								</mesh>
								<mesh material={iron} position={[s * 5.9, 0.2, 5]}>
									<boxGeometry args={[1, 1, 2.2]} />
								</mesh>
							</group>
						))}
					</>
				) : null}
			</G>
			<G p={PIV.neck} rx={h.neck}>
				{M(parts.neck)}
				{M(parts.mane)}
				{M(parts.head)}
				{M(parts.mouth)}
				{M(parts.earL)}
				{M(parts.earR)}
				{saddled ? (
					// уздечка: ремешок вокруг морды
					<mesh material={leatherDark} position={[0, 8.5, 4.5]}>
						<boxGeometry args={[4.4, 1, 5.4]} />
					</mesh>
				) : null}
			</G>
			<G p={PIV.legLH} rx={lhl}>
				{M(parts.legL)}
			</G>
			<G p={PIV.legRH} rx={lh}>
				{M(parts.legR)}
			</G>
			<G p={PIV.legLF} rx={lfl}>
				{M(parts.legLF)}
			</G>
			<G p={PIV.legRF} rx={lf}>
				{M(parts.legRF)}
			</G>
		</group>
	);
};
