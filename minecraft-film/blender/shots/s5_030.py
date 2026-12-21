"""s5_030 · Крипер бежит (9 с = 216 кадров).

A (1–58): сверху, с надвратной башни: Херобрин кивает, Крипер со связкой TNT
на спине срывается с места и бежит к мосту; вокруг него втыкаются стрелы.
B (59–…): сбоку, камера едет рядом: стрела втыкается перед ним — отскок
вбок; вторая — прямо у носков: замер, глянул вниз, вверх — перепрыгнул;
кувырок вперёд, две стрелы втыкаются туда, где он только что был.
C (до 216): от створок ворот: Крипер встаёт перед воротами, стрела
втыкается в створку над его головой — он смотрит на неё и сглатывает.
"""

import random

from mcfilm import anim, arrows, sfx

from shots import s5_common as S5
from shots.s5_010 import LINE, tnt_pack

F0, F1 = 1, 216
T_NOD = 4
T_GO = 16
T_CUT_B = 59
TEAM = ("herobrine", "agent", "reaper", "double", "smile", "mask")
SRC = [(-1.5, -39.6, 18.6), (0.5, -39.6, 18.6), (2.5, -39.6, 18.6),      # над воротами
       (14.0, -35.4, 16.6), (18.0, -35.4, 16.6)]                           # со стены


