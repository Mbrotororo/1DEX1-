"""Проверка движений: 1DEX1 стоит (дышит, моргает), идёт, делает сальто,
кувырок и рубит топором. Рендер в маленький MP4 или отдельные кадры.

blender -b --factory-startup -P blender/tests/test_motion.py -- OUT_DIR [WxH] [step]
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import anim, blocks, character, look  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test_motion/"
res = tuple(int(v) for v in argv[1].split("x")) if len(argv) > 1 else (640, 360)
step = int(argv[2]) if len(argv) > 2 else 1

bpy.ops.wm.read_factory_settings(use_empty=True)
w = blocks.World()
w.fill((-10, -6, -1), (14, 8, -1), "grass_block")
w.fill((-10, 7, 0), (14, 8, 3),
       lambda x, y, z: "stone_bricks" if (x * 3 + z) % 7 else "mossy_stone_bricks")
for x in range(-8, 14, 4):
    w.set((x, 7, 4), "lantern")
w.build("Ground", frames=(1, 400))

dex = character.build("1DEX1", "skins/10_1dex1.png")
a = anim.Anim(dex)
a.place(1, (-6, 0, 0), turn=90)           # смотрит вдоль +X
a.pose(1, "hold")
a.pose(30, "hold")
a.face(1, mouth=0)
f = a.walk(30, [(-6, 0, 0), (-2, 0, 0)], speed=1.5, hold_item=True)
a.pose(f + 6, "hold")
f = a.flip(f + 8, height=1.5, dist=2.0)
f = a.roll(f + 4, dist=2.5)
a.pose(f + 4, "guard")
f = a.swing(f + 10, "chop", base="guard")
a.pose(f + 8, "guard")
f = a.swing(f + 10, "slash", base="guard")
a.pose(f + 10, "hold")
a.pose(f + 30, "shrug")
a.pose(f + 50, "shrug")
a.pose(f + 60, "hold")
end = f + 70
a.life(1, end, seed=4)
a.finish()
print("FRAMES", end)

sc = look.setup_render(res=res, samples=6)
sc.frame_start, sc.frame_end, sc.frame_step = 1, end, step
sc.render.fps = 24
look.world("golden", azim=120, elev=25, fog_density=0)
look.sun("golden", azim=120, elev=25, power=4.0)
look.compositor(grade="warm", vignette=0.25)
cam = look.camera(lens=32, loc=(0, -9.5, 2.4), target=(0, 0, 0.9), fstop=None)

sc.render.filepath = os.path.join(out, "f_")
sc.render.image_settings.file_format = "PNG"
t = time.time()
bpy.ops.render.render(animation=True)
print("RENDER", round(time.time() - t, 1), "s")
