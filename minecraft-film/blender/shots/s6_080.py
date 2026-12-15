"""s6_080 · Честь имею (12 с = 288 кадров). Пауза, потом «The Descent» снова.

A (1–60): с места 1DEX1: Херобрин очень медленно протягивает руку ладонью
вверх — отдай. Глаза светятся ровно.
B (61–130): 1DEX1 крупно: в паузе работают только глаза — яйцо, Херобрин,
окно за спиной, снова яйцо. Виноватая улыбка.
C (131–200): спереди: поворачивается спиной к окну, прижимает яйцо левой и
по-уставному отдаёт честь свободной правой (топор за спиной), как часовой
на посту. Приседает.
D (201–250): снаружи, сквозь северо-западное окно: сальто назад — стекло
разлетается, 1DEX1 вылетает в красную ночь мимо нас.
E (251–288): ладонь Херобрина пустая. За ним с опозданием Двойник тоже
протягивает пустую ладонь.
"""

import math

from mcfilm import look, props3d, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s6_common as S6
from shots.s6_050 import LANCE_LAND, RAIL_EGG, TAKEOFF

F0, F1 = 1, 288
T_B, T_C, T_D, T_E = 61, 131, 201, 251
EGG_ARM = (0.0, -0.40, 0.80)
F_FLIP = T_D + 4          # отрыв от пола
N_FLIP = 30               # кадров в воздухе в этом шоте (дальше — s6_090)


def _yaw(pos, turn, target, lim=70.0):
    y = (S6.hd(pos, target) - turn + 180.0) % 360.0 - 180.0
    return max(-lim, min(lim, y))


