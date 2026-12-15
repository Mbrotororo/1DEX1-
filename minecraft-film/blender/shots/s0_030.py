"""s0_030 · Их не стало (13 с = 312 кадров). «Rynos Theme» почти стихает.

Страница темнеет. A: драконов в небе всё меньше — один за другим они
поднимаются высоко и рассыпаются в свет. B: последний дракон лежит у руин
в долине, укрыв что-то крылом; тоже уходит в свет. Там, где он лежал, —
выжженное кольцо в траве, в середине одно чёрное яйцо с фиолетовыми искрами.
"""

import math
import random

import bpy

from mcfilm import blood, dragon, look, props3d, sfx

from shots import s0_common as S0

F0, F1 = 1, 312
T_B = 150                           # склейка на руины
DISSOLVE_A = (52, 92, 128)          # драконы в небе уходят в свет
T_LAST = 206                        # последний дракон уходит в свет
T_RING = 214                        # выжженное кольцо, яйцо видно
RX, RY, RZ = S0.RUINS[0], S0.RUINS[1], S0.RUINS_Z
SKY_C = (RX + 6.0, RY + 12.0, 74.0)     # над руинами — по этому кругу кружат
BODY = (RX, RY - 10.6, RZ + 1.15)       # лежит у южной стены руин
EGG = (RX, RY - 13.6, RZ)               # под крылом, на траве


def _cz(x, y, z, clear=1.8):
    """Высота камеры: не ниже clear над землёй (долина неровная)."""
    return (x, y, max(z, S0._top(round(x), round(y)) + 1 + clear))


def _circle(f0, f1, r, z, ph, rise_at):
    """Путь по кругу над плато; перед уходом в свет — свечой вверх."""
    pts = []
    for f in range(f0, f1 + 1, 6):
        a = ph + (f - f0) * 0.012
        up = max(0.0, f - (rise_at - 30)) * 0.55
        pts.append((f, (SKY_C[0] + r * math.cos(a), SKY_C[1] + r * math.sin(a), z + up)))
    return pts


def _lying(d):
    """Лежит: шея и голова к земле, крылья опущены, правое накрывает яйцо."""
    st = dragon.rest_state(0.0)
    st["neck"] = [(0.10, 0.0, 0.0)] * len(st["neck"])
    st["head"] = (0.0, 0.0, 0.0)
    st["jaw"] = 0.02
    st["bob"] = 0.0
    st["wing"] = (0.2, 0.25, -0.42)
    st["wingtip"] = 0.55
    st["tail"] = [(0.0, math.radians(-6.0), 0.0)] * len(st["tail"])
    st["rearleg"], st["rearlegtip"], st["rearfoot"] = 1.9, 1.2, 0.2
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
        path = _circle(S0.F_LIVE, t + 2, 22.0 + 6 * i, SKY_C[2] + 7 * i, 2.1 * i, t)
        d = S0.picture_dragon(f"DragonA{i}", path, S0.F_LIVE, t + 2, scale=0.9 + 0.1 * i,
                              period=2.2, phase=0.25 * i)
        S0.dissolve(d, t, camera=view, seed=40 + i)
    look.camera_move(camA, [
        (F0, _cz(RX - 24.0, RY - 46.0, RZ + 5.0), (RX + 8.0, RY + 10.0, SKY_C[2]), 28),
        (T_B, _cz(RX - 22.0, RY - 44.0, RZ + 4.5), (RX + 8.0, RY + 10.0, SKY_C[2] + 6), 28),
    ], ease="EASE_IN_OUT")

    # B: последний — лежит у руин, крыло над яйцом
    last = dragon.build("DragonLast", location=BODY, facing=90.0)
    st = _lying(last)
    for f in (F0, T_LAST - 30):
        dragon.hold_state(last, f, st, loc=BODY, turn=90.0)
    # дышит: бока чуть поднимаются, голова приподнимается и ложится
    for k, f in enumerate(range(T_B, T_LAST - 30, 24)):
        b = dict(st)
        b["neck"] = [(0.10 - 0.05 * (k % 2), 0.0, 0.0)] * len(st["neck"])
        dragon.hold_state(last, f, b, loc=(BODY[0], BODY[1], BODY[2] + 0.06 * (k % 2)),
                          turn=90.0)
    # перед уходом — поднимает голову к небу
    up = dict(st)
    up["neck"] = [(-0.16, 0.0, 0.0)] * len(st["neck"])
    dragon.hold_state(last, T_LAST - 8, up, loc=BODY, turn=90.0)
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
    ash = [(0.05, 0.045, 0.04), (0.11, 0.09, 0.07), (0.08, 0.07, 0.06)]
    rnd = random.Random(9)
    for k in range(46):
        a = k / 46 * 2 * math.pi + rnd.uniform(-0.05, 0.05)
        r = rnd.uniform(2.6, 4.4)
        p = (EGG[0] + r * math.cos(a), EGG[1] + r * math.sin(a), float(RZ))
        if abs(p[0] - RX) < 8.5 and p[1] > RY - 7.5:
            continue                          # не на стене руин
        blood.stain(f"Ash{k:02d}", p, (0, 0, 1), T_RING + rnd.randint(0, 22),
                    size=rnd.uniform(0.7, 1.3), seed=300 + k, palette=ash, grow=14)

    look.camera_move(camB, [
        (T_B, _cz(RX + 8.5, RY - 24.0, RZ + 3.6), (RX, RY - 11.6, RZ + 1.6), 30),
        (T_RING, _cz(RX + 7.0, RY - 22.0, RZ + 3.0), (RX, RY - 12.6, RZ + 1.0), 32),
        (F1, _cz(RX + 3.6, RY - 19.0, RZ + 1.8, 1.2), (EGG[0], EGG[1], RZ + 0.5), 38),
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
