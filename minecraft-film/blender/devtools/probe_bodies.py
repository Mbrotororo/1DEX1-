"""Покадрово: расстояние между корнями (R) и головами (H) двух персонажей и
худшая пара пересекающихся частей тел (как check_bodies, но по каждому кадру).

Запуск (из папки blender):
    blender -b --factory-startup -P devtools/probe_bodies.py -- SHOT
Строки «F### R … H … риг часть ↔ риг часть глубина…»; без пересечений — только R и H."""
import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import check_bodies as CB  # noqa: E402
from mcfilm import hitbox, blocks, terrain  # noqa: E402

shot = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
blocks.BUILT.clear()
terrain.BUILT.clear()
mod = importlib.import_module(f"shots.{shot}")
info = mod.build() or {}
sc = bpy.context.scene
f0, f1 = info.get("frames", (sc.frame_start, sc.frame_end))
bl = hitbox.boxes(hitbox.bodies())
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    live = [(rig, me, parts) for rig, me, parts in bl if not rig.hide_render and not me.hide_render]
    boxes = []
    for rig, me, parts in live:
        cut = CB.severed(me, rig)
        for part, (lo, hi) in parts.items():
            if part not in cut:
                boxes.append((rig.name, part, CB.obb(rig, part, lo, hi)))
    rigs = sorted({b[0] for b in boxes})
    worst = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            ra, pa, A = boxes[i]
            rb, pb, B = boxes[j]
            if ra == rb:
                continue
            if np.linalg.norm(A[0] - B[0]) > np.linalg.norm(A[2]) + np.linalg.norm(B[2]):
                continue
            o = CB.overlap(A, B)
            if o > 0.005:
                worst.append((o, f"{ra[:4]}.{pa}~{rb[:4]}.{pb}"))
    worst.sort(reverse=True)
    rr = [r for r in bpy.data.objects if r.type == "ARMATURE" and r.name in rigs]
    rd = ""
    if len(rr) == 2:
        p = [r.matrix_world.translation for r in rr]
        hd = [r.matrix_world @ r.pose.bones["head"].matrix @ r.data.bones["head"].matrix_local.inverted()
              @ __import__("mathutils").Vector((0, 0, 1.65)) for r in rr]
        rd = f"R {(p[0] - p[1]).xy.length:.2f} H {(hd[0] - hd[1]).length:.2f}"
    print(f"F{f:3d} {rd} " + " ".join(f"{n} {o*100:.0f}" for o, n in worst[:3]))
