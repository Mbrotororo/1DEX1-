"""Общие «декорации с актёрами», которые повторяются в нескольких шотах:
рыцари на тренировочном дворе, Сэр Грей, Командор.

    from mcfilm import sets
    cast = sets.training_yard(Z, mode="spar", frames=(1, 192))
    cast["grey"].walk(...)          # anim.Anim — дальше шот ведёт их сам
"""

import os
import random

from . import anim, character, cloth, items, paths

IRON = {"helmet": "iron", "chest": "iron", "legs": "iron", "boots": "iron"}
NETHERITE = {"chest": "netherite", "legs": "netherite", "boots": "netherite"}
KNIGHT_SKINS = ["kai", "efe", "noor", "steve", "zuri", "ari", "makena", "sunny"]

# пары для фехтования (x, y) и место в строю (x, y) — на тренировочном дворе
PAIRS = [((-13.0, -13.0), (-10.8, -13.0)), ((-5.5, -20.0), (-5.5, -17.8)),
         ((7.0, -15.5), (9.2, -15.5)), ((14.0, -21.0), (14.0, -18.8))]
LINE_Y = -14.0
LINE_X = [-9.0 + 1.6 * i for i in range(8)]          # строй лицом на юг, к Грею
GREY_SPOT = (-2.0, LINE_Y - 3.4)                     # Грей перед строем (лицом на север)
DEX_SPOT = (LINE_X[-1] + 1.6, LINE_Y)                # место 1DEX1 — восточный край строя
STAND = (-9.0, 7.6)                                  # трибуна Командора
# Солнце над южной стеной: стоит достаточно высоко (elev 36), чтобы тень стены
# (15 блоков) не доставала до строя. Строй стоит лицом к солнцу — лица освещены.
YARD_SUN = dict(elev=36, azim=130)


def knight(name, skin, armor=IRON, weapon="iron_sword"):
    ch = character.build(name, os.path.join(paths.DEFAULT_SKINS, "wide", f"{skin}.png"),
                         armor=armor)
    if weapon:
        items.hold(ch, items.build(weapon, obj_name=f"{name}_w"), "R")
    return ch


def spar(a, b, f0, f1, seed):
    """Пара фехтует: по очереди удар — блок, мелкие шаги."""
    rnd = random.Random(seed)
    f = f0 + rnd.randint(0, 10)
    a.pose(f0, "guard")
    b.pose(f0, "guard")
    turn = 0
    while f < f1 - 16:
        atk, dfn = (a, b) if turn % 2 == 0 else (b, a)
        kind = rnd.choice(["slash", "slash", "chop", "thrust"])
        end = atk.swing(f, kind, base="guard", speed=rnd.uniform(0.9, 1.2))
        dfn.pose(f + 3, "guard", extra={"chest": (-8, 0, 0), "arm_up.R": (-30, 0, 0),
                                          "arm_lo.R": (-25, 0, 0)})
        dfn.pose(end + 2, "guard")
        atk.pose(end + 4, "guard")
        f = end + rnd.randint(6, 12)
        turn += 1


def training_yard(Z, mode="spar", frames=(1, 240), seed=0):
    """Рыцари на дворе. mode="spar" — фехтуют парами, "line" — стоят в строю
    (лицом на юг, к Грею). Возвращает {"knights": [Anim], "grey": Anim,
    "commander": Anim}; ключи шот добавляет сам, life() уже наложен."""
    f0, f1 = frames
    knights = []
    if mode == "spar":
        for i, (p, q) in enumerate(PAIRS):
            sa, sb = KNIGHT_SKINS[2 * i], KNIGHT_SKINS[2 * i + 1]
            a = anim.Anim(knight(f"K{i}a", sa))
            b = anim.Anim(knight(f"K{i}b", sb))
            a.place(f0, (*p, Z), turn=anim.Anim.heading(q[0] - p[0], q[1] - p[1]))
            b.place(f0, (*q, Z), turn=anim.Anim.heading(p[0] - q[0], p[1] - q[1]))
            spar(a, b, f0, f1, seed=60 + i + seed)
            knights += [a, b]
    else:
        for i, x in enumerate(LINE_X):
            k = anim.Anim(knight(f"K{i}", KNIGHT_SKINS[i]))
            k.place(f0, (x, LINE_Y, Z), turn=0)
            k.pose(f0, "hold")
            knights.append(k)
    for i, k in enumerate(knights):
        k.life(f0, f1, seed=600 + i + seed, amount=0.5, blinks=False)

    grey = character.build("SirGrey", "skins/12_ser_grey.png")
    items.hold(grey, items.build("netherite_spear_in_hand", px=0.05, obj_name="Grey_spear"),
               "R", tilt=80)
    items.hold_shield(grey, items.shield("Grey_shield"))
    g = anim.Anim(grey)

    cmd = knight("Commander", "alex", armor=NETHERITE, weapon=None)
    cloth.cape(cmd, wind=0.8, seed=5)
    c = anim.Anim(cmd)
    c.place(f0, (*STAND, Z + 2.0), turn=-8)
    c.pose(f0, "hands_on_hips")
    c.face(f0, brows="angry")
    return {"knights": knights, "grey": g, "commander": c}


# Грей носит копьё вертикально, щит на левой руке
GREY_CARRY = {"arm_up.R": (-14, 0, -4), "arm_lo.R": (-40, 0, 0),
              "arm_up.L": (-10, 0, 6), "arm_lo.L": (-30, 0, 0)}

