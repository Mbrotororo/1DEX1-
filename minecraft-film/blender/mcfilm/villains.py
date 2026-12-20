"""Злодеи, их оружие и особые виды; нежить (зомби, скелеты); костёр душ.

    from mcfilm import villains as V
    hb = V.build("herobrine", loc=(x, y, z), turn=0)     # → anim.Anim, у него .ch, .weapon
    dbl = V.build("double", loc=..., turn=...)
    V.mirror_delay(hb, dbl, 12, f0, f1)                  # Двойник повторяет с опозданием
    V.ghost(V.build("ghost", ...).ch)                    # полупрозрачный Призрак
    z = V.zombie("Z1", loc, turn); s = V.skeleton("S1", loc, turn)
    V.campfire("Fire", (x, y, z), soul=True)

Ростер — по SCENARIO.md (таблица злодеев): скин, лицо, оружие и как его
держат. Оружие — спрайты weapons/*.png (tools/make_weapons.py).
"""

import math
import os
import random
import tempfile

import bpy
import numpy as np

from . import anim, blocks, character, items, paths, tex
from .character import PX

# ключ: (скин, лицо, оружие, рука, наклон, на спину)
ROSTER = {
    "herobrine": ("01_herobrine", "01_herobrine", "herobrine_greatsword", "R", 15, None),
    "agent":     ("02_agent", "02_agent", "crossbow_standby", "R", 10, None),
    "mask":      ("03_maska", None, "iron_sword", "R", 15, None),
    "shadow":    ("05_ten", "05_ten", "shadow_katana", None, None, "katana"),
    "ghost":     ("06_prizrak", "06_prizrak", None, None, None, None),
    "reaper":    ("07_zhnec", None, "reaper_scythe", "R", 62, None),
    "crimson":   ("08_bagroviy", None, "crimson_lance", "R", 40, None),
    "double":    ("09_dvoinik", "09_dvoinik", "double_staff", "R", 62, None),
    "grey":      ("12_ser_grey", "12_ser_grey", "grey_spear", "R", 80, None),
    "infected":  ("13_zarazhenniy", "13_zarazhenniy", None, None, None, None),
    "smile":     ("14_ulybka", None, None, None, None, None),
    "creeper":   ("16_kriper", None, None, None, None, None),
}

# цвет стоп-кадра каждого (в трейлерах 2016-го кадр перекрашивался в цвет героя)
COLOR = {
    "herobrine": (1.0, 1.0, 1.0), "agent": (0.55, 0.6, 0.7), "mask": (0.55, 1.0, 0.2),
    "shadow": (0.35, 0.35, 0.45), "ghost": (0.7, 0.8, 1.0), "reaper": (0.6, 0.35, 0.95),
    "crimson": (0.9, 0.12, 0.12), "double": (1.0, 0.3, 0.15), "grey": (0.95, 0.25, 0.1),
    "infected": (0.4, 0.75, 0.3), "smile": (0.95, 0.95, 0.95), "creeper": (0.3, 0.9, 0.3),
}

# катана за спиной: как топор (подбор BACK), чуть мельче
BACK_KATANA = (0.85, 90.0, 0.15, 0.21, 0.85)


def _smile_face():
    """Улыбка: глаза светятся (как в FACES), и ухмылка тоже — все белые
    пиксели нижней половины лица."""
    p = os.path.join(paths.FILM, "skins", "14_ulybka.png")
    arr = tex.pixels(tex.image(p))
    glow = []
    for y in range(4, 8):
        for x in range(8):
            c = character._face_px(arr, x, y)
            if c[3] > 0.5 and c[:3].sum() > 2.2:
                glow.append((x, y))
    f = dict(character.FACES["14_ulybka"])
    f["glow_px"] = glow
    return f


