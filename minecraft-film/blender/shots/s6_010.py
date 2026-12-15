"""s6_010 · Шаги на лестнице (9 с = 216 кадров). «The Descent».

A (1–100): из колодца башни: по винтовой лестнице поднимаются злодеи —
первым Жнец (фиолетовая аура освещает ступени), за ним Херобрин, Двойник и
Багровый. Тени ползут по стене.
B (101–192): наверху, в комнате яйца: Хранительница на коленях у постамента,
глаза закрыты. Сердце яйца стучит всё чаще. Она открывает глаза, встаёт,
опираясь на посох, и обходит постамент — навстречу лестнице.
"""

import math

from mcfilm import anim, look, props3d, sets, sfx

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6

F0, F1 = 1, 216
T_B = 101
T_OPEN = T_B + 16
T_RISE = T_B + 34
T_WALK = T_B + 49
CLIMB = (("reaper", 24.0), ("herobrine", 23.0), ("double", 22.0), ("crimson", 21.0))


def _tangent(u):
    a = math.radians(-90.0 + (u + 0.5) * 22.5)
    return anim.Anim.heading(-math.sin(a), math.cos(a))


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "AB"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"])]
    view = look.view_proxy(cuts)
    beats = S6.beats_every(T_B - 30, F1 + 10, gap=26.0, accel=0.9, min_gap=11.0)
    env = S6.room(F0, F1, view=view, beats=beats, aura_rate=6.0)
    Z, G = env["Z"], env["G"]

    # ================= злодеи на лестнице =================
    vs = []
    for i, (key, u0) in enumerate(CLIMB):
        p = sets.keep_point(u0, Z)
        a = S6.villain(key, frame=F0, loc=p, turn=_tangent(u0))
        a.pose(F0, "idle")
        f = sets.keep_climb(a, F0 + 4 + i * 5, u0, u0 + 3.0, Z, speed=2.0)
        a.pose(f + 2, "idle", extra={"head": (-10, 0, 0)})
        a.life(F0, F1, seed=6010 + i, amount=0.3)
        if key == "herobrine":
            a.face(F0, brows="angry", lids=0.1)
        a.finish()
        vs.append(a)
    # шаги слышны и наверху — гулко, по камню
    for k, f in enumerate(range(T_B - 4, F1, 14)):
        sfx.at(f, f"step/stone{1 + k % 6}", vol=0.35, pitch=0.8, flat=True)

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(*S2.KEEPER_AT, Z + S2.RING), turn=180.0)
    kneel = {**S2.KNEEL, "arm_up.R": (-30, 0, -6), "arm_lo.R": (-50, 0, 0)}
    k.pose(F0, kneel)
    k.face(F0, lids=1.0, brows=0, mouth=0.0)
    k.pose(T_OPEN - 2, kneel)
    k.face(T_OPEN - 1, lids=1.0)
    k.face(T_OPEN + 3, lids=0.0, brows="down")
    k.pose(T_OPEN + 6, {**kneel, "head": (-6, -18, 4)}, easing="EASE_IN_OUT")
    k.pose(T_OPEN + 14, {**kneel, "head": (-8, -24, 4)})
    # встаёт, опираясь на посох
    k.pose(T_RISE, {**kneel, "chest": (18, 0, 0), "head": (-10, -16, 0),
                    "arm_up.R": (-40, 0, -4), "arm_lo.R": (-30, 0, 0)}, easing="EASE_IN_OUT")
    k.pose(T_RISE + 14, "hold", extra={"head": (-4, -14, 0)}, easing="EASE_IN_OUT")
    k.face(T_RISE + 10, brows="angry", lids=0.15)
    k.place(T_WALK - 2, turn=180.0)
    k.walk(T_WALK, [(*S2.KEEPER_AT, Z + S2.RING), (2.3, 21.4, G), (2.2, 23.5, G),
                    (*S6.K_IN, G)], speed=2.5)
    k.life(F0, F1, seed=6015, amount=0.3, gaze=False)
    k.finish()
    sfx.at(T_OPEN, "ambient/cave/cave5", vol=0.5, flat=True)

    # ================= камеры =================
    # A: из колодца, камера проезжает мимо цепи с фонарями (цепь — «шторка»
    # на переднем плане) и поднимается вслед за злодеями по виткам лестницы
    look.camera_move(cams["A"], [
        (F0, (1.5, 20.8, Z + 26.4), (1.4, 26.6, Z + 24.9), 24),
        (50, (0.3, 20.0, Z + 27.0), (-0.6, 26.6, Z + 26.5), 25),
        (T_B - 1, (-1.0, 19.4, Z + 27.8), (-3.0, 25.4, Z + 27.9), 26),
    ], ease="EASE_IN_OUT", shake=0.01, seed=6011)
    # B: с северо-востока (над лестничным проёмом): лицо Хранительницы 3/4,
    # справа светится яйцо, за ними — юго-западное окно с красной луной
    look.camera_move(cams["B"], [
        (T_B, (3.4, 24.7, G + 1.45), (0.35, 21.6, G + 1.3), 36),
        (T_WALK, (3.4, 24.75, G + 1.45), (0.7, 21.6, G + 1.45), 32),
        (T_WALK + 36, (3.6, 25.2, G + 1.5), (2.1, 22.4, G + 1.4), 28),
        (F1, (3.9, 25.7, G + 1.55), (0.7, 24.2, G + 1.5), 28),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6012)
    S2.cuts(cuts)
    _ = (props3d, S5)
    return dict(frames=(F0, F1))