def flip_path(G, t):
    """Сальто назад в окно: (d от центра, высота ног над полом) в момент t ∈ [0, 1]."""
    d = 3.4 + 7.0 * t
    h = 1.6 - 1.6 * ((d - 6.2) / 2.8) ** 2
    return d, G + h


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABCDE"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"]), (T_D, cams["D"]),
            (T_E, cams["E"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0)
    Z, G = env["Z"], env["G"]
    R = Z + S2.RING
    egg, light = env["egg"], env["egg_light"]
    S6.lying_item("crimson_lance", (*LANCE_LAND, G + 0.05), -60.0, obj_name="CrimsonLance_floor")
    NW = S6.NW_DIR

    # ================= 1DEX1 =================
    t0 = S6.hd(S6.DX_END, (1.2, 25.0))
    a = S6.dex(frame=F0, loc=(*S6.DX_END, G), turn=t0, axe=False)  # топор за спиной
    a.pose(F0, "hold", extra={**S6.EGG_HUG, "head": (14, 0, 0)})
    a.face(F0, brows="up", mouth=0.0, lids=0.1)
    a.pose(T_B - 10, "hold", extra={**S6.EGG_HUG, "head": (2, 0, 0)}, easing="EASE_IN_OUT")
    # глаза: яйцо → Херобрин → окно → яйцо
    a.pose(T_B + 4, "hold", extra={**S6.EGG_HUG, "head": (22, 0, 0)}, easing="EASE_IN_OUT")
    a.look(T_B + 6, 0)
    a.pose(T_B + 18, "hold", extra={**S6.EGG_HUG, "head": (0, -4, 0)}, easing="EASE_IN_OUT")
    a.look(T_B + 18, -1)
    a.look(T_B + 24, 0)
    a.pose(T_B + 32, "hold", extra={**S6.EGG_HUG, "head": (-4, 34, 0)}, easing="EASE_IN_OUT")
    a.look(T_B + 31, 1)
    a.pose(T_B + 44, "hold", extra={**S6.EGG_HUG, "head": (18, 0, 0)}, easing="EASE_IN_OUT")
    a.look(T_B + 43, 0)
    a.blink(T_B + 47)
    # виноватая улыбка
    a.pose(T_B + 54, "hold", extra={**S6.EGG_HUG, "head": (4, 0, 8)}, easing="EASE_IN_OUT")
    a.face(T_B + 52, brows="sad", mouth=0.15, lids=0.15)
    # спиной к окну, лицом к юго-востоку
    t_se = S6.near(t0, S6.hd((0, 0), (-NW[0], -NW[1])))
    a.place(T_C + 2, turn=t0)
    a.place(T_C + 14, turn=t_se)
    a.pose(T_C + 14, "hold", extra={**S6.EGG_HUG, "chest": (-4, 0, 0), "head": (0, 0, 6)},
           easing="EASE_IN_OUT")
    sfx.mark(a.rig, T_C + 8, "step", amp=0.4)
    # прижал яйцо левой, честь — свободной правой (топор за спиной)
    HUG = {"arm_up.L": (-40, 0, -40), "arm_lo.L": (-80, 0, 0)}
    a.pose(T_C + 26, "salute", extra={**HUG, "chest": (-6, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_C + 26, brows="up", mouth=0.2, lids=0.0)
    a.pose(T_C + 44, "salute", extra={**HUG, "chest": (-6, 0, 0), "head": (-4, 0, 0)})
    a.blink(T_C + 36)
    sfx.at(T_C + 26, "dig/cloth1", obj=a.rig, vol=0.6)
    # присел — толчок
    a.pose(T_D - 6, "crouch", extra={**HUG, "arm_up.R": (20, 0, -12), "arm_lo.R": (-20, 0, 0)},
           easing="EASE_IN")
    a.face(T_D - 6, brows="angry", mouth=0.3, lids=0.0)
    a.pose(F_FLIP + 2, "tuck", extra=S6.EGG_TIGHT)
    a.pose(F_FLIP + N_FLIP, "tuck", extra=S6.EGG_TIGHT)
    # после окна — дальше падает по той же параболе (до крыши зала — в s6_090)
    for k in range(F1 - F_FLIP + 1):
        t = k / N_FLIP
        d, z = flip_path(G, t)
        z = max(z, Z + 14.0)
        a.place(F_FLIP + k, (S6.C[0] + NW[0] * d, S6.C[1] + NW[1] * d, z), interp="LINEAR")
    path = 'pose.bones["cog"].rotation_euler'
    a.key(path, 0, F_FLIP, 0.0, "BEZIER", "cog", "EASE_IN_OUT")
    a.key(path, 0, F_FLIP + 24, math.radians(-360.0), "LINEAR", "cog")
    a.key(path, 0, F_FLIP + 25, 0.0, "CONSTANT", "cog")
    a.free(F_FLIP + 1, F1)
    sfx.mark(a.rig, F_FLIP, "jump", amp=1.0)
    sfx.at(F_FLIP + 4, "synth/whoosh", obj=a.rig, vol=0.45, pitch=0.8)
    # стекло — когда спина у стекла (d ≈ 6,5)
    t_glass = next(k for k in range(N_FLIP + 1) if flip_path(G, k / N_FLIP)[0] >= 6.3)
    S6.glass_break(env["glass"], F_FLIP + t_glass, toward=NW, camera=view, seed=6080)
    a.face(F_FLIP + t_glass + 2, brows="up", mouth=0.5, lids=0.0)
    a.life(F0, F_FLIP - 2, seed=6081, amount=0.25, gaze=False)
    a.finish()
    held = S6.egg_hold(egg, a, F0, loc=EGG_ARM)
    S6.light_to_held(light, held, F0)
    beats = S6.beats_every(F0 + 4, F1 + 10, gap=18.0, accel=0.98, min_gap=12.0)
    props3d.egg_heartbeat(egg, light, beats, peak=10.0)

    # ================= Херобрин, Двойник =================
    ht = S6.hd(S6.H_IN, S6.DX_END)
    hb = S6.villain("herobrine", frame=F0, loc=(*S6.H_IN, G), turn=ht)
    V.eyes_glow(hb.ch, F0, strength=20.0, start=20.0, dur=1)
    hb.pose(F0, "idle", extra={"head": (2, 0, 0)})
    hb.face(F0, brows="angry", lids=0.1)
    # медленно-медленно: ладонь вверх
    hb.pose(10, "idle", extra={"head": (2, 0, 0)})
    hb.pose(54, "idle", extra=S6.PALM, easing="EASE_IN_OUT")
    hb.pose(T_D + 10, "idle", extra=S6.PALM)
    # 1DEX1 уходит в окно: голова за ним, ладонь висит в воздухе
    hb.pose(T_D + 26, "idle", extra={**S6.PALM, "head": (-2, _yaw(S6.H_IN, ht, S6.NW_IN), 0)},
            easing="EASE_IN_OUT")
    hb.pose(F1 - 12, "idle", extra={**S6.PALM, "head": (8, 0, 0)}, easing="EASE_IN_OUT")
    hb.pose(F1, "idle", extra={**S6.PALM, "head": (10, 0, 0)})
    hb.face(T_E + 6, brows="angry", lids=0.2)
    hb.life(F0, F1, seed=6082, amount=0.08, gaze=False, blinks=False)
    hb.finish()
    db = S6.villain("double", frame=F0, loc=(*S6.D_IN, G), turn=S6.hd(S6.D_IN, S6.DX_END))
    db.pose(F0, "hold")
    V.mirror_delay(hb, db, 22, F0, F1, bones=("head", "arm_up.L", "arm_lo.L"))
    db.life(F0, F1, seed=6083, amount=0.15)
    db.finish()

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(*S6.K_IN, G), turn=S6.hd(S6.K_IN, S6.DX_END))
    LOWER = {"arm_up.R": (-6, 0, 6), "arm_lo.R": (-10, 0, 0), "chest": (2, 0, 0),
             "head": (4, 0, 0)}
    k.pose(F0, "idle", extra=LOWER)
    k.face(F0, brows="up", lids=0.0, mouth=0.4)
    k.face(T_B, brows="up", lids=0.1, mouth=0.1)
    # на прыжок — делает шаг к окну
    k.pose(F_FLIP + 6, "idle", extra={**LOWER, "head": (-4, 0, 0)}, easing="EASE_OUT")
    k.face(F_FLIP + 4, brows="up", lids=0.0, mouth=0.35)
    k.walk(F_FLIP + 14, [(*S6.K_IN, G), (-0.6, 24.75, G)], speed=2.0)
    k.face(T_E + 10, brows="down", lids=0.1, mouth=0.0)
    k.life(F0, F1, seed=6084, amount=0.15, gaze=False)
    k.finish()

    # ================= Жнец, Багровый =================
    rt = S6.hd(S6.R_IN, S6.K_IN)
    rp = S6.villain("reaper", frame=F0, loc=(*S6.R_IN, G), turn=rt)
    rp.pose(F0, "hold", extra={"head": (6, _yaw(S6.R_IN, rt, S6.DX_END, 80), 10)})
    rp.pose(F_FLIP + 12, "hold", extra={"head": (0, _yaw(S6.R_IN, rt, S6.NW_IN, 80), 0)},
            easing="EASE_IN_OUT")
    rp.life(F0, F1, seed=6085, amount=0.25, gaze=False)
    rp.finish()
    fr2 = (RAIL_EGG[0] - TAKEOFF[0], RAIL_EGG[1] - TAKEOFF[1])
    n = math.hypot(*fr2)
    root2 = (RAIL_EGG[0] - fr2[0] / n * 0.55, RAIL_EGG[1] - fr2[1] / n * 0.55)
    cr = S6.villain("crimson", frame=F0, loc=(*root2, R), turn=S6.hd(root2, S6.DX_END),
                    weapon=False)
    cr.pose(F0, "kneel", extra={"head": (-6, 0, 0)})
    cr.face(F0, brows="up", lids=0.0, mouth=0.55)
    cr.face(F_FLIP + 8, brows="up", lids=0.0, mouth=0.8)
    cr.free(F0, F1)
    cr.life(F0, F1, seed=6086, amount=0.2, gaze=False)
    cr.finish()

    # ================= камеры =================
    # A: с места 1DEX1 (у его лица): ладонь тянется к нам
    look.camera_move(cams["A"], [
        (F0, (-1.13, 25.14, G + 1.6), (0.35, 25.55, G + 1.35), 32),
        (T_B - 1, (-1.0, 25.18, G + 1.58), (0.35, 25.55, G + 1.3), 40),
    ], ease="EASE_IN_OUT", shake=0.003, seed=6087)
    # B: его лицо крупно (со стороны Херобрина)
    look.camera_move(cams["B"], [
        (T_B, (-0.6, 25.15, G + 1.55), (-1.9, 24.92, G + 1.62), 42),
        (T_C - 1, (-0.65, 25.14, G + 1.55), (-1.9, 24.92, G + 1.6), 48),
    ], ease="EASE_IN_OUT", shake=0.003, seed=6088)
    # C: спереди (юго-восток): спиной к окну, честь
    look.camera_move(cams["C"], [
        (T_C, (-0.3, 22.6, G + 1.45), (-1.9, 24.9, G + 1.25), 30),
        (T_D - 1, (-0.35, 22.65, G + 1.4), (-1.95, 24.95, G + 1.1), 32),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6089)
    # D: снаружи сквозь окно: вылетает мимо нас
    out = (S6.C[0] + NW[0] * 11.4, S6.C[1] + NW[1] * 11.4)
    look.camera_move(cams["D"], [
        (T_D, (out[0], out[1], G + 3.2), (-1.9, 24.9, G + 1.35), 24),
        (F_FLIP + t_glass, (out[0], out[1], G + 3.2), (-2.8, 25.8, G + 1.6), 22),
        (T_E - 1, (out[0] + 0.1, out[1] - 0.1, G + 3.25), (-6.4, 29.4, G - 1.6), 20),
    ], ease="EASE_IN_OUT", shake=0.015, seed=6090)
    # E: от окна: пустая ладонь Херобрина, Двойник повторяет
    look.camera_move(cams["E"], [
        (T_E, (-2.3, 24.6, G + 1.5), (-0.1, 25.9, G + 1.3), 32),
        (F1, (-2.25, 24.65, G + 1.5), (0.0, 25.85, G + 1.35), 36),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6091)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
