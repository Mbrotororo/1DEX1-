"""Хитбоксы персонажей для предметов: части тела — коробки в осях своих костей
(как хитбоксы в игре: голова, туловище, руки, ноги). Общие для проверки
(check_contacts.ItemCheck) и для автоматического хвата (grip.settle).

Коробка части строится по вершинам меша тела (оба слоя скина и броня, если она
сидит на том же риге) в позе покоя, в осях кости. На кадре точка предмета
переводится в оси кости — и сравнивается с коробкой. Глубина — кратчайший
путь наружу по осям коробки.
"""

import bpy
import numpy as np

PARTS = ("leg_lo.R", "leg_lo.L", "leg_up.R", "leg_up.L", "arm_lo.R", "arm_lo.L",
         "arm_up.R", "arm_up.L", "head", "chest", "hips")


def rig_of(ob):
    p = ob.parent
    while p is not None:
        if p.type == "ARMATURE":
            return p
        p = p.parent
    return None


def groups(me_ob):
    """Индексы вершин каждой части (по наибольшему весу)."""
    idx = {}
    names = {g.index: g.name for g in me_ob.vertex_groups}
    for v in me_ob.data.vertices:
        if not v.groups:
            continue
        g = max(v.groups, key=lambda g: g.weight)
        n = names.get(g.group)
        if n in PARTS:
            idx.setdefault(n, []).append(v.index)
    return {k: np.array(v) for k, v in idx.items()}


def is_item(ob):
    return ob.type == "MESH" and any(
        m is not None and m.name.startswith("item_") for m in ob.data.materials)


def bodies():
    """[(меш, риг, {часть: индексы})] — все тела сцены."""
    out = []
    for ob in bpy.data.objects:
        if ob.type == "MESH" and rig_of(ob) is not None and ob.vertex_groups:
            g = groups(ob)
            if g:
                out.append((ob, rig_of(ob), g))
    return out


def boxes(body_list):
    """[(риг, меш, {часть: (min, max) в осях кости покоя})]."""
    out = []
    for me_ob, rig, grp in body_list:
        vco = np.empty(len(me_ob.data.vertices) * 3)
        me_ob.data.vertices.foreach_get("co", vco)
        vco = vco.reshape(-1, 3)
        # меш в осях арматуры: matrix_parent_inverse @ matrix_basis
        m = np.array(me_ob.matrix_parent_inverse) @ np.array(me_ob.matrix_basis)
        va = vco @ m[:3, :3].T + m[:3, 3]
        parts = {}
        for part, ids in grp.items():
            bl = np.linalg.inv(np.array(rig.data.bones[part].matrix_local))
            q = va[ids] @ bl[:3, :3].T + bl[:3, 3]
            parts[part] = (q.min(axis=0), q.max(axis=0))
        out.append((rig, me_ob, parts))
    return out


def obb(rig, part, lo, hi):
    """Коробка части в мире на текущем кадре: (центр, оси-столбцы, полуразмеры)."""
    m = np.array(rig.matrix_world) @ np.array(rig.pose.bones[part].matrix)
    c = m[:3, :3] @ ((lo + hi) * 0.5) + m[:3, 3]
    ax = m[:3, :3].copy()
    sc = np.linalg.norm(ax, axis=0)
    ax = ax / sc
    half = (hi - lo) * 0.5 * sc
    return c, ax, half


def obb_overlap(a, b):
    """Глубина пересечения двух повёрнутых коробок (м), 0 — не пересекаются
    (теорема о разделяющей оси: 15 осей)."""
    ca, A, ha = a
    cb, B, hb = b
    d = cb - ca
    axes = [A[:, i] for i in range(3)] + [B[:, i] for i in range(3)]
    for i in range(3):
        for j in range(3):
            v = np.cross(A[:, i], B[:, j])
            n = np.linalg.norm(v)
            if n > 1e-6:
                axes.append(v / n)
    best = 9.0
    for L in axes:
        ra = np.sum(ha * np.abs(A.T @ L))
        rb = np.sum(hb * np.abs(B.T @ L))
        o = ra + rb - abs(d @ L)
        if o <= 0:
            return 0.0
        best = min(best, o)
    return best


def severed(me_ob, rig):
    """Кости, отрубленные к текущему кадру (gore.sever прячет их маской cut_*),
    со всеми детьми: их коробки не считаются."""
    out = set()
    for mod in me_ob.modifiers:
        if mod.type == "MASK" and mod.name.startswith("cut_") and mod.show_render:
            bone = mod.vertex_group[len("cut_"):]
            if bone in rig.data.bones:
                b = rig.data.bones[bone]
                out.add(b.name)
                out.update(c.name for c in b.children_recursive)
    return out


def item_points(ob):
    """Уникальные вершины предмета (N, 3) в его локальных осях."""
    n = len(ob.data.vertices)
    co = np.empty(n * 3, dtype=np.float64)
    ob.data.vertices.foreach_get("co", co)
    return np.unique(np.round(co.reshape(n, 3), 4), axis=0)


def item_skip(ob):
    """Части, которые предмет может задевать: кулак (предплечье), что его держит;
    для предмета на другой кости (не грудь/таз) — сама эта кость."""
    skip = set()
    pb = ob.parent_bone if ob.parent_type == "BONE" else ""
    if pb.startswith("hand."):
        skip.add((ob.parent.name, "arm_lo." + pb.split(".")[1]))
    elif pb and pb not in ("chest", "hips"):
        skip.add((ob.parent.name, pb))
    return skip


def frame_parts(box_list, near=None, radius=None, reach=None):
    """Для текущего кадра: [(риг, часть, мир→кость 4×4, lo, hi)] видимых тел.
    near/radius — отбросить ригов дальше radius от точки near; reach — ещё и
    части, до коробки которых от near дальше reach (предмет не дотянется ни
    при каком повороте вокруг near)."""
    out = []
    for rig, me_ob, parts in box_list:
        if rig.hide_render or me_ob.hide_render:
            continue
        rw = np.array(rig.matrix_world)
        if near is not None:
            c = rw[:3, 3] + rw[:3, 2] * 1.0
            if np.linalg.norm(c - near) > radius + 1.6:
                continue
        for part, (lo, hi) in parts.items():
            fwd = rw @ np.array(rig.pose.bones[part].matrix)
            if reach is not None and near is not None:
                c = fwd[:3, :3] @ ((lo + hi) * 0.5) + fwd[:3, 3]
                r = float(np.linalg.norm(fwd[:3, :3] @ ((hi - lo) * 0.5)))
                if np.linalg.norm(c - near) > reach + r:
                    continue
            out.append((rig.name, part, np.linalg.inv(fwd), lo, hi))
    return out


def depth(pw, fparts, skip=()):
    """Глубина входа точек pw (..., N, 3) мира в коробки fparts.
    Возвращает (глубины (...), номер худшей части в fparts (...), −1 — нет)."""
    shp = pw.shape[:-2]
    best = np.zeros(shp)
    who = np.full(shp, -1, dtype=int)
    for k, (rig, part, inv, lo, hi) in enumerate(fparts):
        if (rig, part) in skip:
            continue
        q = pw @ inv[:3, :3].T + inv[:3, 3]
        inside = np.all((q > lo) & (q < hi), axis=-1)
        if not inside.any():
            continue
        d = np.minimum(q - lo, hi - q).min(axis=-1)
        d = np.where(inside, d, 0.0).max(axis=-1)
        upd = d > best
        best = np.where(upd, d, best)
        who = np.where(upd, k, who)
    return best, who
