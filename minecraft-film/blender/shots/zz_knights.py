"""Проверка: 15 скачанных скинов (рыцари, Командор, оруженосец, король) в ряд
при дневном свете; лица крупно с открытыми и закрытыми глазами (не в фильме).

Кадры 1–3 — группы по 5 лиц (глаза открыты), 11–13 — те же (глаза закрыты),
кадр 20 — общий план всех.
"""

from mcfilm import anim, blocks, look, sets

NAMES = [f"knight_{i:02d}" for i in range(1, 13)] + ["commander", "squire", "king"]
F0, F1 = 1, 24


def build():
    w = blocks.World()
    for x in range(-18, 19):
        for y in range(-6, 6):
            w.set((x, y, -1), "grass_block" if (x + y) % 4 else "dirt_path")
    w.build("Ground", frames=(F0, F1))
    xs = []
    for i, nm in enumerate(NAMES):
        x = -14.0 + i * 2.0
        ch = sets.knight(f"T_{nm}", nm, weapon="iron_sword" if i < 12 else None)
        a = anim.Anim(ch)
        a.place(F0, (x, 0.0, 0.0), turn=0)
        a.pose(F0, "hold" if i < 12 else "idle")
        a.lids(F0, 0.0, "CONSTANT")
        a.lids(10, 0.0, "CONSTANT")
        a.lids(11, 1.0, "CONSTANT")
        a.finish()
        xs.append(x)
    look.setup_render(res=(1280, 720), samples=8, frame_range=(F0, F1))
    look.world("golden", elev=35, azim=170, fog_density=0)
    look.sun("golden", elev=35, azim=170, power=3.5)
    look.compositor(grade="warm", bloom=0.4, vignette=0.2)
    wide = look.camera("Wide", lens=18, loc=(0.0, -15.0, 2.2), target=(0.0, 0.0, 1.2))
    sc = wide.users_scene[0]
    groups = [xs[0:5], xs[5:10], xs[10:15]]
    cams = []
    for k, g in enumerate(groups):
        cx = sum(g) / len(g)
        cams.append(look.camera(f"Faces{k}", lens=50, loc=(cx, -9.5, 1.65),
                                target=(cx, 0.0, 1.55)))
    for base in (1, 11):
        for k, c in enumerate(cams):
            m = sc.timeline_markers.new(f"F{base + k}", frame=base + k)
            m.camera = c
    m = sc.timeline_markers.new("W", frame=20)
    m.camera = wide
    sc.camera = cams[0]
    return dict(frames=(F0, F1))
