"""Сцена 3 · Сбор злодеев: общий лагерь в тёмном лесу (для всех шотов s3_*).

Поляна в тёмном дубовом лесу на дне долины к юго-западу от замка (там же,
где в конце Легенды открылись глаза Херобрина). Посреди — костёр душ
(синий огонь). На северо-востоке, в просвете между деревьями, — замок на
горе, над ним красная луна. Херобрин сидит на бревне спиной к юго-западу,
лицом к костру и замку.

    info = S3.camp((F0, F1))          # мир + лагерь + свет
    S3.at(dx, dy)                     # точка лагеря: (x, y, z ног) от костра
"""

import math
import random

import bpy
import numpy as np

from mcfilm import blocks, look, props3d, sfx, villains as V, world

C = (-116.0, -97.0)                  # костёр (угол блока)
FIRE = (C[0] + 0.5, C[1] + 0.5)      # середина костра
CASTLE = (0.0, 2.0)
TO_CASTLE = math.degrees(math.atan2(CASTLE[1] - C[1], CASTLE[0] - C[0]))   # ≈ 40°
CLEAR_R = 30                         # ели в этом радиусе убираем
GLADE_R = 7.5                        # поляна без деревьев

# где кто стоит (dx, dy от середины костра)
SPOTS = {
    "herobrine": (0.0, -2.45),       # на бревне к югу от огня, лицом на север
    "double":    (0.95, -3.95),      # за его правым плечом
    "agent":     (3.15, -1.35),      # у пня с картой (пень — к востоку)
    "creeper":   (-3.3, 0.5),
    "reaper":    (-2.4, 2.7),
    "infected":  (3.1, 2.3),
    "shadow":    (-3.3, -2.0),
    "ghost":     (1.9, 3.6),
    "crimson":   (2.5, -3.1),
    "mask":      (-0.9, 3.5),
    "smile":     (-8.0, 6.5),        # между деревьями, только ухмылка
    "grey":      (4.5, 0.2),         # у карты, с северной стороны пня
}
STUMP = (4.2, -1.3)                  # пень-стол с картой (dx, dy) — середина
# ещё места, где стоят (не из SPOTS): Грей у карты с севера (s3_110),
# куда отходит Агент, когда Херобрин идёт к карте (s3_110)
# (пень — блок dx 3,5..4,5, dy -1,5..-0,5: STUMP лежит в нём не по центру)
EXTRA_FLAT = [(4.05, 0.05), (2.75, -0.3)]
# полосы от деревьев Тени и Призрака до камер (s3_060), (dx, dy) — без травы:
# она закрывала обоих в стоп-кадре
CLEAR_STRIPS = [((-13.5, -8.5), (-11.1, -6.9)), ((-11.1, -6.9), (-9.1, -5.0)),
                ((3.5, 10.5), (2.9, 8.0)), ((2.9, 8.0), (3.6, 4.9))]
SWORD = (-1.15, -2.2)                # меч Херобрина воткнут в землю у бревна
BENCH_Y = -2.95                      # бревно: южный край блока (dy), 3 блока по X

TREES = []                           # (x, y, z низа ствола) — заполняет camp()
# порядок появления (шоты s3_020…s3_090): кто уже в лагере к шоту
ORDER = ["agent", "creeper", "reaper", "infected", "shadow", "ghost", "crimson", "mask"]


def _H(xs, ys):
    X, Y = np.meshgrid(np.asarray(xs, float), np.asarray(ys, float))
    H, _ = world._heights(X, Y, 7, near=True)
    return H


def ground_z(x, y):
    """Высота ног (верх блока земли) в точке лагеря."""
    return float(world.ground(math.floor(x), math.floor(y)) + 1)


GZ = None


def at(dx, dy):
    global GZ
    x, y = FIRE[0] + dx, FIRE[1] + dy
    return (x, y, ground_z(x, y))


def face_fire(dx, dy):
    """Угол turn, чтобы стоять в (dx, dy) лицом к огню."""
    return math.degrees(math.atan2(-dx, dy))


