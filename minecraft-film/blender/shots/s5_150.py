"""s5_150 · Полночь (10 с = 240 кадров). Музыка обрывается в начале шота.

A (1–60): двор после боя. Командор и рыцари переводят дух. Колокол бьёт
двенадцать. Камера от Командора уходит вверх по башне яйца: красная луна
встала в зенит прямо над ней.
B (61–150): у выхода из прохода ворот Сэр Грей (в шлеме, с копьём)
оглядывается, гасит факел на стене и тянет рычаг.
C (151–200): со двора на проход: решётка с лязгом ползёт вверх, за ней
зелёные глаза орды. Зомби пролезают под прутьями.
D (201–240): лицо Командора: он обернулся на лязг и замер (брови вверх,
зрачки сужаются).
"""

import math
import random

import bpy

from mcfilm import blocks, particles, sfx

from shots import s4_common as S4
from shots import s5_common as S5

F0, F1 = 1, 240
T_B, T_C, T_D = 61, 151, 201
BELL0, BELL_STEP = 12, 17            # 12 ударов: 12, 29, … 199
T_LOOK = 70                          # Грей оглядывается
T_SNUFF = 100                        # гасит факел
T_PULL = 128                         # рука на рычаге; щёлк через 6 кадров
T_UP = 138                           # решётка пошла вверх
UP_DUR = 50
T_TURN = 160                         # Командор оборачивается на лязг
CMD = (1.2, -22.5)
TORCH_X = -5.15                      # факел на северной грани башни ворот (y -32)
GREY_TORCH = (-5.85, -31.25)
GREY_LEVER = (-4.2, -31.05)
G1 = (-2.6, -31.4)                   # край прохода (s5_160)


