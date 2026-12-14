"""Тест персонажей: скины, сгибы, лицо, свечение глаз, броня.

blender -b --factory-startup -P blender/tests/test_characters.py -- OUT.png [close]
"""

import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import blocks, character, items, look, mobs, paths  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test_chars.png"
mode = argv[1] if len(argv) > 1 else "line"

bpy.ops.wm.read_factory_settings(use_empty=True)
w = blocks.World()
w.fill((-12, -8, -1), (12, 10, -1), "grass_block")
w.fill((-12, 6, 0), (12, 7, 4), lambda x, y, z: "stone_bricks" if (x + z) % 5 else "mossy_stone_bricks")
w.set((-9, 5, 0), "lantern")
w.build("Ground", frames=(1, 10))

R = math.radians


def pose(ch, **bones):
    for b, (x, y, z) in bones.items():
        ch.pose[b].rotation_euler = (R(x), R(y), R(z))


chars = []
dex = character.build("1DEX1", "skins/10_1dex1.png", location=(-3.0, 0, 0))
pose(dex, **{"head": (5, 25, 0), "arm_up.R": (-60, 0, -10), "arm_lo.R": (-70, 0, 0),
             "leg_up.L": (-50, 0, 0), "leg_lo.L": (80, 0, 0), "chest": (6, 0, 0)})
chars.append(dex)
items.hold(dex, items.build("diamond_axe"), "R")

hero = character.build("Herobrine", "skins/01_herobrine.png", location=(0.2, 0.5, 0))
pose(hero, **{"head": (-8, -15, 0), "arm_up.L": (-20, 0, 15), "arm_lo.L": (-35, 0, 0)})
chars.append(hero)

keeper = character.build("Keeper", "skins/15_hranitelnica.png", location=(3.0, 0, 0))
pose(keeper, **{"head": (0, 20, 6), "arm_up.R": (-30, 0, 0), "arm_lo.R": (-90, 0, 0)})
keeper.pose["lid.R"].scale = (1, 0.5, 1)
keeper.pose["lid.L"].scale = (1, 0.5, 1)
chars.append(keeper)

beliy = character.build("Beliy", "skins/11_beliy.png", location=(-6.0, 0.8, 0))
pose(beliy, **{"head": (0, -20, 0)})
chars.append(beliy)

knight = character.build("Knight", os.path.join(paths.DEFAULT_SKINS, "wide", "steve.png"),
                         armor={"helmet": "iron", "chest": "iron", "legs": "iron",
                                "boots": "iron"}, location=(6.0, 0.8, 0))
pose(knight, **{"arm_up.R": (-45, 0, 0), "arm_lo.R": (-45, 0, 0)})
chars.append(knight)
items.hold(knight, items.build("iron_sword"), "R")

for c in chars:
    c.rig.rotation_euler = (0, 0, 0)

hen = mobs.chicken("Hen", location=(1.6, -1.8, 0), facing=-35)
hen.pose["head"].rotation_euler = (R(-10), R(20), 0)
hen.pose["wing.L"].rotation_euler = (0, 0, R(40))
hen.pose["leg.R"].rotation_euler = (R(25), 0, 0)
hen2 = mobs.chicken("Hen2", variant="warm", location=(-1.2, -2.2, 0), facing=60)

sc = look.setup_render(res=(1280, 720), samples=16)
look.world("day", azim=150, elev=35, fog_density=0)
look.sun("day", azim=150, elev=35)
look.compositor(grade="neutral")
if mode == "close":
    look.camera(lens=60, loc=(-4.6, -5.0, 1.7), target=(-3.0, 0, 1.25))
elif mode == "face":
    look.camera(lens=85, loc=(-2.2, -3.4, 1.75), target=(-3.0, 0, 1.6))
else:
    look.camera(lens=32, loc=(0, -13.5, 2.4), target=(0, 0, 1.0))
sc.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER", round(time.time() - t, 1), "s")
