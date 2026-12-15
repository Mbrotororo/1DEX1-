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
    "final": dict(res=(1920, 1080), samples=64, motion_blur=True, vol_tile="4", step=1,
                  vol_samples=96, shadow_pool="2048", shadow_scale=1.0),
}


def apply_quality(q, scene=None):
    s = scene or bpy.context.scene
    Q = QUALITY[q]
    s.render.resolution_x, s.render.resolution_y = Q["res"]
    s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = Q["samples"]
    s.render.use_motion_blur = Q["motion_blur"]
    s.eevee.volumetric_tile_size = Q["vol_tile"]
    s.eevee.volumetric_samples = Q["vol_samples"]
    s.eevee.shadow_pool_size = Q["shadow_pool"]
    s.eevee.shadow_resolution_scale = Q["shadow_scale"]
    s.frame_step = Q["step"]
    return Q
