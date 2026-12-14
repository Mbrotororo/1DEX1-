"""s1_060 · Тренировочный двор: рыцари фехтуют парами. Сэр Грей (закрытый
шлем, копьё и щит) ходит между парами. Командор в незеритовой броне и плаще
стоит на трибуне, руки на поясе. Камера проезжает вдоль двора. 8 с (192 кадра).

Двор: x -20..20, y -24..4 (гравий); трибуна x -11..-7, y 6..8, верх z = Z+2.
"""

from mcfilm import look, sets, world

F0, F1 = 1, 192


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    cast = sets.training_yard(Z, mode="spar", frames=(F0, F1))

    # Сэр Грей обходит пары
    g = cast["grey"]
    g.place(1, (-1.0, -9.0, Z), turn=-120)
    g.pose(1, sets.GREY_CARRY)
    f = g.walk(10, [(-1.0, -9.0, Z), (-4.0, -11.5, Z), (-8.0, -15.5, Z)], speed=1.0,
               hold_item=True)
    g.pose(f + 2, sets.GREY_CARRY)
    g.place(f + 4, turn=-90)
    g.pose(f + 10, sets.GREY_CARRY, extra={"head": (6, -20, 0)})   # смотрит на пару
    g.pose(f + 40, sets.GREY_CARRY, extra={"head": (4, 15, 0)})
    g.life(1, F1, seed=61, amount=0.5, blinks=False)

    c = cast["commander"]
    c.pose(F1, "hands_on_hips", extra={"head": (6, -15, 0)})
    c.life(1, F1, seed=62, amount=0.6)

    for a in cast["knights"] + [g, c]:
        a.finish()

    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", elev=16, azim=130, fog_density=0)
    look.sun("golden", elev=16, azim=130, power=4.2)
    look.compositor(grade="warm", bloom=0.5, vignette=0.3)
    cam = look.camera(lens=26, loc=(-16.0, -29.5, Z + 3.6))
    cam.data.clip_end = 2200
    look.camera_move(cam, [
        (F0, (-16.0, -29.5, Z + 3.6), (-8.0, -14.0, Z + 1.0), 26),
        (F1, (4.0, -30.0, Z + 3.2), (0.0, -12.0, Z + 1.6), 28),
    ], ease="EASE_IN_OUT", shake=0.04, seed=6)
    return dict(frames=(F0, F1))
