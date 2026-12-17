"""Кровь как в Minecraft-анимациях: пиксельные кубики с физикой и пятна.

* spurt()  — брызги из раны: кубики летят по баллистике, падают на настоящие
  блоки и землю (mcfilm.solid), отскакивают, ложатся и «впитываются» —
  на их месте остаётся пиксельное пятно (на полу и на стенах);
* drip()   — капли из раны, пока персонаж идёт/лежит (точку даёт функция);
* pool()   — лужа под телом растёт;
* hurt()   — красная вспышка урона как в игре (весь персонаж краснеет
  на ~0,4 с; работает и на общих материалах брони: через свойство объекта);
* splat_image() — картинка пятна (пиксельная, 16×16, разные формы).

Кубики — отдельные объекты с одной общей сеткой; ключи ставятся пачкой
(foreach_set), так что сотни частиц собираются быстро.
"""

import math
import random

import bpy
import numpy as np

from . import tex
from .solid import Solid

FPS = 24
G = 9.81
RED = [(0.42, 0.015, 0.02), (0.55, 0.03, 0.03), (0.33, 0.01, 0.015), (0.62, 0.05, 0.04)]
_STAINS = []       # [(точка, нормаль, радиус, «этаж»)] — все пятна шота (stain)
STAIN_STEP = 0.0012  # м между «этажами»: ближе 1 мм EEVEE мерцает издалека
DARK = [(0.20, 0.10, 0.05), (0.15, 0.08, 0.04)]          # «зомби»: тёмная, бурая


# ---------------------------------------------------------------------------
# Материалы, сетки, картинки
# ---------------------------------------------------------------------------

def _cube_mesh():
    me = bpy.data.meshes.get("blood_cube")
    if me:
        return me
    h = 0.5
    v = [(x, y, z) for x in (-h, h) for y in (-h, h) for z in (-h, h)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("blood_cube")
    me.from_pydata(v, [], f)
    me.update()
    return me


def _mats(palette, key):
    out = []
    for i, c in enumerate(palette):
        m = tex.flat(f"blood_{key}_{i}", c, roughness=0.35)
        out.append(m)
    return out


def splat_image(seed, size=16, palette=RED, drops=True):
    """Пиксельное пятно: клякса из «капель» + брызги вокруг. Возвращает Image."""
    name = f"blood_splat_{size}_{seed}_{palette[0][0]:.2f}"
    img = bpy.data.images.get(name)
    if img:
        return img
    rnd = random.Random(seed)
    a = np.zeros((size, size, 4), dtype=np.float32)
    c = size / 2 - 0.5
    blobs = [(c + rnd.uniform(-1.5, 1.5), c + rnd.uniform(-1.5, 1.5),
              rnd.uniform(size * 0.17, size * 0.27))]
    for _ in range(rnd.randint(2, 5)):
        ang = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(size * 0.12, size * 0.3)
        blobs.append((c + d * math.cos(ang), c + d * math.sin(ang),
                      rnd.uniform(size * 0.07, size * 0.15)))
    for j in range(size):
        for i in range(size):
            inside = any((i - bx) ** 2 + (j - by) ** 2 <= r * r for bx, by, r in blobs)
            if inside:
                col = palette[rnd.randrange(len(palette))]
                k = rnd.uniform(0.85, 1.1)
                a[j, i] = (col[0] * k, col[1] * k, col[2] * k, 1.0)
    if drops:
        for _ in range(rnd.randint(3, 7)):
            ang = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(size * 0.32, size * 0.48)
            i, j = int(round(c + d * math.cos(ang))), int(round(c + d * math.sin(ang)))
            if 0 <= i < size and 0 <= j < size:
                col = palette[rnd.randrange(len(palette))]
                a[j, i] = (*col, 1.0)
    return tex.new_image(name, a)


def _splat_mat(seed, palette, key):
    name = f"blood_splat_{key}_{seed}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = tex.material(name, splat_image(seed, palette=palette), alpha="CLIP", roughness=0.3,
                     specular=0.5)
    return m


