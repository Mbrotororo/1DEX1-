"""Собрать и отрендерить шот.

blender -b --factory-startup -P blender/render_shot.py -- ШОТ [preview|draft|final]
        [--blend] [--frames 1-48] [--still 30]

Кадры: renders/<ШОТ>/<качество>/0001.png …
--blend  сохранить blend/<ШОТ>.blend (открыть в Blender и поправить руками)
--still  отрендерить один кадр в renders/<ШОТ>/<качество>_still_<кадр>.png
"""

import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

from mcfilm import paths, shot  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit(__doc__)
name = argv[0]
q = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else "preview"
save_blend = "--blend" in argv
frames = None
still = None
if "--frames" in argv:
    a, b = argv[argv.index("--frames") + 1].split("-")
    frames = (int(a), int(b))
if "--still" in argv:
    still = int(argv[argv.index("--still") + 1])

bpy.ops.wm.read_factory_settings(use_empty=True)
t = time.time()
mod = importlib.import_module(f"shots.{name}")
info = mod.build() or {}
sc = bpy.context.scene
f0, f1 = frames or info.get("frames", (sc.frame_start, sc.frame_end))
sc.frame_start, sc.frame_end = f0, f1
shot.apply_quality(q)
print(f"BUILD {name}: {round(time.time() - t, 1)} s, кадры {f0}-{f1}")

out_dir = os.path.join(paths.RENDERS, name, q)
os.makedirs(out_dir, exist_ok=True)
if save_blend:
    bd = os.path.join(paths.FILM, "blend")
    os.makedirs(bd, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bd, f"{name}.blend"), compress=True)

t = time.time()
if still is not None:
    sc.frame_set(still)
    sc.render.filepath = os.path.join(paths.RENDERS, name, f"{q}_still_{still:04d}.png")
    bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(out_dir, "")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
print(f"RENDER {name}: {round(time.time() - t, 1)} s")
