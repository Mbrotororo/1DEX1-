"""Дракон Края, как в игре: модель ModelDragon (Java 1.8) из коробок и
родная текстура 256×256 со светящимися глазами (dragon_eyes.png).

Части и развёртка переписаны из игры. Координаты модели игры (x, y вниз,
перед — −z) переводятся в наши: X = x, Y = z − 24, Z = 16 − y (начало рига —
середина тела). Пиксель = 1/16 блока, блок = 1 м (scale меняет размер).

Кости (у всех покой — по осям мира, поворот кватернионом):
    root → body, wing.R/L → wingtip.R/L, frontleg/frontlegtip/frontfoot.R/L,
    rearleg/rearlegtip/rearfoot.R/L, neck0..4 → head → jaw, tail0..11.

Шея и хвост в игре — одна и та же коробка, нарисованная 5 и 12 раз по цепочке
(каждое звено на 10 px дальше предыдущего по его повороту); у нас это цепочки
костей с тем же шагом, поэтому формулы игры переносятся один в один.

    from mcfilm import dragon
    d = dragon.build("Dragon", location=(0, 0, 160))
    dragon.fly(d, 1, 240, [(1, (0, 0, 160)), (240, (60, -40, 175))])
"""

import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

from . import anim, paths, tex
from .character import _Acc, _box

MPX = 1.0 / 16.0
TEX = os.path.join(paths.MOBS, "enderdragon", "dragon.png")
EYES = os.path.join(paths.MOBS, "enderdragon", "dragon_eyes.png")
TICK = anim.FPS / 20.0            # кадров в одном тике игры

# (кость, начало коробки в координатах модели игры, размер, uv, зеркальная развёртка, грани)
_ALL = ("front", "back", "right", "left", "top", "bottom")
HEAD = [
    ("upperlip", (-6, -1, -24), (12, 5, 16), (176, 44), False),
    ("upperhead", (-8, -8, -10), (16, 16, 16), (112, 30), False),
    ("scale", (-5, -12, -4), (2, 4, 6), (0, 0), True),
    ("nostril", (-5, -3, -22), (2, 2, 4), (112, 0), True),
    ("scale", (3, -12, -4), (2, 4, 6), (0, 0), False),
    ("nostril", (3, -3, -22), (2, 2, 4), (112, 0), False),
]
JAW = [("jaw", (-6, 0, -16), (12, 4, 16), (176, 65), False)]
SPINE = [
    ("box", (-5, -5, -5), (10, 10, 10), (192, 104), False),
    ("scale", (-1, -9, -3), (2, 4, 6), (48, 0), False),
]
BODY = [
    ("body", (-12, 0, -16), (24, 24, 64), (0, 0), False),
    ("scale", (-1, -6, -10), (2, 6, 12), (220, 53), False),
    ("scale", (-1, -6, 10), (2, 6, 12), (220, 53), False),
    ("scale", (-1, -6, 30), (2, 6, 12), (220, 53), False),
]
WING = [("bone", (-56, -4, -4), (56, 8, 8), (112, 88), False)]
WING_SKIN = ((-56, 0, 2), (56, 0, 56), (-56, 88))
WINGTIP = [("bone", (-56, -2, -2), (56, 4, 4), (112, 136), False)]
WINGTIP_SKIN = ((-56, 0, 2), (56, 0, 56), (-56, 144))
FRONTLEG = [("main", (-4, -4, -4), (8, 24, 8), (112, 104), False)]
FRONTLEGTIP = [("main", (-3, -1, -3), (6, 24, 6), (226, 138), False)]
FRONTFOOT = [("main", (-4, 0, -12), (8, 4, 16), (144, 104), False)]
REARLEG = [("main", (-8, -4, -8), (16, 32, 16), (0, 0), False)]
REARLEGTIP = [("main", (-6, -2, 0), (12, 32, 12), (196, 0), False)]
REARFOOT = [("main", (-9, 0, -20), (18, 6, 24), (112, 0), False)]

# точки вращения (в координатах игры, абсолютные; у детей — от родителя)
P_BODY = (0, 4, 8)
P_WING = (-12, 5, 2)
P_WINGTIP = (-56, 0, 0)
P_FRONTLEG = (-12, 20, 2)
P_FRONTLEGTIP = (0, 20, -1)
P_FRONTFOOT = (0, 23, 0)
P_REARLEG = (-16, 16, 42)
P_REARLEGTIP = (0, 32, -4)
P_REARFOOT = (0, 31, 4)
P_NECK0 = (0, 20, -12)
P_TAIL0 = (0, 10, 60)
P_JAW = (0, 4, -8)
N_NECK, N_TAIL = 5, 12

