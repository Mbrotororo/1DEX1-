"""Картинки и пиксельные материалы.

Главные правила против багов текстур (PRODUCTION.md, раздел 6):
* интерполяция всегда Closest: пиксели не размываются;
* прозрачность только «есть/нет» (порог 0.5), без полупрозрачных краёв;
* цветовые текстуры в sRGB;
* анимированные текстуры (вода, огонь, лава) — полоска кадров, кадр
  выбирается сдвигом UV с постоянной (CONSTANT) интерполяцией.
"""

import json
import os

import bpy
import numpy as np

from . import paths

TICK = 24.0 / 20.0  # кадров фильма на один тик игры


def image(path):
    """Загружает PNG один раз; путь абсолютный или от папки minecraft_assets."""
    full = path if os.path.isabs(path) else os.path.join(paths.ASSETS, path)
    img = bpy.data.images.load(full, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    img.alpha_mode = "STRAIGHT"
    return img


def pixels(img):
    """Пиксели как numpy (h, w, 4), строка 0 — НИЖНЯЯ (как в Blender)."""
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def new_image(name, arr):
    """Создаёт упакованную картинку из numpy (h, w, 4), строка 0 — нижняя."""
    h, w = arr.shape[:2]
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
    img.pack()
    return img


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def tinted(path, color, overlay=None, name=None):
    """Серая текстура, подкрашенная цветом биома (трава, листья, вода).

    overlay — для боковины травы: серый слой поверх земли красится и
    накладывается по своей прозрачности.
    """
    name = name or (os.path.basename(path)[:-4] + "_tint")
    if name in bpy.data.images:
        return bpy.data.images[name]
    base = pixels(image(path)).copy()
    c = hex_rgb(color)
    if overlay is None:
        base[..., :3] *= c
    else:
        ov = pixels(image(overlay))
        a = (ov[..., 3:4] > 0.5).astype(np.float32)
        base[..., :3] = base[..., :3] * (1 - a) + ov[..., :3] * c * a
    return new_image(name, base)


def mcmeta(path):
    """Читает .mcmeta анимированной текстуры: (кадры по порядку, тиков на кадр)."""
    full = (path if os.path.isabs(path) else os.path.join(paths.ASSETS, path)) + ".mcmeta"
    if not os.path.exists(full):
        return None
    with open(full, encoding="utf-8") as fh:
        meta = json.load(fh).get("animation")
    if meta is None:
        return None
    return meta


def _strip_frames(img):
    w, h = img.size
    return max(1, h // w)


def material(name, img, *, alpha="OPAQUE", emission=0.0, emission_color=None,
             roughness=0.92, specular=0.15, animate=None, double_sided=True,
             uv_scale=None, strip=True):
    """Пиксельный материал.

    alpha: OPAQUE | CLIP (листья, цветы, второй слой скина) | BLEND (вода, стекло)
    emission: сила свечения (лава, факел, глаза Херобрина)
    animate: (кадры, тиков на кадр, первый кадр фильма, последний) для полоски
    """
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    tex.extension = "REPEAT"
    out.location, bsdf.location, tex.location = (400, 0), (100, 0), (-300, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = specular

    n = _strip_frames(img) if strip else 1      # strip=False: высокая картинка — не анимация
    if n > 1 or uv_scale:
        uv = nt.nodes.new("ShaderNodeUVMap")
        mp = nt.nodes.new("ShaderNodeMapping")
        uv.location, mp.location = (-700, 0), (-500, 0)
        nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        sx, sy = uv_scale or (1.0, 1.0)
        mp.inputs["Scale"].default_value = (sx, sy / n, 1.0)
        mp.inputs["Location"].default_value = (0.0, 1.0 - 1.0 / n, 0.0)
        if n > 1 and animate:
            order, ticks, f0, f1 = animate
            order = order or list(range(n))
            sock = mp.inputs["Location"]
            f, i = float(f0), 0
            while f <= f1 + 1:
                k = order[i % len(order)]
                sock.default_value[1] = 1.0 - (k + 1.0) / n
                sock.keyframe_insert("default_value", index=1, frame=f)
                f += ticks * TICK
                i += 1
            for fc in _fcurves(nt):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

    if alpha in ("CLIP", "BLEND"):
        if alpha == "CLIP":
            gt = nt.nodes.new("ShaderNodeMath")
            gt.operation = "GREATER_THAN"
            gt.inputs[1].default_value = 0.5
            gt.location = (-50, -250)
            nt.links.new(tex.outputs["Alpha"], gt.inputs[0])
            nt.links.new(gt.outputs[0], bsdf.inputs["Alpha"])
            mat.surface_render_method = "DITHERED"
        else:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
            mat.use_transparent_shadow = True
    if emission > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        if emission_color is not None:
            bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
            for l in list(nt.links):
                if l.to_socket == bsdf.inputs["Emission Color"]:
                    nt.links.remove(l)
        bsdf.inputs["Emission Strength"].default_value = emission
    mat.use_backface_culling = not double_sided
    return mat


def flat(name, rgb, *, emission=0.0, alpha=1.0, roughness=0.9):
    """Однотонный материал (кровь-кубики, частицы, белки глаз)."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    col = (*rgb, 1.0) if len(rgb) == 3 else tuple(rgb)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    if emission:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.surface_render_method = "BLENDED"
    mat.diffuse_color = col
    return mat


def _fcurves(id_data):
    """Все F-кривые у ID (учитывает слоистые экшены Blender 4.4+)."""
    ad = id_data.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    res = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                res.extend(bag.fcurves)
    return res


fcurves = _fcurves
