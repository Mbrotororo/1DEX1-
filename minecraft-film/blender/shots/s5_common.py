"""Общее для сцены 5 «ОСАДА» (s5_010 … s5_200).

Южные ворота замка. Проход ворот — блоки x -2..2, y -40..-33, высота 7
(пол — верх Z, под аркой до Z+7). Створки — в арке (ряд y = -40), решётка —
ряд y = -38 (поднята: в стене над аркой). Перед воротами — мост (доски,
y -50..-41, верх Z), дальше дорога вниз по гребню на юг к лесу (у = -60 — на
6 м ниже, у = -90 — на 21 м). Лестница на стену: ступени x 12..26, y -33..-31,
верх ступени x — Z + (x - 11); наверху у x 26 — дорожка стены (верх Z+15).

Время — к полуночи: красная луна поднимается (в начале низко над лесом, в
полночь — в зените над башней яйца).
"""

import math
import os
import random

import bpy
from mathutils import Vector

from mcfilm import anim, blocks, character, cloth, items, look, paths, props3d, sets, sfx
from mcfilm import villains as V
from mcfilm import world

from shots import s4_common as S4

GATE_X = (-2, 2)                 # блоки прохода
GATE_FRONT = -40                 # ряд створок (арка)
PORTC_Y = -38                    # ряд решётки
GATE_C = (0.5, -40.0)            # середина проёма на лицевой грани
TNT_AT = (0.5, -41.6)            # куда Крипер ставит TNT (на мосту у створок)
DROP_CELL = (-3, -45, 0)         # TNT, который он нечаянно ставит на краю моста
DROP_AT = (-2.5, -44.5)          # центр этой клетки (x, y)
STAIR_Y = -32.0                  # середина лестницы на стену (y -33..-31)
CMD_AT = (0.5, -21.0)            # Командор во дворе
REAPER_AT = (-20.0, -51.5)       # край площадки на юго-западе (обрыв за спиной)
FOREST = S4.FOREST
MOON_AZ = S4.MOON_AZ


def stair_top(x):
    """Верх ступени лестницы на стену под точкой x (относительно Z)."""
    b = math.floor(x)
    return float(min(15, max(0, b - 11)))


def siege(F0, F1, *, moon_el=24.0, moon_az=None, alarm=1.0, fog=0.003, exposure=1.15,
          extra=None):
    """Ночь осады: замок, красная луна (moon_el — высота над горизонтом),
    фонари замка горят в полную силу (тревога). Возвращает dict(Z, world, moon).
    extra(w) — свои блоки в мир замка (до сборки меша)."""
    info = world.build(seed=7, frames=(F0, F1), extra=extra)
    Z = info["castle_z"]
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    az = MOON_AZ if moon_az is None else moon_az
    look.world("night", elev=moon_el, azim=az, fog_density=fog)
    sun = look.sun("blood", elev=moon_el, azim=az, power=0.6)
    rim = bpy.data.objects.get("Sun_Rim")
    if rim is not None:
        rim.data.energy = 0.25
        rim.data.color = (0.4, 0.55, 1.0)
    look.area("SkyFill", (0.0, -10.0, Z + 50.0), (0.0, -30.0, Z), size=90.0, power=2600.0,
              color=(0.35, 0.45, 0.9), shadow=False)
    d = look.sun_vector(moon_el, az)
    c = (0.5, -10.0, Z + 10)
    loc = (c[0] + d[0] * 600, c[1] + d[1] * 600, c[2] + d[2] * 600)
    m = props3d.moon("BloodMoon", loc, size=230.0, face=c)
    m.active_material.node_tree.nodes["Tint"].inputs["B"].default_value = props3d.MOON_RED
    cl = bpy.data.materials.get("MC_Clouds")
    if cl is not None:
        b = cl.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (0.32, 0.3, 0.34, 1)
        b.inputs["Emission Color"].default_value = (0.5, 0.18, 0.2, 1)
        b.inputs["Emission Strength"].default_value = 0.035
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            if ob.data.type in ("SUN", "AREA"):
                ob.data.volume_factor = 0.0
            elif ob.name.startswith("Castle_L"):
                ob.data.energy *= alarm
                ob.data.volume_factor = 0.0
    look.compositor(grade="night", bloom=0.6, vignette=0.42, threshold=0.8)
    sc.view_settings.exposure = exposure
    return dict(Z=Z, world=info["world"], moon=m, sun=sun, scene=sc)


def top_at(w, x, y, Z, z_max=40):
    """Верх самого высокого блока замка в столбце (x, y) или None."""
    bx, by = math.floor(x), math.floor(y)
    for z in range(Z + z_max, Z - 3, -1):
        if (bx, by, z) in w.blocks:
            return z + 1
    return None


def ground_z(x, y, w=None, Z=None):
    """Пол под точкой: блок замка (если есть w) или рельеф."""
    if w is not None and Z is not None:
        t = top_at(w, x, y, Z, z_max=3)
        if t is not None:
            return float(t)
    return float(world.ground(math.floor(x), math.floor(y)) + 1)


# --------------------------------------------------------------------- ворота
def gate_doors(Z, name="GateDoors"):
    """Закрытые створки ворот в арке (отдельный объект: взрыв его прячет)."""
    w = blocks.World()
    for x in range(GATE_X[0], GATE_X[1] + 1):
        for z in range(0, 7):
            nm = "dark_oak_log" if z in (1, 5) else "spruce_planks"
            if x == 0 and z in (2, 3):
                nm = "dark_oak_planks"
            w.set((x, GATE_FRONT, Z + z), nm, "x" if nm.endswith("log") else None)
    return w.build(name, frames=(1, 2))


def portcullis(Z, name="Portcullis"):
    """Решётка ворот (железные прутья x -2..2, 5 рядов) — опущена в нуле,
    поднята — смещение z +5 (уходит в стену над аркой)."""
    w = blocks.World()
    for x in range(GATE_X[0], GATE_X[1] + 1):
        for z in range(0, 5):
            w.set((x, PORTC_Y, Z + z), "iron_bars", "x")
    ob = w.build(name, frames=(1, 2))
    ob.location.y = 0.02            # не в одной плоскости с прутьями замка
    return ob


LEVER_AT = (-3.5, -32.0, 1.3)    # рычаг решётки: северная грань башни у выхода из прохода


