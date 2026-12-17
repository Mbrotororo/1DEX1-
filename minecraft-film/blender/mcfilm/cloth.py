"""Ткань: знамёна Minecraft, которые колышутся на ветру.

Текстура собирается как в игре: основа banner/base.png, окрашенная в цвет
краски, сверху слои-узоры (rhombus, circle, border ...) своего цвета.
Полотно — сетка 10×20; верхний край закреплён, низ свободен. Колыхание дают
две волны (модификатор Wave) и шум, сила растёт к низу полотна. Это не
симуляция с запеканием, поэтому любой кадр рендерится сам по себе — можно
рендерить каждый второй кадр и куски шота в любом порядке.

    cloth.banner("Gate_L", loc=(-7, -37.1, 107), facing=(0, -1),
                 layers=ORDER, scale=2.0)
"""

import math

import bpy
import numpy as np

from . import paths, tex

# цвета красок Minecraft (DyeColor, sRGB)
DYE = {
    "white": "F9FFFE", "orange": "F9801D", "magenta": "C74EBD", "light_blue": "3AB3DA",
    "yellow": "FED83D", "lime": "80C71F", "pink": "F38BAA", "gray": "474F52",
    "light_gray": "9D9D97", "cyan": "169C9C", "purple": "8932B8", "blue": "3C44AA",
    "brown": "835432", "green": "5E7C16", "red": "B02E26", "black": "1D1D21",
}

# герб Ордена: красное поле, золотой ромб, чёрное яйцо, золотая кайма
ORDER = ("red", [("rhombus", "yellow"), ("circle", "black"), ("border", "yellow")])
# Херобрин и его отряд (понадобится позже)
DARK = ("black", [("gradient", "red"), ("skull", "light_gray")])

FACE = (1, 1, 21, 41)       # лицевая сторона полотна в развёртке 64×64 (x0, y0, x1, y1)


