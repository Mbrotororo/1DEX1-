import type {SceneDef} from '../film/scene';
import {sDawn} from './sDawn';
import {sGrin} from './sGrin';
import {sKislota} from './sKislota';
import {sNight} from './sNight';
import {sDeal} from './sDeal';
import {sSmyrf} from './sSmyrf';
import {sLie} from './sLie';
import {sBow} from './sBow';
import {sStorm} from './sStorm';
import {sBetray} from './sBetray';
import {sRevenge} from './sRevenge';
import {sEnd} from './sEnd';

// Порядок сцен второй части (8:00)
export const P2_SCENES: SceneDef[] = [
	sDawn, // 0:00–0:35 рассвет, Дедлонели выходит из метели
	sGrin, // 0:35–1:05 флешбэк: Дедлонели в метели у трещины
	sKislota, // 1:05–1:45 Кислота возрождается в баре
	sNight, // 1:45–2:35 ночная попытка Кислоты
	sDeal, // 2:35–3:25 сделка
	sSmyrf, // 3:25–4:15 смерть SMYRF
	sLie, // 4:15–4:45 ложь
	sBow, // 4:45–5:10 Bloodu находит лук
	sStorm, // 5:10–6:20 штурм в метели
	sBetray, // 6:20–6:50 предательство
	sRevenge, // 6:50–7:35 месть Bloodu
	sEnd, // 7:35–8:00 финал: Bloodu уносит ПК, Кислота опять встаёт
];

// во второй части все герои «живые»: позы перетекают одна в другую, дышат, моргают
for (const s of P2_SCENES) for (const a of s.actors) a.alive = true;
