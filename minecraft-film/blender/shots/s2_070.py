"""s2_070 · «Оно выбирает само» (12 с = 288 кадров). «Impending Boom».

Хранительница улыбается — тепло, чуть щурясь. Идёт к подоконнику и сама
тянется к яйцу — ХЛОП: яйцо перескакивает на подоконник юго-восточного окна.
Она разводит руками: видишь? Подносит фонарь к росписи на южной стене:
герой, над ним сияет яйцо — оно само выбирает хранителя.

1DEX1 с надеждой тычет себя пальцем в грудь: я? Брови домиком, улыбка.
Хранительница поворачивается к нему и медленно качает головой: нет.
Он сдувается — плечи вниз. Она отворачивается к росписи, а он показывает
яйцу язык.

Камеры: A — её улыбка; B — общий с севера над его головой (оба подоконника);
C — роспись «избранный» при фонаре; D — 1DEX1: «я?»; E — она качает головой;
F — он сдувается (D); G — язык яйцу.
"""

from mcfilm import anim, character, look, props3d, sets, sfx

from shots import s2_common as S2

F0, F1 = 1, 288
AT_SILL = (-3.65, 19.45)           # где она тянется к яйцу на юго-западном подоконнике
#                                    (угол подоконника — (-4, 19): ближе — рука и нога в нём)
AT_CHOSEN = (-1.6, 19.0)           # у росписи «избранный» (южная стена, y = 17)
KEEPER_START_TURN = 141.0          # конец s2_060: смотрит на 1DEX1
DEX_START_TURN = -36.0             # конец s2_060: на юго-западное окно


def _near(cur, ang):
    return cur + ((ang - cur + 180) % 360 - 180)


def _hd(p, q):
    return anim.Anim.heading(q[0] - p[0], q[1] - p[1])


