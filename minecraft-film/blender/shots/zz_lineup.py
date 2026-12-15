"""Проверка: все злодеи в ряд + зомби, скелет, костёр душ (не в фильме)."""

import bpy

from mcfilm import blocks, look, villains as V

F0, F1 = 1, 240


def build():
    w = blocks.World()
    for x in range(-14, 15):
        for y in range(-4, 8):
            w.set((x, y, -1), "podzol" if (x + y) % 3 else "coarse_dirt")
    w.set((-12, 2, 0), "brown_mushroom")
    w.set((-11, 3, 0), "red_mushroom")
    w.set((12, 3, 0), "large_fern_bottom")
    w.set((12, 3, 1), "large_fern_top")
    w.set((11, 4, 0), "dead_bush")
    w.build("Ground", frames=(F0, F1))
    keys = ["herobrine", "double", "agent", "creeper", "reaper", "infected", "shadow",
            "ghost", "crimson", "mask", "smile", "grey"]
    out = []
    for i, k in enumerate(keys):
        a = V.build(k, loc=(-11.0 + i * 2.0, 0.0, 0.0), turn=0)
        a.pose(F0, "hold" if a.weapon is not None and k != "shadow" else "idle")
        if k == "ghost":
            V.ghost(a.ch)
            V.hover(a, F0, F1)
        V.alive(a, F0 + 10, F1, seed=i * 7 + 1)
        a.finish()
        out.append(a)
    z = V.zombie("Zombie1", (-12.5, 3.0, 0.0), turn=20)
    z.pose(F0, V.ZOMBIE_ARMS)
    z.finish()
    s = V.skeleton("Skel1", (13.0, 1.5, 0.0), turn=-20)
    s.pose(F0, "idle")
    s.finish()
    fire = V.campfire("Camp", (-1.0, 3.0, 0.0))
    V.flicker(fire["light"], F0, F1)
    look.setup_render(res=(1280, 720), samples=8, frame_range=(F0, F1))
    look.world("golden", elev=30, azim=150, fog_density=0)
    look.sun("golden", elev=30, azim=150, power=3.5)
    look.compositor(grade="warm", bloom=0.5, vignette=0.3)
    import os
    cx = float(os.environ.get("LINEUP_X", "0"))
    cam = look.camera("Cam", lens=float(os.environ.get("LINEUP_LENS", "24")),
                      loc=(cx, -9.0, 1.6), target=(cx, 0.0, 1.0))
    sc = cam.users_scene[0]
    sc.camera = cam
    close = os.environ.get("LINEUP_CLOSE")
    if close:
        # крупные планы: кадр k — камера на k-го злодея (x через запятую)
        xs = [float(v) for v in close.split(",")]
        cams = [look.camera(f"Close{k}", lens=40, loc=(x - 1.4, -4.2, 1.5),
                            target=(x, 0.0, 1.1)) for k, x in enumerate(xs)]
        # кадр B+k — камера на k-го (B — 1, 40, 80, ...): все в разные моменты
        for B in range(1, F1 - len(xs), 40):
            for k, c in enumerate(cams):
                m = sc.timeline_markers.new(f"C{B}_{k}", frame=B + k)
                m.camera = c
        sc.camera = cams[0]
    return dict(frames=(F0, F1))
