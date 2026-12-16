"""Главная локация фильма: замок Ордена на вершине горы, вокруг горы в тумане.

    from mcfilm import world
    info = world.build(seed=7)          # рельеф + замок + ели + вода + туман
    info["castle_z"]                    # высота двора замка

Ближняя зона (320×320 блоков) — обычные блоки. Дальние горы до 700 блоков
от замка — ячейки 4×4 блока с той же текстурой на каждом блоке; в тумане
не отличить. Туман лежит в долинах, вершины гор торчат над ним.
"""

import random

import bpy
import numpy as np

from . import blocks, castle, cloth, look, sfx, terrain, tex

CASTLE_Z = 92       # высота двора (первый ряд блоков замка)
NEAR = 160          # полуразмер ближней зоны в блоках
FAR = 720           # полуразмер дальней зоны
CELL = 4            # размер ячейки дальних гор
WATER_Z = 14        # уровень озёр в долинах
FOG_TOP = 56        # верх «моря тумана»: выше почти чисто
ROAD_SLOPE = 0.5    # дорога: блоков вниз на блок пути (шаг через блок)
ROAD_Y0 = -50       # где дорога начинается (конец подъёмного моста)
# хуки шотов: HMOD(X, Y, H) -> H' (numpy) — свой рельеф (скала над замком в
# сцене 7); NO_TREES — прямоугольники (x0, y0, x1, y1) или функции f(x, y) → bool,
# где ели не ставить
HMOD = None
NO_TREES = []
# поляны (cx, cy, r): ели в круге не строятся, но генератор тянет те же
# случайные числа — остальной лес стоит на тех же местах, что и без поляны
CLEARINGS = []


def _smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _heights(X, Y, seed, near=True):
    """Высота верхнего блока для мировых координат X, Y (numpy)."""
    cx, cy = 0.0, 2.0
    # площадка под замок: края неровные (замок с башнями занимает ±52 × ±46)
    n5 = terrain.fbm(X, Y, seed + 13, 18.0, 2)
    dx = np.maximum(np.abs(X - cx) - (54 + 9 * n5), 0)
    dy = np.maximum(np.abs(Y - cy) - (48 + 9 * n5), 0)
    d = np.hypot(dx, dy)
    r = np.hypot(X - cx, Y - cy)
    n1 = terrain.fbm(X, Y, seed, 48.0, 4)
    n2 = terrain.fbm(X, Y, seed + 5, 14.0, 3)
    n3 = terrain.fbm(X, Y, seed + 7, 26.0, 3)
    n4 = terrain.fbm(X, Y, seed + 9, 40.0, 2)
    # долина: местами ниже воды — озёра
    valley = 4 + 20 * n1
    # гора замка: скалы, уступы разной высоты, осыпи
    core = (CASTLE_Z - 1) - 1.1 * d ** 1.15 - 12 * n2 * _smoothstep(0, 10, d) \
        - 18 * n3 * _smoothstep(6, 45, d)
    step = 4 + 6 * n4
    terr = np.floor(core / step) * step + np.mod(core, step) * (0.25 + 0.5 * n2)
    core = np.where(d > 2, terr, core)
    # кольцо гор вокруг (поднимается от дна долины)
    ridge = terrain.ridged(X, Y, seed + 11, 140.0, 5)
    ring = valley + 105 * ridge ** 1.6 * _smoothstep(120, 270, r)
    if not near:
        big = terrain.ridged(X, Y, seed + 23, 320.0, 5)
        ring = np.maximum(ring, valley + 26 + 175 * big ** 1.8 * _smoothstep(270, 540, r))
    H = np.maximum(core, ring)
    # плоская площадка
    H = np.where(d <= 0, CASTLE_Z - 1, H)
    # дорога к воротам идёт по гребню-отрогу, спускаясь на юг
    road_h = (CASTLE_Z - 1) - np.maximum(ROAD_Y0 - Y, 0) * ROAD_SLOPE
    on_y = (Y < ROAD_Y0 + 4) & (road_h > valley - 2)
    spur = road_h - 1.6 * np.maximum(np.abs(X) - 5, 0) ** 1.15 - 6 * n2
    H = np.where(on_y, np.maximum(H, spur), H)
    road = on_y & (np.abs(X) <= 4) & (Y < ROAD_Y0) & (road_h > valley)
    H = np.where(road, road_h, H)
    if HMOD is not None:
        H = HMOD(X, Y, H)
    return np.floor(H).astype(np.int32), road


