import React, {useMemo} from 'react';
import * as THREE from 'three';
import {FINAL_BEAT, TITLES, beatTime, type Title} from './config';
import {titleTexture} from './textures';
import {easeIn} from './timeline';

// Пролёт всех титулов с картинки: два ряда плывут навстречу друг другу —
// нижний перед танцорами (на уровне ног, лица не закрывает), верхний сзади
// над головами. Всего 3 секунды, в самом конце ролика — на спавне, перед
// общей финальной позой. Над игроками титулов нет — только этот пролёт.

export const PARADE_FROM = beatTime(FINAL_BEAT) - 2.6;
export const PARADE_LEN = 3;

type Row = {titles: Title[]; z: number; y: number; width: number; gap: number; travel: [number, number]};

const ROWS: Row[] = [
	{
		titles: [TITLES.GLADIATOR, TITLES.NO_LIFE, TITLES.RICH_MAN, TITLES.ETERNAL, TITLES.EXPHUNTER, TITLES.BOSS_SLAYER],
		z: 1.5,
		y: 0.6,
		width: 2.0,
		gap: 0.45,
		travel: [-4.2, 4.2], // слева направо
	},
	{
		titles: [TITLES.EGGHUNTER, TITLES.CASHFLOW, TITLES.TOP_ONE, TITLES.KILLER, TITLES.OLIGARCH],
		z: -4.2,
		y: 4.1,
		width: 2.2,
		gap: 0.5,
		travel: [4.2, -4.2], // справа налево
	},
];

const IN = 0.45; // появление одной таблички, сек
const OUT = 0.4;
const STAGGER = 0.06; // таблички загораются по очереди

const backOut = (x: number) => {
	const k = Math.min(1, Math.max(0, x)) - 1;
	return 1 + 2.4 * k * k * k + 1.4 * k * k;
};

export const TitleParade: React.FC<{t: number; quaternion: THREE.Quaternion}> = ({t, quaternion}) => {
	const textures = useMemo(() => ROWS.map((row) => row.titles.map((title) => titleTexture(title))), []);
	const local = t - PARADE_FROM;
	if (local < 0 || local > PARADE_LEN) return null;
	const u = local / PARADE_LEN;

	return (
		<group>
			{ROWS.map((row, r) => {
				const n = row.titles.length;
				const step = row.width + row.gap;
				// плавный ход: почти равномерно, с мягким разгоном и торможением
				const k = u + Math.sin(u * Math.PI * 2) * -0.04;
				const shift = row.travel[0] + (row.travel[1] - row.travel[0]) * k;
				return row.titles.map((title, i) => {
					// по очереди в сторону движения ряда
					const order = row.travel[1] > row.travel[0] ? n - 1 - i : i;
					const inK = backOut((local - order * STAGGER) / IN);
					const outK = 1 - easeIn((local - (PARADE_LEN - OUT - (n - 1 - order) * STAGGER)) / OUT);
					const s = Math.max(0, inK * Math.max(0, outK));
					if (s <= 0.001) return null;
					const {texture, aspect} = textures[r][i];
					const x = (i - (n - 1) / 2) * step + shift;
					const bob = Math.sin(t * 2.4 + i * 1.3 + r) * 0.06;
					return (
						<group key={`${r}-${i}`} position={[x, row.y + bob, row.z]} quaternion={quaternion} scale={s}>
							<mesh renderOrder={31} rotation={[0, 0, Math.sin(t * 1.6 + i * 0.9 + r * 2) * 0.035]}>
								<planeGeometry args={[row.width, row.width / aspect]} />
								<meshBasicMaterial map={texture} transparent opacity={Math.min(1, s)} depthWrite={false} depthTest={false} toneMapped={false} fog={false} />
							</mesh>
						</group>
					);
				});
			})}
		</group>
	);
};
