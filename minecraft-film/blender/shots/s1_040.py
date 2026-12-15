"""s1_040 · Сарай: 1DEX1 спит на сене в обнимку с алмазным топором.
Где-то бьёт колокол (звук), он не слышит. Луч солнца сквозь щель в крыше
ползёт по сену и падает на глаз: открывается один глаз, второй, моргает.
Камера: от среднего плана к крупному лицу. 12 с (288 кадров).

Сарай: x 26..36, y -30..-22, пол z = 92, сено 4×2: x 32..35, y -29..-28,
верх сена z = 93. Открытая сторона — юг (y = -30).
"""

import bpy

from mcfilm import anim, character, items, look, sfx, world

F0, F1 = 1, 288


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    bed = Z + 1.0                                   # верх сена

    # --- 1DEX1 спит: лежит на спине вдоль x, голова на восток ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    items.hold(dex, items.build("diamond_axe"), "R", tilt=20)
    a = anim.Anim(dex)
    feet = (32.15, -28.0, bed + 0.12)
    a.place(1, feet, turn=-90)
    # лежит, а грудь приподнята на 32° (полулёжа, как на подушке из сена):
    # голова-куб (8 px) толще тела (4 px) и, повёрнутая во сне, углом ушла бы
    # в сено. Подобрано перебором (низ головы выше сена при повороте ±16°)
    a.tilt(1, x=-90)
    sleep = {"head": (4, 10, 0), "chest": (32, 0, 0),
             "arm_up.R": (-28, 0, 14), "arm_lo.R": (-78, 0, 0),       # топор на груди
             "arm_up.L": (-22, 0, 7), "arm_lo.L": (-14, 0, 0),        # рука вдоль тела, на сене
             "leg_up.R": (-8, 0, -5), "leg_lo.R": (12, 0, 0),
             "leg_up.L": (-2, 0, 7), "leg_lo.L": (3, 0, 0)}
    a.pose(1, sleep)
    a.lids(1, 1.0)
    a.face(1, mouth=0.25, brows=0)
    # глубокое дыхание во сне — сильнее, чем дыхание стоя
    for f in range(1, 150, 40):
        a.pose(f, sleep)
        a.pose(f + 20, sleep, extra={"chest": (-3, 0, 0), "drop": -0.6})
    a.face(30, mouth=0.35)
    a.face(70, mouth=0.15)
    # колокол (кадр ~60): морщится во сне, отворачивает голову
    a.face(62, brows="sad", mouth=0.05)
    a.pose(66, sleep, extra={"head": (0, -26, 0)})   # итого −16°
    a.face(80, brows=0, mouth=0.25)
    a.pose(100, sleep, extra={"head": (0, -20, 0)})
    a.pose(118, sleep, extra={"head": (0, -10, 0)})  # голова обратно — прямо под луч
    # луч на глазу (~кадр 125): щурится, открывает правый глаз
    a.face(126, brows="down", mouth=0.05)
    a.lids(126, 1.0)
    a.lids(138, 0.55, side="R")
    a.lids(150, 0.55, side="R")
    a.look(146, -1)
    a.look(160, 1)
    a.lids(170, 1.0, side="L")
    a.lids(178, 0.2, side="L")                      # теперь левый
    a.lids(176, 0.4, side="R")
    a.face(178, brows=0)
    a.look(178, 0)
    a.blink(196, closed=2)
    a.blink(206, closed=2)
    a.lids(214, 0.0)
    a.face(222, brows="up", mouth=0.1)              # «а который час?..»
    a.look(232, -1)
    a.look(250, 1)
    a.look(266, 0)
    a.pose(222, sleep, extra={"head": (10, -4, 0)})  # приподнимает голову
    # = лёжа в s1_050: грудь 24°, голова 12°
    a.pose(F1, sleep, extra={"head": (8, -10, 0), "chest": (-8, 0, 0)})
    a.finish()

    # --- звуки: где-то далеко бьёт колокол (он не слышит), куры во дворе ---
    for f, v in ((50, 0.55), (68, 0.5), (86, 0.42), (104, 0.32)):
        sfx.at(f, "block/bell/bell_use", vol=v, pitch=0.8, var=0.0)
    sfx.at(150, "mob/chicken/say", vol=0.12)
    sfx.at(236, "mob/chicken/say", vol=0.1, pitch=1.1)
    sfx.at(126, "step/grass", obj="1DEX1", vol=0.12)        # шевельнулся на сене
    sfx.at(222, "step/grass", obj="1DEX1", vol=0.18)

    # --- свет: утро в тени стены, луч сквозь щель в крыше ---
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 400
    look.world("golden", elev=9, azim=130, fog_density=0)
    look.sun("golden", elev=9, azim=130, power=4.0)
    look.compositor(grade="warm", bloom=0.7, vignette=0.4)
    # лицо: грудь приподнята на 20° — оно выше и ближе к ногам, чем лёжа плашмя
    head = (33.65, -28.0, bed + 0.64)
    # луч ползёт по сену к лицу: прожектор над щелью, цель едет по ключам
    aim = bpy.data.objects.new("Sunbeam_target", None)
    bpy.context.scene.collection.objects.link(aim)
    for f, p in ((F0, (32.4, -28.1, bed)), (124, head), (F1, head)):
        aim.location = p
        aim.keyframe_insert("location", frame=f)
    beam = look.spot("Sunbeam", (33.4, -30.3, Z + 6.6), head, power=1500, angle=7, blend=0.5,
                     shadow=False)          # «щель» в крыше: свет проходит сквозь доски
    con = beam.constraints.new("TRACK_TO")
    con.target = aim
    con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    look.dust("ShedDust", (26.5, -30.5, Z), (36, -22.5, Z + 5), density=0.012)
    look.point("Shed_fill", (31.0, -26.0, Z + 3.5), color=(1.0, 0.85, 0.7), power=160,
               radius=1.0)

    # --- камера: средний план сарая → лицо сверху ---
    # камера в открытом проёме сарая (южная сторона, между угловыми брёвнами)
    cam = look.camera(lens=30, loc=(34.6, -31.8, Z + 2.5), fstop=4.0, focus=4.0)
    cam.data.clip_end = 1500
    tgt = look.camera_move(cam, [
        (F0, (34.6, -31.8, Z + 2.5), (33.2, -28.0, bed + 0.4), 30),
        (110, (34.4, -30.6, Z + 2.2), (33.45, -28.0, bed + 0.5), 35),
        # сверху со стороны ног: лицо в кадре «головой вверх», видны оба глаза
        (F1, (32.5, -28.1, bed + 1.75), head, 38),
    ], ease="EASE_IN_OUT", shake=0.02, seed=4)
    cam.data.dof.focus_object = tgt
    return dict(frames=(F0, F1))
