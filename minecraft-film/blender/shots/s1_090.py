"""s1_090 · Учебный бой (комедия, 20 с = 480 кадров).

1DEX1 держит деревянный меч двумя руками, как колун; топор за спиной.
Грей — со щитом, правая рука свободна: ему хватит и щита.

1. Замах из-за головы, разбег, удар — Грей отшагнул, меч в землю (пыль).
   Грей толкает щитом, 1DEX1 летит на спину, лежит, встаёт.
2. Ещё раз: удар в щит (искры), отдача, толчок, 1DEX1 садится на землю.
3. «Красивый» разворот на 360°: меч вылетает из рук, проносится над
   Греем (тот прогибается назад) и втыкается в бочку. Вставка: меч
   дрожит в бочке. 1DEX1 смотрит на пустые руки, Грей качает головой.

Камеры: A — общий план с юга (строй рыцарей на фоне), C — низкий ракурс
на разворот, D — вставка «меч в бочке», A2 — общий после.
"""

import math

import bpy
from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, blood, character, fidget, items, look, particles, sets, sfx, world

F0, F1 = 1, 480
DEX0 = (2.0, -17.4)
GREY0 = (-1.6, -17.4)
HIT = (-7.0, -17.5)            # восточная грань верхней бочки (-8, -18, +1)

UP_KEYS = ("arm_up.R", "arm_lo.R", "arm_up.L", "arm_lo.L", "chest", "head")
TWO = {k: v for k, v in anim.POSES["two_hand"].items() if k in UP_KEYS}
UP = {k: v for k, v in anim.POSES["two_hand_up"].items() if k in UP_KEYS}
# разворот: меч на вытянутых руках, корпус закручен
SPIN = {"chest": (2, -24, 0), "head": (-4, 10, 0),
        "arm_up.R": (-88, 0, 14), "arm_lo.R": (-6, 0, 0),
        "arm_up.L": (-80, 0, -30), "arm_lo.L": (-24, 0, 0),
        "leg_up.R": (-12, 0, -6), "leg_lo.R": (18, 0, 0), "drop": 1.0}
# после броска: руки вытянуты, пальцы пустые
EMPTY = dict(SPIN, **{"chest": (4, 18, 0), "head": (-6, -8, 0),
                      "arm_up.R": (-70, 0, -30), "arm_up.L": (-64, 0, 10)})


def _near(turn, ref):
    """Тот же угол, ближайший к ref (без лишнего оборота)."""
    return turn + 360.0 * round((ref - turn) / 360.0)


def _key_matrix(ob, frame, mw):
    loc, rot, _ = mw.decompose()
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = rot
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


def _vis(ob, a, b):
    """Видим только в кадрах [a, b)."""
    for f, hide in ((F0, a > F0), (a, False), (b, True)):
        ob.hide_render = hide
        ob.hide_viewport = hide
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)


def _watch(knights, frame, target, pitch=0.0, extra=None, jitter=True):
    """Строй (лицом на юг) поворачивает головы к точке target."""
    for i, k in enumerate(knights):
        kx, ky = sets.LINE_X[i], sets.LINE_Y
        yaw = max(-70.0, min(70.0, anim.Anim.heading(target[0] - kx, target[1] - ky)))
        p = {"head": (pitch, yaw * 0.65, 0), "chest": (pitch * 0.3, yaw * 0.35, 0)}
        if extra and i in extra:
            p = anim._add(p, extra[i])
        k.pose(frame + ((i * 7) % 5 if jitter else 0), "hold", extra=p)


