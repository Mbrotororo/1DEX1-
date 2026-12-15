"""s6_090 · Крыша зала (5 с = 120 кадров). Снаружи, красная ночь.

A (1–28): общий со стены за залом: 1DEX1 после сальто летит из окна башни,
в воздухе разворачивается и падает на крышу зала спиной, яйцо прижато к
груди. Пыль, грохот черепицы.
B (29–57): сбоку: едет на спине по скату ногами вперёд, как с горки, —
ногами в стену внешней стены. Подбросило, упал обратно.
C (58–120): от стены, сверху-спереди: голова откинута, глаза закрыты.
Поднимает голову — яйцо стучит, светится. Полуулыбка, роняет голову.
Потом глаза — вверх, назад, на окно башни — и округляются (что там — s6_100).
"""

from mcfilm import look, particles, props3d, sfx

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6
from shots.s6_080 import N_FLIP, EGG_ARM, flip_path

F0, F1 = 1, 120
T_B, T_C = 29, 58
K0 = 39                      # кадр f этого шота = кадр полёта k (от отрыва в s6_080) − K0
HUG = S6.EGG_TIGHT           # яйцо — двумя руками, топор за спиной
# лежит на спине на скате (с tilt −45): ноги прямо, яйцо прижато к груди
LIE = {"chest": (0, 0, 0), "head": (20, 0, 0),
       "leg_up.R": (-4, 0, -6), "leg_lo.R": (6, 0, 0),
       "leg_up.L": (-8, 0, 6), "leg_lo.L": (10, 0, 0),
       **HUG}
SLOPE = -45.0                # наклон тела, лежащего вдоль ската (голова — вверх по скату)
LIFT = 0.18                  # спина над скатом (полтолщины тела по нормали)


def roof_z(Z, y):
    """Скат северной половины крыши зала (по рёбрам ступенек): y 31…38."""
    return Z + 48.5 - y


def fall_at(Z, G, k):
    """Точка полёта из s6_080 через k кадров после отрыва."""
    d, z = flip_path(G, k / N_FLIP)
    return (S6.C[0] + S6.NW_DIR[0] * d, S6.C[1] + S6.NW_DIR[1] * d, z)


