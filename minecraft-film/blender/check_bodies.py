"""Проверка «тело сквозь тело»: в рукопашной части разных персонажей не должны
входить друг в друга (кулак в лицо — касание, а не голова в голове).

Запуск (из папки blender):
    blender -b --factory-startup -P check_bodies.py -- s9_186 [s9_190 ...] [--tol 0.02]

Части тела — коробки по костям (как хитбоксы, mcfilm.hitbox). На каждом кадре
каждая пара частей двух разных ригов проверяется теоремой о разделяющей оси
(15 осей двух повёрнутых коробок): если коробки пересекаются, глубина — самое
малое перекрытие по осям. Отрубленные части (маска gore.sever) не считаются.
Печатает пары глубже допуска: «BODY shot: риг часть ↔ риг часть до N см
(кадр f) кадры …» и итог «BODY shot: OK».
"""

import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcfilm import hitbox  # noqa: E402

obb = hitbox.obb
overlap = hitbox.obb_overlap
severed = hitbox.severed


def check(shot, tol=0.02):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from mcfilm import blocks, terrain
    blocks.BUILT.clear()
    terrain.BUILT.clear()
    mod = importlib.import_module(f"shots.{shot}")
    info = mod.build() or {}
    sc = bpy.context.scene
    f0, f1 = info.get("frames", (sc.frame_start, sc.frame_end))
    bl = hitbox.boxes(hitbox.bodies())
    worst = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        live = [(rig, me, parts) for rig, me, parts in bl
                if not rig.hide_render and not me.hide_render]
        boxes = []
        for rig, me, parts in live:
            cut = severed(me, rig)
            for part, (lo, hi) in parts.items():
                if part not in cut:
                    boxes.append((rig.name, part, obb(rig, part, lo, hi)))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                ra, pa, A = boxes[i]
                rb, pb, B = boxes[j]
                if ra == rb:
                    continue
                if np.linalg.norm(A[0] - B[0]) > np.linalg.norm(A[2]) + np.linalg.norm(B[2]):
                    continue
                o = overlap(A, B)
                if o > tol:
                    key = (ra, pa, rb, pb)
                    w = worst.setdefault(key, [0.0, f, []])
                    if o > w[0]:
                        w[0], w[1] = o, f
                    w[2].append(f)
    if not worst:
        print(f"BODY {shot}: OK")
    for (ra, pa, rb, pb), (o, f, fr) in sorted(worst.items(), key=lambda t: -t[1][0]):
        print(f"BODY {shot}: {ra} {pa} ↔ {rb} {pb} до {o * 100:.1f} см (кадр {f}) "
              f"кадры {fr[0]}-{fr[-1]} ({len(fr)})")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    tol = 0.02
    if "--tol" in argv:
        i = argv.index("--tol")
        tol = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    for s in argv:
        check(s, tol)
