// Моменты внутри вставок, общие для картинки и звука (секунды от начала вставки).

// кейс: когда откидывается крышка
export const CASE_OPEN = 1.25;

// скупщик: три сделки подряд
export const BUYER_T0 = 0.25;
export const buyerPeriod = (len: number) => (len - 0.9) / 3;

// аукцион: молоток стучит раз в GAVEL_PERIOD, удар приходится на долю GAVEL_HIT периода
export const GAVEL_T0 = 1.1;
export const GAVEL_PERIOD = 0.9;
export const GAVEL_HIT = 0.7;

// свадьба: большое сердце
export const KISS_T = 1.85;

// вайп: завеса идёт слева направо
export const WAVE_T0 = 1.3;
export const WAVE_X0 = -5.5;
export const WAVE_V = 3.6;
export const waveAt = (x: number) => WAVE_T0 + (x - WAVE_X0) / WAVE_V;
export const WIPE_HERO_X = 0.35;

// читер: три кадра и удары сквозь стену (доли длины второго кадра)
export const cheaterBeats = (len: number): [number, number] => [len * 0.33, len * 0.66];
export const SWINGS = [0.2, 0.46, 0.72];
