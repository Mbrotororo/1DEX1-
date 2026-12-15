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


def picture_dragon(name, path, f_live, f1, *, scale=1.0, period=2.0, phase=0.0, glide=()):
    """Дракон Легенды: до f_live стоит картинкой (крылья расправлены), потом летит
    по path = [(кадр, (x, y, z)), ...] (первый кадр пути — f_live)."""
    import math as _m
    from mcfilm import dragon
    p0 = path[0][1]
    p1 = path[1][1]
    turn = _m.degrees(_m.atan2(p1[0] - p0[0], -(p1[1] - p0[1])))
    d = dragon.build(name, location=p0, facing=turn, scale=scale)
    st = {**dragon.rest_state(phase), **dragon.GLIDE}
    dragon.hold_state(d, 1, st, loc=p0, turn=turn)
    dragon.hold_state(d, f_live - 1, st, loc=p0, turn=turn)
    dragon.fly(d, f_live, f1, path, period=period, phase=phase,
               glide=[(f_live, f_live + 8)] + list(glide))
    return d


def cuts(cams):
    """Склейки внутри шота: маркеры с камерами (как s2_common.cuts)."""
    import bpy as _bpy
    sc = _bpy.context.scene
    for fr, cam in cams:
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = cams[0][1]


RUINS = (72, -96)                   # руины в долине к востоку от дороги (ровно, трава)
RUINS_Z = 16                        # первый ряд блоков над землёй (верх пола двора)
LAST = (72.5, -95.2)                # последний дракон лежит посреди двора руин
LAST_TURN = -90.0                   # головой на запад
LAST_SCALE = 0.7
EGG_RING = (72.5, -98.4)            # яйцо под его левым (южным) крылом


def ruins(w, seed=11):
    """Руины в долине: обломки стен и колонн из каменного кирпича (мшистого,
    треснувшего), упавшие блоки, трава сквозь пол. Здесь лёг последний дракон."""
    rng = random.Random(seed)
    cx, cy = RUINS
    z0 = RUINS_Z
    # ели у руин срубаем: в кадрах двора они встают тёмной стеной
    for (x, y, z), (bn, _m) in list(w.blocks.items()):
        if abs(x - cx) <= 26 and abs(y - cy) <= 26 and bn.startswith("spruce_"):
            w.set((x, y, z), None)
    mats = ["stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks", "stone_bricks",
            "mossy_cobblestone"]
    # пол: разбитая площадка 15×13
    for x in range(cx - 7, cx + 8):
        for y in range(cy - 6, cy + 7):
            if rng.random() < 0.62:
                w.set((x, y, z0 - 1), rng.choice(["stone_bricks", "cracked_stone_bricks",
                                                   "mossy_stone_bricks"]))
    # обломки стен по периметру: высота 1–4, с дырами
    for x in range(cx - 8, cx + 9):
        for y in (cy - 7, cy + 7):
            h = max(0, int(rng.gauss(2.0, 1.2)))
            if y == cy - 7 and cx - 7 <= x <= cx - 1:
                h = min(h, 1)            # пролом в южной стене: через него видно двор
            for z in range(z0, z0 + h):
                if rng.random() < 0.85:
                    w.set((x, y, z), rng.choice(mats))
    for y in range(cy - 6, cy + 7):
        for x in (cx - 8, cx + 8):
            h = max(0, int(rng.gauss(1.6, 1.3)))
            for z in range(z0, z0 + h):
                if rng.random() < 0.85:
                    w.set((x, y, z), rng.choice(mats))
    # колонны по углам и одна целая
    for (x, y), h in (((cx - 5, cy - 4), 2), ((cx + 5, cy - 4), 3), ((cx - 5, cy + 4), 2),
                      ((cx + 5, cy + 4), 6)):
        for z in range(z0, z0 + h):
            w.set((x, y, z), "chiseled_stone_bricks" if z == z0 + h - 1 else "stone_bricks")
    # упавшие блоки вокруг — снаружи стен (во дворе лежит дракон)
    for _ in range(26):
        x, y = cx + rng.randint(-12, 12), cy + rng.randint(-11, 11)
        if abs(x - cx) <= 8 and abs(y - cy) <= 7:
            continue
        if w.get((x, y, z0)) is None:
            w.set((x, y, z0), rng.choice(mats + ["cobblestone"]))
    # трава и папоротник сквозь пол — у стен (середина двора чистая: там дракон)
    for _ in range(60):
        x, y = cx + rng.randint(-9, 9), cy + rng.randint(-8, 8)
        if abs(x - cx) < 6 and abs(y - cy) < 5:
            continue
        if w.get((x, y, z0)) is None:
            w.set((x, y, z0), rng.choice(["short_grass", "short_grass", "fern"]))