def lever(Z, name="GateLever", *, down=False):
    """Рычаг решётки на стене (булыжная подставка + палка). Возвращает ручку
    (её вращают: lever_pull). down=True — ручка уже опущена."""
    base = blocks.prop(name + "_base", "cobblestone", a=(5, 0, 4), b=(11, 3, 12))
    base.location = (LEVER_AT[0], LEVER_AT[1] + 3 / 32, Z + LEVER_AT[2])
    piv = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = (LEVER_AT[0], LEVER_AT[1] + 0.2, Z + LEVER_AT[2])
    stick = blocks.prop(name + "_stick", "oak_planks", a=(7, 7, 0), b=(9, 9, 10))
    stick.parent = piv
    stick.location = (0.0, 0.0, 10 / 32)
    piv.rotation_euler = (-0.75 if not down else 0.75, 0.0, 0.0)
    return piv


def lever_pull(piv, frame, *, down=True, dur=6):
    """Рычаг щёлкает вниз (или вверх) за dur кадров, со звуком."""
    a0, a1 = (-0.75, 0.75) if down else (0.75, -0.75)
    piv.rotation_euler = (a0, 0.0, 0.0)
    piv.keyframe_insert("rotation_euler", index=0, frame=frame)
    piv.rotation_euler = (a1, 0.0, 0.0)
    piv.keyframe_insert("rotation_euler", index=0, frame=frame + dur)
    sfx.at(frame + dur, "random/click", obj=piv, vol=0.7, pitch=0.6)


