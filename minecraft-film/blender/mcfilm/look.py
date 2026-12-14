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
    "golden":   dict(elev=9, azim=-35, sun=(1.0, 0.72, 0.45), sun_power=3.2, sky=1.0,
                     air=1.2, dust=2.5, fog=0.006, fog_col=(1.0, 0.78, 0.55), exposure=0.0,
                     rim=None),
    "day":      dict(elev=48, azim=-30, sun=(1.0, 0.96, 0.9), sun_power=3.2, sky=1.0,
                     air=1.0, dust=1.0, fog=0.002, fog_col=(0.75, 0.85, 1.0), exposure=-0.3,
                     rim=None),
    "night":    dict(elev=28, azim=150, sun=(0.55, 0.68, 1.0), sun_power=0.55, sky=0.0,
                     air=1.0, dust=1.0, fog=0.010, fog_col=(0.25, 0.35, 0.6), exposure=0.6,
                     rim=(0.45, 0.6, 1.0), night_sky=(0.012, 0.018, 0.04)),
    "blood":    dict(elev=24, azim=150, sun=(1.0, 0.25, 0.18), sun_power=0.9, sky=0.0,
                     air=1.0, dust=1.0, fog=0.014, fog_col=(0.55, 0.08, 0.06), exposure=0.5,
                     rim=(1.0, 0.25, 0.2), night_sky=(0.05, 0.006, 0.006)),
    "tale":     dict(elev=14, azim=-50, sun=(1.0, 0.75, 0.5), sun_power=2.6, sky=0.7,
                     air=1.5, dust=3.0, fog=0.008, fog_col=(1.0, 0.8, 0.6), exposure=0.1,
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
    e.shadow_ray_count = 2
    e.shadow_step_count = 6
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.use_fast_gi = True
    e.fast_gi_method = "GLOBAL_ILLUMINATION"
    e.use_volumetric_shadows = True
    e.volumetric_tile_size = "8"
    e.volumetric_samples = 48
    e.volumetric_end = 220
    try:
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        s.view_settings.view_transform = "Filmic"
    if frame_range:
        s.frame_start, s.frame_end = frame_range
    s.render.image_settings.file_format = "PNG"
    return s


def world(preset="golden", scene=None, strength=None):
    """Небо + дымка (объёмный туман мира) по пресету."""
    s = scene or bpy.context.scene
    p = PRESETS[preset]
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


def sun(preset="golden", name="Sun", scene=None, power=None):
    s = scene or bpy.context.scene
    p = PRESETS[preset]
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "SUN")
    ld.energy = power if power is not None else p["sun_power"]
    ld.color = p["sun"]
    ld.angle = math.radians(1.5)
    ld.use_shadow = True
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
    if ob.name not in s.collection.objects:
        s.collection.objects.link(ob)
    # солнце светит С направления азимута/высоты
    el, az = math.radians(p["elev"]), math.radians(p["azim"])
    d = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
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


def point(name, loc, color=(1.0, 0.7, 0.4), power=60.0, radius=0.2, scene=None):
    s = scene or bpy.context.scene
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, color, radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    s.collection.objects.link(ob)
    return ob


def compositor(scene=None, bloom=0.6, vignette=0.35, saturation=1.08, tint=None,
               threshold=0.9):
    """Bloom (Glare), виньетка и лёгкая цветокоррекция."""
    s = scene or bpy.context.scene
    tree = bpy.data.node_groups.new("MC_Comp", "CompositorNodeTree")
    if hasattr(tree, "interface"):
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n = tree.nodes
    rl = n.new("CompositorNodeRLayers")
    rl.scene = s
    cur = rl.outputs["Image"]

    if bloom > 0:
        g = n.new("CompositorNodeGlare")
        _set_input(g, "Type", "Bloom")
        _set_input(g, "Quality", "High")
        _set_input(g, "Threshold", threshold)
        _set_input(g, "Strength", bloom)
        _set_input(g, "Size", 0.75)
        tree.links.new(cur, g.inputs["Image"])
        cur = g.outputs["Image"]

    hs = n.new("CompositorNodeHueSat")
    _set_input(hs, "Saturation", saturation)
    tree.links.new(cur, hs.inputs["Image"])
    cur = hs.outputs["Image"]

    if tint is not None:
        mix = n.new("ShaderNodeMix") if False else n.new("CompositorNodeColorBalance")
        # lift/gamma/gain: лёгкий сдвиг теней в холод, светов в тепло
        try:
            mix.inputs["Gain"].default_value = (*tint, 1.0)
        except (KeyError, TypeError):
            mix.correction_method = "LIFT_GAMMA_GAIN"
            mix.gain = tint
        tree.links.new(cur, mix.inputs["Image"])
        cur = mix.outputs["Image"]

    if vignette > 0:
        em = n.new("CompositorNodeEllipseMask")
        _set_input(em, "Size", (0.98, 0.98))
        bl = n.new("CompositorNodeBlur")
        _set_input(bl, "Size", (220.0, 220.0))
        tree.links.new(em.outputs[0], bl.inputs[0])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = vignette
        inv = n.new("CompositorNodeInvert") if False else None
        # множитель = 1 - vignette*(1-mask): mix(A=изображение, B=маска, MULTIPLY)
        tree.links.new(cur, mx.inputs["A"])
        tree.links.new(bl.outputs[0], mx.inputs["B"])
        cur = mx.outputs["Result"]

    out = n.new("NodeGroupOutput") if hasattr(tree, "interface") else n.new("CompositorNodeComposite")
    tree.links.new(cur, out.inputs[0])
    if hasattr(s, "compositing_node_group"):
        s.compositing_node_group = tree
    else:
        s.use_nodes = True
    s.render.use_compositing = True
    return tree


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
