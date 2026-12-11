import type {SceneDef} from '../../film/scene';
import {sWorld} from './sWorld';

// Порядок сцен третьей части «Последний заряд» (10:00)
export const P3_SCENES: SceneDef[] = [sWorld];

// в третьей части все герои «живые»: позы перетекают одна в другую, дышат, моргают
for (const s of P3_SCENES) for (const a of s.actors) a.alive = true;
