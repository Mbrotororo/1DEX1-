"""Отрубленные руки и головы, скелет рассыпается на кости.

    gore.sever(z, "arm_lo.R", 140, push=(0.8, -0.4, 1.6))      # рука по локоть
    gore.sever(z2, "head", 176, push=(-1.2, 0.3, 2.4), spin=9)  # голова
    gore.shatter(sk, 230, push=(0.0, 2.0, 1.0))                 # скелет → кости

Как это устроено. Кусок — копия частей меша, привязанных к кости и её
детям, снятая в позе кадра удара (там, где рука была в этот момент). С кадра
удара кусок летит сам: падает на настоящие блоки и землю (blood._simulate),
кувыркается и ложится плашмя на грань, а не на ребро. На теле в тот же кадр
эти части убирает модификатор Mask (ключ видимости), на срезе остаётся
красный пиксельный «срез». Кровь из среза — blood.spurt / drip.
"""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from . import blood, sfx, tex
from .character import PX

FPS = 24

# срез: (кость-родитель, где центр среза в px покоя, размер px (x, y, z))
STUMP = {
    "head": ("chest", (0.0, 0.0, 24.05), (8.0, 4.0, 0.35)),
    "arm_lo.R": ("arm_up.R", (-6.0, 0.0, 18.0), (4.1, 4.1, 0.35)),
    "arm_lo.L": ("arm_up.L", (6.0, 0.0, 18.0), (4.1, 4.1, 0.35)),
    "arm_up.R": ("chest", (-4.05, 0.0, 21.0), (0.35, 4.0, 4.0)),
    "arm_up.L": ("chest", (4.05, 0.0, 21.0), (0.35, 4.0, 4.0)),
    "leg_lo.R": ("leg_up.R", (-2.0, 0.0, 6.0), (4.1, 4.1, 0.35)),
    "leg_lo.L": ("leg_up.L", (2.0, 0.0, 6.0), (4.1, 4.1, 0.35)),
}


def _rig(ch):
    return ch.rig if hasattr(ch, "rig") else ch.ch.rig


def _mesh(ch):
    c = ch.ch if hasattr(ch, "ch") and ch.ch is not None else ch
    return c.mesh


def _subtree(rig, root):
    out = set()

    def go(b):
        out.add(b.name)
        for c in b.children:
            go(c)
    go(rig.data.bones[root])
    return out


def _limb_vertices(ob, bones):
    """Номера вершин, у которых вес на костях bones ≥ 0,5."""
    names = {vg.index: vg.name for vg in ob.vertex_groups}
    sel = []
    for v in ob.data.vertices:
        w = sum(g.weight for g in v.groups if names.get(g.group) in bones)
        if w >= 0.5:
            sel.append(v.index)
    return sel


def _stump_material():
    m = bpy.data.materials.get("gore_stump")
    if m is not None:
        return m
    img = blood.splat_image(7, size=8, palette=blood.RED, drops=False)
    m = tex.material("gore_stump", img, alpha="CLIP", roughness=0.35, specular=0.5)
    return m


def _box_mesh(name, size_px):
    sx, sy, sz = (s * PX / 2 for s in size_px)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    uv = me.uv_layers.new(name="UVMap")
    # развёртка по плоскости грани, один масштаб на все грани (самая длинная
    # сторона — вся текстура): у тонкого среза боковина — полоска текстуры,
    # а не вся 8×8, сжатая в 11 раз (check_textures: STRETCH gore_stump 0.09:1)
    span = 2 * max(sx, sy, sz)
    data = []
    for face in f:
        P = [v[i] for i in face]
        ax = next(k for k in range(3) if len({p[k] for p in P}) == 1)
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for p in P:
            data += [p[a] / span + 0.5, p[b] / span + 0.5]
    uv.data.foreach_set("uv", data)
    me.materials.append(_stump_material())
    return me


def _key_vis(ob, frame, before_hidden=True):
    """Объект появляется (или исчезает) с кадра frame."""
    for fr, hid in ((frame - 1, before_hidden), (frame, not before_hidden)):
        ob.hide_render = hid
        ob.hide_viewport = hid
        ob.keyframe_insert("hide_render", frame=fr)
        ob.keyframe_insert("hide_viewport", frame=fr)
    for fc in tex.fcurves(ob):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def _mask_from(ob, group, frame):
    """С кадра frame вершины группы group не видны (Mask, инверсия)."""
    mod = ob.modifiers.new(f"cut_{group}", "MASK")
    mod.mode = "VERTEX_GROUP"
    mod.vertex_group = group
    mod.invert_vertex_group = True
    for fr, on in ((frame - 1, False), (frame, True)):
        mod.show_render = on
        mod.show_viewport = on
        ob.keyframe_insert(f'modifiers["{mod.name}"].show_render', frame=fr)
        ob.keyframe_insert(f'modifiers["{mod.name}"].show_viewport', frame=fr)
    for fc in tex.fcurves(ob):
        if fc.data_path.startswith('modifiers["cut_'):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return mod


