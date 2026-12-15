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
