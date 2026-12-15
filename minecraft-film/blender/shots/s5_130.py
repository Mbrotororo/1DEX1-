"""s5_130 · Спасённые (10 с = 240 кадров).

A (1–60): сверху, из-за плеча 1DEX1: рыцари доделывают своё — нижний рыцарь
щитом сбрасывает зомби с лестницы, второго добивает мечом. Все трое
оборачиваются наверх.
B (61–110): рыцари крупно: первый поднимает руку к забралу — рот буквой «о»;
второй протирает глаза; третий переводит взгляд с одного на другого.
C (111–150): 1DEX1 крупно: смущён — крутит топор в руке, пожимает плечами,
неловкая улыбка.
D (151–192): со двора: 1DEX1 сбегает вниз мимо рыцарей (те жмутся к стене)
и бежит дальше, к башне.
"""

import random

from mcfilm import blood, fidget, sfx

from shots import s5_common as S5
from shots.s5_110 import KNIGHTS, LOWER
from shots.s5_120 import quick_die

F0, F1 = 1, 240
T_B, T_C, T_D = 61, 111, 151
T_BASH = 14
T_STAB = 36
Y = -32.0
PASS_Y = -31.42                  # 1DEX1 бежит у северного края
WALL_Y = -32.55                  # рыцари жмутся к стене


