"""Автоматический хват: оружие в руке не проходит сквозь тела — ни своё, ни чужие.

После того как шот расставил все ключи (позы, удары, fidget, regrip), settle()
проходит кадры и для каждого предмета в кулаке ищет поворот вокруг оси кисти
(та же ось, что у items.regrip — поперёк ладони), при котором ни одна точка
предмета не входит в коробки частей тела (хитбоксы, см. hitbox). Поворот
выбирается как можно меньше и меняется плавно (не быстрее max_rate °/кадр,
динамическим программированием по всем кадрам сразу): если на кадре 60 рука
с мечом чешет затылок, клинок начнёт отворачиваться заранее и вернётся после.

Вызывается в render_shot.py и check_contacts.py сразу после build() шота —
в самих шотах ничего делать не нужно. Отключить для предмета: ob["grip_free"] = 0.
"""

import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from . import hitbox

STEP_DEG = 5.0
GRID = np.arange(-180.0, 180.0, STEP_DEG)      # кандидаты поворота, °
TOL = 0.02          # м: допустимый заход (проверка ругается с 0,035)
MAX_RATE = 36.0     # °/кадр (на резком замахе хват успевает провернуться)
W_ANGLE = 1.0       # цена градуса поворота
W_TURN = 0.6        # цена градуса изменения между кадрами
PENALTY = 1e5       # цена метра захода сверх TOL


def _held_items():
    """Предметы в кулаке (кость hand.*): поворот вокруг оси кисти."""
    out = []
    for ob in bpy.data.objects:
        if not hitbox.is_item(ob):
            continue
        if ob.parent_type != "BONE" or not ob.parent_bone.startswith("hand."):
            continue
        nm = (ob.name + " " + " ".join(m.name for m in ob.data.materials if m)).lower()
        if "shield" in nm or ob.get("grip_free", 1) == 0:
            continue
        out.append(ob)
    return out


def _fly_items():
    """Летящие предметы (брошенный меч, топор в полёте, меч со стойки в руку):
    без родителя, с ключами положения. Поворот — вокруг нормали спрайта (своя
    ось Z): кувырок в плоскости предмета, как в игре."""
    out = []
    for ob in bpy.data.objects:
        if not hitbox.is_item(ob) or ob.parent is not None or ob.get("grip_free", 1) == 0:
            continue
        ad = ob.animation_data
        if ad is None or ad.action is None:
            continue
        if any(fc.data_path == "location" for fc in _fcurves(ob)):
            out.append(ob)
    return out


def _back_items():
    """Предметы на спине (кость chest/hips): поворот вокруг нормали спрайта
    около центра предмета — топор остаётся плашмя на спине, но рукоять
    отходит от таза, когда он садится или ложится."""
    out = []
    for ob in bpy.data.objects:
        if not hitbox.is_item(ob) or ob.get("grip_free", 1) == 0:
            continue
        if ob.parent_type == "BONE" and ob.parent_bone in ("chest", "hips"):
            out.append(ob)
    return out


def _skip(ob):
    """Части тела, которые предмет может задевать: кулак, что его держит, и
    ob["grip_skip"] = ["Риг:часть", …] (рука, что бросает/ловит)."""
    sk = set(hitbox.item_skip(ob))
    for t in ob.get("grip_skip", []):
        rig, part = str(t).split(":")
        sk.add((rig, part))
    return sk


def _rx(deg):
    """(C, 3, 3) поворотов вокруг X."""
    r = np.radians(deg)
    c, s = np.cos(r), np.sin(r)
    m = np.zeros((len(deg), 3, 3))
    m[:, 0, 0] = 1
    m[:, 1, 1], m[:, 1, 2] = c, -s
    m[:, 2, 1], m[:, 2, 2] = s, c
    return m


def _rz(deg):
    """(C, 3, 3) поворотов вокруг Z."""
    r = np.radians(deg)
    c, s = np.cos(r), np.sin(r)
    m = np.zeros((len(deg), 3, 3))
    m[:, 2, 2] = 1
    m[:, 0, 0], m[:, 0, 1] = c, -s
    m[:, 1, 0], m[:, 1, 1] = s, c
    return m