def portcullis_move(ob, f0, f1, *, up, sound=True):
    """Решётка едет вверх (up=True) или падает (up=False) с f0 до f1."""
    z0, z1 = (0.0, 5.0) if up else (5.0, 0.0)
    ob.location.z = z0
    ob.keyframe_insert("location", index=2, frame=f0)
    ob.location.z = z1
    ob.keyframe_insert("location", index=2, frame=f1)
    from mcfilm import tex
    for fc in tex._fcurves(ob):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR" if up else "BEZIER"
                kp.easing = "EASE_IN"
    if sound:
        if up:
            for f in range(f0, f1, 6):
                sfx.at(f, "block/chain/step1" if (f // 6) % 2 else "block/chain/step2",
                       pos=(0.5, PORTC_Y, 0), vol=0.5, pitch=0.7)
        else:
            sfx.at(f1, "random/anvil_land", pos=(0.5, PORTC_Y, 0), vol=0.8, pitch=0.6)


TNT_CELLS = [(0, -41, 0), (0, -41, 1)]          # два TNT у створок (клетки, z над Z)


def tnt_block(name, cell, Z, *, size=1.0):
    """TNT-блок в клетке (x, y, dz) мира (полный блок, как в игре)."""
    ob = V.tnt(name, size=size)
    ob.location = (cell[0] + 0.5, cell[1] + 0.5, Z + cell[2] + 0.5 * size)
    return ob


def tnt_flash(ob, f0, f1, *, period=8, swell=True):
    """Подожжённый TNT мигает белым (как в игре) с f0 до f1; к концу
    чуть раздувается. Белая оболочка — отдельный куб поверх блока."""
    from mcfilm import tex
    m = bpy.data.materials.get("tnt_flash_white")
    if m is None:
        m = bpy.data.materials.new("tnt_flash_white")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (1, 1, 1, 1)
        e.inputs["Strength"].default_value = 1.6
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = 0.55
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
    me = bpy.data.meshes.new(ob.name + "_flash")
    s = 0.505
    vs = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    fl = bpy.data.objects.new(ob.name + "_flash", me)
    ob.users_collection[0].objects.link(fl)
    fl.parent = ob
    on = False
    for f in range(f0 - 1, f1 + 1):
        want = f >= f0 and ((f - f0) // (period // 2)) % 2 == 0
        if f == f0 - 1 or want != on:
            fl.hide_render = not want
            fl.keyframe_insert("hide_render", frame=f)
            on = want
    for fc in tex.fcurves(fl):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    if swell:
        s0 = tuple(ob.scale)
        ob.keyframe_insert("scale", frame=f1 - 10)
        ob.scale = tuple(v * 1.12 for v in s0)
        ob.keyframe_insert("scale", frame=f1)
    sfx.at(f0, "random/fuse", obj=ob, vol=0.9)
    return fl


def key_visible(ob, frame, visible):
    """С кадра frame объект виден (visible=True) или спрятан; до — наоборот."""
    for fr, hid in ((frame - 1, visible), (frame, not visible)):
        ob.hide_render = hid
        ob.keyframe_insert("hide_render", frame=fr)
        ob.hide_viewport = hid
        ob.keyframe_insert("hide_viewport", frame=fr)


# --------------------------------------------------------------------- герои
def knight(name, skin, *, weapon="iron_sword", shield=False, bow=False, frame=1,
           loc=None, turn=0.0):
    """Рыцарь Ордена → Anim (.ch, .weapon, .shield). bow=True — бело-голубой
    лук рыцарей (knight_bow) в левой руке вместо меча."""
    ch = sets.knight(name, skin, weapon=None)
    a = anim.Anim(ch)
    a.ch = ch
    a.weapon = a.shield = None
    if bow:
        a.weapon = items.build("knight_bow", obj_name=f"{name}_bow")
        items.hold(ch, a.weapon, "L", tilt=-10, twist=90)
    elif weapon:
        a.weapon = items.hold(ch, items.build(weapon, obj_name=f"{name}_w"), "R")
    if shield:
        a.shield = items.shield(f"{name}_shield")
        items.hold_shield(ch, a.shield)
    if loc is not None:
        a.place(frame, loc, turn=turn)
    return a


def commander(*, frame=1, loc=None, turn=0.0, trident=True, wind=0.8):
    """Командор: плащ с гербом, ледяной трезубец в правой руке."""
    cmd = sets.knight("Commander", sets.COMMANDER_SKIN, armor=None, weapon=None)
    cape = cloth.cape(cmd, wind=wind, seed=5)
    c = anim.Anim(cmd)
    c.ch, c.cape, c.weapon = cmd, cape, None
    if loc is not None:
        c.place(frame, loc, turn=turn)
    if trident:
        props = os.path.join(paths.FILM, "props")
        tri = items.build(os.path.join(props, "ice_trident.png"), px=0.068, grip=(5.0, 11.0),
                          obj_name="IceTrident")
        c.pose(frame, "hold")
        bpy.context.scene.frame_set(frame)
        c.weapon = items.hold(cmd, tri, "R", tilt=48)
    return c


def dex(*, axe_in_hand=False, frame=1, loc=None, turn=0.0, name="1DEX1"):
    """1DEX1: топор за спиной или в правой руке (.weapon)."""
    ch = character.build(name, "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_hand" if axe_in_hand else "Axe_back")
    a = anim.Anim(ch)
    a.ch = ch
    if axe_in_hand:
        a.weapon = items.hold(ch, axe, "R")
    else:
        items.on_back(ch, axe, "axe")
        a.weapon = None
        a.axe_back = axe
    if loc is not None:
        a.place(frame, loc, turn=turn)
    return a


def villain(key, *, frame=1, loc=(0, 0, 0), turn=0.0, **kw):
    return V.build(key, loc=loc, turn=turn, frame=frame, **kw)


def grey(*, frame=1, loc=(0, 0, 0), turn=0.0, helmet=True, cape=True, shield=False):
    """Сэр Грей в рядах Ордена: под шлемом — бледное лицо со шрамами и красным
    глазом (V.unmasked_skin), плащ с гербом Ордена, копьё в правой руке.
    → Anim (.ch, .helm, .cape, .shield)."""
    face = V.unmasked_skin("skins/12_ser_grey.png", "grey_unmasked")
    g = V.build("grey", name="Grey", loc=loc, skin=face, frame=frame, turn=turn)
    g.helm = V.helmet(g.ch, "skins/12_ser_grey.png") if helmet else None
    g.cape = cloth.cape(g.ch, wind=0.5, seed=12) if cape else None
    g.shield = None
    if shield:
        g.shield = items.shield("Grey_shield")
        items.hold_shield(g.ch, g.shield)
    return g


def hand_point(a, frame, side="L"):
    """Кончик кисти (мир) в кадре frame — по готовой анимации (после finish)."""
    from mathutils import Matrix
    sc = bpy.context.scene
    sc.frame_set(frame)
    b = a.rig.data.bones[f"hand.{side}"]
    pb = a.rig.pose.bones[f"hand.{side}"]
    m = a.rig.matrix_world @ pb.matrix @ Matrix.Translation((0, b.length, 0))
    return m.translation.copy()


def drop_item(ob, frame, land, *, rot=(0.0, 0.0, 0.0), fall=10, sound=None, vol=0.6,
              center=True, via=None, spin=(0.0, 0.0, 0.0), physics=True, seed=0):
    """Предмет выпадает (из руки / с кости): с кадра frame его заменяет копия в
    мире, которая летит к land (x, y, z) за fall кадров и дальше живёт по
    физике (mcfilm.physics): бьётся о камни, отскакивает, кувыркается и сама
    ложится плашмя — rot тогда не нужен. via — точка на середине пути (выбитый
    из рук предмет летит дугой), spin — сколько градусов он прокрутится за полёт.
    physics=False или fall ≤ 3 («уже лежит к началу шота») — по-старому: копия
    по ключам ложится на land с поворотом rot (градусы, мир)."""
    from mathutils import Euler
    sc = bpy.context.scene
    keep = sc.frame_current
    if physics and fall > 3:
        from mcfilm import physics as PH
        sc.frame_set(frame)
        mw0 = ob.matrix_world.copy()
        shape = PH._shape(ob)
        s0 = mw0.to_scale()
        com = shape[0]
        p0 = mw0 @ Vector((com.x / max(s0.x, 1e-6), com.y / max(s0.y, 1e-6),
                           com.z / max(s0.z, 1e-6)))
        if via is not None:
            v0 = PH.aim(p0, via, max(2, fall // 2))
        else:
            v0 = PH.aim(p0, land, fall)
        T = fall / 24.0
        sp = Vector([math.radians(a) / T for a in spin])
        if sp.length < 0.5:
            rnd = random.Random(seed or sum(map(ord, ob.name)))
            sp = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.4)))
            sp = sp.normalized() * rnd.uniform(3.0, 6.0)
        free, _rest = PH.release(ob, frame, vel=v0, spin=sp,
                                 sound=sound or "auto", vol=vol, seed=seed)
        sc.frame_set(keep)
        return free
    sc.frame_set(frame)
    mw = ob.matrix_world.copy()
    free = ob.copy()
    free.animation_data_clear()
    free.name = ob.name + "_free"
    for c in ob.users_collection:
        c.objects.link(free)
    free.parent = None
    free.matrix_world = mw
    free.rotation_mode = "XYZ"
    loc0, rot0 = mw.translation.copy(), mw.to_euler("XYZ")
    land = Vector(land)
    end = [math.radians(v) for v in rot]
    # ближайший к начальному эквивалент углов, чтобы не крутило лишний раз
    end = [e + round((r - e) / (2 * math.pi)) * 2 * math.pi for e, r in zip(end, rot0)]
    if center:
        bb = [Vector(c) for c in ob.bound_box]
        c_loc = sum(bb, Vector()) / 8.0
        sc_v = mw.to_scale()
        off = Euler(end, "XYZ").to_matrix() @ Vector((c_loc.x * sc_v.x, c_loc.y * sc_v.y,
                                                       c_loc.z * sc_v.z))
        land = land - off
    keys = [(frame, loc0, rot0)]
    if via is not None:
        mid = [(r + e) / 2 + math.radians(sp) / 2 for r, e, sp in zip(rot0, end, spin)]
        keys.append((frame + fall // 2, Vector(via), mid))
    keys += [(frame + fall, land, end),
             (frame + fall + 3, land + Vector((0, 0, 0.06)), end),
             (frame + fall + 6, land, end)]
    for f, lc, rt in keys:
        free.location = lc
        free.rotation_euler = rt
        free.keyframe_insert("location", frame=f)
        free.keyframe_insert("rotation_euler", frame=f)
    from mcfilm import tex
    for fc in tex.fcurves(free):
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - frame) < 0.5 and via is None:
                kp.interpolation = "BEZIER"
                kp.easing = "EASE_IN"
    key_visible(ob, frame, False)
    key_visible(free, frame, True)
    sc.frame_set(keep)
    if sound:
        sfx.at(frame + fall, sound, pos=tuple(land), vol=vol)
    return free


def pick_item(ob, frame, ground, *, rot=(0.0, 0.0, 0.0), lift=7, center=True):
    """Предмет поднимают с земли: до frame - lift лежит копия на ground (центр,
    поворот rot — градусы, мир), за lift кадров она едет в руку, в кадре frame
    её сменяет сам предмет (он уже в руке). Ставить после finish()."""
    from mathutils import Euler
    sc = bpy.context.scene
    keep = sc.frame_current
    sc.frame_set(frame)
    mw = ob.matrix_world.copy()
    free = ob.copy()
    free.animation_data_clear()
    free.name = ob.name + "_ground"
    for c in ob.users_collection:
        c.objects.link(free)
    free.parent = None
    free.rotation_mode = "XYZ"
    lie = [math.radians(v) for v in rot]
    hand_rot = mw.to_euler("XYZ")
    lie = [e + round((r - e) / (2 * math.pi)) * 2 * math.pi for e, r in zip(lie, hand_rot)]
    g = Vector(ground)
    if center:
        bb = [Vector(c) for c in ob.bound_box]
        c_loc = sum(bb, Vector()) / 8.0
        sc_v = mw.to_scale()
        g = g - Euler(lie, "XYZ").to_matrix() @ Vector((c_loc.x * sc_v.x, c_loc.y * sc_v.y,
                                                          c_loc.z * sc_v.z))
    free.scale = mw.to_scale()
    for f, lc, rt in ((frame - lift, g, lie), (frame, mw.translation.copy(), hand_rot)):
        free.location = lc
        free.rotation_euler = rt
        free.keyframe_insert("location", frame=f)
        free.keyframe_insert("rotation_euler", frame=f)
    key_visible(free, frame, False)
    key_visible(ob, frame, True)
    sc.frame_set(keep)
    return free


def cape_tear(a, cape, f_rip, f_drop, land, *, side="L", yaw=0.0, fall=9):
    """Плащ сорван: с f_rip он висит в кулаке (отвесно, колышется), в f_drop
    падает и ложится плашмя на land (x, y, z — верхний край). yaw — куда
    вытянется лежащий плащ (градусы, 0 — на +Y)."""
    free = cape.copy()
    free.animation_data_clear()
    free.name = cape.name + "_torn"
    for c in cape.users_collection:
        c.objects.link(free)
    free.parent = None
    free.rotation_mode = "XYZ"
    free.matrix_world = cape.matrix_world.copy()
    sc = bpy.context.scene
    sc.frame_set(f_rip)
    yaw0 = cape.matrix_world.to_euler("XYZ")[2]
    for f in range(f_rip, f_drop + 1):
        p = hand_point(a, f, side)
        free.location = p + Vector((0, 0, 0.04))
        sway = math.radians(6.0 * math.sin((f - f_rip) * 0.45))
        free.rotation_euler = (sway, 0.0, yaw0 + math.radians(20.0 * (f - f_rip) / max(1, f_drop - f_rip)))
        free.keyframe_insert("location", frame=f)
        free.keyframe_insert("rotation_euler", frame=f)
    lie = (math.radians(90.0), 0.0, math.radians(yaw))
    land = Vector(land)
    for f, lc, rt in ((f_drop + fall, land, lie), (f_drop + fall + 3, land + Vector((0, 0, 0.04)), lie),
                      (f_drop + fall + 5, land, lie)):
        free.location = lc
        free.rotation_euler = rt
        free.keyframe_insert("location", frame=f)
        free.keyframe_insert("rotation_euler", frame=f)
    # лёг — волна ткани гаснет
    for md in free.modifiers:
        if md.type == "WAVE":
            for f, on in ((f_drop + fall - 1, True), (f_drop + fall, False)):
                md.show_render = md.show_viewport = on
                md.keyframe_insert("show_render", frame=f)
                md.keyframe_insert("show_viewport", frame=f)
    key_visible(cape, f_rip, False)
    key_visible(free, f_rip, True)
    sfx.at(f_rip, "step/cloth" + random.choice("1234"), obj=a.rig, vol=0.9, pitch=0.8)
    sfx.at(f_rip + 1, "random/break", obj=a.rig, vol=0.25, pitch=1.6)
    sfx.at(f_drop + fall, "step/cloth1", pos=tuple(land), vol=0.6)
    return free


# --------------------------------------------------------------------- нежить
def _horde_fits(pts, placed, solid, gap=1.0):
    """Место зомби годится: на каждой точке пути пол ровный (±0,3 м), вокруг
    тела и вытянутых вперёд рук до 2 м над полом нет блоков и рельефа, до
    соседей (их точек) не меньше gap."""
    import math as _m
    for k, (x, y, z) in enumerate(pts):
        for ox in (-0.3, 0.3):
            for oy in (-0.3, 0.3):
                if abs(ground_z(x + ox, y + oy, *_HORDE_WZ) - z) > 0.01:
                    return False
        nx, ny = (pts[min(k + 1, len(pts) - 1)][0] - pts[max(k - 1, 0)][0],
                  pts[min(k + 1, len(pts) - 1)][1] - pts[max(k - 1, 0)][1])
        ln = _m.hypot(nx, ny) or 1.0
        fx, fy = nx / ln, ny / ln
        for ox in (-0.35, 0.0, 0.35):
            for oy in (-0.35, 0.0, 0.35):
                for dz in (0.1, 0.6, 1.1, 1.6, 1.95):
                    if solid.at(x + ox, y + oy, z + dz) is not None:
                        return False
        for fwd in (0.5, 0.8):                         # руки вперёд на высоте плеч
            for dz in (1.2, 1.5):
                if solid.at(x + fx * fwd, y + fy * fwd, z + dz) is not None:
                    return False
        for q in placed:
            if _m.hypot(q[0] - x, q[1] - y) < gap:
                return False
    return True


_HORDE_WZ = (None, None)


def horde(prefix, n, center, f0, path_fn, *, spread=(4.0, 3.0), speed=(0.6, 0.95), seed=0,
          glow=True, skeleton_every=0, w=None, Z=None, fit=False):
    """Толпа зомби: n штук вокруг center (x, y), каждый идёт по пути
    path_fn(start_xy, rnd) → [(x, y), ...] (z берётся по полу). Возвращает
    список Anim (у скелетов role="skeleton").
    fit=True — место перебирается (до 80 раз), пока под ногами не ровно, рядом
    нет стены/ступеньки до 2 м и до соседа меньше 1 м (иначе ноги, руки и
    голова в блоках и друг в друге)."""
    global _HORDE_WZ
    rnd = random.Random(seed)
    out = []
    solid = None
    placed = []
    if fit:
        from mcfilm.solid import Solid
        solid = Solid()
        _HORDE_WZ = (w, Z)
    for i in range(n):
        for _try in range(80 if fit else 1):
            sx = center[0] + rnd.uniform(-spread[0], spread[0])
            sy = center[1] + rnd.uniform(-spread[1], spread[1])
            pts2 = path_fn((sx, sy), rnd)
            pts = [(x, y, ground_z(x, y, w, Z)) for x, y in [(sx, sy)] + list(pts2)]
            if not fit or _horde_fits(pts, placed, solid):
                break
        if fit:
            placed.extend(pts)
        dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        turn = anim.Anim.heading(dx, dy)
        if skeleton_every and i % skeleton_every == skeleton_every - 1:
            a = V.skeleton(f"{prefix}{i:02d}", pts[0], turn, frame=f0)
            a.walk(f0 + rnd.randint(0, 10), pts, speed=rnd.uniform(*speed) * 1.1)
        else:
            a = V.zombie(f"{prefix}{i:02d}", pts[0], turn, frame=f0,
                         eyes_glow=4.0 if glow else 0.0)
            V.shamble(a, f0 + rnd.randint(0, 10), pts, speed=rnd.uniform(*speed))
        out.append(a)
    return out


def mob_die(a, frame, *, side=1, poof=True, camera=None):
    """Смерть моба как в игре: красная вспышка, валится на бок за 20 кадров,
    потом облачко дыма — и его нет."""
    from mcfilm import blood, particles
    blood.hurt(a, frame, dur=20, strength=0.5)
    a.tilt(frame, 0, 0)
    a.tilt(frame + 18, 0, 90 * side, interp="BEZIER")
    sfx.at(frame, "mob/zombie/death" if getattr(a, "role", "") == "zombie"
           else "mob/skeleton/death", obj=a.rig, vol=0.7)
    if poof:
        sc = bpy.context.scene
        sc.frame_set(frame + 18)
        p = a.rig.matrix_world @ a.rig.pose.bones["chest"].head
        particles.burst(f"{a.rig.name}_poof", tuple(p), frame + 20, kind="poof", count=10,
                        camera=camera or particles.auto_view())
        hide_from(a, frame + 21)


def _hidden_at(o, frame):
    """Скрыт ли объект в кадре frame (по его ключам hide_render)."""
    from mcfilm import tex
    for fc in tex.fcurves(o):
        if fc.data_path == "hide_render":
            return fc.evaluate(frame) > 0.5
    return bool(o.hide_render)


def hide_from(a, frame):
    """Персонаж и всё, что на нём, исчезает с кадра frame. Что уже было
    скрыто (топор, оставшийся в траве), не трогаем — и show_from его не покажет."""
    rig = a.rig
    obs = [rig] + [o for o in bpy.data.objects if o.parent is rig]
    for o in obs:
        if o is not rig and _hidden_at(o, frame):
            o["_kept_hidden"] = True
            continue
        o["_hid_by_hide_from"] = True
        for fr, hid in ((frame - 1, False), (frame, True)):
            o.hide_render = hid
            o.keyframe_insert("hide_render", frame=fr)
            o.hide_viewport = hid
            o.keyframe_insert("hide_viewport", frame=fr)


def show_from(a, frame, *, respect_hidden=True):
    """Персонаж появляется с кадра frame. respect_hidden — не показывать то, что
    спрятано своими ключами (топор за спиной, когда он в руке; меч, которого
    уже нет); спрятанное через hide_from показывается."""
    rig = a.rig
    obs = [rig] + [o for o in bpy.data.objects if o.parent is rig]
    for o in obs:
        if o is not rig and o.get("_kept_hidden"):
            continue
        if o is not rig and respect_hidden and _hidden_at(o, frame) \
                and not o.get("_hid_by_hide_from"):
            continue
        for fr, hid in ((frame - 1, True), (frame, False)):
            o.hide_render = hid
            o.keyframe_insert("hide_render", frame=fr)
            o.hide_viewport = hid
            o.keyframe_insert("hide_viewport", frame=fr)


# --------------------------------------------------------------------- камера
def camera(name, lens=35.0):
    return S4.camera(name, lens)


def bone_at(a, frame, bone="chest"):
    """Где кость персонажа в мире на кадре frame (после всех ключей)."""
    bpy.context.scene.frame_set(frame)
    return a.rig.matrix_world @ a.rig.pose.bones[bone].head


def follow(cam, a, f0, f1, offset, *, step=8, lens=30.0, aim=(0.0, 0.0, 0.15),
           shake=0.01, seed=0, bone="chest"):
    """Камера едет за персонажем: положение = кость + offset, смотрит на
    кость + aim; ключи через step кадров (плавно, Безье)."""
    keys = []
    frames = list(range(f0, f1, step)) + [f1]
    for f in frames:
        p = bone_at(a, f, bone)
        keys.append((f, tuple(p + Vector(offset)), tuple(p + Vector(aim)), lens))
    return look.camera_move(cam, keys, shake=shake, seed=seed)


def jolt(cam, frame, *, amp=0.25, dur=18, seed=0):
    """Удар взрывной волны по камере: резкий толчок и затухающая дрожь
    (delta_location — поверх обычного движения камеры)."""
    rnd = random.Random(seed)
    cam.delta_location = (0.0, 0.0, 0.0)
    cam.keyframe_insert("delta_location", frame=frame - 1)
    for k in range(0, dur, 2):
        a = amp * (1 - k / dur) ** 2
        cam.delta_location = (rnd.uniform(-a, a), rnd.uniform(-a, a), rnd.uniform(-a, a) * 0.6)
        cam.keyframe_insert("delta_location", frame=frame + k)
    cam.delta_location = (0.0, 0.0, 0.0)
    cam.keyframe_insert("delta_location", frame=frame + dur)


def side_hop(a, frame, q, *, height=0.45, n_air=8, extra=None):
    """Отскок вбок/назад, не поворачиваясь (уворот): присел → дуга → присел.
    Возвращает кадр, когда снова стоит."""
    x0, y0, z0 = a._loc
    x1, y1, z1 = q
    crouch = dict(anim.POSES["crouch"], **(extra or {}))
    a.pose(frame + 2, crouch, easing="EASE_OUT")
    a.place(frame + 2, (x0, y0, z0), interp="LINEAR")
    for k in range(1, n_air + 1):
        t = k / n_air
        a.place(frame + 2 + k, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                                z0 + (z1 - z0) * t + 4 * height * t * (1 - t)), interp="LINEAR")
    tuck = {"chest": (12, 0, 0), "leg_up.R": (-50, 0, 0), "leg_lo.R": (70, 0, 0),
            "leg_up.L": (-44, 0, 0), "leg_lo.L": (66, 0, 0), **(extra or {})}
    a.pose(frame + 4, tuck, easing="EASE_OUT")
    a._free.append((frame + 3, frame + 1 + n_air))
    f_land = frame + 2 + n_air
    a.pose(f_land, crouch)
    sfx.mark(a.rig, frame + 2, "jump", amp=0.5)
    sfx.mark(a.rig, f_land, "land", amp=0.45)
    a._loc = (x1, y1, z1)
    return f_land + 4


def ground_path(pts, w, Z, step=0.5, climb=False):
    """Ломаная по земле: точки через step м, z — пол под каждой.
    climb=True — на ступеньку вверх заскакивает, как в игре: подъём
    начинается за 1,1 м до края и кончается за 0,45 м (иначе передняя нога
    въезжает в край ступеньки), с края не сходит, пока задняя нога над ним."""
    if climb:
        step = min(step, 0.2)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.dist((x0, y0), (x1, y1)) / step))
        ln = math.dist((x0, y0), (x1, y1)) or 1.0
        dx, dy = (x1 - x0) / ln, (y1 - y0) / ln
        for k in range(n):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            z = ground_z(x, y, w, Z)
            if climb:
                for j in range(1, 12):                    # вперёд до 1,1 м
                    a = j * 0.1
                    drop = max(0.0, a - 0.45) / 0.65
                    z = max(z, ground_z(x + dx * a, y + dy * a, w, Z) - drop)
                for a in (0.1, 0.2, 0.3):                # задняя нога
                    z = max(z, ground_z(x - dx * a, y - dy * a, w, Z))
            out.append((x, y, z))
    x, y = pts[-1]
    out.append((x, y, ground_z(x, y, w, Z)))
    return out


