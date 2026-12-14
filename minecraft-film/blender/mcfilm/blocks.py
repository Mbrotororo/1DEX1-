"""Мир из блоков с оригинальными текстурами Minecraft.

    w = World()
    w.fill((0, 0, 0), (31, 31, 0), "grass_block")
    w.box((4, 4, 1), (12, 12, 8), "stone_bricks", hollow=True)
    w.set((8, 8, 9), "lantern")
    obj = w.build("Castle")

Координаты Blender: блок (x, y, z) занимает куб [x, x+1] × [y, y+1] × [z, z+1],
Z вверх. Грани между двумя непрозрачными блоками не строятся (их не видно),
поэтому даже большой замок рендерится быстро.
"""

import math
import os

import bpy

from . import paths, tex

GRASS = "#91BD59"
FOLIAGE = "#77AB2F"
SPRUCE = "#619961"
WATER = "#3F76E4"

# ---------------------------------------------------------------------------
# Описание блоков
# ---------------------------------------------------------------------------

DEFS = {}


def _cube(name, all=None, *, top=None, bottom=None, side=None, front=None,
          alpha="OPAQUE", emission=0.0, tint=None, side_tint=None, kind="cube",
          solid=True, axis_tex=False):
    DEFS[name] = dict(
        top=top or all, bottom=bottom or top or all, side=side or all,
        front=front, alpha=alpha, emission=emission, tint=tint,
        side_tint=side_tint, kind=kind, solid=solid and alpha == "OPAQUE",
        axis=axis_tex)


for n in ("stone_bricks cracked_stone_bricks mossy_stone_bricks chiseled_stone_bricks "
          "cobblestone mossy_cobblestone stone andesite polished_andesite smooth_stone "
          "deepslate_bricks tuff_bricks bricks gravel dirt coarse_dirt moss_block "
          "spruce_planks dark_oak_planks oak_planks obsidian white_wool red_wool "
          "blue_wool calcite soul_sand soul_soil cobbled_deepslate tuff").split():
    _cube(n, n)

_cube("grass_block", top="grass_block_top", bottom="dirt", side="grass_block_side",
      tint=GRASS, side_tint=GRASS)
_cube("podzol", top="podzol_top", bottom="dirt", side="podzol_side")
_cube("dirt_path", top="dirt_path_top", bottom="dirt", side="dirt_path_side")
for wood in ("spruce", "dark_oak", "oak"):
    _cube(f"{wood}_log", top=f"{wood}_log_top", side=f"{wood}_log", axis_tex=True)
_cube("hay_block", top="hay_block_top", side="hay_block_side", axis_tex=True)
_cube("barrel", top="barrel_top", bottom="barrel_bottom", side="barrel_side")
_cube("crafting_table", top="crafting_table_top", bottom="oak_planks",
      side="crafting_table_side", front="crafting_table_front")
_cube("furnace", top="furnace_top", side="furnace_side", front="furnace_front")
_cube("furnace_on", top="furnace_top", side="furnace_side", front="furnace_front_on")
_cube("bookshelf", top="oak_planks", side="bookshelf")
_cube("tnt", top="tnt_top", bottom="tnt_bottom", side="tnt_side")
_cube("oak_leaves", "oak_leaves", alpha="CLIP", tint=FOLIAGE)
_cube("dark_oak_leaves", "dark_oak_leaves", alpha="CLIP", tint=FOLIAGE)
_cube("spruce_leaves", "spruce_leaves", alpha="CLIP", tint=SPRUCE)
_cube("glass", "glass", alpha="CLIP")
_cube("water", "water_still", alpha="BLEND", tint=WATER, kind="water")

# не кубы
for n, t, e in (("torch", "torch", 4.0), ("soul_torch", "soul_torch", 4.0),
                ("redstone_torch", "redstone_torch", 3.0)):
    DEFS[n] = dict(kind="torch", side=t, alpha="CLIP", emission=e, solid=False)
