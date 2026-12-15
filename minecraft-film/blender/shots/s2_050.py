"""s2_050 · Стук сердца. Роспись. Луна (10 с = 240 кадров). «Impending Boom».

Тишина. Яйцо стучит, как сердце: «тук-тук» — крапинки вспыхивают, свет
фиолетовый толкается в стены, искры над яйцом подпрыгивают в такт.
1DEX1 перестаёт корчить рожи, рука медленно опускается.

Хранительница открывает глаза, берёт свой фонарь, встаёт и идёт к росписи
на западной стене. Поднимает фонарь: красная луна над яйцом, яйцо с
трещиной, дракончик. Фонарь медленно ведёт слева направо. Потом она
поворачивается к юго-западному окну: там всходит луна, пока белая.
1DEX1 смотрит с росписи на луну и обратно, глаза круглые: сегодня ночью.

Камеры: A — крупно яйцо (стук, искры); B — 1DEX1: рука опускается, следит
за ней глазами; C — роспись при свете фонаря (панорама слева направо, она
справа в кадре); D — окно с луной через её плечо; E — 1DEX1: роспись →
луна → роспись, глаза круглые.
"""

from mcfilm import anim, look, props3d, sets

from shots import s2_common as S2

F0, F1 = 1, 240
BEATS = [8, 30, 52, 74, 96, 118, 140, 162, 184, 206, 228]
T_B, T_C, T_D, T_E = 44, 100, 150, 196
MURAL_X = -5.0                     # грань западной стены
MURAL_Z = 43.5                     # середина росписи над Z
AT_MURAL = (-2.6, 21.6)            # где она стоит с фонарём у росписи
WEST = -90.0                       # turn: лицом на запад


def _near(cur, ang):
    """Тот же угол ang, но ближайший к cur (без лишнего оборота)."""
    return cur + ((ang - cur + 180) % 360 - 180)


