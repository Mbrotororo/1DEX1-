"""s2_040 · «Тише!» (10 с = 240 кадров). Музыка «Impending Boom».

1DEX1 вылезает из проёма лестницы на севере комнаты и идёт к яйцу, громко
топая: колени высоко, пятками в пол, из-под ног пыль. Хранительница, не
открывая глаз, хмурится и поднимает палец к губам. 1DEX1 замирает на
полушаге — на одной ноге, руки в стороны, фонарь качается, глаза круглые.
Хранительница показывает на яйцо, потом на своё ухо: оно слушает.
1DEX1 медленно опускает ногу на носок. Потом показывает на яйцо, на своё ухо
и корчит рожу: одна бровь вверх, рот кривится. Яйцо? Слушает?

Камеры: A — общий с запада в профиль (он слева, она справа, яйцо между);
C — 1DEX1 замер на одной ноге (во весь рост, с юго-востока);
B — Хранительница крупно (яйцо → ухо); D — 1DEX1 крупно: передразнивает.
"""

import math

from mcfilm import anim, look, particles, sets, sfx

from shots import s2_common as S2

F0, F1 = 1, 240


def _lerp(p, q, t):
    return tuple(p[i] + (q[i] - p[i]) * t for i in range(len(p)))


def _stomps(a, f, p0, p1, n, dur, arm, *, camera, stop_lift=False):
    """Топает от p0 к p1 за n шагов (кадров на шаг dur). Колено высоко,
    удар пяткой с пылью. stop_lift — последний шаг только поднять ногу.
    Возвращает (кадр конца, [кадры ударов])."""
    turn = a._turn
    hits = []
    for i in range(n):
        side, other = ("R", "L") if i % 2 == 0 else ("L", "R")
        f0 = f + i * dur
        sw = 1 if side == "R" else -1
        lift = {f"leg_up.{side}": (-58, 0, 0), f"leg_lo.{side}": (78, 0, 0),
                f"leg_up.{other}": (6, 0, 0), f"leg_lo.{other}": (8, 0, 0),
                "chest": (-6, 6 * sw, 0), "head": (-4, -4 * sw, 0),
                "arm_up.R": (-30 * sw, 0, -6), "arm_lo.R": (-30, 0, 0), **arm}
        a.pose(f0 + 4, lift, easing="EASE_OUT")
        if stop_lift and i == n - 1:
            return f0 + 4, hits
        slam = {f"leg_up.{side}": (-16, 0, 0), f"leg_lo.{side}": (4, 0, 0),
                f"leg_up.{other}": (12, 0, 0), f"leg_lo.{other}": (16, 0, 0),
                "chest": (8, -4 * sw, 0), "head": (6, 0, 0), "drop": 1.2,
                "arm_up.R": (16 * sw, 0, -6), "arm_lo.R": (-14, 0, 0), **arm}
        a.pose(f0 + dur - 2, slam, interp="LINEAR")
        q0 = _lerp(p0, p1, i / n)
        q1 = _lerp(p0, p1, (i + 1) / n)
        a.place(f0 + 2, q0, turn)
        a.place(f0 + dur - 2, q1, turn)
        hits.append(f0 + dur - 2)
        sfx.mark(a.rig, f0 + dur - 2, "land", amp=1.0)          # ТОП пяткой
        sfx.at(f0 + dur - 2, "synth/thud", obj=a.rig, vol=0.45, var=0.06)
        foot = _lerp(q0, q1, 1.0)
        particles.burst(f"Stomp{i}", (foot[0], foot[1], foot[2] + 0.05), f0 + dur - 2,
                        kind="poof", count=6, speed=(0.4, 1.0), life=(8, 14),
                        size=(0.12, 0.2), gravity=0.2, camera=camera, seed=40 + i,
                        radius=0.18)
    return f + n * dur, hits