for n, t in (("lantern", "lantern"), ("soul_lantern", "soul_lantern")):
    DEFS[n] = dict(kind="lantern", side=t, alpha="CLIP", emission=3.5, solid=False)
DEFS["iron_chain"] = dict(kind="chain", side="iron_chain", alpha="CLIP", solid=False)
for n, t, tint in (("short_grass", "short_grass", GRASS), ("fern", "fern", GRASS),
                   ("dandelion", "dandelion", None), ("poppy", "poppy", None),
                   ("azure_bluet", "azure_bluet", None), ("oxeye_daisy", "oxeye_daisy", None),
                   ("cornflower", "cornflower", None),
                   ("tall_grass_bottom", "tall_grass_bottom", GRASS),
                   ("tall_grass_top", "tall_grass_top", GRASS)):
    DEFS[n] = dict(kind="cross", side=t, alpha="CLIP", tint=tint, solid=False)


# ---------------------------------------------------------------------------
# Материалы
# ---------------------------------------------------------------------------

_FRAMES = (1, 2400)  # диапазон кадров для анимированных текстур; ставит World.build


def _tex_path(name):
    return os.path.join(paths.BLOCKS, name + ".png")


def block_material(texname, *, alpha="OPAQUE", tint=None, overlay=None,
                   emission=0.0, key=None):
    key = key or ("mc_" + texname + ("_t" if tint else ""))
    mat = bpy.data.materials.get(key)
    if mat:
        return mat
    path = _tex_path(texname)
    if tint:
        img = tex.tinted(path, tint,
                         overlay=_tex_path(overlay) if overlay else None,
                         name=texname + "_tint")
    else:
        img = tex.image(path)
    meta = tex.mcmeta(path)
    animate = None
    if meta is not None:
        frames = meta.get("frames")
        if frames:
            frames = [f if isinstance(f, int) else f.get("index", 0) for f in frames]
        animate = (frames, meta.get("frametime", 1), _FRAMES[0], _FRAMES[1])
    return tex.material(key, img, alpha=alpha, emission=emission, animate=animate)


def _materials_for(name):
    d = DEFS[name]
    a, e = d["alpha"], d.get("emission", 0.0)
    if d["kind"] in ("torch", "lantern", "chain", "cross"):
        m = block_material(d["side"], alpha=a, tint=d.get("tint"), emission=e)
        return {"side": m}
    res = {
        "top": block_material(d["top"], alpha=a, tint=d["tint"], emission=e),
        "bottom": block_material(d["bottom"], alpha=a,
                                 tint=None if name == "grass_block" else d["tint"],
                                 emission=e),
    }
    if name == "grass_block":
        res["side"] = block_material("grass_block_side", tint=GRASS,
                                     overlay="grass_block_side_overlay",
                                     key="mc_grass_block_side_t")
    else:
        res["side"] = block_material(d["side"], alpha=a, tint=d["tint"], emission=e)
    if d.get("front"):
        res["front"] = block_material(d["front"], alpha=a, emission=e)
    return res


# ---------------------------------------------------------------------------
# Геометрия граней
# ---------------------------------------------------------------------------

# грань: (сосед, 4 угла BL BR TR TL снаружи, имя текстуры)
FACES = {
    "+x": ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), "side"),
    "-x": ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), "side"),
    "+y": ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), "side"),
    "-y": ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), "side"),
    "+z": ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), "top"),
    "-z": ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)), "bottom"),
}
UV4 = ((0, 0), (1, 0), (1, 1), (0, 1))
FACING = {"s": "-y", "n": "+y", "e": "+x", "w": "-x"}