def cuts(pairs):
    S4.cuts(pairs)


# --------------------------------------------------------------- лестница на стену
# Ступени x 12..26 (блок x = 12 + i, низ Z + i), y -33..-31, подъём на восток:
# западная половина блока — верх Z + b − 11,5, восточная — Z + b − 11.
def step_top(x):
    """Верх ступени (над Z) под точкой x."""
    b = math.floor(x)
    if b < 12:
        return 0.0
    if b > 26:
        return 15.0
    return float(b - 11.5 if x - b < 0.5 else b - 11)


def on_step(x, y, Z):
    """Точка ног на ступени: x лучше брать на b + 0,75 (полная ступень)."""
    return (x, y, Z + step_top(x))


def step_down(a, frame, n=1, *, height=0.28, n_air=8, override=None):
    """Спрыгнуть на n ступеней вниз (на запад) — как в игре: шаг-прыжок.
    Возвращает кадр, когда снова стоит."""
    x0, y0, z0 = a._loc
    a.place(frame, turn=-90.0)
    a._turn = -90.0
    return a.hop_down(frame, float(n), -float(n), height=height, n_air=n_air,
                      override=override)


def stair_z(x, Z):
    """Высота ступней при беге по лестнице: прямая по носикам ступеней."""
    return Z + min(15.0, max(0.0, x - 11.55))


