"""Погода как в игре: дождь (полосы rain.png вокруг камеры) и молния.

Дождь в Minecraft — вертикальные квады в каждом столбце блоков вокруг игрока,
текстура rain.png ползёт вниз. Здесь так же: сетка квадов радиусом radius
вокруг пустышки view (её ставит look.view_proxy — она всегда в активной
камере), каждый квад повёрнут к центру, текстура едет вниз по драйверу кадра.

Молния — как LightningBoltRenderer: ломаная из светящихся столбиков сверху
вниз с ответвлениями, мигает 2–3 раза; вспышка освещает всё вокруг, гром
приходит с задержкой по расстоянию."""

import math
import random

import bpy
from mathutils import Vector

from . import sfx, tex

FPS = 24


def _rain_material(name, *, color, emission, alpha, speed):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    img = tex.image("13_environment/rain.png")
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Closest"
    t.extension = "REPEAT"
    uv = nt.nodes.new("ShaderNodeUVMap")
    mp = nt.nodes.new("ShaderNodeMapping")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = alpha
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = emission
    nt.links.new(t.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    # текстура ползёт вниз: v растёт с кадром
    sock = mp.inputs["Location"]
    d = sock.driver_add("default_value", 1).driver
    d.type = "SCRIPTED"
    d.expression = f"frame * {speed / FPS:.5f}"
    mat.surface_render_method = "BLENDED"
    mat.use_transparent_shadow = True
    mat.use_backface_culling = False
    return mat


def rain(name, frames, view, *, radius=9.0, step=1.0, z0=-5.0, z1=10.0, speed=2.6,
         color=(0.62, 0.68, 0.85), emission=0.32, alpha=0.75, seed=0, lean=0.0,
         inner=2.4, collection=None, fade=None):
    """Дождь вокруг активной камеры. view — пустышка look.view_proxy (дождь
    едет за ней). speed — сколько высот текстуры (4 м) в секунду проезжает
    (2,6 ≈ 10 м/с). lean — наклон струй от ветра (м по x на метр высоты).
    inner — радиус пустого круга у камеры: ближние струи иначе — толстые
    светлые полосы во весь кадр, за ними не видно героев.
    Виден на кадрах frames (f0, f1). fade=(fa, fb[, rest]) — стихает: с кадра fa
    струи плавно бледнеют до доли rest (0 — совсем нет) к кадру fb. → объект."""
    rnd = random.Random(seed)
    mat = _rain_material(f"{name}_mat", color=color, emission=emission, alpha=alpha,
                         speed=speed)
    verts, faces, uvs = [], [], []
    n = int(radius / step)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = i * step + rnd.uniform(-0.2, 0.2), j * step + rnd.uniform(-0.2, 0.2)
            r = math.hypot(x, y)
            if r < inner or r > radius:
                continue
            # квад поперёк луча к центру: камера видит его лицом
            tx, ty = -y / r * 0.5 * step, x / r * 0.5 * step
            k = len(verts)
            verts += [(x - tx + lean * z0, y - ty, z0), (x + tx + lean * z0, y + ty, z0),
                      (x + tx + lean * z1, y + ty, z1), (x - tx + lean * z1, y - ty, z1)]
            faces.append((k, k + 1, k + 2, k + 3))
            u0 = rnd.random()
            v0 = rnd.random() * 4.0
            # 1 блок по ширине — вся ширина текстуры; по высоте 4 м — одна высота
            uvs += [u0, v0 + z0 / 4.0, u0 + 1.0, v0 + z0 / 4.0,
                    u0 + 1.0, v0 + z1 / 4.0, u0, v0 + z1 / 4.0]
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.visible_shadow = False
    c = ob.constraints.new("COPY_LOCATION")
    c.target = view
    f0, f1 = frames
    for fr, hid in ((f0 - 1, True), (f0, False), (f1 + 1, True)):
        ob.hide_render = ob.hide_viewport = hid
        ob.keyframe_insert("hide_render", frame=fr)
        ob.keyframe_insert("hide_viewport", frame=fr)
    if fade:
        fa, fb = fade[0], fade[1]
        rest = fade[2] if len(fade) > 2 else 0.0
        mul = next(n for n in mat.node_tree.nodes if n.type == "MATH")
        sock = mul.inputs[1]
        for fr, val in ((fa, alpha), (fb, alpha * rest)):
            sock.default_value = val
            sock.keyframe_insert("default_value", frame=fr)
        sock.default_value = alpha             # ключи — Безье: плавно и в начале, и в конце
    return ob


def rain_sound(frames, *, vol=0.5, every=96, seed=0, fade=None):
    """Шум дождя «в голове» зрителя: петли rain1..8 внахлёст. fade=(fa, fb) —
    к кадру fb стихает совсем."""
    rnd = random.Random(seed)
    f0, f1 = frames
    f = f0
    while f < f1 and (not fade or f < fade[1]):
        sfx.at(f, f"ambient/weather/rain{rnd.randint(1, 8)}", vol=vol, flat=True, var=0.03,
               fade=tuple(fade[:2]) if fade else None)
        f += every


def _bolt_material():
    mat = bpy.data.materials.get("LightningBolt")
    if mat:
        return mat
    mat = bpy.data.materials.new("LightningBolt")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.72, 0.74, 1.0, 1.0)
    em.inputs["Strength"].default_value = 40.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    mat.diffuse_color = (0.8, 0.8, 1.0, 1.0)
    return mat