class _Mesh:
    def __init__(self):
        self.verts, self.faces, self.uvs, self.mats = [], [], [], []
        self.mat_index = {}

    def mat(self, m):
        if m.name not in self.mat_index:
            self.mat_index[m.name] = (len(self.mat_index), m)
        return self.mat_index[m.name][0]

    def quad(self, pts, uvs, m):
        i = len(self.verts)
        self.verts.extend(pts)
        self.faces.append((i, i + 1, i + 2, i + 3))
        self.uvs.extend(uvs)
        self.mats.append(self.mat(m))

    def build(self, name, collection=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        uv = me.uv_layers.new(name="UVMap")
        flat = [c for p in self.uvs for c in p]
        uv.data.foreach_set("uv", flat)
        for _, (_, m) in sorted(self.mat_index.items(), key=lambda kv: kv[1][0]):
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mats)
        me.update()
        ob = bpy.data.objects.new(name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        return ob


def _box_px(mesh, origin, a, b, uvs, m, faces=("+x", "-x", "+y", "-y", "+z", "-z")):
    """Коробка в пикселях блока (0..16). uvs: грань -> (u0, v0, u1, v1) в px
    текстуры, v сверху вниз, как в файлах моделей Minecraft."""
    ox, oy, oz = origin
    s = 1 / 16
    for f in faces:
        if f not in uvs:
            continue
        _, corners, _ = FACES[f]
        pts = []
        for c in corners:
            pts.append((ox + (a[0] + c[0] * (b[0] - a[0])) * s,
                        oy + (a[1] + c[1] * (b[1] - a[1])) * s,
                        oz + (a[2] + c[2] * (b[2] - a[2])) * s))
        u0, v0, u1, v1 = uvs[f]
        uv = ((u0 / 16, 1 - v1 / 16), (u1 / 16, 1 - v1 / 16),
              (u1 / 16, 1 - v0 / 16), (u0 / 16, 1 - v0 / 16))
        mesh.quad(pts, uv, m)


def _cross(mesh, origin, m, height=1.0, width_px=16.0, uv=(0, 0, 16, 16)):
    """Два скрещённых квадрата (цветы, трава, цепь)."""
    x, y, z = origin
    u0, v0, u1, v1 = uv
    uvq = ((u0 / 16, 1 - v1 / 16), (u1 / 16, 1 - v1 / 16),
           (u1 / 16, 1 - v0 / 16), (u0 / 16, 1 - v0 / 16))
    d = 0.5 - (width_px / 32.0) / math.sqrt(2)
    for (ax, ay), (bx, by) in (((d, d), (1 - d, 1 - d)), ((d, 1 - d), (1 - d, d))):
        mesh.quad(((x + ax, y + ay, z), (x + bx, y + by, z),
                   (x + bx, y + by, z + height), (x + ax, y + ay, z + height)), uvq, m)


# ---------------------------------------------------------------------------
# Мир
# ---------------------------------------------------------------------------

class World:
    def __init__(self):
        self.blocks = {}   # (x, y, z) -> (name, meta)

    # --- заполнение --------------------------------------------------------
    def set(self, p, name, meta=None):
        if name is None:
            self.blocks.pop(tuple(p), None)
        else:
            if name not in DEFS:
                raise KeyError(f"нет такого блока: {name}")
            self.blocks[tuple(p)] = (name, meta)

    def get(self, p):
        b = self.blocks.get(tuple(p))
        return b[0] if b else None

    def fill(self, a, b, name, meta=None, *, only_air=False, chance=None, rng=None):
        (x0, x1), (y0, y1), (z0, z1) = (sorted((a[i], b[i])) for i in range(3))
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if only_air and (x, y, z) in self.blocks:
                        continue
                    if chance is not None and rng.random() > chance:
                        continue
                    n = name(x, y, z) if callable(name) else name
                    self.set((x, y, z), n, meta)

    def box(self, a, b, name, *, hollow=False, floor=True, roof=False, meta=None):
        """Стены коробки (hollow) или сплошной блок."""
        self.fill(a, b, name, meta)
        if hollow:
            (x0, x1), (y0, y1), (z0, z1) = (sorted((a[i], b[i])) for i in range(3))
            zi0 = z0 + (1 if floor else 0)
            zi1 = z1 - (1 if roof else 0)
            if x1 - x0 >= 2 and y1 - y0 >= 2 and zi1 >= zi0:
                self.fill((x0 + 1, y0 + 1, zi0), (x1 - 1, y1 - 1, zi1), None)

    def clear(self, a, b):
        self.fill(a, b, None)

    # --- построение меша ---------------------------------------------------
    def _hides(self, me, other):
        """Закрывает ли соседний блок грань текущего."""
        if other is None:
            return False
        dm, do = DEFS[me], DEFS[other]
        if do["kind"] not in ("cube", "water"):
            return False
        if do["solid"]:
            return dm["kind"] == "cube" or dm["kind"] == "water"
        return other == me  # листья с листьями, стекло со стеклом, вода с водой

    def build(self, name="World", collection=None, frames=(1, 2400)):
        global _FRAMES
        _FRAMES = frames
        mesh = _Mesh()
        mats = {}
        for (x, y, z), (bn, meta) in self.blocks.items():
            d = DEFS[bn]
            if bn not in mats:
                mats[bn] = _materials_for(bn)
            m = mats[bn]
            k = d["kind"]
            if k == "cube" or k == "water":
                top_h = 14 / 16 if k == "water" else 1.0
                for f, (n, corners, slot) in FACES.items():
                    nb = self.get((x + n[0], y + n[1], z + n[2]))
                    if self._hides(bn, nb):
                        continue
                    if k == "water" and f == "+z" and nb == "water":
                        continue
                    slot_name = slot
                    if d.get("front") and meta and FACING.get(meta) == f:
                        slot_name = "front"
                    uv = UV4
                    if d.get("axis") and meta in ("x", "y"):
                        ax = meta
                        if (ax == "x" and f in ("+x", "-x")) or (ax == "y" and f in ("+y", "-y")):
                            slot_name = "top"
                        else:
                            slot_name = "side"
                            uv = ((1, 0), (1, 1), (0, 1), (0, 0))  # повернуть на 90°
                    pts = [(x + c[0], y + c[1], z + c[2] * top_h) for c in corners]
                    if k == "water" and f in ("+x", "-x", "+y", "-y"):
                        uv = ((0, 0), (1, 0), (1, top_h), (0, top_h))
                    mesh.quad(pts, uv, m[slot_name])
            elif k == "torch":
                uvs = {f: (7, 6, 9, 16) for f in ("+x", "-x", "+y", "-y")}
                uvs["+z"] = (7, 6, 9, 8)
                uvs["-z"] = (7, 14, 9, 16)
                _box_px(mesh, (x, y, z), (7, 7, 0), (9, 9, 10), uvs, m["side"])
            elif k == "lantern":
                hang = meta == "hang"
                z0 = 1 if hang else 0
                uvs = {f: (0, 2, 6, 9) for f in ("+x", "-x", "+y", "-y")}
                uvs["+z"] = uvs["-z"] = (0, 9, 6, 15)
                _box_px(mesh, (x, y, z), (5, 5, z0), (11, 11, z0 + 7), uvs, m["side"])
                uvs2 = {f: (1, 0, 5, 2) for f in ("+x", "-x", "+y", "-y")}
                uvs2["+z"] = uvs2["-z"] = (1, 10, 5, 14)
                _box_px(mesh, (x, y, z), (6, 6, z0 + 7), (10, 10, z0 + 9), uvs2, m["side"])
            elif k == "chain":
                _cross(mesh, (x, y, z), m["side"], width_px=3, uv=(0, 0, 3, 16))
            elif k == "cross":
                _cross(mesh, (x, y, z), m["side"])
        ob = mesh.build(name, collection)
        for p in ob.data.polygons:
            p.use_smooth = False
        return ob


def column(world, x, y, z0, z1, name):
    world.fill((x, y, z0), (x, y, z1), name)