# поворот осей игры в наши: (x, y, z) → (x, z, −y)
_M = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
_MI = _M.transposed()
_MIRROR = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
_RY_PI = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, -1)))   # поворот игры на 180° вокруг y


def _ours(p):
    """Точка модели игры (px) → наши px от начала рига."""
    x, y, z = p
    return Vector((x, z - 24.0, 16.0 - y))


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mc_rot(x=0.0, y=0.0, z=0.0):
    """Поворот части в игре (радианы, порядок рендера Z·Y·X) → наша матрица 3×3."""
    r = (Matrix.Rotation(z, 3, "Z") @ Matrix.Rotation(y, 3, "Y")
         @ Matrix.Rotation(x, 3, "X"))
    return _M @ r @ _MI


class Dragon:
    def __init__(self, name, rig, mesh, scale):
        self.name, self.rig, self.mesh, self.scale = name, rig, mesh, scale
        self.eye_info = {}
        self.eye_mat = None

    @property
    def pose(self):
        return self.rig.pose.bones


def _material(name, eye_glow):
    img = tex.image(TEX)
    m = tex.material(f"{name}_skin", img, alpha="CLIP", roughness=0.75, specular=0.25)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if "Eyes" in nt.nodes:
        return m
    e = nt.nodes.new("ShaderNodeTexImage")
    e.name = "Eyes"
    e.image = tex.image(EYES)
    e.interpolation = "Closest"
    e.location = (-300, -350)
    mul = nt.nodes.new("ShaderNodeMixRGB")
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    mul.location = (-80, -350)
    nt.links.new(e.outputs["Color"], mul.inputs[1])
    nt.links.new(e.outputs["Alpha"], mul.inputs[2])
    nt.links.new(mul.outputs[0], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = eye_glow
    return m


def build(name="Dragon", *, location=(0, 0, 0), facing=0.0, scale=1.0, collection=None,
          eye_glow=6.0):
    """Собирает дракона. facing — поворот (как у персонажей: 0 = смотрит в −Y)."""
    coll = collection or bpy.context.scene.collection
    S = MPX * scale
    m = _material(name, eye_glow)
    acc = _Acc()
    pivots = {}                                   # кость → голова (наши px)

    def boxes(acc_, bone, pivot_abs, parts, *, bake=None):
        """pivot_abs — точка вращения части в координатах игры (абсолютная)."""
        n0 = len(acc_.v)
        for _nm, org, size, uv, mir in parts:
            w, h, d = size
            lo_mc = _add(pivot_abs, org)
            lo = _ours((lo_mc[0], lo_mc[1] + h, lo_mc[2]))
            hi = _ours((lo_mc[0] + w, lo_mc[1], lo_mc[2] + d))
            _box(acc_, m, tuple(lo), tuple(hi), uv, size, bone, tw=256, th=256,
                 mirror=mir, scale=S)
        if bake is not None:
            c = _ours(pivot_abs) * S
            R = _M @ bake @ _MI
            for i in range(n0, len(acc_.v)):
                acc_.v[i] = tuple(c + R @ (Vector(acc_.v[i]) - c))

    def skin(acc_, bone, pivot_abs, spec):
        org, size, uv = spec
        w, _h, d = size
        lo_mc = _add(pivot_abs, org)
        lo = _ours(lo_mc)
        hi = _ours((lo_mc[0] + w, lo_mc[1], lo_mc[2] + d))
        _box(acc_, m, tuple(lo), tuple(hi), uv, size, bone, tw=256, th=256,
             scale=S, faces=("top",))

    def bone_at(bone, p_abs):
        pivots[bone] = _ours(p_abs)

    # тело и корень
    bone_at("root", (0, 16, 24))
    bone_at("body", P_BODY)
    boxes(acc, "body", P_BODY, BODY)

    # шея, голова, челюсть
    for i in range(N_NECK):
        p = (0, P_NECK0[1], P_NECK0[2] - 10 * i)
        bone_at(f"neck{i}", p)
        boxes(acc, f"neck{i}", p, SPINE)
    p_head = (0, P_NECK0[1], P_NECK0[2] - 10 * N_NECK)
    bone_at("head", p_head)
    boxes(acc, "head", p_head, HEAD)
    p_jaw = _add(p_head, P_JAW)
    bone_at("jaw", p_jaw)
    boxes(acc, "jaw", p_jaw, JAW)

    # хвост: та же коробка, развёрнутая на 180° (как в игре)
    for k in range(N_TAIL):
        p = (0, P_TAIL0[1], P_TAIL0[2] + 10 * k)
        bone_at(f"tail{k}", p)
        boxes(acc, f"tail{k}", p, SPINE, bake=_RY_PI)

    # крыло и ноги: строим правую сторону, левую — зеркалом (как scale(−1,1,1) в игре)
    side = _Acc()
    p_w = P_WING
    p_wt = _add(p_w, P_WINGTIP)
    boxes(side, "wing.R", p_w, WING)
    skin(side, "wing.R", p_w, WING_SKIN)
    boxes(side, "wingtip.R", p_wt, WINGTIP)
    skin(side, "wingtip.R", p_wt, WINGTIP_SKIN)
    p_fl = P_FRONTLEG
    p_flt = _add(p_fl, P_FRONTLEGTIP)
    p_ff = _add(p_flt, P_FRONTFOOT)
    boxes(side, "frontleg.R", p_fl, FRONTLEG)
    boxes(side, "frontlegtip.R", p_flt, FRONTLEGTIP)
    boxes(side, "frontfoot.R", p_ff, FRONTFOOT)
    p_rl = P_REARLEG
    p_rlt = _add(p_rl, P_REARLEGTIP)
    p_rf = _add(p_rlt, P_REARFOOT)
    boxes(side, "rearleg.R", p_rl, REARLEG)
    boxes(side, "rearlegtip.R", p_rlt, REARLEGTIP)
    boxes(side, "rearfoot.R", p_rf, REARFOOT)
    for bn, p in (("wing", p_w), ("wingtip", p_wt), ("frontleg", p_fl),
                  ("frontlegtip", p_flt), ("frontfoot", p_ff), ("rearleg", p_rl),
                  ("rearlegtip", p_rlt), ("rearfoot", p_rf)):
        bone_at(f"{bn}.R", p)
        bone_at(f"{bn}.L", (-p[0], p[1], p[2]))
    # правая сторона как есть
    for i in range(0, len(side.v), 4):
        q = i // 4
        acc.quad(side.v[i:i + 4], side.uv[i:i + 4], side.mats[side.mi[q]], side.grp[i:i + 4])
    # левая: x → −x, обход граней обратный, чтобы нормали смотрели наружу
    for i in range(0, len(side.v), 4):
        q = i // 4
        order = (0, 3, 2, 1)
        pts = [(-side.v[i + j][0], side.v[i + j][1], side.v[i + j][2]) for j in order]
        uvs = [side.uv[i + j] for j in order]
        grp = [side.grp[i + j].replace(".R", ".L") for j in order]
        acc.quad(pts, uvs, side.mats[side.mi[q]], grp)

    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(acc.v, [], acc.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for p in acc.uv for c in p])
    for mm in acc.mats:
        me.materials.append(mm)
    me.polygons.foreach_set("material_index", acc.mi)
    for p in me.polygons:
        p.use_smooth = False
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)

    parents = {"root": None, "body": "root", "neck0": "root", "head": f"neck{N_NECK - 1}",
               "jaw": "head", "tail0": "root"}
    for i in range(1, N_NECK):
        parents[f"neck{i}"] = f"neck{i - 1}"
    for k in range(1, N_TAIL):
        parents[f"tail{k}"] = f"tail{k - 1}"
    for s in ("R", "L"):
        parents.update({f"wing.{s}": "root", f"wingtip.{s}": f"wing.{s}",
                        f"frontleg.{s}": "root", f"frontlegtip.{s}": f"frontleg.{s}",
                        f"frontfoot.{s}": f"frontlegtip.{s}", f"rearleg.{s}": "root",
                        f"rearlegtip.{s}": f"rearleg.{s}", f"rearfoot.{s}": f"rearlegtip.{s}"})

    arm = bpy.data.armatures.new(f"{name}_rig")
    rig = bpy.data.objects.new(f"{name}_RIG", arm)
    coll.objects.link(rig)
    vl = bpy.context.view_layer
    vl.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bn in parents:
        b = arm.edit_bones.new(bn)
        h = pivots[bn] * S
        b.head = h
        b.tail = h + Vector((0, 4 * S, 0))     # вдоль +Y, крен 0 → оси кости = оси рига
        b.roll = 0.0
    for bn, par in parents.items():
        if par:
            arm.edit_bones[bn].parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {}
    for i, g in enumerate(acc.grp):
        groups.setdefault(g, []).append(i)
    for g, idx in groups.items():
        ob.vertex_groups.new(name=g).add(idx, 1.0, "REPLACE")
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    ob.parent = rig
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    rig.location = location
    rig.rotation_mode = "XYZ"
    rig.rotation_euler = (0, 0, math.radians(facing))
    d = Dragon(name, rig, ob, scale)
    d.eye_mat = m
    return d