def ground(x, y, seed=7):
    """Высота верхнего блока в точке (x, y): для расстановки камер и героев."""
    near = abs(x) < NEAR and abs(y) < NEAR
    H, _ = _heights(np.array([float(x)]), np.array([float(y)]), seed, near=near)
    return int(H[0])


def build(seed=7, *, trees=True, far=True, collection=None, frames=(1, 2400),
          fog=True, fog_density=0.045, clouds=True, banners=True, castle_on=True,
          extra=None):
    """castle_on=False — та же долина без замка (Легенда: древние времена);
    extra(w) — дописать свои блоки в тот же мир до сборки меша."""
    rng = random.Random(seed)
    coll = collection or bpy.context.scene.collection
    # фон: ветер над горой (тихо, под музыкой)
    sfx.at(frames[0], "synth/wind", vol=0.1, flat=True, var=0.0,
           dur=min((frames[1] - frames[0] + 1) / 24 + 0.5, 60.0))

    # --- ближняя зона ---
    xs = np.arange(-NEAR, NEAR)
    X, Y = np.meshgrid(xs, xs)
    H, road = _heights(X.astype(float), Y.astype(float), seed, near=True)
    slope = terrain.slope_of(H)
    noise = terrain.fbm(X.astype(float), Y.astype(float), seed + 99, 9.0, 2)
    cls = terrain.classify(H, slope, 128, noise)
    cls[road & (np.abs(X) <= 2)] = terrain.PATH
    cls[road & (np.abs(X) > 2)] = terrain.GRAVEL

    # --- дальние горы ---
    if far:
        xf = np.arange(-FAR, FAR, CELL)
        XF, YF = np.meshgrid(xf, xf)
        HF, _ = _heights(XF.astype(float) + CELL / 2, YF.astype(float) + CELL / 2, seed,
                         near=False)
        hole = (np.abs(XF + CELL / 2) < NEAR) & (np.abs(YF + CELL / 2) < NEAR)
        sF = terrain.slope_of(HF) // CELL
        nF = terrain.fbm(XF.astype(float), YF.astype(float), seed + 99, 30.0, 2)
        cF = terrain.classify(HF, sF + (HF > 150), 128, nF)
        far_ob = terrain.build(HF, cF, x0=-FAR, y0=-FAR, cell=CELL, name="Terrain_Far",
                               collection=coll, hole=hole, floor=0)
        # дальние горы не отбрасывают тени: в тумане не видно, а считать в разы дольше
        if far_ob is not None:
            far_ob.visible_shadow = False

    # --- замок и ели ---
    w = blocks.World()
    if castle_on:
        castle.build_castle(w, CASTLE_Z, rng)
    if trees:
        placed = 0
        tries = 0
        while placed < 420 and tries < 20000:
            tries += 1
            x, y = rng.randint(-NEAR + 3, NEAR - 4), rng.randint(-NEAR + 3, NEAR - 4)
            j, i = y + NEAR, x + NEAR
            if cls[j, i] != terrain.GRASS or slope[j, i] > 1 or H[j, i] < WATER_Z:
                continue
            if abs(x) < 60 and -46 < y < 52:
                continue
            if road[j, i] or (abs(x) < 8 and y < -40):
                continue
            if any(r(x, y) if callable(r) else (r[0] <= x <= r[2] and r[1] <= y <= r[3])
                   for r in NO_TREES):
                continue
            if noise[j, i] < 0.42 and rng.random() < 0.7:
                continue
            clear = any((x - cx) ** 2 + (y - cy) ** 2 <= r * r for cx, cy, r in CLEARINGS)
            terrain.spruce(blocks.World() if clear else w, x, y, int(H[j, i]) + 1, rng)
            placed += 1
    if extra is not None:
        extra(w)
    # рельеф строится после замка: где блок замка стоит в той же клетке, что и
    # блок рельефа, остаётся один (иначе две грани в одной плоскости — мерцают)
    H_mesh = _merge_with_terrain(H, w)
    terrain.build(H_mesh, cls, x0=-NEAR, y0=-NEAR, cell=1, name="Terrain_Near",
                  collection=coll, floor=0)
    ob = w.build("Castle", collection=coll, frames=frames)
    if banners and castle_on:
        cloth.castle_banners(CASTLE_Z, castle.LAYOUT, frames=frames, collection=coll)

    # --- вода в низинах ---
    _water_plane(coll, frames)

    if fog:
        valley_fog(coll, density=fog_density)
    # облака теперь на небе (look.world, мягкие, как в шейдерах); кубические
    # облака из игры — только по просьбе: clouds="blocks"
    if clouds == "blocks":
        look.clouds(frames=frames)
    return dict(castle_z=CASTLE_Z, world=w, heights=H, castle_obj=ob)


