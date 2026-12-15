"""s6_020 · Стена лоз (11 с = 264 кадра).

A (1–84): в комнате: Хранительница лицом к лестнице поднимает посох и бьёт
им в пол — от стены до стены поднимается стена лоз, отрезая проём лестницы и
выход с неё. Она берёт посох поперёк и ждёт.
B (85–168): из комнаты, лицом к стене: за лозами тени злодеев. Коса
прорубает лозы наискось: верх валится в комнату, низ оседает, летят
листья. В проломе — Жнец.
C (169–264): из комнаты (запад): Жнец отходит в сторону, по ступеням поднимается
Херобрин, глаза разгораются белым. Он входит в комнату, за ним Двойник.
"""

import math

from mcfilm import anim, look, sets, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s6_common as S6

F0, F1 = 1, 264
T_B, T_C = 85, 169
T_RAISE, T_SLAM = 10, 24
T_GROW_DUR = 30
T_CUT = 138
# стартовые и конечные места на лестнице (u — номер ступени)
STAIR = (("reaper", 36.4, 39.4, 0), ("herobrine", 35.4, 38.2, 6),
         ("double", 34.4, 37.2, 12), ("crimson", 33.4, 36.2, 18))


def _tangent(u):
    a = math.radians(-90.0 + (u + 0.5) * 22.5)
    return anim.Anim.heading(-math.sin(a), math.cos(a))


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    beats = S6.beats_every(F0 + 4, F1 + 10, gap=14.0, accel=0.97, min_gap=11.0)
    env = S6.room(F0, F1, view=view, beats=beats, aura_rate=7.0)
    Z, G = env["Z"], env["G"]
    wall = S6.stair_wall(T_SLAM, Z, dur=T_GROW_DUR)

    # ================= Хранительница =================
    to_wall = S6.hd((0, 0), S6.WALL_N)
    k = S6.keeper(frame=F0, loc=(*S6.K_IN, G), turn=to_wall)
    k.pose(F0, "hold", extra={"head": (-4, 0, 0)})
    k.face(F0, brows="angry", lids=0.1)
    k.pose(T_RAISE, "hold", extra=S6.STAFF_UP, easing="EASE_IN_OUT")
    k.pose(T_SLAM - 3, "hold", extra=S6.STAFF_UP)
    k.pose(T_SLAM, "hold", extra=S6.STAFF_DOWN, easing="EASE_IN")
    sfx.at(T_SLAM, "dig/stone1", pos=(S6.K_IN[0], S6.K_IN[1], G), vol=1.0, pitch=0.6)
    sfx.at(T_SLAM + 2, "ambient/cave/cave13", vol=0.5, flat=True)
    k.pose(T_SLAM + 30, "hold", extra=S6.STAFF_DOWN)
    k.pose(T_SLAM + 44, "hold", extra=S6.STAFF_ACROSS, easing="EASE_IN_OUT")
    k.face(T_SLAM + 40, brows="down", lids=0.0)
    to_her = S6.near(to_wall, 180.0)
    k.place(T_CUT + 4, turn=to_wall)
    k.place(T_CUT + 26, turn=to_her)
    k.pose(T_CUT + 2, "hold", extra={**S6.STAFF_ACROSS, "chest": (-6, 0, 0),
                                     "head": (-8, 0, 0)}, easing="EASE_OUT")
    k.face(T_CUT + 2, brows="up", lids=0.0, mouth=0.2)
    k.pose(T_CUT + 30, "hold", extra=S6.STAFF_ACROSS, easing="EASE_IN_OUT")
    k.face(T_CUT + 30, brows="angry", lids=0.1, mouth=0.0)
    k.pose(F1, "hold", extra={**S6.STAFF_ACROSS, "head": (-6, 0, 0)})
    k.life(F0, F1, seed=6020, amount=0.25, gaze=False)
    k.finish()

    # ================= злодеи =================
    vs = {}
    for key, u0, u1, d0 in STAIR:
        a = S6.villain(key, frame=F0, loc=sets.keep_point(u0, Z), turn=_tangent(u0))
        a.pose(F0, "idle")
        f = sets.keep_climb(a, F0 + d0, u0, u1, Z, speed=2.0)
        a.pose(f + 4, "idle", extra={"head": (-12, 0, 0)}, easing="EASE_IN_OUT")
        vs[key] = (a, u1, f)
    rp, _, f_rp = vs["reaper"][0], None, vs["reaper"][2]
    hb = vs["herobrine"][0]
    db = vs["double"][0]
    cr = vs["crimson"][0]
    # Жнец: смотрит на стену, склоняет голову, заносит косу и рубит
    to_w = S6.near(_tangent(39.4), S6.hd(sets.keep_point(39.4, Z), S6.WALL_P0))
    rp.place(max(f_rp + 6, T_B + 10), turn=_tangent(39.4))
    rp.place(max(f_rp + 18, T_B + 22), turn=to_w)
    rp.pose(T_B + 26, "hold", extra={"head": (6, 0, 18)}, easing="EASE_IN_OUT")
    rp.pose(T_CUT - 16, "hold", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    rp.swing(T_CUT - 9, "chop")
    rp.pose(T_CUT + 12, "hold", extra={"chest": (10, 0, 0)}, easing="EASE_OUT")
    S6.vine_cut(wall, T_CUT, fall_to=(-S6.WALL_N[0] * 1.6, -S6.WALL_N[1] * 1.6), camera=view,
                seed=6021)
    sfx.at(T_CUT, "entity/player/attack/sweep", obj=rp.rig, vol=1.0, pitch=0.8)
    # Жнец заходит первым и отходит в сторону
    f = rp.hop_to(T_CUT + 16, (*S2.ARRIVE, G), height=0.35, n_air=8, crouch=3)
    f = rp.walk(f + 2, [(*S2.ARRIVE, G), (0.3, 26.2, G), (0.7, 25.3, G), (*S6.R_IN, G)],
                speed=1.4)
    rp.place(f + 10, turn=S6.near(rp._turn, S6.hd(S6.R_IN, S6.K_IN)))
    rp.pose(f + 10, "hold", extra={"head": (6, 0, 0)}, easing="EASE_IN_OUT")
    # Херобрин: вверх по последним ступеням — в комнату
    hb.face(F0, brows="angry", lids=0.1)
    f_h = max(vs["herobrine"][2] + 8, T_CUT + 34)
    f = sets.keep_climb(hb, f_h, 38.2, 39.3, Z, speed=1.4)
    f = hb.hop_to(f + 2, (*S2.ARRIVE, G), height=0.35, n_air=8, crouch=3)
    V.eyes_glow(hb.ch, f - 6, strength=12.0, start=3.0, dur=10)
    f = hb.walk(f + 4, [(*S2.ARRIVE, G), (*S6.H_IN, G)], speed=1.0)
    hb.place(f + 8, turn=S6.near(hb._turn, 0.0))
    hb.pose(f + 8, "idle", extra={"head": (4, 0, 0)}, easing="EASE_IN_OUT")
    # Двойник — следом (копирует позу Херобрина с опозданием)
    f_d = max(vs["double"][2] + 8, T_CUT + 58)
    f = sets.keep_climb(db, f_d, 37.2, 39.3, Z, speed=1.6)
    f = db.hop_to(f + 2, (*S2.ARRIVE, G), height=0.35, n_air=8, crouch=3)
    db.walk(f + 4, [(*S2.ARRIVE, G), (*S6.D_IN, G)], speed=1.2)
    # Багровый ждёт на ступени, переминается
    cr.pose(T_CUT + 20, "idle", extra={"head": (-16, 0, -10)}, easing="EASE_IN_OUT")
    cr.face(T_CUT + 4, brows="up", mouth=0.3)
    for i, a in enumerate((rp, hb, db, cr)):
        a.life(F0, F1, seed=6022 + i, amount=0.3)
        a.finish()

    # ================= камеры =================
    # A: из-за спины Хранительницы (юго-запад), стена встаёт перед ней
    look.camera_move(cams["A"], [
        (F0, (-2.4, 22.9, G + 1.7), (3.2, 24.8, G + 2.0), 24),
        (T_SLAM + 20, (-2.3, 22.95, G + 1.6), (3.2, 24.8, G + 2.6), 22),
        (T_B - 1, (-2.2, 23.0, G + 1.6), (3.0, 24.9, G + 2.4), 24),
    ], ease="EASE_IN_OUT", shake=0.01, seed=6023)
    # B: из комнаты, лицом к стене лоз у выхода с лестницы: за листьями —
    # тени; коса прорубает лозы, верх валится на нас — в проломе Жнец
    look.camera_move(cams["B"], [
        (T_B, (-1.6, 23.4, G + 1.2), (0.8, 27.2, G + 0.95), 26),
        (T_CUT - 12, (-1.35, 23.75, G + 1.15), (0.8, 27.3, G + 0.9), 28),
        (T_C - 1, (-1.25, 23.85, G + 1.2), (0.5, 26.8, G + 1.2), 26),
    ], ease="EASE_IN_OUT", shake=0.012, seed=6024)
    # C: из комнаты (запад): Жнец проходит слева направо и встаёт у
    # Хранительницы, Херобрин поднимается и входит, за ним Двойник
    look.camera_move(cams["C"], [
        (T_C, (-2.9, 23.0, G + 1.55), (0.3, 26.6, G + 1.35), 26),
        (F1, (-2.85, 23.05, G + 1.6), (0.4, 25.9, G + 1.5), 28),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6025)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