def build():
    cams = {k: look.camera(f"Cam{k}", lens=40, loc=(0, 0, 0)) for k in "ABCDE"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"]), (T_D, cams["D"]),
            (T_E, cams["E"])]
    view = look.view_proxy(cuts)
    room = S2.build_room(F0, F1, camera=view, beats=BEATS, aura_rate=6.0)
    Z = room["Z"]
    G = Z + S2.FLOOR
    R = Z + S2.RING
    k, a = room["keeper"], room["dex"]
    kl = room["keeper_lantern"]
    ARM = sets.LANTERN_ARM
    props3d.lantern_sway(room["dex_lantern"], F0, F1 + 10, amp=4.0, period=30, seed=9)

    # ================= Хранительница: фонарь, встаёт, к росписи, к окну =================
    k.pose(F0, S2.KNEEL)
    k.face(16, lids=0.0)                                # открывает глаза
    T_UP = 30                                           # фонарь в руке (за кадром — крупно яйцо)
    k.pose(T_UP - 10, S2.KNEEL)
    k.pose(T_UP, {**S2.KNEEL, "arm_up.L": (-8, 0, 40), "arm_lo.L": (-12, 0, 0),
                  "head": (14, -30, 0)}, easing="EASE_IN_OUT")
    props3d.lantern_rest(kl, (S2.KEEPER_LANTERN[0], S2.KEEPER_LANTERN[1],
                              R + 11 / 16 * props3d.LANTERN_SCALE), until=T_UP)
    k.pose(T_UP + 14, {**ARM, "head": (4, -20, 0)}, easing="EASE_IN_OUT")   # встала
    k.place(T_UP + 4, (*S2.KEEPER_AT, R), turn=180)
    # по полублокам кольца на запад до края (x −1), шажок-прыжок вниз на пол,
    # к западной стене. Не идти вниз по наклонной: walk опускает тело, пока
    # задняя нога ещё над полублоком, — и она уходит в него на 20 см
    path = [(*S2.KEEPER_AT, R), (-0.85, 21.25, R)]
    f = k.walk(T_UP + 12, path, speed=1.6, ease=0.25, turn_rate=300, override=ARM)
    f = k.hop_down(f, dist=0.9, dz=-(R - G), height=0.18, n_air=10, override=ARM)
    T_HOP = f
    f = k.walk(f, [k._loc, (*AT_MURAL, G)], speed=1.6, ease=0.25, turn_rate=300,
               override=ARM)
    west = _near(k._turn, WEST)
    k.place(f + 5, turn=west + 16)
    # фонарь вверх к росписи и медленно слева направо (для неё: юг → север)
    LIFT = {"arm_up.L": (-150, 0, 14), "arm_lo.L": (-10, 0, 0), "head": (-12, 0, 0)}
    T_LIFT = max(f + 4, T_C + 2)
    k.pose(f, ARM)
    k.pose(T_LIFT + 8, LIFT, easing="EASE_OUT")
    k.place(T_LIFT + 8, turn=west + 16)
    k.place(T_D - 4, turn=west - 16, interp="LINEAR")
    k.pose(T_D - 4, LIFT)
    # к окну (юго-запад): поворот налево, фонарь к окну
    to_win = _near(west - 16, anim.Anim.heading(S2.SW_WINDOW[0] - AT_MURAL[0],
                                                S2.SW_WINDOW[1] - AT_MURAL[1]))
    k.place(T_D + 10, turn=to_win)
    WIN = {"arm_up.L": (-118, 0, 18), "arm_lo.L": (-12, 0, 0), "head": (-14, 0, 0)}
    k.pose(T_D + 10, WIN, easing="EASE_IN_OUT")
    k.pose(F1, {**WIN, "arm_up.L": (-122, 0, 18)})
    k.face(T_C + 6, lids=0.15, brows=0)

    # ================= 1DEX1: у яйца с севера; рожа сходит, следит за ней =================
    EAR = {**ARM, "arm_up.R": (-40, 0, -58), "arm_lo.R": (-118, 0, 0), "head": (-2, 8, -16)}
    a.place(F0, (*S2.DEX_STOP, G), turn=0)
    a.pose(F0, "idle", extra=EAR)
    a.face(F0, brows="one_up", mouth=0.3)
    a.pose(T_B + 4, "idle", extra=EAR)
    a.face(T_B + 6, brows=0, mouth=0.05)
    a.pose(T_B + 26, "idle", extra={**ARM, "head": (2, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_B + 24, brows="up", mouth=0.0)
    # +y у головы — налево от него; она уходит на запад — направо (−y)
    a.pose(T_B + 44, "idle", extra={**ARM, "head": (0, -38, 0)}, easing="EASE_IN_OUT")
    a.place(T_B + 40, turn=0)
    a.place(T_C - 2, turn=-45)
    a.pose(T_C, "idle", extra={**ARM, "head": (-8, -12, 0)}, easing="EASE_IN_OUT")
    # E: роспись (−15) → луна (+15, выше) → роспись; глаза круглые
    a.pose(T_E - 2, "idle", extra={**ARM, "head": (-8, -14, 0)})
    a.pose(T_E + 10, "idle", extra={**ARM, "head": (-14, 16, 0)}, easing="EASE_IN_OUT")
    a.face(T_E + 12, brows="up", lids=0.0, mouth=0.15)
    a.pose(T_E + 22, "idle", extra={**ARM, "head": (-8, -14, 0)}, easing="EASE_IN_OUT")
    a.pose(T_E + 32, "idle", extra={**ARM, "head": (-14, 16, 0)}, easing="EASE_IN_OUT")
    a.face(T_E + 32, brows="up", lids=0.0, mouth=0.3)
    a.pose(F1, "idle", extra={**ARM, "head": (-16, 16, 0), "chest": (-4, 0, 0)})

    k.life(F0, F1, seed=501, amount=0.35, blinks=True, gaze=False)
    a.life(F0, F1, seed=502, amount=0.4)
    k.finish()
    a.finish()

    S2.night_look(F0, F1, Z)
    E = (S2.C[0], S2.C[1], Z + 42.45)
    look.camera_move(cams["A"], [
        (F0, (3.6, 23.9, G + 1.65), E, 30),
        (T_B - 1, (3.35, 23.75, G + 1.62), E, 34),
    ], ease="EASE_IN_OUT", shake=0.006, seed=151)
    D = (S2.DEX_STOP[0], S2.DEX_STOP[1], G + 1.5)
    look.camera_move(cams["B"], [
        (T_B, (-0.75, 23.75, G + 1.3), (D[0], D[1], G + 1.6), 36),
        (T_C - 1, (-0.7, 23.8, G + 1.3), (D[0], D[1], G + 1.62), 40),
    ], ease="EASE_IN_OUT", shake=0.008, seed=152)
    # C: панорама по росписи (юг → север), она справа в кадре
    look.camera_move(cams["C"], [
        (T_C, (-0.4, 20.4, Z + 43.6), (MURAL_X, 20.6, Z + 43.3), 26),
        (T_C + 26, (-0.45, 21.3, Z + 43.6), (MURAL_X, 22.5, Z + 43.3), 26),
        (T_D - 1, (-0.5, 22.6, Z + 43.6), (MURAL_X, 24.4, Z + 43.3), 26),
    ], ease="EASE_IN_OUT", shake=0.008, seed=153)
    # D: окно с луной через её плечо (она у правого края)
    look.camera_move(cams["D"], [
        (T_D, (-0.9, 23.0, Z + 43.2), (-4.4, 18.2, Z + 43.6), 28),
        (T_E - 1, (-1.0, 22.85, Z + 43.15), (-4.4, 18.2, Z + 43.75), 31),
    ], ease="EASE_IN_OUT", shake=0.008, seed=154)
    look.camera_move(cams["E"], [
        (T_E, (-1.2, 24.6, G + 1.35), (D[0], D[1], G + 1.6), 44),
        (F1, (-1.05, 24.7, G + 1.35), (D[0], D[1], G + 1.62), 50),
    ], ease="EASE_IN_OUT", shake=0.008, seed=155)
    S2.cuts(cuts)
    print(f"s2_050: up={T_UP} hop_end={T_HOP} walk_end={f} lift={T_LIFT} win={T_D + 10} turn_win={to_win:.0f}")
    return dict(frames=(F0, F1))
