"""s2_080 · Кровавая луна (8 с = 192 кадра). «Impending Boom» → «Gustav Sting».

ХЛОП — яйцо само возвращается с подоконника на постамент. Язык прячется.
Сердце стучит всё чаще: «тук-тук… тук-тук-тук», искры летят гуще.
Луна в юго-западном окне наливается красным, по комнате ползёт красный
свет. Хранительница и 1DEX1 медленно поворачиваются к окну. У него глаза
круглые, у неё брови сдвинуты: началось.

Наезд через яйцо на окно: яйцо силуэтом внизу, за ним Хранительница,
в окне — красная луна. Конец сцены 2.

Камеры: A — 1DEX1 (язык, хлопок); B — общий: яйцо снова на месте;
C — оба поворачиваются к окну; D — наезд через яйцо на окно.
"""

import bpy

from mcfilm import anim, character, look, props3d, sets, sfx

from shots import s2_common as S2

F0, F1 = 1, 192
T_POP, T_B, T_C, T_D = 14, 34, 74, 112
T_RED0, T_RED1 = 60, 170
AT_CHOSEN = (-1.6, 19.0)            # где она осталась (s2_070)
DEX_TURN0 = 36.0                    # конец s2_070: на юго-восточный подоконник
KEEPER_TURN0 = 0.0


def _near(cur, ang):
    return cur + ((ang - cur + 180) % 360 - 180)


def _hd(p, q):
    return anim.Anim.heading(q[0] - p[0], q[1] - p[1])


