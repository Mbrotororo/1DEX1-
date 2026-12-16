"""s10_100 · На стене (10 с = 240 кадров). «Mighty and Meek» (финал) → титр.

1DEX1 на южной стене замка, с новым яйцом в руках, в проёме между зубцами.
Солнце только встало (низко, с востока), долина внизу в тумане. Он смотрит
вдаль, потом на яйцо — оно мягко пульсирует фиолетовым, — улыбается и снова
смотрит вперёд. Ветер.

A (1–120): сбоку с востока, с прохода стены: профиль, лицо над яйцом, медленный наезд.
B (121–240): сзади-сверху, кран вверх и назад: он на стене, впереди — долина,
горы в тумане и солнце. Дальше — титр «ВОИН» (s0_100 в монтаже).

Дорожка южной стены: y −36…−33, верх Z + 15; зубцы — на y = −36 через блок
(чётные x), фонари — на внутреннем ряду y = −34 (castle.wall).
"""

from mathutils import Vector

from mcfilm import grip, look, sfx

from shots import s10_common as S10

F0, F1 = 1, 240
CUT_B = 121
P = (23.5, -34.55)                 # проём между зубцами x 22 и 24
BEATS = [18, 60, 102, 144, 186, 228]
T_DOWN, T_SMILE, T_UP = 84, 104, 150
SUN = dict(elev=12.0, azim=-100.0)  # только что встало, с востока


def build():
    env = S10.yard(F0, F1, "AB", [F0, CUT_B], seed=10100, sun=SUN, smoke=True)
    Z, cams, view = env["Z"], env["cams"], env["view"]
    zt = Z + 15.0
    south = 0.0

    d = S10.dex(frame=F0, loc=(*P, zt), turn=south)
    held, glow = S10.held_egg(d, F0, view=view, F1=F1, beats=BEATS, seed=10100)
    hug = S10.HOLD_END
    d.pose(F0, "idle", extra=dict(hug, head=(-6, 0, 0)))
    d.face(F0, brows=0, mouth=0.1, lids=0.12)
    d.pose(40, "idle", extra=dict(hug, head=(-8, 8, 0)), easing="EASE_IN_OUT")
    d.pose(T_DOWN - 6, "idle", extra=dict(hug, head=(-6, 4, 0)), easing="EASE_IN_OUT")
    d.pose(T_DOWN + 8, "idle", extra=dict(hug, head=(26, 0, 0), chest=(4, 0, 0)),
           easing="EASE_IN_OUT")
    d.face(T_SMILE, brows="up", mouth=0.35, lids=0.0)
    d.pose(T_UP - 8, "idle", extra=dict(hug, head=(24, 0, 2), chest=(4, 0, 0)))
    d.pose(T_UP + 8, "idle", extra=dict(hug, head=(-6, -4, 0)), easing="EASE_IN_OUT")
    d.face(T_UP + 10, brows=0, mouth=0.22, lids=0.1)
    d.pose(F1, "idle", extra=dict(hug, head=(-7, 0, 0)))
    d.life(F0, F1, seed=10101, amount=0.25, blinks=True, gaze=False)
    d.finish()

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    miss = S10.hug(d, held, list(range(F0, F1 + 1)))
    quiet.__exit__(None, None, None)

    sfx.at(F0, "synth/wind", vol=0.22, flat=True, var=0.0, dur=(F1 - F0) / 24.0 + 0.5)

    p = Vector((*P, zt))
    look.camera_move(cams["A"], [
        (F0, tuple(p + Vector((2.9, 0.3, 1.8))), tuple(p + Vector((0, -0.3, 1.45))), 32),
        (CUT_B - 1, tuple(p + Vector((2.4, 0.25, 1.75))), tuple(p + Vector((0, -0.3, 1.45))), 36),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10102)
    look.camera_move(cams["B"], [
        (CUT_B, tuple(p + Vector((-1.4, 3.6, 2.3))), tuple(p + Vector((0.4, -8.0, 0.6))), 32),
        (F1, tuple(p + Vector((-4.5, 13.0, 9.5))), tuple(p + Vector((1.0, -22.0, -3.0))), 26),
    ], ease="EASE_IN_OUT", shake=0.003, seed=10103)
    print(f"S10_100 кисти на яйце {miss:.3f} м")
    return dict(frames=(F0, F1))
