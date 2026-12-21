"""Общее для сцены 4 «Кровавая луна» (s4_010 … s4_070).

Южная стена замка, ночь. Дорожка стены — блоки y = -35 и -34, верх Z+15;
зубцы на y = -36 (чётные x — высокие, до Z+17); фонари-блоки на дорожке у
внутреннего края (x = 12, 20, 28, 36; y = -34). Лестница со двора выходит на
стену у x = 26. Восточнее — угловая башня (её западная грань x = 40).

1DEX1 и Белый сидят на внутреннем крае дорожки (грань y = -33), лицом на
север, во двор, свесив ноги: 1DEX1 — x 30,5, Белый — x 32,1. Между ними
пирог, слева от 1DEX1 лежит деревянный меч оруженосца. Красная луна низко
на юге-юго-западе — над лесом, за их спинами. Колокол висит на кронштейне у
западной грани башни (x 40), над дорожкой.
"""

import math
import os

import bpy
from mathutils import Vector

from mcfilm import anim, character, items, look, paths, props3d, world
from mcfilm.character import PX

EDGE_Y = -33.0                     # внутренняя грань дорожки
SIT_Y = EDGE_Y - 0.18              # тазобедренный сустав (колени свисают за грань)
DEX_X, WHITE_X = 30.5, 32.1
WALK = 15.0                        # верх дорожки над Z
MOON_AZ, MOON_EL = 160.0, 14.0     # луна над лесом на юге-юго-западе
# ось колокола (z над Z); кронштейн от грани башни x 40. Не у y -34,5: там
# у башни колонна x 39..40, y -35..-34 во всю высоту — колокол был в ней
BELL = (39.25, -33.45, 17.7)
SWORD_AT = (30.0, -33.45)          # рукоять деревянного меча на дорожке слева от 1DEX1
SWORD_YAW = 135.0                  # лезвие — на запад, вдоль дорожки, мимо его пути
PIE_AT = (31.3, -33.55)            # пирог между ними
FOREST = (8.0, -118.0)             # где в лесу глаза (середина)

# сидит на краю: бёдра вперёд, голени свисают
SIT = dict(anim.POSES["sit"], **{"leg_lo.R": (88, 0, 0), "leg_lo.L": (84, 0, 0),
                                 "arm_up.R": (-8, 0, -10), "arm_lo.R": (-24, 0, 0),
                                 "arm_up.L": (-8, 0, 10), "arm_lo.L": (-24, 0, 0)})
HOLD_PIE = {"arm_up.R": (-50, 0, 10), "arm_lo.R": (-70, 0, 0)}
EAT = {"arm_up.R": (-44, 0, 22), "arm_lo.R": (-96, 0, 0), "head": (2, 0, 0)}


def sit_z(Z):
    """place z сидящего: низ бёдер (2 px под суставом) на верху дорожки."""
    return Z + WALK - 4 * PX


