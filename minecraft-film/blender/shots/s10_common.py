"""Общее для сцены 10 «Рассвет».

Поле: тот же луг, что в сцене 9 (кратер от удара Херобрина, дыра в мосту),
но утро: дождь кончился, солнце встаёт за замком, по полю стелется туман, над
замком тянутся столбы дыма от потушенных пожаров. Там, где 1DEX1 стоял на
коленях, когда погиб дракон, — выжженное кольцо (как в Легенде, s0_030), в
середине новое яйцо дракона.

Двор: тренировочный двор сцены 1 (sets.py), утро. 1DEX1 — со скином «после
боя» (skins/10_1dex1_hurt.png, tools/make_hurt_skin.py), лицо как обычно.
"""

import math
import random

import bpy
from mathutils import Vector

from mcfilm import anim, blood, character, items, look, particles, props3d, sfx, world

from shots import s5_common as S5
from shots import s6_common as S6
from shots import s9_common as S9

# ---------------------------------------------------------------- поле
RING = Vector((-52.5, -94.5, 0.0))     # середина кольца: ровная площадка 9×9 м (трава, верх z 18)
# Замок стоит на горе в ~100 м от поля и на 74 м выше: солнце «за замком»
# пряталось бы за горой, и поле было бы в тени. Солнце — низко с юго-запада
# (как утро сцены 1: азимут 130): золотой свет на замок, скалу и лица тех,
# кто смотрит на замок.
SUN_FIELD = dict(elev=13.0, azim=135.0)
EGG_SCALE = S6.EGG_SCALE
SKIN_HURT = "skins/10_1dex1_hurt.png"
ASH = [(0.05, 0.045, 0.04), (0.11, 0.09, 0.07), (0.08, 0.07, 0.06), (0.16, 0.13, 0.1)]
# откуда 1DEX1 идёт к кольцу: с востока, от моста, по ровной полосе луга
# (y −90…−93, трава на z 18 от x −57 до −38; кратер южнее, до y −94)
_DIR = (Vector((-41.0, -90.8, 0.0)) - RING).xy.to_3d().normalized()   # от кольца к востоку
APPROACH = RING + _DIR * 10.8                              # откуда идёт (s10_010)
STOP = RING + _DIR * 4.7                                   # остановился у края кольца


def gz(x, y):
    return S5.ground_z(x, y)


def ground(p):
    return Vector((p[0], p[1], gz(p[0], p[1])))


def heading(frm, to):
    return S9.heading(frm, to)


def _cams(sc, names, cuts_at, lens=35):
    cams = {n: look.camera(f"Cam{n}", lens=lens, loc=(0, 0, 0)) for n in names}
    cuts = [(f, cams[n]) for f, n in zip(cuts_at, names)]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cuts[0][1]
    return cams, look.view_proxy(cuts)


def field(F0, F1, names, cuts_at, *, seed, fog=0.004, sun=None, ring=True, egg=True,
          egg_beats=()):
    """Утро на поле. names — буквы камер, cuts_at — кадры склеек (первая — F0).
    Возвращает dict(Z, scene, cams, view, egg, egg_light)."""
    sun = dict(SUN_FIELD, **(sun or {}))
    world.HMOD = S9.crater_hmod
    # поле в низине: туман долины здесь в полную силу (ночью 0,045 — серая
    # стена); утром — лёгкая дымка. Камера у травы стоит внутри этого слоя:
    # плотнее 0,004 — кадр серый и в «сетке» объёмного тумана
    info = world.build(seed=7, frames=(F0, F1), extra=S9.blast_hole, fog_density=fog)
    Z = info["castle_z"]
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 400
    look.world("golden", elev=sun["elev"], azim=sun["azim"], fog_density=0.0)
    look.sun("golden", elev=sun["elev"], azim=sun["azim"], power=5.6)
    look.compositor(grade="warm", bloom=0.65, vignette=0.28, threshold=0.85)
    sc.view_settings.exposure += 0.25
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.name.startswith("Castle_L"):
            ob.data.energy *= 0.15                   # утро: фонари почти не видны
    cams, view = _cams(sc, names, cuts_at)
    # пожары потушены — над замком тянется дым (тоньше и светлее, чем ночью)
    for i, (x, y, z) in enumerate([(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3),
                                   (31.0, 14.0, Z + 7.0)]):
        particles.smoke(f"MorningSmoke{i}", (x, y, z), (F0, F1), kind="smoke", rate=2.2,
                        life=(70, 110), rise=1.6, drift=(-0.6, -0.25), size=(1.2, 4.0),
                        spread=0.8, seed=seed + i)
    # небо светлое, а лица в контровом солнце: мягкий тёплый свет неба с юга
    c = Vector((RING.x, RING.y, gz(RING.x, RING.y)))
    look.area("FieldSky", tuple(c + Vector((0.0, -20.0, 26.0))), tuple(c), size=60.0,
              power=2200.0, color=(1.0, 0.86, 0.72), shadow=False)
    sfx.at(F0, "synth/wind", vol=0.18, flat=True, var=0.0, dur=(F1 - F0) / 24.0 + 0.5)
    out = dict(Z=Z, scene=sc, cams=cams, view=view, world=info["world"], egg=None,
               egg_light=None)
    if ring:
        ash_ring(seed=seed + 50)
    if egg:
        out["egg"], out["egg_light"] = new_egg(F0, F1, view=view, beats=egg_beats, seed=seed)
    return out


