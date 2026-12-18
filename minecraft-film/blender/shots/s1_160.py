"""s1_160 · Погоня за пирогом (7,9 с = 190 кадров). Музыка «Mistake the Getaway».

1DEX1 с надкусанным пирогом бежит от кухни. Шеф бросается к окну раздачи и
ныряет в него следом, но застревает животом на подоконнике: ноги болтаются в
кухне, окорок машет снаружи.

1DEX1 запрыгивает на телегу и уходит с неё сальто вперёд, разгоняется через
двор и проезжает на спине под брюхом лошади. Лошадь удивлённо поднимает
голову. Дальше — s1_170 (через тренировочный двор на стену).

Телега: castle.cart(22, 2) — кузов x 22..26, y 2..4 (верх Z+1,5), колёса
(22|25, 1|4), сено (23, 2), бочка (24, 3) — перемахивает по x = 25,5, где
на кузове ничего нет. Лошадь стоит боком (морда на запад) в (19,5; -8,75):
под брюхом 0,69 м, между ногами — x 19,0..19,9.

Камеры: A — общий у кухни (бежит, Шеф ныряет), B — профиль с востока
(телега, сальто), C — низко с юга (под лошадью), D — Шеф застрял.
"""

import math
import os

import bpy

from mcfilm import anim, character, items, look, mobs, particles, paths, sets, sfx, world
from mcfilm.character import PX

F0, F1 = 1, 190
T_B, T_C, T_D = 40, 60, 138           # монтаж

DEX0 = (30.6, 6.45)                    # бежит от окна (конец s1_150)
CART_X = 25.5
HOP_Y = 5.9                            # откуда прыгает на кузов (колесо — y 4..5)
HORSE = (19.5, -8.75)
SLIDE_X = 19.44
CHEF0 = (30.6, 13.3)                   # у стола (конец s1_150)
CHEF_WIN = (34.5, 10.25)               # разбег к окну
CHEF_STUCK = (34.5, 9.62)              # ступни, когда лёг животом на подоконник

# нырок: руки вперёд; застрял: голова вверх, руки машут
DIVE = {"arm_up.R": (-170, 0, 10), "arm_lo.R": (-10, 0, 0),
        "arm_up.L": (-170, 0, -10), "arm_lo.L": (-10, 0, 0), "head": (-40, 0, 0)}
SLIDE = {"chest": (-22, 0, 0), "head": (30, 0, 0),
         "leg_up.R": (-82, 0, 0), "leg_lo.R": (8, 0, 0),
         "leg_up.L": (-70, 0, 0), "leg_lo.L": (34, 0, 0),
         "arm_up.R": (-40, 0, -10), "arm_lo.R": (-70, 0, 0),
         "arm_up.L": (-10, 0, 40), "arm_lo.L": (-10, 0, 0)}
HOLD_PIE = {"arm_up.R": (-50, 0, 10), "arm_lo.R": (-70, 0, 0)}


def _with_pie(name):
    """Поза name, но правая рука держит пирог: углы HOLD_PIE вместо её углов
    (extra= прибавил бы их к рукам позы — рука ушла бы за голову)."""
    return dict(anim.POSES[name], **HOLD_PIE)


def _near(cur, want):
    return cur + ((want - cur + 180.0) % 360.0 - 180.0)


