"""Лист поз: 1DEX1 во всех позах из anim.POSES (один кадр).

blender -b --factory-startup -P blender/tests/test_poses.py -- OUT.png
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import anim, blocks, character, items, look  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test_poses.png"
side = "--side" in argv
argv = [a for a in argv if a != "--side"]
names = argv[1].split(",") if len(argv) > 1 else list(anim.POSES)

bpy.ops.wm.read_factory_settings(use_empty=True)
w = blocks.World()
w.fill((-3, -4, -1), (len(names) * 4 + 2, 3, -1), "grass_block")
w.build("Ground", frames=(1, 10), sway=False)

for i, nm in enumerate(names):
    ch = character.build(f"P_{nm}", "skins/10_1dex1.png", location=(i * 4.0, 0, 0),
                         facing=0.0 if side else 0.35)
    items.hold(ch, items.build("diamond_axe", obj_name=f"axe_{nm}"), "R")
    a = anim.Anim(ch)
    a.pose(1, nm)
    a.finish()

bpy.context.scene.frame_set(1)
sc = look.setup_render(res=(320, 400), samples=6, motion_blur=False)
look.world("day", azim=150, elev=40, fog_density=0)
look.sun("day", azim=150, elev=40)
look.compositor(grade="neutral", vignette=0.0)
cam = look.camera(lens=50, loc=(0, -6, 1.6), target=(0, 0, 0.9))
tiles = []
os.makedirs(out + "_tiles", exist_ok=True)
t = time.time()
for i, nm in enumerate(names):
    for ob in bpy.data.objects:          # в кадре только этот персонаж
        if ob.name.startswith(("P_", "axe_", "Item_")):
            ob.hide_render = not (ob.name.startswith(f"P_{nm}") or ob.name == f"axe_{nm}")
    cam.location = (i * 4.0 - 5.5, 0.0, 1.1) if side else (i * 4.0 - 3.2, -4.6, 1.5)
    look.look_at(cam, (i * 4.0, 0, 0.85))
    sc.render.filepath = os.path.join(out + "_tiles", f"{i:02d}_{nm}.png")
    bpy.ops.render.render(write_still=True)
    tiles.append((nm, sc.render.filepath))
print("RENDER", round(time.time() - t, 1), "s")
with open(out + "_tiles/list.txt", "w") as f:
    f.write("\n".join(f"{n}\t{p}" for n, p in tiles))
