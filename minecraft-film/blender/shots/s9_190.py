"""s9_190 · Факел (≈10,9 с = 262 кадра). Фаза 4, мост перед воротами.

A (1–55): сбоку, широко: Херобрин на коленях у TNT тяжело дышит, поднимает
   голову; 1DEX1 медленно подходит. Херобрин поднимает оставшуюся руку — за
   ним снова закручивается слабая воронка, мигает; 1DEX1 останавливается.
   Херобрин спокойно наклоняет голову набок, глаза горят ровно. (Ты меня не
   победишь — я всегда возвращаюсь.)
B (56–99): из-за плеча Херобрина: 1DEX1 смотрит на него и коротко кивает —
   знаю. Идёт к TNT.
C (100–157): низко, из-за плеча Херобрина: 1DEX1 входит в кадр, на колене у
   самого края моста правой рукой ставит на грань TNT красный факел
   (настенный, как в игре) — красный свет, TNT начинает мигать и шипеть.
   Смотрит Херобрину в глаза.
D (158–209): сбоку: 1DEX1 встаёт, отступает, поднимает руку, будто хочет
   помахать на прощание, — и опускает. Разворачивается и уходит.
E (210–262): спереди: он идёт на камеру, не оглядываясь; за спиной мигает
   TNT, Херобрин смотрит ему вслед. Белая вспышка, взрыв; волна толкает
   1DEX1 в спину — он только качнулся и идёт дальше.

Начало — там, где кончился s9_186 (Херобрин на коленях у TNT, 1DEX1 перед
ним). Факел в руке ставится ровно туда, где потом стоит блок: в кадре
установки он уже вертикально над досками (без скачка при подмене).
Взрыв: TNT мигает 4 с (как в игре) — 96 кадров после факела.
"""

import math
import random

from mathutils import Matrix, Vector

from mcfilm import anim, blocks, character, debris, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_160 as P
from shots import s9_183 as P183
from shots import s9_186 as P186
from shots import s9_common as S9

T_WALK0 = 8         # 1DEX1 медленно подходит
T_HEAD_UP = 14      # Херобрин поднимает голову
T_HAND = 28         # поднимает руку
T_VORTEX = 30       # воронка за спиной
T_TILT = 48         # голова набок
T_NOD = 66          # 1DEX1 кивает
T_WALK1 = 76        # идёт к TNT
T_HB_DOWN = 84      # Херобрин опускает руку
T_KNEEL = 118       # опускается на колено (дошёл — см. печать)
T_PLACE = 136       # факел на месте
T_RISE = 150        # встаёт
T_WAVE = 170        # поднимает руку (прощание)
T_WAVE_DOWN = 186   # опускает
T_TURN = 198        # уходит
FUSE = 96           # TNT мигает 4 с
T_BOOM = T_PLACE + FUSE
F0, F1 = 1, T_BOOM + 30
CUT_B, CUT_C, CUT_D, CUT_E = 56, 100, 158, 210
UP = Vector((0.0, 0.0, 1.0))
ov = P.ov
CAM_SEED = 190050

# конец s9_186 (печать «S9_186 конец»)
D_XY0, D_TURN0 = (-0.820, -48.722), -166.0
STOP_XY = (-1.72, -47.40)                # где 1DEX1 остановился перед ним
KNEEL_GAP = 0.66                         # от южной грани TNT до корня на колене
KNEEL_LEAN = 38                          # наклон корпуса к TNT
TORCH_SCALE = 1.0                        # как блок в игре: 10 px в высоту
TORCH_H = 10 / 16 * TORCH_SCALE
TORCH_TILT = 22.5                        # настенный факел отклонён от стены (как в игре)
TORCH_GRIP = 0.38                        # где кулак держит ручку (от низа; верх с огоньком виден)


def knee_at(Z):
    """Где Херобрин стоит на коленях (как в s9_186)."""
    K, _D = P183.spots(Z)
    return Vector((K.x + 0.05, K.y - 0.3, Z))


def look_yaw(frm, to, body_turn, lim=70.0):
    """Поворот головы (градусы, + — влево) от корпуса body_turn на точку to."""
    d = (S9.heading(frm, to) - body_turn + 180.0) % 360.0 - 180.0
    return max(-lim, min(lim, d))