# ---------------------------------------------------------------------------
# Позы: состояние частей как в игре → кватернионы костей
# ---------------------------------------------------------------------------

def vanilla_state(ph, *, yaw=None, climb=None, jaw=1.0):
    """Состояние частей на фазе ph (animTime игры, 1 = один взмах).

    yaw(k) — поворот тела k тиков назад (градусы, против часовой; None — прямо),
    climb(k) — высота k тиков назад (блоки). Возвращает dict для apply_state."""
    yaw = yaw or (lambda k: 0.0)
    climb = climb or (lambda k: 0.0)
    two_pi = 2.0 * math.pi
    st = {}
    st["jaw"] = (math.sin(ph * two_pi) + 1.0) * 0.2 * jaw
    f1 = math.sin(ph * two_pi - 1.0) + 1.0
    f1 = (f1 * f1 + f1 * 2.0) * 0.05
    st["bob"] = f1
    f5 = 1.5
    f6 = yaw(5) - yaw(10)
    f7 = yaw(5) + f6 / 2.0
    f8 = ph * two_pi
    neck = []
    for i in range(N_NECK):
        f9 = math.cos(i * 0.45 + f8) * 0.15
        ry = (yaw(5 - i) - yaw(6)) * f5
        rx = f9 + math.radians((climb(5 - i) - climb(6)) * f5 * 5.0)
        rz = -(yaw(5 - i) - f7) * f5
        neck.append((rx, math.radians(ry), math.radians(rz)))
    st["neck"] = neck
    st["head"] = (0.0, math.radians(yaw(0) - yaw(6)), math.radians(-(yaw(0) - f7)))
    # крен в игре: rotate(−f6·1,5, z), где f6 — по часовой; у нас против → знак +
    st["bank"] = f6 * f5
    f11 = ph * two_pi
    st["wing"] = (0.125 - math.cos(f11) * 0.2, 0.25, (math.sin(f11) + 0.125) * 0.8)
    st["wingtip"] = -(math.sin(f11 + 2.0) + 0.5) * 0.75
    st["rearleg"] = 1.0 + f1 * 0.1
    st["rearlegtip"] = 0.5 + f1 * 0.1
    st["rearfoot"] = 0.75 + f1 * 0.1
    st["frontleg"] = 1.3 + f1 * 0.1
    st["frontlegtip"] = -0.5 - f1 * 0.1
    st["frontfoot"] = 0.75 + f1 * 0.1
    tail = []
    f10 = 0.0
    for k in range(N_TAIL):
        f10 += math.sin(k * 0.45 + f8) * 0.05
        ry = (yaw(12 + k) - yaw(11)) * f5
        rx = f10 + math.radians((climb(12 + k) - climb(11)) * f5 * 5.0)
        rz = (yaw(12 + k) - f7) * f5
        tail.append((rx, math.radians(ry), math.radians(rz)))
    st["tail"] = tail
    return st


