"""s8_010 · Дракончик (10 с = 240 кадров). Начало сцены 8 «Дракон».

A (1–58): 1DEX1 на коленях у края, яйцо перед ним на камне, ладони по бокам.
   Оно дрожит, светится из трещин — и лопается: верх скорлупы разлетается
   осколками, вспышка. Из скорлупы, ещё с закрытыми глазами, поднимается
   маленькая чёрная голова.
B (59–122): через его плечо: дракончик открывает фиолетовые глаза, моргает,
   оглядывается — и смотрит на 1DEX1. Тот склоняется ближе... Дракончик
   дважды втягивает воздух...
D (123–176): спереди: ЧИХ фиолетовыми искрами прямо ему в лицо. 1DEX1
   зажмуривается — и смеётся, плечи трясутся.
C (177–240): спереди: 1DEX1 протягивает руку — дракончик трётся о неё головой.
"""

import math

from mcfilm import look, particles, props3d, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8
from shots.s7_080 import DEX, TO_CASTLE, keeper_on_ledge

F0, F1 = 1, 240
CUT_B, CUT_D, CUT_C = 59, 123, 177
FL = SO.FLOOR
T_BREAK = 34
T_RISE = 38
T_EYES = 62
T_SNIFF = (112, 120)
T_SNEEZE = 127
T_HAND = 176
T_NUZZLE = 192

EGG_AHEAD = 0.80                     # яйцо перед ним на камне (м)
BABY_SCALE = 0.09
BABY_Z = 0.19                        # корень дракончика над камнем
BABY_PITCH = -28.0                   # сидит, грудью вверх
# на обоих коленях (к позе "kneel" — правое колено тоже вниз)
KNEES = {"leg_up.R": (70, 0, 0), "leg_lo.R": (20, 0, 0)}
# ладони по бокам яйца
GUARD = {"arm_up.R": (-34, 0, 18), "arm_lo.R": (-26, 0, 0),
         "arm_up.L": (-34, 0, -18), "arm_lo.L": (-26, 0, 0)}