def build(key, name=None, *, loc=(0.0, 0.0, 0.0), turn=0.0, weapon=True, collection=None,
          frame=1, skin=None, aura=True, glow=None):
    """Злодей из ростера → anim.Anim (у него .ch, .weapon, .role; у Жнеца и
    Тени ещё .aura — тёмная аура, см. aura_fx)."""
    sk, face, wpn, side, tilt, back = ROSTER[key]
    name = name or key.capitalize()
    if key == "smile":
        face = _smile_face()
    if glow is not None:
        # глаза светятся (финал сбора): та же разметка лица + свечение
        base = face if isinstance(face, dict) else character.FACES.get(face or sk)
        if base is not None and base.get("eyes"):
            face = dict(base, glow=tuple(glow), move=False)
    ch = character.build(name, skin or f"skins/{sk}.png", face=face, collection=collection)
    w = None
    if weapon and wpn and side:
        w = items.build(wpn, obj_name=f"{name}_w", collection=collection)
        items.hold(ch, w, side, tilt=tilt)
    elif weapon and back == "katana":
        w = items.build("shadow_katana", obj_name=f"{name}_w", collection=collection)
        items.on_back(ch, w, spec=BACK_KATANA)
    a = anim.Anim(ch)
    a.ch, a.weapon, a.role = ch, w, key
    a.place(frame, loc, turn=turn)
    if aura and key in AURA:
        a.aura = aura_fx(ch, key, frames=(frame - 40, frame + AURA_SPAN),
                         collection=collection)
    return a


# ------------------------------------------------------------------ аура
# Жнец — тёмно-фиолетовая (светится и подсвечивает землю), Тень — чёрный дым.
# Аура = вложенные полупрозрачные оболочки вокруг каждой части тела (на её
# кости — движется вместе с рукой, ногой, головой) с дымным шумом, который
# течёт вверх; по краю силуэта — отблеск; вверх от тела летят частицы.
# emit: (вид, частиц/с, жизнь кадров, размер м (начало, конец),
#        область в осях персонажа ((x), (y), (z)), подъём м/с, назад м/с, яркость)
# (персонаж смотрит в -Y: спина — +Y)
_BACK = ((-0.42, 0.42), (-0.02, 0.32), (1.05, 1.95))     # плечи, спина, голова
_BODY = ((-0.46, 0.46), (-0.2, 0.2), (0.15, 1.95))       # всё тело
AURA = {
    "reaper": dict(core=(0.10, 0.01, 0.30), rim=(0.55, 0.16, 1.0), core_emit=0.8,
                   rim_emit=3.0, light=(0.55, 0.2, 1.0), power=40.0, emit=(
                       ("aura_purple", 6.0, (30, 50), (0.30, 0.85), _BACK, 0.75, 0.25,
                        (0.7, 1.0)),
                       ("portal", 9.0, (14, 26), (0.10, 0.04), _BODY, 0.9, 0.05,
                        (0.8, 1.0)))),
    # только чёрная: фиолетовый отблеск по краю оболочек вблизи камеры рисовал
    # длинные полосы через кадр (s3_130); клочья дыма — мельче (вблизи камеры
    # метровые спрайты закрывали полкадра)
    "shadow": dict(core=(0.0, 0.0, 0.0), rim=(0.015, 0.012, 0.02), core_emit=0.0,
                   rim_emit=0.0, light=None, power=0.0, emit=(
                       ("aura_black", 7.0, (28, 48), (0.22, 0.6), _BACK, 0.7, 0.3,
                        (0.8, 1.0)),
                       ("aura_black", 10.0, (12, 22), (0.1, 0.04), _BODY, 0.45, 0.05,
                        (0.8, 1.0)))),
}
AURA_LAYERS = (1.6, 2.8, 4.2)   # px: насколько каждая оболочка шире тела
AURA_SPAN = 600                 # кадров частиц после появления


