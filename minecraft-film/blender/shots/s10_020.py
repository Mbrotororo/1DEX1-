"""s10_020 · Кольцо (12,5 с = 300 кадров). «Mighty and Meek».

A (1–80): у самой травы: выжженное кольцо, в середине — новое яйцо дракона,
   над ним поднимаются фиолетовые искры, оно бьётся, как сердце. Сзади в
   кадр входят ноги 1DEX1, он медленно подходит.
B (81–215): сбоку: опускается на одно колено перед яйцом. Тянет к нему руки —
   и замирает: в башне яйцо от него отпрыгивало. Чуть отводит руки. Потом
   всё-таки касается: яйцо остаётся на месте. Он берёт его двумя руками,
   поднимает и прижимает к груди.
C (216–300): крупно: лицо в фиолетовом свете, глаза блестят, он улыбается.
   Яйцо стучит, как сердце (тот же стук, что в башне).
"""

import math

import bpy
from mathutils import Matrix, Vector

from mcfilm import fight, look, sfx

from shots import s5_common as S5
from shots import s10_common as S10

F0, F1 = 1, 300
CUT_B, CUT_C = 81, 216
T_WALK = 6
SPEED = 1.0
LEAN = 66                     # наклон корпуса к яйцу
K_GRAB = 0.78                 # берёт яйцо за бока повыше (низ ему не достать)
T_REACH0 = 132                # руки тянутся
T_HESIT = 148                 # замер в 15 см от яйца
T_BACK = 158                  # чуть отвёл руки
T_TOUCH = 172                 # коснулся: яйцо не прыгнуло
T_LIFT = 188                  # поднимает
T_HOLD = 212                  # прижал к груди
BEATS = [22, 54, 96, 176, 232, 262, 290]


