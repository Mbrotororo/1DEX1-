"""s3_040 · ЖНЕЦ (8 с = 192 кадра).

Жнец поднимает косу и с размаху вонзает её в землю. Земля вздрагивает, и
вокруг него из-под земли вырываются руки скелетов — пальцы шевелятся.
Все у костра поворачиваются. Стоп-кадр в фиолетовый.
"""

import math
import random

from mathutils import Vector

from mcfilm import look, particles, sfx, villains as V
from mcfilm.character import PX

from shots import s3_common as S3

F0, F1 = 1, 192
T_UP = 30
T_HIT = 58
T_FREEZE = 150


def build():
    S3.camp((F0, F1))
    S3.bench()
    cam = S3.camera("Cam", 28)
    dx, dy = S3.SPOTS["reaper"]
    rx, ry, rz = S3.at(dx, dy)
    cast = S3.crowd((F0, F1), ["agent", "creeper"], seed=40,
                    look_at=(T_HIT + 4, (rx, ry, rz + 1.0)))

    turn = S3.face_fire(dx, dy)
    re = V.build("reaper", loc=(rx, ry, rz), turn=turn, frame=F0)
    re.pose(F0, "hold", extra={"head": (6, 0, 0)})
    re.pose(T_UP - 12, "hold", extra={"head": (-4, 0, 0)})
    re.pose(T_UP + 12, "two_hand_up", extra={"head": (-20, 0, 0)}, easing="EASE_IN_OUT")
    re.pose(T_HIT - 4, "two_hand_up", extra={"head": (-12, 0, 0), "chest": (-8, 0, 0)})
    re.pose(T_HIT, "two_hand_down", easing="EASE_IN")
    re.pose(T_HIT + 26, "two_hand_down", extra={"head": (-16, 0, 0)})
    # выпрямляется, раскинув руки над поднявшимися мертвецами — и застыл
    re.pose(T_FREEZE - 14, "arms_wide", extra={"head": (-18, 0, 0), "chest": (-6, 0, 0)},
            easing="EASE_IN_OUT")
    S3.hold_still(re, T_FREEZE, 14)
    re.life(F0, T_FREEZE - 2, seed=41, amount=0.3, blinks=False, gaze=False)
    re.finish()

    fwd = Vector((math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0))
    hit = Vector((rx, ry, rz)) + fwd * 1.3
    particles.burst("ReapHit", tuple(hit), T_HIT, kind="chip", count=26, speed=(1.5, 4.0),
                    life=(14, 26), size=(0.14, 0.08), camera=cam, seed=40)
    particles.burst("ReapDust", tuple(hit + Vector((0, 0, 0.1))), T_HIT, kind="dark_smoke",
                    count=10, speed=(0.4, 1.0), life=(30, 50), size=(0.5, 1.1), camera=cam,
                    seed=41, gravity=0.3)
    sfx.at(T_HIT, "synth/thud", obj=re.rig, vol=1.0, pitch=0.6)
    sfx.at(T_HIT, "dig/gravel1", obj=re.rig, vol=0.8, pitch=0.7)

    # руки скелетов: сами скелеты под землёй (голова спрятана), руки вверх
    rnd = random.Random(44)
    arm_top = 34 * PX                       # кисть поднятой руки над ногами
    back = Vector((-fwd.x, -fwd.y, 0))
    side = Vector((-fwd.y, fwd.x, 0))
    for k, (a, r) in enumerate(((-70, 2.0), (-30, 2.4), (0, 1.9), (35, 2.5), (75, 2.1),
                                (110, 2.8))):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = Vector((rx, ry, rz)) + (back * ca + side * sa) * r
        g = S3.ground_z(p.x, p.y)
        t0 = T_HIT + 6 + k * 4 + rnd.randint(0, 3)
        sk = V.skeleton(f"Hand{k}", (p.x, p.y, g - arm_top - 0.3), turn=rnd.uniform(0, 360),
                        bow=False, frame=F0)
        sk.bone_scale("head", F0, (0.001, 0.001, 0.001))
        up = {"arm_up.R": (-176, 0, 14), "arm_lo.R": (-8, 0, 0),
              "arm_up.L": (-174, 0, -12), "arm_lo.L": (-10, 0, 0)}
        sk.pose(F0, up)
        sk.place(t0 - 1, (p.x, p.y, g - arm_top - 0.3))
        sk.place(t0 + 5, (p.x, p.y, g - arm_top + 0.52), interp="LINEAR")
        sk.place(t0 + 9, (p.x, p.y, g - arm_top + 0.45))
        # пальцы скребут воздух: руки ходят туда-сюда
        for j, fr in enumerate(range(t0 + 9, F1, 7)):
            s = 1 if (j + k) % 2 else -1
            sk.pose(fr, {"arm_up.R": (-170 + 8 * s, 0, 14 + 10 * s), "arm_lo.R": (-18 - 10 * s, 0, 0),
                         "arm_up.L": (-168 - 8 * s, 0, -12 - 10 * s),
                         "arm_lo.L": (-20 + 10 * s, 0, 0)}, easing="EASE_IN_OUT")
        sk.finish(ground=False)
        particles.burst(f"Grave{k}", (p.x, p.y, g + 0.1), t0 + 2, kind="chip", count=12,
                        speed=(1.0, 2.6), life=(10, 20), size=(0.12, 0.07), camera=cam,
                        seed=50 + k)
        sfx.at(t0 + 2, "mob/skeleton/step", pos=(p.x, p.y, g), vol=0.5, pitch=0.8)
    sfx.at(T_HIT + 20, "mob/skeleton/say", pos=(rx, ry, rz), vol=0.5, pitch=0.7)

    # камера: низко, Жнец на фоне леса, огонь сбоку; удар — чуть шире
    c0 = Vector((rx, ry, rz)) + fwd * 4.2 + side * 1.6
    S3.camera_move(cam, [
        (F0, tuple(c0 + Vector((0, 0, 0.9))), (rx, ry, rz + 1.5), 30),
        (T_HIT - 6, tuple(c0 + Vector((0, 0, 0.6)) - fwd * 0.6), (rx, ry, rz + 1.7), 28),
        (T_HIT + 30, tuple(c0 + Vector((0, 0, 1.0)) + fwd * 0.8), (rx, ry, rz + 0.9), 22),
        (F1, tuple(c0 + Vector((0, 0, 1.2)) + fwd * 1.2), (rx, ry, rz + 1.0), 22),
    ], ease="EASE_IN_OUT", shake=0.012, seed=40)
    look.camera_move  # noqa
    S3.freeze_tint(T_FREEZE, V.COLOR["reaper"])
    _ = cast
    return dict(frames=(F0, F1))
