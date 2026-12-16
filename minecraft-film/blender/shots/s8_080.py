"""s8_080 · Бегство (9 с = 216 кадров).

A (1–80): из-за головы дракона на юг, на ворота: дракон ревёт — и злодеи
   бегут. Первым срывается Крипер (размахивая руками, со всех ног), за ним
   рассыпается орда Заражённого: кто в ворота, кто вдоль стен.
B (81–140): с моста, низко: из тоннеля ворот прямо на камеру вылетает Крипер,
   оглядывается и прибавляет; следом вываливаются зомби.
C (141–216): у надвратной башни, в тени: Агент спокойно что-то зарисовывает в
   блокнот, пока мимо бегут зомби. Поднимает глаза на дракона, захлопывает
   блокнот, убирает его и не спеша уходит в ворота.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, dragon, items, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 216
CUT_B, CUT_C = 81, 141
D_ROOT = (-1.62, -10.0)          # где стоит дракон после s8_070 (лицом на восток)
FACE_E = 90.0
AG = (-4.6, -30.8)               # Агент у надвратной башни
CR0 = (5.5, -19.0)               # Крипер
Y = S8.YOUNG_SCALE
HZ = S8.LEG_H["crouch"] * dragon.MPX * Y


def ST(**kw):
    base = dict(wings="fold_lie", legs="crouch", tail_curl=10, tail_lift=-2)
    base.update(kw)
    return S8.dstate(**base)


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = env["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=8801)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3)], (F0, F1), seed=8802)
    for i, (x, y) in enumerate(((-6.0, -18.0), (8.0, -16.0), (2.0, -26.0))):
        particles.smoke(f"BreathMist{i}", (x, y, Z + 0.2), (F0, F1), kind="breath", rate=1.4,
                        life=(60, 110), rise=0.25, drift=(0.35, 0.1), size=(1.2, 3.4),
                        spread=1.6, camera=view, seed=8803 + i)
    rnd = random.Random(8804)
    gz = float(Z)

    # ================= дракон: ревёт на ворота =================
    root = (D_ROOT[0], D_ROOT[1], Z + HZ)
    d = dragon.build("Dragon", location=root, facing=FACE_E, scale=Y, eye_glow=16.0)
    ROAR = dict(neck_base=-28, neck=8, neck_yaw=-52, head=(-10, -18))
    keys = [(F0, ST(**ROAR, jaw=3.4)), (34, ST(**dict(ROAR, neck_base=-30), jaw=3.6)),
            (44, ST(**dict(ROAR, neck_base=-22, neck=12), jaw=0.6)),
            (90, ST(**dict(ROAR, neck_base=-20, neck=12, head=(-4, -12)), jaw=0.5)),
            (150, ST(neck_base=-22, neck=12, neck_yaw=-40, head=(-2, -8), jaw=0.5)),
            (176, ST(neck_base=-30, neck=6, neck_yaw=-44, head=(-10, -14), jaw=2.8)),
            (190, ST(neck_base=-24, neck=10, neck_yaw=-40, head=(-6, -10), jaw=0.5)),
            (F1, ST(neck_base=-22, neck=12, neck_yaw=-36, head=(-4, -8), jaw=0.4))]
    for f, st in keys:
        S8.key(d, f, st, loc=root, turn=FACE_E)
    S8.blink(d, 120)
    sfx.at(F0, "mob/enderdragon/growl4", obj=d.rig, vol=1.0, pitch=0.9)
    sfx.at(172, "mob/enderdragon/growl2", obj=d.rig, vol=0.9, pitch=1.05)
    nose0 = S8.nose(d, 10)
    print(f"S8_080 nose={tuple(round(v, 2) for v in nose0)}")

    # 1DEX1 рядом с драконом (виден на общем плане)
    a = S7.dex(frame=F0, loc=(D_ROOT[0] + 8.4, D_ROOT[1] + 0.1, gz), turn=-98.0)
    S7.axe_in_hand_from_start(a, F0)
    a.pose(F0, "idle", extra={"head": (-6, -30, 0), "arm_up.R": (-26, 0, -6),
                              "arm_lo.R": (-20, 0, 0)})
    a.pose(60, "idle", extra={"head": (-4, -40, 0), "arm_up.R": (-26, 0, -6),
                              "arm_lo.R": (-20, 0, 0)}, easing="EASE_IN_OUT")
    a.face(F0, brows="angry", mouth=0.0, lids=0.2)
    a.life(F0, F1, seed=8805, amount=0.15, gaze=False)
    a.finish()

    # ================= Крипер: первым и со всех ног =================
    cr = V.build("creeper", "Creeper", loc=(CR0[0], CR0[1], gz), turn=-30.0, frame=F0)
    cr._loc = (CR0[0], CR0[1], gz)
    cr.pose(F0, "idle", extra={"head": (-10, 20, 0)})
    cr.face(F0, brows="up", mouth=0.5, lids=0.0)
    cr.pose(6, "idle", extra={"chest": (-10, 0, 0), "head": (-20, 0, 0),
                              "arm_up.R": (-40, 0, -50), "arm_up.L": (-40, 0, 50)},
            easing="EASE_OUT")                           # подпрыгнул от рёва
    sfx.at(6, "mob/creeper/say2", obj=cr.rig, vol=0.7, pitch=1.4)
    cr_path = [(CR0[0], CR0[1], gz), (1.0, -31.0, gz), (0.4, -38.0, gz), (0.2, -58.0, gz)]
    f_cr = cr.walk(12, cr_path, speed=6.3)
    cr.face(14, brows="up", mouth=1.0, lids=0.0)
    print(f"S8_080 creeper end={f_cr}")
    cr.life(F0, F1, seed=8806, amount=0.15, gaze=False)
    cr.finish()

    # ================= орда Заражённого =================
    inf = V.build("infected", "Infected", loc=(-1.5, -21.0, gz), turn=60.0, frame=F0)
    inf._loc = (-1.5, -21.0, gz)
    inf.pose(F0, "idle", extra={"head": (-14, 30, 0), "arm_up.R": (-60, 0, -20),
                                "arm_lo.R": (-30, 0, 0)})
    inf.face(F0, brows="angry", mouth=0.6, lids=0.0)
    inf.pose(18, "idle", extra={"head": (-6, 10, 0), "chest": (-6, 0, 0)}, easing="EASE_OUT")
    inf.face(18, brows="up", mouth=0.3, lids=0.0)
    inf.walk(26, [(-1.5, -21.0, gz), (-0.6, -31.0, gz), (-0.4, -38.0, gz), (-0.6, -60.0, gz)],
             speed=4.6)
    inf.life(F0, F1, seed=8807, amount=0.15, gaze=False)
    inf.finish()

    def flee_gate(s, r):
        return [(s[0] * 0.4 + r.uniform(-0.8, 0.8), -33.0), (r.uniform(-1.2, 1.2), -38.5),
                (r.uniform(-1.4, 1.4), -60.0)]

    def flee_side(s, r):
        side = -1 if s[0] < 0 else 1
        return [(side * r.uniform(12.0, 16.0), s[1] - r.uniform(4.0, 7.0)),
                (side * r.uniform(18.0, 22.0), -31.0)]

    near = S5.horde("ZG", 7, (-0.5, -28.0), F0 + 10, flee_gate, spread=(3.0, 1.6),
                    speed=(2.3, 2.9), seed=8808, w=w, Z=Z)
    far = S5.horde("ZF", 5, (2.0, -19.0), F0 + 16, flee_gate, spread=(4.0, 2.0),
                   speed=(2.3, 2.9), seed=8809, w=w, Z=Z)
    side = S5.horde("ZS", 5, (0.0, -23.0), F0 + 12, flee_side, spread=(6.0, 2.0),
                    speed=(2.0, 2.6), seed=8810, w=w, Z=Z)
    for z in near + far + side:
        z.finish()
    sfx.at(14, "mob/zombie/say3", pos=(0.0, -24.0, gz + 1.0), vol=0.7, pitch=0.9)
    sfx.at(26, "mob/zombie/say1", pos=(2.0, -28.0, gz + 1.0), vol=0.6, pitch=1.1)

    # ================= Агент с блокнотом =================
    ag = V.build("agent", "Agent", loc=(AG[0], AG[1], gz), turn=-140.0, frame=F0, weapon=False)
    ag._loc = (AG[0], AG[1], gz)
    # книга плашмя на ладони (twist 90: обложкой вниз, страницами к лицу)
    book = items.hold(ag.ch, items.build("book", obj_name="AgentBook"), "L", tilt=10,
                      twist=90)
    quill = items.hold(ag.ch, items.build("feather", obj_name="AgentQuill"), "R", tilt=40)
    xbow = items.build("crossbow_standby", obj_name="Agent_xbow_back")
    items.on_back(ag.ch, xbow, "bow")
    WRITE = {"arm_up.L": (-52, 0, 14), "arm_lo.L": (-58, 0, 0), "arm_up.R": (-46, 0, -12),
             "arm_lo.R": (-70, 0, 0), "chest": (8, 0, 0), "head": (30, 6, 0)}
    ag.pose(F0, "idle", extra=WRITE)
    ag.face(F0, brows=0, mouth=0.0, lids=0.35)
    sfx.at(CUT_C + 4, "item/book/open_flip2", obj=ag.rig, vol=0.35)
    # пишет: мелкие движения кисти; изредка поднимает глаза на дракона
    for k, f in enumerate(range(F0 + 6, 150, 7)):
        dz = (k % 2) * 6
        ag.pose(f, "idle", extra={**WRITE, "arm_lo.R": (-70 - dz, 0, 0),
                                  "arm_up.R": (-46 + dz * 0.5, 0, -12 + dz)},
                easing="EASE_IN_OUT")
    LOOK = {**WRITE, "head": (-10, -24, 0), "chest": (2, 0, 0)}
    ag.pose(96, "idle", extra=LOOK, easing="EASE_IN_OUT")
    ag.face(96, brows=0, mouth=0.0, lids=0.15)
    ag.pose(110, "idle", extra=WRITE, easing="EASE_IN_OUT")
    ag.face(112, brows=0, mouth=0.0, lids=0.35)
    # захлопнул, убрал — и уходит
    T_CLOSE = 172
    ag.pose(T_CLOSE - 4, "idle", extra={**LOOK, "head": (-8, -30, 0)}, easing="EASE_IN_OUT")
    ag.face(T_CLOSE - 4, brows="down", mouth=0.0, lids=0.2)
    ag.pose(T_CLOSE + 2, "idle", extra={"arm_up.L": (-40, 0, 20), "arm_lo.L": (-60, 0, 0),
                                        "arm_up.R": (-30, 0, 20), "arm_lo.R": (-80, 0, 0),
                                        "head": (6, -10, 0)}, easing="EASE_OUT")
    sfx.at(T_CLOSE + 2, "item/book/close_put1", obj=ag.rig, vol=0.5)
    S5.key_visible(book, T_CLOSE + 8, False)
    S5.key_visible(quill, T_CLOSE + 8, False)
    ag.pose(T_CLOSE + 10, "idle", extra={"head": (-4, -6, 0)}, easing="EASE_IN_OUT")
    f_ag = ag.walk(T_CLOSE + 14, [(AG[0], AG[1], gz), (-1.3, -33.4, gz), (-0.9, -46.0, gz)],
                   speed=1.25)
    print(f"S8_080 agent end={f_ag}")
    ag.life(F0, F1, seed=8811, amount=0.08, gaze=False)
    ag.finish()

    # ================= камеры =================
    # A: из-за головы дракона на ворота
    nz = nose0
    camA = Vector((nz.x - 1.6, nz.y + 4.2, nz.z + 1.4))
    look.camera_move(cams["A"], [
        (F0, tuple(camA), (0.6, -36.0, gz + 2.4), 24),
        (CUT_B - 1, tuple(camA + Vector((0.4, -0.8, -0.2))), (0.4, -37.0, gz + 2.0), 26),
    ], shake=0.012, seed=8812)
    S5.jolt(cams["A"], 4, amp=0.10, dur=20, seed=8813)
    # B: с моста, низко, на тоннель ворот
    look.camera_move(cams["B"], [
        (CUT_B, (2.1, -48.5, gz + 1.0), (0.2, -36.0, gz + 2.0), 24),
        (CUT_C - 1, (2.2, -48.9, gz + 1.05), (-0.4, -44.0, gz + 1.4), 22),
    ], shake=0.012, seed=8814)
    # C: Агент в тени башни, мимо бегут зомби; потом за ним — к воротам
    # спереди-слева от Агента (он смотрит на северо-запад): фонарный столб
    # (−4, −30) — у него за спиной, не между ним и камерой
    # спереди-слева от Агента; столб (−4, −30) за краем кадра (объектив 40)
    look.camera_move(cams["C"], [
        (CUT_C, (-7.4, -29.6, gz + 1.55), (AG[0], AG[1], gz + 1.6), 40),
        (T_CLOSE + 10, (-7.3, -29.6, gz + 1.55), (AG[0] + 0.2, AG[1] - 0.2, gz + 1.6), 40),
        # уходит к воротам: камера ведёт его взглядом
        (F1, (-7.0, -29.3, gz + 1.6), (-2.6, -32.4, gz + 1.6), 36),
    ], shake=0.008, seed=8815)
    _ = math, rnd
    return dict(frames=(F0, F1))