def landing(Z, G):
    """Где и когда падает на крышу: (T_LAND, LAND, STOP, поворот в полёте, поворот
    на скате). STOP — где лежит в конце (ступни в стене); им пользуется s6_110."""
    k_land = next(k for k in range(K0, K0 + 60)
                  if fall_at(Z, G, k)[2] <= roof_z(Z, fall_at(Z, G, k)[1]) + LIFT)
    lx, ly, _ = fall_at(Z, G, k_land)
    land = (lx, ly, roof_z(Z, ly) + LIFT)
    stop = (lx - 0.62, 37.84, roof_z(Z, 37.84) + LIFT)     # ступни — в стену (y 38)
    t_se = S6.hd((0, 0), (-S6.NW_DIR[0], -S6.NW_DIR[1]))   # спиной к окну, как в s6_080
    t_slide = S6.near(t_se, S6.hd(land[:2], stop[:2]))      # в воздухе: +150° влево
    return k_land - K0, land, stop, t_se, t_slide


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0)
    Z, G = env["Z"], env["G"]
    egg, light = env["egg"], env["egg_light"]
    S5.key_visible(env["glass"], F0, False)          # окно уже разбито

    T_LAND, LAND, STOP, t_se, t_slide = landing(Z, G)
    T_STOP = T_LAND + 15

    # ================= 1DEX1 =================
    a = S6.dex(frame=F0, loc=fall_at(Z, G, K0 + F0), turn=t_se, axe=False)  # топор за спиной
    a.pose(F0, "tuck", extra=HUG)
    a.face(F0, brows="up", mouth=0.5, lids=0.0)
    a.free(F0, F1)
    for f in range(F0, T_LAND):
        a.place(f, fall_at(Z, G, K0 + f), interp="LINEAR")
    # в воздухе: раскрылся, развернулся лицом вниз по скату, откинулся на спину
    a.place(F0 + 6, turn=t_se)
    a.place(T_LAND - 2, turn=t_slide)
    a.tilt(F0 + 8, 0, 0)
    a.tilt(T_LAND - 1, SLOPE + 10, 0)
    a.pose(F0 + 8, "tuck", extra=HUG)
    a.pose(T_LAND - 3, {**LIE, "head": (34, 0, 0), "leg_up.R": (-40, 0, -6),
                        "leg_up.L": (-30, 0, 6)}, easing="EASE_OUT")
    a.face(T_LAND - 6, brows="up", mouth=0.75, lids=0.0)
    sfx.at(F0 + 4, "synth/whoosh", obj=a.rig, vol=0.5, pitch=0.7)
    # удар о крышу спиной
    a.place(T_LAND, LAND, interp="LINEAR")
    a.tilt(T_LAND, SLOPE, 0, interp="LINEAR")
    a.pose(T_LAND + 1, {**LIE, "head": (6, 0, 0)})
    a.face(T_LAND, brows="angry", mouth=0.2, lids=0.8)
    a.face(T_LAND + 4, brows="up", mouth=0.45, lids=0.0)
    a.pose(T_LAND + 6, {**LIE, "head": (28, 0, 0)}, easing="EASE_OUT")
    sfx.at(T_LAND, "synth/thud", obj=a.rig, vol=1.0)
    sfx.at(T_LAND, "dig/stone1", obj=a.rig, vol=1.0, pitch=0.85)
    sfx.at(T_LAND + 1, "dig/stone3", obj=a.rig, vol=0.8, pitch=0.7)
    particles.burst("RoofDust", (LAND[0], LAND[1] - 0.5, LAND[2] + 0.3), T_LAND, kind="poof",
                    count=16, speed=(0.8, 2.2), life=(10, 20), size=(0.22, 0.14),
                    gravity=-0.6, camera=view, seed=6090, radius=0.45)
    # едет по скату ногами вперёд: быстро → медленнее
    n = T_STOP - T_LAND
    for i in range(1, n + 1):
        e = 1 - (1 - i / n) ** 1.6
        y = LAND[1] + (STOP[1] - LAND[1]) * e
        x = LAND[0] + (STOP[0] - LAND[0]) * e
        a.place(T_LAND + i, (x, y, roof_z(Z, y) + LIFT), interp="LINEAR")
    for i, f in enumerate(range(T_LAND + 2, T_STOP, 3)):
        sfx.at(f, f"dig/stone{1 + i % 4}", obj=a.rig, vol=0.55, pitch=0.6 + 0.05 * (i % 3))
    # ногами в стену: подбросило (корпус вперёд), упал обратно
    sfx.at(T_STOP, "synth/thud", obj=a.rig, vol=0.7, pitch=1.1)
    sfx.at(T_STOP, "step/stone3", obj=a.rig, vol=0.9)
    a.tilt(T_STOP, SLOPE, 0)
    a.tilt(T_STOP + 3, SLOPE + 22, 0)
    a.tilt(T_STOP + 9, SLOPE, 0, interp="LINEAR")
    a.tilt(T_STOP + 11, SLOPE - 2, 0)
    a.tilt(T_STOP + 14, SLOPE, 0)
    a.pose(T_STOP + 3, {**LIE, "head": (34, 0, 0), "leg_lo.R": (30, 0, 0),
                        "leg_lo.L": (24, 0, 0)}, easing="EASE_OUT")
    a.face(T_STOP, brows="angry", mouth=0.0, lids=0.9)
    # голова назад, глаза закрыты — выдох
    T_REST = T_STOP + 10
    a.pose(T_REST, {**LIE, "head": (-12, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_REST, brows="sad", mouth=0.15, lids=1.0)
    # поднимает голову: яйцо стучит. Полуулыбка
    T_EGG = T_C + 8
    a.pose(T_EGG, {**LIE, "head": (36, 0, 0), "chest": (10, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_EGG - 2, brows="up", mouth=0.0, lids=0.0)
    a.blink(T_EGG + 8)
    a.face(T_EGG + 14, brows="sad", mouth=0.25, lids=0.25)
    a.pose(T_EGG + 18, {**LIE, "head": (30, 0, 6), "chest": (8, 0, 0)}, easing="EASE_IN_OUT")
    a.pose(T_EGG + 28, {**LIE, "head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_EGG + 28, brows="sad", mouth=0.2, lids=0.85)
    sfx.at(T_EGG + 24, "dig/cloth1", obj=a.rig, vol=0.3, pitch=0.8)
    # глаза — вверх, назад, на окно башни — и округляются
    T_UP = T_EGG + 36
    a.face(T_UP, brows="up", mouth=0.0, lids=0.0)
    a.pose(T_UP + 6, {**LIE, "head": (-34, 10, 0)}, easing="EASE_IN_OUT")
    a.face(T_UP + 10, brows="up", mouth=0.4, lids=0.0)
    a.blink(T_UP + 1)
    a.life(T_C, F1, seed=6091, amount=0.2, gaze=False, sway=False)
    a.finish()
    held = S6.egg_hold(egg, a, F0, loc=EGG_ARM)
    S6.light_to_held(light, held, F0)
    beats = [6, 24, 40, T_EGG - 2, T_EGG + 10, T_UP + 4, T_UP + 16]
    props3d.egg_heartbeat(egg, light, [b for b in beats if F0 <= b <= F1], peak=10.0)

    # ================= камеры =================
    # A: со стены за залом (восточнее трубы): башня, крыша — падает на крышу
    look.camera_move(cams["A"], [
        (F0, (-14.5, 39.0, Z + 17.5), fall_at(Z, G, K0 + 6), 18),
        (T_LAND, (-14.45, 39.0, Z + 17.45), (LAND[0], LAND[1], LAND[2] + 0.8), 22),
        (T_B - 1, (-14.4, 39.0, Z + 17.4), (LAND[0] - 0.3, LAND[1] + 0.9, LAND[2] - 0.2), 24),
    ], ease="EASE_OUT", shake=0.012, seed=6092)
    # B: сбоку, над скатом: едет справа налево — в стену
    look.camera_move(cams["B"], [
        (T_B, (-15.4, 36.7, Z + 13.6), (LAND[0], 36.3, Z + 12.4), 26),
        (T_STOP, (-15.4, 36.75, Z + 13.55), (STOP[0], 37.2, Z + 11.7), 28),
        (T_C - 1, (-15.38, 36.8, Z + 13.5), (STOP[0], 37.15, Z + 11.8), 30),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6093)
    # C: от стены, сверху-спереди: лицо, яйцо на груди
    look.camera_move(cams["C"], [
        # почти над лицом (со стороны головы): яйцо на груди лицо не закрывает
        (T_C, (-12.35, 36.95, Z + 14.0), (STOP[0] + 0.15, 36.85, Z + 12.0), 24),
        (T_EGG + 20, (-12.35, 36.98, Z + 13.95), (STOP[0] + 0.15, 36.95, Z + 12.0), 28),
        (F1, (-12.37, 37.0, Z + 13.9), (STOP[0] + 0.15, 36.8, Z + 12.1), 30),
    ], ease="EASE_IN_OUT", shake=0.004, seed=6094)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
