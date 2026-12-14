"""s1_070 · Строй: 1DEX1 на цыпочках крадётся за спинами рыцарей и встаёт
с краю. Грей, не оборачиваясь, указывает на него копьём. Весь строй
поворачивает головы. Грей поднимает руку к солнцу над стеной: опоздал.
1DEX1 смущённо чешет затылок. 10 с (240 кадров), средний → крупный.

Строй: y = -14, x = -9.0 … +2.2 через 1,6 м, лицом на север (к Грею).
"""

from mcfilm import anim, character, items, look, sets, world

F0, F1 = 1, 240


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    end_x = sets.LINE_X[0] - 1.6                      # место с краю строя
    spot = (end_x, sets.LINE_Y, Z)

    # --- 1DEX1 крадётся за строем ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    items.hold(dex, items.build("diamond_axe"), "R")
    a = anim.Anim(dex)
    a.place(1, (-13.2, -16.9, Z), turn=40)
    a.face(1, brows="up", mouth=0.0)
    f = a.walk(4, [(-13.2, -16.9, Z), (-12.6, -16.0, Z), spot], speed=0.9,
               hold_item=True, extra=anim.SNEAK)
    a.place(f + 4, turn=180)                          # встал в строй, лицом к Грею
    a.pose(f + 6, "hold", extra={"chest": (-4, 0, 0), "head": (-6, 0, 0)})   # вытянулся
    a.face(f + 6, brows=0, mouth=0.15)
    t_point = max(f + 20, 118)
    a.look(t_point + 6, 1)
    a.face(t_point + 4, brows="up", mouth=0.0, lids=0.0)          # заметили
    a.pose(t_point + 8, "hold", extra={"head": (0, 0, 0), "chest": (-2, 0, 0)})
    t_sun = t_point + 40
    a.look(t_sun + 4, 0)
    a.pose(t_sun + 4, "hold", extra={"head": (-28, -10, 0)})      # смотрит на солнце
    a.pose(t_sun + 28, "hold", extra={"head": (-24, -10, 0)})
    a.face(t_sun + 30, brows="sad", mouth=0.3)
    a.pose(t_sun + 36, "scratch_head")                            # чешет затылок
    a.pose(t_sun + 46, "scratch_head", extra={"arm_lo.R": (12, 0, 0), "head": (4, 0, 6)})
    a.pose(t_sun + 56, "scratch_head", extra={"arm_lo.R": (-8, 0, 0)})
    a.pose(t_sun + 66, "scratch_head", extra={"arm_lo.R": (10, 0, 0), "head": (6, 0, 8)})
    a.life(1, F1, seed=70, amount=0.5)

    # --- Грей ходит перед строем, указывает не глядя, рука к солнцу ---
    g = cast["grey"]
    g.place(1, (2.0, -10.6, Z), turn=-90)
    g.pose(1, sets.GREY_CARRY)
    gf = g.walk(20, [(2.0, -10.6, Z), (-4.0, -10.6, Z)], speed=0.9, hold_item=True)
    g.pose(gf + 2, sets.GREY_CARRY)
    g.place(gf + 4, turn=0)                           # стоит лицом к строю
    g.pose(t_point - 8, sets.GREY_CARRY)
    # указывает копьём влево (на 1DEX1), сам смотрит прямо
    point = dict(sets.GREY_CARRY, **{"arm_up.R": (-85, 0, -55), "arm_lo.R": (-5, 0, 0),
                                     "head": (0, 8, 0)})
    g.pose(t_point, point, easing="EASE_OUT")
    g.pose(t_point + 26, point)
    g.pose(t_point + 34, sets.GREY_CARRY)
    # рука со щитом к солнцу (солнце на юго-западе, над стеной)
    sun = dict(sets.GREY_CARRY, **{"arm_up.L": (-150, 0, 25), "arm_lo.L": (-5, 0, 0),
                                   "head": (-10, 10, 0)})
    g.pose(t_sun - 4, sets.GREY_CARRY)
    g.pose(t_sun + 6, sun, easing="EASE_OUT")
    g.pose(t_sun + 34, sun)
    g.pose(t_sun + 44, sets.GREY_CARRY)
    g.life(1, F1, seed=71, amount=0.4, blinks=False)

    # --- строй оборачивается волной от ближнего к дальнему ---
    for i, k in enumerate(cast["knights"]):
        t = t_point + 3 + 3 * i
        k.pose(t, "hold")
        k.pose(t + 6, "hold", extra={"head": (0, -55 + 3 * i, 0), "chest": (0, -12, 0)})
        k.pose(t_sun + 40 + 2 * i, "hold", extra={"head": (0, -45, 0), "chest": (0, -8, 0)})

    c = cast["commander"]
    c.pose(F1, "hands_on_hips", extra={"head": (8, -25, 0)})
    c.life(1, F1, seed=72, amount=0.6)

    for x in cast["knights"] + [a, g, c]:
        x.finish()

    # --- свет и камера: средний план спереди строя → крупно 1DEX1 ---
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", elev=16, azim=130, fog_density=0)
    look.sun("golden", elev=16, azim=130, power=4.2)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    cam = look.camera(lens=30, loc=(-15.5, -6.5, Z + 1.9))
    cam.data.clip_end = 2200
    look.camera_move(cam, [
        (F0, (-15.5, -6.5, Z + 1.9), (-9.5, -14.5, Z + 1.0), 30),
        (t_point - 10, (-15.0, -7.0, Z + 1.9), (-8.0, -14.0, Z + 1.2), 30),
        (t_sun + 20, (-14.2, -9.8, Z + 1.75), (-10.6, -14.0, Z + 1.5), 42),
        (F1, (-14.0, -10.2, Z + 1.72), (-10.6, -14.0, Z + 1.55), 46),
    ], ease="EASE_IN_OUT", shake=0.03, seed=7)
    return dict(frames=(F0, F1))