def ash_ring(*, seed=9, n=54, r=(2.3, 4.1)):
    """Выжженное кольцо вокруг яйца: пятна золы и пепла на траве (лежат с
    начала шота). Внутри кольца трава целая — там лежит яйцо."""
    rnd = random.Random(seed)
    out = []
    z = gz(RING.x, RING.y) + 0.004
    for k in range(n):
        a = k / n * 2 * math.pi + rnd.uniform(-0.05, 0.05)
        rr = rnd.uniform(*r)
        p = (RING.x + rr * math.cos(a), RING.y + rr * math.sin(a), z)
        out.append(blood.stain(f"Ash{k:02d}", p, (0, 0, 1), 1, size=rnd.uniform(0.7, 1.25),
                               seed=900 + k, palette=ASH, grow=1))
    return out


def new_egg(F0, F1, *, view=None, beats=(), seed=0, aura=4.0):
    """Новое яйцо в середине кольца + фиолетовый свет над ним + стук сердца."""
    z = gz(RING.x, RING.y)
    egg = props3d.dragon_egg("NewEgg", (RING.x, RING.y, z), scale=EGG_SCALE)
    props3d.egg_aura(egg, (F0, F1), camera=view, rate=aura, seed=seed + 7, beats=beats)
    glow = look.point("EggGlow", (RING.x, RING.y, z + 0.6), color=(0.7, 0.3, 1.0), power=40.0,
                      radius=0.3)
    if beats:
        props3d.egg_heartbeat(egg, glow, beats, base=2.2, peak=7.0)
    return egg, glow


def dex(*, frame=1, loc=None, turn=0.0, axe_in_hand=False, name="1DEX1"):
    """1DEX1 после боя: скин с ранами, топор за спиной (или в правой руке)."""
    ch = character.build(name, SKIN_HURT, face="10_1dex1")
    axe = items.build("diamond_axe", obj_name="Axe_hand" if axe_in_hand else "Axe_back")
    a = anim.Anim(ch)
    a.ch = ch
    if axe_in_hand:
        a.weapon = items.hold(ch, axe, "R")
        a.axe_back = None
    else:
        items.on_back(ch, axe, "axe")
        a.weapon = None
        a.axe_back = axe
    if loc is not None:
        a.place(frame, loc, turn=turn)
    return a


def keeper(*, frame=1, loc=(0, 0, 0), turn=0.0, staff=True):
    return S6.keeper(frame=frame, loc=loc, turn=turn, staff=staff)


# усталый: плечи опущены, голова чуть вниз
TIRED = {"chest": (8, 0, 0), "head": (10, 0, 0), "arm_up.R": (4, 0, -4), "arm_up.L": (4, 0, 4)}
# на одном колене (левое колено на земле, правая стопа впереди) — anim "kneel"
KNEEL1 = anim.POSES["kneel"]
# на обоих коленях: бёдра прямые, голени назад по траве. Перед коленями ничего
# не торчит, поэтому яйцо — вплотную, и руки достают до него (на одном колене
# плечи слишком высоко, а правое колено упирается в яйцо)
KNEEL = {"leg_up.R": (0, 0, 0), "leg_lo.R": (90, 0, 0),
         "leg_up.L": (0, 0, 0), "leg_lo.L": (90, 0, 0), "drop": 3.95}
EGG_HUG = S6.EGG_HUG


# ---------------------------------------------------------------- у кольца
TDIR = -_DIR                                   # куда он смотрит, стоя у яйца (на запад)
RIGHT = Vector((TDIR.y, -TDIR.x, 0.0))         # его правая рука
KNEEL_GAP = 0.42                               # от середины яйца до корня на коленях
KNEEL_AT = RING - TDIR * KNEEL_GAP
PALM = 0.10                                    # середина кисти от поверхности яйца, м
# поза s10_020 в конце: на колене, яйцо у груди
HOLD_END = dict(EGG_HUG, head=(0, 0, 0), chest=(0, 0, 0))