GLIDE = {"wing": (0.05, 0.25, 0.12), "wingtip": -0.12}
# пике: крылья прижаты назад к телу (как у сокола), концы сложены
TUCK = {"wing": (0.0, 0.95, 0.22), "wingtip": -1.25}


def _quats(st):
    """Состояние → {кость: кватернион покоя-относительного поворота}."""
    q = {}
    # шея: в игре повороты звеньев абсолютные, у нас цепочка → берём разницу
    # Знак рысканья: в игре yaw по часовой, наши углы — против (см. vanilla_state)
    prev = Matrix.Identity(3)
    for i, (rx, ry, rz) in enumerate(st["neck"]):
        P = mc_rot(rx, -ry, -rz)
        q[f"neck{i}"] = (prev.inverted() @ P).to_quaternion()
        prev = P
    hx, hy, hz = st["head"]
    P = mc_rot(hx, -hy, -hz)
    q["head"] = (prev.inverted() @ P).to_quaternion()
    q["jaw"] = mc_rot(st["jaw"]).to_quaternion()
    prev = Matrix.Identity(3)
    for k, (rx, ry, rz) in enumerate(st["tail"]):
        # звено хвоста запечено развёрнутым на 180°: в игре R = Rz·Ry(π + y)·Rx,
        # нам нужно M·R·Ry(π)⁻¹·M⁻¹ = M·Rz·Ry·Rx(−x)·M⁻¹
        P = mc_rot(-rx, -ry, -rz)
        q[f"tail{k}"] = (prev.inverted() @ P).to_quaternion()
        prev = P
    wx, wy, wz = st["wing"]
    legs = {"wing": mc_rot(wx, wy, wz), "wingtip": mc_rot(0, 0, st["wingtip"])}
    for b in ("frontleg", "frontlegtip", "frontfoot", "rearleg", "rearlegtip", "rearfoot"):
        legs[b] = mc_rot(st[b])
    for b, R in legs.items():
        q[f"{b}.R"] = R.to_quaternion()
        Rl = st.get(f"{b}.L")
        if Rl is not None:      # своя поза левой стороны (в радианах игры, как у правой)
            R = mc_rot(*Rl) if isinstance(Rl, tuple) else mc_rot(Rl)
        q[f"{b}.L"] = (_MIRROR @ R @ _MIRROR).to_quaternion()
    for b in ("wing", "wingtip"):
        if f"{b}.L" in st:
            v = st[f"{b}.L"]
            R = mc_rot(*v) if isinstance(v, tuple) else mc_rot(0, 0, v)
            q[f"{b}.L"] = (_MIRROR @ R @ _MIRROR).to_quaternion()
    bank = math.radians(st.get("bank", 0.0))
    bob_pitch = math.radians(st["bob"] * 2.0)
    q["root"] = (Matrix.Rotation(bank, 3, "Y") @ Matrix.Rotation(bob_pitch, 3, "X")).to_quaternion()
    return q


