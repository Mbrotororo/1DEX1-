"""s7_070 · Вид на замок (8 с = 192 кадра). Музыка стихает до одной струнной.

A (1–56): со скалы, из-за спин: 1DEX1 и Хранительница поднимаются. Через
   пропасть — замок: горят крыши, столбы дыма, над башней яйца красная луна.
B (57–100): длиннофокусный: на крыше башни яйца — Херобрин, чёрный силуэт
   на диске луны. Медленно поворачивает голову в сторону гор.
C (101–148): на южной стене: Белый один отстреливается — выстрел, зомби у
   рыцарей в цепях валится и исчезает облачком; второй выстрел.
D (149–192): крупно 1DEX1 на скале: красный свет луны на лице, сжатые
   челюсти, пальцы крепче на топоре. Яйцо под рукой светится.
"""

import math

from mathutils import Vector

from mcfilm import arrows, items, look, sfx
from mcfilm import villains as V
from shots import s4_common as S4
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO
from shots.s5_020 import DRAW, LOOSE, NOCK

F0, F1 = 1, 192
CUT_B, CUT_C, CUT_D = 57, 101, 149
FL = SO.FLOOR
DEX = (43.4, 128.3)             # где 1DEX1 стоит у края
KEEP = (41.8, 128.6)
TO_CASTLE = -20.0               # turn: лицом к замку
T_SHOT1, T_SHOT2 = 112, 134     # Белый стреляет
PINNED = {"arm_up.R": (-4, 0, -2), "arm_lo.R": (-6, 0, 0),
          "arm_up.L": (-4, 0, 2), "arm_lo.L": (-6, 0, 0)}


