"""Объёмный реквизит из текстур Minecraft: яйцо дракона, фонарь в руке, луна.

    egg = props3d.dragon_egg("Egg", (0, 22, Z + 42))
    props3d.egg_heartbeat(egg, light, [40, 64, 88], f1=240)
    props3d.egg_teleport(egg, 120, (1.5, 19.0, Z + 41), camera=cam)

    lan = props3d.lantern("Lantern")
    props3d.hold_lantern(ch, lan, "L")

    moon = props3d.moon("Moon", (60, -30, Z + 70), size=9, face=(0, 22, Z + 43))
    props3d.moon_redden(moon, 300, 420)

Яйцо — модель ванильного блока (восемь ступенчатых коробок, текстура
dragon_egg.png). Фонарь — модель блока lantern (корпус 6×7, крышка 4×2,
ушко из двух скрещённых квадратов). Луна — плоскость с текстурой
celestial/moon/full_moon.png, светится сама и не отбрасывает тень.
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

from . import blocks, paths, particles, sfx, tex

# ---------------------------------------------------------------------------
# Яйцо дракона
# ---------------------------------------------------------------------------

# коробки ванильной модели dragon_egg.json, пиксели блока (0..16)
EGG_BOXES = [
    ((6, 6, 15), (10, 10, 16)),
    ((5, 5, 14), (11, 11, 15)),
    ((4, 4, 13), (12, 12, 14)),
    ((3, 3, 11), (13, 13, 13)),
    ((2, 2, 8), (14, 14, 11)),
    ((1, 1, 3), (15, 15, 8)),
    ((2, 2, 1), (14, 14, 3)),
    ((3, 3, 0), (13, 13, 1)),
]


def _uv_box(a, b):
    """Развёртка коробки как в моделях Minecraft: боковины берут пиксели
    текстуры по своему месту в блоке."""
    r = {}
    for f in ("+x", "-x", "+y", "-y"):
        u0, u1 = (a[1], b[1]) if f in ("+x", "-x") else (a[0], b[0])
        r[f] = (u0, 16 - b[2], u1, 16 - a[2])
    r["+z"] = r["-z"] = (a[0], 16 - b[1], b[0], 16 - a[1])
    return r


def _egg_material():
    """Яйцо как в игре: ванильная текстура dragon_egg.png — почти чёрное, с
    тёмно-фиолетовыми крапинками, матовое (без бликов). Крапинки чуть
    светятся своим же фиолетовым; сила свечения — ключами (стук сердца)."""
    name = "dragon_egg_glow"
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    img = tex.image(paths.BLOCKS + "/dragon_egg.png")
    mat = tex.material(name, img, roughness=0.85, specular=0.12, emission=2.2)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    timg = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    # цвет: текстура чуть светлее и сочнее — узор виден даже ночью, как в игре
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 1.3
    hs.inputs["Value"].default_value = 2.2
    nt.links.new(timg.outputs["Color"], hs.inputs["Color"])
    for l in list(nt.links):
        if l.to_socket == bsdf.inputs["Base Color"]:
            nt.links.remove(l)
    nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    # маска крапинок: фиолетовые пиксели (синий заметно больше зелёного)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 60.0
    mul.use_clamp = True
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0, 0, 0, 1)
    # тот же фиолетовый, что в текстуре (45, 1, 51), только ярче — без белёсого
    mix.inputs["B"].default_value = (0.10, 0.0, 0.14, 1)
    nt.links.new(timg.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Blue"], sub.inputs[0])
    nt.links.new(sep.outputs["Green"], sub.inputs[1])
    nt.links.new(sub.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs["Factor"])
    for l in list(nt.links):
        if l.to_socket == bsdf.inputs["Emission Color"]:
            nt.links.remove(l)
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
    return mat


def dragon_egg(name, loc, *, scale=1.0, collection=None):
    """Яйцо дракона. loc — середина низа (ставим прямо на верх блока)."""
    m = _egg_material()
    mesh = blocks._Mesh()
    for a, b in EGG_BOXES:
        uvs = _uv_box(a, b)
        blocks._box_px(mesh, (-0.5, -0.5, 0.0), a, b, uvs, m)
    ob = mesh.build(name, collection)
    ob.location = loc
    ob.scale = (scale,) * 3
    return ob


def egg_heartbeat(egg, light, beats, *, base=2.2, peak=8.0, light_base=None, light_peak=None):
    """Стук сердца: на каждый удар (кадр) свечение крапинок и фиолетового света
    вспыхивает двумя толчками («тук-тук») и гаснет."""
    mat = egg.active_material
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    sock = bsdf.inputs["Emission Strength"]
    lb = light_base if light_base is not None else (light.data.energy if light else 0)
    lp = light_peak if light_peak is not None else lb * 2.6

    def key(f, s, l):
        sock.default_value = s
        sock.keyframe_insert("default_value", frame=f)
        if light:
            light.data.energy = l
            light.data.keyframe_insert("energy", frame=f)

    beats = sorted(beats)
    key(beats[0] - 6, base, lb)
    for i, b in enumerate(beats):
        # частое сердце: удары ближе 16 кадров — затухание короче
        gap = beats[i + 1] - b if i + 1 < len(beats) else 99
        dec = max(8, min(14, gap - 2))
        key(b - 1, base, lb)
        key(b + 1, peak, lp)
        key(b + 4, base * 1.4, lb * 1.2)
        key(b + 6, peak * 0.8, lp * 0.85)
        key(b + dec, base, lb)
        # «тук-тук» — в такт вспышкам (второй толчок через 0,24 с ≈ 6 кадров)
        sfx.at(b, "synth/heartbeat", obj=egg, vol=0.9, var=0.0, reach=2.5)


def _vis_keys(ob, keys):
    """keys: {кадр: виден?} — ключи hide_render (CONSTANT)."""
    for f in sorted(keys):
        ob.hide_render = not keys[f]
        ob.keyframe_insert("hide_render", frame=f)


def egg_teleport(egg, frame, to, *, camera=None, seed=0, frm=None):
    """Хлопок: яйцо исчезает на кадре frame и в тот же кадр стоит в точке to.
    Фиолетовые искры в обеих точках. frm — откуда (по умолчанию текущее место)."""
    p0 = Vector(frm) if frm is not None else egg.location.copy()
    egg.location = p0
    egg.keyframe_insert("location", frame=frame - 1)
    egg.location = to
    egg.keyframe_insert("location", frame=frame)
    for fc in tex.fcurves(egg):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    h = 0.5 * egg.scale[2]
    # ХЛОП: телепорт эндермена (как у яйца дракона в игре)
    sfx.at(frame, "mob/endermen/portal", pos=(p0.x, p0.y, p0.z + h), vol=0.7, var=0.04)
    sfx.at(frame + 1, "mob/endermen/portal2", pos=(to[0], to[1], to[2] + h), vol=0.55,
           pitch=1.1, var=0.04)
    particles.burst(f"{egg.name}_pop{frame}a", (p0.x, p0.y, p0.z + h), frame, kind="portal",
                    count=22, speed=(0.6, 2.2), life=(12, 26), size=(0.12, 0.05), gravity=0.4,
                    camera=camera, seed=seed, radius=0.35)
    particles.burst(f"{egg.name}_pop{frame}b", (to[0], to[1], to[2] + h), frame + 1,
                    kind="portal", count=16, speed=(0.3, 1.4), life=(10, 22),
                    size=(0.1, 0.04), gravity=0.4, camera=camera, seed=seed + 1, radius=0.4)


def egg_light_follow(egg, light):
    """Фиолетовый свет переезжает вместе с яйцом (телепорты)."""
    light.location = (egg.location.x, egg.location.y, egg.location.z + 0.9)
    bpy.context.view_layer.update()
    mw = light.matrix_world.copy()
    light.parent = egg
    light.matrix_parent_inverse = egg.matrix_world.inverted()
    light.matrix_world = mw


def egg_aura(egg, frames, *, camera=None, rate=6.0, seed=0, beats=(), at=None):
    """Медленно поднимающиеся фиолетовые искры над яйцом. На удары сердца —
    короткий выброс ещё нескольких искр (частицы «в такт»)."""
    x, y, z = at or tuple(egg.location)
    out = particles.smoke(f"{egg.name}_aura", (x, y, z + 0.35), frames, kind="portal",
                          rate=rate, life=(30, 54), rise=0.35, drift=(0.0, 0.0),
                          size=(0.09, 0.03), spread=0.42, camera=camera, seed=seed)
    rnd = random.Random(seed + 7)
    for i, b in enumerate(beats):
        out += particles.burst(f"{egg.name}_beat{i}", (x, y, z + 0.6), b + 1, kind="portal",
                               count=6, speed=(0.2, 0.6), life=(16, 30), size=(0.08, 0.03),
                               gravity=0.5, camera=camera, seed=rnd.randint(0, 9999),
                               radius=0.45)
    return out


# ---------------------------------------------------------------------------
# Фонарь
# ---------------------------------------------------------------------------

LANTERN_SCALE = 0.62          # блок-фонарь в руке (в игре предмет меньше блока)


def lantern(name, *, scale=LANTERN_SCALE, light=True, power=110.0, collection=None):
    """Фонарь блоком: начало координат — верх ушка (за него держат)."""
    m = blocks._materials_for("lantern")["side"]
    mesh = blocks._Mesh()
    top = 11.0                                    # верх ушка, px
    o = (-0.5, -0.5, -top / 16)
    uvs = {f: (0, 2, 6, 9) for f in ("+x", "-x", "+y", "-y")}
    uvs["+z"] = uvs["-z"] = (0, 9, 6, 15)
    blocks._box_px(mesh, o, (5, 5, 0), (11, 11, 7), uvs, m)
    uvs2 = {f: (1, 0, 5, 2) for f in ("+x", "-x", "+y", "-y")}
    uvs2["+z"] = uvs2["-z"] = (1, 10, 5, 14)
    blocks._box_px(mesh, o, (6, 6, 7), (10, 10, 9), uvs2, m)
    # ушко: два скрещённых квадрата 3×2 px
    s = 1 / 16
    for (ax, ay), (bx, by), uv in (((6.5, 8), (9.5, 8), (11, 1, 14, 3)),
                                   ((8, 6.5), (8, 9.5), (11, 10, 14, 12))):
        u0, v0, u1, v1 = uv
        q = [(o[0] + ax * s, o[1] + ay * s, o[2] + 9 * s),
             (o[0] + bx * s, o[1] + by * s, o[2] + 9 * s),
             (o[0] + bx * s, o[1] + by * s, o[2] + 11 * s),
             (o[0] + ax * s, o[1] + ay * s, o[2] + 11 * s)]
        mesh.quad(q, ((u0 / 16, 1 - v1 / 16), (u1 / 16, 1 - v1 / 16),
                      (u1 / 16, 1 - v0 / 16), (u0 / 16, 1 - v0 / 16)), m)
    ob = mesh.build(name, collection)
    ob.scale = (scale,) * 3
    ob.visible_shadow = False                     # свет внутри — тень корпуса не нужна
    if light:
        ld = bpy.data.lights.new(name + "_light", "POINT")
        ld.color = (1.0, 0.68, 0.36)
        ld.energy = power
        ld.shadow_soft_size = 0.12
        ld.volume_factor = 0.0
        lo = bpy.data.objects.new(name + "_light", ld)
        (collection or bpy.context.scene.collection).objects.link(lo)
        lo.parent = ob
        lo.location = (0, 0, -7.5 / 16)          # пламя внутри корпуса (локально, до масштаба)
        ob["light"] = lo.name
    return ob


def hold_lantern(ch, ob, side="R", *, drop_px=3.2):
    """Фонарь висит из кулака отвесно, куда бы ни смотрела рука: пустышка на
    кончике кисти, фонарь копирует её положение (поворот — свой, мировой)."""
    from .character import PX
    rig = ch.rig
    bone = f"hand.{side}"
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    tip = bpy.data.objects.new(f"{ob.name}_grip", None)
    tip.empty_display_size = 0.05
    bpy.context.scene.collection.objects.link(tip)
    want = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, -drop_px * PX, 0))
    tip.parent = rig
    tip.parent_type = "BONE"
    tip.parent_bone = bone
    bpy.context.view_layer.update()
    tip.matrix_world = want
    c = ob.constraints.new("COPY_LOCATION")
    c.target = tip
    ob.rotation_euler = (0, 0, 0)
    return tip


def lantern_sway(ob, f0, f1, *, amp=7.0, period=30, seed=0):
    """Лёгкое покачивание фонаря на ушке (градусы)."""
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.28)
    f = f0
    ob.rotation_euler = (0, 0, 0)
    ob.keyframe_insert("rotation_euler", frame=f0 - 1)
    while f <= f1:
        t = (f - f0) / period * 2 * math.pi
        k = min(1.0, (f - f0) / period)               # раскачка нарастает
        ob.rotation_euler = (math.radians(k * amp * math.sin(t + ph)),
                             math.radians(k * amp * 0.6 * math.sin(0.7 * t + ph * 1.3)), 0)
        ob.keyframe_insert("rotation_euler", frame=f)
        f += period // 4


# ---------------------------------------------------------------------------
# Луна
# ---------------------------------------------------------------------------

def moon(name, loc, *, size=8.0, face=None, camera=None, strength=3.0, collection=None):
    """Пиксельная луна из игры. face — точка, на которую смотрит плоскость
    (комната), или camera — следить за камерой."""
    img = tex.image(paths.ASSETS + "/13_environment/celestial/moon/full_moon.png")
    mat = bpy.data.materials.get("moon_mc")
    if mat is None:
        mat = bpy.data.materials.new("moon_mc")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img
        ti.interpolation = "Closest"
        # белая → кроваво-красная: умножаем на цвет (ключи в moon_redden)
        tint = nt.nodes.new("ShaderNodeMix")
        tint.name = "Tint"
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 1.0
        tint.inputs["B"].default_value = (1.0, 1.0, 1.0, 1.0)
        em = nt.nodes.new("ShaderNodeEmission")
        em.name = "Glow"
        em.inputs["Strength"].default_value = strength
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(ti.outputs["Color"], tint.inputs["A"])
        nt.links.new(tint.outputs["Result"], em.inputs["Color"])
        # чёрный фон текстуры — прозрачный (луна в игре накладывается сложением)
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.04
        nt.links.new(ti.outputs["Color"], bw.inputs["Color"])
        nt.links.new(bw.outputs["Val"], gt.inputs[0])
        nt.links.new(gt.outputs[0], mx.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        mat.surface_render_method = "DITHERED"
    me = bpy.data.meshes.new(name)
    h = size / 2
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.location = loc
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_glossy = False
    if camera is not None:
        c = ob.constraints.new("TRACK_TO")
        c.target = camera
        c.track_axis, c.up_axis = "TRACK_Z", "UP_Y"
    elif face is not None:
        d = Vector(face) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return ob


MOON_RED = (1.0, 0.16, 0.1, 1.0)


def moon_redden(ob, f0, f1, *, color=MOON_RED, strength=None):
    """Луна краснеет от f0 до f1 (кровавая луна)."""
    nt = ob.active_material.node_tree
    sock = nt.nodes["Tint"].inputs["B"]
    sock.default_value = (1.0, 1.0, 1.0, 1.0)
    sock.keyframe_insert("default_value", frame=f0)
    sock.default_value = color
    sock.keyframe_insert("default_value", frame=f1)
    if strength is not None:
        g = nt.nodes["Glow"].inputs["Strength"]
        g.keyframe_insert("default_value", frame=f0)
        g.default_value = strength
        g.keyframe_insert("default_value", frame=f1)


def lantern_put_down(ob, frame, loc, *, dur=4):
    """Поставить фонарь из руки на пол/блок: с кадра frame он плавно (dur
    кадров) опускается из кисти в loc (верх ушка) и дальше стоит сам.
    Вызывать после всех ключей персонажа: место кисти берём из сцены."""
    sc = bpy.context.scene
    cur = sc.frame_current
    c = next(c for c in ob.constraints if c.type == "COPY_LOCATION")
    sc.frame_set(frame - 1)
    held = c.target.matrix_world.translation.copy()
    sc.frame_set(cur)
    lantern_rest(ob, loc, since=frame)
    ob.location = held
    ob.keyframe_insert("location", frame=frame)
    ob.location = loc
    ob.keyframe_insert("location", frame=frame + dur)
    ob.rotation_euler = (0, 0, 0)
    ob.keyframe_insert("rotation_euler", frame=frame + dur)


def lantern_rest(ob, loc, *, until=None, since=None):
    """Фонарь стоит/висит сам по себе в точке loc (верх ушка), пока его не взяли.
    until — кадр, с которого он в руке (связь с кистью включается);
    since — кадр, с которого его поставили обратно (связь выключается)."""
    c = next((c for c in ob.constraints if c.type == "COPY_LOCATION"), None)
    ob.location = loc
    # взял / поставил: звук фонаря из игры
    if until is not None:
        sfx.at(until, "block/lantern/break", pos=loc, vol=0.35, pitch=1.2)
    if since is not None:
        sfx.at(since, "block/lantern/place", pos=loc, vol=0.5)
    if c is None:
        return
    # только since — с начала в руке; иначе с начала стоит сам по себе
    keys = {1: 1.0 if (since is not None and until is None) else 0.0}
    if until is not None:
        keys[until - 1] = 0.0
        keys[until] = 1.0
    if since is not None:
        keys[since - 1] = 1.0
        keys[since] = 0.0
    for f in sorted(keys):
        c.influence = keys[f]
        c.keyframe_insert("influence", frame=f)
    for fc in tex.fcurves(ob):
        if "influence" in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


# ---------------------------------------------------------------------------
# Колокол (модель блока bell: корпус 6×7×6 px, юбка 8×2×8) на кронштейне
# ---------------------------------------------------------------------------

def _bell_material():
    """Одна картинка 16×16 из трёх текстур колокола: bell_side как есть,
    bell_top в клетку (8..16, 0..8), bell_bottom — в (8..16, 8..16)."""
    name = "mc_bell_atlas"
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    import numpy as np

    def arr(fn):
        im = tex.image(paths.BLOCKS + "/" + fn)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        return a[::-1]                      # строка 0 — верхняя (как в файле)
    side, top, bottom = arr("bell_side.png"), arr("bell_top.png"), arr("bell_bottom.png")
    atlas = side.copy()
    atlas[0:8, 8:16] = top[0:8, 0:8]
    atlas[8:16, 8:16] = bottom[0:8, 0:8]
    img = tex.new_image("bell_atlas", atlas[::-1].copy())
    return tex.material(name, img, roughness=0.35, specular=0.6)


def bell(name, loc, *, facing=0.0, bracket=1.0, collection=None):
    """Колокол, подвешенный к стене. loc — точка крепления (ось качания),
    facing — направление кронштейна от стены (° от +X). Возвращает
    (корпус-качалка, кронштейн): корпус качается вокруг своей оси X."""
    m = _bell_material()
    mesh = blocks._Mesh()
    body = {f: (1, 0, 7, 7) for f in ("+x", "-x", "+y", "-y")}
    body["+z"] = body["-z"] = (9, 1, 15, 7)
    blocks._box_px(mesh, (0, 0, 0), (-3, -3, -9), (3, 3, -2), body, m)
    lip = {f: (0, 7, 8, 9) for f in ("+x", "-x", "+y", "-y")}
    lip["+z"] = (8, 0, 16, 8)
    lip["-z"] = (8, 8, 16, 16)
    blocks._box_px(mesh, (0, 0, 0), (-4, -4, -11), (4, 4, -9), lip, m)
    # ушко: короткая перекладина к оси
    bar = {f: (1, 0, 3, 2) for f in ("+x", "-x", "+y", "-y", "+z", "-z")}
    blocks._box_px(mesh, (0, 0, 0), (-1, -1, -2), (1, 1, 0), bar, m)
    ob = mesh.build(name, collection)
    ob.location = loc
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (0, 0, math.radians(facing - 90))
    ob.visible_shadow = True
    # кронштейн: тёмная дубовая балка от стены до оси
    wood = blocks.block_material("dark_oak_log")
    bm = blocks._Mesh()
    full = {f: (0, 0, 16, 16) for f in ("+x", "-x", "+y", "-y", "+z", "-z")}
    L = int(round(bracket * 16))
    blocks._box_px(bm, (0, 0, 0), (-1.5, -L, -0.5), (1.5, 2, 2.5), full, wood)
    br = bm.build(name + "_bracket", collection)
    br.location = loc
    br.rotation_euler = (0, 0, math.radians(facing - 90))
    return ob, br


def bell_ring(ob, frame, *, swings=4, amp=34.0, period=10, pos=None):
    """Удар в колокол: качается всё слабее (вокруг оси X корпуса) + звук."""
    rz = ob.rotation_euler[2]
    ob.rotation_euler = (0.0, 0.0, rz)
    ob.keyframe_insert("rotation_euler", index=0, frame=frame)
    for k in range(swings * 2):
        a = amp * (0.72 ** k) * (1 if k % 2 == 0 else -1)
        ob.rotation_euler = (math.radians(a), 0.0, rz)
        ob.keyframe_insert("rotation_euler", index=0, frame=frame + period // 2 + k * period)
    ob.rotation_euler = (0.0, 0.0, rz)
    ob.keyframe_insert("rotation_euler", index=0, frame=frame + period // 2 + swings * 2 * period)
    p = tuple(pos) if pos is not None else tuple(ob.location)
    sfx.at(frame, "block/bell/bell_use01", pos=p, vol=1.0)
    sfx.at(frame + 2, "block/bell/resonate", pos=p, vol=0.6)


# ---------------------------------------------------------------------------
# Глаза в лесу: пары светящихся точек, бредут и моргают
# ---------------------------------------------------------------------------

def forest_eyes(name, pts, frames, *, colors=((1.0, 0.15, 0.1),), size=0.16, gap=0.34,
                seed=0, drift=1.2, appear=(0, 40), collection=None, camera=None):
    """Десятки глаз в темноте. pts — (x, y, z) середины пар; пары плывут
    (drift м за шот), моргают, загораются вразнобой за appear кадров.
    Каждая пара — свой объект (два квадрата), смотрит на camera (или на −Y)."""
    rnd = random.Random(seed)
    f0, f1 = frames
    out = []
    for i, p in enumerate(pts):
        col = colors[i % len(colors)]
        mat = tex.flat(f"{name}_{i}_mat", col, emission=14.0)
        mesh = blocks._Mesh()
        h = size / 2
        for sx in (-gap / 2, gap / 2):
            q = [(sx - h, 0, -h * 0.6), (sx + h, 0, -h * 0.6), (sx + h, 0, h * 0.6),
                 (sx - h, 0, h * 0.6)]
            mesh.quad(q, [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
        ob = mesh.build(f"{name}_{i}", collection)
        ob.location = p
        ob.visible_shadow = False
        if camera is not None:
            c = ob.constraints.new("DAMPED_TRACK")
            c.target = camera
            c.track_axis = "TRACK_NEGATIVE_Y"
        # дрейф: медленно, с остановками
        ang = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(0.4, 1.0) * drift
        t_on = f0 + rnd.randint(appear[0], appear[1])
        ob.location = p
        ob.keyframe_insert("location", frame=f0)
        ob.location = (p[0] + math.cos(ang) * d, p[1] + math.sin(ang) * d, p[2])
        ob.keyframe_insert("location", frame=f1)
        # загорается и моргает (масштаб по Z)
        ob.scale = (1, 1, 0.0)
        ob.keyframe_insert("scale", index=2, frame=t_on - 1)
        ob.scale = (1, 1, 1.0)
        ob.keyframe_insert("scale", index=2, frame=t_on + 3)
        f = t_on + rnd.randint(25, 70)
        while f < f1 - 6:
            for df, v in ((0, 1.0), (2, 0.0), (5, 1.0)):
                ob.scale = (1, 1, v)
                ob.keyframe_insert("scale", index=2, frame=f + df)
            f += rnd.randint(40, 110)
        out.append(ob)
    return out
