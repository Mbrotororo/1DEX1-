"""s6_050 · Яйцо не даётся Багровому (17 с = 408 кадров). «The Descent».

Багровый отбрасывает копьё (грохот по камню), потирает руки и крадётся
вдоль запада мимо Хранительницы. Вскакивает на полублок у постамента,
жадно тянет обе руки…
ХЛОП — яйца нет, руки хватают воздух. «Тук-тук» за спиной: яйцо на полу у
юго-западного окна. Прыжок «рыбкой» — ХЛОП перед самым носом, плюх животом.
«Тук-тук»: яйцо на подоконнике юго-восточного окна. Он вскакивает, бежит
через всю комнату, прыгает на подоконник — ХЛОП — и впечатывается лицом в
стекло. «Тук-тук» с перил лестничного проёма. Спрыгивает, бежит, ныряет —
яйцо само спрыгивает с перил в проём, а он плюхается животом на перила и
повисает над пролётом. Внизу по ступеням: «тук… тук… тук» — яйцо скачет вниз.

Херобрин провожает всё это взглядом, закрывает глаза и качает головой —
Двойник за ним. Хранительница едва заметно улыбается.

Камеры: A общий с юга; B с пола за яйцом у окна (прыжок «рыбкой» на нас);
C от его ног через комнату на юго-восточное окно; D снаружи сквозь стекло;
E сверху над проёмом; F из пролёта лестницы вверх; G Хранительница и Херобрин.
"""

import math

from mcfilm import anim, look, props3d, sets, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6

F0, F1 = 1, 408
CR0 = (-1.85, 25.9)               # где Багровый в конце s6_040 (ещё идёт)
LANCE_LAND = (-2.75, 26.15)       # копьё на полу (справа от него, запад)
CR_STOP = (-1.3, 22.55)           # на полу у западного полублока
ON_RING = (-0.45, 22.5)           # на западном полублоке у постамента
EGG_A = (-2.6, 19.3)              # хлоп 1: пол у юго-западного окна
SILL_AT = (4.92, 18.08)           # где он приземлится на юго-восточный подоконник
TAKEOFF = (2.35, 21.3)            # разбег к перилам кончается здесь
RAIL_EGG = S6.polar(-10.0, 3.85)  # хлоп 3: яйцо на перилах проёма (верх Z+41.5)


