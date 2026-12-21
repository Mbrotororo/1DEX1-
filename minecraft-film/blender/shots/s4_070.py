"""s4_070 · Тревога (8 с = 192 кадра). Конец сцены 4.

1DEX1 бьёт в колокол ещё раз — замок просыпается: вдоль стены по очереди
загораются факелы и фонари, рыцари бегут по стене и на бегу надевают шлемы,
Шеф высовывается из окна раздачи с окороком: что там?

Камеры: A — из двора на стену: колокол качается, факелы бегут огнём по
зубцам; B — на дорожке: рыцари пробегают мимо, надевая шлемы;
C — Шеф в окне кухни.
"""

import os

from mcfilm import anim, character, items, look, paths, props3d, sets, sfx, villains as V

from shots import s4_common as S4
from shots.s4_050 import CRENEL

F0, F1 = 1, 192
T_RING = 8
T_TORCH = 20
T_CUT_B = 74
T_CUT_C = 140
KNIGHT_SKINS = ["steve", "kai", "noor"]


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK
    body, _br = S4.bell(Z)
    lay = items.build("wooden_sword", obj_name="Squire_sword_behind")
    S4.lie(lay, (31.85, -34.85, top), yaw=135)          # как в s4_040…060

    # --- Белый так и стоит у бойницы (s4_060): глаза на лесу, на рыцарей —
    # короткий взгляд через плечо ---
    fdx, fdy = S4.FOREST[0] - CRENEL[0], S4.FOREST[1] - CRENEL[1]
    to_forest = anim.Anim.heading(fdx, fdy)
    to_forest = 180.0 + (((to_forest - 180.0) + 180) % 360 - 180)
    w = S4.white(Z)
    w.place(F0, (CRENEL[0], CRENEL[1], top), turn=to_forest)
    still = {"head": (10, -6, 0), "chest": (6, 0, 0)}
    w.pose(F0, "idle", extra=still)
    w.pose(T_CUT_B + 34, "idle", extra=still)
    w.pose(T_CUT_B + 42, "idle", extra={"head": (2, 46, 0), "chest": (4, 8, 0)},
           easing="EASE_OUT")
    w.pose(T_CUT_B + 60, "idle", extra={"head": (2, 46, 0), "chest": (4, 8, 0)})
    w.pose(T_CUT_B + 70, "idle", extra=still, easing="EASE_IN_OUT")
    w.face(F0, brows="angry")
    w.lids(F0, 0.42)
    w.life(F0, F1, seed=470, amount=0.2, blinks=True, gaze=False)
    w.finish()

    # --- 1DEX1 у колокола: бьёт ещё раз, оборачивается к замку ---
    d = S4.dex(Z, pie=False)
    at = (S4.BELL[0] - 0.62, S4.BELL[1], top)
    d.place(F0, at, turn=90.0)
    d.pose(F0, "idle", extra={"head": (-20, 0, 0), "arm_up.R": (-60, 0, -20)})
    hit = {"arm_up.R": (-150, 0, -10), "arm_lo.R": (-12, 0, 0), "head": (-22, 0, 0),
           "chest": (-6, 0, 0)}
    d.pose(T_RING - 5, "idle", extra={"arm_up.R": (-120, 0, -30), "arm_lo.R": (-70, 0, 0),
                                      "head": (-20, 0, 0)}, easing="EASE_OUT")
    d.pose(T_RING, "idle", extra=hit, easing="EASE_OUT")
    d.pose(T_RING + 14, "idle", extra={"head": (-10, -30, 0)}, easing="EASE_IN_OUT")
    d.place(T_RING + 16, turn=90.0)
    d.place(T_RING + 30, turn=180.0)                        # смотрит во двор
    d.pose(T_RING + 30, "idle", extra={"head": (16, 0, 0)}, easing="EASE_IN_OUT")
    d.face(T_RING + 30, brows="up", mouth=0.3)
    d.life(F0, F1, seed=470, amount=0.3, blinks=True, gaze=False)
    d.finish()
    props3d.bell_ring(body, T_RING, swings=6, amp=40.0, period=12)

    # --- факелы на зубцах и фонари замка по очереди ---
    S4.wall_torches(Z, T_TORCH)
    S4.castle_lights(T_TORCH + 4, step=2, order_from=(S4.BELL[0], S4.BELL[1]))

    # --- рыцари бегут по стене на восток и на бегу надевают шлемы ---
    # гуськом по середине дорожки (у зубцов руки уходили в кладку) и встают
    # за Белым: x 32,2 / 30,9 / 29,6; меч на полу южнее (y < -34,74)
    armor = {"chest": "iron", "legs": "iron", "boots": "iron"}
    for i, sk in enumerate(KNIGHT_SKINS):
        ch = character.build(f"WallKnight_{i}", os.path.join(paths.DEFAULT_SKINS, "wide",
                                                             f"{sk}.png"), armor=armor)
        items.hold(ch, items.build("iron_sword", obj_name=f"WallKnight_{i}_w"), "R")
        a = anim.Anim(ch)
        y = -34.3
        x0 = 19.5 - i * 1.6
        a.place(F0, (x0, y, top), turn=90.0)
        a.pose(F0, "hold")
        t0 = T_CUT_B - 26 + i * 6
        a.place(t0 - 1, (x0, y, top), turn=90.0)
        t = a.walk(t0, [(x0, y, top), (32.2 - i * 1.3, y, top)], speed=4.6, ease=0.2)
        # надевает: левая рука вскидывает шлем на голову на бегу
        T_ON = t0 + 30
        a.pose(T_ON - 8, "hold", extra={"arm_up.L": (-60, 0, 20), "arm_lo.L": (-80, 0, 0)},
               reset=False)
        a.pose(T_ON, "hold", extra={"arm_up.L": (-158, 0, -6), "arm_lo.L": (-64, 0, 0),
                                    "head": (10, 0, 0)}, reset=False, easing="EASE_OUT")
        a.pose(T_ON + 8, "hold", extra={"arm_up.L": (-20, 0, 6), "arm_lo.L": (-40, 0, 0)},
               reset=False, easing="EASE_IN")
        a.pose(t, "hold", easing="EASE_IN_OUT")
        a.life(F0, F1, seed=471 + i, amount=0.25, blinks=False)
        a.finish()
        helm = S4.iron_helmet(ch)
        V.put_on(ch, helm, T_ON, side="L")
        sfx.at(T_ON, "item/armor/equip_iron", obj=a.rig, vol=0.6)

    # --- Шеф в окне раздачи: окорок у груди, озирается ---
    sets.kitchen_props(Z)
    chef = character.build("Chef", "skins/04_shef.png")
    items.hold(chef, items.build("cooked_porkchop", obj_name="Ham"), "R", tilt=60)
    c = anim.Anim(chef)
    c.place(F0, (34.5, 9.75, Z), turn=0)
    c.pose(F0, "idle")
    lean = {"chest": (24, 0, 0), "head": (-26, 0, 0),
            "arm_up.L": (-95, 0, 10), "arm_lo.L": (-32, 0, 0),
            "arm_up.R": (-75, 0, 12), "arm_lo.R": (-70, 0, 0)}
    c.place(T_CUT_C - 2, (34.5, 9.75, Z))
    c.place(T_CUT_C + 8, (34.5, 9.35, Z))
    c.pose(T_CUT_C - 2, {"arm_up.L": (-40, 0, 10), "arm_lo.L": (-95, 0, 0),
                         "arm_up.R": (-40, 0, -10), "arm_lo.R": (-95, 0, 0)}, reset=False)
    c.pose(T_CUT_C + 8, lean, easing="EASE_OUT")
    c.pose(T_CUT_C + 22, dict(lean, head=(-30, 30, 0)), easing="EASE_IN_OUT")
    c.pose(T_CUT_C + 36, dict(lean, head=(-30, -28, 0)), easing="EASE_IN_OUT")
    c.pose(F1, dict(lean, head=(-40, 0, 0)), easing="EASE_IN_OUT")       # вверх, на колокол
    c.face(T_CUT_C + 8, brows="up", mouth=0.5)
    c.face(F1 - 10, brows="angry", mouth=0.3)
    c.life(F0, F1, seed=479, amount=0.3, blinks=False)
    c.finish()
    # тёплый свет фонаря над окном раздачи: белый скин Шефа под ночным небом
    # выходил голубым пятном
    look.point("ChefLantern", (34.5, 8.5, Z + 2.6), color=(1.0, 0.68, 0.42), power=75.0,
               radius=0.25)

    # --- камеры ---
    camA = S4.camera("CamA", 24)
    look.camera_move(camA, [
        (F0, (23.5, -13.5, Z + 12.0), (36.0, -34.6, top + 1.8), 40),
        (T_CUT_B, (24.0, -14.2, Z + 12.3), (33.0, -34.6, top + 1.3), 42),
    ], ease="EASE_IN_OUT", shake=0.015, seed=470)
    camB = S4.camera("CamB", 28)
    look.camera_move(camB, [
        # с северного края дорожки: Белый слева у бойницы, рыцари бегут на нас
        # правее него (по оси дорожки он закрывал их собой)
        (T_CUT_B, (37.0, -33.3, top + 1.7), (27.0, -34.4, top + 1.1), 30),
        (T_CUT_C, (37.25, -33.3, top + 1.75), (28.5, -34.4, top + 1.05), 30),
    ], ease="EASE_IN_OUT", shake=0.02, seed=471)
    camC = S4.camera("CamC", 30)
    look.camera_move(camC, [
        (T_CUT_C, (34.9, 5.5, Z + 1.45), (34.5, 8.8, Z + 1.6), 32),
        (F1, (34.8, 5.9, Z + 1.47), (34.5, 8.8, Z + 1.7), 36),
    ], ease="EASE_IN_OUT", shake=0.015, seed=472)
    S4.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    return dict(frames=(F0, F1))
