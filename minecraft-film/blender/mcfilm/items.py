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
    "spear": (11.0, 11.0),          # для 16×16; у *_in_hand 32×32 — (22, 22)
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


_CUSTOM = None


def custom(base):
    """Кастомное оружие (weapons/grips.json от tools/make_weapons.py): хват и
    размер пикселя по умолчанию; None — обычный предмет игры."""
    global _CUSTOM
    if _CUSTOM is None:
        import json
        p = os.path.join(paths.FILM, "weapons", "grips.json")
        _CUSTOM = json.load(open(p)) if os.path.exists(p) else {}
    return _CUSTOM.get(base)


def _grip_for(name, size):
    for k, g in GRIPS.items():
        if k != "default" and k in name:
            return (g[0] * size / 16, g[1] * size / 16)
    return (size / 2, size / 2)


def build(name, *, thick=1.5, px=None, grip=None, collection=None, obj_name=None,
          flip_x=None):
    """Собрать предмет. thick — толщина в пикселях (в игре 1, в кино солиднее 1,5).
    flip_x — отразить картинку (у копий остриё слева вверху, а hold() ждёт справа);
    по умолчанию включается само для *_spear*."""
    path = find(name)
    base = os.path.splitext(os.path.basename(path))[0]
    img = tex.image(path)
    arr = tex.pixels(img)                       # строка 0 — нижняя
    h, w = arr.shape[:2]
    size = max(w, h)
    cu = custom(base)
    px = px or (cu and cu.get("px")) or ITEM_PX * 16 / size   # 32×32 — того же размера
    gx, gy = grip or (cu and cu["grip"]) or _grip_for(base, size)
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

    if flip_x is None:
        flip_x = "spear" in base and not cu     # у своих спрайтов остриё уже справа
    if flip_x:
        # поворот на 180° вокруг вертикали: спереди видна зеркальная картинка,
        # грани не выворачиваются
        V = [(-x, y, -z) for x, y, z in V]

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


# наклон лезвия в кулаке по умолчанию (°): при 40° гарда меча и топорище уходят
# вдоль предплечья в локоть (проверка ItemCheck), при этих — нет
TILT = {"sword": 15.0, "axe": 20.0, "pickaxe": 20.0, "shovel": 20.0, "hoe": 20.0}


def hold(ch, ob, side="R", *, tilt=None, twist=0.0, offset=(0.0, 0.0, 0.0), mirror=None):
    """Вложить предмет в руку персонажа.

    tilt — угол лезвия вверх от направления «вперёд из кулака» (градусы;
    по умолчанию — из TILT по типу предмета, иначе 40);
    twist — поворот вокруг рукояти; offset — сдвиг от центра кисти (px).
    В левой руке предмет зеркальный, как в игре."""
    from .character import PX
    if tilt is None:
        nm = ob.name.lower() + " " + " ".join(m.name for m in ob.data.materials if m)
        # «pickaxe» раньше «axe»: иначе кирка взяла бы наклон топора по подстроке
        tilt = next((TILT[k] for k in ("pickaxe", "sword", "axe", "shovel", "hoe") if k in nm), 40.0)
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
    ob["grip_tilt"] = float(tilt)          # fidget: те же положения для меча и топора
    # где рукоять в осях кисти: проверка «в кулаке» (check_contacts) следит,
    # чтобы она оттуда не уходила — оружие не «левитирует» рядом с рукой
    ob["grip_off"] = [float(c) * PX for c in offset]
    return ob


def attach(ob, rig, bone, loc, rot=(0.0, 0.0, 0.0)):
    """Прикрепить предмет к кости (клюв курицы, пояс, спина).

    loc (м) и rot (градусы, XYZ) — где предмет у персонажа/моба в покое,
    в осях самого объекта-арматуры (лицом к −Y). Вызывать ДО ключей анимации:
    кость должна стоять в позе покоя."""
    from mathutils import Euler
    bpy.context.view_layer.update()
    # масштаб предмета сохраняется (TNT 0,33, яйцо 0,5): без него matrix_world
    # сбрасывал размер в 1 — блоки связки вырастали и входили друг в друга
    sc = ob.matrix_world.to_scale()
    want = rig.matrix_world @ Matrix.Translation(Vector(loc)) @ \
        Euler([np.radians(a) for a in rot], "XYZ").to_matrix().to_4x4() @ \
        Matrix.Diagonal((sc.x, sc.y, sc.z, 1.0))
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = want
    if bone.startswith("hand."):
        # где рукоять в осях кисти: по ней проверка «в кулаке» (check_contacts)
        ob["grip_off"] = list(rig.data.bones[bone].matrix_local.inverted() @ Vector(loc))
    return ob