def _viterbi(cost, max_step):
    """cost (F, C) → путь индексов по кругу C с шагом не больше max_step ячеек."""
    F, C = cost.shape
    idx = np.arange(C)
    dd = np.abs(idx[:, None] - idx[None, :])
    dd = np.minimum(dd, C - dd)                       # круговая разница, ячейки
    trans = np.where(dd <= max_step, dd * STEP_DEG * W_TURN, np.inf)
    acc = cost[0].copy()
    back = np.zeros((F, C), dtype=int)
    for f in range(1, F):
        tot = acc[:, None] + trans                    # (из, в)
        back[f] = np.argmin(tot, axis=0)
        acc = tot[back[f], idx] + cost[f]
    path = np.zeros(F, dtype=int)
    path[-1] = int(np.argmin(acc))
    for f in range(F - 1, 0, -1):
        path[f - 1] = back[f, path[f]]
    return path


HEAVY = ("CLOTH", "SOFT_BODY", "PARTICLE_SYSTEM", "FLUID", "DYNAMIC_PAINT", "COLLISION")


class light_eval:
    """На время перебора кадров выключить тяжёлое (ткань, частицы): для
    хитбоксов нужны только кости и положения предметов. Потом вернуть."""

    def __enter__(self):
        self.off = []
        for ob in bpy.data.objects:
            for m in getattr(ob, "modifiers", []):
                if m.type in HEAVY and m.show_viewport:
                    m.show_viewport = False
                    self.off.append(m)
        return self

    def __exit__(self, *exc):
        for m in self.off:
            m.show_viewport = True
        return False


def settle(frames=None, *, log=True):
    """Подобрать хват всех предметов на кадрах frames=(f0, f1)."""
    with light_eval():
        return _settle(frames, log=log)


def _settle(frames=None, *, log=True):
    """Подобрать хват всех предметов в руках на кадрах frames=(f0, f1)."""
    if os.environ.get("MCFILM_NO_GRIP"):
        return {}
    sc = bpy.context.scene
    f0, f1 = frames or (sc.frame_start, sc.frame_end)
    items = ([(ob, "hand") for ob in _held_items()] + [(ob, "fly") for ob in _fly_items()]
             + [(ob, "back") for ob in _back_items()])
    if not items:
        return {}
    boxes = hitbox.boxes(hitbox.bodies())
    rots = {"hand": _rx(GRID), "fly": _rz(GRID), "back": _rz(GRID)}   # (C, 3, 3)
    data = {}
    for ob, mode in items:
        pts = hitbox.item_points(ob)
        cen = pts.mean(axis=0)
        rad = float(np.linalg.norm(pts - cen, axis=1).max())
        data[ob.name] = dict(ob=ob, mode=mode, pts=pts, rad=rad, skip=_skip(ob), cen=cen,
                             cost=[], base=[], worst0=0.0,
                             pref=_pref_fn(ob) if mode == "hand" else (lambda f: 0.0))
    frames_list = list(range(f0, f1 + 1))
    keep = sc.frame_current
    for f in frames_list:
        sc.frame_set(f)
        for d in data.values():
            ob = d["ob"]
            loc, q, s = ob.matrix_basis.decompose()
            d["base"].append((tuple(loc), tuple(q), tuple(s)))
            pref = d["pref"](f)
            dev = np.abs((GRID - pref + 180.0) % 360.0 - 180.0) * W_ANGLE
            if ob.hide_render or ob.hide_get():
                d["cost"].append(dev)
                d.setdefault("over", []).append(np.zeros(len(GRID)))
                continue
            P = np.array(ob.matrix_world @ ob.matrix_basis.inverted())
            if d["mode"] == "hand":
                # вокруг оси кисти (X кости): Rx(δ) · R(q) · S
                A = P @ np.array(Matrix.Translation(loc))
                B = np.array(q.to_matrix()) @ np.diag(tuple(s))
            else:
                # вокруг своей нормали: R(q) · Rz(δ) · S (на спине — около центра)
                A = P @ np.array(Matrix.Translation(loc)) @ np.array(q.to_matrix().to_4x4())
                B = np.diag(tuple(s))
            local = d["pts"] @ B.T                                   # (N, 3)
            if d["mode"] == "back":
                c = B @ d["cen"]
                cand = np.einsum("cij,nj->cni", rots["back"], local - c) + c
            else:
                cand = np.einsum("cij,nj->cni", rots[d["mode"]], local)  # (C, N, 3)
            pw = cand @ A[:3, :3].T + A[:3, 3]
            near = A[:3, 3]
            fparts = hitbox.frame_parts(boxes, near=near, radius=d["rad"])
            dep, _who = hitbox.depth(pw, fparts, d["skip"])
            d["worst0"] = max(d["worst0"], float(dep[np.argmin(np.abs(GRID))]))
            over = np.maximum(dep - TOL, 0.0)
            d["cost"].append(dev + over * PENALTY)
            d.setdefault("over", []).append(over)
    sc.frame_set(keep)

    report = {}
    max_step = int(math.ceil(MAX_RATE / STEP_DEG))
    zero = int(np.argmin(np.abs(GRID)))
    for name, d in data.items():
        cost = np.array(d["cost"])
        path = _viterbi(cost, max_step)
        ang = GRID[path]
        over = d.get("over")
        bad = []
        if over:
            ov = np.array(over)
            bad = [frames_list[i] for i in range(len(path)) if ov[i, path[i]] > 1e-6]
        if not np.any(path != zero):
            report[name] = (0.0, d["worst0"], bad)
            continue
        _apply(d["ob"], frames_list, d["base"], ang, d["mode"], d["cen"])
        report[name] = (float(np.abs(ang).max()), d["worst0"], bad)
        if os.environ.get("MCFILM_GRIP_DEBUG"):
            print(f"[grip] {name} углы: " + " ".join(
                f"{frames_list[i]}:{ang[i]:.0f}" for i in range(0, len(path), 3)), flush=True)
        if log:
            on = [frames_list[i] for i in range(len(path)) if path[i] != zero]
            print(f"[grip] {name}: до {np.abs(ang).max():.0f}° на кадрах "
                  f"{on[0]}–{on[-1]} (было до {d['worst0'] * 100:.1f} см)"
                  + (f"; не убрать: {len(bad)} кадр." if bad else ""), flush=True)
    return report