def _coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


# ---------------------------------------------------------------------------
# Ключи пачкой
# ---------------------------------------------------------------------------

def _key_array(ob, path, idx, frames, values, interp="LINEAR"):
    if ob.animation_data is None:
        ob.animation_data_create()
    if ob.animation_data.action is None:
        ob.animation_data.action = bpy.data.actions.new(f"{ob.name}_act")
    fc = None
    for f in tex.fcurves(ob):
        if f.data_path == path and f.array_index == idx:
            fc = f
    if fc is None:
        ob.keyframe_insert(path, index=idx, frame=float(frames[0]))
        for f in tex.fcurves(ob):
            if f.data_path == path and f.array_index == idx:
                fc = f
        fc.keyframe_points.clear()
    n = len(frames)
    fc.keyframe_points.add(n)
    co = np.empty(n * 2, dtype=np.float32)
    co[0::2] = frames
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    ip = {"LINEAR": 1, "CONSTANT": 0, "BEZIER": 2}[interp]
    fc.keyframe_points.foreach_set("interpolation", [ip] * n)
    fc.update()


# ---------------------------------------------------------------------------
# Физика
# ---------------------------------------------------------------------------

class _World:
    def __init__(self, floor=None):
        self.s = Solid()
        self.floor = floor

    def hit(self, x, y, z):
        if self.floor is not None and z < self.floor:
            return True
        return self.s.at(x, y, z) is not None


def _simulate(w, p, v, half, f_birth, f_max, rnd, *, bounce=0.18, sub=4):
    """Полёт кубика. Возвращает (кадры, позиции (n,3), кадр приземления или None,
    нормаль поверхности, точка касания)."""
    dt = 1.0 / FPS / sub
    p = np.array(p, float)
    v = np.array(v, float)
    frames, pos = [], []
    land = None
    normal = None
    contact = None
    resting = False
    f = f_birth
    while f <= f_max:
        frames.append(f)
        pos.append(p.copy())
        if resting:
            f += 1
            continue
        for _ in range(sub):
            v[2] -= G * dt
            v *= (1.0 - 0.15 * dt)                     # сопротивление воздуха
            q = p + v * dt
            if w.hit(q[0], q[1], q[2] - half):
                # что задели: пол (сверху) или стену (сбоку)
                if w.hit(p[0], p[1], q[2] - half) and v[2] < 0:
                    # пол: найти верх
                    lo, hi = q[2] - half, p[2] - half
                    for _k in range(10):
                        mid = (lo + hi) / 2
                        if w.hit(q[0], q[1], mid):
                            lo = mid
                        else:
                            hi = mid
                    q[2] = hi + half
                    if land is None:
                        land, normal, contact = f, (0, 0, 1), (q[0], q[1], hi)
                    if abs(v[2]) < 1.2:
                        v[:] = 0
                        resting = True
                    else:
                        v[2] = -v[2] * bounce
                        v[0] *= 0.45
                        v[1] *= 0.45
                else:
                    # стена: отражаем по горизонтали
                    hx = w.hit(q[0], p[1], p[2] - half)
                    hy = w.hit(p[0], q[1], p[2] - half)
                    if land is None and (hx or hy):
                        nx = -math.copysign(1, v[0]) if hx else 0
                        ny = -math.copysign(1, v[1]) if hy else 0
                        land, normal = f, (nx, ny, 0)
                        contact = (p[0] - nx * half, p[1] - ny * half, p[2])
                    if hx:
                        v[0] = -v[0] * 0.15
                    if hy:
                        v[1] = -v[1] * 0.15
                    v[2] *= 0.6
                    q = p + v * dt
                    if w.hit(q[0], q[1], q[2] - half):
                        q = p.copy()
            p = q
            if resting:
                break
        f += 1
    return frames, np.array(pos), land, normal, contact


# ---------------------------------------------------------------------------
# Публичные функции
# ---------------------------------------------------------------------------

