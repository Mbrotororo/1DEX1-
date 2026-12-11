import type React from 'react';
import type * as THREE from 'three';
import type {Mood} from '../Battlefield';
import type {Shake, Shot} from '../camera';
import type {Clock} from '../clock';
import type {Charge, Gust} from '../moves';
import type {SfxEvent} from '../Sfx';
import type {Burst} from '../Sparks';
import type {Actor} from '../stage';
import type {WarAssets} from '../assets';
import type {Stage} from './kit';
import type {Bolt, Flight} from './fx';
import type {Mount} from '../intro/horse';
import type {TownState} from '../intro/TownView';
import type {Spawn3State} from '../part3/extras3';

// Сцена фильма: длина во времени фильма, часы со слоу-мо, актёры, искры,
// звуки (уже во времени фильма от начала сцены), планы камеры и настроение.

export type FxProps = {t: number; ft: number; assets: WarAssets; cam: THREE.Camera};
export type OverlayProps = {t: number; ft: number};

export type SceneDef = {
	id: string;
	len: number;
	clock: Clock;
	actors: Actor[];
	bursts: Burst[];
	gusts: Gust[];
	charges: Charge[];
	sfx: SfxEvent[];
	shots: Shot[];
	shakes: Shake[];
	mood: (t: number, ft: number) => Mood;
	fx?: React.FC<FxProps>;
	overlay?: React.FC<OverlayProps>;
	hide?: (id: string, t: number, a: Actor) => boolean;
	flights: Flight[]; // летящие стрелы, трезубец, жемчуг, тотем (время сцены)
	headless?: (a: Actor, t: number) => boolean | 'arm'; // вид глазами: голову не рисуем (камера в ней); 'arm' — как в Minecraft, видна только правая рука
	filter?: (t: number, ft: number) => string | undefined; // CSS-фильтр картинки (размытие, цвет) — вид глазами
	audio?: (ft: number) => {muffle: number; gain: number}; // глухой звук (0…1) и общая громкость музыки
	bolts: Bolt[]; // молнии (время сцены)
	// начало фильма: мир (поле или городок), состояние городка, кони, экран на части
	world?: 'field' | 'town' | 'spawn' | 'spawn3'; // spawn — спавн HolyWorld из ролика с танцем; spawn3 — он же для третьей части (большая площадь, новогодние домики, надпись над горами)
	town?: (t: number, ft: number) => TownState;
	spawn3?: (t: number, ft: number) => Spawn3State; // третья часть: ПК, якорь, лёд, разлом на площади, взрывы, погода
	mounts?: Mount[];
	split?: {rect: [number, number, number, number]; shots: Shot[]}[]; // доли кадра: x, y (сверху), ширина, высота
	frozenT?: number; // время фильма для экрана ПК и логотипа (в начале фильма — как в начале середины)
};

type Built = ReturnType<Stage['build']>;

// собрать сцену из постановки: звуки переводятся во время фильма
export const scene = (
	id: string,
	len: number,
	b: Built,
	o: {
		shots: Shot[];
		mood: SceneDef['mood'];
		fx?: SceneDef['fx'];
		overlay?: SceneDef['overlay'];
		hide?: SceneDef['hide'];
		sfx?: SfxEvent[];
		flights?: Flight[];
		bolts?: Bolt[];
		headless?: SceneDef['headless'];
		filter?: SceneDef['filter'];
		audio?: SceneDef['audio'];
		world?: SceneDef['world'];
		town?: SceneDef['town'];
		spawn3?: SceneDef['spawn3'];
		mounts?: SceneDef['mounts'];
		split?: SceneDef['split'];
		frozenT?: number;
	},
): SceneDef => ({
	id,
	len,
	clock: b.clock,
	actors: b.actors,
	bursts: b.bursts,
	gusts: b.gusts,
	charges: b.charges,
	sfx: [...b.sfxScene.map((e) => ({...e, t: b.clock.F(e.t)})), ...(o.sfx ?? [])].filter((e) => e.t < len),
	shots: o.shots,
	shakes: b.shakes,
	mood: o.mood,
	fx: o.fx,
	overlay: o.overlay,
	hide: o.hide,
	flights: o.flights ?? [],
	bolts: o.bolts ?? [],
	headless: o.headless,
	filter: o.filter,
	audio: o.audio,
	world: o.world,
	town: o.town,
	spawn3: o.spawn3,
	mounts: o.mounts,
	split: o.split,
	frozenT: o.frozenT,
});

// плавная ступенька и линейная интерполяция для настроения и камер
export const sm = (a: number, b: number, x: number) => {
	const k = Math.min(1, Math.max(0, (x - a) / (b - a)));
	return k * k * (3 - 2 * k);
};
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
