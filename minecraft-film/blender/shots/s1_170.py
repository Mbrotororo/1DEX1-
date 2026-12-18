"""s1_170 · Пирог на стене (14 с = 336 кадров). Музыка «Mistake the Getaway».

1DEX1 пересекает тренировочный двор, запрыгивает сбоку на нижнюю ступень
лестницы к южной стене и взбегает наверх (15 блоков). На стене оборачивается
к кухне и поднимает пирог, как кубок: «за здоровье повара».

Далеко внизу, через весь двор, Шеф всё ещё торчит из окна раздачи и трясёт
окороком. 1DEX1 откусывает ещё раз, машет ему рукой, театрально кланяется и
уходит по стене (половину пирога он ещё отнесёт Белому — сцена 4). Камера
отъезжает: огромная стена, двор, горы в тумане.

Лестница: castle.wall_stairs(12, 26, -33) — ступень x = 12 + i, верх Z + 1 + i
(восточная половина блока; западная на 0,5 ниже), ширина y -33..-31. Верх
лестницы x = 26 (Z + 15) примыкает к дорожке стены: y -36..-33, верх Z + 15;
фонари на внутреннем ряду (x = 12, 20, 28, 36; y = -34); зубцы на y = -36.
Стойка с мечами — (10..12, -29), обходим восточнее (x >= 13,8).

Камеры: A — общий со двора (бег, прыжок на ступень, подъём), B — на стене
(вбегает, разворот, тост), C — Шеф в окне (снаружи, снизу),
D — спереди с «дрона»: укус, машет, поклон, уходит; отъезд вверх-назад.
"""

import math
import os

import bpy
from mathutils import Vector

from mcfilm import anim, character, items, look, particles, paths, sets, sfx, world
from mcfilm.character import PX

F0, F1 = 1, 336                      # монтаж: T_B, T_C, T_D считаем от действия

START = (14.6, -23.4)                # бежит со двора (после s1_160)
# толчок у северного края лестницы; x как у HOP_TO — в полёте левый локоть
# не цепляет подступенок следующей ступени (x = 13)
HOP_FROM = (12.55, -30.2)
# нижняя ступень x = 12 (восточная половина, Z+1), ближе к её задней кромке:
# при развороте на восток из приседа колено не задевает следующую ступень
HOP_TO = (12.58, -32.0)
STAIR_Y = -32.1
TOP = (26.55, STAIR_Y)               # верхняя ступень (Z+15)
STAND = (27.5, -33.75)               # на дорожке стены, фонарь (28,-34) — в метре справа
CHEF_STUCK = (34.5, 9.62)            # как в s1_160

HOLD_PIE = {"arm_up.R": (-50, 0, 10), "arm_lo.R": (-70, 0, 0)}
TOAST = {"arm_up.R": (-166, 0, 18), "arm_lo.R": (-6, 0, 0),
         "arm_up.L": (-14, 0, 26), "arm_lo.L": (-20, 0, 0),
         "chest": (-6, 0, 0), "head": (12, 0, 0)}
EAT = {"arm_up.R": (-44, 0, 22), "arm_lo.R": (-96, 0, 0), "head": (2, 0, 0),
       "arm_up.L": (0, 0, 4), "arm_lo.L": (-8, 0, 0)}
# машет левой рукой (у левой руки +z — наружу)
WAVE_A = {"arm_up.L": (-158, 0, 36), "arm_lo.L": (-26, 0, 0), "head": (10, 0, -6)}
WAVE_B = {"arm_up.L": (-158, 0, 8), "arm_lo.L": (-8, 0, 0), "head": (10, 0, 6)}
# поклон: левая рука к животу, правая с пирогом в сторону
BOW = {"chest": (40, 0, 0), "head": (14, 0, 0),
       "arm_up.L": (-46, 0, -34), "arm_lo.L": (-78, 0, 0),
       "arm_up.R": (-24, 0, -58), "arm_lo.R": (-24, 0, 0),
       "leg_up.R": (16, 0, 0), "leg_lo.R": (10, 0, 0), "drop": 0.6}


