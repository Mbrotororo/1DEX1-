"""Стрелы: залпы по дуге, попадания в землю и в тела, горящие стрелы.

    from mcfilm import arrows
    a = arrows.shot("Arw01", (0, -35, Z+17), (3, -60, Z-8), 120, time=1.6)
    arrows.volley("Volley1", shooters, targets, 120, time=(1.4, 1.9), seed=3)
    arrows.hit_body(a, zombie, "chest")   # стрела торчит из зомби и едет с ним

Модель — как в игре: два скрещённых квадрата, текстура сущности стрелы
(entity/projectiles/arrow.png, полоса 16×5 px: оперение слева, наконечник
справа). Ось стрелы — +X объекта. Полёт — баллистика (g = 9,81), стрела
всегда смотрит по скорости, воткнувшись — дрожит и стоит.
"""

import math
import os
import random

import bpy
import numpy as np
from mathutils import Quaternion, Vector

from . import blocks, blood, look, paths, sfx, tex

FPS = 24
G = 9.81
LENGTH = 0.5          # м: стрела в игре — полблока


def _material():
    m = bpy.data.materials.get("arrow_entity")
    if m is not None:
        return m
    img = tex.image(os.path.join(paths.ASSETS, "01_weapons", "3d", "projectiles", "arrow.png"))
    return tex.material("arrow_entity", img, alpha="CLIP", roughness=0.8, specular=0.1)


def _mesh():
    me = bpy.data.meshes.get("arrow_entity_mesh")
    if me is not None:
        return me
    L = LENGTH
    h = L * 5 / 16 / 2
    x0, x1 = -L * 0.85, L * 0.15         # остриё чуть впереди начала (втыкается)
    v = [(x0, 0, -h), (x1, 0, -h), (x1, 0, h), (x0, 0, h),
         (x0, -h, 0), (x1, -h, 0), (x1, h, 0), (x0, h, 0)]
    f = [(0, 1, 2, 3), (4, 5, 6, 7)]
    me = bpy.data.meshes.new("arrow_entity_mesh")
    me.from_pydata(v, [], f)
    u0, u1 = 0.0, 16 / 32
    v0, v1 = 1 - 5 / 32, 1.0
    uv = me.uv_layers.new(name="UVMap")
    q = [u0, v0, u1, v0, u1, v1, u0, v1]
    uv.data.foreach_set("uv", q + q)
    me.materials.append(_material())
    return me


def _quat_along(d):
    return Vector(d).normalized().to_track_quat("X", "Z")


def _flame(name, arrow, coll):
    """Пламя на стреле: маленький огонь-крест и оранжевый огонёк."""
    m = blocks.block_material("fire_0", alpha="CLIP", emission=2.2, key="mc_fire_lit")
    mesh = blocks._Mesh()
    blocks._cross(mesh, (-0.5, -0.5, 0.0), m)
    fl = mesh.build(f"{name}_flame", coll)
    fl.parent = arrow
    fl.location = (-0.05, 0, -0.05)
    fl.scale = (0.32, 0.32, 0.32)
    fl.visible_shadow = False
    lt = look.point(f"{name}_fire", (0, 0, 0), color=(1.0, 0.55, 0.2), power=25.0, radius=0.1)
    lt.parent = arrow
    lt.location = (0, 0, 0.05)
    return fl, lt