# Предмет за спиной: (масштаб, угол в плоскости спины °, x, y, z) — подобрано
# перебором (blender/tools/backfit): ни в одной позе из стресс-теста (голова
# вверх-вниз-вбок до 75°, бег, прыжок, приседание, смех, руки вверх и назад)
# предмет не входит ни в голову, ни в руки, ни в ноги. Топор полного размера
# такого места на спине не имеет — поэтому за спиной он 0,75 от размера в руке.
BACK = {
    "axe": (0.75, 90.0, 0.15, 0.21, 0.85),
    # лук лежит плашмя вдоль спины (плоскость спрайта = плоскость спины)
    "bow": (0.65, 90.0, 0.0, 0.21, 0.95),
}


def on_back(ch, ob, kind="axe", *, spec=None):
    """Повесить предмет на спину (кость chest) так, чтобы он не проходил сквозь
    голову и руки ни в одной позе. Вызывать ДО ключей анимации."""
    from mathutils import Euler
    sc_, gamma, x, y, z = spec or BACK[kind]
    rig = ch.rig if hasattr(ch, "rig") else ch
    bpy.context.view_layer.update()
    want = (rig.matrix_world @ Matrix.Translation(Vector((x, y, z))) @
            Euler((np.radians(90.0), np.radians(-gamma), 0.0), "XYZ").to_matrix().to_4x4() @
            Matrix.Diagonal((sc_, sc_, sc_, 1.0)))
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = "chest"
    bpy.context.view_layer.update()
    ob.matrix_world = want
    return ob


SHIELD_PX = 0.9 / 22          # щит 0,9 м в высоту (в игре от 3-го лица примерно так)


def shield(name="Shield", texture="shield_base_nopattern.png", collection=None, px=SHIELD_PX):
    """Щит как в игре: пластина 12×22×1 и ручка 2×6×6 (развёртка ShieldModel).

    Собран «в руке»: ручка в начале координат, пластина впереди (−Y), длинная
    сторона по Z. Вешать items.attach(sh, ch.rig, "hand.L", кисть_в_покое)."""
    from .character import _Acc, _box
    path = os.path.join(paths.ASSETS, "01_weapons", "3d", "shield", texture)
    m = tex.material(f"item_{os.path.basename(texture)[:-4]}", tex.image(path), alpha="CLIP",
                     roughness=0.6, specular=0.3)
    acc = _Acc()
    _box(acc, m, (-6, -4, -11), (6, -3, 11), (0, 0), (12, 22, 1), "shield", scale=px)
    _box(acc, m, (-1, -3, -3), (1, 3, 3), (26, 0), (2, 6, 6), "shield", scale=px)
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(acc.v, [], acc.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for p in acc.uv for c in p])
    for mm in acc.mats:
        me.materials.append(mm)
    me.polygons.foreach_set("material_index", acc.mi)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def hold_shield(ch, ob, side="L"):
    """Щит в руку: ручка в кулаке, пластина перед рукой и смотрит вперёд.
    Длинная сторона идёт вдоль предплечья: при опущенной руке щит стоит
    вертикально; для блока поднимите предплечье вверх (поза block)."""
    from .character import PX
    sx = 1 if side == "L" else -1
    # ручка чуть снаружи и впереди кулака, пластина развёрнута на 20° внутренним
    # краем вперёд: так щит не входит в грудь, ноги и своё плечо ни в одной позе
    # и ни на одном переходе между ними (подбор dbg/shieldprobe2: стойка, ходьба,
    # блок, удар щитом, прогиб, переходы рука вниз ↔ щит у груди)
    hand = (sx * 9 * PX, -3.0 * PX, 13 * PX)
    return attach(ob, ch.rig, f"hand.{side}", hand, (0, 0, sx * 20))


def regrip(ob, frame, angle, interp="BEZIER"):
    """Перехватить предмет в кулаке: повернуть его вокруг оси кисти (вбок) на
    angle градусов от исходного хвата (tilt в hold() уменьшается на angle).
    Ключи кватернионом; исходный поворот запоминается при первом вызове.
    Пример: трезубец «посохом» (tilt 48) → остриём вдоль поднятой руки: angle 134."""
    from mathutils import Quaternion
    if "_grip_q" not in ob:
        ob.rotation_mode = "QUATERNION"
        ob["_grip_q"] = list(ob.rotation_quaternion)
    q0 = Quaternion(ob["_grip_q"])
    q = Quaternion((1.0, 0.0, 0.0), np.radians(angle)) @ q0
    ob.rotation_quaternion = q
    ob.keyframe_insert("rotation_quaternion", frame=frame)
    from . import tex
    for fc in tex.fcurves(ob):
        if fc.data_path == "rotation_quaternion":
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == int(frame):
                    kp.interpolation = interp