class _Keys:
    """Плотные ключи без вставки по одному (быстро для 300+ кадров)."""

    def __init__(self, d):
        self.a = anim.Anim(d)
        self.buf = {}

    def put(self, path, index, frame, value):
        self.buf.setdefault((path, index), []).append((frame, value))

    def quat(self, bone, frame, q, last):
        if last is not None and q.dot(last) < 0:
            q = -q
        path = f'pose.bones["{bone}"].rotation_quaternion'
        for i in range(4):
            self.put(path, i, frame, q[i])
        return q

    def flush(self, interp="LINEAR"):
        for (path, index), kv in self.buf.items():
            fc = self.a.fcurve(path, index, path.split('"')[1] if '"' in path else "")
            enum = bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items
            old = {round(k.co[0], 3): (k.co[1], enum[k.interpolation].value)
                   for k in fc.keyframe_points}
            for f, v in kv:
                old[round(f, 3)] = (v, enum[interp].value)
            fc.keyframe_points.clear()
            items = sorted(old.items())
            fc.keyframe_points.add(len(items))
            fc.keyframe_points.foreach_set("co", [c for f, (v, _i) in items for c in (f, v)])
            fc.keyframe_points.foreach_set("interpolation", [i for _f, (_v, i) in items])
            for kp in fc.keyframe_points:
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
        self.buf = {}


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _lerp_state(a, b, t):
    """Смешать два состояния (для перехода взмахи ↔ планирование)."""
    if t <= 0:
        return a
    if t >= 1:
        return {**a, **b}     # b может задавать только часть частей (GLIDE)
    out = dict(a)
    for k, vb in b.items():
        va = a.get(k)
        if va is None:
            out[k] = vb
        elif isinstance(vb, (int, float)):
            out[k] = va + (vb - va) * t
        elif isinstance(vb, tuple) and isinstance(vb[0], (int, float)):
            out[k] = tuple(x + (y - x) * t for x, y in zip(va, vb))
        elif isinstance(vb, list):
            out[k] = [tuple(x + (y - x) * t for x, y in zip(p, r)) for p, r in zip(va, vb)]
    return out


def _path_fn(path):
    """path: [(кадр, (x, y, z)), ...] → функция кадр → Vector (Catmull-Rom)."""
    pts = sorted(path, key=lambda p: p[0])
    if len(pts) == 1:
        p0 = Vector(pts[0][1])
        return lambda f: p0.copy()

    def fn(f):
        if f <= pts[0][0]:
            return Vector(pts[0][1])
        if f >= pts[-1][0]:
            return Vector(pts[-1][1])
        for i in range(len(pts) - 1):
            fa, pa = pts[i]
            fb, pb = pts[i + 1]
            if fa <= f <= fb:
                t = (f - fa) / (fb - fa)
                p0 = Vector(pts[i - 1][1]) if i > 0 else Vector(pa) * 2 - Vector(pb)
                p3 = Vector(pts[i + 2][1]) if i + 2 < len(pts) else Vector(pb) * 2 - Vector(pa)
                p1, p2 = Vector(pa), Vector(pb)
                t2, t3 = t * t, t * t * t
                return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
        return Vector(pts[-1][1])
    return fn