def _smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def build():
    env = S10.field(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10020, egg_beats=BEATS)
    cams, view = env["cams"], env["view"]
    sc = env["scene"]
    egg, glow = env["egg"], env["egg_light"]
    ring = S10.ground(S10.RING)
    p0 = S10.ground(S10.STOP)
    tdir = (ring - p0).xy.to_3d().normalized()        # куда он идёт и смотрит
    right = Vector((tdir.y, -tdir.x, 0.0))             # его правая рука
    kneel_at = S10.ground(S10.KNEEL_AT)
    turn = S10.heading(p0, ring)

    # ------------------------------------------------ 1DEX1
    a = S10.dex(frame=F0, loc=tuple(p0), turn=turn)
    a.pose(F0, "idle", extra={"chest": (3, 0, 0), "head": (18, 0, 0)})
    a.face(F0, brows="up", mouth=0.05, lids=0.0)
    f_arr = a.walk(T_WALK, [tuple(p0), tuple(kneel_at)], speed=SPEED, ease=0.7,
                   extra={"chest": (4, 0, 0), "head": (20, 0, 0)})
    t_kn = f_arr + 4
    a.pose(f_arr, "idle", extra={"chest": (6, 0, 0), "head": (26, 0, 0)}, easing="EASE_OUT")
    kneel = S10.KNEEL
    # опускается сразу на оба колена (устал; одно колено упёрлось бы в яйцо)
    a.pose(t_kn + 8, "idle", extra={"chest": (16, 0, 0), "head": (16, 0, 0),
                                   "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0),
                                   "leg_up.L": (-30, 0, 0), "leg_lo.L": (50, 0, 0),
                                   "drop": 1.6}, easing="EASE_IN")
    a.pose(t_kn + 16, kneel, extra={"chest": (10, 0, 0), "head": (24, 0, 0)},
           easing="EASE_OUT")
    sfx.at(t_kn + 15, "step/grass3", obj=a.rig, vol=0.5, pitch=0.8)
    sfx.at(t_kn + 16, "step/grass1", obj=a.rig, vol=0.45, pitch=0.75)
    # тянется: корпус к яйцу, руки вперёд-вниз (точно кисти ставит reach ниже)
    lean = {"chest": (LEAN, 0, 0), "head": (-6, 0, 0)}
    reach_pose = dict(lean, **{"arm_up.R": (-50, 0, 10), "arm_lo.R": (-20, 0, 0),
                               "arm_up.L": (-50, 0, -10), "arm_lo.L": (-20, 0, 0)})
    a.pose(T_REACH0, kneel, extra=reach_pose, easing="EASE_IN_OUT")
    a.pose(T_HESIT, kneel, extra=reach_pose)
    a.pose(T_BACK, kneel, extra=dict(reach_pose, chest=(LEAN - 6, 0, 0)), easing="EASE_IN_OUT")
    a.pose(T_TOUCH, kneel, extra=reach_pose, easing="EASE_IN_OUT")
    a.pose(T_LIFT, kneel, extra=reach_pose)
    # поднимает и выпрямляется; яйцо у груди
    hold = dict(S10.EGG_HUG, chest=(6, 0, 0), head=(22, 0, 0))
    a.pose(T_HOLD, kneel, extra=hold, easing="EASE_IN_OUT")
    # выдохнул и чуть поднял голову (облегчение): глаза выходят из-под
    # чёлки, лицо — из-за верха яйца
    a.pose(CUT_C + 20, kneel, extra=dict(hold, head=(-8, 0, 0), chest=(2, 0, 0)),
           easing="EASE_IN_OUT")
    a.pose(CUT_C + 56, kneel, extra=dict(hold, head=(-10, 0, 0), chest=(0, 0, 0)),
           easing="EASE_IN_OUT")
    a.pose(F1, kneel, extra=S10.HOLD_END, easing="EASE_IN_OUT")
    # лицо: страх → удивление → облегчение → улыбка сквозь слёзы
    a.face(T_REACH0, brows="up", mouth=0.0)
    a.face(T_HESIT, brows="sad", mouth=0.1, lids=0.0)
    a.face(T_TOUCH + 4, brows="up", mouth=0.25)
    a.face(T_LIFT + 6, brows="sad", mouth=0.05, lids=0.15)
    a.face(CUT_C + 18, brows="sad", mouth=0.12, lids=0.12)      # глаза открыты: блестят
    a.face(CUT_C + 44, brows="up", mouth=0.18, lids=0.05)
    a.life(F0, F1, seed=10021, amount=0.25, blinks=True, gaze=False)
    a.finish()

    # ------------------------------------------------ руки и яйцо
    sc.frame_set(F0)
    h_e = egg.dimensions.z
    w_e = max(egg.dimensions.x, egg.dimensions.y)
    held = S10.egg_hold(egg, a, T_HOLD, scale=S10.EGG_SCALE)
    sc.frame_set(T_HOLD)
    m_hold = held.matrix_world.copy()
    m_ground = egg.matrix_world.copy()

    def egg_m(f):
        """Где яйцо (матрица) в кадре f: лежит → в руках → у груди."""
        if f <= T_LIFT:
            return m_ground
        if f >= T_HOLD:
            sc.frame_set(f)
            return held.matrix_world.copy()
        u = _smooth((f - T_LIFT) / (T_HOLD - T_LIFT))
        loc = m_ground.translation.lerp(m_hold.translation, u)
        lift = math.sin(u * math.pi) * 0.06                       # чуть выше по дуге
        q = m_ground.to_quaternion().slerp(m_hold.to_quaternion(), u)
        return Matrix.Translation(loc + Vector((0, 0, lift))) @ q.to_matrix().to_4x4() @ \
            Matrix.Diagonal(m_ground.to_scale().to_4d())

    for f in range(T_LIFT, T_HOLD + 1):
        m = egg_m(f)
        egg.matrix_world = m
        egg.keyframe_insert("location", frame=f)
        egg.keyframe_insert("rotation_euler", frame=f)
        glow.location = m.translation + Vector((0, 0, 0.6))
        glow.keyframe_insert("location", frame=f)
    sc.frame_set(F0)

    hw_grab = S10.egg_half_width(egg, K_GRAB)
    hw_hold = w_e / 2

    def side_pt(f, side, gap):
        """Кисть side у бока яйца (gap — зазор от поверхности, м). На земле
        берёт повыше (K_GRAB), у груди — по середине, как в S10.hug."""
        m = egg_m(f)
        u = 0.0 if f <= T_LIFT else (1.0 if f >= T_HOLD else
                                      _smooth((f - T_LIFT) / (T_HOLD - T_LIFT)))
        k = K_GRAB + (0.42 - K_GRAB) * u
        hw = hw_grab + (hw_hold - hw_grab) * u
        c = m @ Vector((0.0, 0.0, k * h_e / m.to_scale().z))
        sgn = 1.0 if side == "R" else -1.0
        # он не поворачивается на коленях: бока яйца — по его правой/левой руке;
        # «не решается» — кисти выше и ближе к себе, чуть в стороны
        away = (Vector((0, 0, 0.75)) - tdir * 0.45 + right * sgn * 0.35).normalized()
        return c + right * sgn * (hw + S10.PALM) + away * gap

    def gap_of(f):
        if f <= T_HESIT:
            return 0.15
        if f <= T_BACK:
            return 0.15 + 0.10 * _smooth((f - T_HESIT) / (T_BACK - T_HESIT))
        if f <= T_TOUCH:
            return 0.25 * (1 - _smooth((f - T_BACK) / (T_TOUCH - T_BACK)))
        return 0.0

    frames = list(range(T_HESIT, F1 + 1))
    miss = 0.0
    for side in ("R", "L"):
        miss = max(miss, fight.reach(a, side, frames, lambda f, s=side: side_pt(f, s, gap_of(f)),
                                     ease_in=T_HESIT - T_REACH0))
    sfx.at(T_TOUCH, "block/amethyst/place1", obj=egg, vol=0.35, pitch=0.9)
    sfx.at(T_TOUCH + 10, "synth/whoosh", obj=a.rig, vol=0.08, pitch=0.6)       # выдох
    sfx.at(T_LIFT + 4, "block/amethyst/step2", obj=egg, vol=0.3, pitch=0.8)

    # ------------------------------------------------ камеры
    # A: у самой травы, через кольцо на яйцо; за яйцом — он идёт к камере
    ca = ring + tdir * 2.3 + right * 0.7 + Vector((0, 0, 0.3))
    look.camera_move(cams["A"], [
        (F0, tuple(ca), tuple(ring + Vector((0, 0, 0.35)) - tdir * 1.5), 30),
        (CUT_B - 1, tuple(ca + right * -0.25), tuple(ring + Vector((0, 0, 0.45)) - tdir * 1.5),
         30),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10022)
    # B: сбоку (с его правой стороны), средний план: он, яйцо, кольцо
    # (он входит в кадр стоя — голова не должна резаться: камера выше и дальше,
    # пока он идёт; когда опустился на колени — ниже и ближе)
    mid = kneel_at.lerp(ring, 0.5)
    cb = mid + right * 4.6 + tdir * 0.3 + Vector((0, 0, 1.2))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cb + right * 0.4), tuple(mid + Vector((0, 0, 1.0)) - tdir * 0.6), 30),
        (t_kn + 16, tuple(cb), tuple(mid + Vector((0, 0, 0.8))), 32),
        (CUT_C - 1, tuple(cb - right * 0.9 + Vector((0, 0, -0.1))), tuple(mid + Vector((0, 0, 0.72))),
         36),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10023)
    # C: крупно, спереди-справа на уровне глаз: голова и верх яйца в кадре.
    # Не сверху — сверху его лицо закрывают чёлка (второй слой скина) и верх
    # яйца, и вся голова выходила тёмным квадратом (солнце у него за спиной)
    sc.frame_set(CUT_C + 30)
    head = a.rig.matrix_world @ a.rig.pose.bones["head"].head      # низ головы
    cc = head + tdir * 1.75 + right * 0.95 + Vector((0, 0, 0.15))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cc + tdir * 0.1), tuple(head + Vector((0, 0, 0.2))), 50),
        (F1, tuple(cc - tdir * 0.12 + Vector((0, 0, -0.01))), tuple(head + Vector((0, 0, 0.21))), 54),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10024)
    # мягкий тёплый свет на лицо спереди (только в C): против солнца лицо чёрное
    fill = look.point("FaceFill", tuple(head + tdir * 0.9 + right * 0.45 + Vector((0, 0, 0.3))),
                      color=(1.0, 0.86, 0.7), power=0.0, radius=0.35)
    for f, e in ((CUT_C - 1, 0.0), (CUT_C, 32.0), (F1, 32.0)):
        fill.data.energy = e
        fill.data.keyframe_insert("energy", frame=f)
    print(f"S10_020 дошёл {f_arr}, колено {t_kn + 14}, коснулся {T_TOUCH}, у груди {T_HOLD}; "
          f"промах кистей {miss:.3f} м; яйцо {h_e:.2f}×{w_e:.2f} м (бок на {K_GRAB}: {hw_grab:.2f}); "
          f"колено в ({kneel_at.x:.2f}, {kneel_at.y:.2f})")
    return dict(frames=(F0, F1))