def stair_run_down(a, frame, x0, x1, y, Z, *, speed=4.0, tail=(), first="R", lean=4.0,
                   start=None):
    """Бег ВНИЗ по лестнице на запад от x0 до x1 (по y); стопы — на каждую
    полуступень (climb). start — откуда (где стоит сейчас), tail — точки
    после лестницы (по двору). Возвращает кадр остановки."""
    pts = ([tuple(start)] if start else []) + \
        [(x0, y, stair_z(x0, Z)), (x1, y, stair_z(x1, Z))] + list(tail)
    f = a.walk(frame, pts, speed=speed, ease=0.2, turn_rate=720)
    k0 = math.floor((x0 - 12.25) / 0.5)
    k1 = max(0, math.ceil((x1 - 12.25) / 0.5))
    treads = [(12.25 + 0.5 * k, y, Z + 0.5 + 0.5 * k) for k in range(k0, k1 - 1, -1)]
    if not treads:
        return f
    fx = a.fcurve("location", 0)
    f_end = next((fr for fr in range(frame, f + 1) if fx.evaluate(fr) <= x1 + 0.05), f)
    a.climb(frame, f_end, treads, first=first, ahead=0.40, behind=0.10, lean=lean,
            start=tuple(start) if start else (x0, y, Z + step_top(x0)))
    return f


