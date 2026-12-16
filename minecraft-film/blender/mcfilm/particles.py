"""Частицы: клубы пыли и дыма, искры, свет. Всегда лицом к камере.

REAL = True (по умолчанию) — реалистичные: мягкие объёмные клубы
(процедурная текстура, свет и просвечивание, закрутка, расширение, таяние),
движение по физике — сопротивление воздуха, ветер, турбулентность, всплытие
горячего дыма, оседание пыли, удар о землю и блоки (solid.Solid).
REAL = False — пиксельные спрайты игры, как было.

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


KINDS["dust"] = ([f"big_smoke_{i}" for i in range(12)], (0.60, 0.53, 0.45), 0.0)
# пепел (смерть дракона): серые хлопья, падают медленно, как снег
KINDS["ash"] = ([f"generic_{i}" for i in range(7, -1, -1)], (0.36, 0.34, 0.37), 0.0)

REAL = True
# облака — мягкие клубы; точки — светящиеся/мелкие частички
CLOUD = {"smoke", "dark_smoke", "poof", "dust", "breath", "explosion", "aura_black",
         "aura_purple"}
# физика: drag — сопротивление воздуха (1/с), lift — всплытие (м/с², горячий дым
# вверх, пыль почти висит), turb — турбулентность (м/с²), grow — во сколько раз
# клуб вырастет, dens — плотность, bounce — отскок от земли, cool — за сколько
# секунд остывает (всплытие гаснет)
PHYS = {
    "poof": dict(drag=3.2, lift=0.45, turb=1.3, grow=3.2, dens=0.85, bounce=0.0, cool=1.0),
    "dust": dict(drag=4.2, lift=0.15, turb=1.0, grow=3.8, dens=0.9, bounce=0.0, cool=1.5),
    "smoke": dict(drag=0.9, lift=0.6, turb=1.1, grow=1.5, dens=0.75, bounce=0.0, cool=3.0),
    "dark_smoke": dict(drag=0.9, lift=0.8, turb=1.1, grow=1.5, dens=0.9, bounce=0.0,
                       cool=3.0),
    "breath": dict(drag=1.5, lift=0.2, turb=1.5, grow=1.8, dens=0.7, bounce=0.0, cool=2.0),
    "explosion": dict(drag=2.6, lift=2.4, turb=1.8, grow=2.4, dens=0.95, bounce=0.0, cool=1.2),
    "aura_black": dict(drag=2.0, lift=0.5, turb=0.8, grow=1.5, dens=0.8, bounce=0.0, cool=2.0),
    "aura_purple": dict(drag=2.0, lift=0.5, turb=0.8, grow=1.5, dens=0.7, bounce=0.0,
                        cool=2.0),
    "portal": dict(drag=1.0, lift=0.0, turb=0.7, grow=1.0, dens=1.0, bounce=0.2, cool=1.0),
    "spark": dict(drag=0.35, lift=0.0, turb=0.2, grow=1.0, dens=1.0, bounce=0.45, cool=1.0),
    "light": dict(drag=0.6, lift=0.4, turb=0.5, grow=1.0, dens=1.0, bounce=0.0, cool=2.0),
    "shell": dict(drag=0.4, lift=0.0, turb=0.1, grow=1.0, dens=1.0, bounce=0.3, cool=1.0),
    "chip": dict(drag=0.5, lift=0.0, turb=0.15, grow=1.0, dens=1.0, bounce=0.3, cool=1.0),
    "ash": dict(drag=2.4, lift=0.0, turb=0.9, grow=1.0, dens=1.0, bounce=0.0, cool=1.0),
}
WIND = (0.0, 0.0, 0.0)          # ветер шота (м/с) — его задаёт шот при желании
# свечение у реалистичных искр и света ярче (видно и днём); мелкие точки крупнее
REAL_EMIT = {"spark": 16.0, "portal": 9.0, "light": 14.0, "shell": 1.0}
DOT_MIN = 0.07

_SOLID = [None, -1]


def _solid():
    """Твёрдость мира для столкновений частиц (кэш до новой постройки мира)."""
    from . import blocks, terrain
    n = len(blocks.BUILT) + len(terrain.BUILT)
    if n == 0:
        return None
    if _SOLID[1] != n:
        from .solid import Solid
        _SOLID[0], _SOLID[1] = Solid(), n
    return _SOLID[0]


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


def _noise2(rng, n, size):
    """Плавный периодический шум n×n узлов → size×size."""
    import numpy as np
    g = rng.random((n, n))
    u = np.arange(size) * n / size
    i0 = np.floor(u).astype(int) % n
    i1 = (i0 + 1) % n
    t = u - np.floor(u)
    t = t * t * (3 - 2 * t)
    a = g[i0][:, i0] * (1 - t)[None, :] + g[i0][:, i1] * t[None, :]
    b = g[i1][:, i0] * (1 - t)[None, :] + g[i1][:, i1] * t[None, :]
    return a * (1 - t)[:, None] + b * t[:, None]


def _puff_image(style):
    """Атлас 2×2 мягких клубов (cloud) или круглых светящихся точек (dot)."""
    import numpy as np
    key = f"fx_real_{style}"
    img = bpy.data.images.get(key)
    if img:
        return img
    S = 128
    out = np.zeros((S * 2, S * 2, 4), dtype=np.float32)
    rng = np.random.default_rng(4242 if style == "cloud" else 77)
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.hypot(xx - S / 2 + 0.5, yy - S / 2 + 0.5) / (S / 2)
    for k in range(4):
        if style == "cloud":
            nz = sum(_noise2(rng, 4 * 2 ** o, S) * 0.5 ** o for o in range(5))
            nz = (nz - nz.min()) / (nz.max() - nz.min())
            # клуб: шум + «пухлость» к центру, мягкий край
            a = np.clip((nz * 0.9 + (1 - r) * 1.15 - 0.85) * 2.4, 0, 1)
            a *= np.clip((1 - r) / 0.35, 0, 1)
            a = a * a * (3 - 2 * a)
            # объём: верх-лево светлее, низ темнее, впадины шума темнее
            sh = 0.72 + 0.28 * nz + 0.12 * (0.5 - yy / S) * -1
            col = np.clip(sh, 0.45, 1.0)
        else:
            a = np.exp(-(r / 0.42) ** 2 * 3.0)
            a = np.where(r < 1, a, 0)
            col = np.clip(1.15 - r * 0.6, 0, 1)
        y0, x0 = (k // 2) * S, (k % 2) * S
        out[y0:y0 + S, x0:x0 + S, 0] = col
        out[y0:y0 + S, x0:x0 + S, 1] = col
        out[y0:y0 + S, x0:x0 + S, 2] = col
        out[y0:y0 + S, x0:x0 + S, 3] = a
    img = bpy.data.images.new(key, S * 2, S * 2, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(out.ravel())
    img.pack()
    return img


def _real_material(kind):
    """Реалистичный клуб/искра: мягкая текстура, поворот по возрасту, плавное
    появление и таяние, свет + просвечивание (или свечение)."""
    name = f"particle_real_{kind}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    _, color, emit = KINDS[kind]
    emit = REAL_EMIT.get(kind, emit)
    cloud = kind in CLOUD
    img = _puff_image("cloud" if cloud else "dot")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    m.use_transparency_overlap = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new

    def attr(nm):
        a = N("ShaderNodeAttribute")
        a.attribute_type, a.attribute_name = "OBJECT", nm
        return a

    def math_(op, a=None, b=None, va=None, vb=None):
        n = N("ShaderNodeMath")
        n.operation = op
        if a is not None:
            L(a, n.inputs[0])
        elif va is not None:
            n.inputs[0].default_value = va
        if b is not None:
            L(b, n.inputs[1])
        elif vb is not None:
            n.inputs[1].default_value = vb
        return n.outputs[0]

    out = N("ShaderNodeOutputMaterial")
    now = N("ShaderNodeValue")
    _frame_driver(now.outputs[0])
    age = math_("SUBTRACT", now.outputs[0], attr("birth").outputs["Fac"])
    frac_raw = math_("DIVIDE", age, attr("life").outputs["Fac"])
    frac = math_("MINIMUM", math_("MAXIMUM", frac_raw, vb=0.0), vb=1.0)
    # поворот текстуры: rot0 + spin·возраст (с)
    ang = math_("ADD", attr("rot0").outputs["Fac"],
                math_("MULTIPLY", attr("spin").outputs["Fac"],
                      math_("DIVIDE", age, vb=24.0)))
    uv = N("ShaderNodeUVMap")
    rot = N("ShaderNodeVectorRotate")
    rot.rotation_type = "Z_AXIS"
    rot.inputs["Center"].default_value = (0.5, 0.5, 0.0)
    L(uv.outputs[0], rot.inputs["Vector"])
    L(ang, rot.inputs["Angle"])
    # вариант клуба: четверть атласа (var 0..3)
    var = attr("var").outputs["Fac"]
    vx = math_("MODULO", var, vb=2.0)
    vy = math_("FLOOR", math_("DIVIDE", var, vb=2.0))
    sep = N("ShaderNodeSeparateXYZ")
    L(rot.outputs[0], sep.inputs[0])
    comb = N("ShaderNodeCombineXYZ")
    L(math_("MULTIPLY", math_("ADD", sep.outputs["X"], vx), vb=0.5), comb.inputs["X"])
    L(math_("MULTIPLY", math_("ADD", sep.outputs["Y"], vy), vb=0.5), comb.inputs["Y"])
    t = N("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Linear"
    t.extension = "CLIP"
    L(comb.outputs[0], t.inputs["Vector"])
    # круглая маска по самой плоскости (повёрнутые углы не берут соседний клуб)
    sep0 = N("ShaderNodeSeparateXYZ")
    L(uv.outputs[0], sep0.inputs[0])
    dx = math_("SUBTRACT", sep0.outputs["X"], vb=0.5)
    dy = math_("SUBTRACT", sep0.outputs["Y"], vb=0.5)
    rr = math_("SQRT", math_("ADD", math_("MULTIPLY", dx, dx), math_("MULTIPLY", dy, dy)))
    mask = math_("SUBTRACT", va=1.0, b=math_("MINIMUM", math_("MAXIMUM", math_(
        "MULTIPLY", math_("SUBTRACT", rr, vb=0.44), vb=16.0), vb=0.0), vb=1.0))
    # появление и таяние
    fin = math_("MINIMUM", math_("DIVIDE", frac, vb=0.07 if cloud else 0.02), vb=1.0)
    fout = math_("POWER", math_("SUBTRACT", va=1.0, b=frac), vb=1.4 if cloud else 0.8)
    alive = math_("MULTIPLY", math_("GREATER_THAN", age, vb=0.0),
                  math_("LESS_THAN", frac_raw, vb=1.0))
    a = math_("MULTIPLY", t.outputs["Alpha"], mask)
    a = math_("MULTIPLY", a, math_("MULTIPLY", fin, fout))
    a = math_("MULTIPLY", a, attr("dens").outputs["Fac"])
    a = math_("MULTIPLY", a, alive)
    # цвет: текстура × цвет вида × оттенок частицы
    tint = attr("tint")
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
    col = mul2.outputs["Result"]
    if emit > 0:
        em = N("ShaderNodeEmission")
        L(col, em.inputs["Color"])
        # остывает к концу жизни (у взрыва — быстро: огонь → дым)
        k = 2.6 if kind == "explosion" else 1.0
        cool = math_("MAXIMUM", math_("SUBTRACT", va=1.0, b=math_("MULTIPLY", frac, vb=k)),
                     vb=0.0)
        L(math_("MULTIPLY", cool, vb=emit), em.inputs["Strength"])
        shader = em.outputs[0]
        if kind == "explosion":
            dk = N("ShaderNodeBsdfDiffuse")
            dk.inputs["Color"].default_value = (0.08, 0.07, 0.065, 1.0)
            mx = N("ShaderNodeAddShader")
            L(em.outputs[0], mx.inputs[0])
            L(dk.outputs[0], mx.inputs[1])
            shader = mx.outputs[0]
    else:
        df = N("ShaderNodeBsdfDiffuse")
        L(col, df.inputs["Color"])
        tl = N("ShaderNodeBsdfTranslucent")
        L(col, tl.inputs["Color"])
        mx = N("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = 0.35
        L(df.outputs[0], mx.inputs[1])
        L(tl.outputs[0], mx.inputs[2])
        shader = mx.outputs[0]
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    L(a, mix.inputs["Fac"])
    L(tr.outputs[0], mix.inputs[1])
    L(shader, mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return m


def material(kind):
    if REAL and kind in PHYS:
        return _real_material(kind)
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
    h = sum(map(ord, name))
    ob["var"] = float(h % 4)
    ob["rot0"] = (h * 2.399) % 6.283
    ob["spin"] = ((h % 13) / 6.0 - 1.0) * (0.9 if kind in CLOUD else 0.0)
    ob["dens"] = PHYS.get(kind, {}).get("dens", 1.0)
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


def _fly(ob, p0, v0, birth, life, kind, *, gravity=0.0, size=(0.2, 0.2), wind=None,
         rnd=None, ground=True, step=2):
    """Частица по физике: сопротивление воздуха к ветру, всплытие (остывает),
    тяжесть gravity (м/с²), турбулентность (плавное поле), удар о землю и
    блоки; облако быстро расширяется. Ключи место/размер каждые step кадров."""
    from mathutils import Vector
    rnd = rnd or random.Random(0)
    ph = PHYS.get(kind, PHYS["poof"])
    cloud = kind in CLOUD
    wnd = Vector(wind if wind is not None else WIND)
    sol = _solid() if ground else None
    s0, s1 = size
    if cloud:
        s0 = s0 * 1.5
        s1 = max(s0, s1 * 1.5) * ph["grow"]
    else:
        # мягкая точка видна меньше пиксельного квадрата — чуть крупнее
        s0, s1 = max(s0 * 1.6, DOT_MIN), max(s1 * 1.6, DOT_MIN * 0.6)
    ph1, ph2, ph3 = (rnd.uniform(0, 6.283) for _ in range(3))
    fq = rnd.uniform(0.7, 1.3)
    p = Vector(p0)
    v = Vector(v0)
    sub = 3
    dt = 1.0 / 24.0 / sub
    n = max(1, int(math.ceil(life)))
    keys = []
    t = 0.0
    for fr in range(0, n + 1):
        if fr % step == 0 or fr == n:
            if cloud:
                g = (1 - math.exp(-3.2 * fr / max(life, 1))) / (1 - math.exp(-3.2))
            else:
                g = fr / max(life, 1)
            sz = s0 + (s1 - s0) * min(1.0, g)
            keys.append((birth + fr, p.copy(), sz))
        if fr == n:
            break
        for _ in range(sub):
            lift = ph["lift"] * math.exp(-t / ph["cool"])
            turb = ph["turb"] * Vector((
                math.sin(1.7 * fq * p.y + 2.1 * t + ph1) + 0.5 * math.sin(3.1 * p.z + ph2),
                math.sin(1.5 * fq * p.z + 1.7 * t + ph2) + 0.5 * math.sin(2.7 * p.x + ph3),
                0.6 * math.sin(1.9 * fq * p.x + 1.3 * t + ph3)))
            acc = Vector((0.0, 0.0, gravity + lift)) - (v - wnd) * ph["drag"] + turb
            v += acc * dt
            p += v * dt
            t += dt
            if sol is not None:
                r = 0.3 * (s0 + (s1 - s0) * min(1.0, t * 24 / max(life, 1))) if cloud else 0.01
                if sol.at(p.x, p.y, p.z - r) is not None:
                    for _k in range(12):
                        p.z += 0.04
                        if sol.at(p.x, p.y, p.z - r) is None:
                            break
                    if v.z < 0:
                        v.z = -v.z * ph["bounce"]
                    v.x *= 0.82
                    v.y *= 0.82
    for fr, pos, sz in keys:
        ob.location = pos
        ob.scale = (sz, sz, sz)
        ob.keyframe_insert("location", frame=fr)
        ob.keyframe_insert("scale", frame=fr)
    for fc in tex.fcurves(ob):
        if fc.data_path in ("location", "scale"):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def dust(name, origin, frame, *, count=22, radius=0.35, speed=(1.6, 4.0), up=(0.2, 1.1),
         life=(40, 76), size=(0.3, 0.55), kind="dust", color=None, camera=None, seed=0):
    """Пыль от удара о землю (приземление, удар топора, падение тела): кольцо
    клубов расходится по земле, тормозит о воздух, поднимается, оседает, тает."""
    rnd = random.Random(seed)
    coll = _collection(f"FX_{name}")
    cam = camera or auto_view()
    out = []
    from mathutils import Vector
    for k in range(count):
        lf = rnd.uniform(*life)
        tone = rnd.uniform(0.82, 1.05)
        tint = [tone * c for c in (color or (1.0, 1.0, 1.0))]
        ob = _spawn(coll, f"{name}_{k:03d}", kind, cam, frame + rnd.uniform(0, 2), lf,
                    tint=tint)
        th = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(th), math.sin(th), 0.0))
        p0 = Vector(origin) + d * radius * rnd.random() + Vector((0, 0, rnd.uniform(0.05, 0.25)))
        v0 = d * rnd.uniform(*speed) + Vector((0, 0, rnd.uniform(*up)))
        sz = rnd.uniform(*size)
        _fly(ob, p0, v0, ob["birth"], lf, kind, size=(sz, sz * 1.2), rnd=rnd)
        out.append(ob)
    return out


def pebbles(name, origin, frame, *, textures=("cobblestone",), count=8, speed=(1.5, 4.0),
            up=0.9, size=(0.03, 0.07), seed=0):
    """Камешки и крошки из-под удара: настоящие кубики, прыгают и ложатся."""
    from . import debris
    return debris.blast(name, origin, frame, textures=textures, count=count, speed=speed,
                        up=up, size=size, life=3.0, seed=seed)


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
        if REAL and kind in PHYS:
            ob["birth"] = float(b)
            _fly(ob, p0, d * v, b, lf, kind, gravity=gravity, size=size, rnd=rnd)
            out.append(ob)
            continue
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


def fall(name, center, frames, *, radius=12.0, z=(0.5, 18.0), kind="ash", count=120,
         gravity=-4.0, size=(0.07, 0.05), life=(70, 120), camera=None, seed=0):
    """Пепел или искры падают, как снег: рождаются в цилиндре над center
    (радиус radius, высота z над center) в случайные кадры frames, сразу с
    падающей скоростью; ветер шота сносит, турбулентность кружит, на земле
    ложатся и тают."""
    from mathutils import Vector
    rnd = random.Random(seed)
    coll = _collection(f"FX_{name}")
    cam = camera or auto_view()
    ph = PHYS.get(kind, PHYS["poof"])
    v_t = -gravity / max(ph["drag"], 0.1)
    out = []
    for k in range(count):
        lf = rnd.uniform(*life)
        b = rnd.uniform(frames[0], frames[1])
        tone = rnd.uniform(0.75, 1.1)
        ob = _spawn(coll, f"{name}_{k:03d}", kind, cam, b, lf, tint=[tone] * 3)
        r = radius * math.sqrt(rnd.random())
        th = rnd.uniform(0, 2 * math.pi)
        p0 = Vector(center) + Vector((r * math.cos(th), r * math.sin(th), rnd.uniform(*z)))
        v0 = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), -v_t * rnd.uniform(0.7, 1.1)))
        sz = rnd.uniform(*size)
        _fly(ob, p0, v0, b, lf, kind, gravity=gravity, size=(sz, sz * 0.8), rnd=rnd, step=3)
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
        if REAL and kind in PHYS:
            # воздух несёт дым: подъём rise и ветер drift; клуб тянется к нему
            wnd = (drift[0] + rnd.uniform(-0.2, 0.2), drift[1] + rnd.uniform(-0.2, 0.2),
                   rise * rnd.uniform(0.75, 1.15))
            v0 = (wnd[0] * 0.5, wnd[1] * 0.5, rise * 1.4)
            s0 = size[0] * rnd.uniform(0.8, 1.2)
            s1 = size[1] * rnd.uniform(0.8, 1.2) / PHYS[kind]["grow"] * 1.3
            _fly(ob, p0, v0, f, lf, kind, size=(s0, s1), wind=wnd, rnd=rnd, step=3)
            out.append(ob)
            f += 24.0 / rate * rnd.uniform(0.6, 1.4)
            k += 1
            continue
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
        if REAL and kind in PHYS:
            _fly(ob, p0, tuple(c * v for c in d), frame, lf, kind, gravity=gravity,
                 size=size, rnd=rnd)
            out.append(ob)
            continue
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