def egg_half_width(egg, k):
    """Полуширина яйца (м, по миру) на высоте k·h от низа: по вершинам меша."""
    me = egg.data
    sx = egg.matrix_world.to_scale()
    zs = [v.co.z for v in me.vertices]
    z0, z1 = min(zs), max(zs)
    zk = z0 + (z1 - z0) * k
    band = (z1 - z0) * 0.08
    xs = [max(abs(v.co.x), abs(v.co.y)) for v in me.vertices if abs(v.co.z - zk) <= band]
    return (max(xs) if xs else (z1 - z0) * 0.4) * sx.x


def kneel_turn():
    return heading(STOP, RING)


def egg_hold(egg, a, frame, *, scale=EGG_SCALE, loc=(0.0, -0.36, 0.82)):
    """Как S6.egg_hold, но яйцо — у груди в ТЕКУЩЕЙ позе кадра frame. S6
    ставит его по позе покоя (loc от корня арматуры), а когда он на коленях,
    грудь ниже на треть метра — яйцо оказывалось перед лицом и закрывало его.
    На 16 см ниже, чем в S6: верх яйца — у подбородка. Выше — верх яйца
    закрывал рот и нос, а глаза у 1DEX1 и так под чёлкой (второй слой скина):
    вместо лица в кадре оставалась тёмная голова."""
    from mathutils import Matrix
    sc = bpy.context.scene
    sc.frame_set(frame)
    rig = a.rig
    held = props3d.dragon_egg(f"{egg.name}_held", (0, 0, 0), scale=scale)
    held.active_material = egg.active_material
    rest = rig.data.bones["chest"].matrix_local
    posed = rig.pose.bones["chest"].matrix
    delta = posed @ rest.inverted()                    # покой → поза (оси арматуры)
    # масштаб — из самого объекта: matrix_world нового объекта до обновления
    # сцены единичный, и яйцо выходило в полный блок (1 м вместо 0,62)
    s = Vector(held.scale)
    want = rig.matrix_world @ delta @ Matrix.Translation(Vector(loc)) @ \
        Matrix.Diagonal((s.x, s.y, s.z, 1.0))
    held.parent = rig
    held.parent_type = "BONE"
    held.parent_bone = "chest"
    bpy.context.view_layer.update()
    held.matrix_world = want
    held["grip_free"] = 0
    S5.key_visible(held, sc.frame_start, False)
    S5.key_visible(held, frame, True)
    S5.key_visible(egg, frame, False)
    return held


def held_egg(a, frame, *, view=None, F1=None, beats=(), seed=0):
    """Яйцо у груди a с кадра frame (как в конце s10_020): объект, свет над
    ним (едет с грудью), искры. → (held, light)."""
    sc = bpy.context.scene
    z = gz(RING.x, RING.y)
    src = props3d.dragon_egg("NewEgg", (RING.x, RING.y, z), scale=EGG_SCALE)
    held = egg_hold(src, a, frame, scale=EGG_SCALE)
    sc.frame_set(frame)
    p = held.matrix_world.translation.copy()
    glow = look.point("EggGlow", (0, 0, 0), color=(0.7, 0.3, 1.0), power=34.0, radius=0.25)
    c = glow.constraints.new("COPY_LOCATION")
    c.target = held
    c.use_offset = True
    glow.location = (0.0, 0.0, 0.45)
    f1 = F1 or sc.frame_end
    props3d.egg_aura(held, (frame, f1), camera=view, rate=3.0, seed=seed + 7, beats=beats,
                     at=(p.x, p.y, p.z))
    if beats:
        props3d.egg_heartbeat(held, glow, beats, base=2.2, peak=7.0)
    return held, glow


def hug(a, held, frames, *, gap=0.0, ease_in=0):
    """Ладони — у боков яйца в руках (после finish): кисти не уходят в яйцо и
    не висят в воздухе, когда он дышит и поворачивается. → худший промах, м."""
    from mcfilm import fight
    sc = bpy.context.scene
    sc.frame_set(frames[0])
    sx = held.matrix_world.to_scale()
    h = held.dimensions.z
    w = max(held.dimensions.x, held.dimensions.y)

    def pt(f, side):
        sc.frame_set(f)
        m = held.matrix_world
        c = m @ Vector((0.0, 0.0, 0.42 * h / sx.z))
        r = (m.to_3x3().normalized() @ Vector((1.0, 0.0, 0.0)))
        rig_r = a.rig.matrix_world.to_3x3() @ Vector((-1.0, 0.0, 0.0))   # правая рука рига
        if r.dot(rig_r) < 0:
            r = -r
        sgn = 1.0 if side == "R" else -1.0
        # кисть (коробка 4 px) — на 1–2 см в яйце: держит, а не висит рядом
        return c + r.normalized() * sgn * (w / 2 + PALM + gap)
    worst = 0.0
    for side in ("R", "L"):
        worst = max(worst, fight.reach(a, side, frames, lambda f, s=side: pt(f, s),
                                       ease_in=ease_in))
    return worst