def _box_along(verts, faces, a, b, w):
    d = b - a
    L = d.length
    if L < 1e-4:
        return
    q = d.to_track_quat("Z", "Y")
    k = len(verts)
    for z in (0.0, L):
        for x, y in ((-w, -w), (w, -w), (w, w), (-w, w)):
            verts.append(tuple(a + q @ Vector((x, y, z))))
    faces += [(k, k + 1, k + 2, k + 3), (k + 4, k + 7, k + 6, k + 5),
              (k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 6, k + 2),
              (k + 2, k + 6, k + 7, k + 3), (k + 3, k + 7, k + 4, k + 0)]


def bolt(name, ground, frame, *, height=60.0, seed=0, flashes=(0, 3, 6), width=0.22,
         light=4.0e6, listener=None, thunder=True, collection=None):
    """Молния бьёт в точку ground (x, y, z) в кадр frame. flashes — сдвиги
    кадров, в которые она вспыхивает (между ними — гаснет). light — мощность
    вспышки (Вт). listener — точка, откуда считать задержку грома (камера).
    → (объект молнии, лампа вспышки)."""
    rnd = random.Random(seed)
    g = Vector(ground)
    top = g + Vector((rnd.uniform(-6, 6), rnd.uniform(-6, 6), height))
    n = 12
    pts = []
    off = Vector((0.0, 0.0, 0.0))
    for i in range(n + 1):
        t = i / n
        p = top.lerp(g, t)
        if 0 < i < n:
            off += Vector((rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), 0.0))
            off *= 0.75
            p = p + off * (1.0 - t * 0.6)
        pts.append(p)
    verts, faces = [], []
    for a, b in zip(pts, pts[1:]):
        _box_along(verts, faces, a, b, width)
    # ответвления: от пары узлов вбок-вниз, тоньше
    for _ in range(3):
        i = rnd.randint(2, n - 4)
        p = pts[i]
        q = p
        for _k in range(3):
            q2 = q + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), -rnd.uniform(3, 6)))
            _box_along(verts, faces, q, q2, width * 0.6)
            q = q2
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    me.materials.append(_bolt_material())
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.visible_shadow = False
    # мигание
    on = set()
    for s in flashes:
        on.update({frame + s, frame + s + 1})
    f_last = max(on) + 1
    for fr in range(frame - 1, f_last + 1):
        hid = fr not in on
        ob.hide_render = ob.hide_viewport = hid
        ob.keyframe_insert("hide_render", frame=fr)
        ob.keyframe_insert("hide_viewport", frame=fr)
    # вспышка: точечный свет на середине высоты + затухание
    ld = bpy.data.lights.new(f"{name}_flash", "POINT")
    ld.color = (0.75, 0.78, 1.0)
    ld.shadow_soft_size = 6.0
    li = bpy.data.objects.new(f"{name}_flash", ld)
    (collection or bpy.context.scene.collection).objects.link(li)
    li.location = tuple(g.lerp(top, 0.35))
    keys = [(frame - 1, 0.0)]
    for s in flashes:
        keys += [(frame + s, light), (frame + s + 2, light * 0.15)]
    keys += [(f_last + 6, 0.0)]
    for fr, e in sorted(keys):
        ld.energy = e
        ld.keyframe_insert("energy", frame=fr)
    if thunder:
        dist = (g - Vector(listener)).length if listener is not None else 60.0
        delay = round(dist / 343.0 * FPS)
        sfx.at(frame + delay, f"ambient/weather/thunder{rnd.randint(1, 3)}",
               vol=1.0 if dist < 80 else 0.7, flat=True, var=0.05)
    return ob, li


def flash_sky(frame, *, flashes=(0, 3, 6), strength=4.0, name="SkyFlash"):
    """Небо вспыхивает (молния за облаками): мощная площадная лампа сверху."""
    ld = bpy.data.lights.get(name)
    if ld is None:
        ld = bpy.data.lights.new(name, "AREA")
        ld.shape = "DISK"
        ld.size = 400.0
        ld.color = (0.7, 0.75, 1.0)
        ob = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0.0, 0.0, 400.0)
        ld.energy = 0.0
        ld.keyframe_insert("energy", frame=0)
    base = 1.0e7 * strength
    for s in flashes:
        for fr, e in ((frame + s - 1, 0.0), (frame + s, base), (frame + s + 2, base * 0.2),
                      (frame + s + 4, 0.0)):
            ld.energy = e
            ld.keyframe_insert("energy", frame=fr)
    return ld
