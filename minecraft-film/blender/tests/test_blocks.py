"""Тест: кусок замка из оригинальных блоков в «золотом часе».

blender -b --factory-startup -P blender/tests/test_blocks.py -- OUT.png [preset]
"""

import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpy  # noqa: E402

from mcfilm import blocks, look  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test_blocks.png"
preset = argv[1] if len(argv) > 1 else "golden"

bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(3)
w = blocks.World()
# земля
w.fill((-30, -30, -1), (30, 30, -1), "dirt")
w.fill((-30, -30, 0), (30, 30, 0), "grass_block")
for _ in range(220):
    x, y = rng.randint(-30, 30), rng.randint(-30, 30)
    if abs(x) > 9 or abs(y) > 9:
        w.set((x, y, 1), rng.choice(["short_grass"] * 6 + ["poppy", "dandelion", "fern"]))
# стена с башней
stone = lambda x, y, z: rng.choice(["stone_bricks"] * 6 + ["cracked_stone_bricks", "mossy_stone_bricks", "cobblestone"])
w.fill((-8, 4, 1), (8, 5, 7), stone)
for x in range(-8, 9, 2):
    w.set((x, 4, 8), "stone_bricks")
    w.set((x, 5, 8), "stone_bricks")
w.box((-12, 2, 1), (-8, 7, 12), stone, hollow=True)
for x in range(-12, -7, 2):
    w.set((x, 2, 13), "stone_bricks")
w.clear((-1, 4, 1), (1, 5, 4))           # ворота
w.fill((-2, 3, 5), (2, 3, 5), "spruce_planks")
w.set((-2, 3, 3), "lantern")
w.set((2, 3, 3), "lantern")
w.set((-12, 1, 5), "torch")
# дерево
for z in range(1, 6):
    w.set((10, -4, z), "oak_log")
for x in range(8, 13):
    for y in range(-6, -1):
        for z in range(5, 8):
            if abs(x - 10) + abs(y + 4) + abs(z - 6) < 5 and w.get((x, y, z)) is None:
                w.set((x, y, z), "oak_leaves")
# бочки, сено
w.set((4, 2, 1), "barrel")
w.set((5, 2, 1), "hay_block")
w.set((5, 2, 2), "hay_block")
w.set((-4, 1, 1), "crafting_table", "s")
w.fill((-6, -6, 0), (6, -4, 0), "dirt_path")
for x in range(-3, 4):
    w.set((x, -8, 0), "water")

t = time.time()
w.build("Castle", frames=(1, 48))
print("BUILD", round(time.time() - t, 2), "s,", len(w.blocks), "blocks")

look.setup_render(res=(1280, 720), samples=16)
look.world(preset)
look.sun(preset)
look.compositor()
look.camera(lens=28, loc=(9, -22, 5.5), target=(-2, 3, 4), fstop=4.0, focus=24)
scene = bpy.context.scene
scene.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER", round(time.time() - t, 2), "s")
