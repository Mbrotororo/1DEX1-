"""s6_060 · Яйцо прыгает в руки (8 с = 192 кадра). «The Descent».

A (1–72): из колодца башни: яйцо само скачет вниз по ступеням — «тук…
тук… тук» — и замирает на ступени, будто прислушивается. Сердце бьётся.
B (73–128): сверху по лестнице: 1DEX1 с алмазным топором взбегает по
витку, запрыгивая на ступени. Слышит «тук-тук», поднимает голову.
C (129–192): 3/4 спереди: он выскакивает на ступень — и яйцо прыгает ему
прямо в руки. Он успевает убрать топор за спину и ловит яйцо обеими
руками, его чуть отбрасывает назад. Брови
вверх. Яйцо светится у него в руках — и не исчезает. Он смотрит на яйцо,
потом вверх, на лестницу.
"""

import math

import bpy
from mathutils import Vector

from mcfilm import anim, look, props3d, sets, sfx, tex

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6

F0, F1 = 1, 192
T_B, T_C = 73, 129
U_DEX0, U_DEX1 = 21.5, 26.9           # 1DEX1 бежит со ступени на ступень
T_RUN = 36
T_LEAP = 142                          # яйцо отталкивается от ступени 29
N_FLY = 13
EGG_ARM = (0.0, -0.40, 0.80)          # низ яйца у груди, по центру (держит двумя руками)


