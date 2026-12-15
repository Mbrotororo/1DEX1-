"""Собрать и отрендерить шот.

blender -b --factory-startup -P blender/render_shot.py -- ШОТ [preview|draft|final]
        [--blend] [--frames 1-48] [--still 30] [--still 10,60,120] [--fps 60]

Кадры: renders/<ШОТ>/<качество>/0001.png …
--blend  сохранить blend/<ШОТ>.blend (открыть в Blender и поправить руками)
--still  отрендерить отдельные кадры (через запятую) в renders/<ШОТ>/<качество>_still_<кадр>.png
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
    still = [int(v) for v in argv[argv.index("--still") + 1].split(",")]

bpy.ops.wm.read_factory_settings(use_empty=True)
t = time.time()
mod = importlib.import_module(f"shots.{name}")
info = mod.build() or {}
sc = bpy.context.scene
# оружие в руках не проходит сквозь тела (свои и чужие): автоматический хват
from mcfilm import grip  # noqa: E402
grip.settle(info.get("frames", (sc.frame_start, sc.frame_end)))
f0, f1 = frames or info.get("frames", (sc.frame_start, sc.frame_end))
sc.frame_start, sc.frame_end = f0, f1
shot.apply_quality(q)
fps = int(argv[argv.index("--fps") + 1]) if "--fps" in argv else 24
if fps != 24:
    # анимация собрана в 24 кадрах/с; 60 — Blender досчитывает промежуточные
    f0, f1 = shot.retime(fps, f0, f1)
    if still is not None:
        still = [round(v * fps / 24) for v in still]
print(f"BUILD {name}: {round(time.time() - t, 1)} s, кадры {f0}-{f1}")

qd = q if fps == 24 else f"{q}{fps}"
out_dir = os.path.join(paths.RENDERS, name, qd)
os.makedirs(out_dir, exist_ok=True)
if save_blend:
    bd = os.path.join(paths.FILM, "blend")
    os.makedirs(bd, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bd, f"{name}.blend"), compress=True)

t = time.time()
if still is not None:
    for fr in still:
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(paths.RENDERS, name, f"{qd}_still_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"STILL {fr}: {round(time.time() - t, 1)} s")
else:
    sc.render.filepath = os.path.join(out_dir, "")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
print(f"RENDER {name}: {round(time.time() - t, 1)} s")