def _key_vis(ob, f_on, f_off=None):
    keys = [(f_on - 1, True), (f_on, False)]
    if f_off is not None:
        keys += [(f_off, False), (f_off + 1, True)]
    for fr, hid in keys:
        ob.hide_render = hid
        ob.hide_viewport = hid
        ob.keyframe_insert("hide_render", frame=fr)
        ob.keyframe_insert("hide_viewport", frame=fr)
    for fc in tex.fcurves(ob):
        if fc.data_path.startswith("hide_"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def shot(name, p0, p1, frame, *, time=None, speed=28.0, fire=False, stick=True, sound=True,
         stay=None, collection=None, quiver=True, seed=0):
    """Одна стрела из p0 в p1, вылет в кадр frame. time — секунд в полёте
    (по умолчанию из скорости по прямой). stay — сколько кадров торчит после
    попадания (None — до конца). Возвращает объект стрелы; arrow["hit"] —
    кадр попадания, arrow["dir"] — направление в момент попадания."""
    rnd = random.Random(seed)
    coll = collection or blood._coll("Arrows")
    p0, p1 = np.array(p0, float), np.array(p1, float)
    if time is None:
        time = max(0.25, np.linalg.norm(p1 - p0) / speed)
    n = max(2, int(round(time * FPS)))
    T = n / FPS
    g = np.array((0, 0, -G))
    v0 = (p1 - p0 - 0.5 * g * T * T) / T
    ob = bpy.data.objects.new(name, _mesh())
    coll.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    fr = np.arange(frame, frame + n + 1, dtype=float)
    t = (fr - frame) / FPS
    P = p0[None, :] + v0[None, :] * t[:, None] + 0.5 * g[None, :] * (t * t)[:, None]
    V = v0[None, :] + g[None, :] * t[:, None]
    Q = np.array([tuple(_quat_along(v)) for v in V])
    for i in range(1, len(Q)):
        if np.dot(Q[i], Q[i - 1]) < 0:
            Q[i] = -Q[i]
    hit = frame + n
    if stick:
        # дрожит, воткнувшись: покачивание вокруг острия, затухает
        d_hit = V[-1] / np.linalg.norm(V[-1])
        side = np.cross(d_hit, (0, 0, 1))
        if np.linalg.norm(side) < 1e-3:
            side = np.array((1.0, 0, 0))
        side /= np.linalg.norm(side)
        q_hit = Quaternion(tuple(Q[-1]))
        extra_f, extra_p, extra_q = [], [], []
        if quiver:
            for k, a in enumerate((5.0, -4.0, 3.0, -2.0, 1.0, 0.0)):
                qq = Quaternion(Vector(side), math.radians(a)) @ q_hit
                extra_f.append(hit + 1 + k)
                extra_p.append(P[-1])
                extra_q.append(tuple(qq))
        last = stay if stay is not None else None
        if extra_f:
            fr = np.concatenate([fr, np.array(extra_f, float)])
            P = np.vstack([P, np.array(extra_p)])
            Qe = np.array(extra_q)
            for i in range(len(Qe)):
                ref = Q[-1] if i == 0 else Qe[i - 1]
                if np.dot(Qe[i], ref) < 0:
                    Qe[i] = -Qe[i]
            Q = np.vstack([Q, Qe])
        if last is not None:
            _key_vis(ob, frame, hit + last)
        else:
            _key_vis(ob, frame)
    else:
        _key_vis(ob, frame, hit)
    for i in range(3):
        blood._key_array(ob, "location", i, fr, P[:, i])
    for i in range(4):
        blood._key_array(ob, "rotation_quaternion", i, fr, Q[:, i])
    ob["hit"] = int(hit)
    ob["dir"] = list(V[-1] / np.linalg.norm(V[-1]))
    ob["end"] = list(P[n])
    if fire:
        fl, lt = _flame(name, ob, coll)
        _key_vis(fl, frame)
        lt.data.energy = 0.0
        lt.data.keyframe_insert("energy", frame=frame - 1)
        lt.data.energy = 25.0
        lt.data.keyframe_insert("energy", frame=frame)
    if sound:
        sfx.at(frame, "random/bow", pos=tuple(p0), vol=0.5, pitch=rnd.uniform(0.9, 1.15))
        if stick:
            sfx.at(hit, f"random/bowhit{rnd.randint(1, 4)}", pos=tuple(p1), vol=0.5)
    return ob


def volley(name, sources, targets, frame, *, time=(1.3, 1.8), stagger=6, fire=False, seed=0,
           sound_every=3, stay=None, collection=None):
    """Залп: из каждой точки sources по стреле в случайную точку targets
    (список точек или функция rnd → точка). Возвращает список стрел."""
    rnd = random.Random(seed)
    out = []
    for k, s in enumerate(sources):
        tgt = targets(rnd) if callable(targets) else targets[rnd.randrange(len(targets))]
        f = frame + rnd.randint(0, stagger)
        a = shot(f"{name}_{k:03d}", s, tgt, f, time=rnd.uniform(*time), fire=fire,
                 sound=(k % sound_every == 0), stay=stay, collection=collection,
                 seed=seed * 1000 + k)
        out.append(a)
    return out


def hit_body(arrow, ch, bone="chest", *, depth=0.12):
    """Стрела, попавшая в тело, торчит из кости bone и двигается вместе с ней:
    летящая стрела прячется в кадр попадания, вместо неё — копия на кости."""
    rig = ch.rig if hasattr(ch, "rig") else ch.ch.rig
    hit = int(arrow["hit"])
    sc = bpy.context.scene
    sc.frame_set(hit)
    bpy.context.view_layer.update()
    M = arrow.matrix_world.copy()
    d = Vector(arrow["dir"])
    M.translation = M.translation + d * depth
    stuck = bpy.data.objects.new(arrow.name + "_in", arrow.data)
    arrow.users_collection[0].objects.link(stuck)
    stuck.parent = rig
    stuck.parent_type = "BONE"
    stuck.parent_bone = bone
    bpy.context.view_layer.update()
    stuck.matrix_world = M
    _key_vis(stuck, hit + 1)
    # летящую — убрать с кадра попадания
    for fr, hid in ((hit, False), (hit + 1, True)):
        arrow.hide_render = hid
        arrow.hide_viewport = hid
        arrow.keyframe_insert("hide_render", frame=fr)
        arrow.keyframe_insert("hide_viewport", frame=fr)
    for fc in tex.fcurves(arrow):
        if fc.data_path.startswith("hide_"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    for c in arrow.children:          # пламя
        c.parent = stuck
        c.matrix_parent_inverse.identity()
    return stuck


def fire_patch(name, cells, f0, *, spread=4, seed=0, light=True, collection=None):
    """Огонь на блоках (крыша): cells — [(x, y, z)] углы блоков над поверхностью,
    загораются по очереди начиная с f0 (по spread кадров)."""
    rnd = random.Random(seed)
    coll = collection or blood._coll(f"Fire_{name}")
    m = blocks.block_material("fire_0", alpha="CLIP", emission=2.2, key="mc_fire_lit")
    out = []
    for k, (x, y, z) in enumerate(cells):
        mesh = blocks._Mesh()
        blocks._cross(mesh, (-0.5, -0.5, 0.0), m)
        ob = mesh.build(f"{name}_{k:03d}", coll)
        ob.location = (x + 0.5, y + 0.5, z)
        ob.visible_shadow = False
        f = f0 + k * spread + rnd.randint(0, spread)
        # растёт из маленького язычка
        for fr, s in ((f - 1, 0.0), (f, 0.3), (f + 8, 1.0)):
            ob.scale = (s, s, s)
            ob.keyframe_insert("scale", frame=fr)
        out.append(ob)
        if light and k % 3 == 0:
            lt = look.point(f"{name}_L{k:03d}", (x + 0.5, y + 0.5, z + 0.6),
                            color=(1.0, 0.5, 0.18), power=0.0, radius=0.4)
            for fr, e in ((f - 1, 0.0), (f + 8, 260.0)):
                lt.data.energy = e
                lt.data.keyframe_insert("energy", frame=fr)
            out.append(lt)
        if k % 4 == 0:
            sfx.at(f, "fire/ignite", pos=(x, y, z), vol=0.3)
    return out