# ================================================================ двор замка
# Тренировочный двор сцены 1 (castle.py, sets.py), утро после боя. Посвящение —
# у стойки с мечами (x 9…11, y −29): 1DEX1 идёт на юг по коридору из рыцарей и
# встаёт на колено лицом к югу; Командор ждёт его спиной к стойке. Солнце —
# с востока-юго-востока, на 50°: при низком солнце с юго-запада вся площадка у
# стойки — в тени южной стены (проверено лучами). Лицо 1DEX1 (смотрит на юг)
# освещено слева-спереди, у Командора — контровой свет; тени заполняет небо с запада.
YARD_SUN = dict(elev=50.0, azim=-110.0)   # утро, с востока: южная стена двор не затеняет
AXIS_X = 10.5                         # ось коридора (= середина стойки)
DEX_KNEEL_Y = -21.6                   # где 1DEX1 стоит на колене (лицом на юг)
CMD_Y = -22.75                        # Командор (лицом на север)
CORRIDOR = [(AXIS_X + sx * 1.95, y) for y in (-12.0, -14.2, -16.4, -18.6) for sx in (-1, 1)]
KEEPER_AT = (AXIS_X + 1.6, -23.35)    # Хранительница с яйцом — справа от Командора (восток)
WHITE_AT = (AXIS_X + 3.4, -20.6)       # Белый и Шеф — у восточного края, за строем
CHEF_AT = (AXIS_X + 3.5, -18.7)
SKIN_CMD = "skins/knights/commander_bandaged.png"
TRIDENT_BROKEN = "props/ice_trident_broken.png"


def yard(F0, F1, names, cuts_at, *, seed, sun=None, smoke=True):
    """Утро во дворе. → dict(Z, scene, cams, view)."""
    sun = dict(YARD_SUN, **(sun or {}))
    world.HMOD = None
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    look.world("golden", elev=sun["elev"], azim=sun["azim"])
    look.sun("golden", elev=sun["elev"], azim=sun["azim"], power=5.0)
    look.compositor(grade="warm", bloom=0.55, vignette=0.3, threshold=0.85)
    sc.view_settings.exposure += 0.15
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.name.startswith("Castle_L"):
            ob.data.energy *= 0.15
    cams, view = _cams(sc, names, cuts_at)
    if smoke:
        # дым от потушенных пожаров: у ворот и над кухней — далеко за спинами
        for i, (x, y, z) in enumerate([(0.5, -41.5, Z + 1.0), (31.0, 14.0, Z + 7.0),
                                       (-30.0, -30.0, Z + 0.5)]):
            particles.smoke(f"MorningSmoke{i}", (x, y, z), (F0, F1), kind="smoke", rate=2.0,
                            life=(70, 110), rise=1.6, drift=(-0.6, -0.25), size=(1.2, 4.0),
                            spread=0.8, seed=seed + i)
    # мягкий тёплый свет неба: лица в тени не проваливаются в черноту
    c = Vector((AXIS_X, DEX_KNEEL_Y, Z))
    # (солнце с востока — небо-заполнение с запада, где тени)
    look.area("YardSky", tuple(c + Vector((-16.0, -5.0, 18.0))), tuple(c), size=40.0,
              power=1600.0, color=(1.0, 0.88, 0.75), shadow=False)
    sfx.at(F0, "synth/wind", vol=0.12, flat=True, var=0.0, dur=(F1 - F0) / 24.0 + 0.5)
    return dict(Z=Z, scene=sc, cams=cams, view=view)


def commander(*, frame=1, loc=None, turn=0.0, trident=True, wind=0.6):
    """Командор после боя: левая рука перевязана, плащ, обломок ледяного
    трезубца в правой (тот же хват, что у целого: рукоять не тронута)."""
    from mcfilm import cloth, paths
    import os
    ch = character.build("Commander", SKIN_CMD, face="commander")
    cape = cloth.cape(ch, wind=wind, seed=5)
    c = anim.Anim(ch)
    c.ch, c.cape, c.weapon = ch, cape, None
    if loc is not None:
        c.place(frame, loc, turn=turn)
    if trident:
        tri = items.build(os.path.join(paths.FILM, TRIDENT_BROKEN), px=0.068, grip=(5.0, 11.0),
                          obj_name="IceTridentBroken")
        c.pose(frame, "hold")
        bpy.context.scene.frame_set(frame)
        c.weapon = items.hold(ch, tri, "R", tilt=48)
    return c


