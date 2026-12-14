"""Проверка ткани и частиц: знамя на стене колышется, из трубы идёт дым,
рядом вспышка фиолетовых искр. Рендер нескольких кадров.

blender -b --factory-startup -P blender/tests/test_fx.py -- OUT_DIR [кадры через запятую]
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import blocks, cloth, look, particles  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test_fx/"
frames = [int(v) for v in argv[1].split(",")] if len(argv) > 1 else [1, 20, 40, 60]

bpy.ops.wm.read_factory_settings(use_empty=True)
w = blocks.World()
w.fill((-8, -4, -1), (8, 6, -1), "grass_block")
w.fill((-8, 2, 0), (8, 3, 7), "stone_bricks")
w.fill((4, -1, 0), (5, 0, 4), "bricks")
w.build("Ground", frames=(1, 120))

cam = look.camera(lens=30, loc=(0, -13, 3.5), target=(0, 0, 3.0))
cloth.banner("B1", (-3.0, 1.9, 7.0), (0, -1), scale=2.0, seed=1)
cloth.banner("B2", (0.5, 1.9, 7.0), (0, -1), design=cloth.DARK, scale=2.0, seed=2)
particles.smoke("Chimney", (5.0, -0.5, 5.1), frames=(1, 120), camera=cam, seed=3)
particles.burst("Egg", (-1.0, -1.0, 1.0), frame=30, kind="portal", count=24, camera=cam,
                gravity=0.5, seed=4)

sc = look.setup_render(res=(640, 360), samples=8)
sc.frame_start, sc.frame_end = 1, 120
look.world("golden", azim=150, elev=20, fog_density=0)
look.sun("golden", azim=150, elev=20, power=4.0)
look.compositor(grade="warm", vignette=0.25)
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f"fx_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f)
