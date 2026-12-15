"""s5_110 · Окружены на лестнице (8 с = 192 кадра). С хвата топора — музыка
«Stoneworld Battle».

A (1–40): со спины 1DEX1: он выбегает на верх лестницы и встаёт как вкопанный.
Внизу, на узкой лестнице, трое рыцарей зажаты: сверху их теснят зомби и
скелет с луком, снизу лезут ещё зомби.
B (41–90): общий план со двора: лестница в профиль — рыцари спина к спине,
нежить с двух сторон, 1DEX1 наверху.
C (91–150): крупно 1DEX1: глаза сужаются, рука за плечо — выхватывает алмазный
топор (звон), рывок «к бою». Ближний зомби оборачивается на звук.
D (151–192): снизу, из-за спины зомби: 1DEX1 спрыгивает на ступень ниже,
топор опущен для удара снизу.
"""

import random

from mcfilm import blood, items, sfx

from shots import s5_common as S5

F0, F1 = 1, 192
T_B, T_C, T_D = 41, 91, 151
T_STOP = 30
T_DRAW = 112
Y = -32.0
TOP_X = 26.75                     # верхняя ступень (полная, Z + 15)
# сверху вниз: зомби A, B, C, скелет S | рыцари K0 (лицом вверх), K1, K2 | снизу D1..D3
UPPER = [("ZA", 23.75, -32.05), ("ZB", 22.75, -32.35), ("ZC", 21.75, -31.85)]
SKEL = (20.75, -32.1)
KNIGHTS = [("StairK0", "knight_03", 19.75, -32.0, 90.0), ("StairK1", "knight_06", 18.75, -31.9, -90.0),
           ("StairK2", "knight_01", 17.75, -32.15, -90.0)]
LOWER = [("ZD1", 16.75, -32.0), ("ZD2", 15.75, -31.7), ("ZD3", 14.75, -32.3)]
AIM = {"chest": (0, 18, 0), "head": (-2, -16, 0),
       "arm_up.L": (-92, 0, -6), "arm_lo.L": (-4, 0, 0),
       "arm_up.R": (-90, 0, 34), "arm_lo.R": (-62, 0, 0)}


