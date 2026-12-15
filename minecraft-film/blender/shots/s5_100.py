"""s5_100 · Взгляд через двор (6 с = 144 кадра).

A (1–44): во дворе: Командор добивает трезубцем зомби, рыцари рядом рубятся
с нежитью. Он поднимает голову — ищет кого-то на стене.
B (45–80): 1DEX1 на стене, лицом к двору: дышит, оглядывает бой — и
встречается взглядом с Командором (щурится).
C (81–108): из двора: Командор резко показывает трезубцем на башню яйца
(она за ним, на севере).
D (109–144): 1DEX1 кивает два раза, разворачивается и бежит по стене к
лестнице во двор.
"""

import random

from mcfilm import sfx

from shots import s5_common as S5

F0, F1 = 1, 144
T_B, T_C, T_D = 45, 81, 109
T_STAB = 14
CMD = (1.5, -22.0)
DEX = (29.6, -33.6)
TOP = 15.0                              # верх дорожки над Z
STAIR_TOP = (26.6, -32.1)               # верхняя ступень (x 26), середина лестницы


def build():
    env = S5.siege(F0, F1, moon_el=24.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5100)

    # ================= Командор =================
    cmd = S5.commander(loc=(CMD[0], CMD[1], Z), turn=-41.0)
    cmd.pose(F0, "hold", extra={"head": (-2, 0, 0)})
    stab = {"arm_up.R": (-82, 0, 4), "arm_lo.R": (-4, 0, 0), "chest": (14, 16, 0),
            "head": (6, -6, 0), "leg_up.R": (-26, 0, 0), "leg_up.L": (18, 0, 0)}
    cock = {"arm_up.R": (-60, 0, 10), "arm_lo.R": (-70, 0, 0), "chest": (-6, -14, 0),
            "head": (-2, 10, 0)}
    cmd.pose(T_STAB - 6, "hold", extra=cock, easing="EASE_OUT")
    cmd.pose(T_STAB, "hold", extra=stab, easing="EASE_IN")
    cmd.pose(T_STAB + 10, "hold", extra={"arm_up.R": (-40, 0, 6), "chest": (4, 6, 0)},
             easing="EASE_IN_OUT")
    sfx.at(T_STAB, "item/trident/pierce1", obj=cmd.rig, vol=0.9)
    cmd.face(T_STAB, brows="angry", lids=0.2)
    # ищет глазами стену: поворот к 1DEX1 (восток-юго-восток), голова вверх
    cmd.place(T_STAB + 14, turn=-41.0)
    cmd.place(T_STAB + 24, turn=38.0)
    look_up = {"head": (-22, 24, 0), "chest": (-4, 8, 0)}
    cmd.pose(T_STAB + 24, "hold", extra=look_up, easing="EASE_IN_OUT")
    cmd.pose(T_C - 4, "hold", extra=dict(look_up, head=(-24, 26, 0)))
    cmd.face(T_STAB + 26, brows=0.0, lids=0.1)
    # резко: трезубец на башню (север) — разворот и рука вперёд-вверх
    point = {"arm_up.R": (-142, 0, 2), "arm_lo.R": (-2, 0, 0), "chest": (-6, 0, 0),
             "head": (-20, 0, 0), "arm_up.L": (-14, 0, 14)}
    cmd.place(T_C + 2, turn=38.0)
    cmd.place(T_C + 9, turn=172.0)
    cmd.pose(T_C + 9, "hold", extra=point, easing="EASE_OUT")
    cmd.pose(T_C + 24, "hold", extra=dict(point, **{"arm_up.R": (-138, 0, 2)}))
    cmd.face(T_C + 8, brows="angry", lids=0.1)
    sfx.at(T_C + 6, "entity/player/attack/sweep", obj=cmd.rig, vol=0.5, pitch=0.8)
    cmd.pose(T_D + 20, "hold", extra={"arm_up.R": (-60, 0, 6), "head": (-10, 0, 0)},
             easing="EASE_IN_OUT")
    cmd.life(F0, F1, seed=5101, amount=0.25, blinks=True)
    cmd.finish()

    # зомби, которого он добивает (подходит с запада-юго-запада)
    zs = S5.V.zombie("ZStab", (-2.4, -24.0, Z), 60.0, frame=F0, eyes_glow=4.0)
    S5.V.shamble(zs, F0, [(-2.4, -24.0, Z), (0.45, -22.95, Z)], speed=0.9)
    S5.mob_die(zs, T_STAB + 1, side=-1)
    from mcfilm import blood
    blood.spurt("ZStabBlood", tuple(blood.wound_point(zs, "chest", (0, 0.1, -0.13))(T_STAB + 1)),
                T_STAB + 1, (-0.7, -0.5, 0.5), count=16, palette=blood.DARK, seed=5102)
    zs.finish()

    # ================= рыцари рубятся вокруг =================
    fights = [("knight_02", (-3.6, -19.6), (-6.2, -23.4)), ("knight_05", (5.2, -19.2), (7.8, -23.6)),
              ("knight_07", (-1.0, -16.4), (-4.4, -13.2))]
    for i, (skin, kp, zp) in enumerate(fights):
        dx, dy = zp[0] - kp[0], zp[1] - kp[1]
        k = S5.knight(f"YardK{i}", skin, shield=True, loc=(kp[0], kp[1], Z),
                      turn=S5.anim.Anim.heading(dx, dy))
        k.pose(F0, "guard")
        z = S5.V.zombie(f"YardZ{i}", (zp[0], zp[1], Z), S5.anim.Anim.heading(-dx, -dy),
                        frame=F0, eyes_glow=4.0)
        stop = (kp[0] + dx * 0.32, kp[1] + dy * 0.32, Z)
        S5.V.shamble(z, F0 + i * 5, [(zp[0], zp[1], Z), stop], speed=0.8)
        f = 18 + i * 22
        while f < F1 - 24:
            end = k.swing(f, rnd.choice(["slash", "chop"]), base="guard",
                          speed=rnd.uniform(0.9, 1.15))
            sfx.at(f + 5, "mob/zombie/hurt" + rnd.choice("12"), obj=z.rig, vol=0.5)
            k.pose(end + 3, "guard")
            f = end + rnd.randint(16, 26)
        if i == 1:
            S5.mob_die(z, 96, side=1)
        k.life(F0, F1, seed=5110 + i, amount=0.3)
        k.finish()
        z.finish()

    # ================= 1DEX1 на стене =================
    d = S5.dex(loc=(DEX[0], DEX[1], Z + TOP), turn=-118.0)
    d.pose(F0, "idle", extra={"chest": (6, 0, 0)})
    # дышит, ищет глазами по двору
    d.pose(T_B + 4, "idle", extra={"head": (8, -18, 0)}, easing="EASE_IN_OUT")
    d.pose(T_B + 16, "idle", extra={"head": (10, 16, 0)}, easing="EASE_IN_OUT")
    d.pose(T_B + 26, "idle", extra={"head": (12, 2, 0)}, easing="EASE_OUT")
    d.face(T_B + 26, lids=0.35, brows="angry")          # встретился взглядом
    d.pose(T_D - 2, "idle", extra={"head": (12, 0, 0)})
    # кивает два раза
    for k, f in enumerate((T_D + 2, T_D + 10)):
        d.pose(f, "idle", extra={"head": (26, 0, 0)}, easing="EASE_OUT")
        d.pose(f + 5, "idle", extra={"head": (6, 0, 0)}, easing="EASE_IN_OUT")
    d.face(T_D + 4, lids=0.1, brows=0.0, mouth=0.0)
    # разворот и бег к верхней ступени
    # огибает фонарь на дорожке (блок 28,-34: центр 28.5,-33.5) с юга
    f = d.walk(T_D + 18, [(DEX[0], DEX[1], Z + TOP), (29.0, -34.4, Z + TOP),
                          (27.9, -34.45, Z + TOP), (26.65, -33.4, Z + TOP),
                          (STAIR_TOP[0], STAIR_TOP[1], Z + TOP)], speed=4.6, ease=0.2)
    d.life(F0, F1, seed=5120, amount=0.6)
    d.finish()

    # ================= камеры =================
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (2.4, -25.8, Z + 0.95), (0.6, -22.2, Z + 1.45), 30),
        (T_STAB + 12, (2.3, -25.5, Z + 0.95), (0.9, -22.0, Z + 1.55), 32),
        (T_B - 1, (2.25, -25.3, Z + 0.9), (1.4, -21.9, Z + 1.75), 34),
    ], shake=0.012, seed=5130)
    camB = S5.camera("CamB", 40)
    S5.look.camera_move(camB, [
        (T_B, (26.4, -31.6, Z + 16.3), (29.5, -33.7, Z + 16.55), 40),
        (T_C - 1, (26.6, -31.75, Z + 16.3), (29.5, -33.7, Z + 16.6), 46),
    ], shake=0.01, seed=5131)
    camC = S5.camera("CamC", 24)
    S5.look.camera_move(camC, [
        (T_C, (3.6, -26.2, Z + 0.9), (-1.0, 6.0, Z + 12.0), 22),
        (T_D - 1, (3.4, -25.8, Z + 0.9), (-1.4, 8.0, Z + 14.0), 22),
    ], shake=0.012, seed=5132)
    camD = S5.camera("CamD", 30)
    S5.look.camera_move(camD, [
        (T_D, (23.0, -34.2, Z + 16.5), (29.4, -33.7, Z + 16.4), 34),
        (F1, (23.6, -33.9, Z + 16.4), (26.8, -32.6, Z + 16.0), 28),
    ], shake=0.012, seed=5133)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    _ = (w, f)
    return dict(frames=(F0, F1))