def torch_prop(name):
    """Красный факел — модель блока (палочка 2×2×10 px)."""
    ob = blocks.prop(name, "redstone_torch", (7, 7, 0), (9, 9, 10))
    ob.scale = (TORCH_SCALE,) * 3
    return ob


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "ABCDE", [F0, CUT_B, CUT_C, CUT_D, CUT_E], seed=190000,
                               rain=0.55, extra=S9.blast_hole)
    Z = env["Z"]
    K, D0 = P183.spots(Z)
    KA = knee_at(Z)
    rnd = random.Random(190)
    t_h = S9.heading(K, D0)                       # Херобрин развёрнут, как в s9_186
    D = Vector((D_XY0[0], D_XY0[1], Z))

    tnt = S5.tnt_block("TNT_dropped", S5.DROP_CELL, Z)
    tnt_c = Vector((S5.DROP_CELL[0] + 0.5, S5.DROP_CELL[1] + 0.5, Z + 0.5))
    axe = P183.deck_axe()
    # настенный факел на южной грани TNT: низ у стены на высоте 3,5 px, верх
    # отклонён на юг на 22,5°
    tb = Vector((tnt_c.x, S5.DROP_CELL[1] - 1 / 16, Z + 3.5 / 16))
    tdir = Vector((0.0, -math.sin(math.radians(TORCH_TILT)), math.cos(math.radians(TORCH_TILT))))
    t_mid = tb + tdir * (TORCH_H * 0.5)
    t_top = tb + tdir * TORCH_H

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(KA), turn=t_h)
    hb.place(F0, tuple(KA), turn=t_h)
    gone = S9.lying_arm(hb, F0 - 2)
    stump = gone["stump"]
    KNEEL = P183.KNEEL
    BREATHE = fight._add(KNEEL, {"chest": (22, 0, 0), "head": (28, 0, 0)})
    hb.pose(F0, BREATHE)
    hb.pose(F0 + 7, fight._add(BREATHE, {"chest": (-6, 0, 0)}), easing="EASE_IN_OUT")
    yaw_d = look_yaw(KA, D, t_h)
    LOOK = fight._add(KNEEL, {"chest": (6, 0, 0), "head": (-2, yaw_d, -10)})
    hb.pose(T_HEAD_UP, BREATHE, easing="EASE_IN_OUT")
    hb.pose(T_HEAD_UP + 8, LOOK, easing="EASE_OUT")
    # рука вверх-вперёд, ладонью к нему: «смотри»
    HAND = ov(LOOK, {"arm_up.L": (-112, 0, 14), "arm_lo.L": (-14, 0, 0)})
    hb.pose(T_HAND, LOOK, easing="EASE_IN_OUT")
    hb.pose(T_HAND + 14, HAND, easing="EASE_OUT")
    # спокойно наклоняет голову набок
    TILT = fight._add(HAND, {"head": (4, 0, 18)})
    hb.pose(T_TILT, TILT, easing="EASE_IN_OUT")
    hb.pose(T_HB_DOWN, fight._add(TILT, {"chest": (2, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_HB_DOWN + 12, LOOK, easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.5, mouth=0.4)
    hb.face(T_HEAD_UP + 8, brows="angry", lids=0.2, mouth=0.0)
    hb.face(T_TILT, brows="up", lids=0.35, mouth=0.1)
    hb.face(T_PLACE + 4, brows="angry", lids=0.1, mouth=0.0)
    for f, s_, s0, du in ((F0, 90.0, 90.0, 1), (T_HAND + 6, 300.0, 90.0, 10)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s0, dur=du)
    hb.life(F0, T_BOOM, seed=190012, amount=0.06, blinks=False, gaze=False)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(D), turn=D_TURN0)
    S5.key_visible(a.axe_hand, F0, False)            # топор лежит на досках (s9_183)
    S5.key_visible(a.axe_back, F0, False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    a.place(F0, tuple(D), turn=D_TURN0)
    TIRED = fight._add(anim.POSES["stand"], {**S9.WIDE, "chest": (14, 0, 0), "head": (6, 0, 0),
                                             "arm_up.R": (-14, 0, -8), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-14, 0, 8), "arm_lo.L": (-30, 0, 0)})
    a.pose(F0, TIRED)
    # медленно подходит; встаёт, когда за Херобрином закрутилась воронка
    stop = Vector((STOP_XY[0], STOP_XY[1], Z))
    f_stop = a.walk(T_WALK0, [tuple(D), tuple(stop)], speed=1.15, ease=0.5)
    t_s = S9.heading(stop, KA)
    a.place(f_stop + 6, tuple(stop), turn=t_s)
    WATCH = fight._add(TIRED, {"chest": (-6, 0, 0), "head": (-10, look_yaw(stop, KA, t_s), 0)})
    a.pose(f_stop, fight._add(TIRED, {"chest": (2, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(f_stop + 8, WATCH, easing="EASE_IN_OUT")
    # кивок: «знаю»
    a.pose(T_NOD - 4, WATCH, easing="EASE_IN_OUT")
    a.pose(T_NOD + 3, fight._add(WATCH, {"head": (22, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_NOD + 9, WATCH, easing="EASE_IN_OUT")
    a.face(F0, brows="angry", mouth=0.3, lids=0.4)
    a.face(f_stop, brows="angry", mouth=0.0, lids=0.25)
    a.face(T_NOD, brows="angry", mouth=0.0, lids=0.5)
    a.face(T_NOD + 9, brows="angry", mouth=0.0, lids=0.2)

    # к TNT: на колено у края моста (левее факела — правое плечо напротив него)
    kneel_at = Vector((tnt_c.x - 0.25, S5.DROP_CELL[1] - KNEEL_GAP, Z))
    t_k = S9.heading(kneel_at, Vector((kneel_at.x + 0.05, kneel_at.y + 2.0, Z)))
    f_arr = a.walk(T_WALK1, [tuple(stop), tuple(kneel_at)], speed=1.45, ease=0.3)
    a.place(f_arr, tuple(kneel_at), turn=t_k)
    # правая рука к бедру — факел из «кармана»; на колено, наклон к TNT
    POCKET = ov(anim.POSES["stand"], {"arm_up.R": (8, 0, -22), "arm_lo.R": (-46, 0, 0),
                                       "chest": (6, 0, 0), "head": (14, 0, 0)})
    a.pose(f_arr, POCKET, easing="EASE_IN_OUT")
    KNEEL_D = ov(anim.POSES["kneel"], {"chest": (KNEEL_LEAN, 0, 0), "head": (-22, 0, 0),
                                       "arm_up.L": (-24, 0, 10), "arm_lo.L": (-46, 0, 0)})
    t_kn = max(T_KNEEL, f_arr)
    a.pose(t_kn, POCKET, easing="EASE_IN_OUT")
    a.pose(t_kn + 10, KNEEL_D, easing="EASE_IN_OUT")
    a.pose(T_PLACE, KNEEL_D, easing="EASE_IN_OUT")
    # после: смотрит ему в глаза снизу
    eye_yaw = look_yaw(kneel_at, KA, t_k)
    KNEEL_LOOK = fight._add(KNEEL_D, {"chest": (-14, 0, 0), "head": (-6, eye_yaw, 0)})
    a.pose(T_PLACE + 8, KNEEL_LOOK, easing="EASE_IN_OUT")
    a.pose(T_RISE, KNEEL_LOOK, easing="EASE_IN_OUT")
    a.face(f_arr, brows="angry", mouth=0.0, lids=0.3)
    a.face(T_PLACE + 8, brows="angry", mouth=0.0, lids=0.15)

    # встаёт, шаг назад — лицом к Херобрину
    back_at = kneel_at + Vector((0.35, -0.55, 0.0))
    t_b = S9.heading(back_at, KA)
    STAND_D = fight._add(anim.POSES["stand"], {**S9.WIDE, "chest": (2, 0, 0)})
    a.pose(T_RISE + 10, STAND_D, easing="EASE_IN_OUT")
    a.place(T_RISE + 6, tuple(kneel_at), turn=t_k)
    a.place(T_RISE + 16, tuple(back_at), turn=t_b, interp="BEZIER")
    sfx.mark(a.rig, T_RISE + 12, "step")
    a.pose(T_RISE + 16, STAND_D, easing="EASE_IN_OUT")
    # поднимает правую руку, будто помахать, — и опускает
    WAVE = ov(STAND_D, {"arm_up.R": (-150, 0, -16), "arm_lo.R": (-14, 0, 0),
                        "head": (-4, look_yaw(back_at, KA, t_b), 0)})
    a.pose(T_WAVE, fight._add(STAND_D, {"head": (-4, look_yaw(back_at, KA, t_b), 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_WAVE + 9, WAVE, easing="EASE_OUT")
    a.pose(T_WAVE_DOWN, fight._add(WAVE, {"arm_up.R": (6, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_WAVE_DOWN + 10, fight._add(STAND_D, {"head": (8, 0, 0)}), easing="EASE_IN_OUT")
    a.face(T_WAVE, brows="up", mouth=0.0, lids=0.25)
    a.face(T_WAVE_DOWN + 6, brows="angry", mouth=0.0, lids=0.4)
    # уходит на юг, не оглядываясь
    path = [tuple(back_at), (back_at.x + 0.6, back_at.y - 1.4, Z), (back_at.x + 1.0, -50.3, Z)]
    f_gone = a.walk(T_TURN, path, speed=1.1, ease=0.4)
    a.life(F0, F1, seed=190010, amount=0.2, blinks=True, gaze=False)

    hb.finish()
    a.finish()

    # ================= факел: в руке → на грани TNT =================
    held = torch_prop("RTorch_held")
    placed = torch_prop("RTorch")
    m_torch = (Matrix.Translation(t_mid) @ Matrix.Rotation(math.radians(TORCH_TILT), 4, "X")
               @ Matrix.Diagonal((TORCH_SCALE,) * 3 + (1.0,)))
    placed.matrix_world = m_torch
    S5.key_visible(placed, T_PLACE, True)
    # правый кулак держит факел у низа — там, где он встанет (кадр установки)
    grip_pt = tb + tdir * TORCH_GRIP

    def tgt(f):
        return grip_pt
    miss, _eff = P186.land_fist(a, "R", [T_PLACE - 1, T_PLACE], tgt)
    # отпустил: кисть сразу назад-вправо от факела (не висит на нём)
    rel = grip_pt + Vector((0.08, -0.12, 0.04))
    P186.land_fist(a, "R", [T_PLACE + 2], lambda f: rel)
    sc.frame_set(T_PLACE)
    held.parent = a.rig
    held.parent_type = "BONE"
    held.parent_bone = "hand.R"
    bpy.context.view_layer.update()
    held.matrix_world = m_torch
    held["grip_free"] = 0
    # вынул из «кармана» и несёт к TNT
    S5.key_visible(held, f_arr + 4, True)
    S5.key_visible(held, T_PLACE, False)
    lt = look.point("RTorchLight", tuple(t_top + tdir * 0.05), color=(1.0, 0.15, 0.08),
                    power=0.0, radius=0.08)
    for f, e in ((T_PLACE - 1, 0.0), (T_PLACE, 60.0), (T_BOOM - 1, 60.0), (T_BOOM, 0.0)):
        lt.data.energy = e
        lt.data.keyframe_insert("energy", frame=f)
    S5.key_visible(placed, T_BOOM, False)
    sfx.at(T_PLACE, "dig/wood2", pos=tuple(tb), vol=0.7, pitch=1.1)
    particles.burst("RTorchDust", tuple(t_top), T_PLACE + 1, kind="spark",
                    count=6, speed=(0.2, 0.6), life=(8, 16), size=(0.04, 0.015), gravity=-1.0,
                    camera=view, seed=190030, radius=0.03)

    # ================= TNT: мигает, шипит — взрыв =================
    S5.tnt_flash(tnt, T_PLACE + 1, T_BOOM)
    sfx.at(T_PLACE + 1, "random/fuse", pos=tuple(tnt_c), vol=0.9)
    S5.key_visible(tnt, T_BOOM, False)
    boom = debris.explosion("TntBoom", tuple(tnt_c), T_BOOM, power=1.6,
                            textures=("spruce_planks", "spruce_log"), camera=view, seed=190040)
    S5.hide_from(hb, T_BOOM)
    S9.deck_blocks(Z, T_BOOM)                 # мост целый до взрыва — потом дыра

    # ================= воронка за спиной Херобрина =================
    fw_h = Vector((math.sin(math.radians(t_h)), -math.cos(math.radians(t_h)), 0.0))
    vc = KA - fw_h * 1.1 + UP * 1.55
    S5.portal("WeakP", tuple(vc), t_h, T_VORTEX, radius=0.5, depth=0.5, spin=0.25,
              seed=190015, light=0.0, sound=False)
    fl = look.point("WeakP_flicker", tuple(vc + fw_h * 0.3), color=(0.6, 0.25, 1.0),
                    power=0.0, radius=0.3)
    for f in range(T_VORTEX, F1 + 1, 2):
        k_ = min(1.0, (f - T_VORTEX) / 14.0)
        fl.data.energy = (50.0 + 110.0 * rnd.random()) * k_
        fl.data.keyframe_insert("energy", frame=f)
    sfx.at(T_VORTEX + 2, "portal/portal", pos=tuple(vc), vol=0.35, pitch=1.4)

    # ================= волна в спину 1DEX1 =================
    P186.shift_from(a, Vector((0.0, -0.16, 0.0)), T_BOOM + 1, T_BOOM + 5)

    # ================= дым из обрубка, брызги =================
    for kk, gg in enumerate(range(F0, T_BOOM, 4)):
        sc.frame_set(gg)
        sp = stump.matrix_world.translation.copy()
        particles.burst(f"StumpSm{kk}", tuple(sp), gg, kind="dark_smoke", count=2,
                        speed=(0.2, 0.5), life=(18, 30), size=(0.12, 0.3), gravity=-0.8,
                        camera=view, seed=190100 + kk, radius=0.04)
    sfx.at(t_kn + 9, "step/wood3", obj=a.rig, vol=0.5, pitch=0.8)

    # ================= камеры =================
    # A: сбоку с востока, широко — он подходит, воронка, TNT
    mA = stop.lerp(KA, 0.45)
    look.camera_move(cams["A"], [
        (F0, tuple(mA + Vector((3.9, -0.9, 1.35))), tuple(mA + Vector((0.0, -0.3, 0.95))), 28),
        (CUT_B - 1, tuple(mA + Vector((3.3, -0.6, 1.3))), tuple(mA + Vector((0.0, 0.1, 1.05))), 30),
    ], shake=0.005, seed=CAM_SEED, ease="AUTO")
    # B: из-за плеча Херобрина — лицо 1DEX1, кивок
    fs = (KA - stop).xy.to_3d().normalized()
    rs = fs.cross(UP)
    look.camera_move(cams["B"], [
        (CUT_B, tuple(KA + fs * 0.55 - rs * 0.5 + UP * 1.3), tuple(stop + UP * 1.5), 40),
        (CUT_C - 1, tuple(KA + fs * 0.5 - rs * 0.55 + UP * 1.3),
         tuple(stop.lerp(kneel_at, 0.5) + UP * 1.3), 36),
    ], shake=0.004, seed=CAM_SEED + 1, ease="AUTO")
    # C: низко с юго-востока, из-за плеча Херобрина — факел на грани TNT, рука,
    # 1DEX1 на колене
    pC = Vector((tnt_c.x + 1.55, S5.DROP_CELL[1] - 1.95, Z + 0.55))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(pC), (tnt_c.x - 0.05, S5.DROP_CELL[1] - 0.15, Z + 0.55), 28),
        (CUT_D - 1, tuple(pC + Vector((0.05, -0.05, 0.08))),
         (tnt_c.x - 0.15, S5.DROP_CELL[1] - 0.3, Z + 0.65), 28),
    ], shake=0.004, seed=CAM_SEED + 2, ease="AUTO")
    # D: сбоку с востока — встаёт, рука вверх и вниз, уходит
    mD = back_at.lerp(KA, 0.5)
    look.camera_move(cams["D"], [
        (CUT_D, tuple(mD + Vector((3.2, -1.2, 1.35))), tuple(mD + UP * 0.95), 30),
        (CUT_E - 1, tuple(mD + Vector((3.1, -1.6, 1.35))), tuple(mD + Vector((0.0, -0.5, 0.95))),
         30),
    ], shake=0.005, seed=CAM_SEED + 3, ease="AUTO")
    # E: спереди — идёт на камеру, за спиной TNT и Херобрин; взрыв
    pE0 = S9.root(a, CUT_E)
    pE1 = S9.root(a, F1)
    look.camera_move(cams["E"], [
        (CUT_E, tuple(pE0 + Vector((0.35, -3.6, 1.25))), tuple(pE0 + Vector((-0.2, 1.2, 1.15))), 30),
        (F1, tuple(pE1 + Vector((0.3, -2.9, 1.2))), tuple(pE1 + Vector((-0.2, 1.4, 1.15))), 30),
    ], shake=0.005, seed=CAM_SEED + 4, ease="AUTO")
    S9.white_flash(cams["E"], T_BOOM, hold=2, fade=12)
    S5.jolt(cams["E"], T_BOOM, amp=0.08, dur=14, seed=CAM_SEED + 5)

    print(f"S9_190 1DEX1 встал к {f_stop}, к TNT дошёл к {f_arr} (колено {t_kn}), факел {T_PLACE} (промах руки "
          f"{miss:.3f} м), взрыв {T_BOOM}, ушёл к {f_gone}; Херобрин {tuple(round(c, 2) for c in KA)}")
    p_end = S9.root(a, F1)
    print(f"S9_190 конец: 1DEX1 в ({p_end.x:.3f}, {p_end.y:.3f}), кадр {F1}")
    _ = (axe, boom)
    return dict(frames=(F0, F1))