def knights_corridor(Z, F0, F1, *, seed=0, shields=True, n=None):
    """Рыцари двумя шеренгами вдоль оси AXIS_X, лицом друг к другу; меч в правой,
    щит в левой. → [Anim] (с запада на восток по рядам, с севера на юг)."""
    from mcfilm import sets
    out = []
    pts = CORRIDOR[:n] if n else CORRIDOR
    for i, (x, y) in enumerate(pts):
        k = S5.knight(f"YK{i}", sets.KNIGHT_SKINS[i % len(sets.KNIGHT_SKINS)], shield=shields)
        to = (AXIS_X, y)
        k.place(F0, (x, y, Z), turn=heading((x, y), to))
        k.pose(F0, "hold")
        out.append(k)
    return out


def chef(*, frame=1, loc=None, turn=0.0):
    ch = character.build("Chef", "skins/04_shef.png")
    a = anim.Anim(ch)
    a.ch = ch
    if loc is not None:
        a.place(frame, loc, turn=turn)
    return a


def white(*, frame=1, loc=None, turn=0.0):
    """Белый: лук лежит на спине."""
    ch = character.build("Beliy", "skins/11_beliy.png")
    bow = items.build("beliy_bow", obj_name="Beliy_bow")
    items.on_back(ch, bow, "bow")
    a = anim.Anim(ch)
    a.ch = ch
    if loc is not None:
        a.place(frame, loc, turn=turn)
    return a


def keeper_with_egg(frame, loc, turn, *, F1, view=None, beats=(), seed=0):
    """Хранительница несёт яйцо в обеих руках (посох оставила): → (k, egg, glow)."""
    k = keeper(frame=frame, loc=loc, turn=turn, staff=False)
    egg, glow = held_egg(k, frame, view=view, F1=F1, beats=beats, seed=seed)
    k.pose(frame, "idle", extra=EGG_HUG)
    return k, egg, glow


def rack_iron_swords(Z):
    """На стойке — настоящие рыцарские мечи (железные) вместо деревянных."""
    from mcfilm import sets
    out = []
    for i, x in enumerate(sets.RACK_X):
        sw = items.build("iron_sword", obj_name=f"Rack_iron_{i}")
        sw.matrix_world = sets.rack_sword_matrix(sw, Z, x)
        out.append(sw)
    return out


def weapon_tip_local(weapon):
    """Самая дальняя от рукояти точка спрайта (острие), в осях предмета."""
    vs = [v.co for v in weapon.data.vertices]
    return max(vs, key=lambda v: v.x * v.x + v.y * v.y).copy()


def tip_reach(a, side, weapon, frames, target_fn, *, iters=12, damp=0.5):
    """После finish(): острие weapon (в кулаке side) — в точке target_fn(f) на
    кадрах frames. Рука тянется кистью (fight.reach), поправка на то, где
    острие относительно кисти, — итерациями. → худший промах острия, м."""
    from mcfilm import fight
    sc = bpy.context.scene
    rig = a.rig
    pb = rig.pose.bones[f"hand.{side}"]
    tip_l = weapon_tip_local(weapon)

    def hand():
        return (rig.matrix_world @ pb.matrix).translation.copy()

    def step(f):
        # шаг с затуханием: без него решение прыгает между двумя положениями
        tip = weapon.matrix_world @ tip_l
        h = hand()
        want = target_fn(f) - (tip - h)
        return h + (want - h) * damp

    for _ in range(iters):
        fight.reach(a, side, frames, step)
    worst = 0.0
    for f in frames:
        sc.frame_set(f)
        worst = max(worst, ((weapon.matrix_world @ tip_l) - target_fn(f)).length)
    return worst


