"""Общее для шотов сцены 2 в комнате яйца (s2_030 … s2_080).

Комната (см. sets.egg_room): середина (0,5; 22,5), пол — верх Z+41, постамент
(обсидиан, блок (0, 22)) — верх Z+42, вокруг кольцо нижних полублоков
(верх Z+41,5). Яйцо стоит на постаменте: низ Z+42, верх Z+43.
Проём лестницы — восток и северо-восток (углы −22,5…90° на r > 4,2):
поднявшись, 1DEX1 выходит на пол на севере, у росписи «клятва».

Хранительница стоит на коленях на южном полублоке кольца (лицом на север, к
яйцу), правая ладонь у яйца. Её фонарь стоит рядом на юго-западном полублоке.
Роспись «луна» — на западной стене, рядом юго-западное окно: в нём луна.
Роспись «избранный» — на южной стене, за спиной Хранительницы.
"""

import bpy

from mcfilm import anim, character, items, look, props3d, sets, world

C = sets.ROOM_C
FLOOR = 41.0                       # над Z
RING = 41.5                        # верх полублоков вокруг постамента
KEEPER_AT = (0.5, 21.47)           # колени на южном полублоке (0, 21)
KEEPER_LANTERN = (-0.5, 21.5)      # фонарь на полублоке (-1, 21)
ARRIVE = (0.05, 27.45)             # первый шаг на пол после лестницы (север)
DEX_STOP = (0.45, 25.6)            # «замер на одной ноге» — лицом к яйцу
EGG_FLOOR = (0.5, 26.4)            # телепорт 1: на пол за спиной 1DEX1 (блок (0, 26))
EGG_SILL = (-4.5, 18.5)            # телепорт 2: подоконник юго-западного окна (верх Z+42)
SW_WINDOW = (-3.9, 18.1)           # середина ниши окна (на уровне глаз — Z+43,3)
EGG_SILL_SE = (5.5, 18.5)          # телепорт 3: подоконник юго-восточного окна (верх Z+42)
AT_MURAL = (-2.6, 21.6)            # Хранительница у росписи «луна» (s2_050 → s2_060)
DEX_UP = (0.5, 25.4)               # где 1DEX1 встал после прыжка (s2_060 → s2_070)
DEX_LANTERN_DOWN = (1.15, 25.5)    # его фонарь стоит на полу (s2_060 …)

# Хранительница: на коленях, правая ладонь у яйца (не касаясь)
KNEEL = {"leg_up.R": (-70, 0, 0), "leg_lo.R": (70, 0, 0),
         "leg_up.L": (0, 0, 0), "leg_lo.L": (90, 0, 0), "drop": 3.95,
         "chest": (6, 0, 0), "head": (4, 0, 0),
         "arm_up.R": (-62, 0, 10), "arm_lo.R": (-26, 0, 0),
         "arm_up.L": (-14, 0, 4), "arm_lo.L": (-40, 0, 0)}
# палец к губам (правая рука; ладонь от яйца убрана)
HUSH = {**KNEEL, "arm_up.R": (-58, 0, 22), "arm_lo.R": (-118, 0, 0), "head": (-2, 0, 0)}
# на яйцо — потом на своё ухо
POINT_EGG = {**KNEEL, "arm_up.R": (-70, 0, 4), "arm_lo.R": (-6, 0, 0)}
TO_EAR = {**KNEEL, "arm_up.R": (-40, 0, -58), "arm_lo.R": (-118, 0, 0), "head": (0, 0, -10)}


def build_room(F0, F1, *, camera=None, beats=(), aura_rate=5.0, keeper=True,
               dex=True, dex_lantern=True, keeper_lantern=True):
    """Мир, комната, яйцо, луна; Хранительница и 1DEX1 (Anim) с фонарями.
    Возвращает dict(Z, room, keeper, dex, dex_lantern, keeper_lantern, tongue)."""
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    out = {"Z": Z}
    out["room"] = sets.egg_room(Z, (F0, F1), camera=camera, beats=beats, aura_rate=aura_rate)
    if keeper:
        kch = character.build("Keeper", "skins/15_hranitelnica.png")
        k = anim.Anim(kch)
        k.place(F0, (*KEEPER_AT, Z + RING), turn=180)
        k.pose(F0, KNEEL)
        k.face(F0, lids=1.0, brows=0, mouth=0.0)
        out["keeper"] = k
        if keeper_lantern:
            kl = props3d.lantern("KeeperLantern")
            props3d.hold_lantern(kch, kl, "L")
            props3d.lantern_rest(kl, (KEEPER_LANTERN[0], KEEPER_LANTERN[1],
                                      Z + RING + 11 / 16 * props3d.LANTERN_SCALE))
            out["keeper_lantern"] = kl
    if dex:
        dch = character.build("1DEX1", "skins/10_1dex1.png")
        out["tongue"] = character.tongue(dch)
        axe = items.build("diamond_axe", obj_name="Axe_back")
        items.on_back(dch, axe, "axe")
        d = anim.Anim(dch)
        out["dex"] = d
        if dex_lantern:
            dl = props3d.lantern("Lantern")
            props3d.hold_lantern(dch, dl, "L")
            out["dex_lantern"] = dl
    return out


def night_look(F0, F1, Z, *, moon_light=1.6, fill=1.0):
    """Ночь в комнате: лунный свет из юго-западного окна, холодная гамма."""
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("night", **sets.MOON_DIR)
    look.sun("night", power=moon_light, **sets.MOON_DIR)
    # смотрим из комнаты прямо на луну: рассеяние лунного света вперёд в дымке
    # долины заливает окно белёсым и съедает диск луны — в дымке луна светит слабо
    for n in ("Sun", "Sun_Rim"):
        ob = bpy.data.objects.get(n)
        if ob is not None:
            ob.data.volume_factor = 0.12
    look.compositor(grade="neutral", bloom=0.8, vignette=0.42)
    return sc


def cuts(cams):
    sc = bpy.context.scene
    for fr, cam in cams:
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = cams[0][1]
