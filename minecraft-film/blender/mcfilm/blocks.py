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
          "blue_wool calcite soul_sand soul_soil cobbled_deepslate tuff "
          "deepslate_tiles polished_deepslate blackstone polished_blackstone_bricks "
          "packed_ice diorite granite terracotta blue_terracotta cyan_terracotta "
          "red_terracotta gray_terracotta red_wool yellow_wool black_wool gray_wool "
          "light_gray_wool brown_wool white_concrete rooted_dirt mud_bricks "
          "coal_ore iron_ore copper_ore redstone_block").split():
    _cube(n, n)
_cube("deepslate", top="deepslate_top", side="deepslate")
_cube("redstone_lamp_on", "redstone_lamp_on", emission=3.0)
_cube("snow_block", "snow")
_cube("grass_block_snow", top="snow", bottom="dirt", side="grass_block_snow")
_cube("lava", "lava_still", emission=6.0)

# полублоки и ступеньки: (имя, текстура верх/низ, текстура бок)
SHAPED = {
    "stone_brick": ("stone_bricks", "stone_bricks"),
    "cobblestone": ("cobblestone", "cobblestone"),
    "mossy_cobblestone": ("mossy_cobblestone", "mossy_cobblestone"),
    "spruce": ("spruce_planks", "spruce_planks"),
    "dark_oak": ("dark_oak_planks", "dark_oak_planks"),
    "oak": ("oak_planks", "oak_planks"),
    "deepslate_tile": ("deepslate_tiles", "deepslate_tiles"),
    "polished_blackstone_brick": ("polished_blackstone_bricks", "polished_blackstone_bricks"),
    "smooth_stone": ("smooth_stone", "smooth_stone_slab_side"),
    "andesite": ("andesite", "andesite"),
}
for base, (tt, st) in SHAPED.items():
    DEFS[base + "_slab"] = dict(kind="slab", top=tt, bottom=tt, side=st, alpha="OPAQUE",
                                tint=None, solid=False)
    DEFS[base + "_stairs"] = dict(kind="stairs", top=tt, bottom=tt, side=tt, alpha="OPAQUE",
                                  tint=None, solid=False)
DEFS["iron_bars"] = dict(kind="pane", side="iron_bars", alpha="CLIP", solid=False)
DEFS["glass_pane"] = dict(kind="pane", side="glass", alpha="CLIP", solid=False)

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
_cube("smoker_on", top="smoker_top", bottom="smoker_bottom", side="smoker_side",
      front="smoker_front_on")
_cube("pumpkin", top="pumpkin_top", side="pumpkin_side")
_cube("melon", top="melon_top", side="melon_side")
# только для prop(): торт, створка двери (своя развёртка через faces)
_cube("cake", top="cake_top", bottom="cake_bottom", side="cake_side")
_cube("spruce_door", "spruce_door_bottom", alpha="CLIP", solid=False)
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
# рельсы — плоская плитка на 1 px над полом; meta: "y" (вдоль Y) или "x";
# поворот: rail_corner — meta 0..3 (поворот на 90° против часовой)
for n, t, e in (("rail", "rail", 0.0), ("rail_corner", "rail_corner", 0.0),
                ("powered_rail", "powered_rail", 0.0),
                ("powered_rail_on", "powered_rail_on", 0.6)):
    DEFS[n] = dict(kind="rail", side=t, alpha="CLIP", emission=e, solid=False)
# столб забора (без перекладин) — опоры шахты
DEFS["oak_fence"] = dict(kind="post", side="oak_planks", alpha="OPAQUE", solid=False)
for n, t, tint in (("short_grass", "short_grass", GRASS), ("fern", "fern", GRASS),
                   ("dandelion", "dandelion", None), ("poppy", "poppy", None),
                   ("azure_bluet", "azure_bluet", None), ("oxeye_daisy", "oxeye_daisy", None),
                   ("cornflower", "cornflower", None),
                   ("tall_grass_bottom", "tall_grass_bottom", GRASS),
                   ("tall_grass_top", "tall_grass_top", GRASS)):
    DEFS[n] = dict(kind="cross", side=t, alpha="CLIP", tint=tint, solid=False)
DEFS["cobweb"] = dict(kind="cross", side="cobweb", alpha="CLIP", tint=None, solid=False)
# тёмный лес (сцена 3): грибы, сухие кусты, большой папоротник
for n, t, tint in (("brown_mushroom", "brown_mushroom", None),
                   ("red_mushroom", "red_mushroom", None),
                   ("dead_bush", "dead_bush", None),
                   ("large_fern_bottom", "large_fern_bottom", GRASS),
                   ("large_fern_top", "large_fern_top", GRASS)):
    DEFS[n] = dict(kind="cross", side=t, alpha="CLIP", tint=tint, solid=False)
