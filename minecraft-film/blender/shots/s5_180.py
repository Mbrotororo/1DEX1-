"""s5_180 · Портал (5 с = 120 кадров).

A (1–44): снизу, из-за спины стоящего на колене Грея: Командор с занесённым
трезубцем — и за его спиной в воздухе раскрывается фиолетовая воронка.
Свет портала ложится ему на спину.
B (45–80): лицо Командора: он чувствует, глаза уходят в сторону, голова — через
плечо. За ним из воронки выходит Херобрин (белые глаза, красный меч).
C (81–120): сбоку: Командор резко разворачивается и рубит сверху — Херобрин
принимает удар на меч. Лязг, искры. (Дальше — s5_190.)
"""

import math
import random

from mcfilm import anim, particles, sfx

from shots import s5_common as S5
from shots.s5_170 import C5, G4, P, U, TURN_G, ARMS, _heading, _near, lying_props

F0, F1 = 1, 120
T_B, T_C = 45, 81
T_OPEN = 12
T_SENSE = 30
T_OUT = 50                        # Херобрин выходит из воронки
T_TURN = 84
T_CHOP = 90
PORTAL = (C5[0] + U[0] * 2.4, C5[1] + U[1] * 2.4)
H1 = (C5[0] + U[0] * 1.3, C5[1] + U[1] * 1.3)
LIFT = {"arm_up.R": (-178, 0, -4), "arm_lo.R": (-12, 0, 0), "chest": (-12, 0, 0),
        "head": (12, 0, 0), "arm_up.L": (-20, 0, 18)}


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z = env["Z"]
    sc = S5.bpy.context.scene
    rnd = random.Random(5180)
    portc = S5.portcullis(Z)
    portc.location.z = 5.0
    portc.keyframe_insert("location", index=2, frame=F0)
    S5.lever(Z, down=False)
    to_g4 = _heading(C5, G4)
    to_h = _near(to_g4, _heading(C5, H1))

    pt = S5.portal("Vortex", (PORTAL[0], PORTAL[1], Z + 1.45), _heading(PORTAL, C5), T_OPEN,
                   radius=1.4, depth=1.6, spin=0.4, seed=5181, f_end=F1 + 40)
    _ = pt

    # зомби всё ещё текут во двор (на заднем плане, восточнее)
    for i in range(5):
        x = 0.8 + i * 0.5
        y0 = -36.0 - rnd.uniform(0, 1.5)
        pts = [(x, y0, Z), (x + 0.5, -31.0, Z), (x + 4.5, -26.0, Z), (x + 9.0, -20.0, Z)]
        z = S5.V.zombie(f"ZS{i:02d}", pts[0], 180.0, frame=F0, eyes_glow=4.0)
        z.pose(F0, S5.V.ZOMBIE_ARMS)
        z.place(F0 + i * 14, pts[0], turn=180.0)
        S5.V.shamble(z, F0 + i * 14 + 1, pts, speed=1.3)
        z.finish()

    # ================= Грей на колене =================
    g = S5.grey(loc=(G4[0], G4[1], Z), frame=F0, turn=_heading(G4, C5), helmet=False,
                cape=False, shield=True)
    clutch = {"arm_up.R": (-62, 0, 52), "arm_lo.R": (-84, 0, 0), "chest": (2, 8, 0),
              "head": (-26, 0, 0), "arm_up.L": (-6, 0, 10), "arm_lo.L": (-8, 0, 0)}
    g.pose(F0, "kneel", extra=clutch)
    g.face(F0, brows="angry", lids=0.2)
    g.pose(T_OPEN + 10, "kneel", extra=dict(clutch, head=(-30, 0, 0)), easing="EASE_IN_OUT")
    # видит, кто вышел, — криво ухмыляется
    g.face(T_OUT + 20, brows="one_up", lids=0.3, mouth=0.1)
    g.life(F0, F1, seed=5182, amount=0.12, blinks=False, gaze=False)
    g.finish()
    lying_props(Z, g, F0)
    S5.V.eyes_glow(g.ch, F0, strength=6.0, start=6.0, dur=1)

    # ================= Командор =================
    cmd = S5.commander(loc=(C5[0], C5[1], Z), turn=to_g4)
    cmd.pose(F0, "hold", extra=LIFT)
    cmd.face(F0, brows="angry", lids=0.25)
    cmd.pose(T_OPEN + 6, "hold", extra=dict(LIFT, **{"arm_up.R": (-176, 0, -4)}))
    # замер: глаза в сторону, голова через плечо
    cmd.face(T_SENSE, brows="up", lids=0.0, mouth=0.0)
    cmd.pose(T_SENSE + 8, "hold", extra=dict(LIFT, head=(6, -38, 0), chest=(-10, -8, 0)),
             easing="EASE_IN_OUT")
    cmd.pose(T_OUT + 16, "hold", extra=dict(LIFT, head=(2, -62, 0), chest=(-8, -16, 0)),
             easing="EASE_IN_OUT")
    # разворот и удар сверху
    cmd.place(T_TURN, turn=to_g4)
    cmd.place(T_TURN + 6, turn=to_h)
    cmd.pose(T_TURN + 6, "hold", extra=dict(LIFT, head=(-4, 0, 0)), easing="EASE_OUT")
    cmd.swing(T_CHOP, "chop", base=dict(anim.POSES["hold"], **LIFT), speed=1.3)
    lock = {"arm_up.R": (-118, 0, -10), "arm_lo.R": (-30, 0, 0), "chest": (14, 0, 0),
            "head": (-8, 0, 0), "arm_up.L": (-96, 0, -20), "arm_lo.L": (-40, 0, 0)}
    cmd.pose(T_CHOP + 8, "hold", extra=lock, easing="EASE_OUT")
    cmd.pose(F1, "hold", extra=dict(lock, chest=(16, 4, 0)))
    cmd.face(T_TURN + 4, brows="angry", lids=0.2, mouth=0.4)
    cmd.face(T_CHOP + 10, brows="angry", lids=0.35, mouth=0.1)
    cmd.life(F0, T_SENSE, seed=5183, amount=0.1, blinks=False, gaze=False)
    cmd.finish()
    sfx.at(T_TURN + 2, "item/armor/equip_iron", obj=cmd.rig, vol=0.5)

    # ================= Херобрин =================
    back = (PORTAL[0] + U[0] * 0.5, PORTAL[1] + U[1] * 0.5)
    to_c = _heading(back, C5)
    hb = S5.villain("herobrine", loc=(back[0], back[1], Z), turn=to_c, frame=F0)
    hb.pose(F0, "hold", extra={"head": (6, 0, 0)})
    S5.hide_from(hb, F0 + 1)
    S5.show_from(hb, T_OUT)
    t = hb.walk(T_OUT, [(back[0], back[1], Z), (H1[0], H1[1], Z)], speed=1.1, hold_item=True)
    hb.place(t + 1, turn=to_c)
    hb.pose(t + 2, "hold", extra={"head": (4, 0, 0), "arm_up.R": (-26, 0, -6)},
            easing="EASE_IN_OUT")
    # меч вверх поперёк — блок
    block = {"arm_up.R": (-120, 0, 30), "arm_lo.R": (-40, 0, 0), "chest": (-6, 8, 0),
             "head": (-10, 0, 0), "arm_up.L": (-100, 0, -24), "arm_lo.L": (-50, 0, 0)}
    hb.pose(T_CHOP - 2, "hold", extra=block, easing="EASE_OUT")
    hb.pose(T_CHOP + 8, "hold", extra=dict(block, chest=(-10, 8, 0)))
    hb.pose(F1, "hold", extra=dict(block, chest=(-4, 6, 0)))
    hb.face(T_OUT, brows="angry", lids=0.3)
    hb.life(T_OUT, F1, seed=5184, amount=0.1, blinks=False, gaze=False)
    hb.finish()
    sfx.at(T_OUT, "portal/travel", pos=(PORTAL[0], PORTAL[1], Z + 1.2), vol=0.35, pitch=1.4,
           dur=1.5)
    particles.burst("HbOut", (PORTAL[0], PORTAL[1], Z + 1.2), T_OUT + 2, kind="portal",
                    count=20, speed=(1.0, 3.0), life=(14, 24), size=(0.1, 0.04), gravity=0.0,
                    seed=5185)
    # лязг клинков
    f_hit = T_CHOP + 6
    p = S5.bone_at(cmd, f_hit, "hand.R")
    sfx.clash(f_hit, obj=cmd.rig, vol=1.2)
    particles.burst("ChopSpark", tuple(p), f_hit, kind="spark", count=16, speed=(2.0, 5.0),
                    life=(6, 14), size=(0.06, 0.02), gravity=-6.0, seed=5186)

    # ================= камеры =================
    # из-за правого плеча Грея (голова Грея — у левого края, не по центру)
    ce = (-0.5, -31.15)
    camA = S5.camera("CamA", 20)
    S5.look.camera_move(camA, [
        (F0, (ce[0], ce[1], Z + 0.8), (C5[0] + 0.1, C5[1] + 0.4, Z + 1.85), 22),
        (T_B - 1, (ce[0] + 0.04, ce[1] - 0.1, Z + 0.75), (PORTAL[0] - 0.2, PORTAL[1] - 0.6,
                                                          Z + 2.2), 20),
    ], ease="EASE_IN_OUT", shake=0.01, seed=5180)
    S5.jolt(camA, T_OPEN + 2, amp=0.04, dur=10, seed=2)
    cb = (C5[0] - U[0] * 1.6 + P[0] * 0.8, C5[1] - U[1] * 1.6 + P[1] * 0.8)
    head = (C5[0], C5[1], Z + 1.65)
    camB = S5.camera("CamB", 34)
    S5.look.camera_move(camB, [
        (T_B, (cb[0], cb[1], Z + 1.75), head, 34),
        (T_C - 1, (cb[0] - P[0] * 0.15, cb[1] - P[1] * 0.15, Z + 1.75),
         (C5[0] + U[0] * 0.6, C5[1] + U[1] * 0.6, Z + 1.6), 30),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5181)
    mid = ((C5[0] + H1[0]) / 2, (C5[1] + H1[1]) / 2)
    camC = S5.camera("CamC", 26)
    S5.look.camera_move(camC, [
        (T_C, (mid[0] - P[0] * 4.5, mid[1] - P[1] * 4.5, Z + 1.5), (mid[0], mid[1], Z + 1.6), 26),
        (F1, (mid[0] - P[0] * 4.0, mid[1] - P[1] * 4.0, Z + 1.45), (mid[0], mid[1], Z + 1.7), 30),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5182)
    S5.jolt(camC, f_hit, amp=0.07, dur=12, seed=6)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC)])
    _ = (sc, ARMS, TURN_G, math)
    return dict(frames=(F0, F1))
