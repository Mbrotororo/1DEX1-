"""s1_120 · Хитрая полуулыбка (5 с = 120 кадров), крупный план.

1DEX1 смотрит на деревянный меч, потом в сторону сарая с поленницей.
Одна бровь ползёт вверх, уголок рта тоже. Он незаметно делает мечом
рубящее движение, как топором, и оглядывается: никто не видел?
"""

from mcfilm import anim, character, fidget, items, look, sets, world
from shots.s1_110 import DEX_AT

F0, F1 = 1, 120


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    for k in cast["knights"]:
        k.place(1, turn=180)                          # строй всё ещё лицом к трибуне
    g = cast["grey"]
    g.place(1, (1.2, -16.0, Z), turn=200)
    g.pose(1, sets.GREY_DUEL)

    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    items.hold(dex, items.build("wooden_sword", obj_name="WoodSword_held"), "R")
    a = anim.Anim(dex)
    right = {"arm_up.R": (-36, 0, -4), "arm_lo.R": (-66, 0, 0),
             "arm_up.L": (0, 0, 4), "arm_lo.L": (-6, 0, 0)}
    a.place(1, (*DEX_AT, Z), turn=-40)                # лицом к солнцу (юго-запад)
    a.pose(1, right, extra={"head": (18, 16, 0)})                 # смотрит на меч
    a.face(1, brows=0, mouth=0.0)
    a.pose(16, right, extra={"head": (20, 18, 0)})
    # на сарай (восток — слева от него)
    a.pose(30, right, extra={"head": (-2, 34, 0)}, easing="EASE_IN_OUT")
    a.look(30, 1)
    a.face(40, brows="one_up")
    a.face(48, mouth=0.12)                                        # уголок рта
    a.pose(54, right, extra={"head": (-2, 30, 0)})
    a.look(56, 0)
    # тайком — рубящее движение, как колуном
    end = a.swing(58, "chop", base=right, speed=1.2)
    a.pose(end + 4, right, extra={"head": (2, 10, 0)})
    # оглядывается: никто не видел?
    a.look(end + 8, -1)
    a.pose(end + 10, right, extra={"head": (0, -24, 0)})
    a.look(end + 22, 1)
    a.pose(end + 24, right, extra={"head": (0, 22, 0)})
    a.look(end + 34, 0)
    a.pose(end + 36, right, extra={"head": (4, 0, 0)})
    a.face(end + 36, brows="one_up", mouth=0.15)
    a.blink(end + 44)
    a.life(1, F1, seed=120, amount=0.35, blinks=False)
    c = cast["commander"]
    c.place(1, (-6.6, -6.0, Z), turn=180)
    # оружие «живое»: в свободные моменты рыцари осматривают и крутят мечи
    fidget.crowd(cast["knights"], F0, F1, seed=120)
    for x in cast["knights"] + [a, g, c]:
        x.finish()

    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.38)
    head = (DEX_AT[0], DEX_AT[1], Z + 1.55)
    cam = look.camera("Cam", lens=38, loc=(-6.1, -19.4, Z + 1.6), fstop=2.8)
    cam.data.clip_end = 2200
    tgt = look.camera_move(cam, [
        (F0, (-6.1, -19.4, Z + 1.6), (head[0], head[1], head[2] - 0.15), 38),
        (F1, (-6.0, -19.25, Z + 1.6), head, 46),                    # медленный наезд
    ], ease="EASE_IN_OUT", shake=0.015, seed=19)
    cam.data.dof.focus_object = tgt
    return dict(frames=(F0, F1))