def build():
    camA = look.camera("CamA", lens=22, loc=(-3.6, 22.9, 0.0))
    camB = look.camera("CamB", lens=30, loc=(-2.6, 23.9, 0.0))
    camC = look.camera("CamC", lens=30, loc=(2.9, 23.4, 0.0))
    camD = look.camera("CamD", lens=45, loc=(-0.9, 24.0, 0.0))
    T_C, T_B, T_D = 80, 108, 170
    view = look.view_proxy([(F0, camA), (T_C, camC), (T_B, camB), (T_D, camD)])
    room = S2.build_room(F0, F1, camera=view)
    Z = room["Z"]
    k, a = room["keeper"], room["dex"]
    ARM = sets.LANTERN_ARM
    props_lan = room["dex_lantern"]
    from mcfilm import props3d
    props3d.lantern_sway(props_lan, F0, F1 + 10, amp=7.0, period=24, seed=7)

    # ================= 1DEX1: последние ступени, на пол, топает =================
    # ступень 39 — целый блок, пол комнаты на метр выше: дошёл до края — запрыгнул
    p0, p1 = sets.keep_point(38.6, Z), sets.keep_point(38.9, Z)
    a.place(F0, p0, turn=anim.Anim.heading(p1[0] - p0[0], p1[1] - p0[1]))
    a.face(F0, brows=0, mouth=0.2)
    f = sets.keep_climb(a, F0, 38.6, 39.5, Z, speed=1.7, turn_rate=540, override=ARM)
    # приземлился у северной стены (0,55 м) и, присев, разворачивается на юг:
    # правая рука не отведена назад — иначе в развороте локтем в стену
    f = a.hop_to(f, (*S2.ARRIVE, Z + S2.FLOOR), height=0.25,
                 override=dict(ARM, **{"arm_up.R": (-10, 0, -6), "arm_lo.R": (-24, 0, 0)}))
    south = a._turn + ((anim.Anim.heading(S2.DEX_STOP[0] - S2.ARRIVE[0],
                                           S2.DEX_STOP[1] - S2.ARRIVE[1]) - a._turn + 180)
                       % 360 - 180)
    a.place(f + 4, turn=south)
    a._turn = south
    a.face(f, mouth=0.0)
    T_ST = f + 4
    p0 = (*S2.ARRIVE, Z + S2.FLOOR)
    # 3 удара из 4 шагов: после третьего он ровно на DEX_STOP, четвёртый — только подъём ноги
    p1 = (S2.ARRIVE[0] + (S2.DEX_STOP[0] - S2.ARRIVE[0]) * 4 / 3,
          S2.ARRIVE[1] + (S2.DEX_STOP[1] - S2.ARRIVE[1]) * 4 / 3, Z + S2.FLOOR)
    T_FREEZE, hits = _stomps(a, T_ST, p0, p1, 4, 11, ARM, camera=view, stop_lift=True)
    # --- замер на одной ноге: руки в стороны, глаза круглые, чуть качается ---
    FREEZE = {"leg_up.L": (-58, 0, 0), "leg_lo.L": (78, 0, 0),
              "leg_up.R": (4, 0, 0), "leg_lo.R": (6, 0, 0),
              "chest": (-4, 0, 0), "head": (-6, 0, 0),
              "arm_up.R": (-10, 0, -72), "arm_lo.R": (-18, 0, 0),
              "arm_up.L": (-10, 0, 66), "arm_lo.L": (-24, 0, 0)}
    a.pose(T_FREEZE + 3, FREEZE, easing="EASE_OUT")
    a.face(T_FREEZE, brows="up", lids=0.0, mouth=0.25)
    for i, f in enumerate(range(T_FREEZE + 6, T_FREEZE + 44, 9)):
        a.tilt(f, x=0.0, y=(2.5 if i % 2 else -2.5))
        a.pose(f, {**FREEZE, "chest": (-4, 0, (4 if i % 2 else -4))})
    T_DOWN = T_FREEZE + 46
    a.tilt(T_DOWN, 0.0, 0.0)
    a.pose(T_DOWN, FREEZE)
    a.pose(T_DOWN + 16, {"leg_up.L": (-8, 0, 0), "leg_lo.L": (14, 0, 0),
                         "arm_up.R": (-6, 0, -20), "arm_up.L": (-6, 0, 20),
                         **ARM, "chest": (6, 0, 0), "head": (4, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_DOWN + 10, mouth=0.05)
    sfx.mark(a.rig, T_DOWN + 16, "step", amp=0.15)              # на носочек, тихо
    a.pose(T_DOWN + 26, "idle", extra={**ARM, "head": (8, 0, 0)})
    a.face(T_DOWN + 22, brows=0, mouth=0.0)

    # ================= Хранительница =================
    k.pose(F0, S2.KNEEL)
    k.face(hits[0], brows="down")
    T_HUSH = hits[2] - 4
    k.pose(T_HUSH, S2.KNEEL)
    k.pose(T_HUSH + 10, S2.HUSH, easing="EASE_OUT")
    sfx.at(T_HUSH + 9, "synth/shh", obj=k.rig, vol=0.4, var=0.0)
    k.pose(T_HUSH + 44, S2.HUSH)
    T_POINT = T_HUSH + 44
    k.pose(T_POINT + 10, S2.POINT_EGG, easing="EASE_IN_OUT")
    k.face(T_POINT + 4, brows=0)
    k.pose(T_POINT + 24, S2.POINT_EGG)
    k.pose(T_POINT + 34, S2.TO_EAR, easing="EASE_IN_OUT")
    k.pose(T_POINT + 54, S2.TO_EAR)
    k.pose(T_POINT + 66, S2.KNEEL, easing="EASE_IN_OUT")

    # ================= 1DEX1 передразнивает =================
    T_M = T_POINT + 62
    a.pose(T_M, "idle", extra={**ARM, "head": (8, 0, 0)})
    a.pose(T_M + 8, "idle", extra={**ARM, "arm_up.R": (-62, 0, 4), "arm_lo.R": (-8, 0, 0),
                                   "head": (6, 0, 0)}, easing="EASE_OUT")
    a.pose(T_M + 18, "idle", extra={**ARM, "arm_up.R": (-62, 0, 4), "arm_lo.R": (-8, 0, 0),
                                    "head": (6, 0, 0)})
    EAR = {**ARM, "arm_up.R": (-40, 0, -58), "arm_lo.R": (-118, 0, 0), "head": (0, 0, -14)}
    a.pose(T_M + 28, "idle", extra=EAR, easing="EASE_IN_OUT")
    a.face(T_M + 30, brows="one_up", mouth=0.22)
    a.pose(T_M + 40, "idle", extra={**EAR, "head": (-4, 6, -18)})
    a.pose(T_M + 58, "idle", extra={**EAR, "head": (-4, 10, -20)})
    a.face(T_M + 58, brows="one_up", mouth=0.3)
    a.pose(F1, "idle", extra={**EAR, "head": (-2, 8, -16)})

    k.life(F0, F1, seed=401, amount=0.35, blinks=False, gaze=False)
    a.life(F0, F1, seed=402, amount=0.5)
    k.finish()
    a.finish()

    S2.night_look(F0, F1, Z)
    G = Z + S2.FLOOR
    look.camera_move(camA, [
        (F0, (-3.6, 22.9, G + 1.9), (0.5, 23.0, G + 1.15), 22),
        (T_C - 1, (-3.4, 23.1, G + 1.85), (0.5, 23.1, G + 1.1), 23),
    ], ease="EASE_IN_OUT", shake=0.015, seed=141)
    look.camera_move(camC, [
        (T_C, (2.9, 23.4, G + 1.0), (0.45, 25.6, G + 0.95), 30),
        (T_B, (2.75, 23.55, G + 1.05), (0.45, 25.6, G + 1.0), 32),
    ], ease="EASE_IN_OUT", shake=0.012, seed=142)
    look.camera_move(camB, [
        (T_B, (-2.6, 23.9, G + 1.7), (0.5, 21.5, G + 1.3), 30),
        (T_D, (-2.45, 23.8, G + 1.68), (0.5, 21.5, G + 1.35), 33),
    ], ease="EASE_IN_OUT", shake=0.01, seed=143)
    look.camera_move(camD, [
        (T_D, (-1.0, 23.9, G + 1.35), (0.45, 25.6, G + 1.4), 36),
        (F1, (-0.85, 24.0, G + 1.35), (0.45, 25.6, G + 1.45), 42),
    ], ease="EASE_IN_OUT", shake=0.01, seed=144)
    S2.cuts([(F0, camA), (T_C, camC), (T_B, camB), (T_D, camD)])
    print(f"s2_040: st={T_ST} hits={hits} freeze={T_FREEZE} hush={T_HUSH} point={T_POINT} "
          f"down={T_DOWN} mimic={T_M}")
    return dict(frames=(F0, F1))