# пламя костра (анимированная текстура из .mcmeta, светится)
DEFS["soul_campfire_fire"] = dict(kind="cross", side="soul_campfire_fire", alpha="CLIP",
                                  emission=3.5, tint=None, solid=False)
DEFS["campfire_fire"] = dict(kind="cross", side="campfire_fire", alpha="CLIP",
                             emission=6.0, tint=None, solid=False)
DEFS["soul_fire"] = dict(kind="cross", side="soul_fire_0", alpha="CLIP",
                         emission=6.0, tint=None, solid=False)
# обычный огонь (горящие крыши, стрелы)
DEFS["fire"] = dict(kind="cross", side="fire_0", alpha="CLIP", emission=2.2, tint=None,
                    solid=False)


# ---------------------------------------------------------------------------
# Материалы
# ---------------------------------------------------------------------------

_FRAMES = (1, 2400)  # диапазон кадров для анимированных текстур; ставит World.build
BUILT = []           # (World, объект) всех построенных миров — для проверки касаний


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
    if d["kind"] in ("slab", "stairs"):
        return {"top": block_material(d["top"]), "bottom": block_material(d["bottom"]),
                "side": block_material(d["side"])}
    if d["kind"] in ("torch", "lantern", "chain", "cross", "pane", "rail", "post"):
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
    if d["kind"] == "water":
        for m in res.values():   # вода блестит и отражает небо, как в шейдерах
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Roughness"].default_value = 0.04
            bsdf.inputs["Specular IOR Level"].default_value = 0.7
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
        self.sway = []     # 0..1 на вершину: насколько качается (листья, трава)
        self.mat_index = {}

    def mat(self, m):
        if m.name not in self.mat_index:
            self.mat_index[m.name] = (len(self.mat_index), m)
        return self.mat_index[m.name][0]

    def quad(self, pts, uvs, m, sway=(0.0, 0.0, 0.0, 0.0)):
        i = len(self.verts)
        self.verts.extend(pts)
        self.faces.append((i, i + 1, i + 2, i + 3))
        self.uvs.extend(uvs)
        self.mats.append(self.mat(m))
        self.sway.extend(sway)

    def build(self, name, collection=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        uv = me.uv_layers.new(name="UVMap")
        flat = [c for p in self.uvs for c in p]
        uv.data.foreach_set("uv", flat)
        for _, (_, m) in sorted(self.mat_index.items(), key=lambda kv: kv[1][0]):
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mats)
        if any(self.sway):
            at = me.attributes.new("sway", "FLOAT", "POINT")
            at.data.foreach_set("value", self.sway)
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


STAIR_DIR = {"n": (0, 1), "s": (0, -1), "e": (1, 0), "w": (-1, 0)}


def _shaped(mesh, origin, kind, meta, m):
    """Полублок (meta "bottom"/"top") или ступенька (meta "n"/"s"/"e"/"w",
    "_top" — перевёрнутая): высокая часть со стороны meta."""
    meta = meta or ("bottom" if kind == "slab" else "s")
    full = {f: (0, 0, 16, 16) for f in ("+x", "-x", "+y", "-y", "+z", "-z")}

    def uv_for(a, b):
        # боковины берут ряды текстуры по высоте коробки, как в игре
        r = {}
        for f in ("+x", "-x", "+y", "-y"):
            if f in ("+x", "-x"):
                u0, u1 = a[1], b[1]
            else:
                u0, u1 = a[0], b[0]
            r[f] = (u0, 16 - b[2], u1, 16 - a[2])
        r["+z"] = r["-z"] = (a[0], 16 - b[1], b[0], 16 - a[1])
        return r

    def box(a, b):
        uvs = uv_for(a, b)
        for f, mm in (("+z", m["top"]), ("-z", m["bottom"])):
            _box_px(mesh, origin, a, b, {f: uvs[f]}, mm, faces=(f,))
        _box_px(mesh, origin, a, b, {f: uvs[f] for f in ("+x", "-x", "+y", "-y")},
                m["side"], faces=("+x", "-x", "+y", "-y"))

    if kind == "slab":
        box((0, 0, 8), (16, 16, 16)) if meta == "top" else box((0, 0, 0), (16, 16, 8))
        return
    top = meta.endswith("_top")
    d = meta[0]
    lo_z, hi_z = (8, 16) if top else (0, 8)
    box((0, 0, lo_z), (16, 16, hi_z))
    sz0, sz1 = (0, 8) if top else (8, 16)
    dx, dy = STAIR_DIR[d]
    x0, x1 = (8, 16) if dx > 0 else (0, 8) if dx < 0 else (0, 16)
    y0, y1 = (8, 16) if dy > 0 else (0, 8) if dy < 0 else (0, 16)
    box((x0, y0, sz0), (x1, y1, sz1))


