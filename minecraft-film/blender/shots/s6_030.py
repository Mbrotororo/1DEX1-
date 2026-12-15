"""s6_030 · Жест (7 с = 168 кадров).

A (1–60): из-за правого плеча Хранительницы: Херобрин медленно наклоняет
голову набок и двумя пальцами делает короткий жест — в сторону. Двойник за
его спиной с опозданием повторяет жест.
B (61–112): из-за плеча Херобрина: Хранительница не двигается. Ставит ноги
твёрже, поднимает посох поперёк груди. Брови сдвинуты.
C (113–168): общий сбоку: Двойник ещё раз, невпопад, повторяет жест —
Херобрин чуть поворачивает к нему голову, Двойник замирает и опускает руку.
"""

from mcfilm import look, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s6_common as S6

F0, F1 = 1, 168
T_B, T_C = 61, 113
T_TILT, T_GEST = 10, 30
T_PLANT = T_B + 12
T_DBL = T_C + 12
T_LOOK = T_C + 22


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    beats = S6.beats_every(F0 + 2, F1 + 10, gap=13.0, accel=1.0, min_gap=12.0)
    env = S6.room(F0, F1, view=view, beats=beats, aura_rate=7.0)
    G = env["G"]

    to_k = S6.hd(S6.H_IN, S6.K_IN)
    hb = S6.villain("herobrine", frame=F0, loc=(*S6.H_IN, G), turn=to_k)
    V.eyes_glow(hb.ch, F0, strength=12.0, start=12.0, dur=1)
    hb.pose(F0, "idle", extra={"head": (4, 0, 0)})
    hb.face(F0, brows="angry", lids=0.15)
    # голова набок — медленно
    hb.pose(T_TILT + 14, "idle", extra={"head": (4, 0, 16)}, easing="EASE_IN_OUT")
    # два пальца: рука от груди в сторону (на запад, мимо Хранительницы)
    hb.pose(T_GEST, "idle", extra={"head": (4, 0, 16), "arm_up.R": (-60, 0, 10),
                                   "arm_lo.R": (-60, 0, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_GEST + 8, "idle", extra={"head": (4, 0, 10), **S6.STEP_ASIDE}, easing="EASE_OUT")
    hb.pose(T_GEST + 22, "idle", extra={"head": (4, 0, 10), **S6.STEP_ASIDE})
    hb.pose(T_GEST + 34, "idle", extra={"head": (6, 0, 6)}, easing="EASE_IN_OUT")
    hb.pose(T_LOOK - 4, "idle", extra={"head": (6, 0, 6)})
    hb.pose(T_LOOK + 6, "idle", extra={"head": (6, -22, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_LOOK + 22, "idle", extra={"head": (6, -22, 0)})
    hb.pose(F1, "idle", extra={"head": (6, 0, 4)}, easing="EASE_IN_OUT")
    hb.life(F0, F1, seed=6030, amount=0.15, gaze=False)
    hb.finish()

    db = S6.villain("double", frame=F0, loc=(*S6.D_IN, G), turn=S6.hd(S6.D_IN, S6.K_IN))
    db.pose(F0, "hold")
    # повторяет жест Херобрина с опозданием (кости — те же)
    V.mirror_delay(hb, db, 9, F0 + 10, T_C - 4,
                   bones=("head", "arm_up.R", "arm_lo.R", "chest"))
    # невпопад — ещё раз, когда никто уже не жестикулирует
    db.pose(T_DBL - 6, "hold")
    db.pose(T_DBL + 4, "hold", extra=S6.STEP_ASIDE, easing="EASE_OUT")
    db.pose(T_LOOK + 8, "hold", extra=S6.STEP_ASIDE)
    db.face(T_LOOK + 8, brows="up", lids=0.0, mouth=0.15)
    db.pose(T_LOOK + 20, "hold", extra={"head": (12, 0, 0)}, easing="EASE_IN_OUT")
    db.life(F0, F1, seed=6031, amount=0.25)
    db.finish()

    k = S6.keeper(frame=F0, loc=(*S6.K_IN, G), turn=S6.hd(S6.K_IN, S6.H_IN))
    k.pose(F0, "hold", extra=S6.STAFF_ACROSS)
    k.face(F0, brows="angry", lids=0.1)
    k.pose(T_PLANT, "hold", extra=S6.STAFF_ACROSS)
    high = {**S6.STAFF_ACROSS, "arm_up.R": (-70, 0, 26), "arm_up.L": (-68, 0, -32),
            "chest": (8, 0, 0), "head": (-4, 0, 0), "leg_up.R": (-10, 0, 4),
            "leg_up.L": (8, 0, -4), "drop": 0.3}
    k.pose(T_PLANT + 10, "hold", extra=high, easing="EASE_OUT")
    k.face(T_PLANT + 8, brows="angry", lids=0.3)
    sfx.at(T_PLANT + 10, "step/stone2", pos=(*S6.K_IN, G), vol=0.6)
    k.pose(F1, "hold", extra=high)
    k.life(F0, F1, seed=6032, amount=0.2, gaze=False)
    k.finish()

    rp = S6.villain("reaper", frame=F0, loc=(*S6.R_IN, G), turn=S6.hd(S6.R_IN, S6.K_IN))
    rp.pose(F0, "hold", extra={"head": (6, 0, 0)})
    cr = S6.villain("crimson", frame=F0, loc=(*S6.C_IN, G), turn=S6.hd(S6.C_IN, S2.C))
    cr.pose(F0, "hold", extra={"head": (4, 0, 0)})
    cr.face(F0, mouth=0.2)
    for i, a in enumerate((rp, cr)):
        a.life(F0, F1, seed=6033 + i, amount=0.3)
        a.finish()

    # ================= камеры =================
    look.camera_move(cams["A"], [
        (F0, (-0.6, 23.2, G + 1.5), (0.25, 25.6, G + 1.5), 32),
        (T_B - 1, (-0.55, 23.3, G + 1.5), (0.3, 25.6, G + 1.55), 38),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6034)
    look.camera_move(cams["B"], [
        (T_B, (1.45, 27.0, G + 1.85), (0.45, 24.3, G + 1.5), 30),
        (T_C - 1, (1.4, 26.95, G + 1.82), (0.45, 24.3, G + 1.55), 34),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6035)
    look.camera_move(cams["C"], [
        (T_C, (-3.4, 23.2, G + 1.7), (0.0, 25.4, G + 1.4), 24),
        (F1, (-3.3, 23.3, G + 1.7), (-0.2, 25.6, G + 1.45), 26),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6036)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
