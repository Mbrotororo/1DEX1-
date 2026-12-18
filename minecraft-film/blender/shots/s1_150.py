"""s1_150 · Кухня: пирог (12,5 с = 300 кадров). Музыка «Mistake the Getaway».

Шеф ставит горячий пирог остывать на окно раздачи, нюхает пар и уходит к
столу отбивать окорок. 1DEX1 прячется у стены рядом с окном, на цыпочках
подходит, тянется в окно, хватает пирог и сразу откусывает.

Шеф оборачивается и видит пустой подоконник. Медленно поднимает взгляд: за
окном 1DEX1 с пирогом и полным ртом. Оба замирают. Очки Шефа сползают на нос,
брови съезжаются, он трясёт окороком. 1DEX1 виновато улыбается… и срывается.

Кухня: castle.kitchen_interior, окно раздачи x 33..36 на южной стене (y 8..9),
проём Z+1..Z+3, подоконник — верх Z+1. Стол посередине x 29..32, y 14..15.

Камеры: A — общий снаружи (Шеф ставит пирог и уходит, 1DEX1 крадётся),
B — изнутри низко у подоконника (рука, пирог, укус), C — из-за плеча Шефа
(пустой подоконник, 1DEX1 в окне), D — крупный Шеф (очки), E — крупный 1DEX1.
"""

import math
import os

import bpy
from mathutils import Matrix, Vector

from mcfilm import anim, character, items, look, paths, particles, sets, sfx, world
from mcfilm.character import PX

F0, F1 = 1, 300
T_B, T_C, T_D, T_E = 104, 150, 204, 246            # монтаж

CHEF0 = (34.5, 9.42)            # у окна изнутри, лицом на юг
TABLE = (30.6, 13.3)            # у стола, лицом на север
DEX_HIDE = (32.45, 7.33)        # прижался к стене слева от окна
DEX_WIN = (34.45, 7.33)         # перед окном
PIE_AT = (34.5, 8.5)            # пирог на подоконнике (центр)
PIE_PX = 0.032                  # пирог на подоконнике размером с ладонь, не с колесо
# пирог держат за край (нижний ряд картинки), а не за середину: так он не входит
# в свою руку и грудь, когда 1DEX1 ест и бежит (проверено перебором поз)
PIE_GRIP = (8, 14)
PIE_CENTER_UP = 4.5            # px: центр пирога выше точки хвата (по картинке)

# Шеф ставит пирог левой рукой (в правой — окорок)
PUT = {"arm_up.L": (-78, 0, 10), "arm_lo.L": (-30, 0, 0), "chest": (20, 0, 0),
       "head": (16, 0, 0), "arm_up.R": (-10, 0, -6), "arm_lo.R": (-30, 0, 0)}
# рука с пирогом выше подоконника (верх Z+1): кулак — 4 px высотой, иначе
# его низ уходит в доски, пока Шеф несёт и ставит пирог (dbg p150c/p150d)
CARRY = {"arm_up.L": (-50, 0, 8), "arm_lo.L": (-56, 0, 0),
         "arm_up.R": (-10, 0, -6), "arm_lo.R": (-30, 0, 0)}
SNIFF = {"head": (-16, 0, 0), "chest": (-6, 0, 0),
         "arm_up.R": (-10, 0, -6), "arm_lo.R": (-30, 0, 0)}
# отбивает окорок о стол
BEAT_UP = {"arm_up.R": (-150, 0, 16), "arm_lo.R": (-40, 0, 0), "chest": (-4, 0, 0),
           "arm_up.L": (-40, 0, 10), "arm_lo.L": (-30, 0, 0), "head": (14, 0, 0)}
BEAT_DN = {"arm_up.R": (-62, 0, -6), "arm_lo.R": (-24, 0, 0), "chest": (18, 0, 0),
           "arm_up.L": (-44, 0, 10), "arm_lo.L": (-28, 0, 0), "head": (22, 0, 0)}
