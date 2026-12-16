"""Частицы как в Minecraft: плоские пиксельные спрайты, всегда лицом к камере.

Каждая частица — свой объект-плоскость (меш общий), у объекта свойства
birth и life (кадры). Материал сам выбирает кадр анимации спрайта по возрасту
частицы, поэтому у каждой частицы своя фаза, а меш и материал одни на всех.

    particles.smoke("Chimney", (30, 14, 104), frames=(1, 144), camera=cam)
    particles.burst("Poof", (0, 0, 1), frame=40, kind="poof", camera=cam)
"""

import math
import random

import bpy

from . import paths, tex

# набор спрайтов: (имена файлов по порядку жизни, цвет, излучение)
KINDS = {
    "smoke": ([f"big_smoke_{i}" for i in range(12)], (0.82, 0.8, 0.78), 0.0),
    "dark_smoke": ([f"big_smoke_{i}" for i in range(12)], (0.18, 0.17, 0.17), 0.0),
    "poof": ([f"generic_{i}" for i in range(7, -1, -1)], (1.0, 1.0, 1.0), 0.0),
    # фиолетовые искры яйца дракона и портала
    "portal": ([f"generic_{i}" for i in range(7, -1, -1)], (0.75, 0.25, 1.0), 4.0),
    "spark": ([f"generic_{i}" for i in range(7, -1, -1)], (1.0, 0.75, 0.3), 3.0),
    # щепки и древесная пыль (чурбан, топор в пне)
    "chip": ([f"generic_{i}" for i in range(7, -1, -1)], (0.62, 0.46, 0.28), 0.0),
    # белый свет: дракон рассыпается в свет (Легенда, смерть дракона)
    "light": ([f"generic_{i}" for i in range(7, -1, -1)], (1.0, 0.97, 0.88), 9.0),
    # ауры злодеев: клубы чёрного дыма (Тень), тёмно-фиолетовый светящийся (Жнец)
    "explosion": ([f"explosion_{i}" for i in range(16)], (1.0, 1.0, 1.0), 3.5),
    "aura_black": ([f"big_smoke_{i}" for i in range(12)], (0.012, 0.010, 0.016), 0.0),
    "aura_purple": ([f"big_smoke_{i}" for i in range(12)], (0.30, 0.06, 0.70), 1.3),
    # осколки скорлупы яйца дракона: почти чёрные с фиолетовым
    "shell": ([f"generic_{i}" for i in range(7, -1, -1)], (0.10, 0.03, 0.16), 0.5),
    # дыхание дракона Края: клубы фиолетового светящегося облака
    "breath": ([f"big_smoke_{i}" for i in range(12)], (0.62, 0.16, 0.95), 2.2),
}


AUTO_VIEW = "FX_AutoView"


def auto_view():
    """Пустышка «в камере» для спрайтов, которые создаются раньше камер шота
    (ауры злодеев). Камеры к ней подключает wire_auto_view() после build()."""
    ob = bpy.data.objects.get(AUTO_VIEW)
    if ob is None:
        ob = bpy.data.objects.new(AUTO_VIEW, None)
        bpy.context.scene.collection.objects.link(ob)
    return ob


def wire_auto_view(scene=None):
    """Пустышка auto_view() едет за активной камерой: по склейкам (маркеры
    с камерой), иначе за scene.camera."""
    from . import look
    s = scene or bpy.context.scene
    ob = bpy.data.objects.get(AUTO_VIEW)
    if ob is None or ob.constraints:
        return
    cuts = [(m.frame, m.camera) for m in s.timeline_markers if m.camera]
    if not cuts and s.camera:
        cuts = [(1, s.camera)]
    if not cuts:
        return
    proxy = look.view_proxy(cuts, name=AUTO_VIEW + "_wire")
    c = ob.constraints.new("COPY_LOCATION")
    c.target = proxy