def build():
    env = S5.siege(F0, F1, moon_el=26.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5110)

    # ================= 1DEX1 =================
    d = S5.dex(loc=(27.7, -33.6, Z + 15.0), turn=-60.0)
    d.axe_hand = items.hold(d.ch, items.build("diamond_axe", obj_name="Axe_hand"), "R")
    S5.key_visible(d.axe_hand, F0, False)
    f = d.walk(F0, [(27.7, -33.6, Z + 15.0), (TOP_X, Y, Z + 15.0)], speed=4.6, ease=0.25)
    d.place(T_STOP, (TOP_X, Y, Z + 15.0), turn=-90.0)
    d.pose(T_STOP, "idle", extra={"chest": (12, 0, 0), "head": (24, 0, 0),
                                  "arm_up.R": (-10, 0, -14), "arm_up.L": (-10, 0, 14)},
           easing="EASE_OUT")
    d.face(T_STOP + 2, brows="up", lids=0.0, mouth=0.2)
    d.pose(T_C - 2, "idle", extra={"chest": (6, 0, 0), "head": (20, 0, 0)})
    d.face(T_C + 8, brows="angry", lids=0.35, mouth=0.0)
    d.pose(T_DRAW - 8, "idle", extra={"chest": (4, 0, 0), "head": (16, -4, 0)})
    ready = S5.draw_axe(d, T_DRAW)
    d.pose(T_D - 6, "idle", extra={"arm_up.R": (-30, 0, -6), "arm_lo.R": (-44, 0, 0),
                                   "chest": (10, 0, 0), "head": (14, 0, 0),
                                   "arm_up.L": (-24, 0, 18)})
    d.face(ready + 2, brows="angry", lids=0.3, mouth=0.1)
    # прыжок на ступень ниже, топор опущен назад-вниз — под удар снизу
    low = {"arm_up.R": (30, 0, -10), "arm_lo.R": (-20, 0, 0)}
    f_land = S5.step_down(d, T_D + 8, 1, override=low)
    d.pose(F1, "idle", extra=dict(low, chest=(16, 0, 0), head=(10, 0, 0)))
    d.life(F0, F1, seed=5111, amount=0.5)
    d.finish()

    # ================= рыцари =================
    knights = []
    for i, (nm, skin, x, y, turn) in enumerate(KNIGHTS):
        k = S5.knight(nm, skin, shield=True, loc=S5.on_step(x, y, Z), turn=turn)
        k.pose(F0, "guard")
        f = 8 + i * 9
        while f < F1 - 20:
            if rnd.random() < 0.55:
                end = k.swing(f, rnd.choice(["slash", "thrust", "chop"]), base="guard",
                              speed=rnd.uniform(0.95, 1.2))
                sfx.at(f + 5, "item/shield/block", obj=k.rig, vol=0.35, pitch=rnd.uniform(0.9, 1.1))
                k.pose(end + 3, "guard")
                f = end + rnd.randint(10, 18)
            else:
                k.pose(f, "guard", extra={"chest": (-10, 0, 0), "arm_up.L": (-80, 0, 10)},
                       easing="EASE_OUT")
                sfx.shield(f + 2, obj=k.rig, vol=0.5)
                k.pose(f + 10, "guard", easing="EASE_IN_OUT")
                f += rnd.randint(14, 20)
        k.face(10, brows="angry", lids=0.25)
        k.life(F0, F1, seed=5112 + i, amount=0.35)
        k.finish()
        knights.append(k)

    # ================= нежить =================
    zs = []
    for j, (nm, x, y) in enumerate(UPPER):
        z = S5.V.zombie(nm, S5.on_step(x, y, Z), -90.0, frame=F0, eyes_glow=4.0)
        z.pose(F0, S5.V.ZOMBIE_ARMS)
        zs.append(z)
    za, zb, zc = zs
    S5.zombie_push(zc, F0, F1, seed=5120)
    S5.zombie_push(zb, F0, F1, seed=5121, lean=0.6)
    S5.zombie_push(za, F0, T_DRAW + 4, seed=5122, lean=0.4)
    # зомби A оборачивается на звон топора
    za.place(T_DRAW + 6, turn=-90.0)
    za.place(T_DRAW + 18, turn=80.0)
    za.pose(T_DRAW + 18, S5.V.ZOMBIE_ARMS, extra={"head": (-16, 0, 0)}, easing="EASE_IN_OUT")
    sfx.at(T_DRAW + 16, "mob/zombie/say1", obj=za.rig, vol=0.7, pitch=0.9)
    for z in zs:
        z.finish()

    sk = S5.V.skeleton("SkStair", S5.on_step(SKEL[0], SKEL[1], Z), -90.0, frame=F0)
    sk.pose(F0, "idle", extra={"arm_up.L": (-40, 0, -6)})
    for f0 in (14, 96):
        sk.pose(f0, AIM, easing="EASE_OUT")
        sk.pose(f0 + 26, AIM, extra={"arm_up.R": (-90, 0, 40), "arm_lo.R": (-70, 0, 0)})
        sfx.at(f0 + 2, "random/bow", obj=sk.rig, vol=0.35, pitch=0.8)
        sk.pose(f0 + 34, "idle", extra={"arm_up.L": (-40, 0, -6)}, easing="EASE_IN_OUT")
    sk.life(F0, F1, seed=5123, amount=0.3, blinks=False)
    sk.finish()

    for j, (nm, x, y) in enumerate(LOWER):
        z = S5.V.zombie(nm, S5.on_step(x, y, Z), 90.0, frame=F0, eyes_glow=4.0)
        S5.zombie_push(z, F0, F1, seed=5130 + j, lean=0.8)
        z.finish()
    # у подножия лестницы — ещё лезут
    foot = S5.horde("ZFoot", 4, (10.5, -30.5), F0, lambda p, r: [(12.2, -32.0 + r.uniform(-0.5, 0.5))],
                    spread=(1.6, 1.4), speed=(0.5, 0.7), seed=5140, w=w, Z=Z)
    for z in foot:
        z.finish()
    blood.stain("StairStain", (19.2, -31.6, Z + 7.52), (0, 0, 1), F0, size=0.4, seed=5150)

    # ================= камеры =================
    camA = S5.camera("CamA", 26)
    S5.look.camera_move(camA, [
        (F0, (28.6, -30.9, Z + 18.3), (23.0, -32.3, Z + 12.4), 26),
        (T_B - 1, (28.5, -30.95, Z + 18.4), (20.5, -32.1, Z + 9.8), 28),
    ], shake=0.014, seed=5160)
    camB = S5.camera("CamB", 24)
    S5.look.camera_move(camB, [
        (T_B, (19.2, -21.5, Z + 8.6), (20.8, -32.2, Z + 9.8), 24),
        (T_C - 1, (19.8, -22.2, Z + 8.8), (21.2, -32.2, Z + 10.0), 26),
    ], shake=0.01, seed=5161)
    camC = S5.camera("CamC", 34)
    S5.look.camera_move(camC, [
        (T_C, (24.9, -32.7, Z + 15.75), (TOP_X, -32.0, Z + 16.45), 34),
        (T_DRAW + 4, (25.0, -32.6, Z + 15.65), (TOP_X, -32.0, Z + 16.6), 32),
        (T_D - 1, (24.8, -32.75, Z + 15.6), (TOP_X, -32.0, Z + 16.5), 28),
    ], shake=0.01, seed=5162)
    camD = S5.camera("CamD", 28)
    S5.look.camera_move(camD, [
        (T_D, (22.3, -31.25, Z + 11.9), (25.7, -32.1, Z + 15.2), 28),
        (F1, (22.4, -31.25, Z + 11.95), (25.2, -32.1, Z + 14.6), 28),
    ], shake=0.016, seed=5163)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    _ = (f, f_land, knights)
    return dict(frames=(F0, F1))

