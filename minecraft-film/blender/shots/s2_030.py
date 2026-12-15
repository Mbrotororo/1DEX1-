"""s2_030 · Комната яйца (8 с = 192 кадра). Музыка «Impending Boom».

Взгляд 1DEX1: камера поднимается из проёма лестницы над перилами, и мы
впервые видим комнату. Посередине обсидиановый постамент, на нём чёрное
яйцо с фиолетовыми крапинками; над ним медленно поднимаются фиолетовые
искры. На стенах старая роспись, в юго-западном окне всходит белая луна.
Перед яйцом на коленях Хранительница, глаза закрыты, правая ладонь у яйца.

B: ближе — Хранительница: спокойное лицо в фиолетовом свете, искры
поднимаются мимо её ладони. Медленный наезд.

1DEX1 в кадре нет (камера A — это он; его фонарь — свет у камеры).
"""

from mcfilm import look

from shots import s2_common as S2

F0, F1 = 1, 192
T_B = 100


def build():
    camA = look.camera("CamA", lens=24, loc=(5.0, 22.15, 0.0))
    camB = look.camera("CamB", lens=40, loc=(-1.8, 23.2, 0.0))
    view = look.view_proxy([(F0, camA), (T_B, camB)])
    room = S2.build_room(F0, F1, camera=view, dex=False)
    Z = room["Z"]
    k = room["keeper"]
    # ладонь чуть «слушает» яйцо: еле заметное движение
    for i, f in enumerate(range(F0, F1 + 1, 40)):
        dz = 4 if i % 2 else -2
        k.pose(f, {**S2.KNEEL, "arm_up.R": (-62 + dz, 0, 10)}, easing="EASE_IN_OUT")
    k.life(F0, F1, seed=301, amount=0.35, blinks=False, gaze=False)
    k.finish()

    S2.night_look(F0, F1, Z)
    # фонарь 1DEX1 у камеры A (он поднимается по последним ступеням)
    pov = look.point("PovLantern", (5.3, 22.4, Z + 40.6), color=(1.0, 0.66, 0.36),
                     power=110.0, radius=0.12)
    for f, z in ((F0, Z + 41.3), (30, Z + 41.75), (T_B - 10, Z + 42.5)):
        pov.location.z = z
        pov.keyframe_insert("location", index=2, frame=f)
    pov.data.energy = 110.0
    pov.data.keyframe_insert("energy", frame=T_B - 1)
    pov.data.energy = 0.0
    pov.data.keyframe_insert("energy", frame=T_B)

    # A: с востока, из проёма лестницы: яйцо посередине, Хранительница левее
    # (в профиль), за ними роспись «луна», левее — юго-западное окно
    egg = (S2.C[0], S2.C[1], Z + 42.5)
    look.camera_move(camA, [
        # из лестничного проёма: сначала глаза чуть выше полублока перил (верх
        # Z+41,5; ниже — камера упирается в его торец), потом поднимается
        (F0, (5.08, 22.15, Z + 41.6), (egg[0], egg[1], Z + 42.2), 24),
        (30, (5.0, 22.13, Z + 41.92), (egg[0], egg[1], Z + 42.3), 24),
        (T_B - 10, (4.75, 22.1, Z + 42.75), (egg[0] - 0.1, egg[1] - 0.3, Z + 42.4), 27),
    ], ease="EASE_IN_OUT", shake=0.02, seed=131)
    # B: ближе — лицо Хранительницы (северо-запад, яйцо у правого края)
    head = (0.5, 21.5, Z + 42.75)
    look.camera_move(camB, [
        (T_B, (-2.0, 23.0, Z + 42.65), head, 40),
        (F1, (-1.75, 22.85, Z + 42.65), head, 48),
    ], ease="EASE_IN_OUT", shake=0.01, seed=132)
    S2.cuts([(F0, camA), (T_B, camB)])
    return dict(frames=(F0, F1))
