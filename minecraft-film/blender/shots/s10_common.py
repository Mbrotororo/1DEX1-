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


def field(F0, F1, names, cuts_at, *, seed, fog=0.012, sun=None, ring=True, egg=True,
          egg_beats=()):
    """Утро на поле. names — буквы камер, cuts_at — кадры склеек (первая — F0).
    Возвращает dict(Z, scene, cams, view, egg, egg_light)."""
    sun = dict(SUN_FIELD, **(sun or {}))
    world.HMOD = S9.crater_hmod
    # поле в низине: туман долины здесь в полную силу (ночью 0,045 — серая
    # стена); утром — лёгкая дымка, как в Легенде на этом же месте (s0: 0,010)
    info = world.build(seed=7, frames=(F0, F1), extra=S9.blast_hole, fog_density=fog)
    Z = info["castle_z"]
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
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
KNEEL = anim.POSES["kneel"]
EGG_HUG = S6.EGG_HUG


# ---------------------------------------------------------------- у кольца
TDIR = -_DIR                                   # куда он смотрит, стоя у яйца (на запад)
RIGHT = Vector((TDIR.y, -TDIR.x, 0.0))         # его правая рука
KNEEL_GAP = 0.86                               # от середины яйца до корня на колене
KNEEL_AT = RING - TDIR * KNEEL_GAP
# поза s10_020 в конце: на колене, яйцо у груди
HOLD_END = dict(EGG_HUG, head=(12, 0, 0), chest=(0, 0, 0))


def kneel_turn():
    return heading(STOP, RING)


def held_egg(a, frame, *, view=None, F1=None, beats=(), seed=0):
    """Яйцо у груди a с кадра frame (как в конце s10_020): объект, свет над
    ним (едет с грудью), искры. → (held, light)."""
    sc = bpy.context.scene
    z = gz(RING.x, RING.y)
    src = props3d.dragon_egg("NewEgg", (RING.x, RING.y, z), scale=EGG_SCALE)
    held = S6.egg_hold(src, a, frame, scale=EGG_SCALE)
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
        return c + r.normalized() * sgn * (w / 2 + 0.06 + gap)
    worst = 0.0
    for side in ("R", "L"):
        worst = max(worst, fight.reach(a, side, frames, lambda f, s=side: pt(f, s),
                                       ease_in=ease_in))
    return worst
