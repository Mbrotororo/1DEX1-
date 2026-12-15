"""s0_030 · Их не стало (13 с = 312 кадров). «Rynos Theme» почти стихает.

Страница темнеет. A: драконов в небе всё меньше — один за другим они
поднимаются высоко и рассыпаются в свет. B: последний дракон лежит во дворе
руин в долине, укрыв что-то крылом; тоже уходит в свет. Там, где он лежал, —
выжженное кольцо, в середине одно чёрное яйцо с фиолетовыми искрами.
"""

import math

import bpy

from mcfilm import dragon, look, props3d, sfx

from shots import s0_common as S0

F0, F1 = 1, 312
T_B = 150                           # склейка на руины
DISSOLVE_A = (52, 92, 128)          # драконы в небе уходят в свет
T_LAST = 206                        # последний дракон уходит в свет
T_RING = 214                        # кольцо золы проступает, яйцо видно
RX, RY, RZ = S0.RUINS[0], S0.RUINS[1], S0.RUINS_Z
SKY_C = (RX + 2.0, RY + 8.0, RZ + 36.0)  # над руинами — по этому кругу кружат
# лежит на подогнутых лапах: стопы передних лап — ровно на полу двора
BODY = (S0.LAST[0], S0.LAST[1], RZ + 1.15 * S0.LAST_SCALE + 0.42)
EGG = (S0.EGG_RING[0], S0.EGG_RING[1], float(RZ))


def _g(x, y):
    """Верх земли (поверхность травы) в точке."""
    return S0._top(round(x), round(y)) + 1.0


def _cz(x, y, up):
    """Камера на высоте up над землёй (долина неровная)."""
    return (x, y, _g(x, y) + up)


def _circle(f0, f1, r, z, ph, rise_at):
    """Путь по кругу над руинами; перед уходом в свет — свечой вверх."""
    pts = []
    for f in range(f0, f1 + 1, 6):
        a = ph + (f - f0) * 0.012
        up = max(0.0, f - (rise_at - 30)) * 0.55
        pts.append((f, (SKY_C[0] + r * math.cos(a), SKY_C[1] + r * math.sin(a), z + up)))
    return pts


def _lying(d):
    """Лежит: шея и голова к земле, крылья опущены, левое накрывает яйцо."""
    st = dragon.rest_state(0.0)
    st["neck"] = [(0.17, 0.0, 0.0)] * len(st["neck"])
    st["head"] = (0.0, 0.0, 0.0)
    st["jaw"] = 0.02
    st["bob"] = 0.0
    st["wing"] = (0.2, 0.25, -0.5)
    st["wingtip"] = 0.55
    # хвост опускается к полу и дальше лежит на нём (углы звеньев — от тела)
    drop = [0.33, 0.66, 0.88, 0.72, 0.38, 0.1] + [0.0] * 12
    st["tail"] = [(drop[i], math.radians(-6.0), 0.0) for i in range(len(st["tail"]))]
    # задние лапы подогнуты, стопы на полу (подбор перебором: dbg_rear2)
    st["rearleg"], st["rearlegtip"], st["rearfoot"] = 1.25, 0.25, -1.0
    st["frontleg"], st["frontlegtip"], st["frontfoot"] = 1.9, -1.2, 0.8
    return st


