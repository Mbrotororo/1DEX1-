"""Проверка шотов: extra= в pose() ПРИБАВЛЯЕТСЯ к позе, а не заменяет её.

Если в extra написан «абсолютный» угол кости, которая в позе уже согнута,
угол удваивается: предплечье сгибается на 180°, голова поворачивается на 80°,
пирог уходит в грудь. Скрипт ищет такие места во всех шотах.

blender -b --factory-startup -P blender/tests/test_pose_extras.py

Намеренную прибавку помечайте в строке вызова комментарием «# прибавка».
Код выхода 1, если найдено что-то без пометки.
"""

import ast
import glob
import importlib
import os
import sys

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, HERE)
os.chdir(HERE)

from mcfilm import anim, sets  # noqa: E402

BASE_MIN = 12     # кость в позе уже повёрнута хотя бы на столько (°)
EXTRA_MIN = 25    # и extra по той же оси не меньше (°) — похоже на абсолютный угол

found = 0
for fn in sorted(glob.glob("shots/*.py")):
    name = os.path.basename(fn)[:-3]
    mod = importlib.import_module(f"shots.{name}")
    src = open(fn).read()
    lines = src.splitlines()
    env = {**vars(mod), "anim": anim, "sets": sets}
    for node in ast.walk(ast.parse(src)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "pose" and len(node.args) >= 2):
            continue
        ex = [k for k in node.keywords if k.arg == "extra"]
        if not ex:
            continue
        if any("прибавка" in lines[i - 1] for i in range(node.lineno, node.end_lineno + 1)):
            continue
        try:
            base = eval(ast.unparse(node.args[1]), env)
            extra = eval(ast.unparse(ex[0].value), env)
        except Exception:
            continue          # поза собирается в цикле — не разобрать статически
        base = dict(anim.POSES[base]) if isinstance(base, str) else dict(base)
        bad = []
        for b, v in extra.items():
            if b == "drop" or b not in base:
                continue
            for ax in range(3):
                bv = base[b][ax]
                if abs(bv) >= BASE_MIN and abs(v[ax]) >= EXTRA_MIN:
                    bad.append(f"{b}[{'XYZ'[ax]}] {bv:g} + {v[ax]:g} = {bv + v[ax]:g}")
        if bad:
            found += 1
            print(f"EXTRA {fn}:{node.lineno}: " + "; ".join(bad))

print(f"EXTRA: {'OK' if not found else f'{found} мест(а) — проверьте'}")
sys.exit(1 if found else 0)
