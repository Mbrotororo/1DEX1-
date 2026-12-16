"""s10_900 · Титры (28 с = 672 кадра). «Exciting Trailer».

Чёрный фон. Слева медленно поворачивается новое яйцо дракона: фиолетовые
искры, стук сердца в такт маршу. Справа снизу вверх идут титры шрифтом
Minecraft (minecraft_assets/15_font, mcfont). Последняя строка —
«Спасибо, что смотрели!» — останавливается посередине.

Если шрифта нет (старая папка minecraft_assets), текст — обычным шрифтом
Blender: render_pc.py докачивает шрифт перед рендером части 7.
"""

import math

import bpy
from mathutils import Vector

from mcfilm import look, mcfont, props3d, tex

F0, F1 = 1, 672
HOLD = 72                          # последняя строка стоит посередине
D = 6.0                            # от камеры до плоскости титров, м
LENS = 50.0
W = D * 36.0 / LENS                # видимая ширина на этом расстоянии, м
H = W * 9.0 / 16.0
PX = W / 1920.0                    # пиксель экрана 1080p, м
COL_X = 0.19 * W                   # середина колонки титров (правее центра)
BEATS = list(range(30, F1, 44))

GOLD = (1.0, 0.82, 0.32)
LILAC = (0.80, 0.60, 1.0)
WHITE = (0.93, 0.93, 0.93)
GREY = (0.62, 0.62, 0.66)

TRACKS = [
    "Rynos Theme · Dangerous · Strength of the Titans",
    "Heroic Age · Clenched Teeth · Mistake the Getaway",
    "Impending Boom · Gustav Sting · Black Vortex",
    "Evil March · Colossus · Five Armies",
    "Stoneworld Battle · The Descent",
    "Movement Proposition · Full On · Achilles",
    "Curse of the Scarab · Mighty and Meek",
    "Exciting Trailer · Power Restored",
]

# (строки, масштаб пикселя шрифта, цвет по умолчанию, отступ после — пикселей экрана)
BLOCKS = [
    (["ЯЙЦО ДРАКОНА"], 9, GOLD, 26),
    (["фильм 1DEX1"], 4, WHITE, 150),
    (["В РОЛЯХ"], 5, LILAC, 22),
    ([("1DEX1", GOLD), ("оруженосец", GREY), "",
      ("Командор", WHITE), ("глава Ордена", GREY), "",
      ("Хранительница", WHITE), ("слышит яйцо", GREY), "",
      ("Белый", WHITE), ("лучник, лучший друг", GREY), "",
      ("Шеф", WHITE), ("повар замка", GREY), "",
      ("Рыцари Ордена", WHITE), "",
      ("Дракон Края", LILAC)], 4, WHITE, 110),
    (["ЗЛОДЕИ"], 5, (1.0, 0.36, 0.32), 22),
    ([("Херобрин", (1.0, 0.45, 0.4)), "", "Агент", "Сэр Грей", "Двойник", "",
      ("Крипер · Жнец · Заражённый · Тень", GREY),
      ("Призрак · Багровый · Маска · Улыбка", GREY)], 4, WHITE, 140),
    (["МУЗЫКА"], 5, LILAC, 22),
    ([("Kevin MacLeod (incompetech.com)", WHITE), ""] + [(t, GREY) for t in TRACKS] +
     ["", ("Licensed under Creative Commons:", WHITE), ("By Attribution 4.0", WHITE),
      ("creativecommons.org/licenses/by/4.0/", GREY), "",
      ("Medieval Battle — RandomMind (CC0)", WHITE),
      ("opengameart.org/content/medieval-battle", GREY)], 3, WHITE, 140),
    ([("Сделано в Blender", WHITE), "",
      ("Неофициальный фан-фильм.", GREY),
      ("Minecraft — товарный знак Mojang Studios.", GREY),
      ("Не одобрено Mojang и Microsoft", GREY),
      ("и не связано с ними.", GREY)], 3, WHITE, 300),
    (["Спасибо, что смотрели!"], 6, GOLD, 0),
]


