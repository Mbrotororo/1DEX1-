import type {SceneDef} from '../../film/scene';
import {sFlashDeal, sAnchor} from './sAnchor';
import {sArmy} from './sArmy';
import {sBoom} from './sBoom';
import {sBreak} from './sBreak';
import {sCarry} from './sCarry';
import {sCrater} from './sCrater';
import {sDash, sDash2, sFlashStone} from './sDash';
import {sDawn3} from './sDawn3';
import {sDrop} from './sDrop';
import {sGather} from './sGather';
import {sFlashBetray, sFlashSmyrf, sFlashStorm, sHit, sHit2, sHit3, sHit4} from './sHit';
import {sLast} from './sLast';
import {sPact} from './sPact';
import {sSnow} from './sSnow';
import {sSpy} from './sSpy';
import {sWall} from './sWall';

// Порядок сцен третьей части «Последний заряд» (10:00). Вставки p3-flash-* —
// куски уже готовых сцен (вторая часть, подвал бара) в цвете воспоминания.
export const P3_SCENES: SceneDef[] = [
	sSnow, // 1. Двое из снега
	sFlashDeal, // 2. Якорь: рукопожатие из второй части
	sAnchor,
	sCarry, // 3. Bloodu несёт ПК
	sGather, // 4. Сбор HolyWorld
	sArmy, // 5. Армия FunTime
	sSpy, // 6. Шпион
	sDrop, // 7. Десант
	sWall, // 8. Стена
	sBreak, // 9. Прорыв
	sHit, // 10. «Бей его!» — со вспышками из второй части
	sFlashSmyrf,
	sHit2,
	sFlashStorm,
	sHit3,
	sFlashBetray,
	sHit4,
	sLast, // 11. Последний заряд
	sDash, // 12. Рывок — со вспышкой из подвала
	sFlashStone,
	sDash2,
	sPact, // 13. Сделка есть сделка
	sBoom, // 14. Взрыв
	sCrater, // 15. Воронка
	sDawn3, // 16. Рассвет
];

// в третьей части все герои «живые»: позы перетекают одна в другую, дышат, моргают
// (вставки из второй части не трогаем — там свои настройки)
for (const s of P3_SCENES) if (!s.id.startsWith('p3-flash')) for (const a of s.actors) a.alive = true;