def _piece(name, ob, verts, frame):
    """Кусок меша (вершины verts) в мировых координатах позы кадра frame.
    Возвращает (объект с началом в центре, центр, матрица кости-основания)."""
    sc = bpy.context.scene
    # прежние срезы (Mask) на время снимка выключить: номера вершин те же
    muted = []
    for fc in tex.fcurves(ob):
        if fc.data_path.startswith('modifiers["cut_') and not fc.mute:
            fc.mute = True
            muted.append(fc)
    prev = {m.name: m.show_viewport for m in ob.modifiers if m.name.startswith("cut_")}
    for m in ob.modifiers:
        if m.name in prev:
            m.show_viewport = False
    sc.frame_set(int(frame))
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me_ev = ev.to_mesh()
    mw = ob.matrix_world.copy()
    vset = set(verts)
    co = {i: mw @ me_ev.vertices[i].co for i in verts}
    ev.to_mesh_clear()
    for m in ob.modifiers:
        if m.name in prev:
            m.show_viewport = prev[m.name]
    for fc in muted:
        fc.mute = False
    me = ob.data
    polys = [p for p in me.polygons if all(v in vset for v in p.vertices)]
    remap = {}
    V, F, mi, uvs = [], [], [], []
    uvl = me.uv_layers.active.data
    for p in polys:
        face = []
        for li, vi in zip(p.loop_indices, p.vertices):
            if vi not in remap:
                remap[vi] = len(V)
                V.append(co[vi])
            face.append(remap[vi])
            uvs.append(tuple(uvl[li].uv))
        F.append(face)
        mi.append(p.material_index)
    c = sum(V, Vector()) / max(len(V), 1)
    nm = bpy.data.meshes.new(name)
    nm.from_pydata([tuple(v - c) for v in V], [], F)
    uv = nm.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [x for t in uvs for x in t])
    for m in me.materials:
        nm.materials.append(m)
    nm.polygons.foreach_set("material_index", mi)
    for p in nm.polygons:
        p.use_smooth = False
    nm.update()
    piece = bpy.data.objects.new(name, nm)
    ob.users_collection[0].objects.link(piece)
    piece.location = c
    piece.rotation_mode = "QUATERNION"
    return piece, np.array(c), np.array(V) - np.array(c)


def _rest_quat(R0, rnd):
    """Поворот, после которого кусок лежит плашмя: ось кости горизонтально,
    одна из боковых осей — вертикально."""
    y = R0.col[1].copy()
    yh = Vector((y.x, y.y, 0.0))
    if yh.length < 0.2:
        a = rnd.uniform(0, 2 * math.pi)
        yh = Vector((math.cos(a), math.sin(a), 0.0))
    yh.normalize()
    # чуть повернуть вокруг вертикали — не по линейке
    yh = Matrix.Rotation(math.radians(rnd.uniform(-35, 35)), 3, "Z") @ yh
    up = Vector((0, 0, 1)) if R0.col[2].z >= 0 else Vector((0, 0, -1))
    x = yh.cross(up)
    T = Matrix((x, yh, up)).transposed()
    return (T @ R0.transposed()).to_quaternion()


