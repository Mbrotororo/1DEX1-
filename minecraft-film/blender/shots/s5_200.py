"""s5_200 · Рыцари отступают (8 с = 192 кадра). Конец сцены «Осада».

A (1–64): рыцари в восточной части двора видят Командора в цепях. Один
опускает меч, качает головой. Второй кладёт ему руку на плечо и показывает
мечом на запад — к казармам: уходим. Третий держит щит против зомби.
B (65–132): сверху, общий: рыцари бегут через двор на запад, по широкой дуге
обходя Херобрина; с юга во двор течёт орда. Командор лежит в цепях, Агент
держит цепь, Грей стоит рядом.
C (133–192): низко, прямо на пути: Херобрин идёт на камеру — белые глаза,
красный меч в опущенной руке; за ним горит двор. Останавливается и поднимает
глаза на башню яйца.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, sfx

from shots import s5_common as S5
from shots.s5_170 import G4, C5, lying_props, _heading, _near

F0, F1 = 1, 192
T_B, T_C = 65, 133
T_LOWER = 10
T_HAND = 28
T_POINT = 40
T_RUN = 70
HB0 = (-0.6, -19.0)
HB1 = (-0.5, -8.0)
KNIGHTS = (("knight_05", (8.6, -20.0)), ("knight_02", (7.0, -18.6)),
           ("knight_07", (10.2, -19.0)), ("knight_03", (1.8, -12.6)),
           ("knight_04", (-3.2, -10.4)), ("knight_06", (3.4, -6.2)))
# Командор и Агент — как в конце s5_190
C2 = (C5[0] - 0.393 * 0.3 + 0.25, C5[1] - 0.919 * 0.3)
SX = C2[0] + 5.2 + 12 * S5.PX
A1 = (1.0, -31.6)
PINNED = {"arm_up.R": (-4, 0, -2), "arm_lo.R": (-6, 0, 0),
          "arm_up.L": (-4, 0, 2), "arm_lo.L": (-6, 0, 0)}


def _route(start, k):
    """Путь бегства на запад, к казармам: на север-запад, мимо Херобрина
    (он идёт по x ≈ -0,5 на север), с запасом впереди него."""
    x, y = start
    lane = 1.2 * (k % 3)
    pts = [(5.0 - lane * 0.5, -12.0 + lane), (2.0 - lane * 0.3, -3.5 + lane),
           (-6.0, 1.2 + lane * 0.4), (-15.0, 2.6 + lane * 0.3)]
    # кто уже западнее/севернее точки — сразу к следующей (не бежать назад)
    while len(pts) > 1 and (pts[0][0] > x + 0.5 or pts[0][1] < y - 0.5):
        pts.pop(0)
    return [(x, y)] + pts


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = S5.bpy.context.scene
    rnd = random.Random(5200)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3)], (F0, F1), seed=5201)
    portc = S5.portcullis(Z)
    portc.location.z = 5.0
    portc.keyframe_insert("location", index=2, frame=F0)
    S5.lever(Z, down=False)

    # ================= рыцари =================
    ks = []
    for i, (skin, (x, y)) in enumerate(KNIGHTS):
        look = _heading((x, y), (4.4, -28.6))
        k = S5.knight(f"YardK{i}", skin, shield=(i in (0, 2, 4)), loc=(x, y, Z), turn=look)
        k.pose(F0, "hold", extra={"head": (6, 0, 0)})
        k.face(F0, brows="up", lids=0.0, mouth=0.3)
        ks.append(k)
    k0, k1, k2 = ks[0], ks[1], ks[2]
    # K0: опускает меч, качает головой
    k0.pose(T_LOWER, "hold", extra={"head": (10, 0, 0), "arm_up.R": (-6, 0, -4),
                                    "arm_lo.R": (-8, 0, 0), "chest": (6, 0, 0)},
            easing="EASE_IN_OUT")
    k0.face(T_LOWER, brows="sad", lids=0.3, mouth=0.1)
    k0.shake_head(T_LOWER + 8, times=2, amp=14, period=8,
                  base={"head": (10, 0, 0), "arm_up.R": (-6, 0, -4), "arm_lo.R": (-8, 0, 0),
                        "chest": (6, 0, 0)})
    # K1 подходит, рука на плечо K0, показывает мечом на запад
    k1p = (7.75, -19.15)
    t = k1.walk(12, [(7.0, -18.6, Z), (k1p[0], k1p[1], Z)], speed=1.1, hold_item=True)
    to_k0 = _heading(k1p, (8.6, -20.0))
    k1.place(t + 1, turn=to_k0)
    k1.pose(T_HAND, "hold", extra={"arm_up.L": (-86, 0, -26), "arm_lo.L": (-10, 0, 0),
                                   "head": (4, 0, 0)}, easing="EASE_IN_OUT")
    k1.face(T_HAND, brows="sad", lids=0.2, mouth=0.0)
    k0.pose(T_HAND + 4, "hold", extra={"head": (6, 50, 0), "arm_up.R": (-6, 0, -4),
                                       "arm_lo.R": (-8, 0, 0)}, easing="EASE_IN_OUT")
    west = _near(to_k0, 270.0)
    k1.place(T_POINT - 6, turn=to_k0)
    k1.place(T_POINT + 2, turn=_near(to_k0, (to_k0 + west) / 2))
    k1.pose(T_POINT, "hold", extra={"arm_up.R": (-92, 0, -40), "arm_lo.R": (-4, 0, 0),
                                    "arm_up.L": (-40, 0, -10), "head": (0, -30, 0)},
            easing="EASE_OUT")
    k1.face(T_POINT, brows="angry", lids=0.3, mouth=0.3)
    k0.face(T_POINT + 6, brows="angry", lids=0.3, mouth=0.0)
    k0.pose(T_POINT + 8, "hold", extra={"head": (0, 30, 0)}, easing="EASE_IN_OUT")
    # K2 держит щит против зомби
    k2.place(8, turn=_heading((10.2, -19.0), (6.0, -26.0)))
    k2.pose(8, "guard", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    for i, k in enumerate(ks):
        x, y = KNIGHTS[i][1]
        if i == 1:
            x, y = k1p
        f_go = T_RUN + i * 5 + rnd.randint(0, 4) - (40 if i >= 3 else 0)
        if i == 2:
            # два шага назад, щит к врагу — и бегом
            k._loc = (x, y, Z)
            k._turn = _heading((10.2, -19.0), (6.0, -26.0))
            q = S5.side_hop(k, f_go - 22, (x + 0.35, y + 0.55, Z), height=0.12, n_air=6,
                            extra={"arm_up.L": (-60, 0, -30)})
            S5.side_hop(k, q, (x + 0.7, y + 1.1, Z), height=0.12, n_air=6,
                        extra={"arm_up.L": (-60, 0, -30)})
            x, y = x + 0.7, y + 1.1
        pts = [(px, py, Z) for px, py in _route((x, y), i)]
        k.walk(f_go, pts, speed=3.6 + rnd.uniform(-0.2, 0.3), hold_item=True, ease=0.15)
        k.face(f_go, brows="angry", lids=0.4, mouth=0.4)
        k.life(F0, F1, seed=5202 + i, amount=0.2, blinks=True, gaze=False)
        k.finish()
    sfx.at(T_POINT + 2, "item/armor/equip_iron", obj=k1.rig, vol=0.5)

    # ================= орда с юга =================
    zs = S5.horde("ZR", 12, (2.5, -23.6), F0,
                  lambda s, r: [(s[0] + (2.5 if s[0] > -0.5 else -2.2), s[1] + 6.0),
                                (s[0] + (3.5 if s[0] > -0.5 else -3.4), s[1] + 16.0)],
                  spread=(5.0, 1.6), speed=(0.9, 1.3), seed=5203, w=w, Z=Z)
    for z in zs:
        z.finish()

    # ================= Херобрин идёт к башне =================
    hb = S5.villain("herobrine", loc=(HB0[0], HB0[1], Z), turn=180.0, frame=F0)
    hb.pose(F0, "hold", extra={"head": (-20, 0, 0)})
    t = hb.walk(F0 + 2, [(HB0[0], HB0[1], Z), (HB1[0], HB1[1], Z)], speed=1.45,
                hold_item=True)
    hb.place(t + 1, turn=180.0)
    hb.pose(t + 6, "hold", extra={"head": (-36, 0, 0)}, easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.15)
    hb.life(F0, F1, seed=5204, amount=0.08, blinks=False, gaze=False)
    hb.finish()

    # ================= Командор в цепях, Агент, Грей =================
    cmd = S5.commander(loc=(C2[0], C2[1], Z), turn=270.0)
    d = Vector((A1[0] - SX, A1[1] - C2[1])).normalized()
    to_a = _near(270.0, _heading((SX, C2[1]), A1))
    pull_end = (SX + d.x * 0.8, C2[1] + d.y * 0.8)
    cmd.place(F0, (pull_end[0], pull_end[1], Z + 0.13), turn=to_a)
    cmd.tilt(F0, x=-anim.LIE)
    cmd.pose(F0, "stand", extra=dict(PINNED, head=(-34, 0, 0)))
    for k, f in enumerate(range(F0 + 10, F1 - 10, 24)):
        s = 1 if k % 2 else -1
        cmd.pose(f, "stand", extra=dict(PINNED, head=(-34, 14 * s, 0), chest=(0, 6 * s, 0)),
                 easing="EASE_IN_OUT")
    cmd._free.append((F0, F1))
    cmd.finish(ground=False)
    if cmd.weapon is not None:
        cmd.weapon.hide_render = cmd.weapon.hide_viewport = True
    ag = S5.villain("agent", loc=(A1[0], A1[1], Z), turn=_heading(A1, (SX, C2[1])), frame=F0)
    ag.pose(F0, "hold", extra={"arm_up.R": (-40, 0, -10), "arm_lo.R": (-80, 0, 0),
                                "arm_up.L": (-50, 0, 30), "arm_lo.L": (-70, 0, 0),
                                "chest": (-10, -8, 0)})
    ag.life(F0, F1, seed=5205, amount=0.1, blinks=True, gaze=False)
    ag.finish()
    g = S5.grey(loc=(G4[0], G4[1], Z), frame=F0, turn=_heading(G4, (4.2, -28.1)),
                helmet=False, cape=False, shield=True)
    g.pose(F0, "hold", extra={"arm_up.R": (-62, 0, 52), "arm_lo.R": (-84, 0, 0),
                              "chest": (4, 6, 0), "head": (-4, 0, 0)})
    g.life(F0, F1, seed=5206, amount=0.1, blinks=False, gaze=False)
    g.finish()
    lying_props(Z, g, F0)
    S5.V.eyes_glow(g.ch, F0, strength=6.0, start=6.0, dur=1)

    def ends(f):
        ar = ag.rig
        a = ar.matrix_world @ ar.pose.bones["hand.R"].tail
        pc = cmd.rig.pose.bones["chest"]
        return a, cmd.rig.matrix_world @ pc.head.lerp(pc.tail, 0.5)

    S5.chain_line("ChainLine", F0, F1, ends, width=0.09, tile=0.35)
    for nm, zz in (("ChainLoop1", 18.5 * S5.PX), ("ChainLoop2", 15.0 * S5.PX)):
        S5.chain_loop(nm, cmd, zz, rx=0.5, ry=0.16, width=0.08, tile=0.3, frame=F0)

    # ================= камеры =================
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (4.6, -15.6, Z + 1.75), (8.2, -20.0, Z + 1.4), 32),
        (T_B - 1, (4.7, -15.8, Z + 1.75), (7.6, -19.8, Z + 1.4), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=5200)
    camB = S5.camera("CamB", 22)
    S5.look.camera_move(camB, [
        (T_B, (10.0, 0.0, Z + 6.5), (2.0, -15.0, Z + 0.5), 22),
        (T_C - 1, (9.4, 0.8, Z + 6.6), (-1.0, -12.0, Z + 0.5), 22),
    ], ease="EASE_IN_OUT", shake=0.006, seed=5201)
    camC = S5.camera("CamC", 26)
    S5.look.camera_move(camC, [
        (T_C, (-0.35, -5.4, Z + 0.45), (-0.55, -12.0, Z + 1.6), 26),
        (F1, (-0.3, -5.3, Z + 0.4), (-0.5, -8.4, Z + 1.75), 30),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5202)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC)])
    _ = (sc, math, w)
    return dict(frames=(F0, F1))