# 1DEX1: прижался к стене, присел
HIDE = {"chest": (10, 0, 0), "head": (-4, 34, 0), "drop": 2.2,
        "leg_up.R": (-34, 0, 0), "leg_lo.R": (52, 0, 0),
        "leg_up.L": (-26, 0, 0), "leg_lo.L": (44, 0, 0),
        "arm_up.R": (-6, 0, -4), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-14, 0, 10), "arm_lo.L": (-24, 0, 0)}
REACH_IN = {"arm_up.R": (-78, 0, 4), "arm_lo.R": (-4, 0, 0), "chest": (18, 0, 0),
            "head": (-4, 0, 0)}
EAT = {"arm_up.R": (-44, 0, 22), "arm_lo.R": (-96, 0, 0), "head": (-4, 0, 0),
       "arm_up.L": (0, 0, 4), "arm_lo.L": (-8, 0, 0)}


def _near(cur, want):
    """Угол want, ближайший к cur (поворот коротким путём)."""
    return cur + ((want - cur + 180.0) % 360.0 - 180.0)


def _vis(ob, spans):
    """Видим (в рендере) только в кадрах из spans = [(a, b), ...], b не включая."""
    keys = {F0: True}
    for a, b in spans:
        keys[a] = False
        keys[b] = True
    for f in sorted(keys):
        ob.hide_render = keys[f]
        ob.keyframe_insert("hide_render", frame=f)


class _Keyer:
    def __init__(self, ob):
        self.ob, self.prev = ob, None
        ob.rotation_mode = "QUATERNION"

    def __call__(self, frame, m):
        loc, rot, _ = m.decompose()
        if self.prev is not None and rot.dot(self.prev) < 0:
            rot.negate()
        self.prev = rot
        self.ob.location = loc
        self.ob.rotation_quaternion = rot
        self.ob.keyframe_insert("location", frame=frame)
        self.ob.keyframe_insert("rotation_quaternion", frame=frame)


