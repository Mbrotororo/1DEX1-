"""s5_120 · Бой на лестнице (12 с = 288 кадров). Музыка «Stoneworld Battle».

Первый настоящий бой 1DEX1 — как в сарае, только всерьёз. Он идёт сверху вниз
по ступеням сквозь нежить к зажатым рыцарям:
A (1–44): сбоку, со двора: прыжок на ступень — удар снизу: зомби лишается
руки, рука взлетает и падает на ступень ниже, ещё дёргается. Зомби валится.
B (45–80): снизу: разворот на 360° — второму зомби топор сносит голову,
голова скачет по ступеням. Тело делает два шага к краю и падает во двор.
C (81–140): общий со двора: третьего 1DEX1 пинком сбрасывает с лестницы —
зомби летит во двор, кувыркаясь, и бьётся о брусчатку.
D (141–200): из-за плеча рыцаря: скелет оборачивается, натягивает лук —
поздно: топор сверху, и скелет рассыпается на кости, кости скачут по ступеням.
E (201–288): снизу, со двора: 1DEX1 выпрямляется над рыцарями, стряхивает
кровь с топора. Ниже рыцари добивают зомби, луна за спиной.
"""

import math
import random

from mcfilm import blood, gore, items, particles, sfx

from shots import s5_common as S5
from shots.s5_110 import KNIGHTS, LOWER, SKEL, UPPER

F0, F1 = 1, 288
T_B, T_C, T_D, T_E = 45, 81, 141, 201
T1 = 18                 # удар снизу — рука зомби A
T2 = 56                 # разворот — голова зомби B
T3 = 102                # пинок — зомби C с лестницы
T4 = 152                # топор сверху — скелет
Y = -32.0


def quick_die(a, frame, *, back=-38.0, camera=None, sound="mob/zombie/death"):
    """Смерть моба быстрее игровой: красная вспышка, откидывается, облачко.
    back=None — уже лежит: только вспышка и облачко."""
    blood.hurt(a, frame, dur=10, strength=0.55)
    if back is not None:
        a.tilt(frame, 0, 0)
        a.tilt(frame + 8, back, 0, interp="BEZIER")
    sfx.at(frame, sound, obj=a.rig, vol=0.7)
    sc = S5.bpy.context.scene
    sc.frame_set(frame + 8)
    p = a.rig.matrix_world @ a.rig.pose.bones["chest"].head
    particles.burst(f"{a.rig.name}_poof", tuple(p), frame + 9, kind="poof", count=10,
                    camera=camera or particles.auto_view())
    S5.hide_from(a, frame + 10)


def lunge_down(a, frame, n=1, *, dur=7, pose=None, turn=None):
    """Быстрый спрыг на n ступеней ниже (на запад) — в бою, без приседа.
    turn — курс (после разворота на 360° это 270, а не −90: иначе он
    докрутится обратно)."""
    x0, y0, z0 = a._loc
    turn = a._turn if turn is None else turn
    for k in range(dur + 1):
        t = k / dur
        a.place(frame + k, (x0 - n * t, y0, z0 - n * t * t + 0.25 * math.sin(math.pi * t)),
                turn=turn, interp="LINEAR")
    a._free.append((frame + 1, frame + dur - 1))
    a.pose(frame + 2, "crouch", extra=pose or {}, easing="EASE_OUT")
    a.pose(frame + dur, "crouch", extra=pose or {})
    sfx.mark(a.rig, frame + dur, "land", amp=0.4)
    a._loc = (x0 - n, y0, z0 - n)
    a._turn = turn
    return frame + dur