def build():
    env = S5.siege(F0, F1, moon_el=26.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5130)

    # ================= 1DEX1 =================
    d = S5.dex(axe_in_hand=True, loc=S5.on_step(21.75, Y, Z), turn=270.0)
    stand = {"arm_up.R": (-20, 0, -14), "arm_lo.R": (-30, 0, 0), "head": (14, 0, 0),
             "chest": (4, 0, 0)}
    d.pose(F0, "idle", extra=stand)
    d.face(F0, brows=0.0, lids=0.15)
    d.pose(T_B + 10, "idle", extra=dict(stand, head=(18, 0, 0)), easing="EASE_IN_OUT")
    # C: смущён: взгляд в сторону, крутит топор, пожимает плечами
    d.pose(T_C - 2, "idle", extra={"head": (10, 18, 0), "arm_up.R": (-20, 0, -14),
                                  "arm_lo.R": (-30, 0, 0)}, easing="EASE_IN_OUT")
    d.face(T_C, brows="up", lids=0.0, mouth=0.25)
    fidget.weapon_idle(d, d.weapon, T_C, T_C + 26, side="R", seed=5131, moves=["twirl"],
                       carries=(), gap=(2, 3), first=(1, 2), log=False)
    d.pose(T_C + 28, "shrug", easing="EASE_OUT")
    d.pose(T_C + 38, "shrug", extra={"head": (-4, 0, 10)})
    d.face(T_C + 30, brows="up", lids=0.1, mouth=0.4)
    d.pose(T_D - 2, "idle", extra=stand, easing="EASE_IN_OUT")
    # D: бегом вниз мимо рыцарей — у северного края, дальше по двору к башне
    d.place(T_D, (21.75, Y, Z + 10.0), turn=270.0)
    f = S5.stair_run_down(d, T_D + 2, 21.0, 12.3, PASS_Y, Z, speed=4.2,
                          start=(21.75, Y, Z + 10.0),
                          tail=[(10.8, -31.0, Z), (8.0, -27.5, Z), (6.5, -24.5, Z)])
    d.face(T_D + 4, brows="angry", lids=0.15, mouth=0.0)
    d.life(F0, F1, seed=5132, amount=0.5)
    d.finish()

    # ================= рыцари =================
    knights = []
    for i, (nm, skin, x, y, turn) in enumerate(KNIGHTS):
        k = S5.knight(nm, skin, shield=True, loc=S5.on_step(x, y, Z), turn=turn)
        k.pose(F0, "guard")
        knights.append(k)
    k0, k1, k2 = knights
    # K2: шаг вниз и удар щитом — зомби D2 с лестницы; потом укол — D3
    k2.place(T_BASH - 8, S5.on_step(17.75, -32.15, Z), turn=-90.0)
    k2.place(T_BASH - 2, S5.on_step(16.75, -32.15, Z), turn=-90.0)
    bash = {"arm_up.L": (-70, 0, 40), "chest": (16, -20, 0), "head": (6, 0, 0),
            "leg_up.L": (-24, 0, 0)}
    k2.pose(T_BASH - 4, "guard", extra={"chest": (-6, 16, 0)}, easing="EASE_OUT")
    k2.pose(T_BASH, "guard", extra=bash, easing="EASE_IN")
    sfx.shield(T_BASH, obj=k2.rig, vol=1.0)
    k2.pose(T_BASH + 10, "guard", easing="EASE_IN_OUT")
    end = k2.swing(T_STAB - 6, "thrust", base="guard", speed=1.1)
    k2.pose(end + 4, "guard")
    # все трое оборачиваются наверх, к 1DEX1
    look_up = {"head": (-26, 0, 0)}
    k0.pose(F0 + 4, "idle", extra={"head": (-24, 0, 0), "arm_up.L": (-20, 0, 10)})
    for k, f0 in ((k1, T_STAB + 8), (k2, T_STAB + 16)):
        k.place(f0, turn=-90.0)
        k.place(f0 + 12, turn=88.0)
        k.pose(f0 + 12, "idle", extra=look_up, easing="EASE_IN_OUT")
    # B: K0 — рука к забралу, рот «о»; K1 — трёт глаза; K2 — смотрит то на одного, то на другого
    visor = {"arm_up.R": (-150, 0, 20), "arm_lo.R": (-60, 0, 0), "head": (-22, 0, 0)}
    k0.pose(T_B + 4, "idle", extra=visor, easing="EASE_OUT")
    k0.pose(T_B + 12, "idle", extra=dict(visor, **{"arm_up.R": (-170, 0, 24), "arm_lo.R": (-30, 0, 0)}),
            easing="EASE_IN_OUT")
    k0.face(T_B + 12, brows="up", mouth=1.0, lids=0.0)
    k0.pose(T_D - 6, "idle", extra={"head": (-20, 0, 0), "arm_up.R": (-20, 0, 6)},
            easing="EASE_IN_OUT")
    rub = {"arm_up.R": (-120, 0, 34), "arm_lo.R": (-100, 0, 0),
           "arm_up.L": (-120, 0, -34), "arm_lo.L": (-100, 0, 0), "head": (6, 0, 0)}
    for j in range(4):
        k1.pose(T_B + 8 + j * 6, "idle", extra=dict(rub, head=(6 + 4 * (j % 2), 8 * (-1) ** j, 0)),
                easing="EASE_IN_OUT")
    k1.pose(T_B + 36, "idle", extra={"head": (-24, 0, 0)}, easing="EASE_IN_OUT")
    k1.face(T_B + 36, brows="up", lids=0.0, mouth=0.3)
    for j, yaw in enumerate((26, -26, 26)):
        k2.pose(T_B + 6 + j * 12, "idle", extra={"head": (-18, yaw, 0)}, easing="EASE_IN_OUT")
    k2.face(T_B + 10, brows="up", lids=0.0)
    # D: жмутся к стене, пропуская его, и провожают взглядом
    for i, k in enumerate(knights):
        x = KNIGHTS[i][2] if k is not k2 else 16.75
        t = T_D - 4 + i * 4
        k.place(t, S5.on_step(x, -32.0, Z))
        k.place(t + 8, S5.on_step(x, WALL_Y, Z))
        k.pose(t + 8, "idle", extra={"chest": (-8, 0, 0), "head": (-12, 0, 0)},
               easing="EASE_IN_OUT")
        k.place(t + 30, turn=272.0)          # через север — не лицом в стену
    for i, k in enumerate(knights):
        k.life(F0, F1, seed=5133 + i, amount=0.3)
        k.finish()

    # ================= нижние зомби =================
    z2n, z2x, z2y = LOWER[1]
    z2 = S5.V.zombie(z2n, S5.on_step(z2x, z2y, Z), 90.0, frame=F0, eyes_glow=4.0)
    S5.zombie_push(z2, F0, T_BASH, seed=5140, lean=0.8)
    top2 = Z + S5.step_top(z2x)
    n = 22
    for k in range(1, n + 1):
        t = k / n
        z2.place(T_BASH + k, (z2x - 0.3 * t, z2y + 2.0 * t ** 0.5, max(Z + 0.12, top2 + 0.3 * (1 - t) - (top2 - Z) * t * t)),
                 turn=90.0, interp="LINEAR")
        z2.tilt(T_BASH + k, 0, 80 * t, interp="LINEAR")
    z2._free.append((T_BASH, F1))
    blood.hurt(z2, T_BASH + 1, dur=8)
    sfx.at(T_BASH + 1, "mob/zombie/hurt2", obj=z2.rig, vol=0.9)
    sfx.at(T_BASH + n, "mob/zombie/wood2", pos=(z2x - 0.3, z2y + 2.0, Z), vol=0.8)
    z2.finish(ground=False)
    S5.hide_from(z2, T_BASH + n + 20)

    z3n, z3x, z3y = LOWER[2]
    z3 = S5.V.zombie(z3n, S5.on_step(z3x, z3y, Z), 90.0, frame=F0, eyes_glow=4.0)
    S5.zombie_push(z3, F0, T_BASH + 6, seed=5141, lean=0.8)
    z3.place(T_BASH + 8, S5.on_step(z3x, z3y, Z))
    z3.place(T_BASH + 20, S5.on_step(15.75, -32.0, Z))        # лезет на освободившуюся ступень
    S5.zombie_push(z3, T_BASH + 20, T_STAB, seed=5142, lean=0.8)
    z3.finish()
    blood.spurt("ZD3Blood", tuple(blood.wound_point(z3, "chest", (0, 0.1, -0.13))(T_STAB + 1)),
                T_STAB + 1, (-0.7, 0.2, 0.4), count=14, palette=blood.DARK, seed=5143)
    quick_die(z3, T_STAB + 1, back=-40.0)

    # ================= камеры =================
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (23.6, -29.4, Z + 13.4), (17.5, -32.0, Z + 7.4), 30),
        (T_B - 1, (23.5, -29.5, Z + 13.3), (18.4, -32.0, Z + 8.2), 32),
    ], shake=0.012, seed=5150)
    camB = S5.camera("CamB", 32)
    S5.look.camera_move(camB, [
        (T_B, (22.4, -30.2, Z + 10.6), (18.9, -32.0, Z + 9.2), 30),
        (T_C - 1, (22.3, -30.25, Z + 10.55), (18.7, -32.0, Z + 9.1), 32),
    ], shake=0.01, seed=5151)
    camC = S5.camera("CamC", 36)
    S5.look.camera_move(camC, [
        (T_C, (20.05, -31.35, Z + 10.9), (21.75, -32.0, Z + 11.55), 36),
        (T_D - 1, (20.15, -31.3, Z + 10.95), (21.75, -32.0, Z + 11.6), 38),
    ], shake=0.01, seed=5152)
    camD = S5.camera("CamD", 26)
    S5.look.camera_move(camD, [
        (T_D, (15.5, -24.5, Z + 7.0), (20.5, -32.0, Z + 10.0), 26),
        (T_D + 50, (14.5, -24.6, Z + 5.6), (16.0, -31.7, Z + 5.8), 26),
        (T_D + 65, (13.6, -25.6, Z + 3.0), (11.4, -31.0, Z + 1.3), 26),
        (F1, (13.4, -25.2, Z + 2.6), (8.3, -27.9, Z + 1.2), 26),
    ], shake=0.012, seed=5153)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    _ = (w, f, rnd)
    return dict(frames=(F0, F1))
