"""Проверка (не в фильме): отрубленная рука, голова, скелет рассыпается,
залп стрел, стрела в теле, горящая крыша. Ступеньки — чтобы кости скакали.

Кадры: 30 — рука отлетела, 60 — голова, 90 — скелет, 70 — стрелы.
"""

from mcfilm import anim, arrows, blocks, gore, look, villains as V

F0, F1 = 1, 120


def build():
    w = blocks.World()
    for x in range(-8, 9):
        for y in range(-6, 8):
            w.set((x, y, -1), "stone_bricks" if (x + y) % 5 else "cobblestone")
    for i in range(4):                   # ступени
        for x in range(2, 6):
            for z in range(0, i + 1):
                w.set((x, 2 + i, z), "stone_bricks")
    for x in range(-7, -3):              # «крыша»
        for y in range(3, 7):
            w.set((x, y, 0), "spruce_planks")
    w.build("Ground", frames=(F0, F1))
    look.setup_render(res=(960, 540), samples=8, frame_range=(F0, F1))
    look.world("golden", elev=35, azim=200, fog_density=0)
    look.sun("golden", elev=35, azim=200, power=3.0)
    look.compositor(grade="warm", bloom=0.4, vignette=0.2)

    z1 = V.zombie("Z1", (-1.5, 0.0, 0.0), turn=0.0)
    V.shamble(z1, F0, [(-1.5, 0.0, 0.0), (-1.5, -1.0, 0.0)], speed=0.6)
    z1.finish()
    gore.sever(z1, "arm_lo.R", 24, push=(-1.2, -1.0, 2.0), spin=10, seed=1, twitch=4)

    z2 = V.zombie("Z2", (0.8, 0.0, 0.0), turn=0.0)
    V.shamble(z2, F0, [(0.8, 0.0, 0.0), (0.8, -2.2, 0.0)], speed=0.7)
    z2.finish()
    gore.sever(z2, "head", 50, push=(1.4, -0.6, 2.6), spin=9, seed=2)

    sk = V.skeleton("S1", (3.5, 2.6, 1.0), turn=0.0)
    sk.pose(F0, "idle")
    sk.finish()
    gore.shatter(sk, 80, push=(0.0, -1.5, 1.0), seed=3)

    src = [(-6 + i * 0.8, 10.0, 6.0) for i in range(10)]
    tg = [(-6 + i * 1.2, -4.0 + (i % 3), 0.0) for i in range(10)]
    arrows.volley("Vol", src, tg, 40, time=(0.9, 1.2), seed=4)
    a = arrows.shot("ArwZ", (-1.5, 9.0, 3.0), (-1.5, -0.6, 1.1), 42, time=0.6)
    arrows.hit_body(a, z1, "chest")
    arrows.shot("ArwF", (-8.0, 10.0, 5.0), (-5.5, 4.5, 1.0), 20, time=0.8, fire=True)
    arrows.fire_patch("Roof", [(-6, 4, 1), (-5, 4, 1), (-6, 5, 1), (-5, 5, 1)], 40)

    cam = look.camera("Cam", lens=28, loc=(1.0, -9.5, 3.4), target=(0.0, 1.0, 0.6))
    cam.users_scene[0].camera = cam
    _ = anim
    return dict(frames=(F0, F1))