def _merge_with_terrain(H, w):
    """Убирает двойные блоки там, где замок (дорожки двора, фундаменты башен,
    мост) стоит в клетках, которые уже занял рельеф.

    Столбец рельефа сплошной от дна до H. Если сверху столбца стоят полные блоки
    замка — рельеф опускается под них (замок перекрывает текстуру: дорожка
    видна, трава под ней — нет). Полные блоки замка ниже верха столбца целиком
    в рельефе — их убираем: снаружи не видно, а на открытом склоне их грань
    совпала бы с гранью рельефа. Возвращает высоты для меша рельефа."""
    Hm = H.copy()
    ny, nx = H.shape
    cols = {}
    for (x, y, z), (nm, _meta) in w.blocks.items():
        d = blocks.DEFS[nm]
        if d["kind"] != "cube" or not d["solid"]:
            continue
        i, j = x + NEAR, y + NEAR
        if 0 <= i < nx and 0 <= j < ny and z <= H[j, i]:
            cols.setdefault((j, i), set()).add(z)
    for (j, i), zs in cols.items():
        h = int(Hm[j, i])
        while h in zs:
            h -= 1
        Hm[j, i] = h
        for z in zs:
            if z <= h:
                w.set((i - NEAR, j - NEAR, z), None)
    return Hm


def _water_plane(coll, frames):
    m = blocks.block_material("water_still", alpha="BLEND", tint=blocks.WATER)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["Specular IOR Level"].default_value = 0.7
    me = bpy.data.meshes.new("Water")
    z = WATER_Z + 14 / 16
    s = FAR
    me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [-s, -s, s, -s, s, s, -s, s])
    me.materials.append(m)
    ob = bpy.data.objects.new("Water", me)
    coll.objects.link(ob)
    return ob


def valley_fog(coll, density=0.045, top=FOG_TOP, size=2 * FAR, haze=0.017, bands=0.55):
    """Туман в долинах: густой внизу, к высоте top сходит на нет.
    Вершины гор и замок стоят над туманом, дальние горы тонут в дымке."""
    me = bpy.data.meshes.new("ValleyFog")
    h = size / 2
    zt = 320.0          # выше самых высоких вершин: дымка ровная по всей высоте
    vs = [(x, y, z) for x in (-h, h) for y in (-h, h) for z in (-5.0, zt)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new("ValleyFog", me)
    coll.objects.link(ob)
    ob.visible_shadow = False
    mat = bpy.data.materials.new("ValleyFog")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")       # z: (top-28)..top → 1..0
    mr.inputs["From Min"].default_value = top - 28.0
    mr.inputs["From Max"].default_value = top
    mr.inputs["To Min"].default_value = 1.0
    # над морем тумана — воздушная дымка: дальние хребты светлеют и синеют
    mr.inputs["To Max"].default_value = haze
    mr.interpolation_type = "SMOOTHSTEP"

    def node(kind, **ins):
        n = nt.nodes.new(kind)
        for k, v in ins.items():
            n.inputs[k].default_value = v
        return n

    def math_(op, a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def ramp(v, a, b, lo=0.0, hi=1.0):
        n = node("ShaderNodeMapRange", **{"From Min": a, "From Max": b,
                                         "To Min": lo, "To Max": hi})
        n.interpolation_type = "SMOOTHSTEP"
        nt.links.new(v, n.inputs["Value"])
        return n.outputs[0]

    # рваные полосы тумана между дальними хребтами (высота 50–120, дальше 170 м)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    z = sep.outputs["Z"]
    cxy = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cxy.inputs["X"])
    nt.links.new(sep.outputs["Y"], cxy.inputs["Y"])
    vl = nt.nodes.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    nt.links.new(cxy.outputs[0], vl.inputs[0])
    rxy = vl.outputs["Value"]
    band = math_("MULTIPLY", ramp(z, 48, 72), ramp(z, 92, 124, 1.0, 0.0))
    nz = node("ShaderNodeTexNoise", Scale=0.0065, Detail=3.0, Roughness=0.55)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    patches = ramp(nz.outputs["Fac"], 0.46, 0.66)
    band = math_("MULTIPLY", band, patches)
    band = math_("MULTIPLY", band, ramp(rxy, 170, 300))
    band = math_("MULTIPLY", band, bands)
    total = math_("ADD", mr.outputs[0], band)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = density
    nt.links.new(z, mr.inputs["Value"])
    nt.links.new(total, mul.inputs[0])
    nt.links.new(mul.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.92, 0.9, 0.95, 1)
    vol.inputs["Anisotropy"].default_value = 0.5
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    me.materials.append(mat)
    return ob