def zombie_push(z, f0, f1, *, seed=0, sound_every=3, lean=1.0):
    """Зомби на ступенях напирает: руки рывками вперёд, корпус качается."""
    rnd = random.Random(seed)
    f, k = f0 + rnd.randint(0, 6), 0
    while f < f1 - 6:
        reach = {"arm_up.R": (-96 - rnd.uniform(0, 14), 0, 4), "arm_up.L": (-96 - rnd.uniform(0, 14), 0, -4),
                 "arm_lo.R": (-4, 0, 0), "arm_lo.L": (-4, 0, 0),
                 "chest": (10 * lean, rnd.uniform(-8, 8), 0), "head": (-6, rnd.uniform(-10, 10), 0)}
        back = dict(V.ZOMBIE_ARMS, chest=(-2, 0, 0))
        z.pose(f, back, easing="EASE_IN_OUT")
        z.pose(f + 5, reach, easing="EASE_OUT")
        if k % sound_every == 0:
            sfx.at(f + 4, "mob/zombie/say" + rnd.choice("123"), obj=z.rig, vol=0.45,
                   pitch=rnd.uniform(0.9, 1.1))
        f += rnd.randint(11, 16)
        k += 1
    z.pose(f1, V.ZOMBIE_ARMS, easing="EASE_IN_OUT")


def draw_axe(d, frame, *, settle=14):
    """1DEX1 выхватывает топор из-за спины: правая рука за плечо (frame),
    хват — топор со спины исчезает, в руке появляется (frame + 6), рывок
    вперёд и вниз — «к бою» (frame + settle). Нужен d.axe_back и топор в
    руке d.axe_hand (items.hold, спрятан до хвата). Возвращает кадр готовности."""
    reach = {"arm_up.R": (-172, 0, -18), "arm_lo.R": (-70, 0, 0), "head": (-4, 10, 0),
             "chest": (-4, -10, 0)}
    pull = {"arm_up.R": (-150, 0, 10), "arm_lo.R": (-20, 0, 0), "chest": (-6, 8, 0)}
    ready = {"arm_up.R": (-34, 0, -6), "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0),
             "arm_up.L": (-26, 0, 18), "leg_up.R": (-14, 0, 0), "leg_up.L": (12, 0, 0)}
    d.pose(frame, "idle", extra=reach, easing="EASE_OUT")
    key_visible(d.axe_back, frame + 5, False)
    key_visible(d.axe_hand, frame + 5, True)
    sfx.at(frame + 5, "item/armor/equip_iron", obj=d.rig, vol=0.6, pitch=1.3)
    d.pose(frame + 8, "idle", extra=pull, easing="EASE_IN")
    d.pose(frame + settle, "idle", extra=ready, easing="EASE_OUT")
    sfx.at(frame + 10, "entity/player/attack/sweep", obj=d.rig, vol=0.6)
    return frame + settle