def build():
    cams = {k: look.camera(f"Cam{k}", lens=35, loc=(0, 0, 0)) for k in "ABCDEG"}
    room = S2.build_room(F0, F1, camera=None, beats=(), aura_rate=0)
    Z = room["Z"]
    G = Z + S2.FLOOR
    k, a = room["keeper"], room["dex"]
    egg, light = room["room"]["egg"], room["room"]["egg_light"]
    dl, kl = room["dex_lantern"], room["keeper_lantern"]
    tongue = room["tongue"]
    ARM = sets.LANTERN_ARM
    c = kl.constraints[0]                             # её фонарь — в руке
    c.influence = 1.0
    c.keyframe_insert("influence", frame=1)
    props3d.lantern_rest(dl, (*S2.DEX_LANTERN_DOWN, G + 11 / 16 * props3d.LANTERN_SCALE))
    sill = (*S2.EGG_SILL, Z + 42.0)
    sill_se = (*S2.EGG_SILL_SE, Z + 42.0)
    egg.location = sill
    props3d.egg_light_follow(egg, light)
    egg.keyframe_insert("location", frame=F0)

    # ================= Хранительница =================
    k.place(F0, (*S2.AT_MURAL, G), turn=KEEPER_START_TURN)
    k.pose(F0, {**ARM, "head": (10, 0, 6)})
    k.face(F0, brows=0, mouth=0.1, lids=0.2)
    # улыбка: щурится, рот шире
    k.face(10, brows="up", mouth=0.16, lids=0.35)
    k.pose(14, {**ARM, "head": (4, 0, 10)}, easing="EASE_IN_OUT")
    k.pose(30, {**ARM, "head": (2, 0, 4)}, easing="EASE_IN_OUT")
    # к юго-западному подоконнику
    T_W1 = 20
    f = k.walk(T_W1, [(*S2.AT_MURAL, G), (*AT_SILL, G)], speed=1.28, ease=0.3,
               turn_rate=300, override=ARM)
    to_sill = _near(k._turn, _hd(AT_SILL, S2.EGG_SILL))
    k.place(f + 4, turn=to_sill)
    k.face(f, brows=0, mouth=0.1, lids=0.15)
    # рука чуть выше горизонтали: кисть над краем подоконника (верх Z+42), не в нём
    REACH = {**ARM, "arm_up.R": (-94, 0, 4), "arm_lo.R": (-8, 0, 0), "chest": (10, 0, 0),
             "head": (14, 0, 0)}
    k.pose(f + 4, {**ARM, "head": (12, 0, 0)})
    T_POP = f + 16
    k.pose(T_POP - 1, REACH, easing="EASE_IN_OUT")
    k.pose(T_POP + 6, {**REACH, "arm_up.R": (-84, 0, 8)}, easing="EASE_OUT")
    k.face(T_POP + 2, brows="up", lids=0.0, mouth=0.05)
    # смотрит, куда оно делось (на юго-восток — налево от неё), разводит руками
    to_se = _near(to_sill, _hd(AT_SILL, S2.EGG_SILL_SE))
    k.place(T_POP + 8, turn=to_sill)
    k.place(T_POP + 20, turn=to_se)
    k.pose(T_POP + 16, {**ARM, "head": (0, 0, 0)}, easing="EASE_IN_OUT")
    WIDE = {"arm_up.R": (-24, 0, -62), "arm_lo.R": (-26, 0, 0),
            "arm_up.L": (-24, 0, 58), "arm_lo.L": (-26, 0, 0),
            "chest": (-4, 0, 0), "head": (-4, 0, 10)}
    k.pose(T_POP + 26, WIDE, easing="EASE_OUT")
    k.face(T_POP + 26, brows=0, mouth=0.14, lids=0.3)
    k.pose(T_POP + 40, {**WIDE, "head": (-2, 0, 14)})
    # к росписи «избранный»
    T_W2 = T_POP + 36
    f = k.walk(T_W2, [(*AT_SILL, G), (*AT_CHOSEN, G)], speed=1.45, ease=0.3,
               turn_rate=300, override=ARM)
    south = _near(k._turn, 0.0)
    k.place(f + 4, turn=south)
    LIFT = {"arm_up.L": (-150, 0, 12), "arm_lo.L": (-10, 0, 0), "head": (-14, 0, 0)}
    T_LIFT = f + 4
    k.pose(T_LIFT + 8, LIFT, easing="EASE_OUT")
    k.pose(T_LIFT + 24, LIFT)
    # поворачивается к нему, медленно качает головой
    to_dex = _near(south, _hd(AT_CHOSEN, S2.DEX_UP))
    T_LOOK = T_LIFT + 34
    k.place(T_LOOK, turn=south)
    k.place(T_LOOK + 12, turn=to_dex)
    k.pose(T_LOOK, LIFT)
    k.pose(T_LOOK + 12, {**ARM, "head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_LOOK + 12, brows="sad", mouth=0.0, lids=0.15)
    T_SHAKE = T_LOOK + 14
    f_sh = k.shake_head(T_SHAKE, times=2, amp=16, period=14, base={**ARM, "head": (-2, 0, 0)})
    # отворачивается к росписи
    T_AWAY = f_sh + 4
    k.place(T_AWAY, turn=to_dex)
    k.place(T_AWAY + 12, turn=_near(to_dex, 0.0))
    k.pose(T_AWAY + 12, {**ARM, "head": (-10, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_AWAY + 10, brows=0, mouth=0.05, lids=0.2)

    # ================= 1DEX1 =================
    a.place(F0, (*S2.DEX_UP, G), turn=DEX_START_TURN)
    a.pose(F0, "hands_on_hips", extra={"chest": (-2, 0, 0), "head": (-2, 0, 12)})
    a.face(F0, brows="angry", mouth=0.0)
    # следит за ней (поворот головы/корпуса)
    a.pose(30, "hands_on_hips", extra={"head": (0, 0, 4)}, easing="EASE_IN_OUT")
    a.face(T_POP + 2, brows="up", lids=0.0, mouth=0.2)
    # хлопок: смотрит, куда прыгнуло (юго-восток — налево от него)
    to_se_d = _near(DEX_START_TURN, _hd(S2.DEX_UP, S2.EGG_SILL_SE))
    a.place(T_POP + 6, turn=DEX_START_TURN)
    a.place(T_POP + 20, turn=to_se_d)
    a.pose(T_POP + 12, "idle", extra={"head": (-2, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_POP + 24, brows="down", mouth=0.05)
    # смотрит на неё у росписи «избранный»
    to_k = _near(to_se_d, _hd(S2.DEX_UP, AT_CHOSEN))
    a.place(T_W2 + 10, turn=to_se_d)
    a.place(T_W2 + 26, turn=to_k)
    a.pose(T_W2 + 26, "idle", extra={"head": (-2, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_W2 + 26, brows=0, mouth=0.0)
    # «я?» — палец в грудь, брови домиком, улыбка
    T_ME = T_LIFT + 16
    ME = {"arm_up.R": (-36, 0, 34), "arm_lo.R": (-112, 0, 0), "chest": (-6, 0, 0),
          "head": (-6, 0, 8)}
    a.pose(T_ME, "idle", extra={"head": (-2, 0, 0)})
    a.pose(T_ME + 8, ME, easing="EASE_OUT")
    a.face(T_ME + 6, brows="up", lids=0.0, mouth=0.22)
    a.pose(T_ME + 12, {**ME, "arm_lo.R": (-106, 0, 0)})
    for fr in (T_ME + 8, T_ME + 16):                       # тычет себя в грудь: я?
        sfx.at(fr, "synth/thud", obj=a.rig, vol=0.15, pitch=1.3)
    a.pose(T_ME + 16, ME)
    a.pose(T_ME + 20, {**ME, "arm_lo.R": (-106, 0, 0)})
    a.pose(T_SHAKE - 2, {**ME, "head": (-4, 0, 10)})
    # сдувается
    T_SAD = T_SHAKE + 16
    sfx.at(T_SAD + 2, "synth/whoosh", obj=a.rig, vol=0.16, pitch=0.45)   # сдулся
    a.pose(T_SAD, ME)
    a.pose(T_SAD + 14, "sad", easing="EASE_IN_OUT")
    a.face(T_SAD + 6, brows="sad", lids=0.35, mouth=0.0)
    a.tilt(T_SAD, 0, 0)
    # она отвернулась — язык яйцу (юго-восток)
    T_TONGUE = T_AWAY + 12
    to_egg = _near(to_k, _hd(S2.DEX_UP, S2.EGG_SILL_SE))
    a.place(T_TONGUE - 10, turn=to_k)
    a.place(T_TONGUE - 2, turn=to_egg)
    a.pose(T_TONGUE - 2, "idle", extra={"head": (-4, 0, 0), "chest": (-4, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_TONGUE - 2, brows="angry", lids=0.4, mouth=0.15)
    character.show_tongue(tongue, T_TONGUE, F1 + 1)
    a.pose(T_TONGUE + 4, "idle", extra={"head": (-8, 0, -10), "chest": (-6, 0, 0)},
           easing="EASE_OUT")
    a.pose(T_TONGUE + 10, "idle", extra={"head": (-8, 0, 10), "chest": (-6, 0, 0)})
    a.pose(T_TONGUE + 16, "idle", extra={"head": (-8, 0, -10), "chest": (-6, 0, 0)})
    a.pose(F1, "idle", extra={"head": (-8, 0, 6), "chest": (-6, 0, 0)})

    k.life(F0, F1, seed=701, amount=0.35, blinks=True, gaze=False)
    a.life(F0, F1, seed=702, amount=0.4)
    k.finish()
    a.finish()
    props3d.lantern_sway(kl, F0, F1 + 10, amp=4.0, period=32, seed=11)

    # ================= камеры и яйцо =================
    cuts = [(F0, cams["A"]), (34, cams["B"]), (T_W2 + 20, cams["C"]), (T_ME - 4, cams["D"]),
            (T_LOOK + 10, cams["E"]), (T_SAD + 2, cams["D"]), (T_TONGUE - 6, cams["G"])]
    view = look.view_proxy(cuts)
    props3d.egg_teleport(egg, T_POP, sill_se, frm=sill, camera=view, seed=71)
    beats = [b for b in range(10, F1 - 4, 22)]
    props3d.egg_heartbeat(egg, light, beats)
    props3d.egg_aura(egg, (F0, T_POP), camera=view, rate=6.0, seed=4,
                     beats=[b for b in beats if b < T_POP], at=sill)
    props3d.egg_aura(egg, (T_POP, F1), camera=view, rate=6.0, seed=5,
                     beats=[b for b in beats if b >= T_POP], at=sill_se)

    S2.night_look(F0, F1, Z)
    kh = lambda p, dz: (p[0], p[1], G + dz)              # noqa: E731
    look.camera_move(cams["A"], [
        (F0, (-1.2, 23.3, G + 1.65), kh(S2.AT_MURAL, 1.5), 32),
        (33, (-1.3, 23.2, G + 1.65), kh(S2.AT_MURAL, 1.5), 36),
    ], ease="EASE_IN_OUT", shake=0.008, seed=171)
    look.camera_move(cams["B"], [
        (34, (1.2, 26.9, G + 2.9), (0.3, 19.5, G + 0.8), 22),
        (T_W2 + 19, (1.1, 26.75, G + 2.85), (0.2, 19.5, G + 0.85), 23),
    ], ease="EASE_IN_OUT", shake=0.01, seed=172)
    look.camera_move(cams["C"], [
        (T_W2 + 20, (0.4, 21.1, Z + 43.2), (-0.4, 17.0, Z + 43.4), 24),
        (T_ME - 5, (0.3, 20.95, Z + 43.2), (-0.2, 17.0, Z + 43.5), 26),
    ], ease="EASE_IN_OUT", shake=0.008, seed=173)
    look.camera_move(cams["D"], [
        (T_ME - 4, (-0.5, 23.6, G + 1.45), kh(S2.DEX_UP, 1.5), 32),
        (F1, (-0.4, 23.7, G + 1.45), kh(S2.DEX_UP, 1.45), 38),
    ], ease="EASE_IN_OUT", shake=0.008, seed=174)
    look.camera_move(cams["E"], [
        (T_LOOK + 10, (-0.5, 21.3, G + 1.6), kh(AT_CHOSEN, 1.6), 40),
        (T_SAD + 1, (-0.55, 21.2, G + 1.6), kh(AT_CHOSEN, 1.62), 46),
    ], ease="EASE_IN_OUT", shake=0.008, seed=175)
    look.camera_move(cams["G"], [
        (T_TONGUE - 6, (3.2, 21.6, G + 1.6), kh(S2.DEX_UP, 1.55), 42),
        (F1, (3.05, 21.75, G + 1.6), kh(S2.DEX_UP, 1.6), 50),
    ], ease="EASE_IN_OUT", shake=0.008, seed=176)
    S2.cuts(cuts)
    print(f"s2_070: pop={T_POP} w2={T_W2} lift={T_LIFT} me={T_ME} look={T_LOOK} "
          f"shake={T_SHAKE}..{f_sh} sad={T_SAD} away={T_AWAY} tongue={T_TONGUE}")
    return dict(frames=(F0, F1))