def spurt(name, origin, frame, direction=(0.0, 0.0, 1.0), *, count=28, speed=(2.0, 5.0),
          spread=38.0, size=(0.04, 0.085), life=2.6, seed=0, palette=None, stains=True,
          stain_size=(0.22, 0.55), floor=None, soak=14, collection=None, inherit=(0, 0, 0),
          stagger=3):
    """Брызги из раны в момент удара.

    origin — точка раны (м), direction — куда бьёт струя (по удару), spread —
    разброс (градусы), life — сколько секунд считать полёт, soak — за сколько
    кадров лёгший кубик «впитывается» в пятно. inherit — скорость раны (м/с),
    stagger — брызги вылетают не все в один кадр. Возвращает список объектов."""
    rnd = random.Random(seed)
    palette = palette or RED
    coll = collection or _coll("Blood")
    me = _cube_mesh()
    mats = _mats(palette, "r" if palette is RED else "d")
    w = _World(floor)
    d = np.array(direction, float)
    d /= (np.linalg.norm(d) or 1.0)
    # базис вокруг направления
    t1 = np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.95 else np.cross(d, (1, 0, 0))
    t1 /= np.linalg.norm(t1)
    t2 = np.cross(d, t1)
    out = []
    f_max = frame + int(life * FPS)
    for k in range(count):
        th = math.radians(spread) * math.sqrt(rnd.random())
        ph = rnd.uniform(0, 2 * math.pi)
        dirk = d * math.cos(th) + (t1 * math.cos(ph) + t2 * math.sin(ph)) * math.sin(th)
        sp = rnd.uniform(*speed)
        v = dirk * sp + np.array(inherit, float)
        s = rnd.uniform(*size)
        fb = frame + (rnd.randint(0, stagger) if stagger else 0)
        p0 = np.array(origin, float) + dirk * rnd.uniform(0.0, 0.06)
        frames, pos, land, normal, contact = _simulate(w, p0, v, s / 2, fb, f_max, rnd)
        ob = bpy.data.objects.new(f"{name}_{k:03d}", me)
        coll.objects.link(ob)
        _set_obj_mat(ob, mats[rnd.randrange(len(mats))])      # сетка общая, цвет свой
        ob.rotation_euler = (0, 0, rnd.uniform(0, math.pi / 2))
        fr = np.array(frames, float)
        for i in range(3):
            _key_array(ob, "location", i, fr, pos[:, i])
        # масштаб: 0 до рождения, s в полёте, «впитывается» после посадки
        sf = [fb - 1, fb]
        sv = [0.0, s]
        if land is not None:
            sf += [land + 2, land + 2 + soak]
            sv += [s, 0.0]
        else:
            sf += [f_max - 1, f_max]
            sv += [s, 0.0]
        for i in range(3):
            _key_array(ob, "scale", i, np.array(sf, float), np.array(sv, float))
        out.append(ob)
        if stains and land is not None:
            stain(f"{name}_st{k:03d}", contact, normal, land,
                  size=rnd.uniform(*stain_size) * (s / max(size)), seed=rnd.randrange(10 ** 6),
                  palette=palette, grow=soak, collection=coll)
    return out


def _set_obj_mat(ob, mat):
    """Материал на объект, сетка общая (слот с link='OBJECT')."""
    me = ob.data
    if len(me.materials) == 0:
        me.materials.append(mat)
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = mat


