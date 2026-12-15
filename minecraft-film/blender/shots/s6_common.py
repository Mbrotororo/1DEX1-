"""Общее для сцены 6 «БАШНЯ» (s6_010 … s6_090). Музыка — «The Descent».

Комната яйца (см. s2_common): середина (0,5; 22,5), пол — верх Z+41, кольцо
полублоков вокруг постамента (блоки x -1..1, y 21..23, верх Z+41,5), яйцо на
обсидиане (низ Z+42). Лестница выходит в комнату на севере (ARRIVE); над её
последними ступенями (сектор −22,5…90°, r > 4,2) — проём в полу, у проёма
перила-полублоки (r 3,2…4,2). Четыре окна по диагоналям: подоконник — верх
Z+42, ниша сквозь стену (r 6…8), стекло снаружи. В юго-западном окне — красная
луна (она уже покраснела в s2_080). Через северо-западное окно 1DEX1 уходит
сальто назад: стекло этого окна — отдельный объект (его можно разбить).

Расстановка (пол Z+41; повороты: 0 — лицом на −Y, 90 — на +X):
вход  — Херобрин H_IN, перед ним Хранительница K_IN (спиной к яйцу),
        Жнец R_IN, Двойник D_IN, Багровый C_IN;
финал — 1DEX1 DX_END (спиной к северо-западному окну), Херобрин H_END, Двойник
        D_END, Жнец R_END, Багровый C_END (у перил проёма), Хранительница K_END.
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

from mcfilm import anim, blocks, castle, character, debris, items, look, particles, props3d
from mcfilm import sets, sfx, world
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s5_common as S5

C = sets.ROOM_C
FLOOR = 41.0
EGG_SCALE = 0.62                     # яйцо в сцене 6: его носят в руках
ARRIVE = S2.ARRIVE                   # (0.05, 27.45) первый шаг с лестницы на пол
SW_WINDOW = S2.SW_WINDOW             # в нём луна
NW_DIR = (-math.sqrt(0.5), math.sqrt(0.5))
NW_IN = (C[0] + NW_DIR[0] * 6.0, C[1] + NW_DIR[1] * 6.0)      # ниша окна, внутренний край
NW_OUT = (C[0] + NW_DIR[0] * 8.3, C[1] + NW_DIR[1] * 8.3)     # за стеклом
EGG_PED = (C[0], C[1], 42.0)         # z — над Z

# --- вход (s6_020 … s6_050)
H_IN = (0.35, 25.6)
K_IN = (0.45, 24.3)
R_IN = (2.2, 23.6)
D_IN = (-0.75, 26.4)
C_IN = (-1.9, 27.1)
# --- финал (s6_070 … s6_090)
DX_END = (C[0] + NW_DIR[0] * 3.4, C[1] + NW_DIR[1] * 3.4)      # (-1.9, 24.9)
H_END = (0.35, 25.2)
D_END = (1.6, 25.0)
R_END = (-1.6, 20.4)
C_END = (3.0, 23.4)
K_END = (-2.7, 22.1)

STAFF = "keeper_staff"


def hd(p, q):
    return anim.Anim.heading(q[0] - p[0], q[1] - p[1])


def near(cur, ang):
    return cur + ((ang - cur + 180) % 360 - 180)


def polar(a_deg, r):
    a = math.radians(a_deg)
    return (C[0] + r * math.cos(a), C[1] + r * math.sin(a))


# ------------------------------------------------------------------ мир
def _nw_glass(store):
    """extra для world.build: стекло северо-западного окна — отдельно."""
    def extra(w):
        kx, ky, kr = castle.LAYOUT["keep"]
        z0 = world.CASTLE_Z
        zf = z0 + castle.KEEP_ROOM_DZ - 1
        a = math.radians(135.0)
        ux, uy = math.cos(a), math.sin(a)
        for dx in range(-kr - 1, kr + 2):
            for dy in range(-kr - 1, kr + 2):
                d = math.hypot(dx, dy)
                if not (kr - 1.2 < d <= kr + 0.2):
                    continue
                if dx * ux + dy * uy <= 0 or abs(-dx * uy + dy * ux) > 1.3:
                    continue
                for z in range(zf + 2, zf + 6):
                    b = w.blocks.get((kx + dx, ky + dy, z))
                    if b and b[0] == "glass_pane":
                        store.append(((kx + dx, ky + dy, z), b[0], b[1]))
                        w.set((kx + dx, ky + dy, z), None)
    return extra


def build_world(F0, F1, *, outside=False, moon_el=40.0):
    """Мир с отдельным стеклом северо-западного окна. outside=True — свет
    осады снаружи (как в сцене 5, луна высоко), иначе — ночь в комнате.
    Возвращает dict(Z, glass, moon?)."""
    cells = []
    orig = world.build

    def wb(*a, **kw):
        kw.setdefault("extra", _nw_glass(cells))
        return orig(*a, **kw)

    world.build = wb
    try:
        if outside:
            env = S5.siege(F0, F1, moon_el=moon_el, alarm=1.0)
            Z = env["Z"]
        else:
            info = world.build(seed=7, frames=(F0, F1))
            Z = info["castle_z"]
            env = {"Z": Z}
    finally:
        world.build = orig
    env["glass"] = S5.prop_world("NWGlass", cells, (0.0, 0.0, 0.0), frames=(F0, F1))
    return env


def red_night(F0, F1, Z, moon):
    """Ночь в комнате под кровавой луной (как конец s2_080)."""
    sc = S2.night_look(F0, F1, Z)
    if moon is not None:
        nt = moon.active_material.node_tree
        nt.nodes["Tint"].inputs["B"].default_value = props3d.MOON_RED
        nt.nodes["Glow"].inputs["Strength"].default_value = 4.5
    sun = bpy.data.objects.get("Sun")
    if sun:
        sun.data.color = (1.0, 0.22, 0.14)
        sun.data.energy *= 2.2
    look.area("MoonRed", (-4.2, 18.0, Z + 43.6), (0.5, 22.5, Z + 41.5), size=1.6,
              power=520.0, color=(1.0, 0.18, 0.1), shadow=False)
    return sc


def room(F0, F1, *, view=None, beats=(), aura_rate=6.0, egg=True):
    """Комната: росписи, яйцо (EGG_SCALE) со светом и искрами, красная луна.
    Возвращает dict(Z, G, room, egg, egg_light, moon, glass)."""
    env = build_world(F0, F1)
    Z = env["Z"]
    r = sets.egg_room(Z, (F0, F1), camera=view, egg=egg, beats=beats, aura_rate=aura_rate)
    if egg:
        r["egg"].scale = (EGG_SCALE,) * 3
        r["egg_light"].location = (C[0], C[1], Z + 42.0 + 0.9 * EGG_SCALE)
    red_night(F0, F1, Z, r.get("moon"))
    out = dict(env, room=r, G=Z + FLOOR, egg=r.get("egg"), egg_light=r.get("egg_light"),
               moon=r.get("moon"))
    return out


def beats_every(f0, f1, gap=22.0, accel=1.0, min_gap=10.0):
    out, b = [], float(f0)
    while b < f1:
        out.append(int(b))
        b += gap
        gap = max(min_gap, gap * accel)
    return out


# ------------------------------------------------------------------ герои
def keeper(*, frame=1, loc=(0, 0, 0), turn=0.0, staff=True):
    """Хранительница с посохом в правой руке → Anim (.ch, .staff)."""
    ch = character.build("Keeper", "skins/15_hranitelnica.png")
    k = anim.Anim(ch)
    k.ch = ch
    k.staff = None
    if staff:
        k.pose(frame, "hold")
        bpy.context.scene.frame_set(frame)
        k.staff = items.hold(ch, items.build(STAFF, obj_name="KeeperStaff"), "R", tilt=62)
    k.place(frame, loc, turn=turn)
    return k


def villain(key, *, frame=1, loc=(0, 0, 0), turn=0.0, **kw):
    return V.build(key, loc=loc, turn=turn, frame=frame, **kw)


def dex(*, frame=1, loc=(0, 0, 0), turn=0.0, axe=True):
    """axe=True — топор в правой руке; False — за спиной (когда несёт яйцо:
    яйцо — двумя руками, EGG_HUG)."""
    return S5.dex(axe_in_hand=axe, frame=frame, loc=loc, turn=turn)


def dex_sheathe_ready(a, frame):
    """1DEX1 с топором в руке (dex(axe=True)) сможет убрать его за спину:
    S5.sheathe_axe(a, f). Топор на спине спрятан до этого."""
    a.axe_hand = a.weapon
    a.axe_back = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(a.ch, a.axe_back, "axe")
    S5.key_visible(a.axe_back, frame, False)
    return a


# посох поперёк (обе руки перед грудью): правая держит, левая лежит на древке
STAFF_ACROSS = {"chest": (4, 0, 0),
                "arm_up.R": (-52, 0, 24), "arm_lo.R": (-40, 0, 0),
                "arm_up.L": (-50, 0, -30), "arm_lo.L": (-44, 0, 0)}
# посох вверх (призыв лоз): правая рука над головой
STAFF_UP = {"chest": (-6, 0, 0), "head": (-14, 0, 0),
            "arm_up.R": (-164, 0, 12), "arm_lo.R": (-10, 0, 0),
            "arm_up.L": (-30, 0, -20), "arm_lo.L": (-30, 0, 0)}
# удар посохом в пол
STAFF_DOWN = {"chest": (14, 0, 0), "head": (6, 0, 0),
              "arm_up.R": (-40, 0, 10), "arm_lo.R": (-30, 0, 0),
              "arm_up.L": (-20, 0, -10), "arm_lo.L": (-40, 0, 0),
              "leg_up.R": (-20, 0, 0), "leg_lo.R": (24, 0, 0), "drop": 0.6}
# держит яйцо двумя руками у груди (так 1DEX1 несёт яйцо; топор — за спиной)
EGG_HUG = {"arm_up.R": (-48, 0, 28), "arm_lo.R": (-62, 0, 0),
           "arm_up.L": (-48, 0, -28), "arm_lo.L": (-62, 0, 0)}
# яйцо одной левой (правая с топором свободна)
# крепко прижал двумя руками (кувырок, падение, лёжа на крыше)
EGG_TIGHT = {"arm_up.R": (-40, 0, 40), "arm_lo.R": (-80, 0, 0),
             "arm_up.L": (-40, 0, -40), "arm_lo.L": (-80, 0, 0)}
EGG_LEFT = {"arm_up.L": (-46, 0, -30), "arm_lo.L": (-70, 0, 0)}
# ладонь вверх: «отдай»
# ладонь вверх — левой рукой (в правой у Херобрина меч)
PALM = {"arm_up.L": (-62, 0, 4), "arm_lo.L": (-14, -70, 0), "head": (6, 0, 0)}
# два пальца в сторону: «отойди»
STEP_ASIDE = {"arm_up.R": (-58, 0, -34), "arm_lo.R": (-20, 0, 0), "head": (0, 0, 14)}
# рука на шее: Жнец держит косу у горла
SCYTHE_HOLD = {"arm_up.R": (-80, 0, -6), "arm_lo.R": (-24, 0, 0), "chest": (6, 0, 0)}


def egg_hold(egg, a, frame, *, scale=EGG_SCALE, loc=(0.0, -0.36, 0.98)):
    """С кадра frame яйцо у груди персонажа a (кость chest). До этого кадра
    яйцо там, где было (ключи location до frame-1 сохраняются)."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    rig = a.rig
    held = props3d.dragon_egg(f"{egg.name}_held", (0, 0, 0), scale=scale)
    held.active_material = egg.active_material
    # кость в позе покоя: attach ставит предмет в осях арматуры
    items.attach(held, rig, "chest", loc, (0.0, 0.0, 0.0))
    held["grip_free"] = 0
    S5.key_visible(held, sc.frame_start, False)
    S5.key_visible(held, frame, True)
    S5.key_visible(egg, frame, False)
    return held