def _srgb(hexs):
    c = np.array([int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)
    return c


def banner_image(name, base="red", layers=()):
    """Картинка 20×40 (sRGB) с гербом. Пиксели как в игре: краска × фактура."""
    key = f"banner_{name}"
    img = bpy.data.images.get(key)
    if img:
        return img
    d = paths.MOBS + "/banner/"
    x0, y0, x1, y1 = FACE

    def crop(fname):
        arr = tex.pixels(tex.image(d + fname))        # строка 0 — нижняя
        h = arr.shape[0]
        return arr[h - y1:h - y0, x0:x1].copy()       # (40, 20, 4)

    bt = crop("base.png")
    out = np.zeros_like(bt)
    out[..., :3] = bt[..., :3] * _srgb(DYE[base])
    out[..., 3] = 1.0
    for pat, col in layers:
        p = crop(f"{pat}.png")
        a = p[..., 3:4]
        c = p[..., :3] * _srgb(DYE[col])
        out[..., :3] = out[..., :3] * (1 - a) + c * a
    img = bpy.data.images.new(key, 20, 40, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(out.ravel())
    img.pack()
    return img


def _material(name, img):
    m = tex.material(f"banner_{name}", img, alpha="OPAQUE", roughness=0.95, specular=0.1,
                     strip=False)
    m.use_backface_culling = False
    # ткань просвечивает на солнце: немного «подсветки» сзади
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.0
    if "Diffuse Roughness" in bsdf.inputs:
        bsdf.inputs["Diffuse Roughness"].default_value = 0.5
    return m


def banner(name, loc, facing=(0, -1), *, design=ORDER, scale=1.0, nx=10, ny=20,
           wind=1.0, seed=0, collection=None, pole=True, wall=True):
    """Знамя. loc — середина верхнего края (крепление), facing — куда смотрит лицо.

    scale=1 — размер как в игре (1.25 × 2.5 м); на стенах замка лучше 2–3.
    wind — сила колыхания (0 — висит неподвижно).
    pole — деревянная перекладина сверху, как у настенного знамени.
    wall — висит на стене: колышется слабее и только наружу (не уходит в кладку);
           wall=False — свободно висит на древке / под аркой.
    """
    coll = collection or bpy.context.scene.collection
    base, layers = design
    img = banner_image(f"{base}_" + "_".join(f"{p}-{c}" for p, c in layers), base, layers)
    mat = _material(img.name, img)

    W, H = 20 / 16 * scale, 40 / 16 * scale
    fx, fy = facing
    amp = 0.35 if wall else 1.0
    if wall and wind > 0:
        # самый сильный размах (волны + шум) — столько и отступаем от стены
        off = (0.15 + 0.125) * scale * wind * amp + 0.03
        loc = (loc[0] + fx * off, loc[1] + fy * off, loc[2])
    verts, faces, uvs, wts = [], [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            verts.append(((u - 0.5) * W, -v * H, 0.0))      # локально: X ширина, -Y вниз
            t = v
            wts.append(t ** 1.3)
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    lu = []
    for f in faces:
        for vi in f:
            x, y, _ = verts[vi]
            lu += [x / W + 0.5, 1.0 + y / H]
    uvl.data.foreach_set("uv", lu)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    vg = ob.vertex_groups.new(name="free")
    for i, wv in enumerate(wts):
        vg.add([i], wv, "REPLACE")

    # ориентация: локальный -Y → вниз, локальный +Z (нормаль) → facing
    ob.rotation_euler = (math.pi / 2, 0.0, math.atan2(fx, -fy))
    ob.location = loc

    if wind > 0:
        rnd = np.random.default_rng(seed)
        for k, (hgt, width, speed, narrow) in enumerate(
                ((0.10, 1.6, 0.05, 1.2), (0.05, 0.7, 0.09, 1.8))):
            md = ob.modifiers.new(f"wave{k}", "WAVE")
            md.use_x, md.use_y = False, True        # волна бежит сверху вниз
            md.use_cyclic = True
            md.use_normal = True
            md.use_normal_x = md.use_normal_y = False
            md.use_normal_z = True
            md.height = hgt * scale * wind * amp
            md.width = width * scale
            md.speed = speed * wind
            md.narrowness = narrow
            md.time_offset = -float(rnd.uniform(0, 200))
            md.vertex_group = "free"
            md.start_position_y = 0.0
        tx = bpy.data.textures.get("cloth_noise") or bpy.data.textures.new("cloth_noise", "CLOUDS")
        tx.noise_scale = 0.8
        md = ob.modifiers.new("gust", "DISPLACE")
        md.texture = tx
        md.texture_coords = "GLOBAL"
        md.strength = 0.25 * scale * wind * amp
        md.mid_level = 0.5
        md.vertex_group = "free"
        md.direction = "NORMAL"
        # порыв: шум ползёт по полотну — ткань «стоит» в пространстве шума,
        # а пустой объект-координаты едет по ветру
        emp = bpy.data.objects.new(f"{name}_wind", None)
        coll.objects.link(emp)
        md.texture_coords = "OBJECT"
        md.texture_coords_object = emp
        x0 = float(rnd.uniform(-50, 50))
        emp.location = (x0, 0.0, 0.0)
        emp.keyframe_insert("location", frame=1)
        emp.location = (x0 - 60 * wind, 0.0, 10.0)
        emp.keyframe_insert("location", frame=2401)
        for fc in _fcurves(emp):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        sub = ob.modifiers.new("smooth", "SUBSURF")
        sub.levels = sub.render_levels = 1
        sub.subdivision_type = "SIMPLE"

    if pole:
        pm = tex.material("pole_dark_oak", tex.image(paths.BLOCKS + "/dark_oak_planks.png"))
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        p = bpy.context.active_object
        p.name = f"{name}_pole"
        for c in p.users_collection:
            c.objects.unlink(p)
        coll.objects.link(p)
        p.scale = (W + 2 / 16 * scale, 2 / 16 * scale, 2 / 16 * scale)
        p.rotation_euler = (0, 0, math.atan2(fx, -fy))
        p.location = (loc[0], loc[1], loc[2] + 1 / 16 * scale)
        p.data.materials.append(pm)
        _pole_uv(p, scale)
    return ob


def _pole_uv(ob, scale):
    """Развёртка перекладины как у блока: 16 пикселей доски на блок (scale),
    квадратные пиксели на всех гранях. У куба по умолчанию каждая грань — вся
    текстура, и на длинной тонкой перекладине доски растянуты в 11 раз."""
    me = ob.data
    sx, sy, sz = ob.scale
    uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            dims = (co.x * sx, co.y * sy, co.z * sz)
            uv.data[li].uv = (dims[a] / scale + 0.5, dims[b] / scale + 0.5)


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def castle_banners(z0, layout, frames=(1, 2400), collection=None):
    """Знамёна Ордена на замке: у ворот, на южной стене, на угловых башнях."""
    out = []
    gx, gy = layout["gate"]
    top = z0 + layout["wall_h"]
    # по два больших знамени на башнях ворот, лицом наружу (на юг)
    for i, bx in enumerate((gx - 6, gx + 7)):
        out.append(banner(f"Banner_gate{i}", (bx, gy - 4.15, top + 6), (0, -1), scale=2.6,
                          seed=i, collection=collection))
    # на южной стене между контрфорсами (контрфорсы: x = −38, −29, 8, 17, 26 …)
    for i, bx in enumerate((-33.0, -24.0, 13.0, 22.0)):
        out.append(banner(f"Banner_wall{i}", (bx, layout["y0"] - 0.1, top - 1),
                          (0, -1), scale=2.0, seed=10 + i, collection=collection))
    # на внутренней стороне той же стены (видно со двора и со стены);
    # восточнее x=12 у стены лестница
    for i, bx in enumerate((-30.0, -16.0)):
        out.append(banner(f"Banner_in{i}", (bx, layout["y0"] + 3.1, top - 1),
                          (0, 1), scale=2.0, seed=20 + i, collection=collection))
    # на угловых башнях, там где в них упирается южная стена: лицом вдоль стены
    X0, X1, Y0 = layout["x0"], layout["x1"], layout["y0"]
    for i, (bx, fx) in enumerate(((X1 - 1 - 6 - 0.1, -1), (X0 + 1 + 6 + 1.1, 1))):
        out.append(banner(f"Banner_tower{i}", (bx, Y0 + 1.5, top + 6), (fx, 0), scale=2.0,
                          seed=30 + i, collection=collection))
    return out


def cape(ch, *, design=ORDER, width_px=10, length_px=17, wind=0.6, seed=0, collection=None):
    """Плащ за спиной (Командор): полотно от плеч до колен, крепится к кости
    chest и колышется. Рисунок — как у знамени (герб Ордена на спине).

    Взмах плаща при беге/развороте: cape_swing(ob, кадр, градусы)."""
    from . import items
    from .character import PX
    coll = collection or bpy.context.scene.collection
    base, layers = design
    img = banner_image(f"{base}_" + "_".join(f"{p}-{c}" for p, c in layers), base, layers)
    mat = _material(img.name, img)
    nx, ny = 6, 14
    W, L = width_px * PX, length_px * PX
    verts, faces, lu, wts = [], [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            verts.append(((u - 0.5) * W, 0.0, -v * L))
            wts.append(v ** 1.2)
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + nx + 1, a + nx + 2, a + 1))
    for f in faces:
        for vi in f:
            x, _, z = verts[vi]
            # вид со спины: левый край картинки — у правого плеча (−X → +X зеркально)
            lu += [0.5 - x / W, 1.0 + z / L]
    me = bpy.data.meshes.new(f"{ch.name}_cape_mesh")
    me.from_pydata(verts, [], faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", lu)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(f"{ch.name}_cape", me)
    coll.objects.link(ob)
    vg = ob.vertex_groups.new(name="free")
    for i, wv in enumerate(wts):
        vg.add([i], wv, "REPLACE")
    rnd = np.random.default_rng(seed)
    amp = 0.06 * wind
    for k, (hgt, width, speed) in enumerate(((amp, 0.5, 0.06), (amp * 0.5, 0.25, 0.1))):
        md = ob.modifiers.new(f"wave{k}", "WAVE")
        md.use_x, md.use_y = False, True
        md.use_cyclic = True
        md.use_normal = True
        md.use_normal_x = md.use_normal_z = False
        md.use_normal_y = True
        md.height = hgt
        md.width = width
        md.speed = speed
        md.narrowness = 1.5
        md.time_offset = -float(rnd.uniform(0, 200))
        md.vertex_group = "free"
    sub = ob.modifiers.new("smooth", "SUBSURF")
    sub.levels = sub.render_levels = 1
    # углы полотна не скругляются: развёртка держит углы на месте, и при
    # скруглённой геометрии угловые клетки герба тянулись до 1,39:1 (STRETCH);
    # с острыми углами — 1,18 (как у самой картинки знамени на плаще)
    sub.boundary_smooth = "PRESERVE_CORNERS"
    # петля на плечах: за спиной, с запасом на размах волны (чтобы не входил в тело)
    hinge = (0.0, (2 + 0.6) * PX + amp * 1.5, 24 * PX)
    items.attach(ob, ch.rig, "chest", hinge, (0, 0, 0))
    return ob


def cape_swing(ob, frame, deg, interp="BEZIER"):
    """Отклонить плащ назад на deg градусов (бег, прыжок, ветер)."""
    ob.rotation_mode = "XYZ"
    base = ob.get("_rest_rx")
    if base is None:
        base = ob["_rest_rx"] = float(ob.rotation_euler[0])
    ob.rotation_euler[0] = base - math.radians(deg)
    ob.keyframe_insert("rotation_euler", index=0, frame=frame)
    for fc in _fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
