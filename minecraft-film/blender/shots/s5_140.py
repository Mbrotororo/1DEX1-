"""s5_140 · Внутрь пробираются (10 с = 240 кадров).

A (1–70): узкий проход между залом Ордена и башней яйца: Призрак выходит
прямо из каменной стены зала — полупрозрачный, светится холодным — и плывёт
к башне.
B (71–120): у двери башни дремлют два часовых. У подножия стены, в тени,
растекается чёрная лужа — из неё медленно поднимается Тень.
C (121–176): сбоку: из стены башни за спиной правого часового выходит
Призрак; Тень встаёт за левым. Одновременно: холодная ладонь Призрака —
на шлем, ребро ладони Тени — по шее. Часовые бесшумно валятся ничком.
Злодеи переглядываются.
D (177–240): спереди: Призрак и Тень перешагивают через часовых и уходят в
тёмную дверь башни.
"""

import random

from mcfilm import particles, sfx

from shots import s5_common as S5

F0, F1 = 1, 240
T_B, T_C, T_D = 71, 121, 177
T_POOL, T_RISE = 78, 88
T_OUT = 122                      # Призрак выходит из стены башни
T_TOUCH, T_HIT = 140, 142
SL = (-2.3, 14.35)
SR = (2.3, 14.35)
GHOST_WALL = (-13.8, 29.2)       # внутри зала → на восток сквозь стену x = -12


def collapse(k, frame, *, seed=0):
    """Часовой обмякает и валится ничком (вперёд, на юг)."""
    x, y, z = k._loc
    k.pose(frame, "idle", extra={"head": (-22, 0, 0), "arm_up.R": (-6, 0, -10),
                                 "arm_up.L": (-6, 0, 10)}, easing="EASE_OUT")
    k.pose(frame + 6, "crouch", extra={"head": (20, 0, 0), "chest": (20, 0, 0),
                                       "arm_up.R": (10, 0, -6), "arm_up.L": (10, 0, 6)},
           easing="EASE_IN")
    k.tilt(frame + 6, 0, 0)
    k.place(frame + 6, (x, y, z))
    k.tilt(frame + 16, 84, 0, interp="BEZIER")
    k.place(frame + 16, (x, y + 0.1, z + 0.16))
    k.pose(frame + 16, "sprawl", easing="EASE_IN")
    k._free.append((frame + 7, 10 ** 6))
    sfx.at(frame + 16, "dig/gravel" + str(1 + seed % 4), obj=k.rig, vol=0.45, pitch=0.8)


