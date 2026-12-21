"""s3_020 · АГЕНТ (10 с = 240 кадров).

Агент раскатывает на пне карту замка и прибивает её болтом из арбалета.
Карта без букв: стены, ворота, двор, башня, яйцо на вершине. Агент ведёт
углём стрелку от ворот через двор к башне и обводит яйцо кружком; на стенах
— железные фишки. Стоп-кадр в его цвет.
"""

import math

import bpy

from mcfilm import items, look, sfx, villains as V

from shots import s0_common as S0
from shots import s3_common as S3

F0, F1 = 1, 240
T_UNROLL = (18, 36)
T_SHOT = 74            # выстрел болтом
T_ARROW = 132          # стрелка готова
T_CIRCLE = 170         # кружок и фишки
T_FREEZE = 206


def build():
    S3.camp((F0, F1))
    S3.bench()
    present = []                       # он первый
    cast = S3.crowd((F0, F1), present, seed=20, finish=False)
    for a in cast.values():
        a.finish()

    dx, dy = S3.SPOTS["agent"]
    ag = V.build("agent", loc=S3.at(dx, dy), turn=90, frame=F0)
    ag.pose(F0, "idle", extra={"head": (16, 0, 0)})
    # Пень (верх Z+1) в 0,35 м перед ним: руки к карте и от неё идут
    # согнутыми у груди (прямая рука снизу прошла бы через бок пня), над
    # картой — наклон 30° и рука вперёд: кулак 0,6 м вперёд и 1,16–1,24 м над
    # землёй, низ кулака над картой (подобрано перебором поз; правая рука —
    # южнее пня, ей сгибаться не нужно)
    def fold(chest=10):
        p = {"chest": (chest, 0, 0), "head": (16, 0, 0),
             "arm_up.L": (-20, 0, 0), "arm_lo.L": (-130, 0, 0)}
        return p
    # раскатывает карту обеими руками
    roll = {"chest": (30, 0, 0), "head": (20, 0, 0),
            "arm_up.R": (-106, 0, 8), "arm_lo.R": (-6, 0, 0),
            "arm_up.L": (-106, 0, -8), "arm_lo.L": (-6, 0, 0)}
    ag.pose(T_UNROLL[0] - 14, fold(), easing="EASE_IN_OUT")     # правая — южнее пня
    ag.pose(T_UNROLL[0] - 6, roll)
    ag.pose(T_UNROLL[1], dict(roll, **{"arm_up.R": (-110, 0, -14), "arm_up.L": (-110, 0, 14)}))
    # арбалет вниз, в угол карты
    aim = {"chest": (10, 0, 0), "head": (24, 0, 0),
           "arm_up.R": (-52, 0, 4), "arm_lo.R": (-4, 0, 0),
           # левая так и держит карту (кулак над ней): опустить её к бедру —
           # значит провести через бок пня
           "arm_up.L": (-86, 0, -4), "arm_lo.L": (-6, 0, 0)}
    ag.pose(T_SHOT - 16, aim)
    ag.pose(T_SHOT, aim)
    ag.pose(T_SHOT + 3, dict(aim, **{"arm_up.R": (-60, 0, 4)}))       # отдача
    ag.pose(T_SHOT + 12, aim)
    # рисует углём (левой рукой ведёт по карте): стрелка, потом кружок
    draw = {"chest": (30, 0, 0), "head": (24, 0, 0),
            "arm_up.R": (-14, 0, -6), "arm_lo.R": (-10, 0, 0)}
    last = T_SHOT + 24
    for k, fr in enumerate(range(T_SHOT + 24, T_CIRCLE + 2, 8)):
        sway = 8 if k % 2 else -8
        reach = -110 - (k % 3) * 4                   # кулак по карте: 1,2–1,28 м
        ag.pose(fr, dict(draw, **{"arm_up.L": (reach, 0, -6 + sway), "arm_lo.L": (-6, 0, 0)}),
                easing="EASE_IN_OUT")
        last = fr
    # рука от карты — локтем назад, согнутой (не вниз через бок пня)
    ag.pose(last + 5, dict(draw, **{"chest": (18, 0, 0), "arm_up.L": (-128, 0, 0),
                                    "arm_lo.L": (-60, 0, 0)}), easing="EASE_OUT")      # вверх
    ag.pose(last + 11, dict(draw, **{"chest": (10, 0, 0), "arm_up.L": (20, 0, 0),
                                     "arm_lo.L": (-120, 0, 0)}), easing="EASE_IN_OUT")
    # выпрямился, смотрит на план — и застыл
    ag.pose(T_FREEZE - 12, "idle", extra={"head": (14, -10, 0), "chest": (2, 0, 0),
                                           "arm_up.R": (-14, 0, 0), "arm_lo.R": (-30, 0, 0)})
    S3.hold_still(ag, T_FREEZE, 14)
    ag.life(F0, T_FREEZE - 2, seed=21, amount=0.3, blinks=True, gaze=False)
    ag.finish()

    # карта: свёрнута → раскатана; рисунок меняется по ходу
    maps = {}
    for nm, img, f_on, f_off in (("Map0", "map_castle.png", F0, T_ARROW - 1),
                                 ("Map1", "map_castle_arrow.png", T_ARROW, T_CIRCLE - 1),
                                 ("Map2", "map_castle_plan.png", T_CIRCLE, F1)):
        m = S3.map_prop(nm, img)
        S0.show(m, f_on, f_off, tree=False)
        maps[nm] = m
    m0 = maps["Map0"]
    m0.scale = (0.06, 1.0, 1.0)
    m0.keyframe_insert("scale", frame=T_UNROLL[0])
    m0.scale = (1.0, 1.0, 1.0)
    m0.keyframe_insert("scale", frame=T_UNROLL[1])
    sfx.at(T_UNROLL[0], "synth/whoosh", pos=S3.stump_top(), vol=0.25, pitch=1.6)

    # болт в северо-западном углу карты
    cx, cy, cz = S3.stump_top()
    bolt = items.build("arrow", obj_name="Bolt", px=0.035)
    bolt.rotation_mode = "ZYX"
    bolt.rotation_euler = (0.0, math.radians(100), math.radians(-45))
    bolt.location = (cx - 0.5, cy + 0.36, cz + 0.34)
    bolt["grip_free"] = 0
    S0.show(bolt, T_SHOT + 1, F1, tree=False)
    sfx.at(T_SHOT, "item/crossbow/shoot1", obj=ag.rig, vol=0.8)
    sfx.at(T_SHOT + 1, "random/bowhit1", pos=(cx - 0.5, cy + 0.36, cz), vol=0.7)
    for fr in range(T_SHOT + 26, T_CIRCLE, 16):
        sfx.at(fr, "step/gravel1", pos=(cx, cy, cz), vol=0.18, pitch=1.6)   # уголь шуршит

    cam = look.camera("Cam", lens=30)
    cam.data.clip_end = 1500
    view = look.view_proxy([(F0, cam)])
    _ = view
    ax, ay, az = S3.at(dx, dy)
    S3.camera_move(cam, [
        # средний: Агент у пня, за ним огонь
        (F0, (cx + 2.4, cy + 2.6, cz + 0.9), (ax + 0.3, ay, az + 1.0), 30),
        (T_SHOT - 10, (cx + 2.0, cy + 2.1, cz + 0.8), (cx - 0.3, cy, cz + 0.4), 32),
        # над плечом — карта сверху
        (T_SHOT + 30, (cx + 0.9, cy + 0.6, cz + 1.6), (cx - 0.05, cy, cz), 30),
        (T_CIRCLE + 8, (cx + 0.7, cy + 0.35, cz + 1.45), (cx - 0.05, cy + 0.02, cz), 30),
        # отъезд: он смотрит на план
        (T_FREEZE - 8, (cx + 2.2, cy + 1.9, cz + 0.7), (ax + 0.2, ay, az + 1.2), 32),
        (F1, (cx + 2.3, cy + 2.0, cz + 0.7), (ax + 0.2, ay, az + 1.2), 32),
    ], ease="EASE_IN_OUT", shake=0.008, seed=20)
    S3.freeze_tint(T_FREEZE, V.COLOR["agent"])
    _ = bpy
    return dict(frames=(F0, F1))