def prop(name, block, a=(0, 0, 0), b=(16, 16, 16), *, faces=None, collection=None):
    """Отдельный предмет из текстур блока (чурбан, половинка полена, ящик):
    коробка от a до b в пикселях блока, начало координат — в её центре.
    faces — замена текстуры для граней, напр. {"+x": "stripped_oak_log"} (срез)."""
    m = _materials_for(block)
    mesh = _Mesh()
    origin = tuple(-(a[i] + b[i]) / 32 for i in range(3))
    uvs = {}
    for f in ("+x", "-x", "+y", "-y"):
        u0, u1 = (a[1], b[1]) if f in ("+x", "-x") else (a[0], b[0])
        uvs[f] = (u0, 16 - b[2], u1, 16 - a[2])
    uvs["+z"] = uvs["-z"] = (a[0], 16 - b[1], b[0], 16 - a[1])
    for f in ("+x", "-x", "+y", "-y", "+z", "-z"):
        if faces and f in faces:
            mm = block_material(faces[f])
        else:
            # у факела, цепи, фонаря одна текстура на все грани
            mm = m.get("top", m["side"]) if f == "+z" else \
                m.get("bottom", m["side"]) if f == "-z" else m["side"]
        _box_px(mesh, origin, a, b, {f: uvs[f]}, mm, faces=(f,))
    return mesh.build(name, collection)


def _cross(mesh, origin, m, height=1.0, width_px=16.0, uv=(0, 0, 16, 16), sway=0.0):
    """Два скрещённых квадрата (цветы, трава, цепь)."""
    x, y, z = origin
    u0, v0, u1, v1 = uv
    uvq = ((u0 / 16, 1 - v1 / 16), (u1 / 16, 1 - v1 / 16),
           (u1 / 16, 1 - v0 / 16), (u0 / 16, 1 - v0 / 16))
    d = 0.5 - (width_px / 32.0) / math.sqrt(2)
    for (ax, ay), (bx, by) in (((d, d), (1 - d, 1 - d)), ((d, 1 - d), (1 - d, d))):
        mesh.quad(((x + ax, y + ay, z), (x + bx, y + by, z),
                   (x + bx, y + by, z + height), (x + ax, y + ay, z + height)), uvq, m,
                  sway=(0.0, 0.0, sway, sway))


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

    def _anchored(self, p, cache):
        """Угол листвы касается не-листвы (ствол, стена, земля): он не качается.

        Иначе качающаяся грань листвы наезжает на соседнюю грань ствола или
        стены в той же плоскости (верх ели — верх бревна) и мерцает полосой
        в пару сантиметров. Вес — по самому углу, а не по блоку: соседние блоки
        листвы двигают общий угол одинаково, без щелей.
        """
        key = (round(p[0]), round(p[1]), round(p[2]))
        r = cache.get(key)
        if r is None:
            cx, cy, cz = key
            r = False
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1):
                        nb = self.get((cx - i, cy - j, cz - k))
                        if nb is not None and not nb.endswith("_leaves") and \
                                DEFS[nb]["kind"] != "cross":
                            r = True
            cache[key] = r
        return r

    def build(self, name="World", collection=None, frames=(1, 2400), sway=True,
              lights=True):
        """Строит меш мира.

        sway   — листья и трава качаются на ветру (как в шейдерах);
        lights — у факелов и фонарей появляется настоящий тёплый свет.
        """
        global _FRAMES
        _FRAMES = frames
        solid, waving = _Mesh(), _Mesh()
        mats = {}
        glow = []
        anchor = {}
        for (x, y, z), (bn, meta) in self.blocks.items():
            d = DEFS[bn]
            if bn not in mats:
                mats[bn] = _materials_for(bn)
            m = mats[bn]
            k = d["kind"]
            leafy = bn.endswith("_leaves")
            mesh = waving if (leafy or k == "cross") and sway else solid
            if k in ("torch", "lantern") and lights:
                glow.append(((x + 0.5, y + 0.5, z + 0.6), bn))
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
                    sw = tuple(0.0 if self._anchored(q, anchor) else 0.6 for q in pts) \
                        if leafy else (0.0,) * 4
                    mesh.quad(pts, uv, m[slot_name], sway=sw)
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
            elif k == "rail":
                # плитка на высоте 1 px; поворот UV: "y"/0 — как в файле
                # (рельсы вдоль Y), "x"/1 — на 90°, 2, 3 — дальше
                rot = {"y": 0, "x": 1, None: 0}.get(meta, meta)
                uv = list(UV4)
                for _ in range(int(rot) % 4):
                    uv = uv[1:] + uv[:1]
                h = 1 / 16
                pts = [(x, y, z + h), (x + 1, y, z + h), (x + 1, y + 1, z + h),
                       (x, y + 1, z + h)]
                mesh.quad(pts, uv, m["side"])
            elif k == "post":
                uvs = {f: (6, 0, 10, 16) for f in ("+x", "-x", "+y", "-y")}
                uvs["+z"] = uvs["-z"] = (6, 6, 10, 10)
                _box_px(mesh, (x, y, z), (6, 6, 0), (10, 10, 16), uvs, m["side"])
            elif k in ("slab", "stairs"):
                _shaped(mesh, (x, y, z), k, meta, m)
            elif k == "pane":
                ax = meta or "x"
                uvs = {"-y": (0, 0, 16, 16), "+y": (0, 0, 16, 16)} if ax == "x" else \
                      {"-x": (0, 0, 16, 16), "+x": (0, 0, 16, 16)}
                a, b = ((0, 7.5, 0), (16, 8.5, 16)) if ax == "x" else ((7.5, 0, 0), (8.5, 16, 16))
                _box_px(mesh, (x, y, z), a, b, uvs, m["side"])
            elif k == "cross":
                top = 0.5 if bn == "tall_grass_bottom" else 1.0
                _cross(mesh, (x, y, z), m["side"], sway=top)
        ob = solid.build(name, collection)
        BUILT.append((self, ob))
        if waving.faces:
            wob = waving.build(name + "_Waving", collection)
            mod = wob.modifiers.new("Sway", "NODES")
            mod.node_group = sway_nodes()
            wob.parent = ob
        if glow:
            _block_lights(glow, ob, collection)
        return ob