def _arc(a, f0, n, p0, p1, height, *, spin=0.0, turn=None):
    """Полёт по параболе за n кадров (place по кадрам), spin — сальто (градусы)."""
    for k in range(n + 1):
        t = k / n
        z = p0[2] + (p1[2] - p0[2]) * t + 4 * height * t * (1 - t)
        a.place(f0 + k, (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z),
                turn, interp="LINEAR")
    if spin:
        path = 'pose.bones["cog"].rotation_euler'
        a.key(path, 0, f0, 0.0, "BEZIER", "cog", "EASE_IN_OUT")
        a.key(path, 0, f0 + n, math.radians(spin), "CONSTANT", "cog")   # без отката назад
        a.key(path, 0, f0 + n + 1, 0.0, "CONSTANT", "cog")
    a._loc = tuple(p1)


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    camA = look.camera("CamA", lens=24, loc=(29.4, -2.6, Z + 1.6))
    camB = look.camera("CamB", lens=28, loc=(30.6, 2.7, Z + 1.15))
    camC = look.camera("CamC", lens=24, loc=(19.0, -14.4, Z + 0.42))
    camD = look.camera("CamD", lens=30, loc=(34.9, 4.7, Z + 1.45))

    sets.kitchen_props(Z)

    # ================= 1DEX1 =================
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    bitten = os.path.join(paths.FILM, "props", "pumpkin_pie_bitten.png")
    items.hold(dex, items.build(bitten, px=0.032, grip=(8, 14), obj_name="Pie_dex_bitten"),
               "R", tilt=0)
    a = anim.Anim(dex)
    west = anim.Anim.heading(-1, 0)
    a.place(F0, (*DEX0, Z), turn=west)
    # бег к телеге (уже на скорости: короткий разгон)
    f = a.walk(F0, [(*DEX0, Z), (26.5, 6.3, Z), (CART_X, HOP_Y, Z)], speed=6.4, ease=0.12,
               turn_rate=900, override=HOLD_PIE)
    south = _near(a._turn, 0.0)
    a.place(f, turn=south)
    T_HOP = f
    # прыжок на кузов (верх Z+1,5)
    a.pose(T_HOP, _with_pie("crouch"))
    # толчок за 0,9 м от колеса (25, 4): ближе — рука с пирогом и колени в колесе;
    # дуга круче, чтобы колени прошли над его верхом (Z+1)
    _arc(a, T_HOP + 2, 8, (CART_X, HOP_Y, Z), (CART_X, 3.45, Z + 1.5), 0.7, turn=south)
    a.pose(T_HOP + 6, _with_pie("tuck"))
    # на телегу, сальто, приземление (_arc — свой полёт, отметки ставим сами)
    sfx.mark(a.rig, T_HOP + 2, "jump", amp=0.7)
    sfx.mark(a.rig, T_HOP + 10, "land", amp=0.6)
    sfx.mark(a.rig, T_HOP + 11, "jump", amp=0.8)
    sfx.at(T_HOP + 16, "synth/whoosh", obj=a.rig, vol=0.35)
    a.pose(T_HOP + 10, _with_pie("crouch"))
    # с кузова — сальто вперёд, приземление за колесом
    T_FLIP = T_HOP + 11
    _arc(a, T_FLIP, 17, (CART_X, 3.45, Z + 1.5), (CART_X, -0.1, Z), 1.0, spin=360, turn=south)
    a.pose(T_FLIP + 2, _with_pie("tuck"))
    a.pose(T_FLIP + 14, _with_pie("tuck"))
    T_LAND = T_FLIP + 17
    a.pose(T_LAND, _with_pie("crouch"))
    sfx.mark(a.rig, T_LAND, "land", amp=1.0)
    a.face(T_FLIP, brows="up", mouth=0.35)
    a.face(T_LAND + 2, brows="angry", mouth=0.1)
    particles.burst("LandDust", (CART_X, -0.1, Z + 0.05), T_LAND, kind="poof", count=8,
                    speed=(0.6, 1.4), life=(10, 18), size=(0.2, 0.3), gravity=0.4,
                    camera=camB, seed=161, radius=0.3)
    # разгон к лошади и проезд на спине под брюхом
    f = a.walk(T_LAND + 3, [(CART_X, -0.1, Z), (22.7, -2.0, Z), (20.3, -5.4, Z),
                            (SLIDE_X, -6.9, Z)],
               speed=6.6, ease=0.12, turn_rate=720, override=HOLD_PIE)
    T_SLIDE = f
    a.place(T_SLIDE, turn=_near(a._turn, 0.0))
    n_sl = 26
    y0, y1 = -6.9, -10.5
    for k in range(n_sl + 1):
        t = k / n_sl
        y = y0 + (y1 - y0) * (1 - (1 - t) ** 2)          # тормозит о землю
        a.place(T_SLIDE + k, (SLIDE_X, y, Z + 0.16 * min(1.0, k / 3)), interp="LINEAR")
    a.tilt(T_SLIDE, x=0)
    a.tilt(T_SLIDE + 3, x=-62)
    for k in range(3, n_sl - 4, 4):                     # едет на спине по земле
        sfx.mark(a.rig, T_SLIDE + k, "roll", amp=1.0 - k / n_sl)
    a.tilt(T_SLIDE + n_sl - 4, x=-58)
    a.pose(T_SLIDE, _with_pie("crouch"))
    a.pose(T_SLIDE + 3, SLIDE)
    a.pose(T_SLIDE + n_sl - 4, SLIDE, extra={"head": (10, 0, 0)})   # голова 40°
    a.face(T_SLIDE + 6, brows="up", mouth=0.2)
    a.look(T_SLIDE + 8, 0)
    # встаёт и убегает на юго-запад, к лестнице на южную стену
    T_UP = T_SLIDE + n_sl
    a.tilt(T_UP + 5, x=0)
    a.place(T_UP + 5, (SLIDE_X, y1, Z))
    a.pose(T_UP + 3, _with_pie("crouch"))
    a.pose(T_UP + 7, "idle", extra=HOLD_PIE)
    a.face(T_UP + 6, brows="one_up", mouth=0.12)
    a.walk(T_UP + 8, [(SLIDE_X, y1, Z), (17.4, -14.2, Z), (15.0, -20.0, Z)], speed=6.4,
           ease=0.3, turn_rate=720, override=HOLD_PIE)
    a.life(1, F1, seed=160, amount=0.3, blinks=True)
    a.finish()
    for fr in (T_SLIDE + 4, T_SLIDE + 12):
        particles.burst(f"SlideDust{fr}", (SLIDE_X, -7.3 - 0.35 * (fr - T_SLIDE), Z + 0.05),
                        fr, kind="poof", count=6, speed=(0.4, 1.0), life=(12, 20),
                        size=(0.18, 0.28), gravity=0.3, camera=camC, seed=fr, radius=0.25)

    # ================= лошадь =================
    horse = mobs.horse("Horse", "chestnut", location=(*HORSE, Z), facing=-90)
    h = anim.Anim(horse)
    graze = (70, 0, 0)                                  # морда к траве
    h.bone_rot("neck", F0, graze)
    h.bone_rot("neck", T_SLIDE - 6, graze)
    h.bone_rot("neck", T_SLIDE + 4, (-14, 0, 12))       # вскинула голову
    sfx.at(T_SLIDE + 4, "mob/horse/angry", obj=horse.rig, vol=0.7)
    sfx.at(T_UP + 24, "mob/horse/breathe", obj=horse.rig, vol=0.5)
    h.bone_rot("neck", T_SLIDE + 14, (-18, 0, -10))     # смотрит вслед
    h.bone_rot("neck", T_UP + 30, (-10, 0, -16))
    h.bone_rot("neck", F1, (30, 0, -6))
    for k, fr in enumerate(range(F0, F1, 9)):
        h.bone_rot("tail", fr, (-6, 0, 10 if k % 2 else -10))
    h.bone_rot("tail", T_SLIDE + 6, (-40, 0, 0))        # хвост дёрнулся
    h.bone_rot("leg.FL", T_SLIDE + 4, (0, 0, 0))
    h.bone_rot("leg.FL", T_SLIDE + 8, (-24, 0, 0))      # переступила
    h.bone_rot("leg.FL", T_SLIDE + 13, (0, 0, 0))
    h.finish()

    # ================= куры шарахаются =================
    for i, (nm, var, p, fc, run) in enumerate((
            ("HenA", "warm", (28.4, 4.0), 40, [(28.4, 4.0, Z), (29.6, 1.6, Z), (31.0, 0.2, Z)]),
            ("HenB", "temperate", (22.0, -3.6), 200, [(22.0, -3.6, Z), (23.8, -5.4, Z)]),
            ("HenC", "cold", (21.2, -5.0), 120, [(21.2, -5.0, Z), (22.4, -7.6, Z)]))):
        hen = mobs.chicken(nm, var, location=(*p, Z), facing=fc)
        start = 8 if i == 0 else T_LAND + 8 + 5 * i
        mobs.walk(hen, start, run, speed=3.2, flap=True)

    # ================= Шеф =================
    chef = character.build("Chef", "skins/04_shef.png")
    items.hold(chef, items.build("cooked_porkchop", obj_name="Ham"), "R", tilt=60)
    c = anim.Anim(chef)
    gb = chef.rig.pose.bones["glasses"]
    gb.location = (0, -1.125 * PX, -0.15 * PX)
    gb.keyframe_insert("location", frame=F0)
    c.place(F0, (*CHEF0, Z), turn=anim.Anim.heading(34.5 - 30.6, 8.0 - 13.3))
    c.face(F0, brows="angry", mouth=0.8)
    f = c.walk(F0, [(*CHEF0, Z), (*CHEF_WIN, Z)], speed=6.0, ease=0.15, turn_rate=720,
               override={"arm_up.R": (-150, 0, 16), "arm_lo.R": (-40, 0, 0)})
    c.place(f, turn=0)
    T_DIVE = f + 1
    c.pose(T_DIVE, "crouch", extra={"arm_up.R": (-60, 0, -10), "arm_up.L": (-60, 0, 10)})  # прибавка
    n_dv = 9
    for k in range(n_dv + 1):
        t = k / n_dv
        # садится животом сразу в ту высоту и наклон, в которых застрял (Z+1,16,
        # 84°): при 1,12 и 90° голова и руки на кадр уходили в подоконник
        z = Z + 1.16 * t + 0.5 * 4 * t * (1 - t)
        y = CHEF_WIN[1] + (CHEF_STUCK[1] - CHEF_WIN[1]) * t
        c.place(T_DIVE + 2 + k, (CHEF_WIN[0], y, z), interp="LINEAR")
        c.tilt(T_DIVE + 2 + k, x=84 * t * t, interp="LINEAR")
    T_STUCK = T_DIVE + 2 + n_dv
    c.pose(T_DIVE + 4, DIVE)
    c.face(T_DIVE + 3, brows="angry", mouth=1.0)
    sfx.mark(c.rig, T_DIVE, "jump", amp=0.8)
    sfx.at(T_STUCK + 1, "synth/thud", obj=c.rig, vol=0.7, pitch=0.85)    # живот о подоконник
    sfx.at(T_STUCK + 1, "dig/wood", obj=c.rig, vol=0.6, pitch=0.8)
    # застрял: животом на подоконнике, ноги болтаются в кухне, окорок машет
    c.tilt(T_STUCK + 2, x=84)
    c.place(T_STUCK + 2, (CHEF_STUCK[0], CHEF_STUCK[1], Z + 1.16))
    c.face(T_STUCK + 2, brows="up", mouth=0.5)
    k = 0
    fr = T_STUCK + 4
    while fr <= F1:
        up = k % 2 == 0
        c.pose(fr, {"head": (-62, 0, 8 if up else -8),
                    "arm_up.R": (-200 if up else -150, 0, 20), "arm_lo.R": (-40, 0, 0),
                    "arm_up.L": (-150 if up else -185, 0, -20), "arm_lo.L": (-30, 0, 0),
                    "leg_up.R": (30 if up else -28, 0, 0), "leg_lo.R": (40, 0, 0),
                    "leg_up.L": (-28 if up else 30, 0, 0), "leg_lo.L": (40, 0, 0)})
        c.tilt(fr, x=84 + (3 if up else -2))
        fr += 4
        k += 1
    for i, fr in enumerate(range(T_STUCK + 6, F1, 7)):
        c.face(fr, mouth=0.95 if i % 2 == 0 else 0.4, brows="angry")
    c.life(1, F1, seed=162, amount=0.3, blinks=False)
    c.finish()

    # ================= свет =================
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    look.point("Hearth", (26.2, 10.5, Z + 0.9), color=(1.0, 0.55, 0.25), power=240,
               radius=0.5)
    look.area("K_fill", (31.6, 17.0, Z + 4.3), (32.4, 11.5, Z + 1.0), size=3.0, power=320,
              color=(1.0, 0.85, 0.65))

    # ================= камеры =================
    for cam in (camA, camB, camC, camD):
        cam.data.clip_end = 2200
    # A: общий с юга на кухню: бежит справа налево, Шеф ныряет в окно
    look.camera_move(camA, [
        (F0, (29.4, -2.6, Z + 1.6), (29.6, 6.8, Z + 1.5), 24),
        (T_B, (29.0, -2.4, Z + 1.55), (27.8, 5.6, Z + 1.4), 24),
    ], ease="EASE_IN_OUT", shake=0.03, seed=61)
    # B: профиль с востока: кузов, сальто, приземление
    look.camera_move(camB, [
        (T_B, (30.6, 2.7, Z + 1.15), (CART_X, 3.0, Z + 1.7), 28),
        (T_C, (30.4, 2.4, Z + 1.1), (CART_X, 0.8, Z + 1.0), 26),
    ], ease="EASE_IN_OUT", shake=0.03, seed=62)
    # C: низко с юга: проезжает под лошадью прямо на камеру
    look.camera_move(camC, [
        (T_C, (19.0, -14.4, Z + 0.42), (21.0, -4.0, Z + 0.7), 24),
        (T_SLIDE, (19.1, -14.3, Z + 0.4), (SLIDE_X, -8.6, Z + 0.55), 24),
        (T_D, (18.9, -14.4, Z + 0.45), (16.8, -15.6, Z + 1.0), 22),
    ], ease="EASE_IN_OUT", shake=0.03, seed=63)
    # D: Шеф застрял в окне
    look.camera_move(camD, [
        (T_D, (34.9, 4.7, Z + 1.45), (34.5, 7.7, Z + 1.45), 30),
        (F1, (34.8, 5.1, Z + 1.42), (34.5, 7.7, Z + 1.5), 36),
    ], ease="EASE_IN_OUT", shake=0.025, seed=64)
    for fr, cam in ((F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s1_160: hop={T_HOP} flip={T_FLIP} land={T_LAND} slide={T_SLIDE} up={T_UP} "
          f"dive={T_DIVE} stuck={T_STUCK}")
    return dict(frames=(F0, F1))