def build():
    env = S5.siege(F0, F1, moon_el=18.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(530)

    def src(i):
        x, y, z = SRC[i % len(SRC)]
        return (x + rnd.uniform(-0.4, 0.4), y, Z + z)

    def arrow(name, tgt, hit, i=0, t=1.1, **kw):
        """Стрела, которая воткнётся в tgt на кадре hit."""
        n = round(t * 24)
        return arrows.shot(name, src(i), tgt, hit - n, time=t, **kw)

    # ================= команда и орда на гребне =================
    team = {}
    for k in TEAM:
        ex, ey = LINE[k]
        a = S5.villain(k, loc=(ex, ey, S5.ground_z(ex, ey, w, Z)), turn=180.0, frame=F0)
        a.pose(F0, "idle", extra={"head": (-10, 0, 0)})
        a.life(F0, F1, seed=531 + len(team), amount=0.3, blinks=k != "herobrine", gaze=False)
        team[k] = a
    hb = team["herobrine"]
    hb.pose(T_NOD, "idle", extra={"head": (-10, 0, 0)})
    hb.pose(T_NOD + 5, "idle", extra={"head": (12, -20, 0)}, easing="EASE_OUT")   # кивок Криперу
    hb.pose(T_NOD + 14, "idle", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    for a in team.values():
        a.finish()
    zc = S5.horde("ZC", 10, (0.5, -56.5), F0, lambda s, r: [(s[0], s[1] + 0.6)],
                  spread=(7.0, 1.6), speed=(0.15, 0.3), seed=532, w=w, Z=Z, fit=True)
    for z in zc:
        z.finish()                       # стопы на полу, а не в нём на каждом шаге

    # ================= Крипер =================
    cx, cy = LINE["creeper"]
    c = S5.villain("creeper", loc=(cx, cy, S5.ground_z(cx, cy, w, Z)), turn=180.0, frame=F0)
    tnt_pack(c)
    c.pose(F0, "idle", extra={"head": (-6, -20, 0)})
    c.pose(T_NOD + 6, "idle", extra={"head": (-4, 30, 0)}, easing="EASE_OUT")     # на Херобрина
    c.pose(T_GO - 2, "crouch", extra={"chest": (20, 0, 0)}, easing="EASE_IN")
    c.face(T_NOD + 8, brows="angry")
    run = dict(speed=4.6, ease=0.12)
    # 1) рывок на мост
    # между Агентом и Херобрином, на две ступеньки — заскакивая (climb)
    f = c.walk(T_GO, S5.ground_path([(cx, cy), (-0.45, -50.6), (-0.7, -49.7), (-0.6, -49.2)],
                                    w, Z, climb=True), **run)
    arrow("A1", (-0.45, -48.3, Z), f + 1, 0)
    # 2) отскок вправо, не поворачиваясь
    f = S5.side_hop(c, f + 1, (1.3, -48.7, Z), height=0.5,
                    extra={"arm_up.R": (-40, 0, -50), "arm_up.L": (-40, 0, 50)})
    arrow("A2", (-0.4, -48.9, Z), f - 8, 1)
    f = c.walk(f, [(1.3, -48.7, Z), (1.25, -46.9, Z)], speed=4.0, ease=0.2)
    # 3) стрела у самых носков: замер, вниз, вверх — перепрыгнул
    hit = f + 1
    arrow("A3", (1.25, -46.4, Z), hit, 2, t=1.0)
    c.pose(hit + 1, "idle", extra={"chest": (-14, 0, 0), "head": (34, 0, 0),
                                   "arm_up.R": (-30, 0, -40), "arm_up.L": (-30, 0, 40)},
           easing="EASE_OUT")
    c.face(hit + 1, brows="up", mouth=0.5)
    c.pose(hit + 8, "idle", extra={"head": (36, 0, 0), "chest": (-10, 0, 0)})
    c.pose(hit + 13, "idle", extra={"head": (-40, 0, 0)}, easing="EASE_IN_OUT")  # вверх, на стену
    c.pose(hit + 18, "idle", extra={"head": (-36, 0, 0)})
    c.face(hit + 14, brows="angry", mouth=0.0)
    c.place(hit + 18, (1.25, -46.9, Z), turn=180.0)
    f = c.jump(hit + 19, height=0.7, dist=1.5, land_pose="idle")
    # 4) разбег и кувырок вперёд — две стрелы втыкаются позади
    f = c.walk(f, [(1.25, -45.4, Z), (0.6, -44.95, Z), (0.55, -44.55, Z)], speed=4.2,
               ease=0.15)
    f_roll = f
    f = c.roll(f_roll, dist=2.0, dur=14)
    arrow("A4", (0.6, -45.1, Z), f_roll + 4, 3, t=1.4)
    arrow("A5", (0.25, -44.2, Z), f_roll + 9, 4, t=1.4)
    t_cut_c = f + 3
    # 5) у ворот: встаёт, стрела в створку над головой
    c.pose(f + 2, "idle", extra={"chest": (6, 0, 0)}, easing="EASE_OUT")
    t_door = t_cut_c + 12
    c.pose(t_door - 4, "idle", extra={"head": (-4, 0, 0)})
    arrow("A6", (0.3, -39.95, Z + 2.55), t_door, 1, t=0.7)
    c.pose(t_door + 3, "idle", extra={"chest": (-12, 0, 0), "head": (-46, 0, 0),
                                      "arm_up.R": (-20, 0, -30), "arm_up.L": (-20, 0, 30)},
           easing="EASE_OUT")
    c.face(t_door + 3, brows="up", mouth=0.45)
    c.face(t_door + 24, brows="up", mouth=0.0)
    sfx.at(t_door + 26, "random/eat1", obj=c.rig, vol=0.25, pitch=1.6)          # сглотнул
    c.pose(t_door + 30, "idle", extra={"head": (-40, 0, 0)})
    c.pose(F1, "idle", extra={"head": (6, -30, 0)}, easing="EASE_IN_OUT")       # глянул на нас
    c.life(F0, F1, seed=539, amount=0.25, blinks=True, gaze=False)
    c.finish()
    # стрелы вокруг в начале (общий фон)
    for j in range(7):
        x, y = rnd.uniform(-3.0, 3.0), rnd.uniform(-51.5, -47.5)
        arrow(f"AB{j}", (x, y, S5.ground_z(x, y, w, Z)), T_GO + 6 + j * 5, j, t=1.3,
              sound=j % 2 == 0)

    # ================= камеры =================
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (0.5, -40.7, Z + 16.4), (-0.4, -52.0, Z - 0.6), 30),
        (T_CUT_B - 1, (0.6, -40.9, Z + 16.0), (0.0, -49.4, Z + 0.2), 34),
    ], shake=0.01, seed=530)
    camB = S5.camera("CamB", 28)
    S5.follow(camB, c, T_CUT_B, t_cut_c, (4.4, -1.2, 0.25), step=10, lens=28,
              aim=(-0.4, 0.6, 0.0), seed=531)
    camC = S5.camera("CamC", 28)
    S5.look.camera_move(camC, [
        (t_cut_c, (2.7, -41.0, Z + 0.75), (0.6, -43.4, Z + 1.0), 28),
        (F1, (2.6, -41.1, Z + 0.8), (0.7, -42.6, Z + 1.35), 32),
    ], shake=0.01, seed=532)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (t_cut_c, camC)])
    print("s5_030 cut C at", t_cut_c, "door", t_door)
    _ = anim
    return dict(frames=(F0, F1))