def _flat(rgba, name, x, z, y=D):
    """Картинка (пиксели экрана) → плоскость перед камерой, свечение без теней."""
    h, w = rgba.shape[:2]
    img = mcfont.to_image(name, rgba)
    me = bpy.data.meshes.new(name)
    hw, hh = w * PX / 2, h * PX / 2
    me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [],
                   [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, (u, v) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = (u, v)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y, z)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    else:
        mat.blend_method = "BLEND"
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    return ob, h * PX


def _fallback_text(name, x, z):
    """Без шрифта Minecraft: одна плоскость с обычным текстом Blender."""
    lines = []
    for ls, _, _, _ in BLOCKS:
        for t in ls:
            lines.append(t[0] if isinstance(t, tuple) else t)
        lines.append("")
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = "\n".join(lines)
    cu.align_x = "CENTER"
    cu.size = 0.075
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = (x, D, z)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    em = mat.node_tree.nodes.new("ShaderNodeEmission")
    mat.node_tree.links.new(em.outputs[0], mat.node_tree.nodes["Material Output"].inputs[0])
    cu.materials.append(mat)
    bpy.context.view_layer.update()
    return ob, ob.dimensions.y


def build():
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    wd = bpy.data.worlds.new("CreditsBlack")
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.003, 0.007, 1.0)
    sc.world = wd
    look.compositor(grade="neutral", bloom=0.5, vignette=0.35, threshold=0.9)

    cam = look.camera("Cam", lens=LENS, loc=(0.0, 0.0, 0.0), target=(0.0, D, 0.0))
    sc.camera = cam
    view = look.view_proxy([(F0, cam)])

    # --- яйцо слева: поворачивается, искры, стук сердца ---
    egg = props3d.dragon_egg("CreditsEgg", (-0.26 * W, D * 0.9, -0.5), scale=0.85)
    egg.rotation_euler = (0, 0, 0)
    egg.keyframe_insert("rotation_euler", index=2, frame=F0)
    egg.rotation_euler = (0, 0, math.radians(150))
    egg.keyframe_insert("rotation_euler", index=2, frame=F1)
    for fc in tex.fcurves(egg):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    props3d.egg_aura(egg, (F0, F1), camera=view, rate=3.0, seed=900, beats=BEATS)
    glow = look.point("CreditsEggGlow", tuple(Vector(egg.location) + Vector((0, -0.5, 0.5))),
                      color=(0.7, 0.3, 1.0), power=60.0, radius=0.3)
    props3d.egg_heartbeat(egg, glow, BEATS, base=2.2, peak=7.0)
    look.point("CreditsRim", tuple(Vector(egg.location) + Vector((0.6, 0.5, 1.3))),
               color=(1.0, 0.8, 0.55), power=40.0, radius=0.4)

    # --- титры: картинки шрифтом Minecraft, одна под другой ---
    font = mcfont.load()
    if font:
        parts = []
        for ls, scale, col, after in BLOCKS:
            parts.append(font.render(ls, scale=scale, color=col, gap=1))
            if after:
                parts.append(mcfont.np.zeros((after, 1, 4), dtype=mcfont.np.float32))
        roll = mcfont.stack(parts)
        last_h = parts[-1].shape[0]
        ob, h = _flat(roll, "CreditsRoll", COL_X, 0.0)
    else:
        print("S10_900: шрифта Minecraft нет — титры обычным шрифтом")
        ob, h = _fallback_text("CreditsRoll", COL_X, 0.0)
        last_h = 0.1 / PX
    # снизу за кадром → последняя строка посередине кадра → стоит
    z0 = -H / 2 - h / 2 - 0.05
    z1 = h / 2 - last_h * PX / 2
    ob.location.z = z0
    ob.keyframe_insert("location", index=2, frame=F0)
    ob.location.z = z1
    ob.keyframe_insert("location", index=2, frame=F1 - HOLD)
    for fc in tex.fcurves(ob):
        kp = fc.keyframe_points
        kp[0].interpolation = "LINEAR"
        kp[-1].interpolation = "LINEAR"
    print(f"S10_900 титры {h:.2f} м = {h / PX:.0f} пикс. 1080p, скорость "
          f"{(z1 - z0) / PX / ((F1 - HOLD - F0) / 24):.0f} пикс/с")
    return dict(frames=(F0, F1))