def lever_reach(a, side, weapon, frames, target_fn, *, high=1.0, blend=(10, 10), out_w=None,
                clear=0.0, obstacles=()):
    """После finish(): острие длинного оружия (трезубец, меч) в кулаке side — в
    точке target_fn(f) на кадрах frames (подряд). Рука и оружие — один рычаг от
    плеча: сгиб локтя — по длине до цели, плечо — поворот на цель; из всех
    поворотов вокруг оси «плечо → цель» берётся тот, где кисть выше (high > 0):
    оружие опускается на цель сверху, а не тычет снизу. blend — за сколько
    кадров от краёв окна рука переходит из своей позы (ключи до/после) в
    «кисть выше»: если target_fn на краях — там, где острие в позе
    (pose_tip), рывка нет. out_w(f) — насколько ещё тянуть кисть наружу (в
    сторону этой руки): древко ложится на цель сбоку, а не перед лицом.
    clear > 0 — поворот вокруг оси выбирается не «кисть выше», а так, чтобы
    оружие не входило в своё тело (те же коробки, что у check_contacts; вес
    clear на метр глубины), и плавно от кадра к кадру (Витерби): меч о щит
    у головы шёл сквозь голову и плечо при любом «кисть выше/наружу».
    obstacles — ещё коробки [(объект, lo, hi)] в его осях, куда оружию нельзя
    (пластина щита: клинок ложится на неё снаружи, а не проходит насквозь).
    → худший промах острия, м (кадр худшего — в lever_reach.worst_f)."""
    from mathutils import Euler, Quaternion
    from mcfilm import fight
    sc = bpy.context.scene
    rig = a.rig
    P = rig.pose.bones
    tip_l = weapon_tip_local(weapon)
    sgn = 1.0 if side == "L" else -1.0
    N = 72
    sols = []
    if clear:
        import numpy as np
        from mcfilm import hitbox
        own = [b for b in hitbox.boxes(hitbox.bodies()) if b[0] == rig]
        up_box = own[0][2].get(f"arm_up.{side}")
        w_pts = hitbox.item_points(weapon)
        mine = (f"arm_up.{side}", f"arm_lo.{side}", f"hand.{side}")
        costs, scores, obst = [], [], []
    for f in frames:
        sc.frame_set(f)
        c = fight._cache(a, side)
        hand_w = rig.matrix_world @ P[f"hand.{side}"].matrix
        tip_h = hand_w.inverted() @ (weapon.matrix_world @ tip_l)
        if clear:
            mh = np.array(hand_w.inverted() @ weapon.matrix_world)
            pts_h = w_pts @ mh[:3, :3].T + mh[:3, 3]               # точки оружия в осях кисти
            fp = [x for x in hitbox.frame_parts(own) if x[1] not in mine]
            fo = [(ob_.name, "obstacle", np.linalg.inv(np.array(ob_.matrix_world)),
                   np.asarray(lo_o), np.asarray(hi_o)) for ob_, lo_o, hi_o in obstacles]
        l_cur = tuple(P[f"arm_lo.{side}"].rotation_euler)
        u_cur = P[f"arm_up.{side}"].rotation_euler.copy()
        base = c["chest"] @ c["up_rel"]
        T = base.inverted() @ Vector(target_fn(f))
        e = c["lo_rel"].translation.copy()
        el_now = Euler(u_cur, "XYZ").to_matrix() @ e          # локоть в позе (оси плеча)

        def chain(x):
            m = c["lo_rel"] @ Euler((x, l_cur[1], l_cur[2]), "YXZ").to_matrix().to_4x4() @ \
                c["hand_rel"]
            return m @ tip_h, m.translation.copy()

        d = T.length
        xs = [math.radians(v) for v in range(-155, 6)]
        k = min(range(len(xs)), key=lambda i: abs(chain(xs[i])[0].length - d))
        x = xs[k]
        lo_, hi_ = xs[max(k - 1, 0)], xs[min(k + 1, len(xs) - 1)]
        for _ in range(30):
            m1, m2 = x - (x - lo_) / 2, x + (hi_ - x) / 2
            if abs(chain(m1)[0].length - d) < abs(chain(m2)[0].length - d):
                hi_, x = x, m1
            else:
                lo_, x = x, m2
        v, hp = chain(x)
        tdir = T.normalized()
        q0 = v.normalized().rotation_difference(tdir)
        out = (base.to_3x3() @ Vector((sgn, 0, 0))).normalized()
        best, near = None, None
        ow = out_w(f) if out_w else 0.0
        if clear:
            mc = np.array(c["lo_rel"] @ Euler((x, l_cur[1], l_cur[2]), "YXZ").to_matrix().to_4x4()
                          @ c["hand_rel"])
            pts_u = pts_h @ mc[:3, :3].T + mc[:3, 3]               # в осях плеча
            d_up = 0.0
            if up_box is not None:
                ub0, ub1 = up_box
                ins = np.all((pts_u > ub0) & (pts_u < ub1), axis=1)
                if ins.any():
                    d_up = float(np.minimum(pts_u[ins] - ub0, ub1 - pts_u[ins]).min(axis=1).max())
            bm = np.array(base)
            cj, sj, oj = np.zeros(N), np.zeros(N), np.zeros(N)
        for j in range(N):
            q = Quaternion(tdir, 2 * math.pi * j / N) @ q0
            hw = base @ (q.to_matrix() @ hp)
            el = q.to_matrix() @ e
            elw = base.to_3x3() @ el
            score = high * hw.z + 0.25 * elw.dot(out)
            if ow:
                score += ow * (hw - base.translation).dot(out)
            if clear:
                rq = bm[:3, :3] @ np.array(q.to_matrix())
                pw = pts_u @ rq.T + bm[:3, 3]
                dd, _ = hitbox.depth(pw, fp)
                cj[j], sj[j] = max(float(dd), d_up), score
                if fo:
                    oj[j] = float(hitbox.depth(pw, fo)[0])
            if best is None or score > best[0]:
                best = (score, j)
            dist = (el - el_now).length
            if near is None or dist < near[0]:
                near = (dist, j)
        if clear:
            costs.append(cj)
            scores.append(sj)
            obst.append(oj)
        sols.append(dict(f=f, x=x, l=l_cur, u=u_cur, q0=q0, tdir=tdir, best=best[1],
                         near=near[1]))
    if clear:
        # глубина в своём теле — дорого, «кисть выше» — слабее; шаг по кругу
        # не больше 30° за кадр и тоже стоит
        # тело — с допуском 2 см (второй слой скина), препятствие — без
        cost = (clear * np.maximum(np.array(costs) - 0.02, 0.0) + clear * np.array(obst)
                - np.array(scores))
        idx = np.arange(N)
        dd = np.abs(idx[:, None] - idx[None, :])
        dd = np.minimum(dd, N - dd)
        trans = np.where(dd <= 6, dd * 0.03, np.inf)
        F_ = len(sols)
        acc = cost[0].copy()
        back = np.zeros((F_, N), dtype=int)
        for i in range(1, F_):
            tot = acc[:, None] + trans
            back[i] = np.argmin(tot, axis=0)
            acc = tot[back[i], idx] + cost[i]
        path_ = np.zeros(F_, dtype=int)
        path_[-1] = int(np.argmin(acc))
        for i in range(F_ - 1, 0, -1):
            path_[i - 1] = back[i, path_[i]]
        for s_, j in zip(sols, path_):
            s_["best"] = int(j)
        lever_reach.depth = [float(costs[i][path_[i]]) for i in range(F_)]
        lever_reach.obst = [float(obst[i][path_[i]]) for i in range(F_)]
    # фаза: от позы — к «кисть выше» — к позе (по кругу, кратчайшим путём)
    n = len(sols)
    b_in, b_out = blend

    def mix(j0, j1, t):
        dj = ((j1 - j0 + N / 2) % N) - N / 2
        return j0 + dj * t

    for i, s_ in enumerate(sols):
        ph = s_["best"]
        if b_in and i < b_in:
            t = i / b_in
            ph = mix(s_["near"], s_["best"], t * t * (3 - 2 * t))
        if b_out and i >= n - b_out:
            t = (n - 1 - i) / b_out
            ph = mix(s_["near"], ph, t * t * (3 - 2 * t))
        q = Quaternion(s_["tdir"], 2 * math.pi * ph / N) @ s_["q0"]
        up = q.to_matrix().to_euler("XYZ", s_["u"])
        a.bone_rot(f"arm_up.{side}", s_["f"], tuple(math.degrees(v_) for v_ in up))
        a.bone_rot(f"arm_lo.{side}", s_["f"], (math.degrees(s_["x"]), math.degrees(s_["l"][1]),
                                               math.degrees(s_["l"][2])))
    for fc in a._fc.values():
        fc.update()
    worst, worst_f = 0.0, None
    for f in frames:
        sc.frame_set(f)
        m = ((weapon.matrix_world @ tip_l) - Vector(target_fn(f))).length
        if m > worst:
            worst, worst_f = m, f
    lever_reach.worst_f = worst_f
    return worst