def dark_oak(w, x, y, z, rng, height=None):
    """Тёмный дуб как в игре: ствол 2×2, широкая плоская крона, ветки-сучья."""
    h = height or rng.randint(6, 9)
    for k in range(h):
        for dx in (0, 1):
            for dy in (0, 1):
                w.set((x + dx, y + dy, z + k), "dark_oak_log")
    top = z + h
    for layer, rad in ((-2, 3), (-1, 4), (0, 4), (1, 3), (2, 2)):
        zz = top + layer
        for dx in range(-rad, rad + 2):
            for dy in range(-rad, rad + 2):
                ex = min(abs(dx - 0.5), abs(dx - 0.5))
                d = math.hypot(dx - 0.5, dy - 0.5)
                if d <= rad + 0.3 and (rng.random() > 0.12 or d < rad - 1):
                    if w.get((x + dx, y + dy, zz)) is None:
                        w.set((x + dx, y + dy, zz), "dark_oak_leaves")
                _ = ex
    # сук вбок
    sx, sy = rng.choice(((-1, 0), (2, 1), (0, 2), (1, -1)))
    w.set((x + sx, y + sy, top - 2), "dark_oak_log", "x" if sx in (-1, 2) else "y")


def _seg_dist(x, y, a, b):
    """Расстояние от точки до отрезка a—b."""
    ux, uy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy)))
    return math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)


def _camp_extra(w):
    rng = random.Random(33)
    cx, cy = int(math.floor(C[0])), int(math.floor(C[1]))
    # 1) ели вокруг — долой (тёмный дуб вместо них)
    for (x, y, z), (bn, _m) in list(w.blocks.items()):
        if bn.startswith("spruce_") and math.hypot(x - cx, y - cy) < CLEAR_R:
            w.set((x, y, z), None)
    R = 34
    xs = np.arange(cx - R, cx + R + 1)
    ys = np.arange(cy - R, cy + R + 1)
    H = _H(xs, ys)

    def h(x, y):
        return int(H[y - (cy - R), x - (cx - R)])

    # 2) земля: подзол, грубая земля, мох; у костра — утоптано
    for y in ys:
        for x in xs:
            d = math.hypot(x - cx, y - cy)
            if d > 26:
                continue
            n = rng.random()
            if d < 3.2:
                bn = "coarse_dirt" if n < 0.7 else "podzol"
            elif d < 12:
                bn = "podzol" if n < 0.55 else ("coarse_dirt" if n < 0.8 else "moss_block")
            else:
                bn = "podzol" if n < 0.4 else ("moss_block" if n < 0.7 else None)
            if bn:
                w.set((int(x), int(y), h(x, y)), bn)
    # 3) тёмные дубы кольцом; просвет на северо-восток (к замку) и тропа с юга
    placed = []
    for _ in range(900):
        if len(placed) >= 34:
            break
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(GLADE_R + 1.5, 27.0)
        ang = math.degrees(a)
        if abs(((ang - TO_CASTLE + 180) % 360) - 180) < 13 and r < 27:
            continue                                   # окно на замок
        if abs(((ang - (-90) + 180) % 360) - 180) < 9 and r < 16:
            continue                                   # тропа Грея с юга
        x, y = int(round(cx + r * math.cos(a))), int(round(cy + r * math.sin(a)))
        if any(math.hypot(x - px, y - py) < 4.6 for px, py in placed):
            continue
        z = max(h(x, y), h(x + 1, y), h(x, y + 1), h(x + 1, y + 1)) + 1
        dark_oak(w, x, y, z, rng)
        placed.append((x, y))
        TREES.append((x + 1.0, y + 1.0, float(z)))   # середина ствола 2×2, низ
    # 4) грибы, папоротники, сухие кусты — но не там, где стоят злодеи: лист
    # проходил сквозь голову Заражённого и закрывал камеру (s3_050)
    stands = [(FIRE[0] + a, FIRE[1] + b) for k, (a, b) in SPOTS.items() if k != "smile"]
    stands += [(FIRE[0] + a, FIRE[1] + b) for a, b in EXTRA_FLAT]
    kept_free = set()
    for _ in range(170):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(3.6, 24.0)
        x, y = int(round(cx + r * math.cos(a))), int(round(cy + r * math.sin(a)))
        z = h(x, y) + 1
        if w.get((x, y, z)) is not None or (x, y) in kept_free:
            continue
        k = rng.random()
        near = min(math.hypot(x + 0.5 - a, y + 0.5 - b) for a, b in stands)
        strip = min(_seg_dist(x + 0.5 - FIRE[0], y + 0.5 - FIRE[1], *q) for q in CLEAR_STRIPS)
        if near < (1.6 if 0.62 <= k < 0.74 else 0.95) or strip < 1.4:   # высокий — дальше
            kept_free.add((x, y))               # rng идёт как раньше: остальной лес тот же
            continue
        if k < 0.25:
            w.set((x, y, z), "brown_mushroom")
        elif k < 0.37:
            w.set((x, y, z), "red_mushroom")
        elif k < 0.62:
            w.set((x, y, z), "fern")
        elif k < 0.74:
            w.set((x, y, z), "large_fern_bottom")
            w.set((x, y, z + 1), "large_fern_top")
        elif k < 0.86:
            w.set((x, y, z), "dead_bush")
        else:
            w.set((x, y, z), "short_grass")
    # 5) пень-стол Агента (бревно Херобрина — отдельная половинка, см. bench)
    sx, sy = int(math.floor(FIRE[0] + STUMP[0])), int(math.floor(FIRE[1] + STUMP[1]))
    w.set((sx, sy, h(sx, sy) + 1), "dark_oak_log")


