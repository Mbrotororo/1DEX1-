"""Шоты фильма: качество рендера и общий запуск.

Шот — файл blender/shots/<имя>.py с функцией build() → dict:
    frames=(первый, последний)   — диапазон кадров шота
    look="golden" | ...          — (необязательно) пресет света
Остальное (мир, персонажи, анимация, камера) шот строит сам.

Рендер (из папки minecraft-film):
    blender -b --factory-startup -P blender/render_shot.py -- s1_010 preview
    blender -b --factory-startup -P blender/render_shot.py -- s1_010 final --blend

preview — быстро на процессоре (640×360, каждый второй кадр);
draft   — 1280×720;
final   — 1920×1080 с размытием движения, для видеокарты.
"""

import os

import bpy

QUALITY = {
    # тени — главная цена на процессоре: 1/4 разрешения теней ≈ в 2,7 раза быстрее,
    # на превью разницы почти не видно; число сэмплов влияет почти линейно
    # самый быстрый черновик монтажа: проверить ритм и движение
    "animatic": dict(res=(480, 270), samples=1, motion_blur=False, vol_tile="16", step=2,
                     vol_samples=12, shadow_pool="512", shadow_scale=0.25),
    "preview": dict(res=(640, 360), samples=2, motion_blur=False, vol_tile="16", step=2,
                    vol_samples=24, shadow_pool="1024", shadow_scale=0.25),
    "draft": dict(res=(1280, 720), samples=8, motion_blur=False, vol_tile="8", step=1,
                  vol_samples=48, shadow_pool="1024", shadow_scale=0.5),
    # видеокарта: 32 сэмпла + шумодав ≈ 64 без него, но вдвое быстрее.
    # Тени — пул 1024 МБ, как в «hd» (эту картинку 1DEX1 выбрал): при 2048 на
    # видеокарте с 8 ГБ атлас теней может не выделиться — тогда всё в тени,
    # кадр синий и тёмный
    "final": dict(res=(1920, 1080), samples=32, motion_blur=True, vol_tile="4", step=1,
                  vol_samples=96, shadow_pool="1024", shadow_scale=1.0, denoise=True),
    # 1080p на процессоре: мало сэмплов, а «песок» в тенях убирает шумодав
    "hd": dict(res=(1920, 1080), samples=6, motion_blur=False, vol_tile="8", step=1,
               vol_samples=48, shadow_pool="1024", shadow_scale=1.0, denoise=True),
    "hd720": dict(res=(1280, 720), samples=6, motion_blur=False, vol_tile="8", step=1,
                  vol_samples=48, shadow_pool="1024", shadow_scale=0.5, denoise=True),
}


def denoise(scene=None):
    """Шумодав OIDN в начале композитинга: убирает «песок» в тенях при малом
    числе сэмплов. Albedo и нормали из пассов — пиксельные текстуры остаются
    чёткими (без них шумодав замыливает мелкий рисунок блоков)."""
    s = scene or bpy.context.scene
    tree = s.compositing_node_group
    if tree is None:
        return None
    vl = s.view_layers[0]
    vl.use_pass_diffuse_color = True
    vl.use_pass_normal = True
    rl = next((n for n in tree.nodes if n.bl_idname == "CompositorNodeRLayers"), None)
    if rl is None:
        return None
    links = [l for l in tree.links if l.from_socket == rl.outputs["Image"]]
    dn = tree.nodes.new("CompositorNodeDenoise")
    for name, val in (("Prefilter", "Accurate"), ("HDR", True)):
        sock = dn.inputs.get(name)
        if sock is not None:
            try:
                sock.default_value = val
            except (TypeError, ValueError):
                pass
    tree.links.new(rl.outputs["Image"], dn.inputs["Image"])
    for alb in ("Diffuse Color", "DiffCol"):
        if alb in rl.outputs:
            tree.links.new(rl.outputs[alb], dn.inputs["Albedo"])
            break
    if "Normal" in rl.outputs:
        tree.links.new(rl.outputs["Normal"], dn.inputs["Normal"])
    for l in links:
        to = l.to_socket
        tree.links.remove(l)
        tree.links.new(dn.outputs["Image"], to)
    return dn


def retime(fps, f0, f1, scene=None, base=24):
    """Кадров в секунду больше, чем при анимации (24): Blender сам считает
    промежуточные положения по ключам (Time Stretching). Возвращает новые
    первый и последний кадр шота."""
    s = scene or bpy.context.scene
    if fps == base:
        return f0, f1
    from fractions import Fraction
    r = Fraction(fps, base)
    s.render.fps, s.render.fps_base = fps, 1.0
    s.render.frame_map_old, s.render.frame_map_new = r.denominator, r.numerator
    import math
    # склейки камер (маркеры) привязаны к номеру кадра, а не ко времени —
    # переносим: склейка на старом кадре T → первый новый кадр со временем ≥ T
    for m in s.timeline_markers:
        m.frame = math.ceil(m.frame * r)
    k0, k1 = math.ceil(f0 * r), math.floor(f1 * r)
    s.frame_start, s.frame_end = k0, k1
    return k0, k1


def apply_quality(q, scene=None):
    s = scene or bpy.context.scene
    Q = QUALITY[q]
    s.render.resolution_x, s.render.resolution_y = Q["res"]
    s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = Q["samples"]
    s.render.use_motion_blur = Q["motion_blur"]
    s.eevee.volumetric_tile_size = Q["vol_tile"]
    s.eevee.volumetric_samples = Q["vol_samples"]
    # не хватает памяти видеокарты на тени («Could not allocate shadow atlas»:
    # всё в тени) — pc/render_pc.py сам уменьшает через MCFILM_SHADOW_POOL
    s.eevee.shadow_pool_size = os.environ.get("MCFILM_SHADOW_POOL", Q["shadow_pool"])
    s.eevee.shadow_resolution_scale = Q["shadow_scale"]
    s.frame_step = Q["step"]
    if Q.get("denoise"):
        denoise(s)
    return Q
