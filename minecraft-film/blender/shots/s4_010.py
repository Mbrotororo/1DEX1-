"""s4_010 · На стене (10 с = 240 кадров). Музыка «Colossus».

Красная луна над лесом. Камера опускается от луны на стену: Белый один
сидит на краю дорожки, свесив ноги во двор. По стене идёт 1DEX1 с половиной
пирога, садится рядом и кладёт пирог между ними. Белый косится на пирог,
потом на 1DEX1 — едва заметный кивок.

Камеры: A — со стороны двора (в воздухе): с луны вниз на Белого, 1DEX1
входит слева; B — ближе, двое на стене, луна и лес за ними.
"""

import math
import os

from mathutils import Vector

from mcfilm import items, look, paths, sfx

from shots import s4_common as S4

F0, F1 = 1, 240
T_CUT = 120


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK

    # --- Белый сидит с начала ---
    w = S4.white(Z)
    S4.seat(w, F0, S4.WHITE_X, Z, extra={"head": (8, 0, 0)})
    w.face(F0, brows=0, mouth=0.0)
    w.pose(70, S4.SIT, extra={"head": (6, -4, 0)})
    w.pose(96, S4.SIT, extra={"head": (4, -38, 0)}, easing="EASE_IN_OUT")   # на шаги
    w.pose(150, S4.SIT, extra={"head": (14, -30, 0)}, easing="EASE_IN_OUT")  # на пирог
    w.pose(176, S4.SIT, extra={"head": (2, -44, 0)}, easing="EASE_IN_OUT")   # на 1DEX1
    w.pose(186, S4.SIT, extra={"head": (12, -44, 0)})                         # кивок
    w.pose(196, S4.SIT, extra={"head": (2, -40, 0)})
    w.pose(F1, S4.SIT, extra={"head": (6, -6, 0)}, easing="EASE_IN_OUT")
    w.life(F0, F1, seed=401, amount=0.4, blinks=True, gaze=False)
    w.finish()

    # --- 1DEX1 идёт по стене с пирогом, садится ---
    d = S4.dex(Z)
    start = (23.6, -34.5, top)
    d.place(F0, start, turn=90.0)
    # поворот к месту — правее меча на дорожке (через (29.6, …) шаги шли по нему)
    t = d.walk(30, [start, (30.15, -34.45, top), (S4.DEX_X, -33.75, top)], speed=1.5,
               override=S4.HOLD_PIE)
    d.place(t, turn=d._turn)
    d.place(t + 8, turn=180.0)
    d.pose(t + 8, "idle", extra=S4.HOLD_PIE)
    # садится: присел, ноги вперёд за край
    T_SIT = t + 12
    d.pose(T_SIT, "crouch", extra=S4.HOLD_PIE, easing="EASE_IN")
    # присел у самого края: оттуда голени уходят за край, а не сквозь него
    # (из присяда в 37 см от края шли сквозь кладку до 11 см)
    d.place(T_SIT, (S4.DEX_X, -33.30, top))
    S4.seat(d, T_SIT + 10, S4.DEX_X, Z, extra=S4.HOLD_PIE)
    print("s4_010: T_SIT", T_SIT)
    sfx.at(T_SIT + 10, "step/stone1", obj=d.rig, vol=0.5)
    # кладёт пирог между ними
    T_PUT = T_SIT + 24
    put = {"arm_up.R": (-34, 0, 30), "arm_lo.R": (-20, 0, 0), "chest": (10, 0, -6),
           "head": (14, 26, 0)}
    d.pose(T_PUT, S4.SIT, extra=put, easing="EASE_IN_OUT")
    d.pose(T_PUT + 12, S4.SIT, extra={"head": (4, 34, 0)}, easing="EASE_IN_OUT")
    d.face(T_PUT + 10, brows="one_up", mouth=0.25)
    d.pose(F1, S4.SIT, extra={"head": (6, 10, 0)}, easing="EASE_IN_OUT")
    d.life(F0, F1, seed=402, amount=0.35, blinks=True, gaze=False)
    d.finish()

    # пирог: в руке до T_PUT, потом лежит между ними
    pie_down = items.build(os.path.join(paths.FILM, "props", "pumpkin_pie_bitten2.png"),
                           px=0.032, grip=(8, 14), obj_name="Pie_on_wall")
    S4.lie(pie_down, (*S4.PIE_AT, top), yaw=10)
    for ob, vis in ((d.pie, (F0, T_PUT)), (pie_down, (T_PUT + 1, F1 + 1))):
        for fr, hid in ((vis[0] - 1, True), (vis[0], False), (vis[1], False), (vis[1] + 1, True)):
            if fr < 1:
                continue
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
    sfx.at(T_PUT, "dig/stone1", pos=(*S4.PIE_AT, top), vol=0.25, pitch=1.3)

    # деревянный меч оруженосца лежит слева от 1DEX1
    sw = items.build("wooden_sword", obj_name="Squire_sword")
    S4.lie(sw, (*S4.SWORD_AT, top), yaw=S4.SWORD_YAW)

    # --- камеры ---
    mv = Vector(look.sun_vector(S4.MOON_EL, S4.MOON_AZ))
    camA = S4.camera("CamA", 30)
    pA = Vector((31.8, -26.6, Z + 16.4))
    look.camera_move(camA, [
        (F0, tuple(pA + Vector((0, 0, 0.8))), tuple(pA + mv * 60), 30),
        (44, tuple(pA + Vector((0, 0, 0.3))), (31.6, -33.6, top + 1.4), 30),
        (T_CUT, tuple(pA + Vector((-0.4, -0.6, 0.0))), (30.9, -33.6, top + 0.8), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=410)
    camB = S4.camera("CamB", 34)
    look.camera_move(camB, [
        (T_CUT, (31.0, -29.6, top + 1.2), (31.3, -33.4, top + 0.55), 34),
        (F1, (31.25, -29.9, top + 1.15), (31.3, -33.4, top + 0.6), 36),
    ], ease="EASE_IN_OUT", shake=0.008, seed=411)
    S4.cuts([(F0, camA), (T_CUT, camB)])
    _ = math
    return dict(frames=(F0, F1))