def _unit(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    return dx / d, dy / d


def _lerp(p, q, t):
    return tuple(p[i] + (q[i] - p[i]) * t for i in range(len(p)))


def _yaw(pos, turn, target, lim=70.0):
    """Поворот головы (градусы, + налево) от направления turn на точку target."""
    y = (S6.hd(pos, target) - turn + 180.0) % 360.0 - 180.0
    return max(-lim, min(lim, y))


DIVE = {"arm_up.R": (-184, 0, 0), "arm_lo.R": (0, 0, 0),
        "arm_up.L": (-184, 0, -6), "arm_lo.L": (0, 0, 0),
        "leg_up.R": (12, 0, 0), "leg_up.L": (8, 0, 0), "head": (-34, 0, 0)}
PRONE = {**DIVE, "head": (-66, 0, 0)}
# повис животом на перилах: грудь и голова свешиваются в пролёт, руки висят
HANG = {"chest": (38, 0, 0), "head": (46, 0, 0),
        "arm_up.R": (-96, 0, 10), "arm_lo.R": (-6, 0, 0),
        "arm_up.L": (-92, 0, -10), "arm_lo.L": (-6, 0, 0),
        "leg_up.R": (6, 0, 0), "leg_up.L": (2, 0, 0)}
# жадно потирает руки перед грудью
GREED = {"arm_up.R": (-42, 0, 22), "arm_lo.R": (-58, 0, 0),
         "arm_up.L": (-42, 0, -22), "arm_lo.L": (-58, 0, 0), "chest": (6, 0, 0)}


def build():
    names = "ABCDEFG"
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in names}
    env = S6.room(F0, F1, view=None, beats=(), aura_rate=0)
    Z, G = env["Z"], env["G"]
    R = Z + S2.RING                       # верх полублоков (и перил проёма)
    egg, light = env["egg"], env["egg_light"]
    props3d.egg_light_follow(egg, light)
    ped = (S6.C[0], S6.C[1], Z + 42.0)
    egg_a = (*EGG_A, G)
    egg_se = (*S2.EGG_SILL_SE, Z + 42.0)
    egg_rail = (*RAIL_EGG, R)
    steps = [sets.keep_point(float(i), Z) for i in (35, 34, 33, 32)]

    # ================= Багровый =================
    cr = S6.villain("crimson", frame=F0, loc=(*CR0, G), turn=S6.hd(CR0, CR_STOP))
    cr.pose(F0, "hold", extra={"head": (-6, 0, 0), "chest": (-4, 0, 0)})
    cr.face(F0, brows="angry", mouth=0.45)
    # копьё — в сторону, не глядя (вправо, на запад)
    T_TOSS = 9
    cr.pose(T_TOSS - 5, "hold", extra={"arm_up.R": (-62, 0, 30), "arm_lo.R": (-24, 0, 0)},
            easing="EASE_IN_OUT")
    cr.pose(T_TOSS, "idle", extra={"arm_up.R": (-28, 0, 72), "arm_lo.R": (-6, 0, 0)},
            easing="EASE_OUT")
    lance = getattr(cr, "weapon", None)
    if lance is not None:
        fr = S5.drop_item(lance, T_TOSS, (*LANCE_LAND, G + 0.05), rot=(0.0, 0.0, -60.0),
                          fall=12, via=(-2.55, 26.15, G + 1.25), spin=(0.0, 0.0, 160.0),
                          sound="dig/wood1", vol=0.6)
        fr["grip_free"] = 0
        sfx.at(T_TOSS + 15, "dig/wood3", pos=(*LANCE_LAND, G), vol=0.35, pitch=1.2)
    # крадётся, потирая руки
    t_st = cr.walk(T_TOSS + 4, [(*CR0, G), (-1.75, 23.4, G), (*CR_STOP, G)], speed=1.9,
                   arms=False, extra=GREED)
    t_up = cr.hop_to(t_st + 1, (*ON_RING, R), height=0.22, n_air=6, crouch=3, extra=GREED)
    east = S6.near(cr._turn, 90.0)
    cr.place(t_up + 3, turn=east)
    # медленно тянет обе руки к яйцу
    REACH0 = {**GREED, "chest": (12, 0, 0), "head": (10, 0, 0)}
    REACH = {"chest": (24, 0, 0), "head": (12, 0, 0),
             "arm_up.R": (-72, 0, 12), "arm_lo.R": (-12, 0, 0),
             "arm_up.L": (-72, 0, -12), "arm_lo.L": (-12, 0, 0)}
    cr.pose(t_up + 4, REACH0, easing="EASE_IN_OUT")
    cr.face(t_up + 4, brows="angry", mouth=0.6, lids=0.0)
    T_POP1 = t_up + 24
    cr.pose(T_POP1 - 1, REACH, easing="EASE_IN")
    # ХЛОП — хватает воздух
    GRAB = {**REACH, "chest": (30, 0, 0), "arm_up.R": (-78, 0, 4), "arm_lo.R": (-50, 0, 0),
            "arm_up.L": (-78, 0, -4), "arm_lo.L": (-50, 0, 0)}
    cr.pose(T_POP1 + 3, GRAB, easing="EASE_OUT")
    cr.tilt(T_POP1, 0, 0)
    cr.tilt(T_POP1 + 4, 5, 0)
    cr.tilt(T_POP1 + 10, 0, 0)
    cr.face(T_POP1 + 2, brows="up", mouth=0.3, lids=0.0)
    cr.pose(T_POP1 + 12, {"arm_up.R": (-60, 0, 10), "arm_lo.R": (-50, 0, 0),
                          "arm_up.L": (-60, 0, -10), "arm_lo.L": (-50, 0, 0),
                          "head": (30, 0, 0), "chest": (8, 0, 0)}, easing="EASE_IN_OUT")
    cr.blink(T_POP1 + 14)
    cr.blink(T_POP1 + 19)
    cr.pose(T_POP1 + 20, "idle", extra={"head": (6, 36, 0)}, easing="EASE_IN_OUT")
    cr.pose(T_POP1 + 27, "idle", extra={"head": (6, -30, 0)}, easing="EASE_IN_OUT")
    T_BEAT1 = T_POP1 + 28
    # «тук-тук» за спиной: через правое плечо
    cr.pose(T_POP1 + 34, "idle", extra={"head": (8, -72, 0), "chest": (0, -16, 0)},
            easing="EASE_IN_OUT")
    cr.face(T_POP1 + 32, brows="up", lids=0.0, mouth=0.2)
    cr.place(T_POP1 + 34, turn=east)
    T_TURN = T_POP1 + 40
    to_a = S6.near(east, S6.hd(ON_RING, EGG_A))
    cr.place(T_TURN, turn=to_a)
    cr.pose(T_TURN, "idle", extra={"head": (8, 0, 0)}, easing="EASE_IN_OUT")
    cr.face(T_TURN + 2, brows="angry", mouth=0.5)
    cr.pose(T_TURN + 6, "crouch", extra={"arm_up.R": (30, 0, -8), "arm_up.L": (30, 0, 8)},
            easing="EASE_IN")
    # «рыбкой» на яйцо: ладони — туда, где оно стоит
    F_DIVE, N_AIR = T_TURN + 10, 14
    fa = _unit(ON_RING, EGG_A)
    LAND = (EGG_A[0] - fa[0] * 1.95, EGG_A[1] - fa[1] * 1.95)
    LIE = G + 0.15
    cr.pose(F_DIVE + 4, DIVE, easing="EASE_OUT")
    p0, p1 = (*ON_RING, R), (*LAND, LIE)
    for i in range(N_AIR + 1):
        t = i / N_AIR
        x, y, z = _lerp(p0, p1, t)
        z += 4 * 0.5 * t * (1 - t)
        cr.place(F_DIVE + i, (x, y, z), interp="LINEAR")
        cr.tilt(F_DIVE + i, x=90 * t ** 1.3, interp="LINEAR")
    T_LAND = F_DIVE + N_AIR
    cr.free(F_DIVE + 1, T_LAND - 1)
    T_POP2 = T_LAND - 3                                   # за миг до ладоней
    sfx.mark(cr.rig, F_DIVE, "jump", amp=0.9)
    sfx.at(F_DIVE + 4, "synth/whoosh", obj=cr.rig, vol=0.3, pitch=0.85)
    sfx.mark(cr.rig, T_LAND + 1, "fall")
    sfx.at(T_LAND + 1, "synth/thud", obj=cr.rig, vol=0.75, pitch=0.75)
    cr.place(T_LAND + 2, (*LAND, LIE + 0.06))
    cr.place(T_LAND + 5, (*LAND, LIE))
    cr.tilt(T_LAND + 2, 86, 0)
    cr.tilt(T_LAND + 5, 90, 0)
    cr.pose(T_LAND, {**DIVE, "head": (-62, 0, 0)})
    cr.face(T_LAND, brows="up", lids=0.6, mouth=0.3)
    cr.pose(T_LAND + 12, PRONE, easing="EASE_OUT")
    cr.face(T_LAND + 12, brows="up", lids=0.0, mouth=0.1)
    T_BEAT2 = T_LAND + 14
    # голова — налево, на юго-восточное окно
    cr.pose(T_LAND + 20, {**PRONE, "head": (-62, 40, 0)}, easing="EASE_IN_OUT")
    cr.face(T_LAND + 20, brows="angry", mouth=0.0)
    T_SPR = T_LAND + 24
    cr.tilt(T_SPR, 90, 0)
    cr.place(T_SPR, (*LAND, LIE))
    cr.pose(T_SPR, {**PRONE, "head": (-62, 40, 0)})
    cr.tilt(T_SPR + 2, 85, 0)
    cr.place(T_SPR + 2, (LAND[0] + fa[0] * 0.08, LAND[1] + fa[1] * 0.08, LIE + 0.07))
    cr.tilt(T_SPR + 6, 50, 0)
    cr.place(T_SPR + 6, (LAND[0] + fa[0] * 0.4, LAND[1] + fa[1] * 0.4, G + 0.32))
    cr.pose(T_SPR + 6, dict(anim.POSES["crouch"], **{"arm_up.R": (-150, 0, 8),
                                                   "arm_up.L": (-150, 0, -8),
                                                   "arm_lo.R": (0, 0, 0),
                                                   "arm_lo.L": (0, 0, 0)}))
    cr.tilt(T_SPR + 12, 0, 0)
    UP = (LAND[0] + fa[0] * 0.95, LAND[1] + fa[1] * 0.95)
    cr.place(T_SPR + 12, (*UP, G))
    sfx.mark(cr.rig, T_SPR + 12, "land", amp=0.6)
    cr.pose(T_SPR + 12, "idle", extra={"head": (4, 50, 0)}, easing="EASE_OUT")
    run_pts = [(*UP, G), (-0.3, 20.2, G), (2.6, 20.05, G), (4.0, 19.55, G)]
    to_run = S6.near(to_a, S6.hd(UP, run_pts[1]))
    cr.place(T_SPR + 14, turn=to_a)
    cr.place(T_SPR + 18, turn=to_run)
    cr.pose(T_SPR + 18, "idle", extra={"chest": (10, 0, 0)}, easing="EASE_IN_OUT")
    # через всю комнату — к юго-восточному окну
    T_RUN = T_SPR + 19
    t_re = cr.walk(T_RUN, run_pts, speed=5.0, ease=0.2)
    # прыжок на подоконник (верх Z+42): на вершине — ХЛОП
    t_sill = cr.hop_to(t_re - 1, (*SILL_AT, Z + 42.0), height=0.45, n_air=10, crouch=2,
                       extra={"arm_up.R": (-120, 0, 10), "arm_up.L": (-120, 0, -10)})
    f_off = t_re + 1
    T_POP3 = f_off + 5
    T_SL = f_off + 10                                       # стоит на подоконнике
    # с разгона — лицом в стекло: наклон вперёд, ладони на стекле
    SLAM = {"chest": (10, 0, 0), "head": (-12, 0, 0),
            "arm_up.R": (-150, 0, 26), "arm_lo.R": (-20, 0, 0),
            "arm_up.L": (-150, 0, -26), "arm_lo.L": (-20, 0, 0),
            "leg_up.R": (-30, 0, 0), "leg_lo.R": (40, 0, 0),
            "leg_up.L": (-24, 0, 0), "leg_lo.L": (34, 0, 0), "drop": 3.0}
    cr.pose(T_SL + 1, SLAM, easing="EASE_OUT")
    cr.tilt(T_SL, 0, 0)
    cr.tilt(T_SL + 2, 26, 0, interp="LINEAR")
    cr.tilt(T_SL + 5, 22, 0)
    cr.face(T_SL + 1, brows="up", lids=1.0, mouth=0.35)
    cr.free(T_SL + 1, T_SL + 32)
    sfx.at(T_SL + 2, "synth/thud", obj=cr.rig, vol=0.7, pitch=1.25)
    sfx.at(T_SL + 2, "dig/stone2", obj=cr.rig, vol=0.5, pitch=1.4)
    # сползает по стеклу
    cr.pose(T_SL + 14, {**SLAM, "drop": 6.0, "arm_up.R": (-140, 0, 30),
                        "arm_up.L": (-140, 0, -30)}, easing="EASE_IN_OUT")
    cr.tilt(T_SL + 14, 20, 0)
    cr.face(T_SL + 14, brows="sad", lids=0.5, mouth=0.2)
    T_BEAT3 = T_SL + 18
    # глаза вбок; голова через левое плечо (перила — за спиной слева)
    cr.look(T_BEAT3 + 2, 1)
    cr.face(T_BEAT3 + 2, brows="up", lids=0.0, mouth=0.1)
    cr.tilt(T_BEAT3 + 8, 0, 0)
    cr.pose(T_BEAT3 + 8, "crouch", extra={"head": (0, 70, 0), "chest": (0, 18, 0)},
            easing="EASE_IN_OUT")
    cr.look(T_BEAT3 + 10, 0)
    cr.face(T_BEAT3 + 12, brows="angry", mouth=0.0)
    # спрыгивает и бежит к проёму
    T_DOWN = T_BEAT3 + 14
    t_d2 = cr.hop_to(T_DOWN, (3.9, 19.7, G), height=0.25, n_air=8, crouch=2)
    t_r2 = cr.walk(t_d2, [(3.9, 19.7, G), (2.5, 20.5, G), (*TAKEOFF, G)], speed=4.6, ease=0.2)
    to_rail = S6.near(cr._turn, S6.hd(TAKEOFF, RAIL_EGG))
    cr.place(t_r2 + 4, turn=to_rail)
    cr.pose(t_r2 + 4, "crouch", extra={"arm_up.R": (30, 0, -8), "arm_up.L": (30, 0, 8)},
            easing="EASE_IN")
    # нырок на перила: ноги на полублоке, живот на краю, грудь над пролётом
    F_DIVE2, N_AIR2 = t_r2 + 7, 10
    fr2 = _unit(TAKEOFF, RAIL_EGG)
    ROOT2 = (RAIL_EGG[0] - fr2[0] * 0.55, RAIL_EGG[1] - fr2[1] * 0.55)
    cr.pose(F_DIVE2 + 3, DIVE, easing="EASE_OUT")
    q0, q1 = (*TAKEOFF, G), (*ROOT2, R + 0.15)
    for i in range(N_AIR2 + 1):
        t = i / N_AIR2
        x, y, z = _lerp(q0, q1, t)
        z += 4 * 0.45 * t * (1 - t)
        cr.place(F_DIVE2 + i, (x, y, z), interp="LINEAR")
        cr.tilt(F_DIVE2 + i, x=90 * t ** 1.2, interp="LINEAR")
    T_LAND2 = F_DIVE2 + N_AIR2
    cr.free(F_DIVE2 + 1, F1)
    sfx.mark(cr.rig, F_DIVE2, "jump", amp=0.9)
    sfx.at(F_DIVE2 + 3, "synth/whoosh", obj=cr.rig, vol=0.3, pitch=0.95)
    sfx.at(T_LAND2 + 1, "synth/thud", obj=cr.rig, vol=0.8, pitch=0.7)
    sfx.mark(cr.rig, T_LAND2 + 1, "fall")
    cr.place(T_LAND2 + 2, (*ROOT2, R + 0.2))
    cr.place(T_LAND2 + 5, (*ROOT2, R + 0.15))
    cr.pose(T_LAND2, {**DIVE, "head": (-50, 0, 0)})
    cr.face(T_LAND2, brows="up", lids=0.6, mouth=0.4)
    # свесился: грудь, голова и руки — вниз, в пролёт
    cr.pose(T_LAND2 + 10, HANG, easing="EASE_OUT")
    cr.face(T_LAND2 + 10, brows="up", lids=0.0, mouth=0.25)
    cr.pose(F1 - 30, {**HANG, "head": (52, -6, 0)}, easing="EASE_IN_OUT")
    cr.face(F1 - 30, brows="sad", lids=0.3, mouth=0.1)
    cr.pose(F1, {**HANG, "head": (54, 4, 0), "arm_up.R": (-90, 0, 12)}, easing="EASE_IN_OUT")
    cr.life(F0, F1, seed=6050, amount=0.25, gaze=False)
    cr.finish()

    T_HOP = F_DIVE2 + 1                      # яйцо само спрыгивает с перил

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(*S6.K_IN, G), turn=S6.hd(S6.K_IN, S6.H_IN))
    k_t0 = S6.hd(S6.K_IN, S6.H_IN)
    high = {**S6.STAFF_ACROSS, "arm_up.R": (-70, 0, 26), "arm_up.L": (-68, 0, -32),
            "chest": (8, 0, 0), "drop": 0.3}
    k.pose(F0, "hold", extra={**high, "head": (-2, 40, 0)})
    k.face(F0, brows="down", lids=0.0)
    kt1 = S6.near(k_t0, -150.0)
    kt2 = S6.near(kt1, -95.0)
    kt3 = S6.near(kt2, S6.hd(S6.K_IN, ON_RING))
    k.place(28, turn=k_t0)
    k.place(42, turn=kt1)
    k.pose(42, "hold", extra={**high, "head": (-2, 38, 0)}, easing="EASE_IN_OUT")
    k.place(58, turn=kt2)
    k.pose(58, "hold", extra={**high, "head": (2, 12, 0)}, easing="EASE_IN_OUT")
    k.place(t_st + 6, turn=kt3)
    k.pose(t_st + 6, "hold", extra={**high, "head": (8, 0, 0)}, easing="EASE_IN_OUT")
    # на хлопок — брови вверх; потом спокойно опускает посох
    k.face(T_POP1 + 2, brows="up", lids=0.0)
    k.pose(T_POP1 + 18, "hold", extra={"head": (10, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_POP1 + 22, brows=0, lids=0.2, mouth=0.0)
    k.pose(T_BEAT1 + 6, "hold", extra={"head": (14, -6, 0)}, easing="EASE_IN_OUT")
    k.pose(T_LAND + 4, "hold", extra={"head": (16, -10, 0)}, easing="EASE_IN_OUT")
    # к юго-восточному окну
    kt4 = S6.near(kt3, 10.0)
    k.place(T_BEAT2, turn=kt3)
    k.place(T_BEAT2 + 14, turn=kt4)
    k.pose(T_BEAT2 + 14, "hold", extra={"head": (2, 28, 0)}, easing="EASE_IN_OUT")
    k.pose(T_POP3 + 2, "hold", extra={"head": (2, 34, 0)}, easing="EASE_IN_OUT")
    kt5 = S6.near(kt4, S6.hd(S6.K_IN, RAIL_EGG))
    k.place(T_BEAT3, turn=kt4)
    k.place(T_BEAT3 + 14, turn=kt5)
    k.pose(T_BEAT3 + 14, "hold", extra={"head": (6, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_LAND2 + 2, brows="up", lids=0.0, mouth=0.05)
    # едва заметная улыбка, голову чуть набок
    k.pose(F1 - 40, "hold", extra={"head": (4, 18, 6)}, easing="EASE_IN_OUT")
    k.face(F1 - 36, brows="up", lids=0.3, mouth=0.12)
    k.pose(F1, "hold", extra={"head": (2, 22, 8)}, easing="EASE_IN_OUT")
    k.life(F0, F1, seed=6051, amount=0.2, gaze=False)
    k.finish()

    # ================= Херобрин и Двойник =================
    ht = S6.hd(S6.H_IN, S6.K_IN)
    hb = S6.villain("herobrine", frame=F0, loc=(*S6.H_IN, G), turn=ht)
    V.eyes_glow(hb.ch, F0, strength=12.0, start=12.0, dur=1)
    hb.face(F0, brows="angry", lids=0.15)
    hb.pose(F0, "idle", extra={"head": (6, -10, 0)})
    track = [(30, CR0, 4), (58, (-1.75, 23.4), 8), (t_up + 2, ON_RING, 14),
             (T_BEAT1 + 8, EGG_A, 12), (T_LAND + 6, LAND, 16), (T_RUN + 20, (2.6, 20.05), 10),
             (T_POP3 + 4, SILL_AT, 6), (T_DOWN + 16, TAKEOFF, 10), (T_LAND2 + 4, RAIL_EGG, 18)]
    for f, p, pitch in track:
        hb.pose(f, "idle", extra={"head": (pitch, _yaw(S6.H_IN, ht, p), 0)},
                easing="EASE_IN_OUT")
    # закрывает глаза, медленно качает головой
    base = {"head": (24, 10, 0)}
    hb.pose(T_LAND2 + 22, "idle", extra=base, easing="EASE_IN_OUT")
    hb.face(T_LAND2 + 18, brows="angry", lids=0.15)
    hb.face(T_LAND2 + 26, brows="angry", lids=1.0)
    hb.shake_head(T_LAND2 + 28, times=2, amp=10, period=12,
                  base=dict(anim.POSES["idle"], **base))
    hb.life(F0, F1, seed=6052, amount=0.15, gaze=False, blinks=False)
    hb.finish()

    db = S6.villain("double", frame=F0, loc=(*S6.D_IN, G), turn=S6.hd(S6.D_IN, S6.K_IN))
    db.pose(F0, "hold")
    V.mirror_delay(hb, db, 10, F0, F1, bones=("head",))
    db.life(F0, F1, seed=6053, amount=0.2)
    db.finish()

    # ================= Жнец =================
    rt = S6.hd(S6.R_IN, S6.K_IN)
    rp = S6.villain("reaper", frame=F0, loc=(*S6.R_IN, G), turn=rt)
    rp.pose(F0, "hold", extra={"head": (6, 0, 0)})
    for f, p, pitch in [(70, ON_RING, 10), (T_LAND + 6, LAND, 14), (T_RUN + 24, (3.4, 19.9), 6),
                        (T_POP3 + 6, SILL_AT, 2)]:
        rp.pose(f, "hold", extra={"head": (pitch, _yaw(S6.R_IN, rt, p, 80), 0)},
                easing="EASE_IN_OUT")
    # пробегает рядом — Жнец отклоняется
    rp.pose(t_d2 + 8, "hold", extra={"chest": (-10, 0, 0),
                                     "head": (4, _yaw(S6.R_IN, rt, (2.5, 20.5), 80), 0)},
            easing="EASE_IN_OUT")
    rp.pose(T_LAND2 + 6, "hold", extra={"head": (16, _yaw(S6.R_IN, rt, RAIL_EGG, 80), 14)},
            easing="EASE_IN_OUT")
    rp.pose(F1, "hold", extra={"head": (12, _yaw(S6.R_IN, rt, RAIL_EGG, 80), 18)},
            easing="EASE_IN_OUT")
    rp.life(F0, F1, seed=6054, amount=0.25, gaze=False)
    rp.finish()

    # ================= камеры =================
    cuts = [(F0, cams["A"]), (T_POP1 + 15, cams["B"]), (T_LAND + 9, cams["C"]),
            (f_off + 8, cams["D"]), (T_DOWN + 3, cams["E"]), (T_LAND2 + 7, cams["F"]),
            (F1 - 33, cams["G"])]
    view = look.view_proxy(cuts)

    # яйцо: хлопки, сердце, искры — в каждом месте свои
    props3d.egg_teleport(egg, T_POP1, egg_a, frm=ped, camera=view, seed=651)
    props3d.egg_teleport(egg, T_POP2, egg_se, frm=egg_a, camera=view, seed=652)
    props3d.egg_teleport(egg, T_POP3, egg_rail, frm=egg_se, camera=view, seed=653)
    hops = [(steps[0], 16, 0.3), (steps[1], 9, 0.35), (steps[2], 9, 0.35),
            (steps[3], 9, 0.35)]
    S6.egg_hops(egg, T_HOP, hops, camera=view, seed=654)
    beats = ([6, 28, 48, 66, 82] + [T_BEAT1, T_BEAT1 + 18] + [T_BEAT2, T_BEAT2 + 16]
             + [T_BEAT3, T_BEAT3 + 14] + [T_HOP + 19, T_HOP + 34, T_HOP + 49])
    beats = sorted(b for b in beats if F0 <= b <= F1)
    props3d.egg_heartbeat(egg, light, beats)
    for (f0, f1, at, sd) in ((F0, T_POP1, ped, 1), (T_POP1, T_POP2, egg_a, 2),
                             (T_POP2, T_POP3, egg_se, 3), (T_POP3, T_HOP + 2, egg_rail, 4)):
        props3d.egg_aura(egg, (f0, f1), camera=view, rate=5.0, seed=6050 + sd,
                         beats=[b for b in beats if f0 <= b < f1], at=at)

    # A: общий с юга — крадётся, тянет руки, ХЛОП
    look.camera_move(cams["A"], [
        (F0, (0.3, 18.4, G + 1.45), (-0.6, 22.8, G + 1.0), 26),
        (t_up, (0.2, 18.7, G + 1.42), (-0.5, 22.6, G + 1.05), 28),
        (T_POP1 + 14, (0.05, 19.1, G + 1.4), (-0.3, 22.5, G + 1.1), 32),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6055)
    # B: с пола за яйцом у юго-западного окна: он оборачивается и летит на нас
    look.camera_move(cams["B"], [
        (T_POP1 + 15, (-3.3, 18.5, G + 0.45), (-0.8, 22.0, G + 1.2), 30),
        (F_DIVE, (-3.3, 18.5, G + 0.45), (-0.9, 21.9, G + 1.25), 28),
        (T_LAND + 8, (-3.35, 18.45, G + 0.42), (-1.9, 20.4, G + 0.3), 26),
    ], ease="EASE_IN_OUT", shake=0.01, seed=6056)
    # C: от его ног — на юго-восточное окно: он вскакивает и бежит
    look.camera_move(cams["C"], [
        (T_LAND + 9, (-3.4, 22.8, G + 1.6), (-1.6, 20.1, G + 0.3), 26),
        (T_BEAT2 + 4, (-3.4, 22.8, G + 1.6), (3.2, 19.2, G + 0.9), 24),
        (T_RUN + 10, (-3.3, 22.7, G + 1.6), (3.8, 19.0, G + 1.2), 26),
        (f_off + 7, (-3.2, 22.6, G + 1.65), (4.6, 18.5, G + 1.6), 32),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6057)
    # D: снаружи сквозь стекло — лицо на стекле
    look.camera_move(cams["D"], [
        (f_off + 8, (7.4, 15.6, G + 1.65), (4.95, 18.05, G + 1.45), 32),
        (T_DOWN + 2, (7.35, 15.65, G + 1.6), (4.9, 18.1, G + 1.2), 30),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6058)
    # E: сверху над проёмом — спрыгнул, бежит, ныряет на перила
    look.camera_move(cams["E"], [
        (T_DOWN + 3, (5.0, 25.4, G + 2.6), (3.6, 20.2, G + 0.8), 26),
        (F_DIVE2, (5.0, 25.4, G + 2.6), (3.2, 21.2, G + 0.6), 26),
        (T_LAND2 + 6, (5.05, 25.35, G + 2.55), (3.9, 21.8, G + 0.5), 28),
    ], ease="EASE_IN_OUT", shake=0.01, seed=6059)
    # F: из пролёта лестницы вверх: яйцо скачет по ступеням, сверху — его лицо
    look.camera_move(cams["F"], [
        (T_LAND2 + 7, (4.33, 19.29, Z + 36.8), (5.3, 21.9, Z + 39.2), 24),
        (F1 - 34, (4.3, 19.25, Z + 36.7), (5.0, 21.0, Z + 37.6), 24),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6060)
    # G: Хранительница (улыбка) и Херобрин (качает головой)
    look.camera_move(cams["G"], [
        (F1 - 33, (2.4, 25.3, G + 1.6), (0.45, 24.4, G + 1.6), 38),
        (F1, (2.35, 25.3, G + 1.6), (0.45, 24.5, G + 1.62), 42),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6061)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