def ash_ring(frame, *, seed=9, grow=14, spread=22, n=46):
    """Выжженное кольцо вокруг яйца (EGG_RING): пятна золы и пепла на полу
    двора. Появляются с кадра frame за spread кадров (grow=0 — уже лежат)."""
    import math as _m
    from mcfilm import blood
    ash = [(0.05, 0.045, 0.04), (0.11, 0.09, 0.07), (0.08, 0.07, 0.06)]
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        a = k / n * 2 * _m.pi + rnd.uniform(-0.05, 0.05)
        r = rnd.uniform(2.6, 4.4)
        p = (EGG_RING[0] + r * _m.cos(a), EGG_RING[1] + r * _m.sin(a), float(RUINS_Z))
        f = frame + (rnd.randint(0, spread) if spread else 0)
        out.append(blood.stain(f"Ash{k:02d}", p, (0, 0, 1), f, size=rnd.uniform(0.7, 1.3),
                               seed=300 + k, palette=ash, grow=max(1, grow)))
    return out


def dissolve(d, frame, *, camera=None, seed=0, dur=24, flash=60.0):
    """Дракон рассыпается в свет: глаза и тело вспыхивают, из тела летят белые
    искры, дракон за dur кадров тает (уменьшается в точку), на месте — вспышка."""
    import bpy as _bpy
    from mcfilm import dragon, particles
    rig = d.rig
    s0 = tuple(rig.scale)
    rig.keyframe_insert("scale", frame=frame)
    rig.scale = (0.0, 0.0, 0.0)
    rig.keyframe_insert("scale", frame=frame + dur)
    dragon.eyes(d, frame - 12, 6.0)
    dragon.eyes(d, frame, 40.0)
    p = rig.location.copy()
    rnd = random.Random(seed)
    for k in range(5):
        particles.burst(f"{rig.name}_light{k}", (p.x, p.y, p.z), frame + k * dur // 5,
                        kind="light", count=26, speed=(1.5, 7.0), life=(18, 40),
                        size=(0.5, 0.15), gravity=0.6, camera=camera,
                        seed=rnd.randint(0, 9999), radius=2.5 * s0[0])
    lt = _bpy.data.lights.new(f"{rig.name}_flash", "POINT")
    lt.color = (1.0, 0.95, 0.85)
    lt.shadow_soft_size = 3.0
    ob = _bpy.data.objects.new(f"{rig.name}_flash", lt)
    _bpy.context.scene.collection.objects.link(ob)
    ob.location = p
    for f, e in ((frame - 1, 0.0), (frame + dur // 2, flash * 1000.0), (frame + dur + 14, 0.0)):
        lt.energy = e
        lt.keyframe_insert("energy", frame=f)
    from mcfilm import sfx
    sfx.at(frame, "mob/enderdragon/end", obj=rig, vol=0.5, reach=8.0)
    return ob


def show(ob, f0, f1, *, tree=True):
    """Объект виден только на кадрах f0..f1 (tree — и все его дети: меш
    персонажа, оружие, глаза)."""
    obs = [ob] + (list(ob.children_recursive) if tree else [])
    for o in obs:
        for f, hid in ((f0 - 1, True), (f0, False), (f1, False), (f1 + 1, True)):
            if f < 1:
                continue
            o.hide_render = hid
            o.hide_viewport = hid
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)
        if o.animation_data and o.animation_data.action:
            from mcfilm import tex
            for fc in tex.fcurves(o):
                if fc.data_path in ("hide_render", "hide_viewport"):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def yaw_to(pos, turn, target, limit=70.0):
    """Поворот головы (°, + — влево), чтобы из pos (лицом turn) смотреть на target."""
    import math as _m
    fx, fy = _m.sin(_m.radians(turn)), -_m.cos(_m.radians(turn))
    tx, ty = target[0] - pos[0], target[1] - pos[1]
    d = _m.degrees(_m.atan2(ty, tx) - _m.atan2(fy, fx))
    d = (d + 180) % 360 - 180
    return max(-limit, min(limit, d))
