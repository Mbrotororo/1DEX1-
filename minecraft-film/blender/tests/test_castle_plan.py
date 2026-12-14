"""План замка сверху (ортографическая камера) — для расстановки шотов.

blender -b --factory-startup -P blender/tests/test_castle_plan.py -- OUT.png
"""

import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import blocks, castle, look  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/castle_plan.png"
bpy.ops.wm.read_factory_settings(use_empty=True)
Z = 92
w = blocks.World()
w.fill((-60, -56, Z - 1), (60, 52, Z - 1), "grass_block")
castle.build_castle(w, Z, random.Random(7))
# сетка-метки каждые 10 блоков (красная шерсть по краю)
for x in range(-60, 61, 10):
    w.set((x, -56, Z), "red_wool")
for y in range(-50, 51, 10):
    w.set((-60, y, Z), "red_wool")
w.build("Castle", frames=(1, 10), sway=False)
sc = look.setup_render(res=(1200, 1080), samples=4, motion_blur=False)
look.world("day", elev=60, azim=150, fog_density=0)
look.sun("day", elev=60, azim=150)
cam = look.camera(loc=(0, -2, Z + 140), target=(0, -2, Z))
cam.data.type = "ORTHO"
cam.data.ortho_scale = 124
cam.data.clip_end = 400
sc.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER", round(time.time() - t, 1), "s")