def _tangent(u):
    a = math.radians(-90.0 + (u + 0.5) * 22.5)
    return anim.Anim.heading(-math.sin(a), math.cos(a))


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0)
    Z = env["Z"]
    egg, light = env["egg"], env["egg_light"]
    props3d.egg_light_follow(egg, light)
    st = {i: sets.keep_point(float(i), Z) for i in range(26, 33)}

    # ================= яйцо скачет вниз =================
    egg.location = st[32]
    egg.keyframe_insert("location", frame=F0)
    hops = [(st[31], 9, 0.35), (st[30], 9, 0.35), (st[29], 9, 0.35)]
    t_29 = S6.egg_hops(egg, F0 + 2, hops, camera=view, seed=6060)

    # ================= 1DEX1 =================
    a = S6.dex(frame=F0, loc=sets.keep_point(U_DEX0, Z), turn=_tangent(U_DEX0), axe=True)
    S6.dex_sheathe_ready(a, F0)
    a.pose(F0, "hold")
    a.face(F0, brows="angry", mouth=0.15)
    f_top = sets.keep_climb(a, T_RUN, U_DEX0, U_DEX1, Z, speed=4.2, hop=0.32, hop_air=6,
                            hop_crouch=1)
    T_HEAR = T_C - 18
    a.face(T_HEAR, brows="up", mouth=0.0, lids=0.0)
    # стоит: впереди на ступени — яйцо
    a.pose(f_top + 1, "hold", extra={"head": (-12, 6, 0), "chest": (-4, 0, 0)},
           easing="EASE_OUT")
    a.face(f_top + 2, brows="up", mouth=0.2, lids=0.0)
    a.look(f_top + 2, 0)
    # яйцо присело на ступени — топор за спину: ловить надо двумя руками
    T_SH = T_LEAP - 20
    S5.sheathe_axe(a, T_SH, settle=12, base="hold",
                   extra={"head": (-12, 6, 0), "chest": (-4, 0, 0)})
    # ловит: обе руки вперёд под яйцо, корпус назад
    T_CATCH = T_LEAP + 3 + N_FLY
    a.pose(T_CATCH - 5, "hold", extra={"arm_up.R": (-72, 0, 22), "arm_lo.R": (-28, 0, 0),
                                       "arm_up.L": (-72, 0, -22), "arm_lo.L": (-28, 0, 0),
                                       "head": (-6, 0, 0)},
           easing="EASE_OUT")
    CATCH = {**S6.EGG_HUG, "chest": (-14, 0, 0), "head": (8, 0, 0)}
    a.pose(T_CATCH + 2, "hold", extra=CATCH, easing="EASE_OUT")
    a.tilt(T_CATCH, 0, 0)
    a.tilt(T_CATCH + 3, -6, 0)
    a.tilt(T_CATCH + 10, 0, 0)
    sfx.at(T_CATCH, "dig/cloth2", obj=a.rig, vol=0.8)
    sfx.mark(a.rig, T_CATCH + 4, "step", amp=0.5)
    a.face(T_CATCH, brows="up", mouth=0.35, lids=0.0)
    a.blink(T_CATCH + 9)
    a.pose(T_CATCH + 14, "hold", extra={**S6.EGG_HUG, "head": (26, 4, 0), "chest": (4, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_CATCH + 14, brows="up", mouth=0.1, lids=0.0)
    a.blink(T_CATCH + 24)
    # вверх, на лестницу — туда, откуда оно прискакало
    a.pose(F1 - 8, "hold", extra={**S6.EGG_HUG, "head": (-22, -8, 0)}, easing="EASE_IN_OUT")
    a.face(F1 - 10, brows="down", mouth=0.0)
    a.life(F0, F1, seed=6061, amount=0.3, gaze=False)
    a.finish()

    # яйцо у груди с кадра T_CATCH; полёт — прямо в эту точку
    held = S6.egg_hold(egg, a, T_CATCH, loc=EGG_ARM)
    sc = bpy.context.scene
    sc.frame_set(T_CATCH)
    bb = [held.matrix_world @ Vector(c) for c in held.bound_box]
    tgt = Vector((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, min(v.z for v in bb)))
    p0 = Vector(st[29])
    keys = []
    for k in range(N_FLY + 1):
        t = k / N_FLY
        z = p0.z + (tgt.z - p0.z) * t + 4 * 0.75 * t * (1 - t)
        keys.append((T_LEAP + 3 + k, Vector((p0.x + (tgt.x - p0.x) * t,
                                             p0.y + (tgt.y - p0.y) * t, z))))
    # присел — толчок — летит (ключи после прыжков по ступеням)
    egg.location = p0
    egg.keyframe_insert("location", frame=T_LEAP)
    s0 = S6.EGG_SCALE
    for f, (kx, kz) in ((T_LEAP, (1.0, 1.0)), (T_LEAP + 2, (1.14, 0.78)),
                        (T_LEAP + 5, (0.9, 1.15)), (T_CATCH - 1, (1.0, 1.0))):
        egg.scale = (s0 * kx, s0 * kx, s0 * kz)
        egg.keyframe_insert("scale", frame=f)
    for f, v in keys:
        egg.location = v
        egg.keyframe_insert("location", frame=f)
    for fc in tex.fcurves(egg):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if T_LEAP <= kp.co[0] <= T_CATCH:
                    kp.interpolation = "LINEAR"
    sfx.at(T_LEAP + 3, "mob/endermen/portal", pos=tuple(p0), vol=0.25, pitch=1.5)
    # сердце: на ступени — редко, перед прыжком и в руках — чаще и ярче
    beats = [8, 23, 38, t_29 + 4, t_29 + 22, t_29 + 40, T_LEAP - 16, T_LEAP - 4,
             T_CATCH + 4, T_CATCH + 16, T_CATCH + 27, T_CATCH + 37]
    beats = [b for b in beats if F0 <= b <= F1]
    props3d.egg_heartbeat(egg, light, beats)
    props3d.egg_aura(egg, (t_29, T_LEAP + 2), camera=view, rate=4.0, seed=6063,
                     beats=[b for b in beats if t_29 <= b < T_LEAP], at=st[29])
    # свет остаётся на «мировом» яйце: после поимки оно (невидимое) стоит у
    # груди 1DEX1 — там, где поймано

    # ================= камеры =================
    # A: через колодец с северной стороны: яйцо скачет по ступеням 32 → 29
    look.camera_move(cams["A"], [
        (F0, (-0.3, 24.3, Z + 33.5), (0.9, 17.7, Z + 33.0), 28),
        (t_29, (-0.35, 24.25, Z + 33.4), (-3.3, 19.6, Z + 30.4), 32),
        (T_B - 1, (-0.4, 24.2, Z + 33.3), (-3.6, 19.7, Z + 30.2), 38),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6064)
    # B: сверху по витку: 1DEX1 взбегает к нам
    look.camera_move(cams["B"], [
        (T_B, (-3.9, 21.9, Z + 30.6), (-1.5, 27.2, Z + 25.3), 26),
        (T_C - 1, (-3.85, 21.95, Z + 30.5), (-3.4, 25.6, Z + 27.6), 24),
    ], ease="EASE_IN_OUT", shake=0.012, seed=6065)
    # C: 3/4 спереди, из колодца: яйцо слева прыгает ему в руки
    look.camera_move(cams["C"], [
        (T_C, (-2.4, 20.4, Z + 30.5), (-4.0, 22.6, Z + 29.3), 28),
        (T_CATCH, (-2.45, 20.5, Z + 30.45), (-4.3, 23.5, Z + 29.2), 32),
        (F1, (-2.55, 20.7, Z + 30.4), (-4.35, 23.6, Z + 29.4), 36),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6066)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
