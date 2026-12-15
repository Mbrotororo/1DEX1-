"""s6_040 · Время пришло (7 с = 168 кадров).

A (1–48): сбоку: Херобрин поднимает руку и показывает мимо Хранительницы —
на юго-западное окно.
B (49–80): окно: в нём висит кровавая луна.
C (81–168): общий с запада: Херобрин опускает руку и показывает на яйцо —
сердце яйца бьёт сильнее. Потом медленно поворачивает голову через плечо к
Багровому и кивает. Багровый скалится и выходит вперёд.
"""

from mcfilm import look, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s6_common as S6

F0, F1 = 1, 168
T_B, T_C = 49, 81
T_POINT = 12
T_EGG = T_C + 6
T_TURN = T_C + 38
T_NOD = T_C + 52
T_GO = T_C + 64


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    beats = S6.beats_every(F0 + 2, T_EGG, gap=13.0) + S6.beats_every(T_EGG + 2, F1 + 10,
                                                                     gap=10.0)
    env = S6.room(F0, F1, view=view, beats=beats, aura_rate=7.0)
    G = env["G"]

    to_k = S6.hd(S6.H_IN, S6.K_IN)
    hb = S6.villain("herobrine", frame=F0, loc=(*S6.H_IN, G), turn=to_k)
    V.eyes_glow(hb.ch, F0, strength=12.0, start=12.0, dur=1)
    hb.pose(F0, "idle", extra={"head": (6, 0, 4)})
    hb.face(F0, brows="angry", lids=0.15)
    # на окно (юго-запад): рука вперёд-вправо, голова туда же
    to_win = S6.near(to_k, S6.hd(S6.H_IN, S6.SW_WINDOW))
    hb.place(T_POINT, turn=to_k)
    hb.place(T_POINT + 12, turn=S6.near(to_k, (to_k + to_win) / 2))
    win = {"arm_up.R": (-96, 0, 18), "arm_lo.R": (-4, 0, 0), "chest": (0, 0, 0),
           "head": (-4, 0, 14)}
    hb.pose(T_POINT + 12, "idle", extra=win, easing="EASE_IN_OUT")
    hb.pose(T_B + 14, "idle", extra=win)
    # на яйцо: рука вниз, за спину Хранительницы
    hb.place(T_EGG, turn=S6.near(to_k, (to_k + to_win) / 2))
    hb.place(T_EGG + 10, turn=to_k)
    egg_pt = {"arm_up.R": (-58, 0, 4), "arm_lo.R": (-4, 0, 0), "head": (16, 0, 0)}
    hb.pose(T_EGG + 10, "idle", extra=egg_pt, easing="EASE_IN_OUT")
    hb.pose(T_TURN - 4, "idle", extra=egg_pt)
    # через правое плечо — к Багровому; кивок
    over = {"head": (4, -40, 0), "chest": (0, -14, 0)}
    hb.pose(T_TURN + 10, "idle", extra=over, easing="EASE_IN_OUT")
    hb.pose(T_NOD, "idle", extra={**over, "head": (20, -40, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_NOD + 6, "idle", extra=over, easing="EASE_IN_OUT")
    hb.pose(F1, "idle", extra={"head": (6, -10, 0)}, easing="EASE_IN_OUT")
    hb.life(F0, F1, seed=6040, amount=0.15, gaze=False)
    hb.finish()

    db = S6.villain("double", frame=F0, loc=(*S6.D_IN, G), turn=S6.hd(S6.D_IN, S6.K_IN))
    db.pose(F0, "hold")
    V.mirror_delay(hb, db, 10, F0, F1, bones=("head", "arm_up.R", "arm_lo.R"))
    db.life(F0, F1, seed=6041, amount=0.2)
    db.finish()

    k = S6.keeper(frame=F0, loc=(*S6.K_IN, G), turn=S6.hd(S6.K_IN, S6.H_IN))
    high = {**S6.STAFF_ACROSS, "arm_up.R": (-70, 0, 26), "arm_up.L": (-68, 0, -32),
            "chest": (8, 0, 0), "head": (-4, 0, 0), "drop": 0.3}
    k.pose(F0, "hold", extra=high)
    k.face(F0, brows="angry", lids=0.3)
    # краем глаза — на окно, на яйцо
    k.pose(T_POINT + 14, "hold", extra={**high, "head": (-2, 0, -20)}, easing="EASE_IN_OUT")
    k.pose(T_EGG + 6, "hold", extra={**high, "head": (10, 0, 0)}, easing="EASE_IN_OUT")
    k.pose(T_NOD + 10, "hold", extra={**high, "head": (-2, 0, 24)}, easing="EASE_IN_OUT")
    k.face(T_NOD + 8, brows="down", lids=0.0)
    k.life(F0, F1, seed=6042, amount=0.2, gaze=False)
    k.finish()

    rp = S6.villain("reaper", frame=F0, loc=(*S6.R_IN, G), turn=S6.hd(S6.R_IN, S6.K_IN))
    rp.pose(F0, "hold", extra={"head": (6, 0, 0)})
    rp.life(F0, F1, seed=6043, amount=0.3)
    rp.finish()

    cr = S6.villain("crimson", frame=F0, loc=(*S6.C_IN, G), turn=S6.hd(S6.C_IN, S2.C))
    cr.pose(F0, "hold", extra={"head": (4, 0, 0)})
    cr.face(F0, mouth=0.1)
    cr.pose(T_NOD + 4, "hold", extra={"head": (-6, 0, 0), "chest": (-4, 0, 0)},
            easing="EASE_IN_OUT")
    cr.face(T_NOD + 4, brows="angry", mouth=0.45)
    cr.walk(T_GO, [(*S6.C_IN, G), (-1.8, 25.2, G)], speed=1.2)
    cr.life(F0, F1, seed=6044, amount=0.3)
    cr.finish()

    # ================= камеры =================
    look.camera_move(cams["A"], [
        (F0, (2.6, 25.9, G + 1.6), (0.2, 25.2, G + 1.5), 30),
        (T_B - 1, (2.55, 25.95, G + 1.6), (0.1, 24.9, G + 1.6), 28),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6045)
    look.camera_move(cams["B"], [
        (T_B, (-1.37, 21.49, G + 2.3), (-4.45, 17.55, G + 3.1), 32),
        (T_C - 1, (-1.75, 21.0, G + 2.35), (-4.45, 17.55, G + 3.1), 38),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6046)
    look.camera_move(cams["C"], [
        (T_C, (-3.4, 23.2, G + 1.6), (0.2, 24.9, G + 1.3), 24),
        (T_TURN, (-3.4, 23.25, G + 1.65), (0.0, 25.5, G + 1.45), 26),
        (F1, (-3.35, 23.3, G + 1.65), (-0.6, 25.6, G + 1.45), 24),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6047)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