def stain(name, point, normal, frame, *, size=0.35, seed=0, palette=None, grow=10,
          collection=None, px=None):
    """Пиксельное пятно на поверхности (пол — normal (0,0,1), стена — горизонтальная
    нормаль). Появляется в кадре frame и за grow кадров растёт до размера size.
    Размер кратен пикселю блока (1/16 м), поворот — на 90°: пиксели пятна идут
    по сетке пикселей блока, не наискось."""
    palette = palette or RED
    rnd = random.Random(seed)
    coll = collection or _coll("Blood")
    px = px or 1.0 / 16.0
    size = max(4, round(size / px)) * px
    me = bpy.data.meshes.new(name)
    h = 0.5
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(_splat_mat(seed % 12, palette, "r" if palette is RED else "d"))
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    nx, ny, nz = normal
    # пятна, легшие друг на друга, — на разных «этажах» (1,2 мм): не в одной
    # плоскости и не мерцают. «Этаж» — наименьший, не занятый пятнами, с
    # которыми это перекрывается (та же плоскость, пятна задевают друг друга).
    # (Раньше — «выше всех в соседних клетках 1 м»: кольцо пепла из 54 пятен
    # поднималось цепочкой до потолка в 40 этажей, и последние пятна ложились
    # в одну плоскость — z-fighting.)
    n_ = (nx, ny, nz)
    rad = 0.5 * size * 1.3 * 1.415                       # описанный круг (на стене — длиннее)
    busy = set()
    for q, qn, qr, ql in _STAINS:
        if qn[0] * nx + qn[1] * ny + qn[2] * nz < 0.99:
            continue
        d = (point[0] - q[0], point[1] - q[1], point[2] - q[2])
        if abs(d[0] * nx + d[1] * ny + d[2] * nz) > 0.03:     # другая плоскость
            continue
        if math.dist(point, q) < rad + qr:
            busy.add(ql)
    layer = 1
    while layer in busy:
        layer += 1
    _STAINS.append((tuple(point), n_, rad, layer))
    lift = 0.003 + min(layer, 40) * STAIN_STEP
    ob.location = (point[0] + nx * lift, point[1] + ny * lift, point[2] + nz * lift)
    if nz > 0.5:
        ob.rotation_euler = (0, 0, rnd.randrange(4) * math.pi / 2)
    else:
        # на стене: плоскость лицом по нормали, пятно стекает вниз (вытянуто)
        yaw = math.atan2(ny, nx) - math.pi / 2
        ob.rotation_euler = (math.pi / 2, 0, yaw)
    sx = size
    sy = size * (1.0 if nz > 0.5 else 1.3)
    ob.scale = (0, 0, 1)
    ob.keyframe_insert("scale", frame=frame - 1)
    ob.scale = (sx * 0.45, sy * 0.45, 1)
    ob.keyframe_insert("scale", frame=frame)
    ob.scale = (sx, sy, 1)
    ob.keyframe_insert("scale", frame=frame + grow)
    return ob


def drip(name, pos_fn, f0, f1, *, every=(5, 11), seed=0, palette=None, size=(0.03, 0.05),
         floor=None, collection=None):
    """Капли из раны: pos_fn(frame) → (x, y, z) точки раны (идёт вместе с
    персонажем). Капля падает отвесно, на земле — маленькое пятно."""
    rnd = random.Random(seed)
    out = []
    f = f0
    k = 0
    while f < f1:
        p = pos_fn(f)
        out += spurt(f"{name}_d{k:03d}", p, f, (0, 0, -1), count=1, speed=(0.0, 0.3),
                     spread=10, size=size, seed=rnd.randrange(10 ** 6), palette=palette,
                     stain_size=(0.12, 0.2), floor=floor, collection=collection, stagger=0,
                     life=1.5)
        f += rnd.randint(*every)
        k += 1
    return out


def pool(name, point, f0, f1, *, size=1.1, seed=0, palette=None, collection=None):
    """Лужа под лежащим телом: растёт от f0 до f1."""
    ob = stain(name, point, (0, 0, 1), f0, size=size, seed=seed, palette=palette,
               grow=max(2, f1 - f0), collection=collection)
    return ob


# ---------------------------------------------------------------------------
# Красная вспышка урона
# ---------------------------------------------------------------------------

HURT_COLOR = (1.0, 0.12, 0.10, 1.0)


