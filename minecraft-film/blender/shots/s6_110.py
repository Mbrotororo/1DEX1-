"""s6_110 · Вниз, во двор (6 с = 144 кадра). Снаружи, красная ночь. Конец сцены 6.

A (1–34): низко из водостока: 1DEX1 лежит на скате. Сверху падает
Хранительница — перед самой крышей бьёт посохом: взрыв листьев гасит удар,
она приземляется на одно колено рядом с ним.
B (35–89): сбоку: подаёт ему руку, рывком ставит на ноги. Кивок. Посохом —
вдоль стока, туда.
C (90–112): глазами 1DEX1 — вверх, на окно башни: на подоконнике Херобрин.
Белые глаза вспыхивают, красный меч медленно поднимается на них.
D (113–144): вдоль стока: оба бегут прочь и прыгают с края крыши вниз.
"""

from mcfilm import debris, look, props3d, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6
from shots.s6_080 import EGG_ARM
from shots.s6_090 import HUG, LIE, SLOPE, landing
from shots.s6_100 import along

F0, F1 = 1, 144
T_B, T_C, T_D = 35, 90, 113
KL = (-12.1, 36.9)              # она приземляется на скат (ступенька — верх Z+11,5)
KH = (-12.3, 37.66)             # спускается в сток (Z+10,5) — подаёт руку
EDGE_X = -10.15                 # конец крыши зала: дальше — проулок, 10 м вниз


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABCD"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"]), (T_D, cams["D"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0)
    Z, G = env["Z"], env["G"]
    egg, light = env["egg"], env["egg_light"]
    S5.key_visible(env["glass"], F0, False)
    _, _, STOP, _, t_slide = landing(Z, G)
    GUT = Z + 10.5                                   # дно стока

    # ================= Хранительница =================
    P0 = (-10.6, 34.6, Z + 25.0)
    T_KL = 14
    k = S6.keeper(frame=F0, loc=P0, turn=S6.hd(P0[:2], STOP[:2]))
    k.free(F0, T_KL + 1)
    k.pose(F0, "idle", extra={"chest": (10, 0, 0), "head": (20, 0, 0),
                              "arm_up.L": (-150, 0, -14), "arm_lo.L": (-10, 0, 0),
                              "arm_up.R": (-120, 0, 20), "arm_lo.R": (-20, 0, 0),
                              "leg_up.R": (-30, 0, 0), "leg_lo.R": (40, 0, 0)})
    k.face(F0, brows="angry", lids=0.0, mouth=0.3)
    for i in range(T_KL - F0 + 1):
        t = i / (T_KL - F0)
        e = 0.35 * t + 0.65 * t * t                  # падает быстрее и быстрее
        k.place(F0 + i, (P0[0] + (KL[0] - P0[0]) * t, P0[1] + (KL[1] - P0[1]) * t,
                         P0[2] + (Z + 11.5 - P0[2]) * e), interp="LINEAR")
    # перед крышей — посох вниз: листья гасят удар
    k.pose(T_KL - 4, "idle", extra=S6.STAFF_DOWN)
    debris.blast("KeeperLeaves", (KL[0], KL[1], Z + 11.7), T_KL - 1,
                 textures=("azalea_leaves", "moss_block"), count=34, speed=(1.5, 4.5), up=0.7,
                 size=(0.05, 0.12), life=2.0, seed=6110, floor=Z + 10.6)
    sfx.at(T_KL - 1, "dig/grass2", pos=(*KL, Z + 11.7), vol=1.0, pitch=0.7)
    sfx.at(T_KL, "dig/grass4", pos=(*KL, Z + 11.7), vol=0.9, pitch=0.9)
    sfx.at(T_KL, "synth/thud", obj=k.rig, vol=0.6, pitch=1.2)
    # на одно колено, посох в крышу
    k.pose(T_KL, "kneel", extra={**S6.STAFF_DOWN, "head": (-6, 0, 0)})
    k.pose(T_KL + 10, "kneel", extra={**S6.STAFF_DOWN, "head": (-14, -20, 0)},
           easing="EASE_IN_OUT")
    k.face(T_KL + 4, brows="down", lids=0.1, mouth=0.0)
    # встаёт и спускается в сток — к нему
    k.pose(T_KL + 18, "hold", easing="EASE_OUT")
    f = k.walk(T_KL + 20, [(*KL, Z + 11.5), (*KH, GUT)], speed=1.4)
    to_dx = S6.near(k._turn, S6.hd(KH, (STOP[0], 37.0)))
    k.place(f + 2, turn=to_dx)
    T_HAND = max(f + 4, 46)
    HAND = {"arm_up.L": (-84, 0, 14), "arm_lo.L": (-12, 0, 0), "chest": (14, 0, 0),
            "head": (14, 0, 0)}
    k.pose(T_HAND, "hold", extra=HAND, easing="EASE_OUT")
    k.face(T_HAND, brows="up", lids=0.0, mouth=0.1)
    T_PULL = T_HAND + 8
    k.pose(T_PULL + 4, "hold", extra={**HAND, "chest": (-10, 0, 0), "arm_lo.L": (-50, 0, 0)},
           easing="EASE_IN")
    sfx.at(T_PULL + 2, "dig/cloth2", obj=k.rig, vol=0.7)
    k.pose(T_PULL + 14, "hold", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    # посохом — вдоль стока, на восток
    T_POINT = T_PULL + 22
    to_e = S6.near(k._turn, 90.0)
    POINT = {"arm_up.R": (-88, 0, 0), "arm_lo.R": (-6, 0, 0), "head": (0, 24, 0)}
    k.pose(T_POINT, "hold", extra=POINT, easing="EASE_OUT")
    k.face(T_POINT, brows="down", lids=0.0, mouth=0.0)
    k.pose(T_POINT + 14, "hold", easing="EASE_IN_OUT")
    # бегут: она первая
    T_RUN = T_D + 2
    k.place(T_RUN - 4, turn=to_e)
    f = k.walk(T_RUN, [(*KH, GUT), (EDGE_X - 0.3, 37.7, GUT)], speed=5.0)
    k.free(f, F1)
    k.hop_to(f, (EDGE_X + 1.6, 37.7, Z + 6.5), height=0.4, n_air=12, crouch=1)
    k.life(T_KL + 20, T_RUN - 6, seed=6111, amount=0.2, gaze=False)
    k.finish()

    # ================= 1DEX1 =================
    a = S6.dex(frame=F0, loc=STOP, turn=t_slide, axe=False)  # топор за спиной
    a.free(F0, F1)
    a.tilt(F0, SLOPE, 0)
    a.pose(F0, {**LIE, "head": (-34, 10, 0)})
    a.face(F0, brows="up", mouth=0.4, lids=0.0)
    a.blink(T_KL - 2)
    a.pose(T_KL + 3, {**LIE, "head": (10, -34, 0)}, easing="EASE_IN_OUT")
    a.face(T_KL + 3, brows="up", mouth=0.3, lids=0.0)
    a.face(T_KL + 16, brows="sad", mouth=0.25, lids=0.2)      # уф, своя
    # тянет к ней свободную руку — она дёргает — встал
    a.pose(T_HAND + 2, {**LIE, "head": (16, -30, 0), "arm_up.R": (-100, 0, -28),
                        "arm_lo.R": (-14, 0, 0)}, easing="EASE_IN_OUT")
    a.tilt(T_PULL, SLOPE, 0)
    a.place(T_PULL, STOP)
    STAND = (STOP[0], 37.72, GUT)
    a.tilt(T_PULL + 10, 6, 0, interp="BEZIER")
    a.tilt(T_PULL + 14, 0, 0)
    a.place(T_PULL + 10, STAND)
    a.pose(T_PULL + 8, "hold", extra={**HUG, "arm_up.R": (-70, 0, -20), "head": (10, -20, 0)})
    a.pose(T_PULL + 14, "hold", extra={**HUG, "head": (0, -20, 0)}, easing="EASE_OUT")
    sfx.mark(a.rig, T_PULL + 12, "step", amp=0.7)
    a.place(T_PULL + 12, turn=t_slide)
    a.place(T_PULL + 20, turn=S6.near(t_slide, S6.hd(STAND[:2], KH)))
    a.pose(T_PULL + 22, "hold", extra={**HUG, "head": (12, 0, 0)}, easing="EASE_IN_OUT")
    a.pose(T_PULL + 27, "hold", extra={**HUG, "head": (-2, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_PULL + 22, brows="up", mouth=0.1, lids=0.0)
    # вверх — на окно
    T_UP = T_C - 4
    a.pose(T_UP + 4, "hold", extra={**HUG, "head": (-46, 0, 0), "chest": (-14, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_UP + 4, brows="up", mouth=0.2, lids=0.0)
    a.pose(T_D - 2, "hold", extra={**HUG, "head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_D - 2, brows="angry", mouth=0.0, lids=0.0)
    # за ней — бегом и вниз
    a.place(T_RUN, turn=S6.near(a._turn, 90.0))
    f = a.walk(T_RUN + 4, [STAND, (EDGE_X - 0.3, 37.7, GUT)], speed=5.0, extra=HUG)
    a.hop_to(f, (EDGE_X + 1.6, 37.7, Z + 6.5), height=0.4, n_air=12, crouch=1, extra=HUG)
    a.life(T_PULL + 16, T_RUN - 2, seed=6112, amount=0.2, gaze=False)
    a.finish()
    held = S6.egg_hold(egg, a, F0, loc=EGG_ARM)
    S6.light_to_held(light, held, F0)
    beats = [6, 26, 46, 66, 84, 98, 112, 124, 136]
    props3d.egg_heartbeat(egg, light, beats, peak=10.0)

    # ================= Херобрин на подоконнике =================
    HB_SILL = along(7.55)
    hb = S6.villain("herobrine", frame=F0, loc=(*along(5.25), G), turn=S6.hd(along(5.25), HB_SILL))
    V.eyes_glow(hb.ch, F0, strength=20.0, start=20.0, dur=1)
    hb.pose(F0, "idle", extra={"head": (34, 0, 0), "chest": (8, 0, 0)})
    hb.face(F0, brows="angry", lids=0.1)
    f = hb.hop_to(40, (*HB_SILL, Z + 42.0), height=0.35, n_air=9, crouch=3)
    hb.pose(f + 2, "idle", extra={"head": (40, 0, 0), "chest": (6, 0, 0)}, easing="EASE_OUT")
    # меч медленно поднимается и указывает на них
    hb.pose(T_C + 6, "idle", extra={"head": (40, 0, 0), "chest": (6, 0, 0)})
    hb.pose(T_C + 18, "idle", extra={"head": (36, 0, 0), "chest": (4, 0, 0),
                                     "arm_up.R": (-80, 0, -6), "arm_lo.R": (-4, 0, 0)},
            easing="EASE_IN_OUT")
    V.eyes_glow(hb.ch, T_C + 8, strength=45.0, start=20.0, dur=5)
    hb.life(F0, F1, seed=6113, amount=0.06, gaze=False, blinks=False)
    hb.finish()

    # ================= камеры =================
    # A: низко из стока: он лежит, она падает сверху и садится на колено
    look.camera_move(cams["A"], [
        (F0, (-15.6, 37.7, Z + 11.9), (-11.4, 35.6, Z + 17.0), 20),
        (T_KL, (-15.6, 37.7, Z + 11.9), (-12.3, 36.8, Z + 12.6), 22),
        (T_B - 1, (-15.55, 37.7, Z + 11.95), (-12.6, 37.0, Z + 12.1), 24),
    ], ease="EASE_OUT", shake=0.01, seed=6114)
    # B: сбоку с востока: рука, рывок, кивок, посох — туда
    look.camera_move(cams["B"], [
        # с конька у края крыши, сверху наискосок: оба в рост и не заслоняют друг друга
        (T_B, (-10.4, 35.9, Z + 13.5), (-12.7, 37.4, Z + 11.5), 24),
        (T_PULL + 12, (-10.4, 35.92, Z + 13.5), (-12.6, 37.6, Z + 11.7), 24),
        (T_C - 1, (-10.42, 35.95, Z + 13.48), (-12.6, 37.6, Z + 11.85), 26),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6115)
    # C: его глазами — вверх, на окно: Херобрин на подоконнике
    look.camera_move(cams["C"], [
        (T_C, (STOP[0] + 0.1, 37.6, Z + 12.2), (*along(7.55), Z + 43.4), 80),
        (T_D - 1, (STOP[0] + 0.1, 37.6, Z + 12.2), (*along(7.55), Z + 43.5), 95),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6116)
    # D: вдоль стока, с запада: бегут прочь и прыгают вниз
    look.camera_move(cams["D"], [
        (T_D, (-18.5, 37.7, Z + 14.2), (-11.6, 37.6, Z + 11.5), 26),
        (F1, (-18.45, 37.7, Z + 14.15), (-10.8, 37.6, Z + 11.0), 24),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6117)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