def _aura_material(key):
    name = f"aura_{key}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    from .particles import _frame_driver
    c = AURA[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N, L = nt.nodes.new, nt.links.new

    def math(op, a, b, clamp=False):
        n = N("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    def remap(v, a0, a1, b0, b1, smooth=False):
        n = N("ShaderNodeMapRange")
        n.clamp = True
        if smooth:
            n.interpolation_type = "SMOOTHSTEP"
        L(v, n.inputs["Value"])
        for sock, val in (("From Min", a0), ("From Max", a1), ("To Min", b0), ("To Max", b1)):
            if isinstance(val, (int, float)):
                n.inputs[sock].default_value = val
            else:
                L(val, n.inputs[sock])
        return n.outputs["Result"]

    t = N("ShaderNodeValue")
    _frame_driver(t.outputs[0])
    sec = math("MULTIPLY", t.outputs[0], 1.0 / 24.0)
    geo = N("ShaderNodeNewGeometry")
    rise = N("ShaderNodeCombineXYZ")
    L(math("MULTIPLY", sec, 0.9), rise.inputs["Z"])
    p = N("ShaderNodeVectorMath")
    p.operation = "SUBTRACT"
    L(geo.outputs["Position"], p.inputs[0])
    L(rise.outputs[0], p.inputs[1])
    nz = N("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    L(p.outputs[0], nz.inputs["Vector"])
    L(math("MULTIPLY", sec, 0.55), nz.inputs["W"])
    nz.inputs["Scale"].default_value = 4.5
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.55
    k = N("ShaderNodeAttribute")
    k.attribute_name = "aura_k"                      # 0 — ближняя оболочка, 2 — дальняя
    thr = remap(k.outputs["Fac"], 0.0, 2.0, 0.43, 0.56)
    mask = remap(nz.outputs["Fac"], thr, math("ADD", thr, 0.17), 0.0, 1.0, smooth=True)
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    face = lw.outputs["Facing"]
    edge = remap(face, 0.0, 1.0, 0.04, 1.0)
    layer = remap(k.outputs["Fac"], 0.0, 2.0, 0.7, 0.35)
    alpha = math("MULTIPLY", math("MULTIPLY", mask, edge), layer, clamp=True)
    col = N("ShaderNodeMix")
    col.data_type = "RGBA"
    L(math("POWER", face, 1.6), col.inputs["Factor"])
    col.inputs["A"].default_value = (*c["core"], 1.0)
    col.inputs["B"].default_value = (*c["rim"], 1.0)
    em = N("ShaderNodeEmission")
    L(col.outputs["Result"], em.inputs["Color"])
    L(remap(face, 0.0, 1.0, c["core_emit"], c["rim_emit"]), em.inputs["Strength"])
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    L(alpha, mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    if hasattr(m, "use_transparent_shadow"):
        m.use_transparent_shadow = True
    m.use_backface_culling = False
    return m


def _aura_segments(ch):
    """Части тела по костям: (кость, lo px, hi px) — как у меша персонажа,
    сгибающиеся части (грудь/живот, плечо/предплечье, бедро/голень) — пополам."""
    out = []
    for key, (bone, lo, hi, *_r) in character._parts(ch.slim).items():
        sp = character.SPLIT.get(key)
        if sp:
            row, b_up, b_lo = sp
            zc = hi[2] - row
            out.append((b_up, (lo[0], lo[1], zc), hi))
            out.append((b_lo, lo, (hi[0], hi[1], zc)))
        else:
            out.append((bone, lo, hi))
    return out


def _on_bone(ob, rig, bone_name):
    """Родитель — кость; меш задан в осях персонажа (в позе покоя на месте)."""
    from mathutils import Matrix
    b = rig.data.bones[bone_name]
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone_name
    ob.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    ob.matrix_basis = Matrix.Identity(4)


def aura_fx(ch, key, *, frames=(1, 600), collection=None, seed=None):
    """Аура персонажа: оболочки на костях + частицы вверх + (у Жнеца) свет."""
    c = AURA[key]
    coll = collection or bpy.context.scene.collection
    mat = _aura_material(key)
    shells = []
    for bone, lo, hi in _aura_segments(ch):
        v, f, kk = [], [], []
        for k, d in enumerate(AURA_LAYERS):
            x0, y0, z0 = (lo[i] - d for i in range(3))
            x1, y1, z1 = (hi[i] + d for i in range(3))
            b = len(v)
            v += [(x * PX, y * PX, z * PX) for x, y, z in (
                (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
            f += [(b + i0, b + i1, b + i2, b + i3) for i0, i1, i2, i3 in (
                (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6),
                (3, 0, 4, 7))]
            kk += [float(k)] * 8
        me = bpy.data.meshes.new(f"{ch.name}_aura_{bone}")
        me.from_pydata(v, [], f)
        at = me.attributes.new("aura_k", "FLOAT", "POINT")
        at.data.foreach_set("value", kk)
        me.materials.append(mat)
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        _on_bone(ob, ch.rig, bone)
        ob.visible_shadow = False
        ob["aura"] = 1
        shells.append(ob)

    # частицы (пиксельные спрайты, как в игре; смотрят в камеру — auto_view):
    # клубы дыма от плеч и спины вверх и назад + мелкие хлопья по всему телу —
    # края силуэта будто рассыпаются (как у чёрных злодеев в примере 1DEX1)
    from . import particles
    rnd = random.Random(seed if seed is not None else sum(map(ord, ch.name)))
    view = particles.auto_view()
    pcoll = bpy.data.collections.new(f"FX_{ch.name}_aura")
    coll.children.link(pcoll)
    sparks = []
    f0, f1 = frames
    for j, (kind, rate, life, size, box, rise, back, tint) in enumerate(c["emit"]):
        f = float(f0)
        i = 0
        while f < f1:
            lf = rnd.uniform(*life)
            t = rnd.uniform(*tint)
            ob = particles._spawn(pcoll, f"{ch.name}_aura{j}_{i:03d}", kind, view, f, lf,
                                  tint=[t] * 3)
            ob.parent = ch.rig
            (x0, x1), (y0, y1), (z0, z1) = box
            x, y, z = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1)
            sec = lf / 24.0
            p1 = (x * 1.3 + rnd.uniform(-0.12, 0.12) * sec, y + back * sec,
                  z + rise * rnd.uniform(0.7, 1.3) * sec)
            s0, s1 = (v * rnd.uniform(0.8, 1.2) for v in size)
            for fr, pos, sc in ((f, (x, y, z), s0), (f + lf, p1, s1)):
                ob.location, ob.scale = pos, (sc, sc, sc)
                ob.keyframe_insert("location", frame=fr)
                ob.keyframe_insert("scale", frame=fr)
            for fc in tex.fcurves(ob):
                for kp in fc.keyframe_points:
                    kp.interpolation = ("CONSTANT" if fc.data_path == "hide_render"
                                        else "LINEAR")
            sparks.append(ob)
            f += 24.0 / rate * rnd.uniform(0.5, 1.5)
            i += 1

    light = None
    if c["light"]:
        ld = bpy.data.lights.new(f"{ch.name}_aura_light", "POINT")
        ld.color = c["light"]
        ld.energy = c["power"]
        ld.shadow_soft_size = 0.4
        light = bpy.data.objects.new(ld.name, ld)
        coll.objects.link(light)
        _on_bone(light, ch.rig, "chest")
        from mathutils import Matrix
        light.matrix_basis = Matrix.Translation((0, -0.25, 20 * PX))
        flicker(light, max(1, f0), f1, amp=0.22, seed=len(ch.name), step=4)
    return dict(shells=shells, sparks=sparks, light=light)


def alive(a, f0, f1, *, seed=0, amount=1.0, moves=None, carries=None, hold=(50, 130)):
    """Оружие «живое» (как топор 1DEX1): злодей не держит его в одной позе —
    осматривает, крутит, опускает остриём к земле, поднимает перед собой.
    Ставить ДО a.finish(); только в окна, где у руки нет своих ключей."""
    from . import fidget
    if a.weapon is None or a.weapon.parent_bone not in ("hand.R", "hand.L"):
        return []
    side = a.weapon.parent_bone[-1]
    return fidget.weapon_idle(a, a.weapon, f0, f1, side=side, seed=seed, amount=amount,
                              moves=moves, carries=carries, hold=hold)


# ------------------------------------------------------------------ особые виды
def ghost(ch, alpha=0.45, tint=(0.75, 0.85, 1.0), glow=0.35):
    """Призрак: всё тело полупрозрачное, с холодным свечением. Свои копии
    материалов — у других персонажей тот же скин не меняется."""
    obs = [ch.mesh] + [o for o in bpy.data.objects if o.parent == ch.rig and o.type == "MESH"]
    for ob in obs:
        for i, m in enumerate(ob.data.materials):
            if m is None or m.name.endswith("_ghost"):
                continue
            g = m.copy()
            g.name = m.name + "_ghost"
            nt = g.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            src = out.inputs["Surface"].links[0].from_socket
            bsdf = src.node if src.node.type == "BSDF_PRINCIPLED" else None
            if bsdf is not None:
                bsdf.inputs["Emission Color"].default_value = (*tint, 1.0)
                bsdf.inputs["Emission Strength"].default_value = glow
                base = bsdf.inputs["Base Color"]
                if base.is_linked:
                    # светится сам скин, а не ровная заливка: от неё Призрак
                    # был сплошным белым пятном без лица и глаз
                    mad = nt.nodes.new("ShaderNodeVectorMath")
                    mad.operation = "MULTIPLY_ADD"
                    nt.links.new(base.links[0].from_socket, mad.inputs[0])
                    mad.inputs[1].default_value = tuple(1.5 * c for c in tint)
                    mad.inputs[2].default_value = tuple(0.16 * c for c in tint)
                    nt.links.new(mad.outputs[0], bsdf.inputs["Emission Color"])
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = alpha
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(src, mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
            if hasattr(g, "surface_render_method"):
                g.surface_render_method = "DITHERED"
            if hasattr(g, "use_transparent_shadow"):
                g.use_transparent_shadow = True
            ob.data.materials[i] = g
    ch.rig["ghost"] = 1
    return ch


def spectral(obs, alpha=0.55, tint=(0.45, 0.7, 1.0), glow=1.2, suffix="_vision",
             skip=("eye", "glow")):
    """Видение в огне: объекты (персонаж, яйцо, дракон) — синие полупрозрачные
    силуэты. Свои копии материалов. Возвращает гнёзда непрозрачности (Fac):
    fade(socks, ...) их гасит."""
    socks = []
    for ob in obs:
        if ob.type != "MESH":
            continue
        for i, m in enumerate(ob.data.materials):
            if m is None:
                continue
            if m.name.endswith(suffix) or any(k in m.name for k in skip):
                continue
            g = m.copy()
            g.name = m.name + suffix
            nt = g.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            src = out.inputs["Surface"].links[0].from_socket
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*tint, 1.0)
            em.inputs["Strength"].default_value = glow
            add = nt.nodes.new("ShaderNodeMixShader")
            add.inputs[0].default_value = 0.65            # больше свечения, меньше текстуры
            nt.links.new(src, add.inputs[1])
            nt.links.new(em.outputs[0], add.inputs[2])
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = alpha
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(add.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
            if hasattr(g, "surface_render_method"):
                g.surface_render_method = "DITHERED"
            ob.data.materials[i] = g
            socks.append(mix.inputs[0])
        ob.visible_shadow = False
    return socks


def fade(socks, f0, f1, a0, a1):
    """Непрозрачность видения: a0 в кадре f0 → a1 в кадре f1."""
    for s in socks:
        s.default_value = a0
        s.keyframe_insert("default_value", frame=f0)
        s.default_value = a1
        s.keyframe_insert("default_value", frame=f1)


def hover(a, f0, f1, *, height=0.12, amp=0.06, period=60, seed=0):
    """Призрак не стоит, а колышется над землёй (ключи cog по Z)."""
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.28)
    for f in range(f0, f1 + 1, max(4, period // 6)):
        z = height + amp * math.sin(ph + 2 * math.pi * (f - f0) / period)
        a.bone_loc("cog", f, (0, z, 0))


def mirror_delay(src, dst, delay, f0, f1, *, bones=None):
    """Двойник: позы кости в кость, как у src, но с опозданием delay кадров
    (место и поворот у него свои)."""
    sa = src.rig.animation_data.action if src.rig.animation_data else None
    if sa is None:
        return
    for fc in tex.fcurves(src.rig):
        dp = fc.data_path
        if not dp.startswith("pose.bones"):
            continue
        bn = dp.split('"')[1]
        if bones and bn not in bones:
            continue
        if bn.startswith(("eye.", "lid.", "brow.", "mouth")):
            continue
        prop = dp.rsplit(".", 1)[1]
        for f in range(f0, f1 + 1, 2):
            v = fc.evaluate(f - delay)
            dst.key(dp, fc.array_index, f, v, group=bn)
        _ = prop


def eyes_glow(ch, frame, strength=9.0, *, start=0.0, dur=6):
    """Глаза загораются (сила свечения материала *_glow): start → strength."""
    m = bpy.data.materials.get(f"{ch.name}_glow")
    if m is None:
        return
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return
    s = b.inputs["Emission Strength"]
    s.default_value = start
    s.keyframe_insert("default_value", frame=frame)
    s.default_value = strength
    s.keyframe_insert("default_value", frame=frame + dur)


def helmet(ch, skin_path, name=None):
    """Отдельный шлем (голова скина с обоими слоями) на кости head — его можно
    снять: см. take_off(). Под ним — лицо из лицевого скина персонажа."""
    name = name or f"{ch.name}_helmet"
    if not os.path.isabs(skin_path):
        skin_path = os.path.join(paths.FILM, skin_path)
    m = tex.material(f"{name}_mat", tex.image(skin_path), alpha="CLIP", roughness=0.4,
                     specular=0.6)
    acc = character._Acc()
    character._box(acc, m, (-4, -4, 24), (4, 4, 32), (0, 0), (8, 8, 8), "head", inflate=0.35)
    character._box(acc, m, (-4, -4, 24), (4, 4, 32), (32, 0), (8, 8, 8), "head", inflate=0.75)
    me = bpy.data.meshes.new(name)
    me.from_pydata(acc.v, [], acc.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for p in acc.uv for c in p])
    for mm in acc.mats:
        me.materials.append(mm)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    # меш собран в осях персонажа (как сам скин): родитель — кость head, на месте
    bpy.context.view_layer.update()
    want = ch.rig.matrix_world.copy()
    ob.parent = ch.rig
    ob.parent_type = "BONE"
    ob.parent_bone = "head"
    bpy.context.view_layer.update()
    ob.matrix_world = want
    ob["grip_free"] = 0
    return ob


def put_on(ch, helm, frame, side="L"):
    """Надеть шлем: до кадра frame он в руке (hand.L/R), с frame — на голове.
    В кадре frame рука должна быть у головы (поза «надевает»). Ставить ПОСЛЕ
    всех ключей рига (a.finish())."""
    return take_off(ch, helm, frame, side, _on=True)


def take_off(ch, helm, frame, side="L", _on=False):
    """Снять шлем: в кадре frame шлем переходит с головы в руку (hand.L/R) —
    ровно там, где был, дальше едет с рукой. Ставить ПОСЛЕ всех ключей рига
    (a.finish()): положение руки берётся из готовой анимации."""
    from mathutils import Matrix
    sc = bpy.context.scene
    keep = sc.frame_current
    sc.frame_set(frame)
    world = helm.matrix_world.copy()
    bn = f"hand.{side}"
    b = ch.rig.data.bones[bn]
    pb = ch.rig.pose.bones[bn]
    bone_world = ch.rig.matrix_world @ pb.matrix @ Matrix.Translation((0, b.length, 0))
    hand = helm.copy()
    hand.name = helm.name + "_hand"
    for c in helm.users_collection:
        c.objects.link(hand)
    hand.parent = ch.rig
    hand.parent_type = "BONE"
    hand.parent_bone = bn
    hand.matrix_parent_inverse = bone_world.inverted() @ world
    hand.matrix_basis = Matrix.Identity(4)
    sc.frame_set(keep)
    spans = ((helm, (frame, 100000)), (hand, (1, frame - 1))) if _on else \
        ((helm, (1, frame - 1)), (hand, (frame, 100000)))
    for ob, shown in spans:
        for f, hid in ((shown[0] - 1, True), (shown[0], False), (shown[1], False),
                       (shown[1] + 1, True)):
            if f < 0:
                continue
            ob.hide_render = hid
            ob.hide_viewport = hid
            ob.keyframe_insert("hide_render", frame=f)
            ob.keyframe_insert("hide_viewport", frame=f)
        for fc in tex.fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return hand


def _cache(name):
    d = os.path.join(tempfile.gettempdir(), "mcfilm_cache")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name + ".png")


def _load_top(path):
    """Пиксели PNG сверху вниз (строка 0 — верхняя), float RGBA 0..1."""
    img = tex.image(path)
    return tex.pixels(img)[::-1].copy()


def _save_top(arr, path):
    """Сохранить массив (строка 0 — верхняя) в PNG через Blender (без PIL)."""
    nm = "_cache_" + os.path.basename(path)
    img = tex.new_image(nm, arr[::-1])
    img.unpack(method="REMOVE") if img.packed_file else None
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return path


def unmasked_skin(src, out_name, *, scars=True, eye=(5, 4)):
    """Лицо под шлемом: голова скина → бледная кожа в шрамах, красный глаз.
    Остальное (тело, руки, ноги) — как было. Возвращает путь к PNG."""
    if not os.path.isabs(src):
        src = os.path.join(paths.FILM, src)
    px = _load_top(src)
    c = lambda r, g, b: np.array([r / 255, g / 255, b / 255, 1.0], dtype=np.float32)  # noqa
    skin, dark, scar, hair = c(176, 140, 120), c(120, 88, 74), c(140, 60, 56), c(52, 48, 46)
    px[0:8, 8:24] = hair                    # верх и низ головы
    px[8:16, 0:32] = hair                   # бока и затылок
    px[8:16, 8:16] = skin                   # лицо
    px[8:10, 8:16] = hair                   # чёлка
    px[14, 8:16] = dark
    px[12, 9] = c(240, 240, 240)
    px[12, 10] = c(30, 30, 30)
    px[8 + eye[1], 8 + eye[0]] = c(200, 20, 10)
    px[8 + eye[1], 8 + eye[0] + 1] = c(90, 10, 8)
    if scars:
        for (x, y) in ((4, 2), (5, 3), (6, 5), (6, 6), (2, 6), (1, 7)):
            px[8 + y, 8 + x] = scar
    px[0:16, 32:64] = 0.0                   # второй слой головы — это был шлем
    return _save_top(px, _cache(out_name))


# ------------------------------------------------------------------ нежить
def _skeleton_skin(src="skeleton"):
    """Скин скелета 64×32 (старый формат) → 64×64: левые руку и ногу берём
    зеркально из правых, второго слоя нет."""
    out = _cache(f"{src}_64")
    if os.path.exists(out):
        return out
    p = os.path.join(paths.ASSETS, "10_mobs", "skeleton", f"{src}.png")
    im = _load_top(p)                       # (32, 64, 4)
    big = np.zeros((64, 64, 4), dtype=np.float32)
    big[0:16, 0:32] = im[0:16, 0:32]        # голова (без шляпы)
    big[16:32, 16:40] = im[16:32, 16:40]    # тело
    big[16:30, 40:48] = im[16:30, 40:48]    # правая рука 2×12×2
    big[16:30, 0:8] = im[16:30, 0:8]        # правая нога
    big[48:62, 32:40] = im[16:30, 40:48][:, ::-1]
    big[48:62, 16:24] = im[16:30, 0:8][:, ::-1]
    return _save_top(big, out)


SKELETON_FACE = dict(eyes=[], move=False)
ZOMBIE_FACE = dict(eyes=[], move=False)


def skeleton(name, loc=(0, 0, 0), turn=0.0, *, kind="skeleton", bow=True, collection=None,
             frame=1):
    """Скелет: тонкие руки и ноги (2×12×2), лук в руке."""
    ch = character.build(name, _skeleton_skin(kind), face=SKELETON_FACE, thin=True, slim=False,
                         collection=collection)
    w = None
    if bow:
        w = items.build("bow", obj_name=f"{name}_bow", collection=collection)
        items.hold(ch, w, "L", tilt=-10, twist=90)
    a = anim.Anim(ch)
    a.ch, a.weapon, a.role = ch, w, "skeleton"
    a.place(frame, loc, turn=turn)
    return a


def zombie(name, loc=(0, 0, 0), turn=0.0, *, kind="zombie", collection=None, frame=1,
           eyes_glow=0.0):
    """Зомби из оригинальной текстуры игры. eyes_glow > 0 — глаза светятся
    зелёным (в тумане видны только они)."""
    p = os.path.join(paths.ASSETS, "10_mobs", "zombie", f"{kind}.png")
    face = dict(ZOMBIE_FACE)
    if eyes_glow:
        face = dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], glow=(0.3, 1.0, 0.25), move=False,
                    lid="2e4a26")
    ch = character.build(name, p, face=face, collection=collection)
    if eyes_glow:
        m = bpy.data.materials.get(f"{name}_glow")
        if m:
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Strength"].default_value = eyes_glow
    a = anim.Anim(ch)
    a.ch, a.weapon, a.role = ch, None, "zombie"
    a.place(frame, loc, turn=turn)
    return a


# руки вперёд, как у зомби в игре
ZOMBIE_ARMS = {"arm_up.R": (-88, 0, 4), "arm_up.L": (-88, 0, -4),
               "arm_lo.R": (-4, 0, 0), "arm_lo.L": (-4, 0, 0)}


def shamble(a, f0, pts, speed=0.9, **kw):
    """Зомби идёт, руки вытянуты вперёд."""
    return a.walk(f0, pts, speed=speed, arms=False, override=ZOMBIE_ARMS, **kw)


# ------------------------------------------------------------------ костёр
def campfire(name, loc, *, soul=True, collection=None, light=True, power=180.0):
    """Костёр как в игре: 4 бревна крест-накрест в два слоя, пламя — два
    скрещённых квадрата с анимированной текстурой. loc — угол блока (x, y, z)."""
    coll = collection or bpy.context.scene.collection
    parts = []
    x, y, z = loc
    for i, (a, b) in enumerate((((1, 0, 0), (5, 16, 4)), ((11, 0, 0), (15, 16, 4)),
                                ((0, 1, 3), (16, 5, 7)), ((0, 11, 3), (16, 15, 7)))):
        lg = blocks.prop(f"{name}_log{i}", "dark_oak_log", a, b, collection=coll,
                         faces={"+z": "dark_oak_log", "-z": "dark_oak_log"})
        lg.location = (x + (a[0] + b[0]) / 32, y + (a[1] + b[1]) / 32, z + (a[2] + b[2]) / 32)
        parts.append(lg)
    w = blocks.World()
    w.set((0, 0, 0), "soul_campfire_fire" if soul else "campfire_fire")
    fire = w.build(f"{name}_fire", collection=coll, sway=False, lights=False)
    fire.location = (x, y, z + 0.05)
    parts.append(fire)
    L = None
    if light:
        ld = bpy.data.lights.new(f"{name}_L", "POINT")
        ld.color = (0.35, 0.8, 1.0) if soul else (1.0, 0.6, 0.28)
        ld.energy = power
        ld.shadow_soft_size = 0.25
        L = bpy.data.objects.new(ld.name, ld)
        coll.objects.link(L)
        L.location = (x + 0.5, y + 0.5, z + 0.7)
        parts.append(L)
    return dict(parts=parts, fire=fire, light=L, center=(x + 0.5, y + 0.5, z))


def flicker(light, f0, f1, *, base=None, amp=0.25, seed=0, step=3):
    """Пламя дрожит: сила света случайно гуляет вокруг base."""
    rnd = random.Random(seed)
    base = base if base is not None else light.data.energy
    for f in range(f0, f1 + 1, step):
        light.data.energy = base * (1 + rnd.uniform(-amp, amp))
        light.data.keyframe_insert("energy", frame=f)


def tnt(name, *, size=0.5, collection=None):
    """Блок TNT в руку (жонглирует Крипер)."""
    ob = blocks.prop(name, "tnt", collection=collection)
    ob.scale = (size, size, size)
    return ob


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


_ = np
