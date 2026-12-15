"""s5_070 · Ледяной трезубец (8 с = 192 кадра).

A (1–58): Командор снизу: трое зомби обходят строй слева. Он щурится,
отводит трезубец назад — бросок!
B (59–124): сбоку: трезубец летит, пробивает трёх зомби одного за другим
(тёмная кровь, зомби валятся) и втыкается в стену башни. Звенит, светится —
и летит обратно.
C (125–192): Командор ловит трезубец, крутит его и бьёт древком о камень:
иней по брусчатке. Рыцари за его спиной вскидывают мечи.
"""

import math
import random

from mathutils import Quaternion, Vector

from mcfilm import blood, items, particles, sfx

from shots import s5_common as S5

F0, F1 = 1, 192
T_THROW = 50
T_CUT_B, T_CUT_C = 59, 125
SPEED = 26.0                     # м/с — бросок
CMD = (1.5, -22.0)
TURN = -41.0                     # лицом к зомби (юго-запад)
STICK = (-7.4, -32.04)           # куда воткнётся (северная грань башни ворот)
T_RETURN = 100                   # начинает возвращаться
T_CATCH = 117


def _quat_along(d):
    """Кончик спрайта (диагональ x+y картинки) — вдоль d."""
    q = Vector(d).normalized().to_track_quat("X", "Z")
    return q @ Quaternion((0, 0, 1), -math.pi / 4)