def build():
    env = S5.siege(F0, F1, moon_el=26.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5120)

    # ================= 1DEX1 =================
    d = S5.dex(axe_in_hand=True, loc=S5.on_step(25.75, Y, Z), turn=-90.0)
    low = {"arm_up.R": (30, 0, -10), "arm_lo.R": (-20, 0, 0), "chest": (16, 0, 0),
           "head": (10, 0, 0)}
    d.pose(F0, "idle", extra=low)
    d.face(F0, brows="angry", lids=0.3)
    # 1. прыжок на ступень и удар снизу (рука зомби A)
    f = lunge_down(d, F0 + 4, pose={"arm_up.R": (40, 0, -10), "arm_lo.R": (-20, 0, 0)})
    up_start = {"arm_up.R": (44, 0, -14), "arm_lo.R": (-14, 0, 0), "chest": (24, 14, 0),
                "head": (12, 0, 0), "leg_up.R": (-30, 0, 0), "leg_lo.R": (40, 0, 0)}
    up_end = {"arm_up.R": (-168, 0, -10), "arm_lo.R": (-10, 0, 0), "chest": (-14, -16, 0),
              "head": (-10, 0, 0), "arm_up.L": (20, 0, 20)}
    d.pose(T1 - 5, "idle", extra=up_start, easing="EASE_OUT")
    d.pose(T1 + 1, "idle", extra=up_end, easing="EASE_IN")
    sfx.at(T1, "entity/player/attack/strong", obj=d.rig, vol=1.0)
    d.pose(T1 + 12, "idle", extra={"arm_up.R": (-40, 0, -8), "arm_lo.R": (-50, 0, 0),
                                   "chest": (8, 0, 0)}, easing="EASE_IN_OUT")
    # 2. спрыг и разворот на 360° — голова зомби B
    lunge_down(d, T2 - 18, pose={"arm_up.R": (-40, 0, -8), "arm_lo.R": (-50, 0, 0)})
    spin_arm = {"arm_up.R": (-84, 0, -70), "arm_lo.R": (-6, 0, 0), "chest": (6, 0, 0),
                "arm_up.L": (-40, 0, 50), "head": (0, 0, 0)}
    d.pose(T2 - 10, "idle", extra=dict(spin_arm, **{"arm_up.R": (-60, 0, 60)}), easing="EASE_OUT")
    d.place(T2 - 10, turn=-90.0)
    for k in range(1, 11):
        d.place(T2 - 10 + k, turn=-90.0 + 36.0 * k, interp="LINEAR")
    d.pose(T2 - 4, "idle", extra=spin_arm)
    d.pose(T2 + 4, "idle", extra=dict(spin_arm, **{"arm_up.R": (-70, 0, -110)}), easing="EASE_OUT")
    d.place(T2 + 6, turn=270.0)
    d._turn = 270.0
    sfx.at(T2 - 6, "entity/player/attack/sweep", obj=d.rig, vol=0.9)
    sfx.at(T2, "entity/player/attack/crit", obj=d.rig, vol=0.9)
    d.pose(T2 + 16, "idle", extra={"arm_up.R": (-36, 0, -8), "arm_lo.R": (-46, 0, 0)},
           easing="EASE_IN_OUT")
    # 3. спрыг и пинок — зомби C с лестницы (во двор, на север)
    lunge_down(d, T3 - 18, pose={"arm_up.R": (-36, 0, -8), "arm_lo.R": (-46, 0, 0)})
    d.place(T3 - 6, turn=242.0)             # чуть боком — бьёт к краю
    kick_load = {"leg_up.R": (-70, 0, 0), "leg_lo.R": (90, 0, 0), "chest": (-10, 0, 0),
                 "arm_up.L": (-40, 0, 30), "arm_up.R": (-20, 0, -30), "arm_lo.R": (-60, 0, 0)}
    kick = {"leg_up.R": (-92, 0, 0), "leg_lo.R": (0, 0, 0), "chest": (-18, 0, 0),
            "arm_up.L": (-50, 0, 40), "arm_up.R": (-10, 0, -40), "arm_lo.R": (-50, 0, 0),
            "head": (8, 0, 0)}
    d.pose(T3 - 6, "idle", extra=kick_load, easing="EASE_OUT")
    d.pose(T3, "idle", extra=kick, easing="EASE_IN")
    d._free.append((T3 - 7, T3 + 6))
    d.pose(T3 + 10, "idle", extra={"arm_up.R": (-36, 0, -8), "arm_lo.R": (-46, 0, 0)},
           easing="EASE_IN_OUT")
    d.place(T3 + 10, turn=270.0)
    sfx.at(T3, "entity/player/attack/knockback", obj=d.rig, vol=1.0)
    # 4. спрыг и топор сверху — скелет
    lunge_down(d, T4 - 22, pose={"arm_up.R": (-36, 0, -8), "arm_lo.R": (-46, 0, 0)})
    over = {"arm_up.R": (-190, 0, -6), "arm_lo.R": (-30, 0, 0), "chest": (-16, 0, 0),
            "head": (-8, 0, 0), "arm_up.L": (-160, 0, 6), "arm_lo.L": (-30, 0, 0)}
    smash = {"arm_up.R": (-44, 0, -4), "arm_lo.R": (-6, 0, 0), "chest": (30, 0, 0),
             "head": (16, 0, 0), "arm_up.L": (-40, 0, 6), "leg_up.R": (-30, 0, 0),
             "leg_lo.R": (40, 0, 0), "leg_up.L": (16, 0, 0)}
    d.pose(T4 - 9, "idle", extra=over, easing="EASE_OUT")
    d.pose(T4 - 4, "idle", extra=over)
    d.pose(T4 + 1, "idle", extra=smash, easing="EASE_IN")
    sfx.at(T4, "entity/player/attack/strong", obj=d.rig, vol=1.0, pitch=0.85)
    d.pose(T4 + 14, "idle", extra=smash)
    # 5. выпрямляется, стряхивает кровь, смотрит на рыцарей
    stand = {"arm_up.R": (-20, 0, -14), "arm_lo.R": (-30, 0, 0), "head": (14, 0, 0),
             "chest": (4, 0, 0)}
    d.pose(T4 + 34, "idle", extra=stand, easing="EASE_IN_OUT")
    flick = {"arm_up.R": (-70, 0, -60), "arm_lo.R": (-10, 0, 0)}
    d.pose(T_E + 20, "idle", extra=flick, easing="EASE_OUT")
    d.pose(T_E + 26, "idle", extra={"arm_up.R": (-14, 0, -40), "arm_lo.R": (-6, 0, 0)},
           easing="EASE_IN")
    sfx.at(T_E + 24, "entity/player/attack/sweep", obj=d.rig, vol=0.5, pitch=1.2)
    blood.spurt("AxeFlick", tuple(S5.bone_at(d, T_E + 25, "hand.R")), T_E + 25,
                (-0.4, 0.9, -0.2), count=10, speed=(1.5, 3.0), palette=blood.DARK, seed=5121,
                floor=None)
    d.pose(T_E + 44, "idle", extra=stand, easing="EASE_IN_OUT")
    d.face(T_E + 30, brows=0.0, lids=0.15, mouth=0.0)
    d.life(F0, F1, seed=5122, amount=0.5)
    d.finish()

    # ================= нежить сверху =================
    za_n, za_x, za_y = UPPER[0]
    za = S5.V.zombie(za_n, S5.on_step(za_x, za_y, Z), 80.0, frame=F0, eyes_glow=4.0)
    za.pose(F0, S5.V.ZOMBIE_ARMS, extra={"head": (-16, 0, 0)})
    za.pose(T1 - 6, S5.V.ZOMBIE_ARMS, extra={"chest": (10, 0, 0), "head": (-10, 0, 0)})
    za.pose(T1 + 3, S5.V.ZOMBIE_ARMS, extra={"chest": (-20, 0, 0), "head": (-26, 0, 0),
                                             "arm_up.L": (-20, 0, -30)}, easing="EASE_OUT")
    sfx.at(T1 + 2, "mob/zombie/hurt2", obj=za.rig, vol=0.9)
    za.finish()
    gore.sever(za, "arm_lo.R", T1, push=(-0.9, 0.5, 3.0), spin=10.0, seed=5123, twitch=4,
               palette=blood.DARK)
    quick_die(za, T1 + 12, back=-40.0)

    zb_n, zb_x, zb_y = UPPER[1]
    zb = S5.V.zombie(zb_n, S5.on_step(zb_x, zb_y, Z), -90.0, frame=F0, eyes_glow=4.0)
    S5.zombie_push(zb, F0, T1 + 4, seed=5124, lean=0.6)
    zb.place(T1 + 6, turn=-90.0)
    zb.place(T1 + 18, turn=84.0)
    zb.pose(T1 + 18, S5.V.ZOMBIE_ARMS, extra={"head": (-12, 0, 0)}, easing="EASE_IN_OUT")
    sfx.at(T1 + 20, "mob/zombie/say3", obj=zb.rig, vol=0.7)
    zb.pose(T2 - 2, S5.V.ZOMBIE_ARMS, extra={"head": (-12, 0, 0), "chest": (8, 0, 0)})
    # голова срублена: тело два шага к северному краю — и вниз, во двор
    zb_top = Z + S5.step_top(zb_x)
    p0 = (zb_x, zb_y, zb_top)
    zb.place(T2 + 2, p0, turn=84.0)
    t_edge = zb.walk(T2 + 4, [p0, (zb_x - 0.1, -31.55, zb_top), (zb_x - 0.2, -31.15, zb_top)],
                     speed=1.3, ease=0.2) + 1
    zb.place(t_edge, (zb_x - 0.2, -31.15, zb_top), turn=50.0)
    n_fall = 26
    for k in range(1, n_fall + 1):
        t = k / n_fall
        zb.place(t_edge + k, (zb_x - 0.4 * t, -31.15 + 1.6 * t, zb_top - (zb_top - Z - 0.12) * t * t),
                 turn=50.0, interp="LINEAR")
        zb.tilt(t_edge + k, 0, -88 * min(1.0, t * 1.6), interp="LINEAR")
    zb._free.append((T2, F1))
    zb.finish(ground=False)
    gore.sever(zb, "head", T2, push=(-1.4, 0.7, 2.4), spin=9.0, seed=5125, palette=blood.DARK)
    sfx.at(t_edge + n_fall, "mob/zombie/wood3", pos=(zb_x - 0.4, -29.55, Z + 0.2), vol=0.8)
    S5.hide_from(zb, t_edge + n_fall + 30)

    zc_n, zc_x, zc_y = UPPER[2]
    zc = S5.V.zombie(zc_n, S5.on_step(zc_x, zc_y, Z), -90.0, frame=F0, eyes_glow=4.0)
    S5.zombie_push(zc, F0, T2, seed=5126, lean=0.8)
    zc.place(T2 + 2, turn=-90.0)
    zc.place(T2 + 16, turn=78.0)
    zc.pose(T2 + 16, S5.V.ZOMBIE_ARMS, extra={"head": (-14, 0, 0)}, easing="EASE_IN_OUT")
    sfx.at(T2 + 18, "mob/zombie/say2", obj=zc.rig, vol=0.7)
    zc.pose(T3 - 4, S5.V.ZOMBIE_ARMS, extra={"chest": (12, 0, 0), "head": (-8, 0, 0)})
    # пинок: летит с лестницы на север-запад, кувырком назад, об брусчатку
    zc_top = Z + S5.step_top(zc_x)
    n_fly = 32
    land = (zc_x - 1.6, -27.9)
    for k in range(0, n_fly + 1):
        t = k / n_fly
        x = zc_x + (land[0] - zc_x) * t
        y = zc_y + (land[1] - zc_y) * math.sqrt(t)
        z = zc_top + 1.1 * math.sin(math.pi * min(t * 2.2, 1.0) / 2) * (1 - t) - (zc_top - Z) * t * t
        zc.place(T3 + 1 + k, (x, y, max(Z + 0.12, z)), turn=78.0, interp="LINEAR")
        zc.tilt(T3 + 1 + k, -150.0 * t, 0, interp="LINEAR")
    zc.place(T3 + 2 + n_fly, (land[0], land[1], Z + 0.14), turn=78.0)
    zc.tilt(T3 + 2 + n_fly, -90.0, 0)
    zc.pose(T3 + 3, "knocked", easing="EASE_OUT")
    zc._free.append((T3, F1))
    blood.hurt(zc, T3 + 1, dur=10, strength=0.55)
    sfx.at(T3 + 2, "mob/zombie/hurt1", obj=zc.rig, vol=1.0, pitch=0.8)
    t_land = T3 + 2 + n_fly
    sfx.at(t_land, "mob/zombie/wood4", pos=(land[0], land[1], Z), vol=1.0, pitch=0.8)
    particles.burst("ZcDust", (land[0], land[1], Z + 0.2), t_land, kind="chip", count=8,
                    speed=(0.8, 2.0), life=(8, 16), size=(0.06, 0.03))
    blood.spurt("ZcLand", (land[0], land[1], Z + 0.3), t_land, (0.3, 0.4, 1.0), count=14,
                speed=(1.0, 2.6), palette=blood.DARK, seed=5127)
    zc.finish(ground=False)
    quick_die(zc, t_land + 8, back=None)

    # скелет: оборачивается, натягивает лук — и рассыпается
    sk = S5.V.skeleton("SkStair", S5.on_step(SKEL[0], SKEL[1], Z), -90.0, frame=F0)
    from shots.s5_110 import AIM
    sk.pose(F0, AIM)
    sk.pose(T3 - 10, AIM, extra={"arm_up.R": (-90, 0, 40), "arm_lo.R": (-70, 0, 0)})
    sk.place(T3 + 2, turn=-90.0)
    sk.place(T3 + 14, turn=90.0)
    sk.pose(T3 + 14, "idle", extra={"arm_up.L": (-40, 0, -6), "head": (-10, 0, 0)},
            easing="EASE_IN_OUT")
    aim_up = dict(AIM, head=(-18, -16, 0), **{"arm_up.L": (-110, 0, -6)})
    sk.pose(T4 - 12, aim_up, easing="EASE_OUT")
    sfx.at(T4 - 10, "random/bow", obj=sk.rig, vol=0.4, pitch=0.8)
    sk.pose(T4 - 1, aim_up, extra={"arm_up.R": (-108, 0, 40), "arm_lo.R": (-72, 0, 0)})
    sk.finish()
    gore.shatter(sk, T4, push=(-1.6, 0.6, 1.2), seed=5128)
    sfx.at(T4, "mob/skeleton/death", obj=sk.rig, vol=0.9)
    for k in range(5):
        sfx.at(T4 + 8 + k * 7, "mob/skeleton/step" + str(1 + k % 4), pos=(SKEL[0] - k * 0.8, Y, Z + 9 - k * 0.8),
               vol=0.5, pitch=rnd.uniform(1.1, 1.4))

    # ================= рыцари =================
    knights = []
    for i, (nm, skin, x, y, turn) in enumerate(KNIGHTS):
        k = S5.knight(nm, skin, shield=True, loc=S5.on_step(x, y, Z), turn=turn)
        k.pose(F0, "guard")
        knights.append(k)
    k0, k1, k2 = knights
    # K0 (лицом вверх) держит щит против скелета, потом опускает: что это было?
    k0.pose(F0 + 6, "guard", extra={"chest": (-8, 0, 0), "arm_up.L": (-84, 0, 10)})
    k0.pose(T4 + 6, "guard", extra={"chest": (-14, 0, 0), "arm_up.L": (-96, 0, 14),
                                    "head": (-10, 0, 0)}, easing="EASE_OUT")
    k0.pose(T4 + 30, "idle", extra={"head": (-20, 0, 0), "arm_up.L": (-20, 0, 10)},
            easing="EASE_IN_OUT")
    k0.face(T4 + 30, brows="up", mouth=0.4)
    # K1, K2 рубятся с нижними зомби
    for k, seed in ((k1, 5130), (k2, 5131)):
        r = random.Random(seed)
        f = 10 + r.randint(0, 12)
        while f < F1 - 30:
            end = k.swing(f, r.choice(["slash", "thrust", "chop"]), base="guard",
                          speed=r.uniform(0.95, 1.2))
            k.pose(end + 3, "guard")
            f = end + r.randint(12, 22)
        k.face(10, brows="angry", lids=0.25)
    for k in knights:
        k.life(F0, F1, seed=5140 + knights.index(k), amount=0.35)
        k.finish()

    # нижние зомби: K1 добивает первого в E
    for j, (nm, x, y) in enumerate(LOWER):
        z = S5.V.zombie(nm, S5.on_step(x, y, Z), 90.0, frame=F0, eyes_glow=4.0)
        S5.zombie_push(z, F0, F1 if j else T_E + 18, seed=5150 + j, lean=0.8)
        if j == 0:
            blood.spurt("ZD1Blood", tuple(blood.wound_point(z, "chest", (0, 0.1, -0.13))(T_E + 20)),
                        T_E + 20, (-0.6, 0.3, 0.5), count=14, palette=blood.DARK, seed=5152)
        z.finish()
        if j == 0:
            quick_die(z, T_E + 20, back=-40.0)

    # ================= камеры =================
    camA = S5.camera("CamA", 28)
    S5.look.camera_move(camA, [
        (F0, (24.4, -27.6, Z + 13.1), (24.5, -32.2, Z + 13.2), 28),
        (T_B - 1, (24.1, -27.8, Z + 13.0), (24.0, -32.2, Z + 12.9), 28),
    ], shake=0.02, seed=5160)
    S5.jolt(camA, T1 + 1, amp=0.04, dur=8, seed=1)
    camB = S5.camera("CamB", 26)
    S5.look.camera_move(camB, [
        (T_B, (21.25, -31.2, Z + 10.7), (23.6, -32.1, Z + 13.1), 26),
        (T_C - 1, (21.1, -31.15, Z + 10.6), (23.0, -31.6, Z + 12.2), 26),
    ], shake=0.02, seed=5161)
    S5.jolt(camB, T2 + 1, amp=0.04, dur=8, seed=2)
    camC = S5.camera("CamC", 24)
    S5.look.camera_move(camC, [
        (T_C, (21.6, -23.6, Z + 6.2), (22.2, -31.6, Z + 10.4), 24),
        (T3 + 4, (21.5, -23.8, Z + 6.0), (22.0, -31.0, Z + 9.6), 24),
        (T_D - 1, (21.3, -24.2, Z + 4.4), (20.6, -28.6, Z + 2.0), 26),
    ], shake=0.015, seed=5162)
    camD = S5.camera("CamD", 26)
    S5.look.camera_move(camD, [
        (T_D, (18.75, -31.25, Z + 9.3), (21.6, -32.1, Z + 10.4), 26),
        (T_E - 1, (18.6, -31.2, Z + 9.2), (20.8, -32.1, Z + 9.4), 26),
    ], shake=0.015, seed=5163)
    S5.jolt(camD, T4 + 1, amp=0.05, dur=10, seed=3)
    camE = S5.camera("CamE", 24)
    S5.look.camera_move(camE, [
        (T_E, (20.4, -25.2, Z + 4.6), (21.2, -32.0, Z + 10.8), 24),
        (F1, (20.6, -25.8, Z + 4.9), (21.2, -32.0, Z + 11.0), 26),
    ], shake=0.01, seed=5164)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD), (T_E, camE)])
    _ = (w, f, items)
    return dict(frames=(F0, F1))
