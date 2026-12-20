"""s4_040 · «Ешь и не думай» (10 с = 240 кадров).

Белый спокойно кивает: да. Протягивает ладонь — 1DEX1 нехотя отдаёт
деревянный меч, Белый кладёт его подальше, за спину, на дорожку стены, и
придвигает к 1DEX1 пирог. 1DEX1 откусывает и с полным ртом разводит руками:
и что это значит? Белый жуёт и смотрит вдаль.

Камеры: A — двое спереди (со двора, в воздухе); B — 1DEX1 крупно.
"""

import os

import bpy

from mcfilm import items, particles, paths, sfx, look

from shots import s4_common as S4

F0, F1 = 1, 240
T_NOD = 18
T_PALM = 50
T_GIVE = 70
T_SWAP = 80
T_BEHIND = 104
T_LAY = 114
T_PUSH = 132
T_GRAB_PIE = 160
T_BITE = 172
T_CUT = 168
T_SHRUG = 196
BEHIND = (31.85, -34.85)
PIE_TO = (30.95, -33.55)


def _vis(ob, f_on, f_off):
    for fr, hid in ((f_on - 1, True), (f_on, False), (f_off, False), (f_off + 1, True)):
        if fr < 1:
            continue
        ob.hide_render = hid
        ob.keyframe_insert("hide_render", frame=fr)


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK
    pie_png = os.path.join(paths.FILM, "props", "pumpkin_pie_bitten2.png")

    # --- 1DEX1: меч в левой руке (с конца s4_030) ---
    d = S4.dex(Z, pie=False)
    sw_dex = items.hold(d.ch, items.build("wooden_sword", obj_name="Squire_sword_dex"), "L",
                        tilt=20)
    pie_hand = items.hold(d.ch, items.build(pie_png, px=0.032, grip=(8, 14),
                                            obj_name="Pie_hand"), "R", tilt=0)
    ask = {"head": (2, 38, 4), "arm_up.L": (-24, 0, 16), "arm_lo.L": (-46, 0, 0),
           "arm_up.R": (-10, 0, -10), "arm_lo.R": (-50, 0, 0)}
    S4.seat(d, F0, S4.DEX_X, Z, extra=ask)
    d.face(F0, brows="up", mouth=0.05)
    d.pose(T_NOD + 20, S4.SIT, extra=dict(ask, head=(4, 36, 0)))
    d.face(T_NOD + 16, brows="up", mouth=0.35)                     # обрадовался
    d.face(T_PALM + 6, brows="sad", mouth=0.0)                     # ...а, меч отдать
    give = {"head": (8, 30, 0), "chest": (4, 14, 0), "arm_up.L": (-62, 0, -46),
            "arm_lo.L": (-34, 0, 0), "arm_up.R": (-8, 0, -6), "arm_lo.R": (-30, 0, 0)}
    d.pose(T_GIVE, S4.SIT, extra=give, easing="EASE_IN_OUT")
    d.pose(T_SWAP + 6, S4.SIT, extra=dict(give, **{"arm_up.L": (-56, 0, -40)}))
    d.pose(T_SWAP + 22, S4.SIT, extra={"head": (6, 30, 0)}, easing="EASE_IN_OUT")
    d.pose(T_PUSH + 6, S4.SIT, extra={"head": (26, 14, 0)}, easing="EASE_IN_OUT")   # на пирог
    d.face(T_PUSH + 8, brows="one_up", mouth=0.1)
    # берёт пирог и откусывает
    take = {"head": (26, 10, 0), "chest": (10, 0, -6), "arm_up.R": (-34, 0, 24),
            "arm_lo.R": (-24, 0, 0)}
    d.pose(T_GRAB_PIE, S4.SIT, extra=take, easing="EASE_IN_OUT")
    d.pose(T_BITE - 4, S4.SIT, extra=S4.EAT, easing="EASE_OUT")
    d.face(T_BITE - 5, mouth=0.7)
    d.face(T_BITE, mouth=0.0)
    d.pose(T_BITE + 6, S4.SIT, extra=dict(S4.HOLD_PIE, head=(4, 20, 0)))
    for k, fr in enumerate(range(T_BITE + 4, F1, 6)):
        d.face(fr, mouth=0.32 if k % 2 == 0 else 0.08)              # полный рот
    for fr in (T_BITE, T_BITE + 12, T_BITE + 24):
        sfx.at(fr, "random/eat", obj=d.rig, vol=0.5)
    # разводит руками: «и что это значит?»
    shrug = {"head": (-4, 30, 8), "arm_up.R": (-30, 0, -46), "arm_lo.R": (-50, 0, 0),
             "arm_up.L": (-30, 0, 46), "arm_lo.L": (-50, 0, 0), "chest": (-4, 0, 0)}
    d.pose(T_SHRUG, S4.SIT, extra=shrug, easing="EASE_OUT")
    d.pose(T_SHRUG + 10, S4.SIT, extra=dict(shrug, head=(-6, 30, -6)))
    d.face(T_SHRUG, brows="up")
    d.pose(F1, S4.SIT, extra=dict(shrug, head=(0, 28, 0)))
    d.life(F0, F1, seed=440, amount=0.3, blinks=True, gaze=False)
    d.finish()

    # --- Белый ---
    w = S4.white(Z)
    sw_w = items.hold(w.ch, items.build("wooden_sword", obj_name="Squire_sword_white"), "L",
                      tilt=20)
    base = {"head": (2, -42, 0)}
    S4.seat(w, F0, S4.WHITE_X, Z, extra=base)
    w.pose(T_NOD, S4.SIT, extra={"head": (2, -40, 0)})
    w.pose(T_NOD + 8, S4.SIT, extra={"head": (16, -40, 0)}, easing="EASE_IN_OUT")   # да
    w.pose(T_NOD + 18, S4.SIT, extra={"head": (2, -40, 0)}, easing="EASE_IN_OUT")
    palm = {"head": (10, -40, 0), "arm_up.L": (-52, 0, -26), "arm_lo.L": (-34, 0, 0),
            "chest": (2, -10, 0)}
    w.pose(T_PALM, S4.SIT, extra=palm, easing="EASE_IN_OUT")
    w.pose(T_SWAP, S4.SIT, extra=dict(palm, **{"arm_up.L": (-56, 0, -30)}))
    # за спину, на дорожку
    behind = {"chest": (6, -30, 10), "head": (14, -60, 0), "arm_up.L": (32, 0, 30),
              "arm_lo.L": (-12, 0, 0)}
    w.pose(T_BEHIND, S4.SIT, extra=behind, easing="EASE_IN_OUT")
    w.pose(T_LAY, S4.SIT, extra=dict(behind, **{"arm_up.L": (38, 0, 24)}))
    sfx.at(T_LAY, "dig/wood3", pos=(*BEHIND, top), vol=0.3, pitch=1.3)
    # придвигает пирог
    push0 = {"chest": (14, -6, 12), "head": (26, -26, 0), "arm_up.L": (-30, 0, -24),
             "arm_lo.L": (-12, 0, 0)}
    w.pose(T_PUSH - 4, S4.SIT, extra=push0, easing="EASE_IN_OUT")
    w.pose(T_PUSH + 12, S4.SIT, extra=dict(push0, **{"arm_up.L": (-34, 0, -36)}))
    w.pose(T_PUSH + 30, S4.SIT, extra={"head": (6, -16, 0)}, easing="EASE_IN_OUT")
    # жуёт и смотрит вдаль
    w.pose(T_SHRUG, S4.SIT, extra={"head": (-4, -8, 0)}, easing="EASE_IN_OUT")
    w.pose(F1, S4.SIT, extra={"head": (-6, 4, 0)}, easing="EASE_IN_OUT")
    for k, fr in enumerate(range(T_PUSH + 30, F1, 8)):
        w.face(fr, mouth=0.18 if k % 2 == 0 else 0.03)
    w.life(F0, F1, seed=441, amount=0.3, blinks=True, gaze=False)
    w.finish()

    # --- предметы: меч из руки в руку, на дорожку; пирог двигается и в руку ---
    lay = items.build("wooden_sword", obj_name="Squire_sword_behind")
    S4.lie(lay, (*BEHIND, top), yaw=135)     # как в s4_050: лезвие на запад
    _vis(sw_dex, F0, T_SWAP - 1)
    _vis(sw_w, T_SWAP, T_LAY - 1)
    _vis(lay, T_LAY, F1 + 1)
    pie_down = items.build(pie_png, px=0.032, grip=(8, 14), obj_name="Pie_on_wall")
    S4.lie(pie_down, (*S4.PIE_AT, top), yaw=10)
    z = pie_down.location.z
    for fr, (x, y) in ((T_PUSH, S4.PIE_AT), (T_PUSH + 12, PIE_TO)):
        pie_down.location = (x, y, z)
        pie_down.keyframe_insert("location", frame=fr)
    _vis(pie_down, F0, T_GRAB_PIE)
    _vis(pie_hand, T_GRAB_PIE + 1, F1 + 1)
    sfx.at(T_PUSH + 2, "dig/stone2", pos=(*S4.PIE_AT, top), vol=0.2, pitch=1.4)
    sc = bpy.context.scene
    sc.frame_set(T_BITE)
    p = pie_hand.matrix_world.translation.copy()
    sc.frame_set(F0)
    particles.burst("Crumbs", tuple(p), T_BITE, kind="chip", count=6, speed=(0.3, 0.9),
                    life=(8, 14), size=(0.03, 0.02), gravity=-7.0, camera=particles.auto_view(),
                    seed=44, radius=0.05)

    # --- камеры ---
    camA = S4.camera("CamA", 34)
    look.camera_move(camA, [
        (F0, (31.2, -29.6, top + 1.15), (31.3, -33.4, top + 0.6), 34),
        (T_CUT, (31.35, -29.8, top + 1.1), (31.3, -33.4, top + 0.6), 36),
    ], ease="EASE_IN_OUT", shake=0.008, seed=440)
    camB = S4.camera("CamB", 50)
    look.camera_move(camB, [
        (T_CUT, (30.15, -31.2, top + 1.05), (S4.DEX_X, -33.3, top + 0.9), 50),
        (F1, (30.3, -31.35, top + 1.0), (S4.DEX_X + 0.3, -33.3, top + 0.85), 44),
    ], ease="EASE_IN_OUT", shake=0.006, seed=441)
    S4.cuts([(F0, camA), (T_CUT, camB)])
    return dict(frames=(F0, F1))