def fly(d, f0, f1, path=None, *, period=1.6, jaw=1.0, glide=(), facing=None,
        pitch_gain=10.0, phase=0.0, roar=(), tuck=(), extra=None):
    """Полёт как в игре: взмахи крыльев, волна по шее и хвосту, покачивание тела;
    при поворотах шея и хвост изгибаются по дуге, тело кренится и отстаёт
    (история поворотов, как getMovementOffsets в игре).

    path   — [(кадр, (x, y, z)), ...] (None — висит на месте),
    period — секунд на взмах (число или функция кадра),
    glide  — [(кадр0, кадр1), ...]: крылья расправлены, без взмахов,
    roar   — [(кадр0, кадр1), ...]: пасть открыта широко,
    tuck   — [(кадр0, кадр1), ...]: пике, крылья прижаты к телу (без взмахов),
    extra  — функция кадр → (вес, часть состояния) или None: своя поза поверх
             полёта (лапы вперёд — схватить, шея вниз — посмотреть).
    Возвращает функцию pos(кадр)."""
    rig = d.rig
    sc = d.scale
    pos = _path_fn(path) if path else (lambda f, p=Vector(rig.location): p.copy())
    base_turn = math.degrees(rig.rotation_euler[2]) if facing is None else facing

    # курс по скорости, развёрнутый без скачков через ±180
    lo = int(f0 - 30 * TICK)
    turns = {}
    t_prev = base_turn
    for f in range(lo, int(f1) + 2):
        v = pos(f + 1) - pos(f - 1)
        if v.xy.length > 0.02 * sc:
            want = math.degrees(math.atan2(v.x, -v.y))
            dlt = (want - t_prev + 180) % 360 - 180
            t_prev = t_prev + dlt
        turns[f] = t_prev

    def turn_at(f):
        fi = math.floor(f)
        a = turns.get(fi, turns[lo] if fi < lo else turns[max(turns)])
        b = turns.get(fi + 1, a)
        return a + (b - a) * (f - fi)

    def height_at(f):
        return pos(f).z / sc

    period_fn = period if callable(period) else (lambda f, p=period: p)
    keys = _Keys(d)
    last = {}
    ph = phase
    glide_w = lambda f: max([_smooth(min((f - a + 10) / 10, (b + 10 - f) / 10))  # noqa: E731
                             for a, b in glide] or [0.0])
    roar_w = lambda f: max([_smooth(min((f - a + 6) / 6, (b + 6 - f) / 6))  # noqa: E731
                            for a, b in roar] or [0.0])
    tuck_w = lambda f: max([_smooth(min((f - a + 8) / 8, (b + 8 - f) / 8))  # noqa: E731
                            for a, b in tuck] or [0.0])
    for f in range(int(f0), int(f1) + 1):
        g = glide_w(f)
        tw = tuck_w(f)
        ph += (1.0 / (period_fn(f) * anim.FPS)) * (1.0 - 0.85 * max(g, tw))
        st = vanilla_state(ph,
                           yaw=lambda k, f=f: turn_at(f - k * TICK),
                           climb=lambda k, f=f: height_at(f - k * TICK),
                           jaw=1.0 + 2.5 * roar_w(f))
        if g > 0:
            st = _lerp_state(st, {**GLIDE}, g)
        if tw > 0:
            st = _lerp_state(st, {**TUCK}, tw)
        if extra is not None:
            ex = extra(f)
            if ex and ex[0] > 0:
                st = _lerp_state(st, ex[1], ex[0])
        q = _quats(st)
        for bn, qq in q.items():
            last[bn] = keys.quat(bn, f, qq, last.get(bn))
        # тело: место, курс с запаздыванием 7 тиков, тангаж по набору высоты
        p = pos(f)
        bob = st["bob"] * sc
        keys.put("location", 0, f, p.x)
        keys.put("location", 1, f, p.y)
        keys.put("location", 2, f, p.z - bob)   # f1 в игре сдвигает вниз (y вниз)
        climb5 = height_at(f - 5 * TICK) - height_at(f - 10 * TICK)
        yaw_b = turn_at(f - 7 * TICK)
        keys.put("rotation_euler", 0, f, math.radians(-pitch_gain * climb5))
        keys.put("rotation_euler", 1, f, 0.0)
        keys.put("rotation_euler", 2, f, math.radians(yaw_b))
    keys.flush()
    return pos


def hold_state(d, frame, st, *, loc=None, turn=None):
    """Один ключ произвольного состояния (для поз «лежит», «укрыл крылом»)."""
    keys = _Keys(d)
    for bn, qq in _quats(st).items():
        keys.quat(bn, frame, qq, None)
    if loc is not None:
        for i in range(3):
            keys.put("location", i, frame, loc[i])
    if turn is not None:
        keys.put("rotation_euler", 2, frame, math.radians(turn))
    keys.flush(interp="BEZIER")