# правая рука вперёд к дракончику, ладонь вверх
OFFER = {"arm_up.R": (-12, 0, 10), "arm_lo.R": (0, 0, 0)}


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=35, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_D, cams["D"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(O, F0, F1, view=view)
    fx, fy = math.sin(math.radians(TO_CASTLE)), -math.cos(math.radians(TO_CASTLE))
    rx, ry = fy, -fx                                   # вправо от него
    lx, ly = -rx, -ry
    POS = (DEX[0] + fx * 0.2, DEX[1] + fy * 0.2)
    EG = (POS[0] + fx * EGG_AHEAD, POS[1] + fy * EGG_AHEAD, FL)

    # ================= 1DEX1: на коленях над яйцом =================
    a = S5.dex(axe_in_hand=False, frame=F0, loc=(POS[0], POS[1], FL), turn=TO_CASTLE)
    GUARD.update(KNEES)
    base = {**GUARD, "chest": (16, 0, 0), "head": (22, 0, 0)}
    a.pose(F0, "kneel", extra=base)
    a.face(F0, brows="up", mouth=0.0, lids=0.1)
    a.pose(T_BREAK - 6, "kneel", extra={**base, "chest": (20, 0, 0), "head": (24, 0, 0)},
           easing="EASE_IN_OUT")
    # лопнуло: отпрянул, ладони вверх
    back = {**GUARD, "arm_up.R": (-56, 0, 26), "arm_up.L": (-56, 0, -26),
            "chest": (-6, 0, 0), "head": (8, 0, 0)}
    a.pose(T_BREAK + 3, "kneel", extra=back, easing="EASE_OUT")
    a.face(T_BREAK + 1, brows="up", mouth=0.35, lids=0.0)
    a.pose(T_BREAK + 18, "kneel", extra={**base, "chest": (10, 0, 0), "head": (24, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_RISE + 14, brows="up", mouth=0.15, lids=0.05)
    # склоняется ближе
    lean = {**base, "chest": (30, 0, 0), "head": (16, 0, 0)}
    a.pose(T_EYES + 30, "kneel", extra=lean, easing="EASE_IN_OUT")
    a.face(T_EYES + 30, brows="up", mouth=0.25, lids=0.0)
    a.pose(T_SNEEZE, "kneel", extra={**lean, "chest": (34, 0, 0), "head": (16, 0, 0)},
           easing="EASE_IN_OUT")
    # чих: зажмурился, отдёрнул голову
    a.pose(T_SNEEZE + 4, "kneel", extra={**base, "chest": (4, 0, 0), "head": (-12, 8, 0)},
           easing="EASE_OUT")
    a.face(T_SNEEZE + 2, brows="up", mouth=0.2, lids=1.0)
    # смеётся: рот открыт, глаза зажмурены, плечи трясутся
    a.face(T_SNEEZE + 12, brows="up", mouth=0.65, lids=1.0)
    f = T_SNEEZE + 10
    k = 0
    while f < T_HAND - 10:
        s = 1 if k % 2 == 0 else -1
        a.pose(f, "kneel", extra={**base, "chest": (2 + 3 * s, 0, 2 * s),
                                  "head": (-8 + 4 * s, 4, 0)}, easing="EASE_IN_OUT")
        f += 4
        k += 1
    a.face(T_HAND - 12, brows="up", mouth=0.4, lids=0.7)
    # протягивает руку
    soft = {**base, **OFFER, "chest": (30, 0, 0), "head": (20, -4, 0)}
    a.pose(T_HAND + 6, "kneel", extra=soft, easing="EASE_IN_OUT")
    a.face(T_HAND + 4, brows="up", mouth=0.3, lids=0.2)
    a.blink(T_NUZZLE + 22)
    a.pose(F1, "kneel", extra={**soft, "head": (22, -2, 0)}, easing="EASE_IN_OUT")
    a.life(F0, F1, seed=8011, amount=0.12, gaze=False)
    a.finish()

    # ================= яйцо на камне → скорлупа =================
    egg = props3d.dragon_egg("Egg_ground", EG, scale=S6.EGG_SCALE)
    egg.rotation_euler = (0.0, 0.0, math.radians(TO_CASTLE))
    li = look.point("EggLight", (EG[0], EG[1], FL + 0.55), color=(0.62, 0.22, 1.0),
                    power=120.0, radius=0.15)
    S7.egg_cracks(egg, (F0, F0 + 1, F0 + 2, F0 + 3), seed=8012)
    S7.egg_glow(egg, li, [(F0, 12.0, 120.0), (T_BREAK - 2, 18.0, 180.0)])
    # после вылупления свет — перед скорлупой, ниже: не пересвечивает мордочку
    li.keyframe_insert("location", frame=T_BREAK)
    li.location = (EG[0] - fx * 0.38, EG[1] - fy * 0.38, FL + 0.28)
    li.keyframe_insert("location", frame=T_BREAK + 6)
    # дрожит
    egg.rotation_mode = "XYZ"
    r0 = egg.rotation_euler.copy()
    for i, fr in enumerate(range(F0, T_BREAK, 2)):
        amp = 0.02 + 0.07 * fr / T_BREAK
        egg.rotation_euler = (r0.x + amp * math.sin(i * 2.3), r0.y + amp * math.cos(i * 1.7), r0.z)
        egg.keyframe_insert("rotation_euler", frame=fr)
    for fr in (10, 22):
        sfx.at(fr, "synth/thud", obj=egg, vol=0.5, pitch=0.6)
    cup = S8.egg_cup("EggCup", scale=S6.EGG_SCALE, seed=8013)
    cup.location = EG
    cup.rotation_euler = (0.0, 0.0, math.radians(TO_CASTLE))
    cup.active_material = egg.active_material
    S5.key_visible(cup, F0, False)
    S5.key_visible(cup, T_BREAK, True)
    S5.key_visible(egg, T_BREAK, False)
    for ch in egg.children:
        S5.key_visible(ch, T_BREAK, False)
    top = (EG[0], EG[1], FL + 0.5)
    particles.burst("ShellTop", top, T_BREAK, kind="shell", count=28, speed=(0.8, 2.6),
                    life=(14, 26), size=(0.06, 0.04), gravity=-7.0, camera=view, seed=8014,
                    radius=0.14)
    particles.burst("HatchFlash", top, T_BREAK, kind="portal", count=30, speed=(0.6, 2.0),
                    life=(10, 22), size=(0.09, 0.03), gravity=0.5, camera=view, seed=8015,
                    radius=0.1)
    particles.burst("HatchLight", top, T_BREAK, kind="light", count=10, speed=(1.0, 2.6),
                    life=(5, 10), size=(0.14, 0.04), gravity=0.0, camera=view, seed=8016,
                    radius=0.08)
    sfx.at(T_BREAK, "random/glass2", obj=cup, vol=0.9, pitch=0.8)
    sfx.at(T_BREAK, "random/break", obj=cup, vol=0.8, pitch=1.1)
    for fr, e in ((T_BREAK - 1, 180.0), (T_BREAK, 900.0), (T_BREAK + 6, 160.0),
                  (T_BREAK + 30, 70.0), (F1, 55.0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=fr)
    # куски скорлупы на камне вокруг
    for i, (dx, dy, rz) in enumerate(((0.42, 0.10, 20), (-0.38, 0.22, 65), (0.15, -0.45, 140),
                                      (-0.2, -0.35, 200))):
        sh = props3d.dragon_egg(f"ShellBit{i}", (EG[0] + dx, EG[1] + dy, FL), scale=0.16)
        sh.rotation_euler = (math.radians(90 if i % 2 else 0), 0.0, math.radians(rz))
        sh.location.z = FL + (0.04 if i % 2 else 0.0)
        sh.active_material = egg.active_material
        S5.key_visible(sh, F0, False)
        S5.key_visible(sh, T_BREAK + 14, True)

    # ================= дракончик =================
    b = S8.baby(scale=BABY_SCALE, turn=TO_CASTLE + 180.0,
                loc=(EG[0] - fx * 0.03, EG[1] - fy * 0.03, FL + BABY_Z))
    b.rig.rotation_mode = "XYZ"
    tz = math.radians(TO_CASTLE + 180.0)
    S5.key_visible(b.mesh, F0, False)
    S5.key_visible(b.mesh, T_BREAK, True)
    # поднимается из скорлупы (и садится грудью вверх)
    for fr, z, p in ((T_BREAK, BABY_Z - 0.12, 0.0), (T_RISE + 14, BABY_Z, BABY_PITCH)):
        b.rig.location = (EG[0] - fx * 0.03, EG[1] - fy * 0.03, FL + z)
        b.rig.rotation_euler = (math.radians(p), 0.0, tz)
        b.rig.keyframe_insert("location", frame=fr)
        b.rig.keyframe_insert("rotation_euler", frame=fr)
    ST = dict(wings="fold", legs="sit", tail_curl=330, tail_lift=30)
    up = dict(ST, neck_base=-50, neck=10)

    def P(**kw):
        return S8.dstate(**{**up, **kw})

    keys = [
        (T_BREAK, S8.dstate(**ST, neck=50, head=(30, 0))),
        (T_RISE + 14, P(neck=-10, head=(60, 0))),
        (T_EYES - 2, P(head=(62, 0))),
        # оглядывается: в одну сторону, в другую — и вверх, на него
        (T_EYES + 12, P(neck_yaw=38, head=(60, 10), roll=-8)),
        (T_EYES + 28, P(neck_yaw=-36, head=(60, -12), roll=8)),
        (T_EYES + 42, P(neck=-26, head=(40, 0), roll=-14)),
        (T_SNIFF[0] - 4, P(neck=-26, head=(36, 0), roll=-4)),
        # втягивает воздух — дважды
        (T_SNIFF[0], P(neck=-32, head=(26, 0), jaw=0.15)),
        (T_SNIFF[0] + 4, P(neck=-26, head=(34, 0))),
        (T_SNIFF[1], P(neck=-36, head=(20, 0), jaw=0.2)),
        (T_SNEEZE - 1, P(neck=-40, head=(14, 0), jaw=0.25)),
        # ЧИХ: голова вперёд, пасть открыта
        (T_SNEEZE + 2, P(neck=-6, head=(54, 0), jaw=0.9)),
        (T_SNEEZE + 8, P(neck=-12, head=(50, 0), jaw=0.1)),
        # трясёт головой, смотрит, как он смеётся
        (T_SNEEZE + 14, P(head=(44, 0), roll=18)),
        (T_SNEEZE + 18, P(head=(44, 0), roll=-18)),
        (T_SNEEZE + 22, P(neck=-26, head=(36, 0), roll=6)),
        (T_HAND - 2, P(neck=-28, head=(30, 0), roll=-22)),
        # видит руку, тянется к ней
        (T_NUZZLE - 6, P(neck=-4, neck_yaw=34, head=(50, 14), roll=-10)),
    ]
    f = T_NUZZLE
    k = 0
    while f < F1 - 6:
        s = 1 if k % 2 == 0 else -1
        keys.append((f, P(neck=-2 - 3 * s, neck_yaw=36 - 5 * s, head=(54, 18 - 8 * s),
                          roll=-10 - 22 * s)))
        f += 9
        k += 1
    keys.append((F1, P(neck=-8, neck_yaw=30, head=(50, 14), roll=-12)))
    S8.poses(b, keys)
    # глаза: открываются, моргает, жмурится от удовольствия
    S8.eyes(b, F0, 0.0)
    S8.eyes(b, T_EYES - 1, 0.0)
    S8.eyes(b, T_EYES + 3, 7.0)
    S8.blink(b, T_EYES + 20, 7.0)
    S8.blink(b, T_SNEEZE + 26, 7.0)
    S8.eyes(b, T_NUZZLE + 6, 7.0)
    S8.eyes(b, T_NUZZLE + 10, 2.5)
    sfx.at(T_EYES + 4, "mob/enderdragon/growl1", obj=cup, vol=0.3, pitch=2.2)
    sfx.at(T_SNIFF[0], "mob/chicken/hurt1", obj=cup, vol=0.15, pitch=2.0)
    sfx.at(T_SNIFF[1], "mob/chicken/hurt2", obj=cup, vol=0.2, pitch=2.1)
    sfx.at(T_SNEEZE + 1, "mob/chicken/hurt1", obj=cup, vol=0.55, pitch=1.6)
    sfx.at(T_SNEEZE + 1, "random/fizz", obj=cup, vol=0.45, pitch=1.6)
    sfx.at(T_NUZZLE + 2, "mob/enderdragon/growl2", obj=cup, vol=0.22, pitch=2.4)

    # искры чиха — из пасти прямо в лицо
    nz = S8.nose(b, T_SNEEZE + 2)
    sc.frame_set(T_SNEEZE + 1)
    face = (a.rig.matrix_world @ a.rig.pose.bones["head"].head).copy()
    face.z += 0.2
    particles.spray("Sneeze", nz, face - nz, T_SNEEZE + 2, kind="portal", count=40,
                    speed=(1.6, 3.2), spread=16, life=(7, 14), size=(0.06, 0.02),
                    gravity=-0.6, camera=view, seed=8017)
    particles.spray("SneezeLight", nz, face - nz, T_SNEEZE + 2, kind="light", count=8,
                    speed=(1.4, 2.6), spread=10, life=(5, 9), size=(0.05, 0.015),
                    gravity=0.0, camera=view, seed=8018)
    particles.burst("SneezeFace", tuple(face), T_SNEEZE + 6, kind="portal", count=12,
                    speed=(0.1, 0.4), life=(14, 26), size=(0.04, 0.01), gravity=-0.3,
                    camera=view, seed=8019, radius=0.14)

    # ================= Хранительница смотрит =================
    KP = (POS[0] - fx * 0.75 - rx * 0.85, POS[1] - fy * 0.75 - ry * 0.85)
    k_turn = math.degrees(math.atan2(EG[0] - KP[0], -(EG[1] - KP[1])))
    kp = keeper_on_ledge(F0, KP, k_turn)
    Sx = S6.STAFF_ACROSS
    kp.pose(F0, "idle", extra={**Sx, "chest": (10, 0, 0), "head": (24, 0, 0)})
    kp.face(T_BREAK + 1, brows="up", mouth=0.2, lids=0.0)
    kp.pose(T_BREAK + 8, "idle", extra={**Sx, "chest": (2, 0, 0), "head": (14, 0, 0)},
            easing="EASE_OUT")
    kp.pose(T_EYES + 30, "idle", extra={**Sx, "chest": (10, 0, 0), "head": (24, 4, 0)},
            easing="EASE_IN_OUT")
    kp.face(T_SNEEZE + 12, brows="up", mouth=0.3, lids=0.2)
    kp.pose(F1, "idle", extra={**Sx, "chest": (10, 0, 0), "head": (22, 2, 6)},
            easing="EASE_IN_OUT")
    kp.life(F0, F1, seed=8021, amount=0.15, gaze=False)
    kp.finish()
    sfx.at(F0, "synth/wind", vol=0.3, flat=True, var=0.0, dur=10.5)

    # ================= камеры =================
    E = (EG[0], EG[1])
    mid = (POS[0] + fx * 0.4, POS[1] + fy * 0.4)
    look.camera_move(cams["A"], [
        (F0, (E[0] + fx * 2.9 + lx * 1.1, E[1] + fy * 2.9 + ly * 1.1, FL + 0.78),
         (mid[0], mid[1], FL + 0.86), 28),
        (CUT_B - 1, (E[0] + fx * 2.6 + lx * 1.0, E[1] + fy * 2.6 + ly * 1.0, FL + 0.78),
         (mid[0], mid[1], FL + 0.86), 30),
    ], shake=0.005, seed=8022)
    # B: через его правое плечо — мордочка дракончика в скорлупе
    look.camera_move(cams["B"], [
        (CUT_B, (POS[0] - fx * 0.55 + rx * 1.25, POS[1] - fy * 0.55 + ry * 1.25, FL + 1.7),
         (E[0], E[1], FL + 0.48), 40),
        (CUT_D - 1, (POS[0] - fx * 0.45 + rx * 1.15, POS[1] - fy * 0.45 + ry * 1.15, FL + 1.65),
         (E[0], E[1], FL + 0.5), 46),
    ], shake=0.004, seed=8023)
    # D: спереди-слева у скорлупы — чих летит ему в лицо, он смеётся
    look.camera_move(cams["D"], [
        (CUT_D, (E[0] + fx * 1.0 + lx * 1.5, E[1] + fy * 1.0 + ly * 1.5, FL + 0.86),
         (POS[0] + fx * 0.45, POS[1] + fy * 0.45, FL + 0.95), 26),
        (CUT_C - 1, (E[0] + fx * 1.05 + lx * 1.55, E[1] + fy * 1.05 + ly * 1.55, FL + 0.88),
         (POS[0] + fx * 0.45, POS[1] + fy * 0.45, FL + 0.98), 26),
    ], shake=0.005, seed=8025)
    look.camera_move(cams["C"], [
        (CUT_C, (E[0] + fx * 2.0 + lx * 0.6, E[1] + fy * 2.0 + ly * 0.6, FL + 0.42),
         (E[0] - fx * 0.35, E[1] - fy * 0.35, FL + 0.86), 30),
        (F1, (E[0] + fx * 1.85 + lx * 0.55, E[1] + fy * 1.85 + ly * 0.55, FL + 0.42),
         (E[0] - fx * 0.35, E[1] - fy * 0.35, FL + 0.88), 32),
    ], shake=0.004, seed=8024)
    SO.far_clip()
    return dict(frames=(F0, F1))