def build():
    env = S5.siege(F0, F1, moon_el=34.0, alarm=0.6)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5140)

    # ================= часовые =================
    ks = []
    for nm, skin, p, seed in (("SentL", "knight_04", SL, 1), ("SentR", "knight_09", SR, 2)):
        k = S5.knight(nm, skin, loc=(p[0], p[1], Z), turn=0.0)
        k.pose(F0, "idle", extra={"chest": (8, 0, 0), "head": (16, 0, 0)})
        k.face(F0, lids=0.5, brows="sad")
        ks.append(k)
    sl, sr = ks
    sl.pose(96, "yawn", easing="EASE_OUT")
    sl.face(100, mouth=1.0, lids=0.9)
    sl.pose(112, "idle", extra={"chest": (8, 0, 0), "head": (18, 0, 0)}, easing="EASE_IN_OUT")
    sl.face(114, mouth=0.05, lids=0.6)
    sr.pose(60, "idle", extra={"chest": (10, 0, 0), "head": (24, 6, 0)}, easing="EASE_IN_OUT")
    sr.pose(T_TOUCH - 8, "idle", extra={"chest": (10, 0, 0), "head": (26, 6, 0)})
    sl.pose(T_HIT - 6, "idle", extra={"chest": (8, 0, 0), "head": (18, 0, 0)})
    collapse(sr, T_TOUCH, seed=1)
    collapse(sl, T_HIT, seed=2)
    for k in ks:
        k.life(F0, T_TOUCH - 2, seed=5141 + ks.index(k), amount=0.25)
        k.finish()

    # ================= Призрак =================
    g = S5.villain("ghost", loc=(GHOST_WALL[0], GHOST_WALL[1], Z), turn=90.0, frame=F0)
    S5.V.ghost(g.ch, alpha=0.5)
    f = g.walk(F0 + 6, [(GHOST_WALL[0], GHOST_WALL[1], Z), (-10.6, 29.0, Z), (-9.3, 28.0, Z)],
               speed=1.7, ease=0.4)
    sfx.at(20, "portal/trigger", pos=(-11.0, 29.1, Z + 1.2), vol=0.2, pitch=1.6, dur=2.0)
    sc = S5.bpy.context.scene
    fx = g.fcurve("location", 0)
    f_wall = next(fr for fr in range(F0, f) if fx.evaluate(fr) >= -11.4)
    particles.burst("GhostWall", (-11.0, 29.1, Z + 1.2), f_wall, kind="poof", count=8,
                    speed=(0.2, 0.6), life=(14, 26), size=(0.14, 0.3), gravity=0.3)
    S5.hide_from(g, T_B)
    # из стены башни за правым часовым
    S5.show_from(g, T_OUT)
    g.place(T_OUT, (SR[0] + 0.15, 15.7, Z), turn=0.0)
    g.walk(T_OUT + 2, [(SR[0] + 0.15, 15.7, Z), (SR[0] + 0.12, 14.85, Z)], speed=0.8, ease=0.3)
    particles.burst("GhostKeep", (SR[0] + 0.15, 15.05, Z + 1.3), T_OUT + 6, kind="poof", count=6,
                    speed=(0.2, 0.5), life=(14, 24), size=(0.12, 0.26), gravity=0.3)
    touch = {"arm_up.R": (-120, 0, 14), "arm_lo.R": (-20, 0, 0), "head": (14, 0, 0),
             "chest": (8, 0, 0)}
    g.pose(T_TOUCH - 8, "idle", extra=touch, easing="EASE_OUT")
    g.pose(T_TOUCH + 4, "idle", extra=dict(touch, **{"arm_up.R": (-100, 0, 14)}))
    g.pose(T_TOUCH + 14, "idle", easing="EASE_IN_OUT")
    particles.burst("Chill", (SR[0], 14.4, Z + 1.75), T_TOUCH, kind="poof", count=10,
                    speed=(0.3, 0.9), life=(10, 20), size=(0.08, 0.2), gravity=-0.2)
    sfx.at(T_TOUCH, "random/fizz", obj=g.rig, vol=0.25, pitch=0.6)
    # переглядываются, уходят в дверь
    g.pose(164, "idle", extra={"head": (0, 40, 0)}, easing="EASE_IN_OUT")
    g.pose(176, "idle", extra={"head": (0, 0, 0)}, easing="EASE_IN_OUT")
    g.place(T_D + 2, turn=0.0)
    g.walk(T_D + 4, [(SR[0] + 0.12, 14.85, Z), (0.6, 14.5, Z), (0.0, 15.35, Z)],
           speed=1.6, ease=0.3)
    S5.V.hover(g, F0, F1, height=0.1, amp=0.05, period=56, seed=5142)
    g.life(F0, F1, seed=5143, amount=0.3, blinks=False)
    g.finish(ground=False)

    # ================= Тень =================
    sh = S5.villain("shadow", loc=(-2.75, 14.55, Z - 1.95), turn=0.0, frame=F0)
    S5.hide_from(sh, F0 + 1)
    S5.show_from(sh, T_RISE)
    sh.pose(F0, "idle", extra={"head": (20, 0, 0), "chest": (14, 0, 0)})
    sh.place(T_RISE, (-2.75, 14.55, Z - 1.95), turn=60.0)
    sh.place(T_RISE + 26, (-2.75, 14.55, Z), turn=60.0, interp="BEZIER")
    sh.pose(T_RISE + 26, "idle", extra={"head": (6, 0, 0)}, easing="EASE_OUT")
    sh._free.append((T_RISE, T_RISE + 26))
    particles.smoke("ShadowPool", (-2.75, 14.55, Z + 0.05), (T_POOL, T_RISE + 40), kind="dark_smoke",
                    rate=8.0, life=(20, 40), rise=0.35, drift=(0.05, 0.0), size=(0.5, 1.1),
                    spread=0.45, seed=5144)
    sfx.at(T_RISE, "portal/trigger", obj=sh.rig, vol=0.15, pitch=0.5, dur=2.5)
    # встаёт за левым часовым
    sh.walk(T_RISE + 30, [(-2.75, 14.55, Z), (-2.62, 14.88, Z)], speed=0.6, ease=0.3)
    sh.place(T_HIT - 10, turn=-20.0)
    chop_up = {"arm_up.R": (-150, 0, 40), "arm_lo.R": (-60, 0, 0), "chest": (-4, 14, 0)}
    chop = {"arm_up.R": (-70, 0, -10), "arm_lo.R": (-10, 0, 0), "chest": (12, -16, 0)}
    sh.pose(T_HIT - 6, "idle", extra=chop_up, easing="EASE_OUT")
    sh.pose(T_HIT, "idle", extra=chop, easing="EASE_IN")
    sfx.at(T_HIT, "entity/player/attack/weak", obj=sh.rig, vol=0.35)
    sh.pose(T_HIT + 14, "idle", easing="EASE_IN_OUT")
    sh.place(160, turn=-20.0)
    sh.place(168, turn=50.0)
    sh.pose(168, "idle", extra={"head": (0, -20, 0)}, easing="EASE_IN_OUT")
    sh.walk(T_D + 8, [(-2.62, 14.88, Z), (-1.2, 14.2, Z), (0.0, 14.3, Z), (0.0, 14.9, Z)],
            speed=1.6, ease=0.3)
    sh.life(F0, F1, seed=5145, amount=0.3, blinks=False)
    sh.finish()

    # ================= камеры =================
    camA = S5.camera("CamA", 24)
    S5.look.camera_move(camA, [
        (F0, (-7.4, 27.0, Z + 1.45), (-11.4, 29.2, Z + 1.5), 24),
        (T_B - 1, (-7.5, 26.6, Z + 1.5), (-9.4, 27.4, Z + 1.3), 26),
    ], shake=0.01, seed=5150)
    camB = S5.camera("CamB", 30)
    S5.look.camera_move(camB, [
        (T_B, (-2.9, 10.4, Z + 0.85), (-2.4, 14.3, Z + 1.0), 30),
        (T_C - 1, (-2.8, 10.6, Z + 0.95), (-2.5, 14.4, Z + 1.35), 32),
    ], shake=0.008, seed=5151)
    camC = S5.camera("CamC", 30)
    S5.look.camera_move(camC, [
        (T_C, (4.6, 13.4, Z + 1.55), (-0.4, 14.6, Z + 1.3), 30),
        (T_D - 1, (4.5, 13.2, Z + 1.5), (-0.4, 14.3, Z + 0.9), 30),
    ], shake=0.008, seed=5152)
    camD = S5.camera("CamD", 28)
    S5.look.camera_move(camD, [
        (T_D, (0.35, 8.6, Z + 1.6), (0.0, 14.6, Z + 1.0), 28),
        (F1, (0.3, 9.4, Z + 1.55), (0.0, 15.0, Z + 1.3), 30),
    ], shake=0.008, seed=5153)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    _ = (w, rnd, sc)
    return dict(frames=(F0, F1))
