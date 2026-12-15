"""Общее для Легенды (s0_010 … s0_080): «старая книга».

Та же долина, что в фильме (world.build), но в древности: замка ещё нет,
на плато горы — руины. В долине к юго-западу от горы — деревня.
Стиль кадра — look.storybook (бумага, сепия, чернильные контуры, тёмные края).
Каждый шот сначала стоит картинкой (до F_LIVE), потом оживает.
"""

import os
import random

import bpy

from mcfilm import anim, character, look, paths, world

F_LIVE = 18                         # «картинка» оживает с этого кадра
VILLAGE = (-58, -94)                # середина деревни (ровная долина, выше воды)
SUN_TALE = dict(elev=32, azim=150)  # солнце с юго-юго-запада: тени ложатся вглубь кадра
VILLAGER_SKINS = ["steve", "alex", "noor", "sunny", "ari", "efe", "kai", "zuri"]


def _top(x, y):
    return world.ground(x, y)


def _house(w, x0, y0, wx, wy, rng, *, along="x"):
    """Домик: фундамент из булыжника, стены из досок с брёвнами по углам,
    окна, проём двери на юг, двускатная крыша из еловых ступенек."""
    from mcfilm import castle
    xs, ys = range(x0, x0 + wx), range(y0, y0 + wy)
    hs = [_top(x, y) for x in xs for y in ys]
    z0 = max(hs) + 1                     # пол дома
    # фундамент до земли (без висящих краёв)
    for x in xs:
        for y in ys:
            for z in range(_top(x, y) + 1, z0 + 1):
                w.set((x, y, z), "cobblestone")
    h = 3
    x1, y1 = x0 + wx - 1, y0 + wy - 1
    for z in range(z0 + 1, z0 + 1 + h):
        for x in xs:
            for y in ys:
                edge = x in (x0, x1) or y in (y0, y1)
                if not edge:
                    w.set((x, y, z), None)
                    continue
                corner = x in (x0, x1) and y in (y0, y1)
                w.set((x, y, z), "oak_log" if corner else "oak_planks")
    # окна и дверь
    mx, my = x0 + wx // 2, y0 + wy // 2
    w.set((mx, y0, z0 + 1), None)
    w.set((mx, y0, z0 + 2), None)
    for x in (x0 + 1, x1 - 1):
        if x != mx:
            w.set((x, y0, z0 + 2), "glass_pane", "x")
    w.set((mx, y1, z0 + 2), "glass_pane", "x")
    w.set((x0, my, z0 + 2), "glass_pane", "y")
    w.set((x1, my, z0 + 2), "glass_pane", "y")
    if w.get((mx - 1, y0 - 1, z0 + 2)) is None:
        w.set((mx - 1, y0 - 1, z0 + 2), "torch")
    castle.gable_roof(w, x0, y0, x1, y1, z0 + 1 + h, along=along, mat="spruce",
                      fill="oak_planks", rng=rng)
    return z0


def village(w, seed=3):
    """Деревня: пять домиков, колодец, огород, тропинки, цветы. Ели в деревне
    срубаем (они уже поставлены world.build)."""
    rng = random.Random(seed)
    cx, cy = VILLAGE
    for (x, y, z), (bn, _m) in list(w.blocks.items()):
        if abs(x - cx) <= 22 and abs(y - cy) <= 22 and bn.startswith("spruce_"):
            w.set((x, y, z), None)
    houses = [(-6, 6, 6, 5, "x"), (6, 4, 5, 6, "y"), (-14, -4, 5, 5, "x"),
              (8, -9, 6, 5, "x"), (-4, -14, 5, 5, "y")]
    for dx, dy, wx, wy, al in houses:
        _house(w, cx + dx, cy + dy, wx, wy, rng, along=al)
    # колодец посередине
    z = _top(cx, cy) + 1
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            edge = x in (cx - 1, cx + 1) or y in (cy - 1, cy + 1)
            w.set((x, y, z), "cobblestone" if edge else "water")
            for zz in range(_top(x, y) + 1, z):
                w.set((x, y, zz), "cobblestone")
    for x, y in ((cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1), (cx + 1, cy + 1)):
        w.set((x, y, z + 1), "oak_log")
        w.set((x, y, z + 2), "oak_log")
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            w.set((x, y, z + 3), "spruce_slab")
    # тропинки крестом от колодца
    for k in range(2, 16):
        for x, y in ((cx + k, cy), (cx - k, cy), (cx, cy + k), (cx, cy - k)):
            t = _top(x, y)
            if w.get((x, y, t + 1)) is None and t >= 15:
                w.set((x, y, t), "dirt_path")
    # огород: сено, тыквы, дыни
    for x in range(cx + 12, cx + 18):
        for y in range(cy + 8, cy + 13):
            t = _top(x, y)
            if t < 15:
                continue
            w.set((x, y, t + 1), rng.choice(["hay_block", "pumpkin", "melon", "hay_block"]))
    # цветы и трава вокруг
    for _ in range(260):
        x = cx + rng.randint(-20, 20)
        y = cy + rng.randint(-20, 20)
        t = _top(x, y)
        if t < 15 or w.get((x, y, t + 1)) is not None or w.get((x, y, t)) is not None:
            continue
        w.set((x, y, t + 1), rng.choice(["short_grass", "short_grass", "short_grass", "poppy",
                                         "dandelion", "oxeye_daisy", "fern"]))


def build_world(F0, F1, *, village_on=True, extra=None, fog_density=0.010, clouds=True):
    def ex(w):
        if village_on:
            village(w)
        if extra is not None:
            extra(w)
    return world.build(seed=7, frames=(F0, F1), castle_on=False, extra=ex,
                       fog_density=fog_density, clouds=clouds, banners=False)


def book_look(F0, F1, *, preset="tale", sun=SUN_TALE, power=3.4, samples=16, **book):
    sc = look.setup_render(res=(1280, 720), samples=samples, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world(preset, **sun)
    look.sun(preset, power=power, **sun)
    knobs = look.storybook(**book)
    return sc, knobs


def villager(name, skin, loc, turn):
    ch = character.build(name, os.path.join(paths.DEFAULT_SKINS, "wide", f"{skin}.png"))
    a = anim.Anim(ch)
    a.place(1, loc, turn=turn)
    a.pose(1, "idle")
    return a


def wave(a, f0, f1, *, arm="R", period=10, seed=0, head=(-30, 0, 0)):
    """Машет рукой над головой, смотрит в небо."""
    rng = random.Random(seed)
    s = -1 if arm == "R" else 1
    up = f"arm_up.{arm}"
    lo = f"arm_lo.{arm}"
    a.pose(f0, "idle", extra={"head": head, up: (-150, 0, 10 * s), lo: (-10, 0, 0)},
           easing="EASE_OUT")
    f = f0 + 4
    k = 0
    while f < f1:
        ang = 30 * s if k % 2 == 0 else -6 * s
        a.pose(f, "idle", extra={"head": (head[0] + rng.uniform(-4, 4), head[1], head[2]),
                                 up: (-160, 0, ang), lo: (-12, 0, 0)}, easing="EASE_IN_OUT")
        f += period // 2
        k += 1


def cheer(a, f0, f1, *, period=14, seed=0):
    """Обе руки вверх, подпрыгивает от радости."""
    rng = random.Random(seed)
    f = f0
    while f < f1:
        a.pose(f, "cheer", extra={"head": (-28 + rng.uniform(-5, 5), rng.uniform(-10, 10), 0)},
               easing="EASE_IN_OUT")
        f += period