def night(F0, F1, *, moon=True, torches=0.35):
    """Мир с замком, ночь, красная луна над лесом. torches — доля силы
    фонарей замка (до тревоги горят тускло). Возвращает dict(Z, sun, moon)."""
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("night", elev=MOON_EL, azim=MOON_AZ, fog_density=0.0025)
    sun = look.sun("blood", elev=MOON_EL, azim=MOON_AZ, power=0.5)
    rim = bpy.data.objects.get("Sun_Rim")
    if rim is not None:
        rim.data.energy = 0.25
        rim.data.color = (0.4, 0.55, 1.0)
    look.area("SkyFill", (30.0, -10.0, Z + 40.0), (30.0, -30.0, Z), size=60.0, power=1600.0,
              color=(0.35, 0.45, 0.9), shadow=False)
    # тёплый отсвет двора на лицах сидящих (луна у них за спиной)
    look.area("YardGlow", (DEX_X + 0.8, EDGE_Y + 4.5, Z + WALK + 2.2),
              (DEX_X + 0.8, EDGE_Y - 0.2, Z + WALK + 0.8), size=4.0, power=90.0,
              color=(1.0, 0.68, 0.42), shadow=False)
    out = dict(Z=Z, sun=sun)
    if moon:
        d = look.sun_vector(MOON_EL, MOON_AZ)
        c = (DEX_X, EDGE_Y, Z + WALK)
        loc = (c[0] + d[0] * 600, c[1] + d[1] * 600, c[2] + d[2] * 600)
        m = props3d.moon("BloodMoon", loc, size=230.0, face=c)
        m.active_material.node_tree.nodes["Tint"].inputs["B"].default_value = props3d.MOON_RED
        out["moon"] = m
    # ночные облака — тёмные, чуть подсвечены луной (днём они светятся сами)
    cl = bpy.data.materials.get("MC_Clouds")
    if cl is not None:
        b = cl.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (0.32, 0.3, 0.34, 1)
        b.inputs["Emission Color"].default_value = (0.5, 0.18, 0.2, 1)
        b.inputs["Emission Strength"].default_value = 0.035
    seat = Vector((DEX_X + 0.8, EDGE_Y, Z + WALK))
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            if ob.data.type in ("SUN", "AREA"):
                ob.data.volume_factor = 0.0
            elif ob.name.startswith("Castle_L"):
                # фонари у места, где сидят герои, горят в полную силу — свет на лица
                near = (ob.location - seat).length < 9.0
                ob.data.energy *= 1.4 if near else torches
                ob.data.volume_factor = 0.0
    look.compositor(grade="night", bloom=0.6, vignette=0.42, threshold=0.8)
    sc.view_settings.exposure = 1.1
    return out


