"""Свет, небо, туман, цвет, bloom, виньетка, камера.

Свет как в примерах (ANALYSIS.md, раздел 6):
* golden  — «золотой час»: тёплое низкое солнце, длинные тени, лёгкая дымка;
* day     — ясный день, мягкие тени;
* night   — холодная синяя ночь, контровой свет луны, туман;
* blood   — кровавая луна: красная заливка, густой туман;
* tale    — «сказка» для легенды: тёплый свет и тёмные края кадра;
* interior — комната, свет от фонарей и окна.
Везде bloom (глаза и огонь светятся) и виньетка.
"""

import math

import bpy
from mathutils import Vector

PRESETS = {
    #           высота солнца, азимут, цвет солнца,     сила, небо: воздух, пыль, экспоз., туман: плотность, цвет
    "golden":   dict(elev=11, azim=120, sun=(1.0, 0.8, 0.6), sun_power=4.0, sky=0.85,
                     air=1.0, dust=0.8, fog=0.0018, fog_col=(1.0, 0.8, 0.6), exposure=-0.15,
                     rim=None),
    "day":      dict(elev=48, azim=130, sun=(1.0, 0.96, 0.9), sun_power=3.2, sky=1.0,
                     air=1.0, dust=1.0, fog=0.002, fog_col=(0.75, 0.85, 1.0), exposure=-0.3,
                     rim=None),
    "night":    dict(elev=28, azim=150, sun=(0.55, 0.68, 1.0), sun_power=0.55, sky=0.0,
                     air=1.0, dust=1.0, fog=0.010, fog_col=(0.25, 0.35, 0.6), exposure=0.6,
                     rim=(0.45, 0.6, 1.0), night_sky=(0.012, 0.018, 0.04)),
    "blood":    dict(elev=24, azim=150, sun=(1.0, 0.25, 0.18), sun_power=0.9, sky=0.0,
                     air=1.0, dust=1.0, fog=0.014, fog_col=(0.55, 0.08, 0.06), exposure=0.5,
                     rim=(1.0, 0.25, 0.2), night_sky=(0.05, 0.006, 0.006)),
    # вечер (сцена 2): солнце садится с другой стороны, чем утром, небо
    # оранжево-розовое, в долине сгущается дымка
    "dusk":     dict(elev=4, azim=300, sun=(1.0, 0.52, 0.3), sun_power=3.2, sky=0.75,
                     air=1.6, dust=2.6, fog=0.0032, fog_col=(0.85, 0.5, 0.45), exposure=0.15,
                     rim=None),
    "tale":     dict(elev=14, azim=120, sun=(1.0, 0.75, 0.5), sun_power=3.0, sky=0.7,
                     air=1.2, dust=2.0, fog=0.003, fog_col=(1.0, 0.8, 0.6), exposure=0.1,
                     rim=None),
}


def _sky_node(nt):
    sky = nt.nodes.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try:
            sky.sky_type = t
            break
        except TypeError:
            continue
    return sky


def setup_render(scene=None, res=(1280, 720), fps=24, samples=32, motion_blur=True,
                 frame_range=None):
    s = scene or bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = fps
    s.render.film_transparent = False
    s.render.use_motion_blur = motion_blur
    s.render.motion_blur_shutter = 0.35
    e = s.eevee
    e.taa_render_samples = samples
    e.use_shadows = True
    # 2 луча на тень давали «песок» в полутенях; 4×12 — чистые тени, кадр +10 %
    e.shadow_ray_count = 4
    e.shadow_step_count = 12
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True
    e.fast_gi_method = "GLOBAL_ILLUMINATION"
    e.use_volumetric_shadows = True
    e.shadow_pool_size = "1024"
    e.volumetric_tile_size = "8"
    e.volumetric_samples = 48
    e.volumetric_end = 220
    try:
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Punchy"
    except TypeError:
        s.view_settings.view_transform = "Filmic"
    if frame_range:
        s.frame_start, s.frame_end = frame_range
    s.render.image_settings.file_format = "PNG"
    return s


def _preset(preset, **over):
    p = dict(PRESETS[preset])
    p.update({k: v for k, v in over.items() if v is not None})
    return p


def sun_vector(elev, azim):
    """Направление НА солнце, как его рисует узел Sky Texture в Blender:
    азимут 0 — солнце на +Y, 90 — на -X."""
    el, az = math.radians(elev), math.radians(azim)
    return Vector((-math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))