def build():
    env = S5.siege(F0, F1, moon_el=22.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(570)

    cmd = S5.commander(loc=(CMD[0], CMD[1], Z), turn=TURN)
    held = cmd.weapon
    # летящий трезубец — копия
    fly = items.build(S5.os.path.join(S5.paths.FILM, "props", "ice_trident.png"), px=0.068,
                      grip=(5.0, 11.0), obj_name="IceTrident_fly")
    windup = {"arm_up.R": (-168, 0, -30), "arm_lo.R": (-30, 0, 0), "chest": (-10, -34, 0),
              "head": (-4, 26, 0), "arm_up.L": (-70, 0, 30), "arm_lo.L": (-10, 0, 0),
              "leg_up.R": (16, 0, 0), "leg_up.L": (-14, 0, 0)}
    throw = {"arm_up.R": (-70, 0, 6), "arm_lo.R": (-4, 0, 0), "chest": (18, 24, 0),
             "head": (6, -6, 0), "arm_up.L": (-20, 0, 20), "leg_up.R": (-20, 0, 0),
             "leg_up.L": (16, 0, 0)}
    cmd.pose(F0 + 1, "hold", extra={"head": (-4, 0, 0)})
    cmd.face(20, lids=0.35, brows="angry")
    cmd.pose(T_THROW - 14, "hold", extra=windup, easing="EASE_OUT")
    cmd.pose(T_THROW - 2, "hold", extra=windup)
    cmd.pose(T_THROW + 2, "hold", extra=throw, easing="EASE_OUT")
    cmd.pose(T_THROW + 16, "hold", extra={"arm_up.R": (-60, 0, 10), "chest": (8, 6, 0)},
             easing="EASE_IN_OUT")
    sfx.at(T_THROW, "item/trident/throw1", obj=cmd.rig, vol=1.0)
    # ловит: рука вперёд
    catch = {"arm_up.R": (-96, 0, 8), "arm_lo.R": (-20, 0, 0), "head": (-2, 0, 0)}
    cmd.pose(T_CATCH - 8, "hold", extra=catch, easing="EASE_OUT")
    cmd.pose(T_CATCH + 2, "hold", extra=dict(catch, **{"arm_up.R": (-80, 0, 8)}),
             easing="EASE_OUT")
    # крутит и бьёт древком о камень
    spin = {"arm_up.R": (-60, 0, -10), "arm_lo.R": (-60, 0, 0)}
    cmd.pose(T_CATCH + 12, "hold", extra=spin, easing="EASE_IN_OUT")
    from mcfilm import fidget
    if hasattr(fidget, "twirl"):
        fidget.twirl(held, T_CATCH + 12, T_CATCH + 30)
    slam = {"arm_up.R": (-30, 0, 4), "arm_lo.R": (-10, 0, 0), "chest": (10, 0, 0)}
    T_SLAM = T_CATCH + 40
    cmd.pose(T_SLAM - 6, "hold", extra={"arm_up.R": (-70, 0, 4), "arm_lo.R": (-40, 0, 0)},
             easing="EASE_IN_OUT")
    cmd.pose(T_SLAM, "hold", extra=slam, easing="EASE_IN")
    cmd.pose(F1, "hold", extra=dict(slam, head=(-6, 0, 0)), easing="EASE_IN_OUT")
    cmd.face(T_SLAM, brows="angry", lids=0.15)
    sfx.at(T_SLAM, "item/trident/ground_impact2", obj=cmd.rig, vol=0.9)
    cmd.life(F0, F1, seed=571, amount=0.25, blinks=True)
    cmd.finish()

    # ---------- полёт ----------
    sc = S5.bpy.context.scene
    sc.frame_set(T_THROW + 1)
    p0 = held.matrix_world.translation.copy()
    end = Vector((STICK[0], STICK[1], Z + 1.21))
    dvec = (end - p0)
    dist = dvec.length
    dirn = dvec.normalized()
    n_fly = max(4, round(dist / SPEED * 24))
    t_stick = T_THROW + 1 + n_fly
    S5.key_visible(held, T_THROW + 1, False)
    S5.key_visible(fly, F0, False)
    S5.key_visible(fly, T_THROW + 1, True)
    fly.rotation_mode = "QUATERNION"
    qf = _quat_along(dirn)
    tip = 0.55                                    # кончик впереди точки хвата
    for k in range(n_fly + 1):
        t = k / n_fly
        fly.location = p0 + dvec * t - dirn * tip * t
        fly.rotation_quaternion = qf
        fly.keyframe_insert("location", frame=T_THROW + 1 + k)
        fly.keyframe_insert("rotation_quaternion", frame=T_THROW + 1 + k)
    sfx.at(t_stick, "item/trident/ground_impact1",
           pos=tuple(end), vol=0.9)
    particles.burst("StickChips", tuple(end), t_stick, kind="chip", count=8,
                    speed=(0.8, 2.0), life=(8, 16), size=(0.06, 0.03))
    # звенит, светится и летит назад
    for f in range(t_stick + 2, T_RETURN, 3):
        fly.rotation_quaternion = qf @ Quaternion((1, 0, 0), math.radians(rnd.uniform(-4, 4)))
        fly.keyframe_insert("rotation_quaternion", frame=f)
    sfx.at(T_RETURN - 8, "item/trident/return1", obj=fly, vol=0.9)
    particles.burst("ReturnGlow", tuple(end - dirn * 0.4), T_RETURN - 6, kind="light",
                    count=10, speed=(0.2, 0.8), life=(10, 18), size=(0.12, 0.04))
    # обратный путь к руке (ловит на T_CATCH)
    sc.frame_set(T_CATCH)
    hand = held.matrix_world.translation.copy()
    back = hand - (end - dirn * tip)
    qb = _quat_along(back)
    for k in range(0, T_CATCH - T_RETURN + 1):
        t = k / (T_CATCH - T_RETURN)
        s = t * t * (3 - 2 * t)
        fly.location = (end - dirn * tip) + back * s + Vector((0, 0, 0.6 * 4 * s * (1 - s)))
        fly.rotation_quaternion = qf.slerp(qb, min(1.0, t * 3))
        fly.keyframe_insert("location", frame=T_RETURN + k)
        fly.keyframe_insert("rotation_quaternion", frame=T_RETURN + k)
    S5.key_visible(fly, T_CATCH, False)
    S5.key_visible(held, T_CATCH, True)
    sfx.at(T_CATCH, "item/trident/return2", obj=cmd.rig, vol=0.7)
    # иней по камню от удара древком
    sc.frame_set(T_SLAM)
    foot = cmd.rig.matrix_world.translation
    for k in range(3):
        particles.burst(f"Frost{k}", (foot.x + rnd.uniform(-0.6, 0.6),
                                      foot.y + rnd.uniform(-0.6, 0.6), Z + 0.05),
                        T_SLAM + k * 2, kind="spark", count=10, speed=(0.6, 2.2),
                        life=(10, 22), size=(0.09, 0.03), gravity=0.5, seed=572 + k)
    # след инея в полёте
    for k in range(0, n_fly, 2):
        p = p0 + dvec * (k / n_fly)
        particles.burst(f"Trail{k}", tuple(p), T_THROW + 1 + k, kind="spark", count=3,
                        speed=(0.1, 0.4), life=(6, 12), size=(0.06, 0.02), gravity=0.0,
                        seed=580 + k)

    # ---------- трое зомби на линии полёта ----------
    zs = []
    for i, d in enumerate((7.5, 9.0, 10.5)):
        p = p0 + dirn * d
        zx, zy = p.x + rnd.uniform(-0.1, 0.1), p.y
        start = (zx + 2.2, zy - 1.6)                 # идут вдоль строя
        a = S5.V.zombie(f"ZT{i}", (start[0], start[1], Z), 0.0, frame=F0, eyes_glow=4.0)
        S5.V.shamble(a, F0 + i * 4, [(start[0], start[1], Z), (zx, zy, Z)], speed=0.55)
        t_hit = T_THROW + 1 + round(d / dist * n_fly)
        blood.hurt(a, t_hit, dur=10, strength=0.55)
        wp = blood.wound_point(a, "chest", (0.0, 0.1, 0.0))(t_hit)
        blood.spurt(f"ZTb{i}", wp, t_hit, direction=tuple(dirn * 0.8 + Vector((0, 0, 0.4))),
                    count=12, palette=blood.DARK, seed=574 + i, floor=Z)
        sfx.at(t_hit, f"item/trident/pierce{1 + i % 3}", obj=a.rig, vol=0.8)
        S5.mob_die(a, t_hit + 2, side=rnd.choice((-1, 1)))
        a.finish()
        zs.append(a)

    # ---------- рыцари за спиной ----------
    for i, (x, y) in enumerate(((4.0, -19.6), (5.4, -21.0), (3.2, -18.4))):
        k = S5.knight(f"Back{i}", ("knight_04", "knight_06", "knight_08")[i], shield=True,
                      loc=(x, y, Z), turn=TURN + rnd.uniform(-10, 10))
        k.pose(F0, "guard")
        k.pose(T_SLAM + 2 + i * 2, "guard")
        k.pose(T_SLAM + 8 + i * 2, "cheer", easing="EASE_OUT")
        k.pose(F1, "cheer", extra={"arm_up.R": (-170, 0, -6)})
        k.life(F0, F1, seed=576 + i, amount=0.25, blinks=False)
        k.finish()

    # ================= камеры =================
    hx, hy = CMD
    side = Vector((dirn.y, -dirn.x, 0)).normalized()
    camA = S5.camera("CamA", 26)
    S5.look.camera_move(camA, [
        (F0, (hx + 2.4, hy + 1.6, Z + 0.45), (hx - 1.0, hy - 1.5, Z + 1.9), 26),
        (T_CUT_B - 1, (hx + 2.0, hy + 1.3, Z + 0.5), (hx - 0.6, hy - 1.0, Z + 1.95), 30),
    ], shake=0.01, seed=570)
    mid = p0 + dirn * 8.5
    camB = S5.camera("CamB", 30)
    S5.look.camera_move(camB, [
        (T_CUT_B, tuple(mid + side * 6.0 + Vector((0, 0, 0.2))), tuple(mid - dirn * 3.0), 30),
        (t_stick + 4, tuple(mid + side * 5.6 + Vector((0, 0, 0.25))), tuple(mid + dirn * 1.5),
         30),
        (T_CUT_C - 1, tuple(mid + side * 5.4 + Vector((0, 0, 0.3))), tuple(mid - dirn * 2.5),
         28),
    ], shake=0.012, seed=571)
    camC = S5.camera("CamC", 30)
    S5.look.camera_move(camC, [
        (T_CUT_C, (hx - 2.6, hy - 2.2, Z + 1.0), (hx, hy, Z + 1.5), 30),
        (F1, (hx - 2.8, hy - 2.4, Z + 0.7), (hx, hy, Z + 1.3), 28),
    ], shake=0.01, seed=572)
    S5.jolt(camC, T_SLAM, amp=0.04, dur=8, seed=3)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    return dict(frames=(F0, F1))