def sheathe_axe(d, frame, *, settle=12, base="hold", extra=None):
    """1DEX1 убирает топор за спину (обратное draw_axe): рука с топором — за
    плечо (frame + 5), топор из руки исчезает и появляется на спине, рука
    возвращается (frame + settle). Нужны d.axe_hand (в руке) и d.axe_back
    (на спине, спрятан до этого кадра). Возвращает кадр, когда руки свободны."""
    extra = dict(extra or {})
    reach = {"arm_up.R": (-168, 0, -16), "arm_lo.R": (-74, 0, 0), "head": (-4, 10, 0),
             "chest": (-4, -10, 0)}
    d.pose(frame, base, extra=extra)
    d.pose(frame + 5, base, extra={**extra, **reach}, easing="EASE_OUT")
    key_visible(d.axe_hand, frame + 5, False)
    key_visible(d.axe_back, frame + 5, True)
    sfx.at(frame + 5, "item/armor/equip_iron", obj=d.rig, vol=0.6, pitch=1.15)
    d.pose(frame + settle, base, extra=extra, easing="EASE_IN_OUT")
    return frame + settle


def portal(name, center, facing, f_open, *, f_close=None, radius=1.4, depth=1.5,
           spin=0.35, light=900.0, sound=True, seed=0, f_end=None, pitch=0.0):
    """Портал-воронка Херобрина: закрученная дыра в воздухе из текстуры портала
    Незера, центр уходит вглубь. center — центр (x, y, z); facing — куда смотрит
    раструб (градусы как turn персонажа: 0 — на −Y). Раскрывается за ~16 кадров
    с f_open и крутится (spin — оборотов в секунду); f_close — схлопывается за
    10 кадров. pitch — наклон раструба вниз (90 — портал в воздухе над головой,
    смотрит в землю). Фиолетовый свет, искры по краю. Возвращает объект."""
    from mcfilm import particles, tex
    rnd = random.Random(seed)
    nr, na = 10, 48
    verts, faces, uvs = [], [], []
    for i in range(nr + 1):
        t = i / nr
        r = radius * t
        d = depth * (1 - t) ** 1.6                    # центр — вглубь (за раструб, +Y)
        for j in range(na + 1):
            a = 2 * math.pi * j / na
            verts.append((r * math.cos(a), d, r * math.sin(a)))
    for i in range(nr):
        for j in range(na):
            a0 = i * (na + 1) + j
            q = (a0, a0 + 1, a0 + na + 2, a0 + na + 1)
            faces.append(q)
            for vi in q:
                ii, jj = divmod(vi, na + 1)
                # закрутка: по мере приближения к центру узор проворачивается
                uvs += [3.0 * jj / na + 1.4 * (1 - ii / nr), ii / nr]
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs)
    for p in me.polygons:
        p.use_smooth = True
    mat = blocks.block_material("nether_portal", alpha="BLEND", emission=5.0,
                                key="mc_portal_vortex")
    mat.use_backface_culling = False
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    yaw = math.radians(facing)
    # опора: наклон (pitch, вокруг X) и разворот (facing, вокруг Z); сама
    # воронка крутится внутри опоры вокруг своей оси (локальная Y)
    piv = bpy.data.objects.new(f"{name}_pivot", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = center
    piv.rotation_mode = "XYZ"
    piv.rotation_euler = (math.radians(pitch), 0.0, yaw)
    ob.parent = piv
    ob.location = (0.0, 0.0, 0.0)
    ob.rotation_mode = "XYZ"
    R = piv.rotation_euler.to_matrix()
    end = f_end or (f_close + 12 if f_close else f_open + 400)
    for f in (f_open, end):
        ob.rotation_euler = (0.0, -2 * math.pi * spin * (f - f_open) / 24.0, 0.0)
        ob.keyframe_insert("rotation_euler", frame=f)
    keys = [(f_open - 1, 0.001), (f_open, 0.02), (f_open + 12, 1.08), (f_open + 18, 1.0)]
    if f_close:
        keys += [(f_close, 1.0), (f_close + 4, 1.1), (f_close + 10, 0.001)]
    for f, s in keys:
        ob.scale = (s, s, s)
        ob.keyframe_insert("scale", frame=f)
    for fc in tex._fcurves(ob):
        if fc.data_path == "rotation_euler":
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    key_visible(ob, f_open - 1, True)
    if f_close:
        key_visible(ob, f_close + 11, False)
    # свет
    ld = bpy.data.lights.new(f"{name}_light", "POINT")
    ld.color = (0.62, 0.22, 1.0)
    ld.shadow_soft_size = radius * 0.6
    ld.use_soft_falloff = True
    # туман подсвечивает чуть-чуть: сильный свет у камеры проявляет в объёме
    # клетки сетки тумана (крупные фиолетовые квадраты на весь кадр, s9_060)
    ld.volume_factor = 0.1
    lo = bpy.data.objects.new(f"{name}_light", ld)
    bpy.context.scene.collection.objects.link(lo)
    fwd = R @ Vector((0.0, -1.0, 0.0))
    lo.location = Vector(center) + fwd * 0.4
    lk = [(f_open - 1, 0.0), (f_open + 10, light * 1.6), (f_open + 24, light)]
    if f_close:
        lk += [(f_close, light), (f_close + 4, light * 1.8), (f_close + 10, 0.0)]
    for f, e in lk:
        ld.energy = e
        ld.keyframe_insert("energy", frame=f)
    # вспышка при открытии и искры по краю
    particles.burst(f"{name}_open", tuple(center), f_open + 2, kind="portal", count=34,
                    speed=(1.5, 4.0), life=(14, 26), size=(0.12, 0.05), gravity=0.0,
                    seed=seed)
    f_last = (f_close or f_open + 160)
    k = 0
    for f in range(f_open + 6, f_last, 5):
        a = rnd.uniform(0, 2 * math.pi)
        p = Vector(center) + R @ Vector((math.cos(a) * radius, 0.0, math.sin(a) * radius))
        particles.burst(f"{name}_rim{k:03d}", tuple(p), f, kind="portal", count=3,
                        speed=(0.3, 1.0), life=(14, 24), size=(0.08, 0.03), gravity=0.4,
                        seed=seed + 1 + k)
        k += 1
    if sound:
        sfx.at(f_open, "portal/trigger", pos=tuple(center), vol=0.9, pitch=0.7)
        sfx.at(f_open + 8, "portal/portal", pos=tuple(center), vol=0.55, pitch=0.8)
        if f_close:
            sfx.at(f_close, "portal/travel", pos=tuple(center), vol=0.35, pitch=1.6,
                   dur=1.2)
    return ob


def break_item(ob, point, normal, name=None):
    """Разломить предмет (спрайт) по плоскости point/normal (в осях предмета):
    в ob остаётся часть «перед» плоскостью, отломанный кусок (по normal) —
    дочерний объект ровно на том же месте: до слома их не отличить. Пиксели
    не режутся — делятся целиком, как в игре. → кусок (его потом drop_item)."""
    import bmesh
    from mathutils import Matrix
    P, N = Vector(point), Vector(normal).normalized()
    ob.data = ob.data.copy()
    me_piece = ob.data.copy()

    def cut(me, keep_front):
        bm = bmesh.new()
        bm.from_mesh(me)
        kill = [f for f in bm.faces if ((f.calc_center_median() - P).dot(N) > 0) != keep_front]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(me)
        bm.free()

    cut(ob.data, False)
    cut(me_piece, True)
    piece = bpy.data.objects.new(name or ob.name + "_piece", me_piece)
    for c in ob.users_collection:
        c.objects.link(piece)
    piece.parent = ob
    piece.matrix_parent_inverse = Matrix.Identity(4)
    piece.matrix_basis = Matrix.Identity(4)
    piece["grip_free"] = 0
    return piece


def _chain_mat():
    m = blocks.block_material("iron_chain", alpha="CLIP")
    m.use_backface_culling = False
    return m


def chain_line(name, f0, f1, ends, *, width=0.1, tile=0.4, ref=None):
    """Цепь между двумя движущимися точками. ends(f) -> (a, b) — концы в мире
    на кадре f (кадр уже выставлен). Две скрещённые полосы с текстурой цепи
    вдоль локальной Y; положение, поворот и длина запекаются по кадрам
    f0..f1 (видна только на них). ref — длина, под которую раскладывается
    текстура (по умолчанию — длина на последнем кадре). → объект."""
    sc = bpy.context.scene
    keep = sc.frame_current
    pts = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        a, b = ends(f)
        pts[f] = (Vector(a), Vector(b))
    L = ref or max(0.05, (pts[f1][1] - pts[f1][0]).length)
    n = L / tile
    hw = width / 2
    verts = [(-hw, 0, 0), (hw, 0, 0), (hw, L, 0), (-hw, L, 0),
             (0, 0, -hw), (0, 0, hw), (0, L, hw), (0, L, -hw)]
    faces = [(0, 1, 2, 3), (4, 5, 6, 7)]
    u0, u1 = 0.0, 3.0 / 16.0
    uv = [u0, 0, u1, 0, u1, n, u0, n] * 2
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv)
    me.materials.append(_chain_mat())
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    for f, (a, b) in pts.items():
        d = b - a
        ln = max(1e-3, d.length)
        ob.location = a
        ob.rotation_quaternion = d.to_track_quat("Y", "Z")
        ob.scale = (1.0, ln / L, 1.0)
        for path in ("location", "rotation_quaternion", "scale"):
            ob.keyframe_insert(path, frame=f)
    key_visible(ob, f0, True)
    key_visible(ob, f1 + 1, False)
    sc.frame_set(keep)
    return ob


