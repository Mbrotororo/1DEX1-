"""s1_020 · Стена: смена караула. Сонный часовой на южной стене смотрит в
долину, зевает и потягивается, чешет шлем. По лестнице поднимается сменщик,
они кивают друг другу, часовой уходит, сменщик встаёт на его место.
Знамёна на башне колышутся. 6 с (144 кадра).

Стена: ходовая часть z = 107 (CASTLE_Z + 15), зубцы в ряду y = -36,
фонари в ряду y = -34 через 8 блоков (x = 12, 20, 28 …), лестница со двора
вдоль y = -33..-31 от x = 12 (низ) до x = 26 (верх).
"""

import os

import bpy

from mcfilm import anim, character, fidget, items, look, paths, world

F0, F1 = 1, 144
ARMOR = {"helmet": "iron", "chest": "iron", "legs": "iron", "boots": "iron"}


def knight(name, skin):
    from mcfilm import sets
    ch = character.build(name, sets.skin_path(skin))
    items.hold(ch, items.build("iron_sword", obj_name=f"{name}_sword"), "R")
    return ch


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    top = Z + 15                                    # пол на стене

    # --- часовой: смотрит в долину, зевает, чешет шлем, уходит ---
    a = anim.Anim(knight("Guard_A", "knight_10"))
    # ходовая часть стены — 2 м (y -35..-33), зубцы (блок + плита, 1,5 м) через
    # блок: стоит посреди прохода, в 1 м от зубцов — потягиваясь (руки вверх
    # через «вперёд»), левой рукой в броне не задевает плиту зубца.
    # Облокотиться не на что — верх зубца выше плеча: дремлет стоя, сгорбившись
    a.place(1, (23.0, -34.0, top), turn=-55)          # смотрит в долину, 3/4 к камере
    doze = {"chest": (10, 0, 0), "head": (14, 0, 0),
            "arm_up.R": (-6, 0, 2), "arm_lo.R": (-14, 0, 0),
            "arm_up.L": (-4, 0, -2), "arm_lo.L": (-10, 0, 0)}
    a.pose(1, "idle", extra=doze)
    a.face(1, brows="sad", lids=0.35)
    a.pose(14, "idle", extra=dict(doze, head=(20, 0, 0)))     # клюёт носом
    a.pose(26, "yawn", easing="EASE_OUT")
    a.face(22, mouth=0.05)
    a.face(30, mouth=1.0, lids=0.9)
    a.pose(44, "yawn")
    a.face(46, mouth=1.0, lids=0.9)
    a.face(54, mouth=0.05, lids=0.4)
    # чешет шлем левой; правая опущена, меч остриём к земле у бедра (как
    # fidget «rest_down»): камера смотрит на него слева, и меч, выставленный
    # вперёд, висел бы перед животом без видимой руки — «не в руке»
    rest = {"arm_up.R": (-12, 0, -18), "arm_lo.R": (-6, 0, 0)}
    sword = bpy.data.objects["Guard_A_sword"]
    items.regrip(sword, 50, 0.0)
    items.regrip(sword, 58, 104.0)
    items.regrip(sword, 88, 104.0)
    items.regrip(sword, 95, 0.0)
    a.pose(54, "idle", extra=rest)
    # чешет шлем левой: в правой меч (клинок не должен проходить сквозь голову)
    a.pose(62, "scratch_head_L", extra=rest)
    a.pose(78, "scratch_head_L", extra={"head": (6, 0, -4), "arm_lo.L": (8, 0, 0), **rest})
    a.pose(70, "scratch_head_L", extra={"arm_lo.L": (-10, 0, 0), **rest}, reset=True)
    a.pose(86, "idle", extra=rest)
    a.place(80, turn=-55)
    a.place(90, turn=70)                            # слышит шаги, поворачивается к сменщику
    a.pose(92, "idle")
    a.pose(96, {"head": (14, 0, 0)}, reset=False)   # кивок
    a.pose(102, {"head": (-2, 0, 0)}, reset=False)
    a.face(96, brows=0, lids=0.15)
    # уходит по стене к угловой башне, мимо сменщика (тот стоит у внутреннего края)
    # мимо сменщика: тот стоит у внутреннего края лицом в долину (поперёк
    # прохода — 0,35 м), часовой идёт посередине, в 0,6 м от зубцов
    f = a.walk(106, [(23.0, -34.0, top), (24.4, -34.35, top), (36.0, -34.4, top)],
               speed=1.4)
    a.pose(f + 2, "idle")
    a.life(1, F1, seed=21, amount=0.8)

    # --- сменщик: поднимается по лестнице, подходит, кивает, встаёт на пост ---
    b = anim.Anim(knight("Guard_B", "knight_08"))
    # стоит на ступени x = 24 (восточная половина, верх Z + 13)
    b.place(1, (24.8, -31.9, Z + 13.0), turn=90)
    f = b.walk(1, [(24.8, -31.9, Z + 13.0), (26.6, -31.9, top), (26.6, -33.5, top),
                   (25.3, -33.42, top)], speed=1.4, hold_item=True)
    # ноги по ступеням (полуступени 0,5 м), а не сквозь них: до верхней ступени
    fx = b.fcurve("location", 0)
    f_top = next(fr for fr in range(1, f) if fx.evaluate(fr) >= 26.55)
    treads = [(12.25 + 0.5 * k, -31.9, Z + 0.5 + 0.5 * k) for k in range(25, 30)]
    # шагом, не бегом: опоры перекрываются (обе стопы на ступенях), без «полёта»
    b.climb(1, f_top, treads, first="R", ahead=0.40, behind=0.10, lean=10.0)
    b.pose(f + 2, "hold")
    b.place(f + 2, turn=-100)
    b.pose(max(f + 6, 94), {"head": (14, 0, 0)}, reset=False)
    b.pose(max(f + 12, 100), {"head": (-2, 0, 0)}, reset=False)
    # пропускает часового: лицом в долину, у внутреннего края (вдвоём в
    # броне по 1,06 м в плечах на 2-метровом проходе лицом друг к другу не
    # разойтись); провожает его взглядом. На пост встанет уже за кадром
    b.place(104, turn=-100)
    b.place(112, turn=0.0)
    b.pose(112, "hold", extra={"head": (0, 30, 0)})
    b.pose(130, "hold", extra={"head": (0, 10, 0)})
    b.pose(F1, "hold", extra={"head": (0, -20, 0)})
    b.life(1, F1, seed=22, amount=0.8)
    # стража не стоит с мечом как статуя: осматривает, крутит
    fidget.crowd([a, b], F0, F1, seed=20, amount=0.9, gap=(40, 110))
    for x in (a, b):
        x.finish()

    # --- свет и камера ---
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", elev=9, azim=130, fog_density=0)
    look.sun("golden", elev=9, azim=130, power=4.0)
    look.compositor(grade="warm", bloom=0.55, vignette=0.3)
    cam = look.camera(lens=30, loc=(16.6, -33.9, top + 1.75), fstop=4.0, focus=6.6)
    cam.data.clip_end = 2200
    tgt = look.camera_move(cam, [
        (F0, (16.6, -33.9, top + 1.75), (25.0, -34.9, top + 1.2), 30),
        (F1, (17.4, -34.0, top + 1.70), (25.0, -34.8, top + 1.25), 32),
    ], ease="EASE_IN_OUT", shake=0.04, seed=2)
    cam.data.dof.focus_object = tgt
    return dict(frames=(F0, F1))