def _torch(Z):
    """Настенный факел (наклонён от стены, как в игре) + свет. Возвращает
    (горящий, погасший, свет)."""
    piv = bpy.data.objects.new("WallTorch", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = (TORCH_X, -31.97, Z + 1.3)
    piv.rotation_euler = (math.radians(-22.5), 0.0, 0.0)
    tw = blocks.World()
    tw.set((0, 0, 0), "torch")
    lit = tw.build("WallTorch_lit", frames=(F0, F1), sway=False, lights=False)
    lit.parent = piv
    lit.location = (-0.5, -0.5, 0.0)
    out = blocks.prop("WallTorch_out", "dark_oak_log", a=(7, 7, 0), b=(9, 9, 9))
    out.parent = piv
    out.location = (0.0, 0.0, 9 / 64)
    br = blocks.prop("WallTorch_bracket", "cobblestone", a=(6, 13, 3), b=(10, 16, 6))
    br.location = (TORCH_X, -31.97 + 1.5 / 32, Z + 1.3 + 4.5 / 32)
    ld = bpy.data.lights.new("WallTorch_light", "POINT")
    ld.color = blocks.LIGHT_COLORS["torch"]
    ld.shadow_soft_size = 0.12
    ld.use_soft_falloff = True
    ld.use_shadow = False
    if hasattr(ld, "cutoff_distance"):
        ld.use_custom_distance = True
        ld.cutoff_distance = 12.0
    lo = bpy.data.objects.new("WallTorch_light", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (TORCH_X, -31.62, Z + 1.9)
    return lit, out, lo


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5150)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0)], (F0, F1), seed=5151)

    # ---- колокол: 12 ударов (звук от колокола на восточной башне)
    bell = (S4.BELL[0], S4.BELL[1], Z + S4.BELL[2])
    for k in range(12):
        f = BELL0 + k * BELL_STEP
        sfx.at(f, "block/bell/bell_use01" if k % 2 == 0 else "block/bell/bell_use02", pos=bell,
               vol=1.3, pitch=0.82, var=0.02, reach=4.0)
        sfx.at(f + 2, "block/bell/resonate", pos=bell, vol=0.5, reach=4.0)

    # ---- решётка опущена (s5_060), рычаг внизу
    portc = S5.portcullis(Z)
    S5.portcullis_move(portc, T_UP, T_UP + UP_DUR, up=True)
    lev = S5.lever(Z, down=True)
    S5.lever_pull(lev, T_PULL + 2, down=False, dur=6)
    sfx.at(T_UP, "random/door_open", pos=(0.5, S5.PORTC_Y, Z + 3), vol=0.6, pitch=0.5)

    # ---- факел
    lit, out, light = _torch(Z)
    S5.key_visible(lit, T_SNUFF + 2, False)
    S5.key_visible(out, T_SNUFF + 2, True)
    light.data.energy = 40.0
    light.data.keyframe_insert("energy", frame=T_SNUFF)
    light.data.energy = 0.0
    light.data.keyframe_insert("energy", frame=T_SNUFF + 3)
    sfx.at(T_SNUFF + 2, "random/fizz", pos=(TORCH_X, -31.6, Z + 1.9), vol=0.55, pitch=1.4)
    particles.smoke("TorchSnuff", (TORCH_X, -31.62, Z + 1.93), (T_SNUFF + 2, T_SNUFF + 40),
                    rate=7.0, life=(24, 40), rise=0.7, drift=(0.05, 0.08),
                    size=(0.08, 0.3), spread=0.04, seed=5152)

    # ================= Командор =================
    cmd = S5.commander(loc=(CMD[0], CMD[1], Z), turn=180.0)
    cmd.pose(F0, "hold", extra={"chest": (6, 0, 0), "head": (6, 0, 0)})
    # переводит дух, потом поднимает голову на луну
    cmd.pose(BELL0 + 10, "hold", extra={"chest": (-4, 0, 0), "head": (-30, 4, 0)},
             easing="EASE_IN_OUT")
    cmd.pose(T_B + 20, "hold", extra={"chest": (-6, 0, 0), "head": (-34, 2, 0)})
    cmd.pose(T_TURN - 4, "hold", extra={"chest": (-2, 0, 0), "head": (-20, 0, 0)},
             easing="EASE_IN_OUT")
    # лязг цепей за спиной — резкий разворот к воротам (на юг)
    cmd.place(T_TURN, turn=180.0)
    cmd.place(T_TURN + 9, turn=360.0)
    cmd.pose(T_TURN + 9, "hold", extra={"chest": (2, 0, 0), "head": (-2, 0, 0),
                                        "arm_up.L": (-10, 0, 16)}, easing="EASE_OUT")
    cmd.pose(F1, "hold", extra={"chest": (0, 0, 0), "head": (-4, 0, 0),
                                "arm_up.L": (-12, 0, 18)})
    cmd.face(T_TURN + 6, brows=0.0, lids=0.1)
    cmd.face(T_TURN + 14, brows="up", lids=0.0, mouth=0.15)
    cmd.face(F1, brows="up", lids=0.0, mouth=0.2)
    for s in ("R", "L"):
        cmd.bone_scale(f"eye.{s}", T_TURN + 16, (1, 1, 1))
        cmd.bone_scale(f"eye.{s}", T_TURN + 22, (0.6, 0.6, 0.6))
    cmd.life(F0, T_TURN - 6, seed=5153, amount=0.2, blinks=True, gaze=False)
    cmd.finish()
    sfx.at(T_TURN + 2, "item/armor/equip_iron", obj=cmd.rig, vol=0.4)

    # ================= рыцари во дворе: стоят, смотрят на луну =================
    for i, (skin, x, y, tn) in enumerate((("knight_02", -3.6, -17.4, 168.0),
                                          ("knight_05", 5.6, -15.8, 196.0),
                                          ("knight_07", -0.6, -12.2, 176.0),
                                          ("knight_04", 3.4, -19.6, 150.0))):
        k = S5.knight(f"YardK{i}", skin, shield=(i % 2 == 0), loc=(x, y, Z), turn=tn)
        k.pose(F0, "hold", extra={"chest": (10, 0, 0), "head": (8, 0, 0)})
        t = BELL0 + 8 + i * 7
        k.pose(t, "hold", extra={"chest": (-4, 0, 0), "head": (-28 + i * 3, rnd.uniform(-8, 8), 0)},
               easing="EASE_IN_OUT")
        k.pose(T_TURN + 4 + i * 3, "hold", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
        k.place(T_TURN + 4 + i * 3, turn=tn)
        k.place(T_TURN + 16 + i * 3, turn=tn + (180.0 if tn >= 180 else -180.0))
        k.life(F0, F1, seed=5160 + i, amount=0.25, blinks=False, gaze=False)
        k.finish()

    # ================= Сэр Грей =================
    g = S5.grey(loc=(GREY_TORCH[0] - 0.9, -30.4, Z), frame=F0,
                turn=S5.anim.Anim.heading(0.9, -0.85))
    g.pose(F0, "hold")
    t = g.walk(T_B - 6, [(GREY_TORCH[0] - 0.9, -30.4, Z), (GREY_TORCH[0], GREY_TORCH[1], Z)],
               speed=1.2, hold_item=True)
    g.place(t + 1, turn=g._turn)
    g.place(t + 8, turn=0.0)                 # лицом к стене (на юг)
    g.pose(t + 8, "hold")
    # оглядывается: через плечо налево (во двор), направо
    g.pose(T_LOOK, "hold", extra={"head": (0, -62, 0), "chest": (0, -14, 0)}, easing="EASE_IN_OUT")
    g.pose(T_LOOK + 12, "hold", extra={"head": (0, -64, 0), "chest": (0, -14, 0)})
    g.pose(T_LOOK + 20, "hold", extra={"head": (0, 58, 0), "chest": (0, 10, 0)}, easing="EASE_IN_OUT")
    g.pose(T_LOOK + 26, "hold", extra={"head": (0, 60, 0), "chest": (0, 10, 0)})
    # левая рука к факелу (справа-сзади от него — он левее на стене)
    reach = {"arm_up.L": (-128, 0, 18), "arm_lo.L": (-12, 0, 0), "head": (-14, 8, 0),
             "chest": (0, 6, 0)}
    g.pose(T_SNUFF - 6, "hold", extra=reach, easing="EASE_IN_OUT")
    g.pose(T_SNUFF + 1, "hold", extra=dict(reach, **{"arm_up.L": (-134, 0, 16)}), easing="EASE_IN")
    g.pose(T_SNUFF + 12, "hold", extra={"arm_up.L": (-30, 0, 8), "arm_lo.L": (-30, 0, 0),
                                        "head": (0, 0, 0)}, easing="EASE_IN_OUT")
    # шаг к рычагу (вправо, на восток) и тянет
    t2 = g.walk(T_SNUFF + 14, [(GREY_TORCH[0], GREY_TORCH[1], Z),
                               (GREY_LEVER[0], GREY_LEVER[1], Z)], speed=1.1, hold_item=True)
    g.place(t2 + 1, turn=g._turn)
    g.place(t2 + 6, turn=0.0)
    grab = {"arm_up.L": (-100, 0, 20), "arm_lo.L": (-10, 0, 0), "chest": (6, -8, 0),
            "head": (12, -10, 0)}
    g.pose(T_PULL - 4, "hold", extra=grab, easing="EASE_IN_OUT")
    g.pose(T_PULL + 1, "hold", extra=grab)
    g.pose(T_PULL + 8, "hold", extra={"arm_up.L": (-86, 0, 18), "arm_lo.L": (-40, 0, 0),
                                      "chest": (-4, -8, 0), "head": (-2, -10, 0)},
           easing="EASE_OUT")
    g.pose(T_PULL + 22, "hold", extra={"arm_up.L": (-14, 0, 10), "head": (-6, -30, 0)},
           easing="EASE_IN_OUT")
    # отходит к краю прохода — смотреть, как идёт орда (s5_160 начинается отсюда)
    t3 = g.walk(T_PULL + 26, [(GREY_LEVER[0], GREY_LEVER[1], Z), (G1[0], G1[1], Z)], speed=1.0,
                hold_item=True)
    g.place(t3 + 1, turn=g._turn)
    g.place(t3 + 10, turn=34.0)
    g.pose(t3 + 10, "hold", extra={"head": (-4, -20, 0)}, easing="EASE_IN_OUT")
    g.pose(F1, "hold", extra={"head": (-4, -20, 0)})
    g.life(t + 10, F1, seed=5170, amount=0.2, blinks=False, gaze=False)
    g.finish()
    sfx.at(T_PULL + 1, "item/armor/equip_iron", obj=g.rig, vol=0.25)

    # ================= орда за решёткой =================
    clear = T_UP + int(UP_DUR * 0.45)            # прутья выше головы зомби
    for i in range(7):
        x = -1.0 + i * 0.5 + rnd.uniform(-0.1, 0.1)
        y = -38.4 - (i % 2) * 0.7 - rnd.uniform(0.0, 0.15)
        z = S5.V.zombie(f"ZG{i:02d}", (x, y, Z), 180.0, frame=F0, eyes_glow=4.0)
        z.pose(F0, S5.V.ZOMBIE_ARMS)
        S5.zombie_push(z, F0 + 2, clear - 4 + i, seed=5180 + i, sound_every=4, lean=0.8)
        f0 = clear + rnd.randint(-2, 6) + (i % 2) * 6
        dx = rnd.uniform(-0.3, 1.2)
        S5.V.shamble(z, f0, [(x, y, Z), (x + dx * 0.3, -34.0, Z), (x + dx, -29.0, Z)],
                     speed=rnd.uniform(1.15, 1.45))
        z.finish()

    # ================= камеры =================
    camA = S5.camera("CamA", 22)
    S5.look.camera_move(camA, [
        (F0, (3.4, -27.4, Z + 1.05), (1.4, -19.0, Z + 2.6), 22),
        (BELL0 + 10, (3.4, -27.4, Z + 1.05), (1.3, -18.0, Z + 3.4), 22),
        (T_B - 4, (3.1, -27.8, Z + 0.95), (0.2, 22.0, Z + 62.0), 17),
        (T_B - 1, (3.1, -27.8, Z + 0.95), (0.2, 22.0, Z + 63.0), 17),
    ], ease="EASE_IN_OUT", shake=0.006, seed=5150)
    camB = S5.camera("CamB", 30)
    S5.look.camera_move(camB, [
        (T_B, (-1.2, -30.95, Z + 1.75), (-5.6, -31.3, Z + 1.5), 34),
        (T_SNUFF + 10, (-1.25, -31.0, Z + 1.7), (-5.3, -31.4, Z + 1.6), 36),
        (T_C - 1, (-1.35, -31.05, Z + 1.6), (-4.0, -31.45, Z + 1.45), 38),
    ], ease="EASE_IN_OUT", shake=0.006, seed=5151)
    camC = S5.camera("CamC", 22)
    S5.look.camera_move(camC, [
        (T_C, (2.6, -27.0, Z + 1.0), (0.2, -38.0, Z + 2.2), 22),
        (T_D - 1, (2.4, -27.6, Z + 0.9), (0.2, -37.0, Z + 1.6), 24),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5152)
    S5.jolt(camC, T_UP + UP_DUR, amp=0.04, dur=10, seed=4)
    camD = S5.camera("CamD", 42)
    hd = (CMD[0], CMD[1], Z + 1.62)
    S5.look.camera_move(camD, [
        (T_D, (CMD[0] + 0.8, CMD[1] - 2.3, Z + 1.68), hd, 44),
        (F1, (CMD[0] + 0.7, CMD[1] - 1.95, Z + 1.68), hd, 50),
    ], ease="EASE_IN_OUT", shake=0.005, seed=5153)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    return dict(frames=(F0, F1))