def build():
    def extra(w):
        S0.ruins(w)
    S0.build_world(F0, F1, village_on=False, extra=extra, clouds=False, fog_density=0.02)

    camA = look.camera("CamA", lens=28)
    camB = look.camera("CamB", lens=30)
    view = look.view_proxy([(F0, camA), (T_B, camB)])

    # A: три дракона кружат высоко; один за другим свечой вверх — и в свет
    for i, t in enumerate(DISSOLVE_A):
        path = _circle(S0.F_LIVE, t + 2, 14.0 + 5 * i, SKY_C[2] + 5 * i, 2.1 * i, t)
        d = S0.picture_dragon(f"DragonA{i}", path, S0.F_LIVE, t + 2, scale=0.9 + 0.1 * i,
                              period=2.2, phase=0.25 * i)
        S0.dissolve(d, t, camera=view, seed=40 + i)
    look.camera_move(camA, [
        (F0, _cz(RX - 20.0, RY - 24.0, 2.2), (RX + 3.0, RY + 4.0, RZ + 22.0), 26),
        (T_B, _cz(RX - 19.0, RY - 22.5, 2.0), (RX + 3.0, RY + 4.0, RZ + 25.0), 26),
    ], ease="EASE_IN_OUT")

    # B: последний — лежит во дворе руин, крыло над яйцом
    turn = S0.LAST_TURN
    last = dragon.build("DragonLast", location=BODY, facing=turn, scale=S0.LAST_SCALE)
    st = _lying(last)
    for f in (F0, T_LAST - 30):
        dragon.hold_state(last, f, st, loc=BODY, turn=turn)
    # дышит: бока чуть поднимаются, голова приподнимается и ложится
    for k, f in enumerate(range(T_B, T_LAST - 30, 24)):
        b = dict(st)
        b["neck"] = [(0.17 - 0.05 * (k % 2), 0.0, 0.0)] * len(st["neck"])
        dragon.hold_state(last, f, b, loc=(BODY[0], BODY[1], BODY[2] + 0.04 * (k % 2)),
                          turn=turn)
    # перед уходом — поднимает голову к небу
    up = dict(st)
    up["neck"] = [(-0.16, 0.0, 0.0)] * len(st["neck"])
    dragon.hold_state(last, T_LAST - 8, up, loc=BODY, turn=turn)
    S0.dissolve(last, T_LAST, camera=view, seed=77, dur=30, flash=25.0)
    sfx.at(T_LAST - 26, "mob/enderdragon/growl3", obj=last.rig, vol=0.35, pitch=0.7, reach=6.0)

    # яйцо под крылом; после ухода — искры и стук
    egg = props3d.dragon_egg("Egg", EGG)
    props3d.egg_aura(egg, (T_RING - 4, F1), camera=view, rate=5.0, seed=5)
    glow = look.point("EggGlow", (EGG[0], EGG[1], EGG[2] + 0.8), color=(0.7, 0.3, 1.0),
                      power=0.0, radius=0.3)
    for f, e in ((T_LAST, 0.0), (T_RING + 10, 45.0), (F1, 60.0)):
        glow.data.energy = e
        glow.data.keyframe_insert("energy", frame=f)
    props3d.egg_heartbeat(egg, glow, [T_RING + 40, T_RING + 70], base=2.2, peak=7.0,
                          light_base=45.0, light_peak=110.0)

    # выжженное кольцо: пятна золы и пепла расходятся кругом от яйца
    S0.ash_ring(T_RING)

    # камера с юго-запада, сверху через низкую стену: дракон лежит боком,
    # головой влево, крыло к нам — под ним яйцо
    look.camera_move(camB, [
        (T_B, _cz(RX - 11.0, RY - 10.0, 7.5), (BODY[0] - 0.8, BODY[1] - 1.2, RZ + 0.9), 30),
        (T_RING, _cz(RX - 8.5, RY - 8.6, 6.4), (EGG[0] - 0.2, EGG[1], EGG[2] + 0.6), 33),
        (F1, _cz(RX - 6.5, RY - 7.6, 5.4), (EGG[0], EGG[1], EGG[2] + 0.5), 40),
    ], ease="EASE_IN_OUT")
    S0.cuts([(F0, camA), (T_B, camB)])

    sc, knobs = S0.book_look(F0, F1)
    # страница темнеет, цвет уходит
    look.key_knob(knobs, "sepia", F0, 0.62)
    look.key_knob(knobs, "sepia", T_B, 0.8)
    look.key_knob(knobs, "sepia", T_RING, 0.86)
    sun = bpy.data.objects.get("Sun")
    if sun is not None:
        p0 = sun.data.energy
        for f, k in ((F0, 1.0), (T_B, 0.7), (T_RING, 0.55)):
            sun.data.energy = p0 * k
            sun.data.keyframe_insert("energy", frame=f)
    return dict(frames=(F0, F1))
