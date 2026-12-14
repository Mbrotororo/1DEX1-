"""Предметы в руке: картинка 16×16 (или 32×32) → объёмная модель из пикселей.

Как в игре: каждый непрозрачный пиксель — кубик, лицевые грани берут
картинку, боковые — цвет своего пикселя (ANIMATIONS.md, раздел 8).

    from mcfilm import items
    axe = items.build("diamond_axe")                  # из 01_weapons / 03_tools / 12_items_all
    items.hold(ch, axe, "R")                          # в правую руку
    items.hold(ch, sword, "L", tilt=60)               # в левую (зеркально)
"""

import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import paths, tex

ITEM_PX = 0.85 / 16 * 15 / 16      # пиксель предмета в руке (масштаб 0,85, как в игре)

# где кисть держит предмет: (x, y) в пикселях от левого верхнего угла 16×16
GRIPS = {
    "axe": (4.0, 12.0),
    "sword": (3.0, 13.0),
    "pickaxe": (4.0, 12.0),
    "shovel": (4.0, 12.0),
    "hoe": (4.0, 12.0),
    "default": (8.0, 8.0),
}

SEARCH = ("01_weapons", "03_tools", "02_pvp_items", "12_items_all")


def find(name):
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for d in SEARCH:
        p = os.path.join(paths.ASSETS, d, name if name.endswith(".png") else name + ".png")
        if os.path.exists(p):
            return p
    p = os.path.join(paths.FILM, "weapons", name if name.endswith(".png") else name + ".png")
    if os.path.exists(p):
        return p
    raise FileNotFoundError(name)


def _grip_for(name, size):
    for k, g in GRIPS.items():
        if k != "default" and k in name:
            return (g[0] * size / 16, g[1] * size / 16)
    return (size / 2, size / 2)


def build(name, *, thick=1.5, px=None, grip=None, collection=None, obj_name=None):
    """Собрать предмет. thick — толщина в пикселях (в игре 1, в кино солиднее 1,5)."""
    path = find(name)
    base = os.path.splitext(os.path.basename(path))[0]
    img = tex.image(path)
    arr = tex.pixels(img)                       # строка 0 — нижняя
    h, w = arr.shape[:2]
    size = max(w, h)
    px = px or ITEM_PX * 16 / size              # 32×32 — того же размера, но детальнее
    gx, gy = grip or _grip_for(base, size)
    gyu = h - gy                                 # grip в координатах «y вверх»
    solid = arr[..., 3] > 0.5
    t = thick / 2

    V, F, UV = [], [], []

    def quad(pts, uvs):
        i = len(V)
        V.extend(pts)
        UV.extend(uvs)
        F.append((i, i + 1, i + 2, i + 3))

    for j in range(h):           # j — строка снизу
        for i in range(w):
            if not solid[j, i]:
                continue
            x0, x1 = (i - gx) * px, (i + 1 - gx) * px
            y0, y1 = (j - gyu) * px, (j + 1 - gyu) * px
            u0, u1, v0, v1 = i / w, (i + 1) / w, j / h, (j + 1) / h
            uc, vc = (i + 0.5) / w, (j + 0.5) / h
            # лицо и тыл
            quad([(x0, y0, t * px), (x1, y0, t * px), (x1, y1, t * px), (x0, y1, t * px)],
                 [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            quad([(x1, y0, -t * px), (x0, y0, -t * px), (x0, y1, -t * px), (x1, y1, -t * px)],
                 [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])
            c = [(uc, vc)] * 4
            if i == 0 or not solid[j, i - 1]:
                quad([(x0, y1, -t * px), (x0, y0, -t * px), (x0, y0, t * px), (x0, y1, t * px)], c)
            if i == w - 1 or not solid[j, i + 1]:
                quad([(x1, y0, -t * px), (x1, y1, -t * px), (x1, y1, t * px), (x1, y0, t * px)], c)
            if j == 0 or not solid[j - 1, i]:
                quad([(x0, y0, -t * px), (x1, y0, -t * px), (x1, y0, t * px), (x0, y0, t * px)], c)
            if j == h - 1 or not solid[j + 1, i]:
                quad([(x1, y1, -t * px), (x0, y1, -t * px), (x0, y1, t * px), (x1, y1, t * px)], c)

    nm = obj_name or f"Item_{base}"
    me = bpy.data.meshes.new(nm)
    me.from_pydata(V, [], F)
    uvl = me.uv_layers.new(name="UVMap")
    # грани идут подряд по 4 вершины, поэтому петли совпадают с вершинами
    uvl.data.foreach_set("uv", np.array(UV, dtype=np.float32).ravel())
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(tex.material(f"item_{base}", img, alpha="CLIP", roughness=0.55,
                                     specular=0.35))
    ob = bpy.data.objects.new(nm, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def hold(ch, ob, side="R", *, tilt=40.0, twist=0.0, offset=(0.0, 0.0, 0.0), mirror=None):
    """Вложить предмет в руку персонажа.

    tilt — угол лезвия вверх от направления «вперёд из кулака» (градусы);
    twist — поворот вокруг рукояти; offset — сдвиг от центра кисти (px).
    В левой руке предмет зеркальный, как в игре."""
    from .character import PX
    rig = ch.rig
    bone = f"hand.{side}"
    th = np.radians(tilt)
    # оси кости: X — вбок (мир X), Y — вдоль руки к локтю, Z — вперёд
    d = Vector((0, np.sin(th), np.cos(th)))           # куда смотрит лезвие
    q = Vector((0, np.cos(th), -np.sin(th)))
    u = (d + q).normalized()                          # ось x картинки
    v = (d - q).normalized()                          # ось y картинки (вверх)
    n = u.cross(v)
    mirror = (side == "L") if mirror is None else mirror
    if mirror:
        n = -n
    rot = Matrix((u, v, n)).transposed().to_4x4()
    if twist:
        rot = Matrix.Rotation(np.radians(twist), 4, d) @ rot
    off = Matrix.Translation(Vector(offset) * PX)
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    want = rig.matrix_world @ pb.matrix @ off @ rot
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = want
    return ob