def world(preset="golden", scene=None, strength=None, elev=None, azim=None, fog_density=None):
    """Небо + дымка по пресету. elev/azim — где солнце (для всего: неба и света)."""
    s = scene or bpy.context.scene
    p = _preset(preset, elev=elev, azim=azim, fog=fog_density)
    w = bpy.data.worlds.get("MC_World") or bpy.data.worlds.new("MC_World")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    if p["sky"] > 0:
        sky = _sky_node(nt)
        sky.sun_elevation = math.radians(p["elev"])
        sky.sun_rotation = math.radians(p["azim"])
        for attr, key in (("air_density", "air"), ("aerosol_density", "dust")):
            if hasattr(sky, attr):
                setattr(sky, attr, p[key])
        sky.sun_disc = False
        nt.links.new(sky.outputs[0], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength or 0.35 * p["sky"]
    else:
        bg.inputs["Color"].default_value = (*p["night_sky"], 1.0)
        bg.inputs["Strength"].default_value = strength or 1.0
    s.world = w
    if p["fog"] > 0:
        fog(p["fog"], p["fog_col"], scene=s)
    s.view_settings.exposure = p["exposure"]
    return w


def fog(density, color, size=(240, 240, 70), center=(0, 0, 20), scene=None,
        anisotropy=0.55):
    """Дымка: большой куб с объёмом вокруг сцены.

    Туман на весь мир (World Volume) в Eevee бесконечный: он гасит небо и
    солнце. Поэтому туман — отдельный куб, а небо за ним видно.
    """
    s = scene or bpy.context.scene
    ob = bpy.data.objects.get("MC_Fog")
    if ob is None:
        me = bpy.data.meshes.new("MC_Fog")
        hx, hy, hz = (v / 2 for v in size)
        vs = [(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(vs, [], fs)
        ob = bpy.data.objects.new("MC_Fog", me)
        s.collection.objects.link(ob)
        ob.visible_shadow = False
    ob.location = center
    mat = bpy.data.materials.get("MC_Fog") or bpy.data.materials.new("MC_Fog")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


def sun(preset="golden", name="Sun", scene=None, power=None, elev=None, azim=None):
    s = scene or bpy.context.scene
    p = _preset(preset, elev=elev, azim=azim)
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "SUN")
    ld.energy = power if power is not None else p["sun_power"]
    ld.color = p["sun"]
    ld.angle = math.radians(1.5)
    ld.use_shadow = True
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
    if ob.name not in s.collection.objects:
        s.collection.objects.link(ob)
    # лампа светит оттуда же, где солнце на небе
    d = sun_vector(p["elev"], p["azim"])
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if p.get("rim"):
        rim = bpy.data.lights.get(name + "_Rim") or bpy.data.lights.new(name + "_Rim", "SUN")
        rim.energy = p["sun_power"] * 0.8
        rim.color = p["rim"]
        rim.angle = math.radians(3)
        rob = bpy.data.objects.get(name + "_Rim") or bpy.data.objects.new(name + "_Rim", rim)
        if rob.name not in s.collection.objects:
            s.collection.objects.link(rob)
        d2 = Vector((-d.x, -d.y, d.z * 0.6))
        rob.rotation_euler = (-d2).to_track_quat("-Z", "Y").to_euler()
    return ob


def point(name, loc, color=(1.0, 0.7, 0.4), power=60.0, radius=0.2, scene=None, volume=0.0):
    """Точечный свет (очаг, подсветка). volume — вклад в объёмы (дымку, пыль):
    по умолчанию 0 — иначе в дымке долины вокруг ламп в помещении пятна-«снежинки»."""
    s = scene or bpy.context.scene
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, color, radius
    ld.volume_factor = volume
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    s.collection.objects.link(ob)
    return ob


def spot(name, loc, target, color=(1.0, 0.82, 0.6), power=800.0, angle=12.0, blend=0.35,
         radius=0.05, shadow=True, scene=None):
    """Прожектор: луч солнца сквозь щель, фонарь в руке и т. п. angle — градусы."""
    s = scene or bpy.context.scene
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy, ld.color, ld.shadow_soft_size = power, color, radius
    ld.spot_size, ld.spot_blend = math.radians(angle), blend
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    s.collection.objects.link(ob)
    look_at(ob, target)
    return ob


def area(name, loc, target, size=2.0, power=300.0, color=(1.0, 0.85, 0.65), shadow=True,
         scene=None, volume=0.0):
    """Мягкий прямоугольный свет: отражение от освещённой стены/двора, окно.
    volume — вклад в объёмы (см. point): заполняющий свет дымку не подсвечивает."""
    s = scene or bpy.context.scene
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = power, color, size
    ld.volume_factor = volume
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    s.collection.objects.link(ob)
    look_at(ob, target)
    return ob


def dust(name, lo, hi, density=0.03, color=(1.0, 0.95, 0.85), anisotropy=0.4, scene=None):
    """Коробка пыльного воздуха: в ней видны лучи света (сарай, комната яйца)."""
    s = scene or bpy.context.scene
    me = bpy.data.meshes.new(name)
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new(name, me)
    s.collection.objects.link(ob)
    ob.visible_shadow = False
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    me.materials.append(mat)
    return ob


# общий плюс к насыщенности во всех сценах (просьба 1DEX1: цвета ярче)
SAT_BOOST = 1.2

GRADES = {
    # тени (lift)          света (gain)          насыщенность
    "warm":    ((0.96, 0.98, 1.05), (1.07, 1.00, 0.92), 1.28),
    "neutral": ((0.99, 0.99, 1.01), (1.02, 1.00, 0.98), 1.20),
    "cold":    ((0.94, 0.98, 1.08), (0.98, 1.00, 1.06), 1.15),
    # ночь: чёрное остаётся чёрным. Lift в Blender 5.2 — прибавка к чёрному
    # (lift − 1): даже 1.006 по синему при ночных яркостях 0.005–0.02 даёт
    # голубую пелену и гасит красный в тенях (замерено). Поэтому lift = 1,
    # холодный оттенок — только множителем (gain).
    "night":   ((1.0, 1.0, 1.0), (0.94, 1.00, 1.12), 1.12),
    "blood":   ((1.04, 0.96, 0.96), (1.10, 0.95, 0.92), 1.25),
}


def compositor(scene=None, grade="warm", bloom=0.55, vignette=0.38, threshold=0.85,
               saturation=None, dispersion=0.012):
    """«Как с шейдерами» (BSL / Complementary): bloom, насыщенный цвет,
    тёплые света и холодные тени, виньетка, лёгкая хроматическая аберрация."""
    s = scene or bpy.context.scene
    old = bpy.data.node_groups.get("MC_Comp")
    if old:
        bpy.data.node_groups.remove(old)
    tree = bpy.data.node_groups.new("MC_Comp", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n, L = tree.nodes, tree.links
    rl = n.new("CompositorNodeRLayers")
    rl.scene = s
    cur = rl.outputs["Image"]
    lift, gain, sat = GRADES[grade]
    if saturation is not None:
        sat = saturation
    sat *= SAT_BOOST

    if bloom > 0:
        g = n.new("CompositorNodeGlare")
        _set_input(g, "Type", "Bloom")
        _set_input(g, "Quality", "High")
        _set_input(g, "Threshold", threshold)
        _set_input(g, "Strength", bloom)
        _set_input(g, "Size", 0.8)
        L.new(cur, g.inputs["Image"])
        cur = g.outputs["Image"]

    cb = n.new("CompositorNodeColorBalance")
    _set_typed(cb, "Lift", "RGBA", (*lift, 1.0))
    _set_typed(cb, "Gain", "RGBA", (*gain, 1.0))
    L.new(cur, cb.inputs["Image"])
    cur = cb.outputs["Image"]

    hs = n.new("CompositorNodeHueSat")
    _set_input(hs, "Saturation", sat)
    L.new(cur, hs.inputs["Image"])
    cur = hs.outputs["Image"]

    if dispersion > 0:
        ld = n.new("CompositorNodeLensdist")
        _set_input(ld, "Dispersion", dispersion)
        L.new(cur, ld.inputs["Image"])
        cur = ld.outputs["Image"]

    if vignette > 0:
        em = n.new("CompositorNodeEllipseMask")
        _set_input(em, "Size", (0.95, 0.95))
        bl = n.new("CompositorNodeBlur")
        _set_input(bl, "Size", (260.0, 260.0))
        L.new(em.outputs[0], bl.inputs[0])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        _set_typed(mx, "Factor", "VALUE", vignette)
        L.new(cur, [i for i in mx.inputs if i.name == "A" and i.type == "RGBA"][0])
        L.new(bl.outputs[0], [i for i in mx.inputs if i.name == "B" and i.type == "RGBA"][0])
        cur = [o for o in mx.outputs if o.type == "RGBA"][0]

    out = n.new("NodeGroupOutput")
    L.new(cur, out.inputs[0])
    s.compositing_node_group = tree
    s.render.use_compositing = True
    return tree


def storybook(scene=None, *, sepia=0.6, ink=0.85, ink_lo=0.10, ink_hi=0.45, ink_blur=1.6,
              paper=1.0, vignette=0.55, bloom=0.25, steps=0, ink_color=(0.16, 0.09, 0.04),
              reveal=False):
    """«Старая книга» (Легенда): тёплый приглушённый цвет, чернильные контуры,
    бумага props/paper.png поверх кадра (умножением), тёмные края.

    Возвращает словарь входов для ключей (подвижные ручки стиля):
      "sepia"  — насыщенность (1 − sepia; 1 = полный цвет),
      "ink"    — сила контуров, "paper" — сила бумаги (0 = обычный кадр),
      "blank"  — 1 = чистая страница (кадра нет, только бумага),
      "wash"   — 1 = на странице только чернильные линии (цвета ещё нет),
      "reveal" — (только reveal=True) размер пятна (x, y), в котором уже
                 проступили чернила: линии расходятся от середины кадра."""
    import os

    from . import paths, tex
    s = scene or bpy.context.scene
    old = bpy.data.node_groups.get("MC_Book")
    if old:
        bpy.data.node_groups.remove(old)
    tree = bpy.data.node_groups.new("MC_Book", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n, L = tree.nodes, tree.links
    rl = n.new("CompositorNodeRLayers")
    rl.scene = s
    cur = rl.outputs["Image"]
    knobs = {}

    def mix(a, b, fac, blend="MIX"):
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = blend
        mx.clamp_result = True
        num = isinstance(fac, (int, float))
        f = _set_typed(mx, "Factor", "VALUE", float(fac) if num else 1.0)
        if not num:
            L.new(fac, f)
        ia = [i for i in mx.inputs if i.name == "A" and i.type == "RGBA"][0]
        ib = [i for i in mx.inputs if i.name == "B" and i.type == "RGBA"][0]
        for sock, v in ((ia, a), (ib, b)):
            if isinstance(v, tuple):
                sock.default_value = (*v, 1.0) if len(v) == 3 else v
            else:
                L.new(v, sock)
        return [o for o in mx.outputs if o.type == "RGBA"][0], f

    if bloom > 0:
        g = n.new("CompositorNodeGlare")
        _set_input(g, "Type", "Bloom")
        _set_input(g, "Quality", "High")
        _set_input(g, "Threshold", 0.9)
        _set_input(g, "Strength", bloom)
        _set_input(g, "Size", 0.7)
        L.new(cur, g.inputs["Image"])
        cur = g.outputs["Image"]
    # тёплый, приглушённый цвет
    cb = n.new("CompositorNodeColorBalance")
    _set_typed(cb, "Lift", "RGBA", (1.03, 0.99, 0.93, 1.0))
    _set_typed(cb, "Gain", "RGBA", (1.18, 1.08, 0.90, 1.0))
    L.new(cur, cb.inputs["Image"])
    cur = cb.outputs["Image"]
    hs = n.new("CompositorNodeHueSat")
    _set_input(hs, "Saturation", 1.0 - sepia)
    knobs["sepia"] = hs.inputs["Saturation"]
    L.new(cur, hs.inputs["Image"])
    cur = hs.outputs["Image"]
    if steps:
        po = n.new("CompositorNodePosterize")
        _set_input(po, "Steps", float(steps))
        L.new(cur, po.inputs["Image"])
        cur = po.outputs["Image"]
    # чернильные контуры: Собель по слегка размытой яркости
    bl = n.new("CompositorNodeBlur")
    _set_input(bl, "Size", (ink_blur, ink_blur))
    L.new(rl.outputs["Image"], bl.inputs["Image"])
    bw = n.new("CompositorNodeRGBToBW")
    L.new(bl.outputs["Image"], bw.inputs["Image"])
    gm = n.new("ShaderNodeMath")                  # яркость → «восприятие» (тени тоже дают линии)
    gm.operation = "POWER"
    gm.inputs[1].default_value = 0.45
    L.new(bw.outputs[0], gm.inputs[0])
    sob = n.new("CompositorNodeFilter")
    _set_input(sob, "Type", "Sobel")
    L.new(gm.outputs[0], sob.inputs["Image"])
    bw2 = n.new("CompositorNodeRGBToBW")
    L.new(sob.outputs["Image"], bw2.inputs["Image"])
    mr = n.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = ink_lo
    mr.inputs["From Max"].default_value = ink_hi
    L.new(bw2.outputs[0], mr.inputs["Value"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = ink
    knobs["ink"] = mul.inputs[1]
    L.new(mr.outputs["Result"], mul.inputs[0])
    ink_fac = mul.outputs[0]
    if reveal:
        # чернила расходятся пятном от середины (край пятна размыт)
        rm = n.new("CompositorNodeEllipseMask")
        _set_input(rm, "Size", (0.0, 0.0))
        knobs["reveal"] = [i for i in rm.inputs if i.name == "Size"][0]
        rb = n.new("CompositorNodeBlur")
        _set_input(rb, "Size", (120.0, 120.0))
        L.new(rm.outputs[0], rb.inputs[0])
        m2 = n.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        L.new(ink_fac, m2.inputs[0])
        L.new(rb.outputs[0], m2.inputs[1])
        ink_fac = m2.outputs[0]
    # «только линии»: цвет кадра смыт до белого (бумага ляжет сверху)
    cur, f_wash = mix(cur, (1.0, 1.0, 1.0), 0.0)
    knobs["wash"] = f_wash
    cur, _ = mix(cur, ink_color, ink_fac)
    # бумага умножением
    img = tex.image(os.path.join(paths.FILM, "props", "paper.png"))
    pim = n.new("CompositorNodeImage")
    pim.image = img
    scl = n.new("CompositorNodeScale")
    _set_input(scl, "Type", "Render Size")
    _set_input(scl, "Frame Type", "Stretch")
    L.new(pim.outputs["Image"], scl.inputs["Image"])
    paper_img = scl.outputs["Image"]
    # бумагу чуть осветлить перед умножением, чтобы кадр не темнел
    pbr = n.new("CompositorNodeBrightContrast")
    _set_input(pbr, "Brightness", 0.06)
    L.new(paper_img, pbr.inputs["Image"])
    cur, f_paper = mix(cur, pbr.outputs["Image"], paper, "MULTIPLY")
    knobs["paper"] = f_paper
    # чистая страница
    cur, f_blank = mix(cur, paper_img, 0.0)
    knobs["blank"] = f_blank
    if vignette > 0:
        em = n.new("CompositorNodeEllipseMask")
        _set_input(em, "Size", (0.92, 0.88))
        vb = n.new("CompositorNodeBlur")
        _set_input(vb, "Size", (300.0, 300.0))
        L.new(em.outputs[0], vb.inputs[0])
        cur, _ = mix(cur, vb.outputs[0], vignette, "MULTIPLY")
    out = n.new("NodeGroupOutput")
    L.new(cur, out.inputs[0])
    s.compositing_node_group = tree
    s.render.use_compositing = True
    knobs["tree"] = tree
    return knobs


def key_knob(knobs, name, frame, value):
    """Ключ ручки стиля storybook (на дереве композитора)."""
    sock = knobs[name]
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


def _set_typed(node, name, typ, value):
    for i in node.inputs:
        if i.name == name and i.type == typ:
            i.default_value = value
            return i
    raise KeyError(f"{node.bl_idname}: нет входа {name} ({typ})")


def _set_input(node, name, value):
    if name in node.inputs:
        try:
            node.inputs[name].default_value = value
            return
        except (TypeError, ValueError):
            pass
    attr = name.lower().replace(" ", "_")
    if hasattr(node, attr):
        try:
            setattr(node, attr, value if not isinstance(value, str) else value.upper())
        except (TypeError, ValueError):
            pass


def camera(name="Cam", lens=35.0, loc=(0, -10, 2), target=None, fstop=None,
           focus=None, scene=None, sensor=36.0):
    s = scene or bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.clip_start, cd.clip_end = 0.05, 600
    ob = bpy.data.objects.new(name, cd)
    s.collection.objects.link(ob)
    ob.location = loc
    if target is not None:
        look_at(ob, target)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        if isinstance(focus, bpy.types.Object):
            cd.dof.focus_object = focus
        elif focus is not None:
            cd.dof.focus_distance = focus
    s.camera = ob
    return ob


def look_at(ob, target, roll=0.0):
    t = Vector(target) if not isinstance(target, bpy.types.Object) else target.matrix_world.translation
    d = t - ob.location
    q = d.to_track_quat("-Z", "Y")
    ob.rotation_euler = q.to_euler()
    if roll:
        ob.rotation_euler.rotate_axis("Z", math.radians(roll))
    return ob


def clouds(z=300.0, size_px=150, block=12.0, thick=4.0, drift=0.6, frames=(1, 2400),
           seed_offset=(40, 70), scene=None, shadows=False):
    """Облака как в игре: текстура clouds.png, пиксель = блок облака 12×12×4.

    drift — скорость сноса (блоков в секунду, вдоль +X, как в игре)."""
    import os

    import numpy as np

    from . import paths, tex
    s = scene or bpy.context.scene
    img = tex.image(os.path.join(paths.ENV, "clouds.png"))
    a = tex.pixels(img)[..., 3] > 0.5
    ox, oy = seed_offset
    a = np.roll(np.roll(a, -oy, 0), -ox, 1)[:size_px, :size_px]
    n = size_px
    half = n * block / 2
    V, F = [], []

    def quad(pts):
        i = len(V)
        V.extend(pts)
        F.append((i, i + 1, i + 2, i + 3))

    z0, z1 = z, z + thick
    for j in range(n):
        for i in range(n):
            if not a[j, i]:
                continue
            x0, y0 = -half + i * block, -half + j * block
            x1, y1 = x0 + block, y0 + block
            quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
            quad([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)])
            if i == 0 or not a[j, i - 1]:
                quad([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)])
            if i == n - 1 or not a[j, i + 1]:
                quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])
            if j == 0 or not a[j - 1, i]:
                quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
            if j == n - 1 or not a[j + 1, i]:
                quad([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)])
    me = bpy.data.meshes.new("MC_Clouds")
    me.from_pydata(V, [], F)
    ob = bpy.data.objects.new("MC_Clouds", me)
    s.collection.objects.link(ob)
    ob.visible_shadow = shadows
    mat = bpy.data.materials.new("MC_Clouds")
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.96, 0.97, 1.0, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Emission Color"].default_value = (0.75, 0.82, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.6
    me.materials.append(mat)
    # снос облаков
    f0, f1 = frames
    ob.location = (0, 0, 0)
    ob.keyframe_insert("location", index=0, frame=f0)
    ob.location.x = drift * (f1 - f0) / s.render.fps
    ob.keyframe_insert("location", index=0, frame=f1)
    for fc in tex.fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    ob.location.x = 0
    return ob


def camera_move(cam, keys, *, ease="EASE_IN_OUT", shake=0.0, seed=0):
    """Движение камеры по ключам: keys = [(кадр, положение, куда смотрит, фокусное|None)].

    Камера всегда смотрит на пустышку-цель (она тоже едет по ключам).
    shake — лёгкая «ручная» тряска в метрах (шум)."""
    from . import tex
    tgt = bpy.data.objects.new(cam.name + "_target", None)
    bpy.context.scene.collection.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f, loc, target, lens in keys:
        cam.location = loc
        cam.keyframe_insert("location", frame=f)
        tgt.location = target
        tgt.keyframe_insert("location", frame=f)
        if lens:
            cam.data.lens = lens
            cam.data.keyframe_insert("lens", frame=f)
    for idb in (cam, tgt, cam.data):
        for fc in tex.fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.easing = ease
            if shake and idb is cam:
                m = fc.modifiers.new("NOISE")
                m.strength = shake
                m.scale = 22
                m.phase = seed * 7 + fc.array_index * 13
    return tgt


def view_proxy(cuts, name="FX_View"):
    """Пустышка, которая всегда стоит в активной камере (по склейкам
    cuts = [(кадр, камера), ...]). На неё смотрят частицы-спрайты, чтобы
    в каждой склейке они были повёрнуты к своей камере."""
    from . import tex
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    cuts = sorted(cuts, key=lambda c: c[0])
    for i, (f, cam) in enumerate(cuts):
        c = ob.constraints.new("COPY_LOCATION")
        c.target = cam
        for fr, val in ((1, 0.0), (f, 1.0)):
            c.influence = val
            c.keyframe_insert("influence", frame=fr)
        if i + 1 < len(cuts):
            c.influence = 0.0
            c.keyframe_insert("influence", frame=cuts[i + 1][0])
    for fc in tex.fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return ob
