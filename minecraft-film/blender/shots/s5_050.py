"""s5_050 · БАХ (6 с = 144 кадра).

A (1–44): с гребня, из-за спин злодеев: у ворот мигает TNT; Крипер
добегает до своих и плюхается на живот, закрыв голову. БАХ: белая вспышка,
створки разлетаются досками и брёвнами, камень с арки, огонь, дым, камеру
трясёт.
B (45–96): из двора: в дыму вместо ворот — проём, горят обломки; троих
рыцарей отбросило взрывной волной — они поднимаются, прикрываясь щитами.
C (97–144): Херобрин снизу: поднимает красный меч вперёд — сигнал;
орда с рёвом срывается с места мимо него.
"""

import random

from mcfilm import arrows, debris, sfx

from shots import s5_common as S5
from shots.s5_010 import LINE

F0, F1 = 1, 144
T_BOOM = 30
T_CUT_B, T_CUT_C = 45, 97
T_SIGNAL = 104
GATE_O = (0.5, -40.4)


def build():
    env = S5.siege(F0, F1, moon_el=20.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(550)

    # ворота с TNT; взрыв
    doors = S5.gate_doors(Z)
    S5.key_visible(doors, T_BOOM, False)
    tnts = [S5.tnt_block(f"TNT_gate{n}", c, Z) for n, c in enumerate(S5.TNT_CELLS)]
    for b in tnts:
        S5.tnt_flash(b, F0, T_BOOM, period=6)
        S5.key_visible(b, T_BOOM, False)
    boom = debris.explosion("GateBoom", (GATE_O[0], GATE_O[1], Z + 1.6), T_BOOM, power=2.0,
                            textures=("spruce_planks", "dark_oak_log", "spruce_planks",
                                      "dark_oak_planks", "stone_bricks"),
                            count=46, seed=551)
    # второй, поменьше — внутрь прохода (обломки летят во двор)
    debris.blast("GateIn", (0.5, -39.2, Z + 2.0), T_BOOM + 1, textures=("spruce_planks",
                 "dark_oak_log"), count=16, speed=(5.0, 12.0), direction=(0, 1, 0.15),
                 spread=35, seed=552)
    sfx.at(T_BOOM + 2, "random/explode2", pos=(0.5, -40, Z), vol=0.8, pitch=0.8)
    fire = [(-2, -41, Z), (1, -42, Z), (2, -41, Z), (-1, -43, Z), (0, -39, Z), (-2, -37, Z),
            (2, -36, Z), (1, -44, Z)]
    arrows.fire_patch("GateFire", fire, T_BOOM + 4, spread=3, seed=553)
    S5.smoke_columns(Z, [(0.5, -40.5, Z + 1.0), (-1.5, -42.0, Z + 0.5)], (T_BOOM + 2, F1),
                     seed=554)

    # ================= злодеи на гребне =================
    team = {}
    for k in ("herobrine", "agent", "reaper", "double", "smile", "shadow"):
        ex, ey = LINE[k]
        a = S5.villain(k, loc=(ex, ey, S5.ground_z(ex, ey, w, Z)), turn=180.0, frame=F0)
        a.pose(F0, "idle", extra={"head": (-6, 0, 0)})
        # от вспышки — голову чуть в сторону, рукой прикрыться (кроме Херобрина)
        if k != "herobrine":
            a.pose(T_BOOM + 1, "idle", extra={"head": (10, rnd.choice((-25, 25)), 0),
                                              "arm_up.L": (-120, 0, 30), "arm_lo.L": (-60, 0, 0)},
                   easing="EASE_OUT")
            a.pose(T_BOOM + 18, "idle", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")
        a.life(F0, F1, seed=555 + len(team), amount=0.3, blinks=k != "herobrine", gaze=False)
        team[k] = a
    hb = team["herobrine"]
    # сигнал: меч вперёд
    hb.pose(T_SIGNAL - 6, "idle", extra={"head": (-4, 0, 0), "arm_up.R": (-40, 0, 10)})
    hb.pose(T_SIGNAL, "idle", extra={"head": (-8, 0, 0), "arm_up.R": (-100, 0, 0),
                                     "arm_lo.R": (-4, 0, 0), "chest": (-4, 0, 0)},
            easing="EASE_OUT")
    hb.pose(F1, "idle", extra={"head": (-10, 0, 0), "arm_up.R": (-96, 0, 0),
                               "arm_lo.R": (-6, 0, 0)})
    hb.face(T_SIGNAL, brows="angry")
    sfx.at(T_SIGNAL + 4, "mob/zombie/say1", pos=(0, -56, Z - 3), vol=0.9, pitch=0.7)
    sfx.at(T_SIGNAL + 8, "mob/zombie/say2", pos=(3, -57, Z - 3), vol=0.9, pitch=0.6)
    for a in team.values():
        a.finish()

    # Крипер плюхается на живот, закрыв голову
    c = S5.villain("creeper", loc=(-0.6, -47.6, Z), turn=0.0, frame=F0)
    f = c.walk(F0, S5.ground_path([(-0.6, -47.6), (-0.4, -51.4), (-1.0, -53.4)], w, Z),
               speed=5.0, ease=0.1)
    zc = S5.ground_z(-1.0, -53.4, w, Z)
    c.pose(f, "crouch", extra={"chest": (40, 0, 0)}, easing="EASE_IN")
    flat = {"chest": (10, 0, 0), "head": (-30, 0, 0),
            "arm_up.R": (-170, 0, -20), "arm_lo.R": (-80, 0, 0),
            "arm_up.L": (-170, 0, 20), "arm_lo.L": (-80, 0, 0),
            "leg_up.R": (0, 0, 0), "leg_up.L": (0, 0, 0)}
    c.tilt(f, 0, 0)
    c.place(f + 6, (-1.0, -54.2, zc + 0.18))
    c.tilt(f + 6, 86, 0, interp="BEZIER")
    c.pose(f + 6, "idle", extra=flat, easing="EASE_OUT")
    c._free.append((f + 1, F1))
    sfx.at(f + 6, "step/grass2", obj=c.rig, vol=0.6)
    c.pose(T_BOOM + 4, "idle", extra=dict(flat, **{"leg_lo.R": (40, 0, 0), "leg_lo.L": (40, 0, 0)}),
           easing="EASE_OUT")                  # ножки вверх от испуга
    c.pose(T_BOOM + 14, "idle", extra=flat, easing="EASE_IN_OUT")
    c.life(F0, F1, seed=560, amount=0.2, blinks=True, gaze=False)
    c.finish(ground=False)

    # орда срывается с места (на C)
    S5.horde("ZH", 12, (0.5, -57.0), T_SIGNAL + 6,
             lambda s, r: [(s[0] * 0.6, -50.0), (s[0] * 0.4, -44.0)],
             spread=(7.0, 1.6), speed=(2.6, 3.4), seed=561, w=w, Z=Z)

    # ================= рыцари во дворе =================
    knights = []
    for i, (x, y) in enumerate(((-1.6, -28.0), (1.9, -27.4), (0.3, -25.6))):
        k = S5.knight(f"YardKnight{i}", ("knight_02", "knight_05", "knight_07")[i], shield=True,
                      loc=(x, y, Z), turn=0.0)
        k.pose(F0, "guard")
        k.place(T_BOOM, (x, y, Z), turn=0.0)
        fb = k.fall_back(T_BOOM + 2 + i, dist=1.6 - i * 0.3, dur=10)
        k.get_up(T_CUT_B + 10 + i * 6, dur=26, end_pose="guard")
        k.life(F0, F1, seed=562 + i, amount=0.25, blinks=False)
        k.finish()
        knights.append(k)
        _ = fb

    # ================= камеры =================
    hx, hy = LINE["herobrine"]
    hz = S5.ground_z(hx, hy, w, Z)
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (-2.4, -56.6, hz + 1.9), (0.4, -40.5, Z + 2.2), 30),
        (T_CUT_B - 1, (-2.2, -56.2, hz + 1.95), (0.4, -40.5, Z + 3.0), 30),
    ], shake=0.008, seed=550)
    S5.jolt(camA, T_BOOM, amp=0.18, dur=16, seed=1)
    camB = S5.camera("CamB", 26)
    S5.look.camera_move(camB, [
        (T_CUT_B, (2.8, -21.0, Z + 2.2), (0.2, -38.5, Z + 2.0), 26),
        (T_CUT_C - 1, (2.6, -21.8, Z + 2.0), (0.4, -38.5, Z + 1.6), 28),
    ], shake=0.012, seed=551)
    # спереди-снизу (с моста): за Херобрином — строй злодеев и орда.
    # Камера не у соседей: в Жнеце (2,7; -50,8) с его аурой кадр был пустой
    camC = S5.camera("CamC", 24)
    S5.look.camera_move(camC, [
        (T_CUT_C, (hx + 0.6, hy + 1.7, hz + 0.5), (hx, hy, hz + 1.7), 24),
        (F1, (hx + 0.75, hy + 1.95, hz + 0.45), (hx - 0.1, hy, hz + 1.8), 24),
    ], shake=0.01, seed=552)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    _ = boom
    return dict(frames=(F0, F1))