# Поединок (s1_090): правая рука свободна — Грею хватает одного щита
GREY_DUEL = {"chest": (4, -6, 0), "head": (-2, 6, 0),
             "arm_up.R": (4, 0, -6), "arm_lo.R": (-10, 0, 0),
             "arm_up.L": (-45, 0, -12), "arm_lo.L": (-105, 0, 0),
             "leg_up.R": (-10, 0, -4), "leg_lo.R": (14, 0, 0),
             "leg_up.L": (8, 0, 4), "leg_lo.L": (10, 0, 0), "drop": 0.6}
GREY_BLOCK = {"arm_up.L": (-78, 0, -14), "arm_lo.L": (-98, 0, 0), "head": (6, 6, 0)}
GREY_BASH = dict(GREY_DUEL, **{"chest": (16, -22, 0), "head": (-10, 20, 0),
                               "arm_up.L": (-72, 0, -16), "arm_lo.L": (-92, 0, 0),
                               "leg_up.R": (18, 0, 0), "leg_lo.R": (8, 0, 0),
                               "leg_up.L": (-34, 0, 0), "leg_lo.L": (30, 0, 0), "drop": 1.4})
GREY_LIMBO = dict(GREY_DUEL, **{"chest": (-38, 0, 0), "head": (-20, 0, 0),
                                "leg_up.R": (-20, 0, 0), "leg_lo.R": (50, 0, 0),
                                "leg_up.L": (-20, 0, 0), "leg_lo.L": (50, 0, 0), "drop": 3.0})


# стойка мечей оруженосцев (castle.py): столбы x 10 и 12, перекладина x 10..12,
# y -29 (северная грань y = -28), верх перекладины — Z + 1.5; мечи — на северной
RACK_X = (10.6, 11.5, 12.4)
RACK_Y = -27.92


def rack_sword_matrix(sword, Z, x):
    """Где висит деревянный меч на стойке: рукоять над перекладиной, клинок вниз."""
    from mathutils import Matrix, Vector
    vs = [v.co for v in sword.data.vertices]
    tip = max(vs, key=lambda v: v.x * v.x + v.y * v.y)
    b = Vector((tip.x, tip.y, 0)).normalized()          # к острию, в осях спрайта
    n = Vector((0, 0, 1))
    src = Matrix((b, n.cross(b), n)).transposed()
    d = Vector((0.0, 0.1, -1.0)).normalized()           # клинок вниз, чуть от стойки
    N = Vector((0, 1, 0))
    N = (N - d * N.dot(d)).normalized()                 # плашмя к северу
    dst = Matrix((d, N.cross(d), N)).transposed()
    return Matrix.Translation(Vector((x, RACK_Y, Z + 1.64))) @ (dst @ src.transposed()).to_4x4()


def rack_swords(Z, n=3):
    """Деревянные мечи на стойке; возвращает объекты слева направо (с запада)."""
    out = []
    for i, x in enumerate(RACK_X[:n]):
        sw = items.build("wooden_sword", obj_name=f"Rack_sword_{i}")
        sw.matrix_world = rack_sword_matrix(sw, Z, x)
        out.append(sw)
    return out


# --- кухня (castle.kitchen_interior): x 24..38, y 8..20, пол = Z ---
KITCHEN_WINDOW = (33, 36)          # проём окна раздачи по x (южная стена y = 8)
KITCHEN_SILL_Z = 1.0               # верх подоконника над Z
KITCHEN_HOOKS = ((26, 15), (27, 16), (36, 12))   # крюки с окороками (цепь z0+5)


def _lay(ob, x, y, z, yaw=0.0, px=None):
    """Предмет лежит плашмя (спрайт в плоскости XY), центр в (x, y), низ на z."""
    import math
    t = 0.75 * (px or items.ITEM_PX)
    ob.location = (x, y, z + t)
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    return ob


def kitchen_props(Z, seed=5):
    """Еда на столах и окорока на крюках. Возвращает {"hams": [...], "food": [...]}."""
    import math
    from . import blocks
    rng = random.Random(seed)
    food = []
    table_z = Z + 1.0                                   # стол — верхние полублоки
    for name, (x, y), yaw in (("bread", (29.4, 14.55), 20), ("apple", (29.85, 14.3), -10),
                              ("apple", (30.05, 14.65), 35), ("cooked_chicken", (30.6, 14.45), 75),
                              ("carrot", (30.85, 14.15), -40)):
        food.append(_lay(items.build(name, grip=(8, 8), obj_name=f"K_{name}"), x, y, table_z, yaw))
    # торт — на восточном краю стола: в крупном плане Шефа (из окна) он не «сидит» на плече
    cake = blocks.prop("K_cake", "cake", (1, 1, 0), (15, 15, 8))
    cake.location = (31.55, 14.55, table_z + 0.25)
    cake.rotation_euler = (0, 0, math.radians(8))
    food.append(cake)
    for name, (x, y), yaw in (("cooked_beef", (33.45, 19.5), 15), ("potato", (34.2, 19.35), 60),
                              ("potato", (34.45, 19.6), -20), ("carrot", (35.3, 19.45), 100),
                              ("bowl", (35.7, 19.6), 0)):
        food.append(_lay(items.build(name, grip=(8, 8), obj_name=f"K_{name}"), x, y, table_z, yaw))
    hams = []
    for i, (x, y) in enumerate(KITCHEN_HOOKS):
        h = items.build("cooked_porkchop", grip=(8, 3), px=items.ITEM_PX * 1.25,
                        obj_name=f"K_ham_{i}")
        h.location = (x + 0.5, y + 0.5, Z + 5.02)
        h.rotation_euler = (math.radians(90), 0, math.radians(rng.uniform(0, 180)))
        hams.append(h)
    return {"hams": hams, "food": food}
