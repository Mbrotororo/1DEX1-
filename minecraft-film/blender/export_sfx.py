"""Собрать шот (без рендера) и записать его звуки.

blender -b --factory-startup -P blender/export_sfx.py -- ШОТ [ШОТ ...]

→ renders/<ШОТ>/sfx.json (реплики: время, звук, громкость, панорама)
→ renders/<ШОТ>/sfx.wav  (готовый микс, tools/sfx_mix.py)
"""

import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))

import bpy  # noqa: E402

from mcfilm import paths, sfx  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit(__doc__)

import sfx_mix  # noqa: E402

for name in argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = time.time()
    for m in [m for m in sys.modules if m.startswith("shots.")]:
        del sys.modules[m]
    mod = importlib.import_module(f"shots.{name}")
    info = mod.build() or {}
    sc = bpy.context.scene
    f0, f1 = info.get("frames", (sc.frame_start, sc.frame_end))
    path = os.path.join(paths.RENDERS, name, "sfx.json")
    sfx.export(path, f0, f1)
    sfx_mix.mix(path)
    print(f"SFX {name}: {round(time.time() - t, 1)} s")