def pose_tip(a, weapon, frame):
    """Где острие weapon в кадре frame по ключам позы (до lever_reach)."""
    bpy.context.scene.frame_set(frame)
    return (weapon.matrix_world @ weapon_tip_local(weapon)).copy()


def hand_on_shoulder(k, side, a, frames, *, approach=0):
    """После finish() обоих: ладонь k (рука side) — на правом плече a сверху.
    Из точек над плечом (выше, снаружи — от головы, вперёд-назад) на каждом
    кадре берётся та, где рука меньше всего входит в его тело (те же коробки,
    что у check_bodies): с точкой «ось плеча + 17 см» предплечье шло через
    его голову и плечо. approach — за сколько первых кадров рука приходит
    сверху-снаружи (до этого — её поза). → (промах, глубина), м."""
    from mcfilm import fight
    sc = bpy.context.scene
    f_hand = frames[0] + approach

    def cands(f):
        sc.frame_set(f)
        P = a.rig.pose.bones
        j = a.rig.matrix_world @ P["arm_up.R"].head
        out = (j - a.rig.matrix_world @ P["arm_up.L"].head)
        out.z = 0.0
        out.normalize()
        fwd = Vector((-out.y, out.x, 0.0))          # его «вперёд» (правая — по часовой)
        u = max(0.0, (f_hand - f) / max(approach, 1))
        lift = out * (0.28 * u) + Vector((0.0, 0.0, 0.32 * u))
        res = []
        # снаружи от оси плеча на 12–20 см: голова, повёрнутая к ней, углом
        # коробки выходит над плечо на ~35 см от середины
        for z in (0.26, 0.30, 0.34):
            for o in (0.12, 0.16, 0.20):
                for b in (-0.08, -0.03, 0.02):
                    res.append(j + Vector((0.0, 0.0, z)) + out * o + fwd * b + lift)
        return res

    miss, depth, _ = fight.reach_clear(k, side, frames, cands, [a], w_miss=2.0)
    bad = [(f, round(m_, 3), round(d_, 3)) for f, (m_, d_) in fight.reach_clear.per_frame.items()
           if d_ > 0.015 or m_ > 0.04]
    print(f"HAND_ON_SHOULDER {k.rig.name}: кадры с промахом > 4 см или в теле > 1,5 см: {bad[:40]}")
    return miss, depth