# ------------------------------------------------------------------ лозы
def _vine_mat():
    m = blocks.block_material("vine", alpha="CLIP", tint=blocks.FOLIAGE, key="mc_vine_wall")
    m.use_backface_culling = False
    return m


def _wall_mesh(name, p0, p1, z0, z1, *, keep=None, row=0.25, col=0.5, layers=2, seed=0):
    """Стена лоз из рядов квадов снизу вверх (порядок граней — для Build).
    keep(s, z) — оставить квад с серединой (s — м вдоль стены, z — над z0)."""
    rnd = random.Random(seed)
    p0, p1 = Vector((*p0, 0.0)), Vector((*p1, 0.0))
    L = (p1 - p0).length
    u = (p1 - p0) / L
    n = Vector((-u.y, u.x, 0.0))
    H = z1 - z0
    nr, nc = max(1, round(H / row)), max(1, round(L / col))
    verts, faces, uvs = [], [], []
    for r in range(nr):
        for lay in range(layers):
            off = (lay - (layers - 1) / 2) * 0.07
            du = 0.5 * lay
            for c in range(nc):
                s0, s1 = L * c / nc, L * (c + 1) / nc
                h0, h1 = H * r / nr, H * (r + 1) / nr
                if keep is not None and not keep((s0 + s1) / 2, (h0 + h1) / 2):
                    continue
                j = rnd.uniform(-0.02, 0.02)
                b = len(verts)
                for s, h in ((s0, h0), (s1, h0), (s1, h1), (s0, h1)):
                    p = p0 + u * s + n * (off + j)
                    verts.append((p.x, p.y, z0 + h))
                    uvs.append((s + du, h))
                faces.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [c for f in faces for i in f for c in uvs[i]])
    me.materials.append(_vine_mat())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def vine_wall(name, p0, p1, z0, z1, f_grow, dur=18, *, sound=True, seed=0):
    """Стена лоз от p0 до p1 (x, y) высотой z0…z1: вырастает снизу вверх за
    dur кадров с кадра f_grow. Возвращает объект (атрибуты для vine_cut)."""
    ob = _wall_mesh(name, p0, p1, z0, z1, seed=seed)
    m = ob.modifiers.new("Grow", "BUILD")
    m.frame_start = f_grow
    m.frame_duration = dur
    ob["wall"] = [float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1]), float(z0), float(z1)]
    if sound:
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z0 + 0.5)
        for k, s in enumerate(("dig/grass1", "dig/grass3", "dig/grass2", "dig/grass4")):
            sfx.at(f_grow + k * max(2, dur // 4), s, pos=mid, vol=0.8, pitch=0.8 + 0.1 * k)
    return ob


def vine_cut(wall, frame, *, fall_to=(0.0, 0.0), drop=1.2, slope=0.55, camera=None,
             seed=0):
    """Коса прорубает стену по диагонали: верх валится в сторону fall_to
    (x, y — куда и на сколько м) и пропадает, низ оседает. Летят листья."""
    from mathutils import Quaternion
    w = list(wall["wall"])
    p0, p1, z0, z1 = (w[0], w[1]), (w[2], w[3]), w[4], w[5]
    L = math.dist(p0, p1)
    H = z1 - z0

    def cut_h(s):                       # высота разреза над z0 на отметке s
        return H * 0.3 + slope * (L - s) * 0.5

    top = _wall_mesh(wall.name + "_top", p0, p1, z0, z1, keep=lambda s, h: h > cut_h(s),
                     seed=seed + 1)
    low = _wall_mesh(wall.name + "_low", p0, p1, z0, z1, keep=lambda s, h: h <= cut_h(s),
                     seed=seed + 1)
    S5.key_visible(wall, frame, False)
    for ob in (top, low):
        S5.key_visible(ob, bpy.context.scene.frame_start, False)
        S5.key_visible(ob, frame, True)
    u = Vector((p1[0] - p0[0], p1[1] - p0[1], 0.0)).normalized()
    side = Vector((u.y, -u.x, 0.0))
    sgn = 1.0 if side.dot(Vector((*fall_to, 0.0))) >= 0 else -1.0
    hz = z0 + cut_h(L / 2)
    mid = Vector(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, hz))
    piv = bpy.data.objects.new(wall.name + "_piv", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.rotation_mode = "QUATERNION"
    piv.location = mid
    top.parent = piv
    top.matrix_parent_inverse = Matrix.Translation(-mid)
    n = 16
    for k in range(n + 1):
        t = k / n
        piv.location = mid + Vector((fall_to[0] * t, fall_to[1] * t, -drop * t * t)) \
            + u * (0.3 * min(1.0, t * 3))
        piv.rotation_quaternion = Quaternion(u, sgn * math.radians(85.0) * t * t)
        piv.keyframe_insert("location", frame=frame + k)
        piv.keyframe_insert("rotation_quaternion", frame=frame + k)
    S5.key_visible(top, frame + n + 2, False)
    # низ: оседает к полу
    base = Vector((mid.x, mid.y, z0))
    low_piv = bpy.data.objects.new(wall.name + "_lowpiv", None)
    bpy.context.scene.collection.objects.link(low_piv)
    low_piv.location = base
    low.parent = low_piv
    low.matrix_parent_inverse = Matrix.Translation(-base)
    low_piv.keyframe_insert("scale", frame=frame + 2)
    low_piv.scale = (1.0, 1.0, 0.1)
    low_piv.keyframe_insert("scale", frame=frame + 18)
    S5.key_visible(low, frame + 19, False)
    # листья и ошмётки лоз
    c = (mid.x, mid.y, hz)
    debris.blast(wall.name + "_leaves", c, frame, textures=("azalea_leaves", "moss_block"),
                 count=30, speed=(1.5, 4.5), up=0.4, size=(0.05, 0.12), life=2.0, seed=seed,
                 floor=z0 + 1.4)
    sfx.at(frame, "dig/grass2", pos=c, vol=1.0, pitch=0.7)
    sfx.at(frame + 1, "dig/grass4", pos=c, vol=0.9, pitch=0.9)
    sfx.at(frame + n, "dig/grass1", pos=c, vol=0.8, pitch=0.6)
    return top, low


# стена поперёк северо-восточной части комнаты: отрезает лестницу и выход с неё
WALL_P0 = polar(105.0, 6.05)
WALL_P1 = polar(-25.0, 6.05)
WALL_N = (math.cos(math.radians(40.0)), math.sin(math.radians(40.0)))    # от середины к лестнице


def stair_wall(f_grow, Z, dur=30, *, name="VineWall", seed=0):
    """Стена лоз по хорде от северной стены до восточной (r 2,5 от середины):
    закрывает проём лестницы и выход с неё (Z+39,5 … потолок)."""
    return vine_wall(name, WALL_P0, WALL_P1, Z + 39.5, Z + 48.0, f_grow, dur, seed=seed)


# ------------------------------------------------------------------ стекло
def glass_break(glass, frame, *, toward=NW_DIR, camera=None, seed=0):
    """Стекло северо-западного окна разлетается наружу."""
    S5.key_visible(glass, frame, False)
    Z = world.CASTLE_Z
    c = (C[0] + NW_DIR[0] * 7.5, C[1] + NW_DIR[1] * 7.5, Z + 43.6)
    debris.blast("NWGlassBits", c, frame, textures=("glass",), count=30, speed=(2.0, 6.0),
                 direction=(toward[0], toward[1], 0.15), spread=55.0, size=(0.06, 0.18),
                 life=3.0, seed=seed, floor=Z + 10.0)
    sfx.at(frame, "random/glass1", pos=c, vol=1.0)
    sfx.at(frame + 1, "random/glass2", pos=c, vol=0.8, pitch=1.15)
    sfx.at(frame + 3, "random/glass3", pos=c, vol=0.6, pitch=0.9)


# ------------------------------------------------------------------ яйцо прыгает само
def egg_hops(egg, f0, hops, *, scale=EGG_SCALE, sound=True, camera=None, seed=0):
    """Яйцо прыгает само (живое): hops = [(q, n_air, h), ...] — точка (низ центра,
    мир), кадров в полёте, высота дуги над стартом. Между прыжками — приседает
    (сплющивается) 3 кадра. Ключи — после телепортов: свои кадры LINEAR.
    Возвращает кадр последнего приземления."""
    from mcfilm import tex
    sc = bpy.context.scene
    sc.frame_set(f0)
    p = Vector(egg.location)
    s = scale
    mine = set()

    def key_loc(f, v):
        egg.location = v
        egg.keyframe_insert("location", frame=f)
        mine.add(f)

    def key_sc(f, k):
        egg.scale = (s * k[0], s * k[0], s * k[1])
        egg.keyframe_insert("scale", frame=f)
        mine.add(f)

    f = f0
    key_loc(f, p)
    key_sc(f, (1.0, 1.0))
    rnd = random.Random(seed)
    for i, (q, n_air, h) in enumerate(hops):
        q = Vector(q)
        # присел — и толчок
        key_sc(f + 2, (1.12, 0.8))
        key_loc(f + 2, p)
        f_off = f + 3
        key_sc(f_off + 1, (0.92, 1.12))
        dz = q.z - p.z
        for k in range(1, n_air + 1):
            t = k / n_air
            if dz < 0:
                z = p.z + dz * t * t + 4 * h * t * (1 - t)
            else:
                z = p.z + dz * (1 - (1 - t) ** 2) + 4 * h * t * (1 - t)
            key_loc(f_off + k, Vector((p.x + (q.x - p.x) * t, p.y + (q.y - p.y) * t, z)))
        f_land = f_off + n_air
        key_sc(f_land - 1, (0.95, 1.08))
        key_sc(f_land, (1.18, 0.74))
        key_sc(f_land + 3, (0.97, 1.04))
        key_sc(f_land + 5, (1.0, 1.0))
        if sound:
            sfx.at(f_land, f"step/stone{1 + rnd.randint(0, 5)}", pos=tuple(q), vol=0.5,
                   pitch=1.45)
            sfx.at(f_land, "mob/endermen/portal", pos=tuple(q), vol=0.12, pitch=1.6)
        particles.burst(f"{egg.name}_hop{f_land}", (q.x, q.y, q.z + 0.05), f_land,
                        kind="portal", count=6, speed=(0.3, 0.9), life=(8, 16),
                        size=(0.07, 0.03), gravity=0.4, camera=camera,
                        seed=rnd.randint(0, 9999), radius=0.25)
        p = q
        f = f_land + 3
    for fc in tex.fcurves(egg):
        if fc.data_path in ("location", "scale"):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) in mine:
                    kp.interpolation = "LINEAR"
    return f - 3


def light_to_held(light, held, frame, *, up=0.55):
    """Свет яйца переезжает к яйцу в руках: с кадра frame он над ним (дочерний)."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    bb = [held.matrix_world @ Vector(c) for c in held.bound_box]
    top = Vector((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, max(v.z for v in bb)))
    light.parent = None
    light.location = top + Vector((0.0, 0.0, up))
    bpy.context.view_layer.update()
    mw = light.matrix_world.copy()
    light.parent = held
    light.matrix_parent_inverse = held.matrix_world.inverted()
    light.matrix_world = mw


def lying_item(name, center, yaw, *, obj_name=None):
    """Предмет лежит на полу: центр (x, y, z), поворот yaw (градусы)."""
    ob = items.build(name, obj_name=obj_name)
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    bpy.context.view_layer.update()
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    c = sum(bb, Vector()) / 8.0
    ob.location = ob.location + (Vector(center) - c)
    ob["grip_free"] = 0
    return ob
