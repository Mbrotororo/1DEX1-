"""s4_050 · Глаза в лесу (10 с = 240 кадров).

Белый перестаёт жевать. Глаза сужаются. Медленно встаёт, отходит к
бойнице между зубцами и поворачивается к лесу. Под красной луной в лесу
загораются и движутся десятки глаз. 1DEX1 с пирогом смотрит на него снизу.

Камеры: A — со двора на Белого: перестал жевать, встаёт; B — из-за его
плеча в бойницу: долина, лес, луна; C — длинный объектив: глаза в лесу;
D — снаружи стены: лицо Белого в бойнице, красный свет луны.
"""

import math
import os

from mcfilm import anim, items, look, particles, paths, props3d, sfx

from shots import s4_common as S4

F0, F1 = 1, 240
T_STOP = 30
T_UP = 60
T_WALK = 88
T_CUT_B = 136            # к этому кадру он уже в бойнице: камера B — над его плечом
T_CUT_C = 160
T_CUT_D = 204
# бойница x 33..34 (зубцы на чётных x, парапет y -36..-35). Белый стоит
# в 0,4 м перед ней, на дорожке: ближе руки (хват за плечо, жест на колокол
# в s4_060) уходили в соседние зубцы
CRENEL = (33.5, -34.6)


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK
    pie_png = os.path.join(paths.FILM, "props", "pumpkin_pie_bitten2.png")
    lay = items.build("wooden_sword", obj_name="Squire_sword_behind")
    S4.lie(lay, (31.85, -34.85, top), yaw=135)       # лезвие на запад, мимо его пути

    # --- Белый ---
    w = S4.white(Z)
    S4.seat(w, F0, S4.WHITE_X, Z, extra={"head": (-6, 4, 0)})
    for k, fr in enumerate(range(F0, T_STOP, 8)):
        w.face(fr, mouth=0.18 if k % 2 == 0 else 0.03)
    w.face(T_STOP, mouth=0.0, brows="down")
    w.lids(T_STOP + 8, 0.42)                                   # глаза сужаются
    w.pose(T_STOP + 6, S4.SIT, extra={"head": (-8, 2, 0)})
    w.pose(T_UP - 6, S4.SIT, extra={"head": (-6, 30, 0), "chest": (0, 10, 0)},
           easing="EASE_IN_OUT")                                # ухо к лесу (через плечо)
    # встаёт: присед на дорожке → во весь рост
    w.place(T_UP, (S4.WHITE_X, S4.SIT_Y, S4.sit_z(Z)), turn=180.0)
    # встаёт как человек: упёрся руками, приподнял таз — ступни поднялись выше
    # края, перед ним — и только потом подтянул ноги на дорожку (из сидя сразу
    # в присед голени шли сквозь край дорожки до 12 см)
    w.place(T_UP + 5, (S4.WHITE_X, S4.SIT_Y, S4.sit_z(Z) + 0.32), turn=180.0)
    w.pose(T_UP + 5, S4.SIT, extra={"head": (-12, 24, 0), "chest": (14, 0, 0),
                                    "arm_up.R": (-4, 0, -12), "arm_lo.R": (0, 0, 0),
                                    "arm_up.L": (-4, 0, 12), "arm_lo.L": (0, 0, 0)},
           easing="EASE_OUT")
    w.pose(T_UP + 10, "crouch", extra={"head": (-20, 20, 0)}, easing="EASE_IN_OUT")
    # присед у самого края: голени уходят из-за края вверх, а не сквозь кладку
    w.place(T_UP + 10, (S4.WHITE_X, -33.30, top))
    w.pose(T_UP + 26, "idle", extra={"head": (-4, 34, 0)}, easing="EASE_OUT")
    sfx.at(T_UP + 8, "step/stone2", obj=w.rig, vol=0.5)
    # к бойнице, лицом к лесу
    fdx, fdy = S4.FOREST[0] - CRENEL[0], S4.FOREST[1] - CRENEL[1]
    to_forest = anim.Anim.heading(fdx, fdy)
    to_forest = 180.0 + (((to_forest - 180.0) + 180) % 360 - 180)
    w.place(T_WALK - 2, turn=180.0)
    # в обход своего лука (лежит справа от него), к бойнице — прямо, не наискось
    # мимо зубца (шёл по луку, рукой задевал зубец)
    t = w.walk(T_WALK, [(S4.WHITE_X, -33.30, top), (32.2, -34.35, top), (CRENEL[0] - 0.15, -34.45, top),
                        (CRENEL[0], CRENEL[1], top)], speed=2.0, ease=0.4)
    print("s4_050: at crenel", t)
    w.place(t, turn=w._turn)
    w.place(t + 14, turn=to_forest)
    w.pose(t + 14, "idle", extra={"head": (6, 0, 0)}, easing="EASE_IN_OUT")
    w.pose(F1, "idle", extra={"head": (8, -4, 0), "chest": (4, 0, 0)}, easing="EASE_IN_OUT")
    w.face(t + 16, brows="angry")
    w.life(F0, F1, seed=450, amount=0.25, blinks=False, gaze=False)
    w.finish()

    # --- 1DEX1 с пирогом: жуёт, смотрит на Белого ---
    d = S4.dex(Z)
    S4.seat(d, F0, S4.DEX_X, Z, extra=dict(S4.HOLD_PIE, head=(0, 28, 0)))
    for k, fr in enumerate(range(F0, T_UP + 20, 6)):
        d.face(fr, mouth=0.3 if k % 2 == 0 else 0.08)
    d.pose(T_UP + 16, S4.SIT, extra=dict(S4.HOLD_PIE, head=(-26, 40, 0)), easing="EASE_IN_OUT")
    d.face(T_UP + 20, brows="up", mouth=0.2)
    d.pose(T_WALK + 30, S4.SIT, extra=dict(S4.HOLD_PIE, head=(-24, 70, 0), chest=(0, 20, 0)),
           easing="EASE_IN_OUT")
    d.life(F0, F1, seed=451, amount=0.3, blinks=True, gaze=False)
    d.finish()

    # --- глаза в лесу ---
    pts = S4.forest_points(Z, n=40, seed=5, spread=(16.0, 10.0))
    props3d.forest_eyes("ForestEyes", pts, (T_CUT_B - 10, F1),
                        colors=((1.0, 0.12, 0.08), (0.3, 1.0, 0.25), (1.0, 1.0, 1.0),
                                (0.75, 0.3, 1.0)),
                        size=0.2, gap=0.36, seed=45, drift=2.5, appear=(0, 70),
                        camera=particles.auto_view())
    sfx.at(T_CUT_C, "ambient/cave/cave13", vol=0.6, flat=True)
    sfx.at(T_CUT_C + 30, "mob/zombie/say1", pos=(*S4.FOREST, Z - 20), vol=0.4, pitch=0.8)

    # --- камеры ---
    camA = S4.camera("CamA", 40)
    look.camera_move(camA, [
        (F0, (32.4, -30.6, top + 1.1), (S4.WHITE_X, -33.3, top + 0.95), 45),
        (T_UP + 10, (32.3, -30.4, top + 1.3), (S4.WHITE_X, -33.5, top + 1.3), 40),
        (T_CUT_B, (32.6, -30.0, top + 1.8), (S4.WHITE_X + 0.8, -34.3, top + 1.6), 34),
    ], ease="EASE_IN_OUT", shake=0.008, seed=450)
    fwd = (math.sin(math.radians(to_forest)), -math.cos(math.radians(to_forest)))
    camB = S4.camera("CamB", 30)
    # над правым плечом, выше зубцов: зубец не лезет в кадр, лес — внизу за ним.
    # Камера над соседним зубцом, справа-сзади: прямо над ним затылок закрывал
    # бойницу, а лес отсюда круто внизу — виден только поверх зубца
    rgt = (fwd[1], -fwd[0])
    b0 = (CRENEL[0] - fwd[0] * 1.0 + rgt[0] * 0.6, CRENEL[1] - fwd[1] * 1.0 + rgt[1] * 0.6,
          top + 2.0)
    look.camera_move(camB, [
        # почти горизонтально: луна вверху, лес внизу кадра, голова Белого слева
        (T_CUT_B, b0, (S4.FOREST[0], S4.FOREST[1], Z + 8.0), 24),
        (T_CUT_C, (b0[0] + 0.05, b0[1] + 0.15, b0[2] + 0.05), (S4.FOREST[0], S4.FOREST[1], Z + 6.0), 26),
    ], ease="EASE_IN_OUT", shake=0.006, seed=451)
    camC = S4.camera("CamC", 120)
    fz = pts[0][2]
    look.camera_move(camC, [
        (T_CUT_C, (CRENEL[0], CRENEL[1] - 0.5, top + 1.7), (S4.FOREST[0] + 3, S4.FOREST[1], fz), 120),
        (T_CUT_D, (CRENEL[0], CRENEL[1] - 0.5, top + 1.7), (S4.FOREST[0] - 3, S4.FOREST[1], fz), 135),
    ], ease="EASE_IN_OUT", shake=0.004, seed=452)
    camD = S4.camera("CamD", 50)
    look.camera_move(camD, [
        (T_CUT_D, (CRENEL[0] + fwd[0] * 4.4, CRENEL[1] + fwd[1] * 4.4, top + 1.5),
         (CRENEL[0], CRENEL[1], top + 1.4), 40),
        (F1, (CRENEL[0] + fwd[0] * 4.0, CRENEL[1] + fwd[1] * 4.0, top + 1.52),
         (CRENEL[0], CRENEL[1], top + 1.45), 44),
    ], ease="EASE_IN_OUT", shake=0.005, seed=453)
    S4.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC), (T_CUT_D, camD)])
    _ = pie_png
    return dict(frames=(F0, F1))
