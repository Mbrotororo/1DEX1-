"""Общий план: замок на горе, горы в тумане.

blender -b --factory-startup -P blender/tests/test_castle.py -- OUT.png [cam]
cam: wide (по умолчанию) | gate | yard
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import look, world  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test_castle.png"
cam = argv[1] if len(argv) > 1 else "wide"
res = (1280, 720) if len(argv) < 3 else tuple(int(v) for v in argv[2].split("x"))

bpy.ops.wm.read_factory_settings(use_empty=True)
t = time.time()
info = world.build(seed=7)
print("BUILD", round(time.time() - t, 1), "s")
Z = info["castle_z"]

sc = look.setup_render(res=res, samples=16)
sc.eevee.volumetric_end = 900
sc.eevee.volumetric_tile_size = "8"
look.world("golden", elev=12, azim=80, fog_density=0)
look.sun("golden", elev=12, azim=80, power=4.5)
look.compositor(grade="warm")

if cam == "wide":
    # «с дрона»: над морем тумана, горы торчат из него
    look.camera(lens=32, loc=(-150, -235, 168), target=(0, 6, Z + 8), fstop=None)
elif cam == "gate":
    # с крана над дорогой: мост, ворота, знамёна
    look.camera(lens=26, loc=(-16, -84, Z - 2), target=(0, -38, Z + 8), fstop=None)
else:
    look.camera(lens=20, loc=(-30, -28, Z + 9), target=(10, 10, Z + 6), fstop=None)
sc.camera.data.clip_end = 2000
sc.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER", round(time.time() - t, 1), "s")