def rest_state(ph=0.0):
    """Поза покоя: состояние игры без поворотов (основа для своих поз)."""
    return vanilla_state(ph)


def eyes(d, frame, glow):
    """Яркость глаз (ключ)."""
    bsdf = next(n for n in d.eye_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    s = bsdf.inputs["Emission Strength"]
    s.default_value = glow
    s.keyframe_insert("default_value", frame=frame)


# ------------------------------------------------------------------ смерть
EXPLODING = os.path.join(paths.MOBS, "enderdragon", "dragon_exploding.png")


def _ray_material():
    """Луч смерти: из центра белый, к концам фиолетовый и прозрачный
    (цвет и прозрачность — из цвета вершин, как в игре)."""
    m = bpy.data.materials.get("DragonDeathRay")
    if m:
        return m
    m = bpy.data.materials.new("DragonDeathRay")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    m.use_transparency_overlap = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    col = N("ShaderNodeVertexColor")
    col.layer_name = "Col"
    fade = N("ShaderNodeValue")
    fade.name = "Fade"
    fade.outputs[0].default_value = 1.0
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L(col.outputs["Alpha"], mul.inputs[0])
    L(fade.outputs[0], mul.inputs[1])
    em = N("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 7.0
    L(col.outputs["Color"], em.inputs["Color"])
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    L(mul.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mix.outputs[0], out.inputs["Surface"])
    return m


def _ray_mesh(name, length, width):
    """Веер из 3 треугольников: центр и три точки на конце (как в игре)."""
    h = 0.8660254 * width
    verts = [(0.0, 0.0, 0.0), (-h, length, -0.5 * width), (h, length, -0.5 * width),
             (0.0, length, width)]
    faces = [(0, 1, 2), (0, 2, 3), (0, 3, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            ca.data[li].color = (1.0, 1.0, 1.0, 1.0) if vi == 0 else (1.0, 0.0, 1.0, 0.0)
    me.materials.append(_ray_material())
    return me


def _dissolve_material(d, f0, f1):
    """Шкура тает по шуму dragon_exploding.png (как в игре): пиксели гаснут,
    где шум ниже порога; на краю — фиолетово-белое свечение."""
    m = d.eye_mat
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    skin = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.name != "Eyes")
    ex = N("ShaderNodeTexImage")
    ex.name = "Exploding"
    ex.image = tex.image(EXPLODING)
    ex.interpolation = "Closest"
    if skin.inputs["Vector"].is_linked:
        L(skin.inputs["Vector"].links[0].from_socket, ex.inputs["Vector"])
    thr = N("ShaderNodeValue")
    thr.name = "Dissolve"

    def gt(a, b_sock=None, b_val=None):
        n = N("ShaderNodeMath")
        n.operation = "GREATER_THAN"
        L(a, n.inputs[0])
        if b_sock is not None:
            L(b_sock, n.inputs[1])
        else:
            n.inputs[1].default_value = b_val
        return n

    keep = gt(ex.outputs["Alpha"], thr.outputs[0])
    edge_thr = N("ShaderNodeMath")
    edge_thr.operation = "ADD"
    L(thr.outputs[0], edge_thr.inputs[0])
    edge_thr.inputs[1].default_value = 0.07
    inner = gt(ex.outputs["Alpha"], edge_thr.outputs[0])
    edge = N("ShaderNodeMath")
    edge.operation = "SUBTRACT"
    L(keep.outputs[0], edge.inputs[0])
    L(inner.outputs[0], edge.inputs[1])
    # альфа: прежняя (вырез текстуры) × «ещё не растаял»
    old = bsdf.inputs["Alpha"].links[0].from_socket if bsdf.inputs["Alpha"].is_linked else None
    a_mul = N("ShaderNodeMath")
    a_mul.operation = "MULTIPLY"
    if old is not None:
        L(old, a_mul.inputs[0])
    else:
        a_mul.inputs[0].default_value = 1.0
    L(keep.outputs[0], a_mul.inputs[1])
    L(a_mul.outputs[0], bsdf.inputs["Alpha"])
    # свечение края поверх шкуры
    em = N("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.85, 0.45, 1.0, 1.0)
    e_mul = N("ShaderNodeMath")
    e_mul.operation = "MULTIPLY"
    L(edge.outputs[0], e_mul.inputs[0])
    e_mul.inputs[1].default_value = 40.0
    L(e_mul.outputs[0], em.inputs["Strength"])
    add = N("ShaderNodeAddShader")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    L(bsdf.outputs[0], add.inputs[0])
    L(em.outputs[0], add.inputs[1])
    L(add.outputs[0], out.inputs["Surface"])
    sock = thr.outputs[0]
    for f, v in ((f0, -0.01), (f1, 1.01)):
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


def death(d, f0, f1, *, dissolve=None, rays=60, seed=0, camera=None, booms=True,
          light=True):
    """Смерть дракона как в игре: из тела растут лучи света (их всё больше, они
    медленно вращаются), вокруг тела хлопают взрывы, шкура тает по шуму
    dragon_exploding (dissolve = (кадр0, кадр1), по умолчанию — вторая половина).
    Лучи — дети рига в центре тела. Возвращает объект-свет (или None)."""
    import random
    from . import particles, sfx
    rnd = random.Random(seed)
    rig = d.rig
    S = MPX * d.scale
    coll = bpy.data.collections.new(f"FX_{d.name}_Death")
    bpy.context.scene.collection.children.link(coll)
    pb = rig.pose.bones["body"]
    center = pb.bone.head_local + Vector((0.0, 16.0 * S, 2.0 * S))
    span = max(1.0, f1 - f0)
    for i in range(rays):
        # в игре лучей (t + t²)/2·60 — рождение i-го луча
        t_b = (-1.0 + math.sqrt(1.0 + 8.0 * (i + 1) / rays)) / 2.0
        fb = f0 + t_b * span
        length = (rnd.random() * 20.0 + 5.0 + t_b * 10.0) * d.scale
        width = (rnd.random() * 2.0 + 1.0 + t_b * 2.0) * d.scale
        me = _ray_mesh(f"{d.name}_Ray{i:02d}", length, width)
        ob = bpy.data.objects.new(f"{d.name}_Ray{i:02d}", me)
        coll.objects.link(ob)
        ob.parent = rig
        ob.location = center
        ob.rotation_mode = "XYZ"
        r0 = Vector([rnd.uniform(0, 2 * math.pi) for _ in range(3)])
        spin = Vector([rnd.uniform(-1, 1) for _ in range(3)]).normalized() * math.radians(
            rnd.uniform(40, 110))
        ob.rotation_euler = r0
        ob.keyframe_insert("rotation_euler", frame=int(fb))
        ob.rotation_euler = r0 + spin * ((f1 - fb) / span + 0.3)
        ob.keyframe_insert("rotation_euler", frame=int(f1) + 8)
        for f, s in ((int(fb) - 1, 0.0), (int(fb) + 6, 1.0), (int(f1), 1.25),
                     (int(f1) + 6, 0.0)):
            ob.scale = (s, s, s) if s else (0.0, 0.0, 0.0)
            ob.keyframe_insert("scale", frame=f)
        for fc in tex._fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    # к концу лучи бледнеют (как в игре — последние 20 %)
    fade = _ray_material().node_tree.nodes["Fade"].outputs[0]
    for f, v in ((f0 + 0.8 * span, 1.0), (f1 + 4, 0.0)):
        fade.default_value = v
        fade.keyframe_insert("default_value", frame=int(f))
    da = dissolve or (int(f0 + 0.5 * span), int(f1))
    _dissolve_material(d, *da)
    # взрывы вокруг тела (в игре — каждый тик)
    if booms:
        f = f0 + 2
        k = 0
        while f < f1:
            sc = bpy.context.scene
            sc.frame_set(int(f))
            c = rig.matrix_world @ center
            p = c + Vector((rnd.uniform(-4, 4), rnd.uniform(-4, 4), rnd.uniform(-1, 3))) * d.scale
            particles.burst(f"{d.name}_Boom{k:02d}", tuple(p), int(f), kind="explosion",
                            count=3, speed=(0.3, 1.2), life=(12, 20), size=(1.6, 2.6),
                            gravity=0.0, camera=camera, seed=rnd.randint(0, 99999),
                            radius=0.6)
            if k % 3 == 0:
                sfx.at(int(f), f"random/explode{1 + k % 4}", pos=tuple(p), vol=0.35,
                       pitch=rnd.uniform(0.8, 1.1), reach=6.0)
            f += rnd.uniform(3.0, 6.0)
            k += 1
    sfx.at(int(f0), "mob/enderdragon/end", obj=rig, vol=0.9, reach=10.0)
    if not light:
        return None
    lt = bpy.data.lights.new(f"{d.name}_DeathLight", "POINT")
    lt.color = (0.95, 0.75, 1.0)
    lt.shadow_soft_size = 2.0
    lob = bpy.data.objects.new(f"{d.name}_DeathLight", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = rig
    lob.location = center
    for f, e in ((f0, 0.0), (f0 + 0.3 * span, 40000.0), (f1, 160000.0), (f1 + 10, 0.0)):
        lt.energy = e
        lt.keyframe_insert("energy", frame=int(f))
    return lob

