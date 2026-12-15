"""s1_080 · Грей бросает 1DEX1 деревянный меч. Меч летит, кувыркаясь,
отскакивает от ладони, подлетает — 1DEX1 ловит его со второго раза левой
рукой (в правой у него алмазный топор) и с сомнением смотрит на деревяшку.
5 с (120 кадров). Копьё Грей воткнул в землю рядом с собой.
"""

import math

import bpy
from mathutils import Matrix, Vector

from mcfilm import anim, character, fidget, items, look, sets, sfx, world

F0, F1 = 1, 120
T_REL, T_HIT, T_CATCH = 20, 38, 58          # бросок, удар о ладонь, поймал


def _key_matrix(ob, frame, mw):
    loc, rot, _ = mw.decompose()
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = rot
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


def _vis(ob, frames_on):
    """Видим только в кадрах [a, b)."""
    a, b = frames_on
    for f, hide in ((F0, a > F0), (a, False), (b, True)):
        ob.hide_render = hide
        ob.hide_viewport = hide
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    spot = (*sets.DEX_SPOT, Z)
    gx, gy = sets.GREY_SPOT

    # --- Грей: копьё воткнуто в землю, бросает правой ---
    g = cast["grey"]
    bpy.data.objects["Grey_spear"].hide_render = True
    stuck = items.build("netherite_spear_in_hand", px=0.05, obj_name="Grey_spear_stuck")
    # диагональ спрайта (остриё вправо-вверх) ставим вертикально: Z −45°, затем Y −90°
    stuck.rotation_mode = "ZYX"
    stuck.rotation_euler = (0.0, math.radians(-90), math.radians(-45))
    stuck.location = (gx - 0.8, gy + 0.5, Z + 0.5)     # слева от Грея, конец на 20 см в земле
    g.place(1, (gx, gy, Z), turn=180)
    g.pose(1, sets.GREY_CARRY)
    g.place(12, turn=anim.Anim.heading(spot[0] - gx, spot[1] - gy))
    wind = dict(sets.GREY_CARRY, **{"arm_up.R": (-150, 0, -10), "arm_lo.R": (-60, 0, 0),
                                    "chest": (-6, 15, 0)})
    throw = dict(sets.GREY_CARRY, **{"arm_up.R": (-70, 0, -5), "arm_lo.R": (-5, 0, 0),
                                     "chest": (10, -15, 0)})
    g.pose(10, sets.GREY_CARRY)
    g.pose(16, wind, easing="EASE_OUT")
    g.pose(T_REL, throw, easing="EASE_IN")
    sfx.at(T_REL - 1, "entity/player/attack/sweep", obj=g.rig, vol=0.35, pitch=1.2)
    sfx.at(T_REL + 4, "synth/whoosh", obj=g.rig, vol=0.3, pitch=1.3)
    g.pose(T_REL + 10, sets.GREY_CARRY)
    g.life(1, F1, seed=81, amount=0.4, blinks=False)

    # --- 1DEX1 ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    items.hold(dex, items.build("diamond_axe"), "R")
    held = items.hold(dex, items.build("wooden_sword", obj_name="WoodSword_held"), "L")
    a = anim.Anim(dex)
    a.place(1, spot, turn=0)
    a.place(4, turn=0)
    a.place(14, turn=anim.Anim.heading(gx - spot[0], gy - spot[1]))   # к Грею
    a.pose(1, "hold")
    a.face(1, brows=0)
    reach = {"arm_up.L": (-70, 0, 12), "arm_lo.L": (-20, 0, 0), "arm_up.R": (-18, 0, -3),
             "arm_lo.R": (-14, 0, 0), "chest": (8, 0, 0)}
    a.pose(T_HIT - 6, reach)
    a.face(T_HIT - 8, brows="up", mouth=0.3)
    a.pose(T_HIT, reach, extra={"arm_up.L": (-15, 0, 0)})
    # мимо — меч отскочил: тянется вверх, топчется
    a.pose(T_HIT + 6, reach, extra={"arm_up.L": (-60, 0, 0), "chest": (-10, 0, 0),
                                    "head": (-20, 0, 0)})
    a.place(T_HIT + 4, (spot[0] + 0.15, spot[1] + 0.2, Z))
    a.place(T_HIT + 14, (spot[0] - 0.2, spot[1] + 0.1, Z))
    # деревяшка бьёт по ладони, отскок, поймал; топчется
    sfx.at(T_HIT, "dig/wood", obj=a.rig, vol=0.45, pitch=1.35)
    sfx.at(T_CATCH, "dig/wood", obj=a.rig, vol=0.4, pitch=1.2)
    for fr in (T_HIT + 6, T_HIT + 12, T_HIT + 18):
        sfx.mark(a.rig, fr, "step", amp=0.5)
    a.pose(T_CATCH - 4, reach, extra={"arm_up.L": (-30, 0, 0), "head": (-12, 0, 0)})
    a.pose(T_CATCH, reach, extra={"arm_up.L": (10, 0, 0)})
    a.face(T_CATCH, brows="up", mouth=0.0)
    hold_both = {"arm_up.R": (-18, 0, -3), "arm_lo.R": (-14, 0, 0),
                 "arm_up.L": (-35, 0, 8), "arm_lo.L": (-50, 0, 0)}
    a.pose(T_CATCH + 10, hold_both)
    a.pose(T_CATCH + 18, hold_both, extra={"head": (14, 22, 0)})   # смотрит на деревяшку
    a.face(T_CATCH + 22, brows="one_up", mouth=0.05)
    a.pose(T_CATCH + 40, hold_both, extra={"head": (14, -18, 0)})  # теперь на топор
    a.pose(F1, hold_both, extra={"head": (4, 0, 0)})
    a.face(F1 - 6, brows="down")
    a.life(1, F1, seed=80, amount=0.4)

    for x in cast["knights"]:
        x.pose(T_REL, "hold", extra={"head": (0, 40, 0)})          # строй глядит влево, на восток
        x.pose(T_CATCH + 6, "hold", extra={"head": (0, 48, 0)})
    c = cast["commander"]
    c.life(1, F1, seed=82, amount=0.6)
    # оружие «живое»: в свободные моменты рыцари осматривают и крутят мечи
    fidget.crowd(cast["knights"], F0, F1, seed=80)
    # 1DEX1 до броска деревяшки: топор в руке меняет положение
    fidget.weapon_idle(a, fidget.held(a), F0, F1, seed=81)
    for x in cast["knights"] + [a, g, c]:
        x.finish()

    # --- полёт меча: из руки Грея → ладонь → подлетел → в левую руку ---
    _vis(held, (T_CATCH, F1 + 1))
    fly = items.build("wooden_sword", obj_name="WoodSword_fly")
    # рукоять в кулаке у того, кто бросает и кто ловит, — это не «сквозь руку»
    fly["grip_skip"] = ["SirGrey_RIG:arm_lo.R", "1DEX1_RIG:arm_lo.L"]
    _vis(fly, (T_REL, T_CATCH))
    rigG, rigD = g.rig, a.rig

    def hand(rig, side, f):
        sc.frame_set(f)
        pb = rig.pose.bones[f"hand.{side}"]
        return (rig.matrix_world @ pb.matrix).translation.copy()

    p0 = hand(rigG, "R", T_REL)
    p1 = hand(rigD, "L", T_HIT)
    sc.frame_set(T_CATCH)
    m_catch = held.matrix_world.copy()
    p2 = m_catch.translation.copy()
    up = Vector((0, 0, 1))

    def arc(pa, pb, f_a, f_b, peak, spin_axis, spins, base_rot):
        n = f_b - f_a
        for k in range(n + 1):
            t = k / n
            p = pa.lerp(pb, t) + up * (4 * peak * t * (1 - t))
            r = Matrix.Rotation(2 * math.pi * spins * t, 4, spin_axis) @ base_rot
            _key_matrix(fly, f_a + k, Matrix.Translation(p) @ r)

    d1 = (p1 - p0).normalized()
    axis1 = d1.cross(up).normalized()
    base = Matrix.Rotation(math.radians(-45), 4, axis1)
    arc(p0, p1, T_REL, T_HIT, 1.6, axis1, -1.5, base)
    # отскок: вверх и чуть в сторону, полтора оборота
    arc(p1, p2, T_HIT, T_CATCH - 1, 1.1, axis1, -1.5,
        Matrix.Rotation(math.radians(-45 - 540), 4, axis1))
    _key_matrix(fly, T_CATCH - 1, m_catch)
    sc.frame_set(F0)

    # --- свет и камера ---
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    # сбоку от линии броска, с юго-востока: видно обоих и полёт меча
    cam = look.camera(lens=26, loc=(6.0, -24.0, Z + 1.7))
    cam.data.clip_end = 2200
    look.camera_move(cam, [
        (F0, (6.0, -24.0, Z + 1.7), (-0.6, -16.4, Z + 1.4), 26),      # Грей в кадре
        (T_REL + 4, (6.0, -23.8, Z + 1.7), (0.0, -16.0, Z + 1.7), 26),
        (T_HIT, (5.8, -23.0, Z + 1.7), (2.6, -14.8, Z + 1.7), 30),     # ведём за мечом
        (F1, (6.2, -19.2, Z + 1.75), (3.8, -14.0, Z + 1.45), 42),
    ], ease="EASE_IN_OUT", shake=0.035, seed=8)
    return dict(frames=(F0, F1))