def _atlas(kind):
    """Склеить кадры спрайта в вертикальную полоску (кадр 0 — сверху)."""
    names, _, _ = KINDS[kind]
    key = f"atlas_{kind}"
    img = bpy.data.images.get(key)
    if img:
        return img, len(names)
    import numpy as np
    frames = [tex.pixels(tex.image(paths.EFFECTS + f"/{n}.png")) for n in names]
    s = max(f.shape[0] for f in frames)
    out = np.zeros((s * len(frames), s, 4), dtype=np.float32)
    for i, f in enumerate(frames):
        if f.shape[0] != s:                         # 8×8 → 16×16 без сглаживания
            k = s // f.shape[0]
            f = f.repeat(k, 0).repeat(k, 1)
        # строка 0 — нижняя: кадр i кладём сверху вниз
        y0 = s * (len(frames) - 1 - i)
        out[y0:y0 + s] = f
    img = bpy.data.images.new(key, s, s * len(frames), alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(out.ravel())
    img.pack()
    return img, len(frames)


def _frame_driver(sock):
    d = sock.driver_add("default_value").driver
    d.type = "SCRIPTED"
    d.expression = "frame"


def material(kind):
    name = f"particle_{kind}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    img, n = _atlas(kind)
    _, color, emit = KINDS[kind]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "DITHERED"
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N("ShaderNodeOutputMaterial")
    now = N("ShaderNodeValue")
    _frame_driver(now.outputs[0])
    birth = N("ShaderNodeAttribute")
    birth.attribute_type, birth.attribute_name = "OBJECT", "birth"
    life = N("ShaderNodeAttribute")
    life.attribute_type, life.attribute_name = "OBJECT", "life"
    age = N("ShaderNodeMath")
    age.operation = "SUBTRACT"
    L(now.outputs[0], age.inputs[0])
    L(birth.outputs["Fac"], age.inputs[1])
    frac = N("ShaderNodeMath")
    frac.operation = "DIVIDE"
    L(age.outputs[0], frac.inputs[0])
    L(life.outputs["Fac"], frac.inputs[1])
    idx = N("ShaderNodeMath")                       # номер кадра 0..n-1
    idx.operation = "FLOOR"
    sc = N("ShaderNodeMath")
    sc.operation = "MULTIPLY"
    sc.inputs[1].default_value = n - 0.001
    L(frac.outputs[0], sc.inputs[0])
    cl = N("ShaderNodeClamp")
    cl.inputs["Max"].default_value = n - 1
    L(sc.outputs[0], cl.inputs["Value"])
    L(cl.outputs[0], idx.inputs[0])
    # v = (v_local + (n - 1 - idx)) / n
    uv = N("ShaderNodeUVMap")
    sep = N("ShaderNodeSeparateXYZ")
    L(uv.outputs[0], sep.inputs[0])
    inv = N("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = n - 1
    L(idx.outputs[0], inv.inputs[1])
    add = N("ShaderNodeMath")
    add.operation = "ADD"
    L(sep.outputs["Y"], add.inputs[0])
    L(inv.outputs[0], add.inputs[1])
    div = N("ShaderNodeMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = n
    L(add.outputs[0], div.inputs[0])
    comb = N("ShaderNodeCombineXYZ")
    L(sep.outputs["X"], comb.inputs["X"])
    L(div.outputs[0], comb.inputs["Y"])
    t = N("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Closest"
    t.extension = "CLIP"
    L(comb.outputs[0], t.inputs["Vector"])
    # цвет: спрайт × цвет частицы (у дыма свой оттенок у каждой частицы — tint)
    tint = N("ShaderNodeAttribute")
    tint.attribute_type, tint.attribute_name = "OBJECT", "tint"
    mul = N("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L(t.outputs["Color"], mul.inputs["A"])
    mul.inputs["B"].default_value = (*color, 1.0)
    mul2 = N("ShaderNodeMix")
    mul2.data_type = "RGBA"
    mul2.blend_type = "MULTIPLY"
    mul2.inputs["Factor"].default_value = 1.0
    L(mul.outputs["Result"], mul2.inputs["A"])
    L(tint.outputs["Color"], mul2.inputs["B"])
    # прозрачность: альфа спрайта × «живость» (0 до рождения и после смерти)
    alive = N("ShaderNodeMath")
    alive.operation = "LESS_THAN"
    alive.inputs[1].default_value = 1.0
    L(frac.outputs[0], alive.inputs[0])
    born = N("ShaderNodeMath")
    born.operation = "GREATER_THAN"
    born.inputs[1].default_value = 0.0
    L(age.outputs[0], born.inputs[0])
    a1 = N("ShaderNodeMath")
    a1.operation = "MULTIPLY"
    L(alive.outputs[0], a1.inputs[0])
    L(born.outputs[0], a1.inputs[1])
    a2 = N("ShaderNodeMath")
    a2.operation = "MULTIPLY"
    L(a1.outputs[0], a2.inputs[0])
    L(t.outputs["Alpha"], a2.inputs[1])
    gt = N("ShaderNodeMath")                        # пиксельная прозрачность: да / нет
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    L(a2.outputs[0], gt.inputs[0])
    if emit > 0:
        em = N("ShaderNodeEmission")
        em.inputs["Strength"].default_value = emit
        L(mul2.outputs["Result"], em.inputs["Color"])
        shader = em
    else:
        bsdf = N("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 1.0
        L(mul2.outputs["Result"], bsdf.inputs["Base Color"])
        shader = bsdf
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    L(gt.outputs[0], mix.inputs["Fac"])
    L(tr.outputs[0], mix.inputs[1])
    L(shader.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return m


def _quad():
    me = bpy.data.meshes.get("particle_quad")
    if me:
        return me
    me = bpy.data.meshes.new("particle_quad")
    me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [],
                   [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    return me


def _spawn(coll, name, kind, camera, birth, life, tint=(1, 1, 1)):
    me = _quad()
    if not me.materials:
        me.materials.append(material(kind))
    ob = bpy.data.objects.new(name, me)
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = material(kind)
    coll.objects.link(ob)
    ob["birth"], ob["life"], ob["tint"] = float(birth), float(life), list(tint) + [1.0]
    ob.visible_shadow = False
    if camera is not None:
        c = ob.constraints.new("TRACK_TO")
        c.target = camera
        c.track_axis, c.up_axis = "TRACK_Z", "UP_Y"
    # вне жизни объект прячем целиком (дешевле для рендера)
    ob.hide_render = True
    # ключ «до рождения» ставим и на отрицательных кадрах: иначе частицы
    # предпрогона (дым, который уже идёт к началу шота) прятались на кадре 1
    ob.keyframe_insert("hide_render", frame=int(birth) - 1)
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=int(birth))
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=int(birth + life) + 1)
    return ob


def spray(name, origin, direction, frame, *, kind="portal", count=16, speed=(1.5, 3.5),
          spread=18.0, life=(8, 16), size=(0.08, 0.03), gravity=-1.0, camera=None, seed=0,
          radius=0.03, steps=4):
    """Струя частиц конусом (чих искрами, брызги, дыхание): direction — куда,
    spread — полуугол конуса в градусах."""
    from mathutils import Vector
    rnd = random.Random(seed)
    coll = _collection(f"FX_{name}")
    d0 = Vector(direction).normalized()
    # два перпендикуляра к оси конуса
    a = Vector((0, 0, 1)) if abs(d0.z) < 0.9 else Vector((1, 0, 0))
    u = d0.cross(a).normalized()
    w = d0.cross(u).normalized()
    out = []
    for k in range(count):
        lf = rnd.uniform(*life)
        ob = _spawn(coll, f"{name}_{k:03d}", kind, camera, frame, lf,
                    tint=[rnd.uniform(0.8, 1.0)] * 3)
        th = math.radians(spread) * math.sqrt(rnd.random())
        ph = rnd.uniform(0, 2 * math.pi)
        d = (d0 * math.cos(th) + (u * math.cos(ph) + w * math.sin(ph)) * math.sin(th))
        v = rnd.uniform(*speed)
        b = frame + rnd.uniform(0, 2.0)
        p0 = Vector(origin) + (u * math.cos(ph) + w * math.sin(ph)) * radius * rnd.random()
        for i in range(steps + 1):
            t = lf / 24.0 * i / steps
            p = p0 + d * v * t
            ob.location = (p.x, p.y, p.z + 0.5 * gravity * t * t)
            s = size[0] + (size[1] - size[0]) * i / steps
            ob.scale = (s, s, s)
            ob.keyframe_insert("location", frame=b + lf * i / steps)
            ob.keyframe_insert("scale", frame=b + lf * i / steps)
        out.append(ob)
    return out


def _collection(name):
    coll = bpy.data.collections.get(name)
    if not coll:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    return coll


def smoke(name, origin, frames=(1, 240), *, kind="smoke", rate=5.0, life=(40, 70),
          rise=1.6, drift=(0.6, 0.2), size=(0.35, 0.9), spread=0.25, camera=None, seed=0):
    """Струя дыма (труба, костёр, кузница). rate — частиц в секунду,
    rise — м/с вверх, drift — ветер (м/с по x, y), size — (в начале, в конце) м."""
    rnd = random.Random(seed)
    coll = _collection(f"FX_{name}")
    f0, f1 = frames
    f = f0 - max(life)                              # дым уже идёт к началу шота
    k = 0
    out = []
    while f < f1:
        lf = rnd.uniform(*life)
        ob = _spawn(coll, f"{name}_{k:03d}", kind, camera, f, lf,
                    tint=[rnd.uniform(0.85, 1.0)] * 3)
        ox, oy, oz = origin
        p0 = (ox + rnd.uniform(-spread, spread), oy + rnd.uniform(-spread, spread), oz)
        t = lf / 24.0
        wob = rnd.uniform(-0.4, 0.4)
        p1 = (p0[0] + (drift[0] + wob) * t, p0[1] + drift[1] * t, oz + rise * t)
        s0, s1 = size[0] * rnd.uniform(0.8, 1.2), size[1] * rnd.uniform(0.8, 1.2)
        ob.location, ob.scale = p0, (s0, s0, s0)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)
        ob.location, ob.scale = p1, (s1, s1, s1)
        ob.keyframe_insert("location", frame=f + lf)
        ob.keyframe_insert("scale", frame=f + lf)
        for fc in tex.fcurves(ob):
            for kp in fc.keyframe_points:
                if fc.data_path != "hide_render":
                    kp.interpolation = "LINEAR"
                else:
                    kp.interpolation = "CONSTANT"
        out.append(ob)
        f += 24.0 / rate * rnd.uniform(0.6, 1.4)
        k += 1
    return out


def burst(name, origin, frame, *, kind="poof", count=14, speed=(1.0, 3.0), life=(10, 22),
          size=(0.18, 0.12), gravity=-2.0, camera=None, seed=0, radius=0.3):
    """Вспышка частиц во все стороны (смерть моба, телепорт, удар)."""
    rnd = random.Random(seed)
    coll = _collection(f"FX_{name}")
    out = []
    for k in range(count):
        lf = rnd.uniform(*life)
        ob = _spawn(coll, f"{name}_{k:03d}", kind, camera, frame, lf,
                    tint=[rnd.uniform(0.8, 1.0)] * 3)
        th, ph = rnd.uniform(0, 2 * math.pi), math.acos(rnd.uniform(-1, 1))
        d = (math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))
        v = rnd.uniform(*speed)
        ox, oy, oz = origin
        p0 = (ox + d[0] * radius, oy + d[1] * radius, oz + d[2] * radius)
        steps = 4
        for i in range(steps + 1):
            t = lf / 24.0 * i / steps
            ob.location = (p0[0] + d[0] * v * t, p0[1] + d[1] * v * t,
                           p0[2] + d[2] * v * t + 0.5 * gravity * t * t)
            s = size[0] + (size[1] - size[0]) * i / steps
            ob.scale = (s, s, s)
            ob.keyframe_insert("location", frame=frame + lf * i / steps)
            ob.keyframe_insert("scale", frame=frame + lf * i / steps)
        out.append(ob)
    return out