def _pref_fn(ob):
    """Желаемый поворот по кадрам (ключи от anim.swing на риге), иначе 0."""
    if ob.parent is None or ob.parent_type != "BONE":
        return lambda f: 0.0
    side = ob.parent_bone.split(".")[1]
    raw = list(ob.parent.get(f"grip_pref_{side}", []))
    if not raw:
        return lambda f: 0.0
    pairs = sorted(zip(raw[0::2], raw[1::2]))
    fr = np.array([p[0] for p in pairs])
    an = np.array([p[1] for p in pairs])

    def fn(f):
        if f <= fr[0] or f >= fr[-1]:
            return 0.0
        return float(np.interp(f, fr, an))
    return fn


def _apply(ob, frames, base, ang, mode="hand", cen=None):
    """Ключи поворота: на кадрах с поворотом ≠ 0 и по кадру по краям."""
    F = len(frames)
    need = np.zeros(F, dtype=bool)
    nz = np.abs(ang) > 1e-6
    for i in range(F):
        if nz[i] or (i > 0 and nz[i - 1]) or (i + 1 < F and nz[i + 1]):
            need[i] = True
    quat = ob.rotation_mode == "QUATERNION"
    if not quat:
        # Эйлер без ключей поворота — переводим в кватернион (как regrip)
        has_eul = ob.animation_data and ob.animation_data.action and any(
            fc.data_path == "rotation_euler" for fc in _fcurves(ob))
        if not has_eul:
            q0 = ob.rotation_euler.to_quaternion()
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = q0
            quat = True
    prev_q = None
    prev_e = None
    for i in range(F):
        if not need[i]:
            continue
        loc, q, sc_ = base[i]
        if mode == "hand":
            qn = Quaternion((1.0, 0.0, 0.0), math.radians(float(ang[i]))) @ Quaternion(q)
        else:
            rz = Quaternion((0.0, 0.0, 1.0), math.radians(float(ang[i])))
            qn = Quaternion(q) @ rz
            if mode == "back":
                # поворот около центра предмета: сдвинуть начало координат
                c = Vector(tuple(cen[k] * sc_[k] for k in range(3)))
                ob.location = Vector(loc) + Quaternion(q) @ (c - rz @ c)
                ob.keyframe_insert("location", frame=frames[i])
        if quat:
            if prev_q is not None and prev_q.dot(qn) < 0:
                qn = -qn
            prev_q = qn
            ob.rotation_quaternion = qn
            ob.keyframe_insert("rotation_quaternion", frame=frames[i])
        else:
            e = qn.to_euler(ob.rotation_mode, prev_e) if prev_e else qn.to_euler(ob.rotation_mode)
            prev_e = e
            ob.rotation_euler = e
            ob.keyframe_insert("rotation_euler", frame=frames[i])
    for fc in _fcurves(ob):
        if fc.data_path.startswith("rotation") or (mode == "back" and fc.data_path == "location"):
            for kp in fc.keyframe_points:
                f = int(round(kp.co[0]))
                if frames[0] <= f <= frames[-1] and need[f - frames[0]]:
                    kp.interpolation = "LINEAR"
            fc.update()


def _fcurves(ob):
    from . import tex
    return tex.fcurves(ob)