def bench(name="Bench"):
    """Бревно-скамья: лежит вдоль X, высотой 6 px (сидеть, ноги на земле)."""
    obs = []
    x0 = math.floor(FIRE[0]) - 1
    y0 = math.floor(FIRE[1] + BENCH_Y)
    for k in range(3):
        z = ground_z(x0 + k + 0.5, y0 + 0.5)
        ob = blocks.prop(f"{name}{k}", "dark_oak_log", (0, 4, 0), (16, 12, 6),
                         faces={"+z": "dark_oak_log", "-z": "dark_oak_log",
                                "+x": "dark_oak_log_top", "-x": "dark_oak_log_top"})
        ob.location = (x0 + k + 0.5, y0 + 0.5, z + 3 / 16)
        obs.append(ob)
    return obs


SEAT_H = 6 / 16


def stump_top():
    x, y = FIRE[0] + STUMP[0], FIRE[1] + STUMP[1]
    return (math.floor(x) + 0.5, math.floor(y) + 0.5, ground_z(x, y) + 1.0)


def map_prop(name="Map", image="map_castle.png"):
    """Карта Агента на пне: плоскость 1,25 × 0,9 м, север карты — на север."""
    import os
    from mcfilm import paths, tex
    cx, cy, cz = stump_top()
    w2, h2 = 0.625, 0.45
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w2, -h2, 0), (w2, -h2, 0), (w2, h2, 0), (-w2, h2, 0)], [],
                   [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    img = tex.image(os.path.join(paths.FILM, "props", image))
    me.materials.append(tex.material(f"{name}_mat", img, roughness=0.95, specular=0.05))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (cx, cy, cz + 0.006)
    return ob


SPOT_FLAT_R = 0.75                   # вокруг места злодея рельеф ровный (м)


def _spot_levels():
    """Места злодеев: (x, y, уровень клетки) — по рельефу без правок."""
    keep = world.HMOD
    world.HMOD = None
    try:
        out = []
        for k, (sdx, sdy) in list(SPOTS.items()) + [(None, e) for e in EXTRA_FLAT]:
            if k == "smile":
                continue
            px, py = FIRE[0] + sdx, FIRE[1] + sdy
            out.append((px, py, float(world.ground(math.floor(px), math.floor(py)))))
        return out
    finally:
        world.HMOD = keep


def climb_path(pts, step=0.2):
    """Путь по земле лагеря: [(dx, dy)] от костра → [(x, y, z)] через step м.
    На ступеньку в блок вверх заскакивает, как в игре: подъём начат за 1,1 м
    до края и кончен за 0,45 м (иначе передняя нога въезжает в край); вниз —
    сходит, когда задняя нога уже над нижним блоком: спуск начат через 0,5 м
    за краем и кончен через 0,85 м (иначе задняя нога на метр в верхнем
    блоке). Вперёд и назад смотрит по самому пути (не за его концы)."""
    pp = [(FIRE[0] + a, FIRE[1] + b) for a, b in pts]
    seg, L = [], 0.0
    for (x0, y0), (x1, y1) in zip(pp, pp[1:]):
        ln = math.hypot(x1 - x0, y1 - y0)
        seg.append((L, ln, x0, y0, x1, y1))
        L += ln

    def pos(s):
        s = min(max(s, 0.0), L)
        for s0, ln, x0, y0, x1, y1 in seg:
            if s <= s0 + ln:
                t = (s - s0) / ln if ln > 1e-9 else 0.0
                return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        return pp[-1]

    def g(s):
        return ground_z(*pos(s))

    out = []
    for s0, ln, x0, y0, x1, y1 in seg:
        n = max(1, round(ln / step))
        for k in range(n):
            s = s0 + ln * k / n
            x, y = pos(s)
            z = g(s)
            for j in range(1, 12):
                a = j * 0.1
                if s + a <= L + 1e-6:
                    z = max(z, g(s + a) - max(0.0, a - 0.45) / 0.65)
                if s - a >= -1e-6:
                    z = max(z, g(s - a) - max(0.0, a - 0.5) / 0.35)
            out.append((x, y, z))
    x, y = pp[-1]
    out.append((x, y, ground_z(x, y)))
    return out


def flat_spots_hmod(X, Y, H):
    """world.HMOD: клетки в SPOT_FLAT_R от места злодея не выше клетки, где
    он стоит. Иначе он у края ступеньки в 1 блок — ноги, таз и рука в ней
    (s3_080: Агент и Крипер до 60 см)."""
    for px, py, lvl in _SPOTS_LVL:
        dx = np.maximum(np.maximum(X - px, px - (X + 1.0)), 0.0)
        dy = np.maximum(np.maximum(Y - py, py - (Y + 1.0)), 0.0)
        H = np.where(np.hypot(dx, dy) < SPOT_FLAT_R, np.minimum(H, lvl + 0.5), H)
    return H


_SPOTS_LVL = []


def camp(frames, *, moon=True, fire=True, fog=0.0035, fire_power=260.0):
    """Мир, лагерь, свет. Возвращает dict(info, fire, moon, sun)."""
    global GZ
    TREES.clear()
    _SPOTS_LVL[:] = _spot_levels()
    world.HMOD = flat_spots_hmod
    info = world.build(seed=7, frames=frames, castle_on=True, extra=_camp_extra,
                       fog_density=fog, clouds=False)
    GZ = ground_z(*FIRE)
    out = dict(info=info)
    if fire:
        f = V.campfire("SoulFire", (math.floor(C[0]), math.floor(C[1]), GZ), power=fire_power)
        V.flicker(f["light"], frames[0], frames[1], seed=3)
        out["fire"] = f
        sfx.at(frames[0], "fire/fire", pos=(FIRE[0], FIRE[1], GZ), vol=0.35, pitch=0.8,
               dur=min((frames[1] - frames[0]) / 24 + 0.5, 60))
    # ночь: тёмно-синее небо, лунный свет красноватый со стороны замка
    look.world("night", fog_density=0.004)
    az = moon_azim()
    sun = look.sun("blood", elev=16, azim=az, power=0.45)
    out["sun"] = sun
    rim = bpy.data.objects.get("Sun_Rim")
    if rim is not None:
        rim.data.energy = 0.25
        rim.data.color = (0.4, 0.55, 1.0)
    # мягкий холодный «небесный» заполняющий свет, чтобы лес не был чёрным
    look.area("SkyFill", (FIRE[0], FIRE[1], GZ + 30.0), (FIRE[0], FIRE[1], GZ),
              size=40.0, power=900.0, color=(0.35, 0.45, 0.9), shadow=False)
    if moon:
        d = look.sun_vector(16, az)
        loc = (FIRE[0] + d[0] * 520, FIRE[1] + d[1] * 520, GZ + d[2] * 520)
        m = props3d.moon("BloodMoon", loc, size=70.0, face=(FIRE[0], FIRE[1], GZ))
        m.active_material.node_tree.nodes["Tint"].inputs["B"].default_value = props3d.MOON_RED
        out["moon"] = m
    look.compositor(grade="night", bloom=0.6, vignette=0.45, threshold=0.8)
    # туман лагеря не светится ни от луны, ни от заливки, ни от костра: любой
    # свет сквозь дырочки в листве тёмного дуба рисует в тумане решётку
    # размытых пятен (проверено: даже костёр с объёмом 0.2). Ореол огня — bloom.
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            if ob.data.type in ("SUN", "AREA") or ob.name.startswith("SoulFire"):
                ob.data.volume_factor = 0.0
    bpy.context.scene.view_settings.exposure = 1.05     # ночь, но читаемая
    return out


def moon_azim():
    """Азимут для look.sun_vector: луна над замком (со стороны TO_CASTLE)."""
    # sun_vector: x = -cos(el) sin(az), y = cos(el) cos(az)
    dx, dy = math.cos(math.radians(TO_CASTLE)), math.sin(math.radians(TO_CASTLE))
    return math.degrees(math.atan2(-dx, dy))


def freeze_tint(f, color, *, dur=14, strength=0.55):
    """Стоп-кадр в цвет злодея: кадр на dur кадров перекрашивается в его цвет
    (как в трейлерах 2016-го). Узел смешивания в конце композитинга."""
    tree = bpy.context.scene.compositing_node_group
    out = next(n for n in tree.nodes if n.bl_idname == "NodeGroupOutput")
    src = out.inputs[0].links[0].from_socket
    mx = tree.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "COLOR"
    mx.name = f"Freeze_{f}"
    fac = next(i for i in mx.inputs if i.name == "Factor" and i.type == "VALUE")
    a = next(i for i in mx.inputs if i.name == "A" and i.type == "RGBA")
    b = next(i for i in mx.inputs if i.name == "B" and i.type == "RGBA")
    b.default_value = (*color, 1.0)
    tree.links.new(src, a)
    tree.links.new(next(o for o in mx.outputs if o.type == "RGBA"), out.inputs[0])
    for fr, v in ((f - 1, 0.0), (f, strength), (f + dur, strength), (f + dur + 3, 0.0)):
        fac.default_value = v
        fac.keyframe_insert("default_value", frame=fr)
    sfx.at(f, "synth/thud", vol=0.9, pitch=0.7, flat=True)
    return mx


def hold_still(a, f, dur):
    """Застыть в позе кадра f на dur кадров: ключи всех кривых персонажа в f и
    f+dur (между ними — CONSTANT). Ключи внутри промежутка убираются."""
    from mcfilm import tex
    for fc in tex.fcurves(a.rig):
        v = fc.evaluate(f)
        for kp in [k for k in fc.keyframe_points if f < k.co[0] < f + dur]:
            fc.keyframe_points.remove(kp)
        k0 = fc.keyframe_points.insert(f, v, options={"FAST"})
        fc.keyframe_points.insert(f + dur, v, options={"FAST"})
        k0.interpolation = "CONSTANT"


def tree_top(t):
    """Верх кроны дерева t (x, y, z низа) — по блокам мира."""
    from mcfilm import blocks as B
    x, y, z = t
    top = z
    # во всех мирах: после лагеря строятся и другие (замок…), и последний
    # из них — не лагерь (Маска в s3_080 сидела в стволе у его низа)
    for w, _ob in B.BUILT:
        for (bx, by, bz), (bn, _m) in w.blocks.items():
            if abs(bx + 0.5 - x) < 1.6 and abs(by + 0.5 - y) < 1.6 and bn == "dark_oak_leaves":
                top = max(top, bz + 1)
    return top


IDLE = {"stand": "idle", "hold": "hold"}


def seated_herobrine(frame, f1, *, seed=31):
    """Херобрин сидит на бревне лицом к огню (север), локти на коленях."""
    hb = V.build("herobrine", loc=at(*SPOTS["herobrine"]), turn=180, weapon=False, frame=frame)
    seated = {"chest": (14, 0, 0), "head": (10, 0, 0),
              "arm_up.R": (-52, 0, -8), "arm_lo.R": (-58, 0, 0),
              "arm_up.L": (-52, 0, 8), "arm_lo.L": (-58, 0, 0)}
    hb.pose(frame, "sit", extra=seated)
    hb.seated = seated
    return hb


def crowd(frames, present, *, seed=0, skip=(), herobrine=True, double=True, look_at=None,
          life=0.6, alive=True, finish=True, alive_until=None, glow=None):
    """Злодеи у костра: стоят на своих местах лицом к огню, дышат, оружие живое.
    present — кто из ORDER уже пришёл; skip — кого шот ставит сам.
    look_at — (кадр, точка): все поворачивают головы туда.
    glow — {ключ: цвет}: у кого глаза светятся (V.build(glow=...)). Возвращает dict."""
    glow = glow or {}
    f0, f1 = frames
    out = {}
    if herobrine and "herobrine" not in skip:
        hb = seated_herobrine(f0, f1)
        hb.life(f0, f1, seed=seed + 1, amount=0.35, blinks=False, gaze=False)
        out["herobrine"] = hb
    for i, k in enumerate(present):
        if k in skip:
            continue
        dx, dy = SPOTS[k]
        a = V.build(k, loc=at(dx, dy), turn=face_fire(dx, dy), frame=f0, glow=glow.get(k))
        a.pose(f0, "hold" if a.weapon is not None and a.weapon.parent_bone else "idle")
        if k == "ghost":
            V.ghost(a.ch)
            V.hover(a, f0, f1, seed=seed + i)
        if look_at is not None:
            fl, p = look_at
            ang = math.degrees(math.atan2(p[0] - (FIRE[0] + dx), -(p[1] - (FIRE[1] + dy))))
            rel = ((ang - face_fire(dx, dy) + 180) % 360) - 180
            rel = max(-70, min(70, rel))
            a.bone_rot("head", fl, (0, 0, 0))
            a.bone_rot("head", fl + 10, (-4, -rel * 0.8, 0), easing="EASE_IN_OUT")
            a.bone_rot("chest", fl + 3, (0, 0, 0))
            a.bone_rot("chest", fl + 14, (0, -rel * 0.25, 0), easing="EASE_IN_OUT")
        a.life(f0, f1, seed=seed + 10 + i, amount=life, blinks=True, gaze=look_at is None)
        if alive:
            end = f1 if look_at is None else look_at[0] - 4
            if alive_until is not None:
                end = min(end, alive_until)
            V.alive(a, f0, end, seed=seed + 20 + i)
        out[k] = a
    if double and "double" not in skip:
        dx, dy = SPOTS["double"]
        d = V.build("double", loc=at(dx, dy), turn=180, frame=f0, glow=glow.get("double"))
        d.pose(f0, "hold", extra={"head": (10, 0, 0), "chest": (6, 0, 0)})
        if "herobrine" in out:
            V.mirror_delay(out["herobrine"], d, 12, f0, f1, bones=("head", "chest"))
        out["double"] = d
    if finish:
        for a in out.values():
            a.finish()
    return out


def bone_track(a, bone, f0, f1, step=1, offset=(0.0, 0.0, 0.0)):
    """Где кость (её начало + offset в осях кости) в мире на кадрах f0..f1.
    Ставить после всех ключей персонажа (и a.finish())."""
    from mathutils import Vector
    sc = bpy.context.scene
    keep = sc.frame_current
    out = {}
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        pb = a.rig.pose.bones[bone]
        out[f] = a.rig.matrix_world @ (pb.matrix @ Vector(offset).to_4d()).to_3d() \
            if any(offset) else a.rig.matrix_world @ pb.head
    sc.frame_set(keep)
    if step > 1:
        ks = sorted(out)
        for f in range(f0, f1 + 1):
            if f in out:
                continue
            k0 = max(k for k in ks if k <= f)
            k1 = min((k for k in ks if k >= f), default=k0)
            t = 0 if k1 == k0 else (f - k0) / (k1 - k0)
            out[f] = out[k0].lerp(out[k1], t)
    return out


def flinch(anims, f, *, seed=0, keys=None):
    """Все вздрогнули: присели и закрылись руками, потом выпрямились."""
    rnd = random.Random(seed)
    for k, a in anims.items():
        if keys and k not in keys:
            continue
        d = rnd.randint(0, 4)
        a.pose(f + d - 1, "idle" if a.weapon is None else "hold")
        a.pose(f + d + 5, "crouch", extra={"arm_up.R": (-110, 0, 10), "arm_lo.R": (-60, 0, 0),
                                          "arm_up.L": (-110, 0, -10), "arm_lo.L": (-60, 0, 0),
                                          "head": (10, 0, 0)}, easing="EASE_OUT")
        a.pose(f + d + 26, "crouch", extra={"arm_up.R": (-80, 0, 10), "arm_lo.R": (-50, 0, 0),
                                           "arm_up.L": (-80, 0, -10), "arm_lo.L": (-50, 0, 0)})
        a.pose(f + d + 40, "idle" if a.weapon is None else "hold", easing="EASE_IN_OUT")


def cuts(cams):
    sc = bpy.context.scene
    for fr, cam in cams:
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = cams[0][1]


def tree_near(angle, r_max=16.0, r_min=8.0):
    """Дерево (x, y, z) ближе всех к направлению angle (° от +X) от костра."""
    best, bd = None, 1e9
    for t in TREES:
        dx, dy = t[0] - FIRE[0], t[1] - FIRE[1]
        r = math.hypot(dx, dy)
        if not (r_min <= r <= r_max):
            continue
        da = abs(((math.degrees(math.atan2(dy, dx)) - angle + 180) % 360) - 180)
        if da < bd:
            best, bd = t, da
    return best


def ground_max(x, y, r=1):
    """Самая высокая земля в квадрате (2r+1)² блоков вокруг точки."""
    return max(ground_z(x + i, y + j) for i in range(-r, r + 1) for j in range(-r, r + 1))


def camera_move(cam, keys, *, clearance=0.7, **kw):
    """look.camera_move, но камера никогда не уходит под землю: каждая точка
    пути — не ниже clearance м над самым высоким соседним блоком (рельеф у
    лагеря неровный, точки шотов заданы от высоты костра)."""
    from mcfilm import look as L
    fixed = []
    for f, loc, target, lens in keys:
        x, y, z = loc
        for t in TREES:                     # не ближе 2 м к оси ствола 2×2
            dx, dy = x - t[0], y - t[1]
            d = math.hypot(dx, dy)
            if d < 2.0 and z < t[2] + 6:
                k = 2.0 / max(d, 1e-3)
                x, y = t[0] + dx * k, t[1] + dy * k
        z = max(z, ground_max(x, y) + clearance)
        fixed.append((f, (x, y, z), target, lens))
    # промежутки между ключами: проверить середину пути
    out = [fixed[0]]
    for a, b in zip(fixed, fixed[1:]):
        mx, my = (a[1][0] + b[1][0]) / 2, (a[1][1] + b[1][1]) / 2
        mz = (a[1][2] + b[1][2]) / 2
        need = ground_max(mx, my) + clearance
        if mz < need and b[0] - a[0] >= 4:
            d = need - mz
            out[-1] = (a[0], (a[1][0], a[1][1], a[1][2] + d), a[2], a[3])
            b = (b[0], (b[1][0], b[1][1], b[1][2] + d), b[2], b[3])
        out.append(b)
    return L.camera_move(cam, out, **kw)


def camera(name, lens=30):
    from mcfilm import look as L
    c = L.camera(name, lens=lens)
    c.data.clip_end = 1500
    return c