def _ensure_hurt(mat):
    """Вставить в материал «красный оверлей» с силой из свойства объекта hurt."""
    if mat is None or not mat.use_nodes or mat.node_tree.nodes.get("HURT_MIX"):
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return
    sock = bsdf.inputs["Base Color"]
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_type = "OBJECT"
    attr.attribute_name = "hurt"
    attr.name = "HURT_ATTR"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    mix.name = "HURT_MIX"
    mix.inputs["B"].default_value = HURT_COLOR
    nt.links.new(attr.outputs["Fac"], mix.inputs["Factor"])
    if sock.links:
        src = sock.links[0].from_socket
        nt.links.new(src, mix.inputs["A"])
    else:
        mix.inputs["A"].default_value = sock.default_value
    nt.links.new(mix.outputs["Result"], sock)


def hurt(ch_or_obj, frame, *, dur=9, strength=0.42):
    """Красная вспышка урона: как в игре — сразу красный, держится ~0,4 с."""
    rig = getattr(ch_or_obj, "rig", ch_or_obj)
    # предметы в руках и за спиной не краснеют (как в игре)
    obs = [o for o in bpy.data.objects
           if o.type == "MESH" and (o.parent is rig or _is_child(o, rig))
           and not any(m is not None and m.name.startswith("item_") for m in o.data.materials)]
    if getattr(ch_or_obj, "mesh", None) is not None and ch_or_obj.mesh not in obs:
        obs.append(ch_or_obj.mesh)
    for o in obs:
        for slot in o.material_slots:
            _ensure_hurt(slot.material)
        if "hurt" not in o:
            o["hurt"] = 0.0
        for f, v in ((frame - 1, 0.0), (frame, strength), (frame + dur - 2, strength * 0.85),
                     (frame + dur, 0.0)):
            o["hurt"] = v
            o.keyframe_insert('["hurt"]', frame=f)
        for fc in tex.fcurves(o):
            if fc.data_path == '["hurt"]':
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if kp.co[1] > 0 else "LINEAR"


def _is_child(o, rig):
    p = o.parent
    while p is not None:
        if p is rig:
            return True
        p = p.parent
    return False


def wound_point(ch, bone, offset=(0.0, 0.0, 0.0)):
    """Функция кадр → мировая точка на кости (для drip/spurt по движущемуся телу).
    offset — в осях кости (м)."""
    from mathutils import Vector
    rig = ch.rig if hasattr(ch, "rig") else ch
    sc = bpy.context.scene

    def fn(frame):
        sc.frame_set(int(frame))
        pb = rig.pose.bones[bone]
        return tuple(rig.matrix_world @ pb.matrix @ Vector(offset))
    return fn


def nosebleed(ch, frame, *, seed=0, count=9, drip_frames=40, collection=None):
    """Удар в лицо (щитом, кулаком): красная вспышка, брызги из носа вперёд-вверх
    (мелкие кубики, пятнышки на земле) и несколько капель следом.
    Вызывать после finish() — точка носа берётся из готовой анимации."""
    from mathutils import Vector
    rig = ch.rig if hasattr(ch, "rig") else ch
    sc = bpy.context.scene
    keep = sc.frame_current
    nose = wound_point(ch, "head", (0.0, 0.17, 0.25))
    p = Vector(nose(frame))
    sc.frame_set(int(frame))
    fwd = (rig.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
    p_prev = Vector(nose(frame - 1))
    sc.frame_set(keep)
    d = (fwd * 0.55 + Vector((0.0, 0.0, 0.8))).normalized()
    hurt(ch, frame)
    obs = spurt(f"Nose_{rig.name}_{frame}", tuple(p), frame, tuple(d), count=count,
                speed=(1.2, 2.6), spread=30.0, size=(0.035, 0.062), seed=seed,
                stain_size=(0.15, 0.32), inherit=tuple((p - p_prev) * 24.0 * 0.5),
                collection=collection, stagger=2)
    if drip_frames:
        obs += drip(f"NoseDrip_{rig.name}_{frame}", nose, frame + 4, frame + drip_frames,
                    every=(6, 12), seed=seed + 1, size=(0.025, 0.04), collection=collection)
    return obs