BADGE = "props/order_badge.png"
BADGE_PX = 0.011                       # герб 10×12 px → 11×13 см
# герб на груди 1DEX1 — посередине, чуть выше середины груди (оси рига в покое:
# лицом к −Y; грудь — 8×12×4 px, перед на 2 px от оси)
BADGE_ON_CHEST = ((0.0, -0.128, 1.2), (90.0, 0.0, 0.0))


def badge(name):
    from mcfilm import paths
    import os
    return items.build(os.path.join(paths.FILM, BADGE), px=BADGE_PX, grip=(5, 6), obj_name=name)


def local_pt(a, p, frame=None):
    """Точка в осях рига (как в покое: лицом к −Y, левая рука +X) → мир."""
    if frame is not None:
        bpy.context.scene.frame_set(frame)
    return a.rig.matrix_world @ Vector(p)


def step_back(a, f, frm, to, turn, *, base="hold", extra=None, n=16):
    """Два шага назад (не поворачиваясь): правая нога, потом левая."""
    from mcfilm.anim import _add as add
    e = extra or {}
    mid = tuple((x + y) / 2 for x, y in zip(frm, to))
    h = n // 4
    a.place(f, frm, turn)
    a.pose(f, base, extra=e)
    a.pose(f + h, base, extra=add(e, {"leg_up.R": (22, 0, 0), "leg_lo.R": (28, 0, 0)}))
    a.place(f + 2 * h, mid, turn)
    a.pose(f + 2 * h, base, extra=add(e, {"leg_up.R": (12, 0, 0), "leg_up.L": (-8, 0, 0)}))
    a.pose(f + 3 * h, base, extra=add(e, {"leg_up.L": (20, 0, 0), "leg_lo.L": (28, 0, 0)}))
    a.place(f + n, to, turn)
    a.pose(f + n, base, extra=e)
    return f + n


def path(keys):
    """Плавный путь по ключам [(кадр, Vector)] → функция кадр → точка."""
    def at(f):
        for (fa, pa), (fb, pb) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                u = (f - fa) / max(fb - fa, 1)
                u = u * u * (3 - 2 * u)
                return pa.lerp(pb, u)
        return keys[0][1] if f < keys[0][0] else keys[-1][1]
    return at


def free_carry(free, held, frames, keyspans, rest_m, *, blend=6, keep_rot=False):
    """Предмет, который берут откуда-то и кладут обратно (меч со стойки).
    free — свободный объект (без родителя), held — такой же в кулаке
    (items.hold; сам спрятан, служит «где он в руке»). keyspans — [(взял,
    положил)]: вне них free стоит в rest_m, внутри — в кулаке; на краях за
    blend кадров переезжает (рука уже там, где он лежит). keep_rot — предмет не
    крутится вслед за кистью, а висит как висел (меч клинком вниз): никакого
    размаха клинком на переходе. Ключи — каждый кадр."""
    from mathutils import Matrix
    sc = bpy.context.scene
    free.parent = None
    free.rotation_mode = "QUATERNION"
    loc0, q0, s0 = rest_m.decompose()
    held_m = {}
    for f in frames:
        sc.frame_set(f)
        held_m[f] = held.matrix_world.copy()
    for f in frames:
        w = 0.0
        for a, b in keyspans:
            if a <= f <= b:
                w = min(1.0, (f - a) / blend, (b - f) / blend)
                w = w * w * (3 - 2 * w)
        l1, q1, _ = held_m[f].decompose()
        loc = loc0.lerp(l1, w)
        q = q0 if keep_rot else q0.slerp(q1, w)
        free.matrix_world = Matrix.LocRotScale(loc, q, s0)
        free.keyframe_insert("location", frame=f)
        free.keyframe_insert("rotation_quaternion", frame=f)
    held.hide_render = True
    held.hide_viewport = True
    held["grip_free"] = 0
    return free
