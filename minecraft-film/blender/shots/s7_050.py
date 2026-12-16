"""s7_050 · Улыбка (5 с = 120 кадров). Музыка «Movement Proposition» (стихает).

Тёмный участок тоннеля без фонарей: свет только от фонаря на вагонетке и
фиолетовый — от яйца на дне.
A (1–56): 1DEX1 в темноте переводит дух, смотрит на яйцо, моргает.
B (57–70): глазами 1DEX1 вперёд, в темноту — и вдруг прямо у лица светится
   ухмылка Улыбки (скример).
C (71–120): спереди на 1DEX1: он орёт без звука — рот на пол-лица, зрачки-
   точки; вместо крика визжат колёса на повороте, искры из-под вагонеток.
   Ухмылки уже нет. Он моргает и озирается; Хранительница смотрит на него.
"""

import math

import bpy

from mcfilm import look, minecart, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7

F0, F1 = 1, 120
V8 = 8.0
Y0 = 197.1                      # y передней вагонетки в F0 (конец s7_040)
CUT_B, CUT_C = 57, 71
T_SCARE = 61                    # ухмылка у лица
T_GONE = 72                     # исчезла (уже на склейке)
FZ = minecart.FLOOR_Z


def build():
    T = S7.tunnel(F0, F1, station=False, lantern_power=320.0)
    sc = bpy.context.scene
    tr = T["track"]
    s0 = Y0 - S7.ROUTE[0][1]
    c1, c2, s_of = S7.carts(F0, F1, speeds=[(F0, V8), (F1, V8)], s0=s0)
    S7.cart_sound(c1, F0, F1, s_of)
    S7.powered_switch(T, F0)
    S7.egg_in_cart(c1, F0, power=16.0)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(a, c1)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, (0.0, 0.0, FZ), turn=180.0)
    FREE = {"arm_up.L": (-30, 0, 12), "arm_lo.L": (-60, 0, 0)}
    REST = {**FREE, "arm_up.R": (-30, 0, -14), "arm_lo.R": (-20, 0, 0)}
    a.pose(F0, "kneel", extra={**REST, "chest": (-4, -36, 0), "head": (-8, -66, 0)})
    a.face(F0, brows="up", mouth=0.2, lids=0.0)
    # отдышался, повернулся вперёд, смотрит вниз на яйцо
    a.pose(16, "kneel", extra={**REST, "chest": (8, 0, 0), "head": (-2, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(18, brows=0, mouth=0.15, lids=0.2)
    for f in (20, 30, 40):                        # дышит
        a.bone_rot("chest", f, (10, 0, 0))
        a.bone_rot("chest", f + 5, (4, 0, 0))
    a.pose(34, "kneel", extra={**REST, "chest": (16, 0, 0), "head": (30, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(36, brows=0, mouth=0.0, lids=0.35)      # смотрит на яйцо, улыбнулся глазами
    a.blink(44)
    a.pose(52, "kneel", extra={**REST, "chest": (6, 0, 0), "head": (-4, 0, 0)},
           easing="EASE_IN_OUT")                    # снова вперёд
    a.face(54, brows=0, mouth=0.0, lids=0.25)
    # скример: отпрянул назад, рот на пол-лица, зрачки-точки
    a.pose(T_SCARE + 2, "kneel", extra={**FREE, "chest": (-16, 0, 0), "head": (6, 0, 0),
                                        "arm_up.R": (-30, 0, -50), "arm_lo.R": (-70, 0, 0),
                                        "arm_up.L": (-30, 0, 50), "arm_lo.L": (-70, 0, 0)},
           easing="EASE_OUT")
    a.face(T_SCARE + 1, brows="up", mouth=1.0, lids=0.0)
    for side in "RL":
        a.bone_scale(f"eye.{side}", T_SCARE, (1, 1, 1))
        a.bone_scale(f"eye.{side}", T_SCARE + 2, (0.45, 0.45, 0.45))
        a.bone_scale(f"eye.{side}", 96, (0.45, 0.45, 0.45))
        a.bone_scale(f"eye.{side}", 100, (1, 1, 1))
    a.bone_scale("mouth", T_SCARE + 3, (1.6, 2.6, 1.0))
    for f in range(T_SCARE + 6, 92, 4):               # орёт: челюсть дрожит
        a.bone_scale("mouth", f, (1.6, 2.3 + 0.3 * ((f // 4) % 2), 1.0))
    a.bone_scale("mouth", 94, (1.0, 0.2, 1.0))
    a.face(94, brows="up", mouth=0.1, lids=0.0)
    a.pose(88, "kneel", extra={**FREE, "chest": (-12, 0, 0), "head": (4, 0, 0),
                               "arm_up.R": (-26, 0, -46), "arm_lo.R": (-60, 0, 0),
                               "arm_up.L": (-26, 0, 46), "arm_lo.L": (-60, 0, 0)})
    # моргает, озирается: где оно?
    a.blink(98)
    a.pose(102, "kneel", extra={**REST, "chest": (-4, 20, 0), "head": (-6, 50, 0)},
           easing="EASE_IN_OUT")
    a.pose(110, "kneel", extra={**REST, "chest": (-4, -16, 0), "head": (-10, -46, 0)},
           easing="EASE_IN_OUT")
    a.face(108, brows="down", mouth=0.0, lids=0.1)
    a.pose(F1, "kneel", extra={**REST, "chest": (-2, -18, 0), "head": (-8, -54, 0)})
    a.life(F0, F1, seed=7051, amount=0.15, gaze=False)
    a.finish()

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(k, c2)
    k.place(F0, (0.0, 0.0, FZ), turn=180.0)
    k.pose(F0, "crouch", extra={**S6.STAFF_ACROSS, "chest": (2, -34, 0), "head": (-6, -62, 0)})
    k.pose(22, "crouch", extra={**S6.STAFF_ACROSS, "chest": (8, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(22, brows=0, lids=0.3)
    # поворот: держится, её мотает
    k.pose(78, "crouch", extra={**S6.STAFF_ACROSS, "chest": (10, 18, 0), "head": (-4, 10, 0)},
           easing="EASE_IN_OUT")
    k.pose(92, "crouch", extra={**S6.STAFF_ACROSS, "chest": (10, 22, 0), "head": (-8, 0, 0)})
    # смотрит на него: что это было?
    k.pose(104, "crouch", extra={**S6.STAFF_ACROSS, "chest": (0, 0, 0), "head": (-10, 0, 8)},
           easing="EASE_IN_OUT")
    k.face(104, brows="one_up", mouth=0.0, lids=0.15)
    k.pose(F1, "crouch", extra={**S6.STAFF_ACROSS, "chest": (0, 0, 0), "head": (-12, 0, 10)})
    k.life(F0, F1, seed=7052, amount=0.2, gaze=False)
    k.finish()

    # ================= Улыбка (на борту вагонетки, лицом к нему) =========
    sm = V.build("smile", "Smile", loc=(0.0, 0.0, 0.0), turn=0.0, frame=F0, weapon=False)
    sm.rig.parent = c1
    sm.rig.matrix_parent_inverse.identity()
    perch = (0.0, 1.42, 0.06)
    sm.place(F0, perch, turn=0.0)
    sm.pose(F0, "crouch", extra={"chest": (24, 0, 0), "head": (-20, 0, 6),
                                 "arm_up.R": (-60, 0, -20), "arm_lo.R": (-70, 0, 0),
                                 "arm_up.L": (-60, 0, 20), "arm_lo.L": (-70, 0, 0)})
    sm.pose(T_SCARE + 4, "crouch", extra={"chest": (30, 0, 0), "head": (-16, 0, -8),
                                          "arm_up.R": (-70, 0, -20), "arm_lo.R": (-70, 0, 0),
                                          "arm_up.L": (-70, 0, 20), "arm_lo.L": (-70, 0, 0)})
    sm.finish(ground=False)
    S5.show_from(sm, T_SCARE)
    S5.hide_from(sm, T_GONE)
    # слабый холодный свет снизу (как фонариком под подбородок): лицо остаётся
    # чёрным, светятся только глаза и ухмылка; без дымки в пыли тоннеля
    grin = look.point("SmileGlow", (0, 0, 0), color=(0.75, 0.9, 1.0), power=0.0, radius=0.1)
    grin.parent = c1
    grin.matrix_parent_inverse.identity()
    grin.location = (0.0, 0.85, 0.75)
    grin.data.volume_factor = 0.0
    for f, e in ((T_SCARE - 1, 0.0), (T_SCARE, 3.0), (T_GONE - 1, 3.0), (T_GONE, 0.0)):
        grin.data.energy = e
        grin.data.keyframe_insert("energy", frame=f)
        for fc in (grin.data.animation_data.action.fcurves
                   if hasattr(grin.data.animation_data.action, "fcurves") else []):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    sfx.at(T_SCARE, "mob/endermen/scream3", obj=c1, vol=1.0, pitch=0.8)
    sfx.at(T_SCARE, "mob/ghast/affectionate_scream", obj=c1, vol=0.6, pitch=0.6)

    # ================= поворот: визг колёс и искры =================
    t_in = None
    for f in range(F0, F1 + 1):
        p = tr.pos(s_of(f))
        if t_in is None and p[0] > 0.6:
            t_in = f
    t_in = t_in or 74
    f_out = t_in
    for f in range(t_in, F1 + 1):
        tg = tr.tangent(s_of(f))
        if tg[0] < 0.98:
            f_out = f
    sfx.at(t_in - 2, "minecart/base", obj=c1, vol=1.0, pitch=1.9, dur=2.0)
    sfx.at(t_in, "random/anvil_land", obj=c1, vol=0.25, pitch=2.0)
    sfx.at(t_in + 6, "block/chain/step3", obj=c1, vol=0.8, pitch=1.8)
    sfx.at(t_in + 14, "random/anvil_land", obj=c2, vol=0.2, pitch=1.9)

    # ================= камеры =================
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)

    # искры из-под колёс на повороте (остаются позади — мир)
    for i, f in enumerate(range(t_in - 2, f_out + 4, 2)):
        for cart, ds in ((c1, 0.0), (c2, -S7.CART_GAP)):
            s = s_of(f) + ds
            p = tr.pos(s)
            tg = tr.tangent(s)
            nx, ny = tg[1], -tg[0]                    # наружу поворота (вправо от хода)
            q = (p[0] - nx * 0.45, p[1] - ny * 0.45, 0.08)
            particles.burst(f"WheelSparks_{cart.name}_{i}", q, f, kind="spark", count=4,
                            speed=(1.5, 3.5), life=(5, 10), size=(0.06, 0.02), gravity=-6.0,
                            camera=view, seed=7053 + i * 7 + (0 if ds == 0 else 3), radius=0.1)

    def rig_cam(key, cart, keys, shake):
        tgt = look.camera_move(cams[key], keys, ease="EASE_IN_OUT", shake=shake,
                               seed=7060 + ord(key))
        S7.on_cart(cams[key], cart)
        S7.on_cart(tgt, cart)

    # A: спереди-справа на 1DEX1, в полутьме
    rig_cam("A", c1, [
        (F0, (0.8, 2.0, 1.45), (0.0, -0.3, 1.1), 30),
        (CUT_B - 1, (0.7, 1.8, 1.4), (0.0, -0.2, 1.15), 34),
    ], 0.012)
    # B: его глазами вперёд — и ухмылка прямо в камеру
    rig_cam("B", c1, [
        (CUT_B, (0.0, 0.32, 1.42), (0.0, 6.0, 1.2), 24),
        (CUT_C - 1, (0.0, 0.3, 1.4), (0.0, 6.0, 1.25), 24),
    ], 0.02)
    # C: спереди-слева на него: орёт; поворот
    rig_cam("C", c1, [
        (CUT_C, (-0.4, 1.55, 1.35), (0.0, 0.0, 1.35), 26),
        (F1, (-0.55, 1.75, 1.4), (0.0, -0.6, 1.2), 24),
    ], 0.025)
    _ = math
    return dict(frames=(F0, F1))
