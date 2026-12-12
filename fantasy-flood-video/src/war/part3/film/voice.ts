import type {SceneDef} from '../../film/scene';
import type {VoiceLine} from '../../intro/voice';
import {sAnchor} from './sAnchor';
import {sArmy} from './sArmy';
import {sCrater, CRATER_SAY} from './sCrater';
import {HIT_AGAIN, HIT_CUTS, HIT_SHOUT, hitFt, sHit} from './sHit';
import {LAST_SAY, sLast} from './sLast';
import {PACT_DEAL, PACT_LIFE, PACT_SORRY, sPact} from './sPact';
import {sGather} from './sGather';
import {sSnow} from './sSnow';
import {sSpy} from './sSpy';

// Реплики третьей части — места под озвучку (на экране подписей нет).
// scene — сцена, t — секунда от начала сцены (время фильма), len — сколько длится место под голос.
const at = (def: SceneDef, s: number) => Math.round(def.clock.F(s) * 100) / 100;
export const P3_VOICE: VoiceLine[] = [
	{who: 'Кислота', scene: 'p3-snow', t: at(sSnow, 32.0), len: 1.8, text: 'Сделка есть сделка.'},
	{who: '1DEX1', scene: 'p3-anchor', t: at(sAnchor, 17.6), len: 1.6, text: 'Чё, один на двоих?'},
	{who: 'Bloodu', scene: 'p3-gather', t: at(sGather, 31.2), len: 1.8, text: 'Они за ПК придут, по-любому.'},
	{who: 'Кислота', scene: 'p3-army', t: at(sArmy, 22.0), len: 1.8, text: 'Сегодня забираем всё, нахуй.'},
	{who: '1DEX1', scene: 'p3-spy', t: at(sSpy, 18.4), len: 1.8, text: 'Идут. Их там сотня, пиздец.'},
	{who: 'Кислота', scene: 'p3-hit', t: at(sHit, HIT_SHOUT), len: 1.8, text: '1DEX1, ебашь его!'},
	// вспышки: те же реплики, что во второй части
	{who: 'SMYRF', scene: 'p3-flash-smyrf', t: 0.5, len: 1.8, text: '1DEX1, братан! Помоги!'},
	{who: 'Дедлонели', scene: 'p3-flash-storm', t: 0.5, len: 1.8, text: '1DEX1, ебашь его!'},
	{who: 'Кислота', scene: 'p3-hit-4', t: Math.round(hitFt(HIT_AGAIN, HIT_CUTS[2]) * 100) / 100, len: 1.4, text: 'Опять, сука?..'},
	{who: 'Кислота', scene: 'p3-last', t: at(sLast, LAST_SAY), len: 2.0, text: 'Теперь — по-настоящему.'},
	{who: 'Кислота', scene: 'p3-deal', t: at(sPact, PACT_LIFE), len: 1.6, text: 'Ещё одна жизнь, а?'},
	{who: '1DEX1', scene: 'p3-deal', t: at(sPact, PACT_SORRY), len: 1.0, text: 'Прости, бро.'},
	{who: '1DEX1', scene: 'p3-deal', t: at(sPact, PACT_DEAL), len: 1.8, text: 'Сделка есть сделка.'},
	{who: 'Bloodu', scene: 'p3-crater', t: at(sCrater, CRATER_SAY), len: 1.8, text: 'Братан… ты вернулся.'},
];
