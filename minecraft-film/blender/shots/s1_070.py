"""s1_070 · Строй: 1DEX1 на цыпочках крадётся за спинами рыцарей и встаёт
с краю. Грей, не оборачиваясь, указывает на него копьём. Весь строй
поворачивает головы. Грей поднимает руку к солнцу над стеной: опоздал.
1DEX1 смущённо чешет затылок. 10 с (240 кадров), средний → крупный.

Строй: y = -14, x = -9.0 … +2.2 через 1,6 м, лицом на юг (к Грею и солнцу).
1DEX1 встаёт на восточный край (x = 3.8): оттуда он и прибежал из сарая.
"""

from mcfilm import anim, character, fidget, items, look, sets, sfx, world

F0, F1 = 1, 240


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    spot = (*sets.DEX_SPOT, Z)
    gx, gy = sets.GREY_SPOT

    # --- 1DEX1 крадётся за спинами строя (с северной стороны) ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    items.hold(dex, items.build("diamond_axe"), "R")
    a = anim.Anim(dex)
    a.place(1, (1.4, -11.4, Z), turn=anim.Anim.heading(3.1, -0.6))
    a.face(1, brows="up", mouth=0.0)
    f = a.walk(4, [(1.4, -11.4, Z), (4.5, -12.0, Z), spot], speed=1.3,
               hold_item=True, extra=anim.SNEAK)
    a.place(f + 4, turn=0)                            # встал в строй, лицом к Грею
    a.pose(f + 6, "hold", extra={"chest": (-4, 0, 0), "head": (-6, 0, 0)})   # вытянулся
    a.face(f + 6, brows=0, mouth=0.15)
    t_point = max(f + 20, 118)
    a.look(t_point + 6, -1)                           # косится вправо — на Грея и строй
    a.face(t_point + 4, brows="up", mouth=0.0, lids=0.0)          # заметили
    a.pose(t_point + 8, "hold", extra={"head": (0, -12, 0), "chest": (-2, 0, 0)})
    t_sun = t_point + 40
    a.look(t_sun + 4, 0)
    a.pose(t_sun + 4, "hold", extra={"head": (-28, -10, 0)})      # смотрит на солнце
    a.pose(t_sun + 28, "hold", extra={"head": (-24, -10, 0)})
    a.face(t_sun + 30, brows="sad", mouth=0.3)
    # чешет затылок левой: в правой топор
    a.pose(t_sun + 36, "scratch_head_L")
    a.pose(t_sun + 46, "scratch_head_L", extra={"arm_lo.L": (12, 0, 0), "head": (4, 0, -6)})
    a.pose(t_sun + 56, "scratch_head_L", extra={"arm_lo.L": (-8, 0, 0)})
    a.pose(t_sun + 66, "scratch_head_L", extra={"arm_lo.L": (10, 0, 0), "head": (6, 0, -8)})
    a.life(1, F1, seed=70, amount=0.5)

    # --- Грей ходит перед строем, указывает не глядя, рука к солнцу ---
    g = cast["grey"]
    g.place(1, (4.5, gy, Z), turn=-90)
    g.pose(1, sets.GREY_CARRY)
    gf = g.walk(20, [(4.5, gy, Z), (gx, gy, Z)], speed=0.9, hold_item=True)
    g.pose(gf + 2, sets.GREY_CARRY)
    g.place(gf + 4, turn=180)                         # стоит лицом к строю
    g.pose(t_point - 8, sets.GREY_CARRY)
    # указывает копьём вправо (на 1DEX1, восточный край), сам смотрит прямо
    point = dict(sets.GREY_CARRY, **{"arm_up.R": (-85, 0, -55), "arm_lo.R": (-5, 0, 0),
                                     "head": (0, 8, 0)})
    g.pose(t_point, point, easing="EASE_OUT")
    sfx.rustle(t_point - 4, g.rig, vol=1.4)
    sfx.rustle(t_sun, g.rig, vol=1.4)
    g.pose(t_point + 26, point)
    g.pose(t_point + 34, sets.GREY_CARRY)
    # рука со щитом вверх: «солнце уже высоко»
    sun = dict(sets.GREY_CARRY, **{"arm_up.L": (-160, 0, 20), "arm_lo.L": (-5, 0, 0),
                                   "head": (-10, 10, 0)})
    g.pose(t_sun - 4, sets.GREY_CARRY)
    g.pose(t_sun + 6, sun, easing="EASE_OUT")
    g.pose(t_sun + 34, sun)
    g.pose(t_sun + 44, sets.GREY_CARRY)
    g.life(1, F1, seed=71, amount=0.4, blinks=False)

    # --- строй оборачивается к восточному краю волной: ближние первыми ---
    # (лицом на юг восток — слева, поворот головы влево = +y)
    n = len(cast["knights"])
    for i, k in enumerate(cast["knights"]):
        d = n - 1 - i                                 # 0 — ближний к 1DEX1
        t = t_point + 3 + 3 * d
        k.pose(t, "hold")
        k.pose(t + 6, "hold", extra={"head": (0, 55 - 2 * d, 0), "chest": (0, 12, 0)})
        sfx.rustle(t + 2, k.rig)
        k.pose(t_sun + 40 + 2 * d, "hold", extra={"head": (0, 45, 0), "chest": (0, 8, 0)})

    c = cast["commander"]
    c.pose(F1, "hands_on_hips", extra={"head": (8, 25, 0)})
    c.life(1, F1, seed=72, amount=0.6)

    # оружие «живое»: в свободные моменты рыцари осматривают и крутят мечи
    fidget.crowd(cast["knights"], F0, F1, seed=70)
    fidget.weapon_idle(a, fidget.held(a), F0, F1, seed=71)
    for x in cast["knights"] + [a, g, c]:
        x.finish()

    # --- свет и камера: средний план спереди-сбоку строя → крупно 1DEX1 ---
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    cam = look.camera(lens=28, loc=(9.5, -21.0, Z + 2.0))
    cam.data.clip_end = 2200
    look.camera_move(cam, [
        (F0, (9.5, -21.0, Z + 2.0), (1.5, -14.8, Z + 1.1), 28),
        (t_point - 10, (9.2, -20.6, Z + 1.9), (1.0, -15.0, Z + 1.3), 28),
        (t_sun + 20, (6.6, -17.8, Z + 1.75), (3.8, -14.0, Z + 1.5), 40),
        (F1, (6.3, -17.4, Z + 1.72), (3.8, -14.0, Z + 1.55), 46),
    ], ease="EASE_IN_OUT", shake=0.03, seed=7)
    return dict(frames=(F0, F1))