def castle_lights(f0, step=3, *, power=None, order_from=(30.0, -34.0)):
    """Тревога: фонари замка разгораются по очереди от точки order_from.
    Возвращает кадр, когда загорелся последний."""
    ls = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("Castle_L")]
    ls.sort(key=lambda o: (o.location.x - order_from[0]) ** 2 + (o.location.y - order_from[1]) ** 2)
    last = f0
    for i, o in enumerate(ls):
        e = o.data.energy
        full = power or e / 0.35
        f = f0 + (i // 2) * step
        o.data.energy = e
        o.data.keyframe_insert("energy", frame=f)
        o.data.energy = full * 1.4
        o.data.keyframe_insert("energy", frame=f + 3)
        o.data.energy = full
        o.data.keyframe_insert("energy", frame=f + 8)
        last = f + 8
    return last


def dex(Z, *, pie=True, name="1DEX1"):
    """1DEX1 с топором за спиной; pie — пирог в правой руке (объект)."""
    ch = character.build(name, "skins/10_1dex1.png")
    items.on_back(ch, items.build("diamond_axe", obj_name="Axe_back"), "axe")
    a = anim.Anim(ch)
    a.ch = ch
    a.pie = None
    if pie:
        props = os.path.join(paths.FILM, "props")
        a.pie = items.hold(ch, items.build(os.path.join(props, "pumpkin_pie_bitten2.png"),
                                           px=0.032, grip=(8, 14), obj_name="Pie_half"),
                           "R", tilt=0)
    return a


def white(Z, *, name="Beliy", bow_on_wall=True):
    """Белый; его лук лежит на дорожке справа от него."""
    ch = character.build(name, "skins/11_beliy.png")
    a = anim.Anim(ch)
    a.ch = ch
    if bow_on_wall:
        bow = items.build("beliy_bow", obj_name="Beliy_bow")
        # вдоль края дорожки (x 32,8..33,8, y -33,51..-33,01): поперёк он
        # перегораживал дорожку, 1DEX1 в s4_060 не мог пробежать к колоколу
        lie(bow, (WHITE_X + 1.2, -33.40, Z + WALK), yaw=-45)
        a.bow = bow
    return a


def lie(ob, loc, *, yaw=0.0):
    """Предмет-спрайт лежит плашмя на поверхности (верх — loc[2])."""
    ob.parent = None
    ob.rotation_mode = "XYZ"
    # спрайт предмета построен в плоскости XY (толщина — по Z): плашмя он
    # лежит без поворота вокруг X. Прежний поворот на 90° ставил меч и пирог
    # на стене торчком (меч 80 см стоймя — в нём шли ноги 1DEX1)
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    bpy.context.view_layer.update()
    # опустить так, чтобы низ касался поверхности
    zs = [(ob.matrix_world @ Vector(c)).z for c in ob.bound_box]
    ob.location = (loc[0], loc[1], ob.location.z + (loc[2] + 0.002 - min(zs)))
    return ob


def seat(a, frame, x, Z, *, extra=None, turn=180.0):
    """Посадить сидящим на край дорожки (лицом во двор)."""
    a.place(frame, (x, SIT_Y, sit_z(Z)), turn=turn)
    a.pose(frame, SIT, extra=extra)


def cuts(cams):
    sc = bpy.context.scene
    for fr, cam in cams:
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = cams[0][1]


def camera(name, lens=30):
    c = look.camera(name, lens=lens)
    c.data.clip_end = 2200
    return c


def forest_points(Z, n=36, seed=4, spread=(38.0, 22.0)):
    """Точки глаз в лесу к югу от стены: на земле + 1,5 м (рост мобов)."""
    import random
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        x = FOREST[0] + rnd.uniform(-spread[0], spread[0])
        y = FOREST[1] + rnd.uniform(-spread[1], spread[1])
        z = world.ground(math.floor(x), math.floor(y)) + 1 + rnd.uniform(1.4, 1.75)
        pts.append((x, y, z))
    return pts


def bell(Z):
    """Колокол на кронштейне у западной грани башни (x 40), над дорожкой."""
    return props3d.bell("Bell", (BELL[0], BELL[1], Z + BELL[2]), facing=180.0,
                        bracket=40.0 - BELL[0])


def iron_helmet(ch, name=None):
    """Отдельный железный шлем (слой брони 64×32, голова) на кости head —
    его можно надеть из руки: villains.put_on()."""
    from mcfilm import tex
    name = name or f"{ch.name}_ironhelm"
    path = os.path.join(paths.ARMOR, "humanoid", "iron.png")
    m = tex.material("armor_humanoid_iron", tex.image(path), alpha="CLIP", roughness=0.45,
                     specular=0.6)
    acc = character._Acc()
    P = character._parts(False)
    character._box(acc, m, P["head"][1], P["head"][2], (0, 0), (8, 8, 8), "head",
                   inflate=1.0, tw=64, th=32)
    me = bpy.data.meshes.new(name)
    me.from_pydata(acc.v, [], acc.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for p in acc.uv for c in p])
    for mm in acc.mats:
        me.materials.append(mm)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    want = ch.rig.matrix_world.copy()
    ob.parent = ch.rig
    ob.parent_type = "BONE"
    ob.parent_bone = "head"
    bpy.context.view_layer.update()
    ob.matrix_world = want
    return ob


def wall_torches(Z, f0, *, xs=range(38, 12, -4), y=-35.5, step=5):
    """Факелы на зубцах южной стены (чётные x, верх Z+17) загораются по
    очереди с востока (от колокола) на запад. Возвращает кадр последнего."""
    from mcfilm import blocks, sfx
    m = blocks.block_material("torch", alpha="CLIP", emission=3.0, key="mc_torch_lit")
    last = f0
    for i, x in enumerate(xs):
        mesh = blocks._Mesh()
        blocks._cross(mesh, (-0.5, -0.5, 0.0), m)
        ob = mesh.build(f"WallTorch_{x}")
        ob.location = (x + 0.5, y, Z + 17.0)
        ob.visible_shadow = False
        f = f0 + i * step
        for fr, hid in ((f - 1, True), (f, False)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
        lt = look.point(f"WallTorch_{x}_L", (x + 0.5, y, Z + 17.7), color=(1.0, 0.62, 0.3),
                        power=0.0, radius=0.15)
        for fr, e in ((f - 1, 0.0), (f + 2, 55.0), (f + 6, 38.0)):
            lt.data.energy = e
            lt.data.keyframe_insert("energy", frame=fr)
        sfx.at(f, "fire/ignite", pos=(x + 0.5, y, Z + 17.0), vol=0.35)
        last = f + 6
    return last
