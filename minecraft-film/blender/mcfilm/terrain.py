"""Горы из блоков: карта высот → меш с оригинальными текстурами.

Рельеф строится быстро (numpy), потому что гор много:
* ближняя зона — обычные блоки 1×1;
* дальние горы — ячейки 4×4 блока, но текстура повторяется на каждом
  блоке, поэтому издалека и в тумане они выглядят как обычные блоки.

Правила поверхности как в игре: трава на пологих местах (под ней 3 блока
земли, потом камень), голый камень, андезит и гравий на крутых склонах,
снег на вершинах выше линии снега.
"""

import math

import bpy
import numpy as np

from . import blocks

# ---------------------------------------------------------------------------
# Шум
# ---------------------------------------------------------------------------


def value_noise(x, y, seed, scale):
    """Гладкий шум 0..1 по сетке (x, y) с шагом scale."""
    rng = np.random.default_rng(seed)
    gx, gy = x / scale, y / scale
    x0, y0 = np.floor(gx).astype(np.int64), np.floor(gy).astype(np.int64)
    fx, fy = gx - x0, gy - y0
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    perm = rng.integers(0, 1 << 30, size=4096)

    def h(ix, iy):
        return (perm[(ix * 7919 + iy * 104729 + seed) % 4096] % 100000) / 100000.0

    a, b = h(x0, y0), h(x0 + 1, y0)
    c, d = h(x0, y0 + 1), h(x0 + 1, y0 + 1)
    return (a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy


def fbm(x, y, seed, scale, octaves=5, gain=0.5):
    total, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        total = total + amp * value_noise(x, y, seed + o * 31, scale / (2 ** o))
        norm += amp
        amp *= gain
    return total / norm


def ridged(x, y, seed, scale, octaves=5):
    """Острые хребты."""
    n = fbm(x, y, seed, scale, octaves)
    return 1.0 - np.abs(n * 2.0 - 1.0)


# ---------------------------------------------------------------------------
# Меш рельефа
# ---------------------------------------------------------------------------

SIDES = (  # направление соседа, нормаль-сторона
    ((1, 0), "+x"), ((-1, 0), "-x"), ((0, 1), "+y"), ((0, -1), "-y"),
)

# классы поверхности
GRASS, STONE, SNOW, GRAVEL, ANDESITE, PATH, SAND = range(7)
TOP_TEX = {GRASS: "grass_block", STONE: "stone", SNOW: "snow_block", GRAVEL: "gravel",
           ANDESITE: "andesite", PATH: "dirt_path", SAND: "coarse_dirt"}


def classify(H, slope, snow_line, rng_noise):
    """Как «ветреные холмы» в игре: на уступах трава, на обрывах камень,
    пятна андезита и гравия, наверху снег."""
    n = rng_noise
    cls = np.full(H.shape, GRASS, dtype=np.int8)
    stone = (slope >= 5) | ((slope >= 3) & (n > 0.55))
    cls[stone] = STONE
    cls[stone & (n > 0.7)] = ANDESITE
    cls[(slope == 2) & (n > 0.85)] = GRAVEL
    snow = H >= snow_line + (n - 0.5) * 12
    cls[snow] = SNOW
    return cls


BUILT = []      # (H, x0, y0, cell, объект, hole) — для проверки касаний


def build(H, cls, *, x0=0, y0=0, cell=1, name="Terrain", collection=None, floor=None,
          hole=None):
    """H — высоты (уровень верхнего блока), cls — класс поверхности на столбец.

    (x0, y0) — мировые координаты угла [0,0]; cell — размер ячейки в блоках.
    hole — маска столбцов, которые не строить (там ближняя зона).
    """
    ny, nx = H.shape
    mats = _materials()
    names = list(mats.keys())
    mindex = {n: i for i, n in enumerate(names)}
    V, UV, MI = [], [], []

    def add(quads, uvs, mname):
        if len(quads) == 0:
            return
        V.append(quads.reshape(-1, 3))
        UV.append(uvs.reshape(-1, 2))
        MI.append(np.full(len(quads), mindex[mname], dtype=np.int32))

    keep = np.ones_like(H, dtype=bool) if hole is None else ~hole
    jj, ii = np.nonzero(keep)
    hx = x0 + ii * cell
    hy = y0 + jj * cell
    top = H[jj, ii].astype(np.float64) + 1.0
    c = cls[jj, ii]

    # --- верхние грани ---
    for k, t in TOP_TEX.items():
        sel = c == k
        if not sel.any():
            continue
        X, Y, Z = hx[sel], hy[sel], top[sel]
        q = np.stack([np.stack([X, Y, Z], -1), np.stack([X + cell, Y, Z], -1),
                      np.stack([X + cell, Y + cell, Z], -1), np.stack([X, Y + cell, Z], -1)], 1)
        u = np.stack([np.stack([X, Y], -1), np.stack([X + cell, Y], -1),
                      np.stack([X + cell, Y + cell], -1), np.stack([X, Y + cell], -1)], 1)
        add(q, u, "top_" + t)

    # --- боковые грани ---
    Hp = np.pad(H, 1, mode="edge")
    if floor is not None:
        Hp[0, :] = Hp[-1, :] = Hp[:, 0] = Hp[:, -1] = floor
    for (dx, dy), f in SIDES:
        Hn = Hp[1 + dy:1 + dy + ny, 1 + dx:1 + dx + nx][jj, ii].astype(np.float64)
        Ht = H[jj, ii].astype(np.float64)
        expo = Ht - Hn
        sel = expo > 0
        if not sel.any():
            continue
        X, Y, Ht, Hn, cc = hx[sel], hy[sel], Ht[sel], Hn[sel], c[sel]
        # слои: [Ht, Ht+1] — бок верхнего блока; ниже 1 блок земли (у травы); дальше камень
        layers = []
        z_top = Ht + 1.0
        z_d0 = Ht
        z_dirt = np.where(cc == GRASS, Ht - 1.0, Ht)
        bottom = Hn + 1.0
        layers.append((np.maximum(z_d0, bottom), z_top, "d0"))
        layers.append((np.maximum(z_dirt, bottom), np.maximum(z_d0, bottom), "dirt"))
        layers.append((bottom, np.maximum(z_dirt, bottom), "stone"))
        for za, zb, kind in layers:
            ok = zb > za
            if not ok.any():
                continue
            Xs, Ys, za_, zb_, ck = X[ok], Y[ok], za[ok], zb[ok], cc[ok]
            if f == "+x":
                p0 = np.stack([Xs + cell, Ys, za_], -1); p1 = np.stack([Xs + cell, Ys + cell, za_], -1)
            elif f == "-x":
                p0 = np.stack([Xs, Ys + cell, za_], -1); p1 = np.stack([Xs, Ys, za_], -1)
            elif f == "+y":
                p0 = np.stack([Xs + cell, Ys + cell, za_], -1); p1 = np.stack([Xs, Ys + cell, za_], -1)
            else:
                p0 = np.stack([Xs, Ys, za_], -1); p1 = np.stack([Xs + cell, Ys, za_], -1)
            p2 = p1.copy(); p2[:, 2] = zb_
            p3 = p0.copy(); p3[:, 2] = zb_
            q = np.stack([p0, p1, p2, p3], 1)
            ua = (Xs if f in ("+y", "-y") else Ys)
            if f in ("-x", "+y"):
                ua = ua + cell
            sgn = 1 if f in ("+x", "-y") else -1
            u0, u1 = ua, ua + sgn * cell
            if kind == "d0":
                v0, v1 = np.zeros_like(za_), np.ones_like(za_)
            else:
                v0, v1 = za_, zb_
            uv = np.stack([np.stack([u0, v0], -1), np.stack([u1, v0], -1),
                           np.stack([u1, v1], -1), np.stack([u0, v1], -1)], 1)
            if kind == "d0":
                for k, t in TOP_TEX.items():
                    s2 = ck == k
                    if s2.any():
                        add(q[s2], uv[s2], "side_" + t)
            elif kind == "dirt":
                add(q, uv, "side_dirt")
            else:
                stone_like = np.where(ck == ANDESITE, 1, 0)
                for val, t in ((0, "side_stone"), (1, "side_andesite")):
                    s2 = stone_like == val
                    if s2.any():
                        add(q[s2], uv[s2], t)

    verts = np.concatenate(V).astype(np.float32)
    uvs = np.concatenate(UV).astype(np.float32)
    mi = np.concatenate(MI)
    nq = len(mi)
    me = bpy.data.meshes.new(name)
    me.vertices.add(nq * 4)
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(nq * 4)
    me.loops.foreach_set("vertex_index", np.arange(nq * 4, dtype=np.int32))
    me.polygons.add(nq)
    me.polygons.foreach_set("loop_start", np.arange(0, nq * 4, 4, dtype=np.int32))
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", uvs.ravel())
    for n in names:
        me.materials.append(mats[n])
    me.polygons.foreach_set("material_index", mi)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    BUILT.append((H, x0, y0, cell, ob, hole))
    (collection or bpy.context.scene.collection).objects.link(ob)
    print(f"[terrain] {name}: {nq} граней")
    return ob


def _materials():
    bm = blocks.block_material
    G = blocks.GRASS
    return {
        "top_grass_block": bm("grass_block_top", tint=G),
        "top_stone": bm("stone"), "top_snow_block": bm("snow"), "top_gravel": bm("gravel"),
        "top_andesite": bm("andesite"), "top_dirt_path": bm("dirt_path_top"),
        "top_coarse_dirt": bm("coarse_dirt"),
        "side_grass_block": bm("grass_block_side", tint=G, overlay="grass_block_side_overlay",
                               key="mc_grass_block_side_t"),
        "side_stone": bm("stone"), "side_snow_block": bm("grass_block_snow"),
        "side_gravel": bm("gravel"), "side_andesite": bm("andesite"),
        "side_dirt_path": bm("dirt_path_side"), "side_coarse_dirt": bm("coarse_dirt"),
        "side_dirt": bm("dirt"),
    }


def slope_of(H):
    Hp = np.pad(H, 1, mode="edge")
    d = np.zeros_like(H)
    ny, nx = H.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            d = np.maximum(d, np.abs(H - Hp[1 + dy:1 + dy + ny, 1 + dx:1 + dx + nx]))
    return d


def spruce(world, x, y, z, rng, height=None):
    """Ель как в игре: ствол и ярусы хвои."""
    h = height or rng.randint(7, 12)
    for k in range(h):
        world.set((x, y, z + k), "spruce_log")
    r = 1
    for k in range(h, 2, -1):
        zz = z + k
        rad = 0 if k == h else (1 if (h - k) % 2 == 1 else 2 + (h - k) // 5)
        rad = min(rad, 3)
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                if abs(dx) + abs(dy) <= rad + (1 if rad >= 2 else 0) and (dx or dy or k == h):
                    if world.get((x + dx, y + dy, zz)) is None:
                        world.set((x + dx, y + dy, zz), "spruce_leaves")
    world.set((x, y, z + h), "spruce_leaves")
    world.set((x, y, z + h + 1), "spruce_leaves")
