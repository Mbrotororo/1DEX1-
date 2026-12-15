"""s0_010 · Темнота (8 с = 192 кадра). Музыка «Rynos Theme» тихо вступает.

Пустая страница старой книги. Сами собой, как чернилами, проступают линии:
крыло, хвост, голова дракона — пятно чернил расходится от середины.
Потом на рисунок ложится цвет, и в самом конце дракон делает первый взмах
(рисунок оживает; дальше — s0_020).
"""

import math

from mcfilm import dragon, look, sfx
from mcfilm.dragon import GLIDE

from shots import s0_common as S0

F0, F1 = 1, 192
T_INK0, T_INK1 = 20, 132     # чернила расходятся
T_WASH0, T_WASH1 = 132, 176  # цвет проступает
T_LIVE = 166                 # первый взмах
TURN = -62.0                 # курс дракона (0 = на −Y): летит влево по кадру
POS = (14.0, -70.0, 132.0)


def build():
    S0.build_world(F0, F1, village_on=False, fog_density=0.012, clouds=False)
    d = dragon.build("Dragon", location=POS, facing=TURN)
    st = {**dragon.rest_state(0.3), **GLIDE}
    dragon.hold_state(d, F0, st, loc=POS, turn=TURN)
    dragon.hold_state(d, T_LIVE - 1, st, loc=POS, turn=TURN)
    th = math.radians(TURN)
    fwd = (math.sin(th), -math.cos(th))
    end = (POS[0] + fwd[0] * 5.0, POS[1] + fwd[1] * 5.0, POS[2] + 0.6)
    dragon.fly(d, T_LIVE, F1 + 4, [(T_LIVE, POS), (F1 + 4, end)], period=2.4,
               glide=[(T_LIVE, T_LIVE + 6)])

    # «страница»: камера чуть снизу и сбоку, за драконом горы в дымке; почти
    # неподвижна (рисунок), еле заметный наезд
    cam = look.camera("Cam", lens=32)
    tgt = (POS[0] - 2.0, POS[1], POS[2] - 1.5)
    look.camera_move(cam, [
        (F0, (POS[0] + 4.5, POS[1] - 21.0, POS[2] - 5.0), tgt, 32),
        (F1, (POS[0] + 4.1, POS[1] - 19.2, POS[2] - 4.6), tgt, 32),
    ], ease="EASE_IN_OUT")

    sc, knobs = S0.book_look(F0, F1, reveal=True)
    look.key_knob(knobs, "blank", F0, 1.0)
    look.key_knob(knobs, "blank", T_INK0, 0.0)
    look.key_knob(knobs, "wash", F0, 1.0)
    look.key_knob(knobs, "wash", T_WASH0, 1.0)
    look.key_knob(knobs, "wash", T_WASH1, 0.0)
    look.key_knob(knobs, "reveal", F0, (0.0, 0.0))
    look.key_knob(knobs, "reveal", T_INK0, (0.05, 0.05))
    look.key_knob(knobs, "reveal", 75, (0.55, 0.5))
    look.key_knob(knobs, "reveal", T_INK1, (1.8, 1.8))
    look.key_knob(knobs, "ink", F0, 1.1)
    look.key_knob(knobs, "ink", T_WASH1, 0.85)
    # первый взмах: шорох крыльев
    sfx.at(T_LIVE + 6, "mob/enderdragon/wings1", obj=d.rig, vol=0.35, reach=4.0)
    return dict(frames=(F0, F1))