def _with_pie(name):
    """Поза name, но правая рука держит пирог: углы HOLD_PIE вместо её углов
    (extra= прибавил бы их к рукам позы — рука ушла бы за голову)."""
    return dict(anim.POSES[name], **HOLD_PIE)


def _near(cur, want):
    return cur + ((want - cur + 180.0) % 360.0 - 180.0)


def _arc(a, f0, n, p0, p1, height, *, turn=None):
    """Прыжок по параболе за n кадров (place по кадрам)."""
    for k in range(n + 1):
        t = k / n
        z = p0[2] + (p1[2] - p0[2]) * t + 4 * height * t * (1 - t)
        a.place(f0 + k, (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z),
                turn, interp="LINEAR")
    a._loc = tuple(p1)


def _vis(ob, spans):
    keys = {F0: True}
    for a_, b_ in spans:
        keys[a_] = False
        keys[b_] = True
    for f in sorted(keys):
        ob.hide_render = keys[f]
        ob.keyframe_insert("hide_render", frame=f)


def _stair_z(x, Z):
    """Высота ступней на лестнице: прямая по носикам ступеней (не глубже 0,1 м)."""
    return Z + (x - 12.0) + 0.45


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    camA = look.camera("CamA", lens=28, loc=(17.2, -21.5, Z + 1.8))
    camB = look.camera("CamB", lens=30, loc=(30.2, -29.8, Z + 16.2))
    camC = look.camera("CamC", lens=30, loc=(35.0, 4.6, Z + 1.35))
    camD = look.camera("CamD", lens=35, loc=(27.6, -30.6, Z + 16.5))

    sets.kitchen_props(Z)
    sets.rack_swords(Z, n=2)          # третий меч Белый выбросил (s1_140)

    # ================= 1DEX1 =================
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    props = os.path.join(paths.FILM, "props")
    pie1 = items.hold(dex, items.build(os.path.join(props, "pumpkin_pie_bitten.png"), px=0.032,
                                       grip=(8, 14), obj_name="Pie_bitten"), "R", tilt=0)
    pie2 = items.hold(dex, items.build(os.path.join(props, "pumpkin_pie_bitten2.png"),
                                       px=0.032, grip=(8, 14), obj_name="Pie_bitten2"),
                      "R", tilt=0)
    a = anim.Anim(dex)
    a.place(F0, (*START, Z), turn=anim.Anim.heading(13.8 - START[0], -29.2 - START[1]))
    f = a.walk(F0, [(*START, Z), (13.8, -29.2, Z), (*HOP_FROM, Z)], speed=6.4, ease=0.1,
               turn_rate=900, override=HOLD_PIE)
    # прыжок сбоку на нижнюю ступень (высота 1 блок)
    T_HOP = f
    south = _near(a._turn, 0.0)
    a.place(T_HOP, turn=south)
    a.pose(T_HOP, _with_pie("crouch"))
    _arc(a, T_HOP + 2, 9, (*HOP_FROM, Z), (*HOP_TO, Z + 1.0), 0.7, turn=south)
    a.pose(T_HOP + 6, _with_pie("tuck"))
    T_LAND = T_HOP + 11
    a.pose(T_LAND, _with_pie("crouch"))
    sfx.mark(a.rig, T_HOP + 2, "jump", amp=0.7)
    sfx.mark(a.rig, T_LAND, "land", amp=0.6)
    a.face(T_HOP, brows="angry", mouth=0.1)
    # вверх по лестнице: разворот на восток прямо на ступени
    east = _near(south, 90.0)
    a.place(T_LAND + 2, turn=east)
    pts = [(*HOP_TO, Z + 1.0), (13.4, STAIR_Y, _stair_z(13.4, Z)),
           (TOP[0], TOP[1], _stair_z(TOP[0], Z) - 0.05),
           (26.95, -33.3, Z + 15.0), (*STAND, Z + 15.0)]
    T_RUN = T_LAND + 3
    f = a.walk(T_RUN, pts, speed=5.2, ease=0.3, turn_rate=720, override=HOLD_PIE)
    T_TOP = f
    # ноги по ступеням: каждая полуступень (0,5 м вверх и вперёд), стопы НА
    # ступенях, колени высоко; последняя опора — уже на дорожке стены
    treads = [(12.25 + 0.5 * k, STAIR_Y, Z + 0.5 + 0.5 * k) for k in range(1, 30)] + \
        [(27.35, -33.45, Z + 15.0)]
    a.climb(T_RUN, T_TOP, treads, first="R")
    T_B = T_TOP - 26                                  # монтаж: верх лестницы
    a.face(T_RUN + 10, brows="angry", mouth=0.2)
    a.face(T_TOP - 4, brows=0, mouth=0.1)
    # разворот к кухне (на север) и тост пирогом
    north = _near(a._turn, 180.0)
    a.place(T_TOP + 2, turn=a._turn)
    a.place(T_TOP + 9, turn=north)
    a.pose(T_TOP + 2, "idle", extra=HOLD_PIE)
    a.pose(T_TOP + 9, "idle", extra=dict(HOLD_PIE, head=(10, 0, 0)))
    a.face(T_TOP + 10, brows="one_up", mouth=0.15)
    T_TOAST = T_TOP + 16
    T_C = T_TOAST + 22                                # монтаж: Шеф в окне
    T_D = T_C + 46                                    # монтаж: 1DEX1 спереди
    a.pose(T_TOAST, TOAST, easing="EASE_OUT")
    sfx.at(T_TOAST + 2, "random/levelup", vol=0.3, flat=True)      # «за здоровье повара!»
    a.pose(T_TOAST + 6, TOAST, extra={"arm_up.R": (-6, 0, 0), "chest": (-3, 0, 0)})
    a.pose(T_TOAST + 12, TOAST)
    a.face(T_TOAST, brows="up", mouth=0.45)
    a.face(T_TOAST + 14, brows="one_up", mouth=0.3)
    a.pose(T_C - 2, TOAST, extra={"arm_up.R": (4, 0, 0)})
    # (C: Шеф) — 1DEX1 опускает пирог
    a.pose(T_C + 14, "idle", extra=HOLD_PIE)
    a.pose(T_D - 6, "idle", extra=dict(HOLD_PIE, head=(14, 0, 0)))
    # ещё укус
    T_BITE = T_D + 10
    a.pose(T_BITE - 4, EAT, easing="EASE_OUT")
    a.face(T_BITE - 5, brows="one_up", mouth=0.6)
    a.face(T_BITE, mouth=0.0)
    for k, fr in enumerate((T_BITE, T_BITE + 6, T_BITE + 12, T_BITE + 18)):
        sfx.at(fr, "random/eat", obj=a.rig, vol=0.65 - 0.1 * k)
    a.pose(T_BITE + 3, EAT, extra={"arm_up.R": (6, 0, 0), "arm_lo.R": (10, 0, 0)})
    a.face(T_BITE + 6, brows="up")
    a.lids(T_BITE + 6, 0.55)                          # вкусно
    a.pose(T_BITE + 12, "idle", extra=HOLD_PIE)
    # машет Шефу: «пока-пока» левой рукой, пирог в правой
    for i, fr in enumerate(range(T_BITE + 6, T_BITE + 40, 5)):
        a.face(fr, mouth=0.22 if i % 2 == 0 else 0.03)   # жуёт
    T_WAVE = T_BITE + 14
    a.pose(T_WAVE, "idle", extra=dict(HOLD_PIE, **WAVE_A), easing="EASE_OUT")
    for i in range(1, 5):
        a.pose(T_WAVE + 6 * i, "idle", extra=dict(HOLD_PIE, **(WAVE_B if i % 2 else WAVE_A)))
    a.face(T_WAVE + 2, brows="one_up", mouth=0.3)
    a.lids(T_WAVE + 2, 0.0)
    # театральный поклон
    T_BOW = T_WAVE + 30
    a.pose(T_BOW, BOW, easing="EASE_IN_OUT")
    sfx.at(T_BOW - 6, "random/burp", obj=a.rig, vol=0.45)
    sfx.at(T_BOW + 2, "synth/whoosh", obj=a.rig, vol=0.12, pitch=0.8)
    a.pose(T_BOW + 12, BOW, extra={"chest": (4, 0, 0)})
    a.pose(T_BOW + 20, "idle", extra=HOLD_PIE, easing="EASE_IN_OUT")
    a.face(T_BOW + 2, brows="up", mouth=0.2)
    a.lids(T_BOW + 4, 0.6)
    a.lids(T_BOW + 16, 0.0)
    a.face(T_BOW + 20, brows="one_up", mouth=0.15)
    # уходит по стене на восток, довольный (на обед — половина пирога)
    T_WALK = T_BOW + 24
    a.place(T_WALK - 2, turn=a._turn)
    # мимо фонаря (28,-34) с юга, но не впритык к зубцам (их грань — y -35):
    # сразу на юго-восток, без разворота через юг — рука с пирогом не задевает зубец
    a.walk(T_WALK, [(*STAND, Z + 15.0), (STAND[0] + 0.7, -34.3, Z + 15.0),
                    (STAND[0] + 6.0, -34.3, Z + 15.0)],
           speed=1.6, ease=0.3, turn_rate=360, override=HOLD_PIE)
    a.life(1, F1, seed=170, amount=0.3, blinks=True)
    a.finish()
    _vis(pie1, [(F0, T_BITE)])
    _vis(pie2, [(T_BITE, F1 + 1)])
    sc.frame_set(T_BITE)
    # надкушенный край — у верха картинки (хват — у нижнего)
    p_bite = pie2.matrix_world @ Vector((0.0, 9.0 * 0.032, 0.0))
    sc.frame_set(F0)

    # ================= Шеф: всё ещё в окне =================
    chef = character.build("Chef", "skins/04_shef.png")
    items.hold(chef, items.build("cooked_porkchop", obj_name="Ham"), "R", tilt=60)
    c = anim.Anim(chef)
    gb = chef.rig.pose.bones["glasses"]
    gb.location = (0, -1.125 * PX, -0.15 * PX)
    gb.keyframe_insert("location", frame=F0)
    c.place(F0, (CHEF_STUCK[0], CHEF_STUCK[1], Z + 1.16), turn=0)
    c.tilt(F0, x=84)
    k = 0
    fr = F0
    while fr <= F1:
        up = k % 2 == 0
        c.pose(fr, {"head": (-62, 0, 10 if up else -10),
                    "arm_up.R": (-205 if up else -145, 0, 22), "arm_lo.R": (-40, 0, 0),
                    "arm_up.L": (-150 if up else -185, 0, -22), "arm_lo.L": (-30, 0, 0),
                    "leg_up.R": (30 if up else -28, 0, 0), "leg_lo.R": (40, 0, 0),
                    "leg_up.L": (-28 if up else 30, 0, 0), "leg_lo.L": (40, 0, 0)})
        c.tilt(fr, x=84 + (3 if up else -2))
        fr += 4
        k += 1
    for i, fr in enumerate(range(F0, F1, 6)):
        c.face(fr, mouth=1.0 if i % 2 == 0 else 0.35, brows="angry")
    c.life(1, F1, seed=171, amount=0.3, blinks=False)
    c.finish()

    # ================= частицы =================
    particles.burst("Crumbs", tuple(p_bite), T_BITE, kind="chip", count=7,
                    speed=(0.4, 1.1), life=(8, 14), size=(0.035, 0.02), gravity=-7.0,
                    camera=camD, seed=172, radius=0.05)
    sc.frame_set(T_LAND)
    particles.burst("StepDust", (HOP_TO[0], HOP_TO[1], Z + 1.05), T_LAND, kind="poof",
                    count=5, speed=(0.3, 0.8), life=(10, 16), size=(0.14, 0.22),
                    gravity=0.3, camera=camA, seed=173, radius=0.2)
    sc.frame_set(F0)

    # ================= свет =================
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    look.point("Hearth", (26.2, 10.5, Z + 0.9), color=(1.0, 0.55, 0.25), power=240,
               radius=0.5)
    # отражённый от освещённого двора свет на теневую сторону стены и лестницу
    look.area("Bounce", (19.0, -22.0, Z + 1.0), (19.0, -32.5, Z + 7.0), size=14.0,
              power=2600, color=(1.0, 0.9, 0.75), shadow=False)

    # ================= камеры =================
    for cam in (camA, camB, camC, camD):
        cam.data.clip_end = 2200
    # A: низко во дворе, ведёт его: бег, прыжок на ступень; потом кран вверх —
    # он взбегает по лестнице (стена в тени — её подсвечивает отражённый свет)
    look.camera_move(camA, [
        (F0, (17.2, -21.5, Z + 1.8), (14.4, -24.5, Z + 1.2), 28),
        (T_HOP, (16.6, -26.0, Z + 2.1), (13.0, -30.6, Z + 1.3), 28),
        (T_LAND + 4, (16.9, -26.8, Z + 2.7), (13.4, -32.0, Z + 2.2), 28),
        (T_B, (19.6, -27.6, Z + 9.0), (24.0, -32.1, Z + 13.0), 30),
    ], ease="EASE_IN_OUT", shake=0.03, seed=71)
    # B: «дрон» над двором у верха лестницы — взбегает, выскакивает на стену,
    # разворот, тост; камера чуть смещается к лицу
    look.camera_move(camB, [
        (T_B, (30.2, -29.8, Z + 16.2), (24.8, -32.3, Z + 13.8), 30),
        (T_TOP, (29.9, -30.3, Z + 16.4), (27.3, -33.5, Z + 15.8), 32),
        (T_C, (29.4, -30.9, Z + 16.5), (27.5, -33.75, Z + 16.1), 35),
    ], ease="EASE_IN_OUT", shake=0.025, seed=72)
    # C: Шеф в окне — снаружи, снизу: орёт и трясёт окороком в сторону стены
    # (длинный объектив со стены не годится: окно закрывают крыша дома и дуб)
    look.camera_move(camC, [
        (T_C, (35.0, 4.6, Z + 1.35), (34.5, 7.6, Z + 1.5), 30),
        (T_D, (34.9, 5.0, Z + 1.38), (34.5, 7.6, Z + 1.55), 34),
    ], ease="EASE_IN_OUT", shake=0.02, seed=73)
    # D: спереди, с воздуха — укус, машет, поклон; уходит по стене на восток,
    # камера медленно отъезжает вверх-назад: огромная стена, двор, горы в тумане
    look.camera_move(camD, [
        (T_D, (27.6, -30.6, Z + 16.5), (27.5, -33.7, Z + 16.15), 35),
        (T_BOW + 10, (27.5, -29.6, Z + 16.7), (27.6, -33.7, Z + 15.9), 32),
        (F1, (27.0, -23.0, Z + 19.6), (30.2, -34.4, Z + 15.2), 28),
    ], ease="EASE_IN_OUT", shake=0.02, seed=74)
    for fr, cam in ((F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s1_170: hop={T_HOP} land={T_LAND} run={T_RUN} B={T_B} top={T_TOP} "
          f"toast={T_TOAST} C={T_C} D={T_D} bite={T_BITE} wave={T_WAVE} bow={T_BOW} "
          f"walk={T_WALK}")
    return dict(frames=(F0, F1))