def _fly(piece, p0, rel, R0, frame, push, spin, seed, life, twitch, floor):
    """Полёт куска: blood._simulate + кувырок + лечь на грань + подёргивания."""
    rnd = random.Random(seed)
    w = blood._World(floor)
    # полутолщина по вертикали в лежачем положении
    q_rest = _rest_quat(R0, rnd)
    lying = np.array([q_rest @ Vector(r) for r in rel[:: max(1, len(rel) // 60)]])
    half = float(-lying[:, 2].min()) if len(lying) else 0.12
    f_max = frame + int(life * FPS)
    frames, pos, land, _n, _c = blood._simulate(w, p0, np.array(push, float), half, frame,
                                                f_max, rnd, bounce=0.25)
    fr = np.array(frames, float)
    rest = len(frames)
    for i in range(2, len(pos)):
        if np.allclose(pos[i], pos[i - 1], atol=1e-5):
            rest = i
            break
    axis = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3)))
    if axis.length < 1e-3:
        axis = Vector((1, 0, 0))
    axis.normalize()
    blend = 5                          # за столько кадров до остановки — к лёжке
    quats = []
    for i in range(len(frames)):
        t = min(i, rest) / FPS
        qf = Quaternion(axis, spin * t)
        if i >= rest - blend:
            k = min(1.0, (i - (rest - blend)) / blend)
            qf = qf.slerp(q_rest, k * k * (3 - 2 * k))
        quats.append(qf)
    # знаки кватерниона без скачков
    for i in range(1, len(quats)):
        if quats[i].dot(quats[i - 1]) < 0:
            quats[i] = -quats[i]
    Q = np.array([tuple(q) for q in quats])
    P = pos.copy()
    # подёргивания после того, как лёг: дрожь вокруг вертикали и подскок
    if twitch and rest < len(frames):
        f_rest = rest
        jerks = []
        t = f_rest + rnd.randint(4, 8)
        amp = 1.0
        while t < len(frames) - 3 and amp > 0.15 and len(jerks) < twitch:
            jerks.append((t, amp))
            t += rnd.randint(5, 14)
            amp *= rnd.uniform(0.6, 0.85)
        for (t, a) in jerks:
            ang = math.radians(rnd.choice((-1, 1)) * rnd.uniform(6, 14) * a)
            dq = Quaternion((0, 0, 1), ang)
            for j, s in ((0, 1.0), (1, 0.7), (2, 0.3)):
                if t + j < len(frames):
                    q = Quaternion(Q[t + j]).copy()
                    q = Quaternion((0, 0, 1), ang * s) @ q
                    Q[t + j] = tuple(q)
                    P[t + j, 2] += 0.025 * a * s
            _ = dq
            sfx.at(frames[t], "step/cloth1", obj=piece, vol=0.15 * a, pitch=1.4)
    for i in range(3):
        blood._key_array(piece, "location", i, fr, P[:, i])
    for i in range(4):
        blood._key_array(piece, "rotation_quaternion", i, fr, Q[:, i])
    return frames, P, land


def sever(ch, bone, frame, *, push=(0.0, 0.0, 1.5), spin=8.0, seed=0, life=5.0, twitch=0,
          floor=None, blood_dir=None, palette=None, spray=True):
    """Отрубить кость bone (и всё ниже по иерархии) в кадр frame.

    push — скорость куска (м/с), spin — кувырок (рад/с), twitch — сколько раз
    он дёрнется, когда ляжет. blood_dir — куда бьёт кровь из среза (по
    умолчанию вверх-наружу). Возвращает dict(piece, stump, land)."""
    rig = _rig(ch)
    ob = _mesh(ch)
    bones = _subtree(rig, bone)
    verts = _limb_vertices(ob, bones)
    if not verts:
        raise ValueError(f"sever: у {ob.name} нет вершин на {bone}")
    gname = f"cut_{bone}"
    vg = ob.vertex_groups.get(gname) or ob.vertex_groups.new(name=gname)
    vg.add(verts, 1.0, "REPLACE")
    # поза кости-основания в кадре удара
    sc = bpy.context.scene
    sc.frame_set(int(frame))
    pb = rig.pose.bones[bone]
    R0 = (rig.matrix_world @ pb.matrix).to_3x3().normalized()
    piece, c, rel = _piece(f"{ob.name}_{bone}_cut", ob, verts, frame)
    _key_vis(piece, frame)
    _mask_from(ob, gname, frame)
    frames, P, land = _fly(piece, c, rel, R0, frame, push, spin, seed, life, twitch, floor)
    stump = None
    if bone in STUMP:
        par, at, size = STUMP[bone]
        stump = bpy.data.objects.new(f"{ob.name}_{bone}_stump", _box_mesh(f"stump_{bone}", size))
        ob.users_collection[0].objects.link(stump)
        stump.parent = rig
        stump.parent_type = "BONE"
        stump.parent_bone = par
        bl = rig.data.bones[par]
        # из px покоя → в оси кости (её хвост — начало координат ребёнка)
        loc_rest = Vector(at) * PX
        stump.matrix_parent_inverse = Matrix.Identity(4)
        tail = bl.tail_local
        stump.location = bl.matrix_local.to_3x3().inverted() @ (loc_rest - tail)
        stump.rotation_euler = (bl.matrix_local.to_3x3().inverted().to_euler())
        _key_vis(stump, frame)
    # кровь из среза: фонтан и капли на кусок
    if spray:
        cut_pt = tuple(c)
        if stump is not None:
            sc.frame_set(int(frame))
            bpy.context.view_layer.update()
            cut_pt = tuple(stump.matrix_world.translation)
        d = blood_dir or (push[0] * 0.3, push[1] * 0.3, 1.0)
        blood.spurt(f"{ob.name}_{bone}_sp", cut_pt, frame, d, count=34, speed=(1.5, 4.0),
                    spread=35, seed=seed + 11, palette=palette, floor=floor, stagger=4)
        blood.spurt(f"{ob.name}_{bone}_sp2", tuple(c), frame + 1, (-push[0], -push[1], 0.6),
                    count=14, speed=(0.8, 2.2), spread=50, seed=seed + 12, palette=palette,
                    floor=floor)
    sfx.at(frame, "mob/zombie/hurt1", obj=rig, vol=0.7)
    return dict(piece=piece, stump=stump, land=land, frames=frames, path=P)


# ---------------------------------------------------------------------------
# Скелет рассыпается
# ---------------------------------------------------------------------------

def shatter(ch, frame, *, push=(0.0, 1.5, 1.0), seed=0, life=4.0, floor=None, extra_bones=6):
    """Скелет разлетается: голова, грудь, руки, ноги — отдельные куски с
    физикой, плюс несколько косточек-предметов. Тело с кадра frame не видно."""
    rig = _rig(ch)
    ob = _mesh(ch)
    rnd = random.Random(seed)
    parts = ["head", "arm_up.R", "arm_up.L", "leg_up.R", "leg_up.L", "chest"]
    pieces = []
    done = set()
    sc = bpy.context.scene
    for k, bone in enumerate(parts):
        bones = _subtree(rig, bone) - done
        if bone == "chest":
            bones |= {"hips"}
        verts = _limb_vertices(ob, bones)
        done |= bones
        if not verts:
            continue
        sc.frame_set(int(frame))
        pb = rig.pose.bones[bone]
        R0 = (rig.matrix_world @ pb.matrix).to_3x3().normalized()
        piece, c, rel = _piece(f"{ob.name}_{bone}_bone", ob, verts, frame)
        _key_vis(piece, frame)
        v = np.array(push, float) + np.array((rnd.uniform(-1.2, 1.2), rnd.uniform(-1.2, 1.2),
                                              rnd.uniform(0.5, 2.2)))
        _fly(piece, c, rel, R0, frame, v, rnd.uniform(6, 14), seed + k, life, 0, floor)
        pieces.append(piece)
    # всё тело — прочь
    allv = [v.index for v in ob.data.vertices]
    vg = ob.vertex_groups.get("cut_all") or ob.vertex_groups.new(name="cut_all")
    vg.add(allv, 1.0, "REPLACE")
    _mask_from(ob, "cut_all", frame)
    for o in bpy.data.objects:          # лук и прочее в руках
        if o.parent is rig and o.type == "MESH" and o not in pieces:
            _key_vis(o, frame, before_hidden=False)
    # косточки (предмет «кость» из игры) — скачут по ступенькам
    from . import debris
    if extra_bones:
        sc.frame_set(int(frame))
        c = rig.matrix_world @ rig.pose.bones["chest"].head
        try:
            from . import items
            for i in range(extra_bones):
                b = items.build("bone", obj_name=f"{ob.name}_xb{i}")
                b.parent = None
                b.location = c
                pieces.append(b)
                v = np.array(push, float) * 0.8 + np.array(
                    (rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), rnd.uniform(1.0, 3.0)))
                rel = np.array([(0, 0, -0.02), (0, 0, 0.02)])
                b.rotation_mode = "QUATERNION"
                _key_vis(b, frame)
                _fly(b, np.array(c), rel, Matrix.Identity(3), frame, v, rnd.uniform(8, 16),
                     seed + 50 + i, life, 0, floor)
        except Exception as e:          # нет спрайта кости — обойдёмся кусками
            print("shatter: bone item", e)
    _ = debris
    for i in range(3):
        sfx.at(frame + i * 3, "mob/skeleton/hurt1" if i == 0 else f"dig/stone{i + 1}", obj=rig,
               vol=0.6)
    sfx.at(frame, "mob/skeleton/death", obj=rig, vol=0.8)
    return pieces