LIGHT_COLORS = {
    "torch": (1.0, 0.62, 0.3), "lantern": (1.0, 0.66, 0.35),
    "soul_torch": (0.35, 0.8, 1.0), "soul_lantern": (0.35, 0.8, 1.0),
    "redstone_torch": (1.0, 0.15, 0.08),
}


def _block_lights(glow, parent, collection):
    """Тёплый свет от факелов и фонарей (в игре с шейдерами они светят)."""
    coll = collection or bpy.context.scene.collection
    for i, (p, bn) in enumerate(glow):
        ld = bpy.data.lights.new(f"{parent.name}_L{i}", "POINT")
        ld.color = LIGHT_COLORS.get(bn, (1.0, 0.65, 0.35))
        ld.energy = 45.0 if "torch" in bn else 60.0
        ld.shadow_soft_size = 0.15
        ld.use_soft_falloff = True
        # как в шейдерах Minecraft: свет блоков без теней (и фонарь не гасит
        # сам себя своей коробкой; на процессоре в разы быстрее)
        ld.use_shadow = False
        if hasattr(ld, "cutoff_distance"):
            ld.use_custom_distance = True
            ld.cutoff_distance = 14.0
        ob = bpy.data.objects.new(ld.name, ld)
        ob.location = p
        coll.objects.link(ob)
        ob.parent = parent


def sway_nodes():
    """Geometry Nodes: вершины с атрибутом sway качаются шумом во времени."""
    ng = bpy.data.node_groups.get("MC_Sway")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("MC_Sway", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n, L = ng.nodes, ng.links
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    sp = n.new("GeometryNodeSetPosition")
    pos = n.new("GeometryNodeInputPosition")
    t = n.new("GeometryNodeInputSceneTime")
    w = n.new("ShaderNodeMath")
    w.operation = "MULTIPLY"
    w.inputs[1].default_value = 0.55          # скорость ветра
    noise = n.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 1.0
    sub = n.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    amp = n.new("ShaderNodeVectorMath")
    amp.operation = "MULTIPLY"
    amp.inputs[1].default_value = (0.16, 0.16, 0.03)   # размах в блоках
    attr = n.new("GeometryNodeInputNamedAttribute")
    attr.data_type = "FLOAT"
    attr.inputs["Name"].default_value = "sway"
    sc = n.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    L.new(t.outputs["Seconds"], w.inputs[0])
    L.new(pos.outputs["Position"], noise.inputs["Vector"])
    L.new(w.outputs[0], noise.inputs["W"])
    L.new(noise.outputs["Color"], sub.inputs[0])
    L.new(sub.outputs[0], amp.inputs[0])
    L.new(amp.outputs[0], sc.inputs[0])
    L.new(attr.outputs["Attribute"], sc.inputs["Scale"])
    L.new(gi.outputs[0], sp.inputs["Geometry"])
    L.new(sc.outputs[0], sp.inputs["Offset"])
    L.new(sp.outputs[0], go.inputs[0])
    return ng


def column(world, x, y, z0, z1, name):
    world.fill((x, y, z0), (x, y, z1), name)