def _blend(keyer, sc, f0, n, m_from, src, to_world=True):
    """Предмет за n кадров переходит из m_from в матрицу src (держащий объект)
    или наоборот (to_world=False: из src в m_from)."""
    for k in range(n + 1):
        sc.frame_set(f0 + k)
        mh = src.matrix_world.copy()
        u = k / n
        a, b = (m_from, mh) if to_world else (mh, m_from)
        q = a.to_quaternion().slerp(b.to_quaternion(), u)
        p = a.translation.lerp(b.translation, u)
        keyer(f0 + k, Matrix.Translation(p) @ q.to_matrix().to_4x4())


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    camA = look.camera("CamA", lens=26, loc=(35.9, 3.0, Z + 1.7))
    camB = look.camera("CamB", lens=30, loc=(35.5, 10.3, Z + 1.3), fstop=3.2, focus=1.9)
    camC = look.camera("CamC", lens=32, loc=(30.0, 15.7, Z + 2.3))
    camD = look.camera("CamD", lens=85, loc=(34.25, 8.3, Z + 1.62))
    camE = look.camera("CamE", lens=42, loc=(34.3, 10.7, Z + 1.55))

    props = sets.kitchen_props(Z)
    # морковь у края стола лежит прямо под руками Шефа, когда он отбивает окорок:
    # в этом шоте она чуть западнее, у хлеба (предплечье в неё не бьёт)
    for ob in props["food"]:
        if ob.name == "K_carrot":
            ob.location.x -= 1.0
            ob.location.y += 0.06

    # ================= Шеф =================
    chef = character.build("Chef", "skins/04_shef.png")
    ham = items.hold(chef, items.build("cooked_porkchop", obj_name="Ham"), "R", tilt=60)
    pie_c = items.hold(chef, items.build("pumpkin_pie", px=PIE_PX, grip=PIE_GRIP, obj_name="Pie_chef"),
                       "L", tilt=0)
    c = anim.Anim(chef)
    c.place(F0, (*CHEF0, Z), turn=0)
    c.pose(F0, CARRY)
    c.face(F0, brows=0, mouth=0.1)
    T_PUT = 14
    c.pose(T_PUT, PUT, easing="EASE_IN_OUT")
    sfx.at(T_PUT, "random/wood_click", obj=c.rig, vol=0.4, pitch=0.8)   # пирог на доски
    sfx.at(T_PUT + 15, "synth/whoosh", obj=c.rig, vol=0.12, pitch=0.6)  # вдыхает аромат
    # отпустил: кисть вверх и к себе, потом рука вниз — мимо подоконника, не сквозь
    c.pose(T_PUT + 6, dict(PUT, **{"arm_up.L": (-76, 0, 10), "arm_lo.L": (-50, 0, 0),
                                   "chest": (14, 0, 0)}))
    c.pose(T_PUT + 10, {"arm_up.L": (-30, 0, 10), "arm_lo.L": (-90, 0, 0), "chest": (2, 0, 0)},
           reset=False)
    # нюхает пар: голова вверх, глаза закрыты, довольный
    c.pose(T_PUT + 14, SNIFF, easing="EASE_OUT")
    c.lids(T_PUT + 10, 0.0)
    c.lids(T_PUT + 15, 1.0)
    c.face(T_PUT + 15, brows="up", mouth=0.25)
    c.pose(T_PUT + 28, SNIFF, extra={"head": (-4, 0, 6)})
    c.lids(T_PUT + 30, 1.0)
    c.lids(T_PUT + 33, 0.0)
    c.face(T_PUT + 33, brows=0, mouth=0.1)
    # уходит к столу, спиной к окну
    t_walk = T_PUT + 34
    c.pose(t_walk, "idle", extra={"arm_up.R": (-10, 0, -6), "arm_lo.R": (-30, 0, 0)})
    f = c.walk(t_walk, [(*CHEF0, Z), (32.6, 11.4, Z), (*TABLE, Z)], speed=2.1,
               override={"arm_up.R": (-14, 0, -6), "arm_lo.R": (-34, 0, 0)})
    t_tab = _near(c._turn, 180)
    c.place(f + 4, turn=t_tab)
    # отбивает окорок: три удара
    beats = [f + 6, f + 14, f + 22]
    for i, fb in enumerate(beats):
        c.pose(fb - 6, BEAT_UP, easing="EASE_OUT")
        c.pose(fb, BEAT_DN, easing="EASE_IN")
        sfx.at(fb, "synth/thud", obj=c.rig, vol=0.55, pitch=0.9 + 0.08 * i)   # окорок о стол
        sfx.at(fb, "dig/wood", obj=c.rig, vol=0.35, pitch=0.8)
    c.pose(beats[-1] + 6, "idle", extra={"arm_up.R": (-20, 0, -6), "arm_lo.R": (-40, 0, 0),
                                          "head": (14, 0, 0)})
    c.face(beats[0], brows="angry", mouth=0.3)
    c.face(beats[-1] + 4, brows=0, mouth=0.1)
    # оборачивается к окну, смотрит на пустой подоконник
    to_win = anim.Anim.heading(PIE_AT[0] - TABLE[0], PIE_AT[1] - TABLE[1])
    T_TURN = T_C + 4
    c.place(T_TURN, turn=t_tab)
    c.place(T_TURN + 8, turn=_near(t_tab, to_win))
    LOOK_SILL = {"head": (14, 0, 0), "arm_up.R": (-20, 0, -6), "arm_lo.R": (-40, 0, 0)}
    c.pose(T_TURN + 8, LOOK_SILL)
    c.pose(T_TURN + 24, LOOK_SILL, extra={"head": (18, 0, 0)})
    c.blink(T_TURN + 20)
    # медленно поднимает взгляд — на 1DEX1
    c.pose(T_TURN + 44, LOOK_SILL, extra={"head": (-3, 0, 0)}, easing="EASE_IN_OUT")
    c.pose(T_D, LOOK_SILL, extra={"head": (-3, 0, 0)})
    # крупный: очки сползают, брови съезжаются, трясёт окороком
    T_SLIDE = T_D + 8
    c.face(T_SLIDE + 6, brows="angry", mouth=0.0)
    shake_up = {"arm_up.R": (-160, 0, 18), "arm_lo.R": (-30, 0, 0), "head": (-3, 0, 0),
                "arm_up.L": (-20, 0, 10), "arm_lo.L": (-40, 0, 0)}
    shake_dn = dict(shake_up, **{"arm_up.R": (-138, 0, 12), "arm_lo.R": (-65, 0, 0)})
    c.pose(T_SLIDE + 14, shake_dn, easing="EASE_OUT")
    fs = T_SLIDE + 18
    k = 0
    while fs < F1:
        c.pose(fs, shake_up if k % 2 == 0 else shake_dn, interp="BEZIER")
        fs += 5
        k += 1
    c.face(T_SLIDE + 20, brows="angry", mouth=0.8)
    sfx.at(T_SLIDE + 14, "random/door_close", obj=c.rig, vol=0.25, pitch=1.6)  # кулак о раму
    c.face(T_SLIDE + 30, mouth=0.3)
    c.face(T_SLIDE + 36, mouth=0.95)
    c.life(1, F1, seed=150, amount=0.45, blinks=False)
    c.finish()
    gb = chef.rig.pose.bones["glasses"]
    for fr, dy in ((F0, 0.0), (T_SLIDE, 0.0), (T_SLIDE + 3, -0.35), (T_SLIDE + 7, -1.125)):
        gb.location = (0, dy * PX, (-0.15 if dy else 0.0) * PX)
        gb.keyframe_insert("location", frame=fr)

    # ================= 1DEX1 =================
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    pie_h = items.hold(dex, items.build("pumpkin_pie", px=PIE_PX, grip=PIE_GRIP, obj_name="Pie_dex"), "R",
                       tilt=0)
    bitten = os.path.join(paths.FILM, "props", "pumpkin_pie_bitten.png")
    pie_hb = items.hold(dex, items.build(bitten, px=PIE_PX, grip=PIE_GRIP,
                                         obj_name="Pie_dex_bitten"), "R", tilt=0)
    a = anim.Anim(dex)
    east = anim.Anim.heading(1, 0)
    a.place(F0, (*DEX_HIDE, Z), turn=east)
    a.pose(F0, HIDE)
    a.face(F0, brows="up", mouth=0.0)
    a.look(F0, 1)                                     # косится на окно
    a.pose(30, HIDE, extra={"head": (-4, 10, 0)})                   # голова (-8, 44)
    a.pose(48, HIDE, extra={"head": (2, -4, 0)})                    # голова (-2, 30)
    a.look(52, 0)
    a.pose(T_PUT + 36, HIDE, extra={"head": (-6, 14, 0), "chest": (-6, 10, 0)})  # выглядывает
    a.face(T_PUT + 40, brows="one_up", mouth=0.12)
    # крадётся к окну
    t_sn = T_PUT + 50
    f = a.walk(t_sn, [(*DEX_HIDE, Z), (*DEX_WIN, Z)], speed=1.25, extra=anim.SNEAK)
    north = 180
    a.place(f + 5, turn=north)
    a.pose(f + 5, "idle", extra={"head": (-6, 0, 0)})
    T_REACH = max(f + 9, T_B + 2)
    T_GRAB = T_REACH + 8
    a.pose(T_REACH, REACH_IN, easing="EASE_OUT")
    a.face(T_REACH, brows="up", mouth=0.1)
    a.pose(T_GRAB, REACH_IN, extra={"arm_up.R": (6, 0, 0), "chest": (4, 0, 0)})
    sfx.at(T_GRAB, "random/pop", obj=a.rig, vol=0.3, pitch=0.9)
    a.pose(T_GRAB + 7, "idle", extra={"arm_up.R": (-50, 0, 10), "arm_lo.R": (-60, 0, 0)},
           easing="EASE_IN_OUT")
    T_BITE = T_GRAB + 16
    a.pose(T_BITE - 3, EAT, easing="EASE_OUT")
    a.face(T_BITE - 4, brows=0, mouth=0.6)
    a.face(T_BITE, mouth=0.0)
    for k, fr in enumerate((T_BITE, T_BITE + 5, T_BITE + 10)):          # хрум-хрум
        sfx.at(fr, "random/eat", obj=a.rig, vol=0.7 - 0.15 * k)
    a.pose(T_BITE + 3, EAT, extra={"arm_up.R": (6, 0, 0), "arm_lo.R": (10, 0, 0)})
    # жуёт
    for i, fr in enumerate(range(T_BITE + 4, T_C + 12, 5)):
        a.face(fr, mouth=0.22 if i % 2 == 0 else 0.03)
    a.face(T_BITE + 6, brows="up")
    a.lids(T_BITE + 6, 0.55)                         # вкусно
    a.lids(T_C, 0.55)
    # Шеф обернулся: замер с полным ртом
    T_FREEZE = T_C + 14
    a.lids(T_FREEZE, 0.0)
    a.face(T_FREEZE, brows="up", mouth=0.12)
    a.pose(T_FREEZE, EAT, extra={"arm_up.R": (8, 0, 0), "arm_lo.R": (16, 0, 0),
                                  "head": (-2, 0, 0)})
    a.pose(T_D, EAT, extra={"arm_up.R": (8, 0, 0), "arm_lo.R": (16, 0, 0),
                             "head": (-2, 0, 0)})
    # виноватая улыбка, медленно опускает пирог
    a.pose(T_E + 6, "idle", extra={"arm_up.R": (-34, 0, 14), "arm_lo.R": (-46, 0, 0),
                                    "head": (2, 0, 8)}, easing="EASE_IN_OUT")
    a.face(T_E + 4, brows="sad", mouth=0.1)
    a.look(T_E + 10, -1)
    a.look(T_E + 16, 0)
    a.pose(T_E + 18, "idle", extra={"arm_up.R": (-34, 0, 14), "arm_lo.R": (-46, 0, 0),
                                     "head": (2, 0, 12)})
    # срывается: разворот на запад и бег
    T_RUN = T_E + 22
    a.face(T_RUN - 2, brows="up", mouth=0.3)
    a.pose(T_RUN, "idle", extra={"chest": (10, -20, 0), "head": (0, -30, 0), "drop": 1.0,
                                 "arm_up.R": (-50, 0, 10), "arm_lo.R": (-60, 0, 0)})
    a.walk(T_RUN + 2, [(*DEX_WIN, Z), (33.6, 7.0, Z), (27.0, 6.0, Z)], speed=6.0, ease=0.25,
           turn_rate=900, override={"arm_up.R": (-50, 0, 10), "arm_lo.R": (-70, 0, 0)})
    a.life(1, F1, seed=151, amount=0.35, blinks=True)
    a.finish()

    # ================= пирог =================
    pie = items.build("pumpkin_pie", px=PIE_PX, grip=PIE_GRIP, obj_name="Pie")
    # точка хвата у края: сдвинуть, чтобы центр пирога лёг в PIE_AT
    yaw = math.radians(15)
    d = PIE_CENTER_UP * PIE_PX
    sets._lay(pie, PIE_AT[0] + math.sin(yaw) * d, PIE_AT[1] - math.cos(yaw) * d,
              Z + sets.KITCHEN_SILL_Z, 15, px=PIE_PX)
    bpy.context.view_layer.update()          # иначе matrix_world ещё единичная
    m_sill = pie.matrix_world.copy()
    kp = _Keyer(pie)
    # пирог выходит из кулака Шефа и входит в кулак 1DEX1: эти кулаки ему не помеха
    pie["grip_skip"] = ["Chef_RIG:arm_lo.L", "1DEX1_RIG:arm_lo.R"]
    _vis(pie_c, [(F0, T_PUT)])           # на T_PUT пирог на окне стоит там же, где был в руке
    _vis(pie, [(T_PUT, T_GRAB + 3)])
    _vis(pie_h, [(T_GRAB + 3, T_BITE)])
    _vis(pie_hb, [(T_BITE, F1 + 1)])
    _blend(kp, sc, T_PUT, 5, m_sill, pie_c, to_world=False)   # из руки Шефа на окно (толкнул)
    kp(T_GRAB - 1, m_sill)
    _blend(kp, sc, T_GRAB, 3, m_sill, pie_h)                   # с окна в руку 1DEX1
    sc.frame_set(F0)
    # пар над пирогом, пока он на окне; крошки при укусе
    particles.smoke("PieSteam", (PIE_AT[0], PIE_AT[1], Z + 1.12), frames=(T_PUT + 2, T_GRAB),
                    kind="poof", rate=5, life=(20, 34), rise=0.35, drift=(0.05, -0.04),
                    size=(0.05, 0.16), spread=0.08, camera=camA, seed=150)
    sc.frame_set(T_BITE)
    # надкушенный край — у верха картинки (хват — у нижнего)
    p_bite = pie_hb.matrix_world @ Vector((0.0, 9.0 * PIE_PX, 0.0))
    sc.frame_set(F0)
    particles.burst("Crumbs", tuple(p_bite), T_BITE, kind="chip", count=7,
                    speed=(0.4, 1.1), life=(8, 14), size=(0.035, 0.02), gravity=-7.0,
                    camera=camB, seed=151, radius=0.05)

    # ================= свет =================
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    look.point("Hearth", (26.2, 10.5, Z + 0.9), color=(1.0, 0.55, 0.25), power=240,
               radius=0.5)
    look.area("K_fill", (31.6, 17.0, Z + 4.3), (32.4, 11.5, Z + 1.0), size=3.0, power=320,
              color=(1.0, 0.85, 0.65))
    # свет из окна на лицо Шефа (крупный D)
    look.area("Chef_key", (33.2, 9.7, Z + 2.5), (30.8, 13.0, Z + 1.7), size=1.5, power=150,
              color=(1.0, 0.93, 0.85), shadow=False)
    # снаружи: стена кухни в тени от солнца с юго-запада? — нет, южная стена освещена

    # ================= камеры =================
    for cam in (camA, camB, camC, camD, camE):
        cam.data.clip_end = 2200
    # A: снаружи с юго-востока; окно, Шеф внутри, 1DEX1 у стены слева
    look.camera_move(camA, [
        (F0, (35.9, 3.0, Z + 1.7), (33.6, 8.2, Z + 1.4), 26),
        (T_B, (35.7, 3.35, Z + 1.66), (33.7, 8.2, Z + 1.42), 30),
    ], ease="EASE_IN_OUT", shake=0.025, seed=51)
    # B: изнутри, низко у подоконника — рука, пирог, укус за окном
    look.camera_move(camB, [
        (T_B, (35.5, 10.3, Z + 1.3), (34.4, 8.3, Z + 1.35), 30),
        (T_C, (35.45, 10.2, Z + 1.32), (34.4, 8.0, Z + 1.5), 34),
    ], ease="EASE_IN_OUT", shake=0.02, seed=52)
    # C: из-за плеча Шефа (он в левой трети): пустой подоконник, 1DEX1 в окне
    look.camera_move(camC, [
        (T_C, (30.0, 15.7, Z + 2.3), (34.3, 8.6, Z + 1.45), 32),
        (T_D, (30.15, 15.5, Z + 2.2), (34.4, 8.3, Z + 1.6), 40),
    ], ease="EASE_IN_OUT", shake=0.02, seed=53)
    # D: крупный Шеф — «глазами 1DEX1» через окно, длинный объектив
    look.camera_move(camD, [
        (T_D, (34.25, 8.3, Z + 1.62), (TABLE[0], TABLE[1], Z + 1.72), 85),
        (T_E, (34.2, 8.35, Z + 1.62), (TABLE[0], TABLE[1], Z + 1.74), 100),
    ], ease="EASE_IN_OUT", shake=0.015, seed=54)
    # E: крупный 1DEX1 из кухни сквозь окно; убегает вправо (на запад)
    look.camera_move(camE, [
        (T_E, (34.3, 10.7, Z + 1.55), (DEX_WIN[0], DEX_WIN[1], Z + 1.6), 42),
        (F1, (34.25, 10.6, Z + 1.55), (33.2, 7.2, Z + 1.5), 38),
    ], ease="EASE_IN_OUT", shake=0.02, seed=55)
    for fr, cam in ((F0, camA), (T_B, camB), (T_C, camC), (T_D, camD), (T_E, camE)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s1_150: put={T_PUT} reach={T_REACH} grab={T_GRAB} bite={T_BITE} run={T_RUN} "
          f"beats={beats} turn={T_TURN}")
    return dict(frames=(F0, F1))