def chain_loop(name, a, z, *, rx=0.5, ry=0.17, width=0.1, tile=0.4, n=16, frame=1):
    """Кольцо цепи вокруг корпуса персонажа a (на высоте z над ступнями, в
    позе покоя): обхватывает грудь вместе с руками. Привязано к кости chest,
    появляется на кадре frame (схлопывается на корпус за 3 кадра)."""
    from mcfilm import villains as VV
    rig = a.rig
    verts, faces, uv = [], [], []
    ring = [(rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n))
            for k in range(n)]
    hw = width / 2
    v_acc = 0.0
    for k in range(n):
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % n]
        seg = math.dist((x0, y0), (x1, y1))
        nx, ny = (x0 + x1) / 2, (y0 + y1) / 2
        nl = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nl * hw, ny / nl * hw
        v0, v1 = v_acc / tile, (v_acc + seg) / tile
        v_acc += seg
        i = len(verts)
        # вертикальная полоса (лицом наружу) и горизонтальная — крест, как у блока цепи
        verts += [(x0, y0, z - hw), (x1, y1, z - hw), (x1, y1, z + hw), (x0, y0, z + hw),
                  (x0 - nx, y0 - ny, z), (x1 - nx, y1 - ny, z), (x1 + nx, y1 + ny, z),
                  (x0 + nx, y0 + ny, z)]
        faces += [(i, i + 1, i + 2, i + 3), (i + 4, i + 5, i + 6, i + 7)]
        for _ in range(2):
            uv += [0.0, v0, 0.0, v1, 3 / 16, v1, 3 / 16, v0]
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(verts, [], faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv)
    me.materials.append(_chain_mat())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    VV._on_bone(ob, rig, "chest")
    for f, s in ((frame - 1, 1.8), (frame, 1.8), (frame + 3, 0.95), (frame + 5, 1.0)):
        ob.scale = (s, s, 1.0)
        ob.keyframe_insert("scale", frame=f)
    key_visible(ob, frame, True)
    return ob


def prop_world(name, cells, loc, *, frames=(1, 2400)):
    """Маленький набор блоков отдельным объектом (телега, ящики): cells —
    [((x, y, z), блок, meta)], loc — где у него клетка (0, 0, 0)."""
    w = blocks.World()
    for c, b, meta in cells:
        w.set(c, b, meta)
    ob = w.build(name, frames=frames, sway=False, lights=False)
    ob.location = loc
    return ob


def smoke_columns(Z, pts, frames, *, seed=0):
    """Столбы дыма над пожарами (крыши, ворота)."""
    from mcfilm import particles
    out = []
    for i, (x, y, z) in enumerate(pts):
        out += particles.smoke(f"Smoke{i}", (x, y, z), frames, kind="dark_smoke", rate=3.0,
                               life=(60, 100), rise=2.2, drift=(0.8, 0.3), size=(1.0, 3.5),
                               seed=seed + i)
    return out


PX = character.PX
_ = Vector