def _dex(F0):
    a = S7.dex(frame=F0, loc=(43.3, 127.8, FL), turn=-8.0)
    S7.axe_in_hand_from_start(a, F0)
    EGG = {**S7.EGG_LEFT, "arm_up.R": (-40, 0, -14), "arm_lo.R": (-10, 0, 0)}
    a.pose(F0, "kneel", extra={**EGG, "chest": (18, -12, 0), "head": (-8, -22, 0)})
    a.face(F0, brows="down", mouth=0.0, lids=0.2)
    a.pose(10, "crouch", extra={**EGG, "chest": (10, -6, 0), "head": (-10, -10, 0)},
           easing="EASE_IN_OUT")
    a.place(10, (43.35, 128.0, FL), turn=-14.0)
    a.pose(22, "idle", extra={**EGG, "chest": (2, 0, 0), "head": (-12, 0, 0)},
           easing="EASE_IN_OUT")
    a.place(22, (DEX[0], DEX[1], FL), turn=TO_CASTLE)
    S5.sfx.mark(a.rig, 22, "step", amp=0.5)
    a.pose(48, "idle", extra={**EGG, "chest": (2, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    a.blink(40)
    # крупно (D): прищур, челюсти, пальцы на топоре
    a.face(150, brows="down", mouth=0.0, lids=0.25)
    a.face(162, brows="angry", mouth=0.0, lids=0.35)
    a.pose(160, "idle", extra={**EGG, "chest": (0, 0, 0), "head": (-6, 0, 0),
                               "arm_up.R": (-44, 0, -16), "arm_lo.R": (-16, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(170, "idle", extra={**EGG, "chest": (0, 0, 0), "head": (-6, 0, 0),
                               "arm_up.R": (-42, 0, -12), "arm_lo.R": (-22, 0, 0)},
           easing="EASE_OUT")
    a.blink(178)
    a.pose(F1, "idle", extra={**EGG, "chest": (2, 0, 0), "head": (-8, 0, 0),
                              "arm_up.R": (-42, 0, -12), "arm_lo.R": (-22, 0, 0)})
    a.life(F0, F1, seed=7071, amount=0.15, gaze=False)
    a.finish()
    egg, li = S7.held_egg(a, F0, loc=S7.EGG_AT_LEFT, power=10.0)
    return a, egg


def _keeper(F0):
    k = S6.keeper(frame=F0, loc=(41.9, 128.1, FL), turn=6.0)
    k.pose(F0, "crouch", extra={**S6.STAFF_ACROSS, "chest": (24, 8, 0), "head": (6, 32, 0)})
    k.face(F0, brows=0, mouth=0.0, lids=0.25)
    k.pose(16, "crouch", extra={**S6.STAFF_ACROSS, "chest": (14, 0, 0), "head": (-8, 10, 0)},
           easing="EASE_IN_OUT")
    k.pose(30, "idle", extra={**S6.STAFF_ACROSS, "chest": (2, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    k.place(30, (KEEP[0], KEEP[1], FL), turn=TO_CASTLE + 6)
    S5.sfx.mark(k.rig, 30, "step", amp=0.4)
    k.face(40, brows="up", mouth=0.0, lids=0.15)
    k.pose(F1, "idle", extra={**S6.STAFF_ACROSS, "chest": (2, 0, 0), "head": (-8, -10, 0)})
    k.life(F0, F1, seed=7072, amount=0.2, gaze=False)
    k.finish()
    return k


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    w, Z = O["world"], O["Z"]
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(O, F0, F1, view=view)

    a, egg = _dex(F0)
    _keeper(F0)

    # ================= Херобрин на крыше башни =================
    cx, cy = -1, 24
    top = S5.top_at(w, cx, cy, Z, z_max=80)
    H = Vector((cx + 0.5, cy + 0.5, float(top) - 0.2))
    turn_ledge = math.degrees(math.atan2(DEX[0] - H.x, -(DEX[1] - H.y)))
    hb = S5.villain("herobrine", frame=F0, loc=tuple(H), turn=turn_ledge - 40)
    hb.pose(F0, "hold", extra={"head": (-6, -20, 0), "chest": (0, -6, 0)})
    hb.pose(76, "hold", extra={"head": (-4, 0, 0), "chest": (0, 0, 0)}, easing="EASE_IN_OUT")
    hb.place(76, turn=turn_ledge - 25)
    hb.pose(92, "hold", extra={"head": (2, 26, 0), "chest": (0, 6, 0)}, easing="EASE_IN_OUT")
    hb.pose(F1, "hold", extra={"head": (2, 28, 0), "chest": (0, 6, 0)})
    hb.face(F0, brows="angry", lids=0.1)
    hb.life(F0, F1, seed=7073, amount=0.06, blinks=False, gaze=False)
    hb.finish(ground=False)
    V.eyes_glow(hb.ch, F0, strength=8.0, start=8.0, dur=1)
    moon = O["moon"].location
    d = (Vector(moon) - H).normalized()
    camB = H - d * 100.0
    sfx.at(CUT_B, "synth/wind", vol=0.3, flat=True, var=0.0, dur=2.0)

    # ================= стена: Белый, рыцари в цепях, зомби =================
    wx, wy = -15.5, -34.3
    wz = float(S5.top_at(w, math.floor(wx), math.floor(wy), Z, z_max=20))
    wh = S4.white(Z, bow_on_wall=False)
    bow = items.build("beliy_bow", obj_name="Beliy_bow7")
    items.hold(wh.ch, bow, "L", tilt=-10, twist=90)
    wh.place(F0, (wx, wy, wz), turn=167.0)
    DOWN = {"chest": (30, 0, 0), "head": (14, 0, 0)}       # целится вниз, во двор
    wh.pose(F0, NOCK)
    wh.pose(T_SHOT1 - 12, DRAW, extra=DOWN, easing="EASE_OUT")
    wh.pose(T_SHOT1 - 1, DRAW, extra=DOWN)
    wh.pose(T_SHOT1 + 2, LOOSE, extra=DOWN, easing="EASE_OUT")
    wh.pose(T_SHOT1 + 10, NOCK, easing="EASE_IN_OUT")
    wh.place(T_SHOT1 + 6, turn=167.0)
    wh.place(T_SHOT2 - 8, turn=193.0)
    wh.pose(T_SHOT2 - 10, DRAW, extra=DOWN, easing="EASE_OUT")
    wh.pose(T_SHOT2 - 1, DRAW, extra=DOWN)
    wh.pose(T_SHOT2 + 2, LOOSE, extra=DOWN, easing="EASE_OUT")
    wh.pose(T_SHOT2 + 12, NOCK, easing="EASE_IN_OUT")
    wh.face(F0, brows="angry", mouth=0.0, lids=0.3)
    wh.life(F0, F1, seed=7074, amount=0.1, blinks=True, gaze=False)
    wh.finish()

    kn = []
    for i, (sk, x, y) in enumerate((("steve", -17.1, -23.4), ("kai", -15.5, -23.7),
                                    ("noor", -13.9, -23.4))):
        kz = S5.ground_z(x, y, w, Z)
        k = S5.knight(f"Chained{i}", sk, weapon=None, loc=(x, y, kz), turn=180.0, frame=F0)
        k.pose(F0, "kneel", extra={**PINNED, "chest": (14, 0, 0), "head": (24, 8 * (i - 1), 0)})
        k.pose(T_SHOT1 + 6, "kneel", extra={**PINNED, "chest": (4, 0, 0),
                                            "head": (-14, 10 * (1 - i), 0)},
               easing="EASE_IN_OUT")                # вскинули головы: стрела!
        k.life(F0, F1, seed=7075 + i, amount=0.12, gaze=False)
        k.finish()
        S5.chain_loop(f"ChainLoopK{i}", k, 15.0 * S5.PX, rx=0.5, ry=0.16, width=0.08,
                      tile=0.3, frame=F0)
        kn.append(k)

    def link(p, q):
        def ends(f):
            a1 = p.rig.matrix_world @ p.rig.pose.bones["chest"].head
            b1 = q.rig.matrix_world @ q.rig.pose.bones["chest"].head
            return a1, b1
        return ends

    S5.chain_line("ChainK01", F0, F1, link(kn[0], kn[1]), width=0.07, tile=0.3)
    S5.chain_line("ChainK12", F0, F1, link(kn[1], kn[2]), width=0.07, tile=0.3)

    zs = []
    for i, (x, y, t) in enumerate(((-12.4, -21.2, 200.0), (-18.6, -21.0, 160.0))):
        zz = S5.ground_z(x, y, w, Z)
        zb = V.zombie(f"Guard{i}", (x, y, zz), t, frame=F0, eyes_glow=4.0)
        zb.pose(F0, V.ZOMBIE_ARMS, extra={"head": (6, 0, 0)})
        zb.pose(T_SHOT1 + 3, V.ZOMBIE_ARMS, extra={"head": (-10, 0, 0)}, easing="EASE_IN_OUT")
        zb.life(F0, F1, seed=7080 + i, amount=0.3, gaze=False)
        zs.append(zb)
    # стрелы: от лука в грудь зомби
    for zb, t in ((zs[0], T_SHOT1), (zs[1], T_SHOT2)):
        sc.frame_set(t)
        p0 = bow.matrix_world.translation.copy()
        tgt = zb.rig.matrix_world @ zb.rig.pose.bones["chest"].head
        arw = arrows.shot(f"WhiteArrow_{zb.rig.name}", tuple(p0), tuple(tgt), t, time=0.3)
        arrows.hit_body(arw, zb.ch, "chest")
        f_hit = t + 8
        S5.mob_die(zb, f_hit, side=1 if zb is zs[0] else -1, camera=view)
    for zb in zs:
        zb.finish()

    # ================= камеры =================
    # A: со скалы из-за спин, на замок и луну
    camA0 = (47.6, 133.6, FL + 2.5)
    look.camera_move(cams["A"], [
        (F0, camA0, SO.moon_cam_target(camA0, k=0.22), 30),
        (CUT_B - 1, (47.0, 132.6, FL + 2.3), SO.moon_cam_target((47.0, 132.6, FL + 2.3),
                                                                 k=0.22), 32),
    ], shake=0.006, seed=7075)
    # B: телевик по линии луна — Херобрин
    look.camera_move(cams["B"], [
        (CUT_B, tuple(camB), tuple(H + Vector((0, 0, 1.0))), 170),
        (CUT_C - 1, tuple(camB + Vector((0.0, 0.0, 0.2))), tuple(H + Vector((0, 0, 1.1))), 190),
    ], shake=0.004, seed=7076)
    # C: из двора, низко: рыцари в цепях на коленях, зомби; над ними на стене — Белый
    look.camera_move(cams["C"], [
        (CUT_C, (-14.4, -14.2, Z + 0.9), (-15.4, -30.0, Z + 6.2), 22),
        (CUT_D - 1, (-14.6, -14.8, Z + 0.95), (-15.5, -30.0, Z + 6.6), 22),
    ], shake=0.008, seed=7077)
    # D: крупно лицо 1DEX1 (спереди, со стороны пропасти; свет луны в лицо)
    fx, fy = math.sin(math.radians(TO_CASTLE)), -math.cos(math.radians(TO_CASTLE))
    eye = (DEX[0], DEX[1], FL + 1.55)
    look.camera_move(cams["D"], [
        (CUT_D, (DEX[0] + fx * 1.6 + 0.3, DEX[1] + fy * 1.6, FL + 1.4), eye, 32),
        (F1, (DEX[0] + fx * 1.4 + 0.25, DEX[1] + fy * 1.4, FL + 1.43), eye, 34),
    ], shake=0.004, seed=7078)
    _ = egg
    SO.far_clip()
    return dict(frames=(F0, F1))