def sword_in_barrel(sword, Z):
    """Где торчит меч в бочке (для s1_090 и следующих шотов): матрица объекта,
    точка входа, направление острия в осях спрайта, длина до острия."""
    vs = [v.co for v in sword.data.vertices]
    tip = max(vs, key=lambda v: v.x * v.x + v.y * v.y)
    blade_len = Vector((tip.x, tip.y, 0)).length
    b = Vector((tip.x, tip.y, 0)).normalized()                 # остриё в осях спрайта
    n = Vector((0, 0, 1))
    src = Matrix((b, n.cross(b), n)).transposed()
    a = math.radians(12)
    d = Vector((-math.cos(a), 0, -math.sin(a)))                # вошёл на запад, чуть вниз
    N = Vector((0, -1, 0))                                     # плашмя к югу (к камере D)
    dst = Matrix((d, N.cross(d), N)).transposed()
    r_stuck = (dst @ src.transposed()).to_4x4()
    hit_pt = Vector((HIT[0], HIT[1], Z + 1.5))
    grip = hit_pt - d * (blade_len * 0.72)
    return Matrix.Translation(grip) @ r_stuck, hit_pt, b, blade_len


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    knights = cast["knights"]

    # --- Грей: копьё воткнуто в землю, как в s1_080 ---
    g = cast["grey"]
    for nm in ("Grey_spear",):
        bpy.data.objects[nm].hide_render = True
        bpy.data.objects[nm].hide_viewport = True
    gx, gy = sets.GREY_SPOT
    stuck = items.build("grey_spear", px=0.05, obj_name="Grey_spear_stuck")
    stuck.rotation_mode = "ZYX"
    stuck.rotation_euler = (0.0, math.radians(-90), math.radians(-45))
    stuck.location = (gx - 0.8, gy + 0.5, Z + 0.5)

    # --- 1DEX1: меч двумя руками, топор за спиной ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    held = items.hold(dex, items.build("wooden_sword", obj_name="WoodSword_held"), "R")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    a = anim.Anim(dex)
    # камеры заводим заранее: частицы смотрят на ту, что в кадре
    camA = look.camera("CamA", lens=30, loc=(0.2, -26.0, Z + 1.9))
    camC = look.camera("CamC", lens=22, loc=(3.6, -21.0, Z + 0.55))
    camD = look.camera("CamD", lens=30, loc=(-4.7, -19.7, Z + 1.6))
    camA2 = look.camera("CamA2", lens=30, loc=(1.6, -23.6, Z + 1.7))

    a.place(1, (*DEX0, Z), turn=-90)
    a.pose(1, "two_hand")
    a.face(1, brows="down", mouth=0.0)
    a.pose(12, "two_hand", extra={"leg_up.R": (-8, 0, 0), "leg_lo.R": (12, 0, 0),
                                  "chest": (6, 0, 0)})
    a.pose(22, "two_hand", extra={"leg_up.L": (-8, 0, 0), "leg_lo.L": (12, 0, 0)})

    g.place(1, (*GREY0, Z), turn=90)
    g.pose(1, sets.GREY_DUEL)
    g.face(1, brows="angry")

    # ================= заход 1: промах, толчок щитом, на спину =================
    t = 30
    a.pose(t, "two_hand")
    a.pose(t + 8, "two_hand_up", easing="EASE_OUT")
    a.face(t + 6, brows="angry", mouth=0.7)
    run1 = (-0.2, -17.4, Z)
    f = a.walk(t + 12, [(*DEX0, Z), run1], speed=4.5, ease=0.15, override=UP)
    a.pose(f, "two_hand_up")
    hit1 = f + 3
    a.pose(hit1, "two_hand_down", easing="EASE_IN")
    # Грей отшагивает в сторону (к камере)
    gside = (-1.5, -18.6, Z)
    g.pose(hit1 - 8, sets.GREY_DUEL)
    g.place(hit1 - 7, (*GREY0, Z), turn=90)
    g.place(hit1 - 4, (-1.55, -18.0, Z + 0.15))
    g.place(hit1 - 1, gside, turn=anim.Anim.heading(run1[0] - gside[0], run1[1] - gside[1]))
    particles.burst("Hit1Dust", (-1.3, -17.4, Z + 0.05), hit1, kind="poof", count=10,
                    speed=(0.5, 1.4), size=(0.26, 0.14), camera=camA, seed=91)
    # застрял, косится на Грея (слева, с юга)
    a.pose(hit1 + 3, "two_hand_down", extra={"head": (-26, 32, 0)})
    a.look(hit1 + 4, 1)
    a.face(hit1 + 3, brows="up", mouth=0.2)
    # толчок
    g.pose(hit1 + 5, sets.GREY_DUEL)
    g.pose(hit1 + 9, dict(sets.GREY_DUEL, chest=(0, 22, 0)))
    gpush = (-1.07, -18.22, Z)        # щит в него, а не рука сквозь его предплечье
    g.place(hit1 + 9, gside)
    g.place(hit1 + 13, gpush)
    g.pose(hit1 + 13, sets.GREY_BASH, easing="EASE_OUT")
    # меч — в землю (Грей отшагнул), толчок щитом
    sfx.at(hit1 - 2, "entity/player/attack/sweep", obj=a.rig, vol=0.5, pitch=0.9)
    sfx.at(hit1, "dig/gravel", obj=a.rig, vol=0.9, pitch=0.9)
    sfx.at(hit1, "synth/thud", obj=a.rig, vol=0.35)
    for fr in (hit1 - 4, hit1 - 1):
        sfx.mark(g.rig, fr, "step", amp=0.6)
    sfx.shield(hit1 + 12, obj=g.rig)
    sfx.at(hit1 + 12, "synth/thud", obj=a.rig, vol=0.45)
    face_g = anim.Anim.heading(gpush[0] - run1[0], gpush[1] - run1[1])
    a.place(hit1 + 10, turn=-90)
    a.place(hit1 + 12, turn=_near(face_g, -90))
    a.pose(hit1 + 12, "two_hand", extra={"chest": (-6, 0, 0)})
    a.face(hit1 + 11, brows="up", mouth=0.5)
    a.look(hit1 + 11, 0)
    fb = a.fall_back(hit1 + 13, dist=1.5, dur=11)
    a.face(fb, brows="sad", mouth=0.3, lids=0.5)
    a.look(fb + 6, 1)
    a.look(fb + 12, -1)
    a.blink(fb + 16)
    g.pose(hit1 + 22, sets.GREY_DUEL)
    up1 = a.get_up(fb + 18, dur=30, end_pose="two_hand")
    a.face(up1 - 6, brows="down", mouth=0.0, lids=0.0)
    # Грей возвращается на место
    gf = g.walk(hit1 + 30, [gpush, (*GREY0, Z)], speed=1.2)
    g.place(gf + 4, turn=90)
    g.pose(gf + 4, sets.GREY_DUEL)
    # 1DEX1 возвращается и снова встаёт напротив
    back = (1.4, -17.4, Z)
    f = a.walk(up1 + 2, [a._loc, back], speed=1.6, override=TWO)
    a.place(f + 4, turn=_near(-90, a._turn))
    a.pose(f + 4, "two_hand")

    # ================= заход 2: удар в щит, искры, садится =================
    t2 = f + 10
    a.pose(t2, "two_hand", extra={"chest": (0, 10, 0)})               # плечами поводит
    a.pose(t2 + 5, "two_hand", extra={"chest": (0, -10, 0)})
    a.pose(t2 + 12, "two_hand_up", easing="EASE_OUT")
    a.face(t2 + 10, brows="angry", mouth=0.85)
    run2 = (0.3, -17.4, Z)
    f = a.walk(t2 + 15, [back, run2], speed=4.0, ease=0.15, override=UP)
    a.pose(f, "two_hand_up")
    hit2 = f + 3
    a.pose(hit2, "two_hand", extra={"chest": (18, 0, 0), "arm_up.R": (-40, 0, 0),  # прибавка
                                    "arm_up.L": (-40, 0, 0)}, easing="EASE_IN")
    g.pose(hit2 - 6, sets.GREY_DUEL)
    g.pose(hit2 - 2, dict(sets.GREY_DUEL, **sets.GREY_BLOCK), easing="EASE_OUT")
    particles.burst("Hit2Sparks", (-0.95, -17.4, Z + 1.55), hit2, kind="spark", count=18,
                    speed=(1.5, 3.5), life=(6, 14), size=(0.12, 0.05), gravity=-6.0,
                    camera=camA, seed=92, radius=0.1)
    # отдача: меч отскочил вверх, 1DEX1 отшатнулся
    a.pose(hit2 + 4, "two_hand_up", extra={"chest": (-2, 0, 0)})
    # клинок сначала вверх (предплечья прямые), потом руки вперёд: иначе меч,
    # смотрящий назад, проходит сквозь голову, когда руки опускаются
    a.pose(hit2 + 6, {"arm_up.R": (-160, 0, 8), "arm_lo.R": (-10, 0, 0),
                      "arm_up.L": (-160, 0, -6), "arm_lo.L": (-10, 0, 0)}, reset=False)
    a.face(hit2 + 3, brows="up", mouth=0.4)
    a.place(hit2 + 6, (0.6, -17.4, Z))
    # толчок щитом — садится на землю
    g.pose(hit2 + 6, dict(sets.GREY_DUEL, chest=(0, 22, 0)))
    g.place(hit2 + 6, (*GREY0, Z))
    g.place(hit2 + 10, (-0.9, -17.4, Z))
    g.pose(hit2 + 10, sets.GREY_BASH, easing="EASE_OUT")
    # удар в щит (искры), отдача; второй толчок
    sfx.at(hit2 - 2, "entity/player/attack/sweep", obj=a.rig, vol=0.5)
    sfx.shield(hit2, obj=g.rig, vol=1.1)
    sfx.clash(hit2, obj=g.rig, vol=0.7)
    sfx.mark(g.rig, hit2 + 8, "step", amp=0.6)
    sfx.shield(hit2 + 9, obj=g.rig, vol=0.9)
    sfx.at(hit2 + 9, "synth/thud", obj=a.rig, vol=0.4)
    a._loc = (0.6, -17.4, Z)
    fs = a.fall_sit(hit2 + 10, dist=0.9, dur=8)
    a.face(fs - 4, brows="sad", mouth=0.2, lids=0.3)
    # голова кружится
    a.shake_head(fs, times=2, amp=14, period=10, base=anim.POSES["sit_ground"])
    g.pose(hit2 + 20, sets.GREY_DUEL)
    gf = g.walk(hit2 + 24, [(-0.9, -17.4, Z), (*GREY0, Z)], speed=1.2)
    g.place(gf + 4, turn=90)
    up2 = a.get_up(fs + 22, dur=20, lying=False, end_pose="two_hand")
    a.face(up2, brows="down", mouth=0.0, lids=0.0)

    # ================= заход 3: разворот, меч в бочку =================
    t3 = up2 + 10
    a.pose(t3, "two_hand", extra={"chest": (-8, 0, 0), "head": (-6, 0, 0)})     # вдох
    a.pose(t3 + 12, "two_hand", extra={"chest": (4, 0, 0)})                    # выдох
    a.face(t3 + 8, brows="angry", mouth=0.0)
    a.pose(t3 + 18, SPIN, extra={"chest": (0, 30, 0)})              # замах (прибавка)
    t_sp = t3 + 22
    turn0 = a._turn
    x0, y0, z0 = a._loc
    n_sp = 14
    for k in range(n_sp + 1):
        u = k / n_sp
        a.place(t_sp + k, (x0, y0, z0 + 0.22 * 4 * u * (1 - u)),
                turn=turn0 - 360 * (u * u * (3 - 2 * u)), interp="LINEAR")
    a.pose(t_sp, SPIN, extra={"leg_up.R": (-20, 0, 0), "leg_lo.R": (30, 0, 0)})  # прибавка
    a.pose(t_sp + n_sp // 2, SPIN, extra={"leg_up.L": (-30, 0, 0), "leg_lo.L": (40, 0, 0)})
    t_rel = t_sp + round(n_sp * 0.8)
    a.pose(t_rel, SPIN)
    a.pose(t_sp + n_sp + 2, EMPTY, easing="EASE_OUT")
    a._turn = turn0 - 360
    a.face(t_rel, brows="up", mouth=0.5)
    # разворот: свист, меч улетает, Грей прогибается, меч втыкается в бочку
    sfx.at(t_sp + 3, "entity/player/attack/sweep", obj=a.rig, vol=0.6, pitch=0.85)
    sfx.at(t_rel + 1, "synth/whoosh", obj=a.rig, vol=0.45)
    sfx.rustle(t_rel + 1, g.rig, vol=1.5)
    sfx.mark(a.rig, t_sp + n_sp, "land", amp=0.4)
    T_STICK = t_rel + 9
    # Грей прогибается назад, меч проносится над ним
    g.pose(t_rel - 4, sets.GREY_DUEL)
    g.pose(t_rel + 1, sets.GREY_LIMBO, easing="EASE_OUT")
    g.pose(t_rel + 7, sets.GREY_LIMBO)
    g.pose(t_rel + 16, sets.GREY_DUEL)
    # реакция после вставки
    t_after = T_STICK + 26
    a.pose(t_after, EMPTY)
    a.pose(t_after + 10, "two_hand", extra={"head": (24, 0, 0)})               # смотрит на руки
    a.face(t_after + 8, brows="up", mouth=0.3)
    a.look(t_after + 8, 0)
    a.pose(t_after + 34, "two_hand", extra={"head": (0, -12, 0)})               # на бочку
    a.look(t_after + 34, -1)
    a.pose(t_after + 62, "two_hand", extra={"head": (-4, 30, 0), "arm_up.R": (10, 0, 0)})
    a.look(t_after + 62, 1)
    a.face(t_after + 62, brows="sad", mouth=0.12)                              # неловко
    a.blink(t_after + 70)
    # Грей оборачивается на бочку, потом на 1DEX1 и качает головой
    turn_back = dict(sets.GREY_DUEL, chest=(0, 25, 0), head=(0, 60, 0))
    g.pose(T_STICK + 22, turn_back)
    g.pose(t_after + 20, turn_back)
    g.pose(t_after + 32, sets.GREY_DUEL)
    sh_end = g.shake_head(t_after + 42, times=3, amp=16, period=12, base=sets.GREY_DUEL)
    assert sh_end < F1, sh_end

    # --- строй следит за боем ---
    _watch(knights, 1, (0.2, -17.4))
    _watch(knights, hit1 - 2, (-0.4, -17.6))
    oops = {1: {"arm_up.L": (-150, 0, -10), "arm_lo.L": (-70, 0, 0)},
            5: {"arm_up.R": (-150, 0, 10), "arm_lo.R": (-70, 0, 0)}}
    _watch(knights, fb, (1.4, -15.8), pitch=26, extra=oops)                    # «ой!»
    _watch(knights, up1, (0.8, -17.0))
    _watch(knights, hit2, (-0.4, -17.4))
    _watch(knights, fs + 2, (1.0, -17.4), pitch=14)
    _watch(knights, t_sp, (0.0, -17.4))
    _watch(knights, T_STICK - 2, HIT, jitter=False)                            # все — на бочку
    _watch(knights, t_after + 30, HIT)
    _watch(knights, t_after + 50, (0.6, -17.4))

    c = cast["commander"]
    c.pose(F0, "hands_on_hips", extra={"head": (12, 22, 0)})
    c.pose(T_STICK + 4, "hands_on_hips", extra={"head": (12, 40, 0)})
    c.life(1, F1, seed=92, amount=0.6)
    a.life(1, F1, seed=90, amount=0.4)
    g.life(1, F1, seed=91, amount=0.35, blinks=False)
    # оружие «живое»: в свободные моменты рыцари осматривают и крутят мечи
    fidget.crowd(knights, F0, F1, seed=90)
    for x in knights + [a, g, c]:
        x.finish()

    # --- щит в лицо: красная вспышка урона, как в игре, и кровь из носа ---
    blood.nosebleed(dex, hit1 + 13, seed=901, count=14, drip_frames=48)
    blood.nosebleed(dex, hit2 + 10, seed=902, count=10, drip_frames=60)

    # --- полёт меча: из рук → над Греем → в бочку, дрожит ---
    fly = items.build("wooden_sword", obj_name="WoodSword_fly")
    fly["grip_skip"] = ["1DEX1_RIG:arm_lo.R", "1DEX1_RIG:arm_lo.L"]   # вылетает из рук
    _vis(held, F0, t_rel)
    _vis(fly, t_rel, F1 + 1)
    m_stuck, hit_pt, b, blade_len = sword_in_barrel(fly, Z)
    N = Vector((0, -1, 0))

    sc.frame_set(t_rel)
    m0 = held.matrix_world.copy()
    c_loc = b * (blade_len / 2)                                # центр меча в осях спрайта
    q0 = m0.to_quaternion()
    q1 = m_stuck.to_quaternion()
    cen0 = m0 @ c_loc
    cen1 = m_stuck @ c_loc
    nfly = T_STICK - t_rel
    for k in range(nfly + 1):
        u = k / nfly
        q = Quaternion((0, 0, 1), -2 * math.pi * 2 * (1 - u)) @ q0.slerp(q1, u)
        # дуга повыше (1,1 м): над прогнувшимся Греем макушка ~0,5 м над шеей —
        # вращающийся меч проходит выше, не задевая
        cen = cen0.lerp(cen1, u) + Vector((0, 0, 1.1 * 4 * u * (1 - u)))
        r = q.to_matrix().to_4x4()
        grip = cen - r.to_3x3() @ c_loc
        _key_matrix(fly, t_rel + k, Matrix.Translation(grip) @ r)
    # дрожит, затухая (вокруг точки входа в бочку)
    for k in range(1, 25):
        ang = math.radians(9) * math.exp(-k / 6) * math.sin(2 * math.pi * k / 4)
        w = Matrix.Translation(hit_pt) @ Matrix.Rotation(ang, 4, N) @ \
            Matrix.Translation(-hit_pt)
        _key_matrix(fly, T_STICK + k, w @ m_stuck)
    _key_matrix(fly, T_STICK + 26, m_stuck)
    sfx.at(T_STICK, "item/trident/pierce", pos=(HIT[0], HIT[1], Z + 1.5), vol=0.9)
    sfx.at(T_STICK, "dig/wood", pos=(HIT[0], HIT[1], Z + 1.5), vol=0.8, pitch=0.9)
    sfx.at(T_STICK + 2, "random/bowhit", pos=(HIT[0], HIT[1], Z + 1.5), vol=0.35, pitch=0.7)
    particles.burst("BarrelChips", (HIT[0] + 0.05, HIT[1], Z + 1.5), T_STICK, kind="poof",
                    count=8, speed=(0.6, 1.6), size=(0.12, 0.06), camera=camD, seed=93,
                    radius=0.05)
    sc.frame_set(F0)

    # --- свет ---
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)

    # --- камеры и монтаж внутри шота ---
    camA.data.clip_end = 2200
    look.camera_move(camA, [
        # чуть сверху: бойцы на фоне брусчатки, строй — отдельным слоем выше
        (F0, (0.2, -26.0, Z + 3.2), (0.2, -16.8, Z + 0.8), 30),
        (fb, (0.6, -25.6, Z + 3.0), (0.6, -16.4, Z + 0.5), 32),
        (t3, (0.9, -25.2, Z + 3.0), (0.2, -17.0, Z + 0.8), 32),
    ], ease="EASE_IN_OUT", shake=0.03, seed=9)
    camC.data.clip_end = 2200
    look.camera_move(camC, [
        (t3 - 8, (3.6, -21.0, Z + 0.55), (0.2, -17.4, Z + 1.3), 22),
        (T_STICK, (3.2, -21.2, Z + 0.6), (-1.2, -17.4, Z + 1.4), 22),
    ], ease="EASE_IN_OUT", shake=0.04, seed=10)
    camD.data.clip_end = 2200
    look.camera_move(camD, [
        (T_STICK - 4, (-4.7, -19.7, Z + 1.6), (-6.7, -17.5, Z + 1.5), 30),
        (t_after, (-4.9, -19.5, Z + 1.58), (-6.9, -17.5, Z + 1.45), 34),
    ], ease="EASE_OUT", shake=0.02, seed=11)
    camA2.data.clip_end = 2200
    look.camera_move(camA2, [
        (t_after, (1.6, -23.6, Z + 2.6), (-0.4, -17.3, Z + 1.0), 30),
        (F1, (1.3, -22.4, Z + 2.4), (-0.2, -17.3, Z + 1.1), 36),
    ], ease="EASE_IN_OUT", shake=0.03, seed=12)
    for fr, cam in ((F0, camA), (t3 - 6, camC), (T_STICK - 3, camD), (t_after, camA2)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s1_090: hit1={hit1} fb={fb} t2={t2} hit2={hit2} t3={t3} t_rel={t_rel} "
          f"stick={T_STICK} after={t_after} shake_end={sh_end}")
    return dict(frames=(F0, F1))