def build():
    cams = {k: look.camera(f"Cam{k}", lens=35, loc=(0, 0, 0)) for k in "ABCD"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"]), (T_D, cams["D"])]
    view = look.view_proxy(cuts)
    room = S2.build_room(F0, F1, camera=view, beats=(), aura_rate=0)
    Z = room["Z"]
    G = Z + S2.FLOOR
    k, a = room["keeper"], room["dex"]
    egg, light = room["room"]["egg"], room["room"]["egg_light"]
    dl, kl = room["dex_lantern"], room["keeper_lantern"]
    moon = room["room"]["moon"]
    ARM = sets.LANTERN_ARM
    c = kl.constraints[0]
    c.influence = 1.0
    c.keyframe_insert("influence", frame=1)
    props3d.lantern_rest(dl, (*S2.DEX_LANTERN_DOWN, G + 11 / 16 * props3d.LANTERN_SCALE))
    ped = (S2.C[0], S2.C[1], Z + 42.0)
    sill_se = (*S2.EGG_SILL_SE, Z + 42.0)
    egg.location = sill_se
    props3d.egg_light_follow(egg, light)
    egg.keyframe_insert("location", frame=F0)
    props3d.egg_teleport(egg, T_POP, ped, frm=sill_se, camera=view, seed=81)

    # сердце чаще и чаще; искры гуще
    beats, b, gap = [], 6, 24.0
    while b < F1 - 4:
        beats.append(int(b))
        b += gap
        gap = max(11.0, gap * 0.86)
    props3d.egg_heartbeat(egg, light, beats, base=2.4, peak=9.0)
    props3d.egg_aura(egg, (F0, T_POP), camera=view, rate=6.0, seed=6,
                     beats=[x for x in beats if x < T_POP], at=sill_se)
    props3d.egg_aura(egg, (T_POP, F1), camera=view, rate=11.0, seed=7,
                     beats=[x for x in beats if x >= T_POP], at=ped)

    # ================= 1DEX1 =================
    to_egg0 = DEX_TURN0
    a.place(F0, (*S2.DEX_UP, G), turn=to_egg0)
    a.pose(F0, "idle", extra={"head": (-8, 0, 6), "chest": (-6, 0, 0)})
    a.face(F0, brows="angry", lids=0.4, mouth=0.15)
    character.show_tongue(room["tongue"], F0, T_POP + 2)
    # хлоп! — вздрогнул, язык спрятал, смотрит на постамент
    a.pose(T_POP + 2, "idle", extra={"chest": (-8, 0, 0), "head": (-10, 0, 0),
                                     "arm_up.R": (-20, 0, -20), "arm_up.L": (-20, 0, 20)},
           easing="EASE_OUT")
    a.face(T_POP + 2, brows="up", lids=0.0, mouth=0.25)
    a.blink(T_POP + 4)
    to_ped = _near(to_egg0, _hd(S2.DEX_UP, S2.C))
    a.place(T_POP + 8, turn=to_egg0)
    a.place(T_POP + 20, turn=to_ped)
    a.pose(T_POP + 20, "idle", extra={"head": (4, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_POP + 24, brows="up", mouth=0.05)
    # к окну: медленно, глаза круглые
    to_win = _near(to_ped, _hd(S2.DEX_UP, S2.SW_WINDOW))
    a.place(T_C + 4, turn=to_ped)
    sfx.at(T_C - 6, "ambient/cave/cave13", vol=0.55, flat=True)       # луна краснеет
    a.place(T_C + 24, turn=to_win)
    a.pose(T_C + 24, "idle", extra={"head": (-6, 0, 0), "chest": (-2, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_C + 22, brows="up", lids=0.0, mouth=0.3)
    a.pose(F1, "idle", extra={"head": (-8, 0, 0), "chest": (-4, 0, 0)})

    # ================= Хранительница =================
    k.place(F0, (*AT_CHOSEN, G), turn=KEEPER_TURN0)
    k.pose(F0, {**ARM, "head": (-10, 0, 0)})
    k.face(F0, brows=0, mouth=0.05, lids=0.2)
    k_ped = _near(KEEPER_TURN0, _hd(AT_CHOSEN, S2.C))
    k.place(T_POP + 4, turn=KEEPER_TURN0)
    k.place(T_POP + 18, turn=k_ped)
    k.pose(T_POP + 18, {**ARM, "head": (6, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_POP + 10, brows="up", lids=0.0, mouth=0.0)
    k.face(T_POP + 40, brows=0, lids=0.1)
    k_win = _near(k_ped, _hd(AT_CHOSEN, S2.SW_WINDOW))
    k.place(T_C, turn=k_ped)
    k.place(T_C + 18, turn=k_win)
    LIFT = {"arm_up.L": (-96, 0, 16), "arm_lo.L": (-20, 0, 0), "head": (-10, 0, 0)}
    k.pose(T_C + 18, LIFT, easing="EASE_IN_OUT")
    k.face(T_C + 16, brows="down", lids=0.0, mouth=0.0)
    k.pose(F1, {**LIFT, "head": (-12, 0, 0)})

    k.life(F0, F1, seed=801, amount=0.3, blinks=True, gaze=False)
    a.life(F0, F1, seed=802, amount=0.4)
    k.finish()
    a.finish()
    props3d.lantern_sway(kl, F0, F1 + 10, amp=3.0, period=30, seed=12)

    # ================= свет: луна краснеет =================
    S2.night_look(F0, F1, Z)
    props3d.moon_redden(moon, T_RED0, T_RED1, strength=4.5)
    sun = bpy.data.objects.get("Sun")
    if sun:
        ld = sun.data
        ld.keyframe_insert("color", frame=T_RED0)
        ld.color = (1.0, 0.22, 0.14)
        ld.keyframe_insert("color", frame=T_RED1)
        ld.keyframe_insert("energy", frame=T_RED0)
        ld.energy = ld.energy * 2.2
        ld.keyframe_insert("energy", frame=T_RED1)
    # красный отсвет из окна внутрь комнаты
    red = look.area("MoonRed", (-4.2, 18.0, Z + 43.6), (0.5, 22.5, Z + 41.5), size=1.6,
                    power=0.0, color=(1.0, 0.18, 0.1), shadow=False)
    red.data.keyframe_insert("energy", frame=T_RED0)
    red.data.energy = 520.0
    red.data.keyframe_insert("energy", frame=T_RED1)

    # ================= камеры =================
    kh = lambda p, dz: (p[0], p[1], G + dz)              # noqa: E731
    look.camera_move(cams["A"], [
        (F0, (3.2, 21.6, G + 1.55), kh(S2.DEX_UP, 1.6), 46),
        (T_B - 1, (3.1, 21.7, G + 1.55), kh(S2.DEX_UP, 1.58), 42),
    ], ease="EASE_IN_OUT", shake=0.008, seed=181)
    look.camera_move(cams["B"], [
        (T_B, (2.6, 25.3, G + 1.9), (0.3, 22.2, G + 1.0), 26),
        (T_C - 1, (2.4, 25.1, G + 1.85), (0.3, 22.2, G + 1.05), 29),
    ], ease="EASE_IN_OUT", shake=0.008, seed=182)
    look.camera_move(cams["C"], [
        (T_C, (3.8, 20.8, G + 1.5), (0.0, 22.05, G + 1.3), 20),
        (T_D - 1, (3.7, 20.9, G + 1.5), (0.0, 22.05, G + 1.35), 21),
    ], ease="EASE_IN_OUT", shake=0.008, seed=183)
    look.camera_move(cams["D"], [
        # конец наезда — на линии «камера → юго-западное окно → луна» (азимут 142):
        # луна выходит из-за яйца; камера низко, чтобы подвесной фонарь был выше луны
        (T_D, (2.6, 25.5, Z + 42.25), (-3.9, 18.1, Z + 42.9), 24),
        (F1, (1.05, 24.4, Z + 42.2), (-3.9, 18.1, Z + 42.95), 30),
    ], ease="EASE_IN_OUT", shake=0.006, seed=184)
    S2.cuts(cuts)
    print(f"s2_080: pop={T_POP} beats={beats}")
    return dict(frames=(F0, F1))
