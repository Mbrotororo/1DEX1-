"""s5_160 · Предатель (10 с = 240 кадров). Музыка возвращается в конце (D).

A (1–44): из-за плеча Командора: за решёткой, поднятой до верха, в проход
течёт орда. Сэр Грей у выхода из прохода медленно оборачивается к нему.
B (45–110): лицо Грея: снимает шлем — бледное лицо в шрамах, красный глаз
загорается. Шлем падает к ногам.
C (111–180): снизу: Грей срывает с плеч плащ с гербом Ордена, держит его
на вытянутой руке, бросает в грязь и наступает, втаптывает каблуком.
D (181–240): Командор: брови сходятся, трезубец опускается в стойку, шаг
вперёд. (Дальше — бой: s5_170.)
"""

import math
import random

from mcfilm import sfx

from shots import s5_common as S5

F0, F1 = 1, 240
T_B, T_C, T_D = 45, 111, 181
T_TURN0, T_TURN1 = 10, 40           # Грей оборачивается
T_OFF0 = T_B + 4                    # рука к шлему
T_OFF = T_OFF0 + 18                 # шлем поднят
T_HDROP = T_OFF + 30                # шлем выпал из руки
T_GRAB = T_C + 4                    # рука к правому плечу (застёжка плаща)
T_RIP = T_GRAB + 10                 # рывок
T_CDROP = T_RIP + 22                # бросает
T_STEP = T_CDROP + 16               # наступает
CMD = (1.2, -22.5)
G1 = (-2.6, -31.4)                  # у края прохода
TO_CMD = math.atan2(CMD[0] - G1[0], -(CMD[1] - G1[1]))      # Anim.heading
DIR = ((CMD[0] - G1[0]) / math.hypot(CMD[0] - G1[0], CMD[1] - G1[1]),
       (CMD[1] - G1[1]) / math.hypot(CMD[0] - G1[0], CMD[1] - G1[1]))


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(5160)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0)], (F0, F1), seed=5161)
    portc = S5.portcullis(Z)
    portc.location.z = 5.0
    portc.keyframe_insert("location", index=2, frame=F0)
    S5.lever(Z, down=False)
    turn_g = math.degrees(TO_CMD)

    # ================= орда течёт в проход и во двор (на восток) =================
    for i in range(10):
        x = -0.5 + (i % 5) * 0.7 + rnd.uniform(-0.1, 0.1)
        y0 = -38.0 - (i // 5) * 1.6 - rnd.uniform(0, 0.6)
        f0 = F0 + i * 9 + rnd.randint(0, 5)
        pts = [(x, y0, Z), (x + rnd.uniform(-0.2, 0.3), -31.0, Z),
               (x + 3.0 + rnd.uniform(0, 1.5), -26.0, Z), (x + 6.5 + rnd.uniform(0, 2), -21.0, Z)]
        z = S5.V.zombie(f"ZS{i:02d}", pts[0], 180.0, frame=F0, eyes_glow=4.0)
        z.pose(F0, S5.V.ZOMBIE_ARMS)
        z.place(f0 - 1, pts[0], turn=180.0)
        S5.V.shamble(z, f0, pts, speed=rnd.uniform(1.2, 1.5))
        if i % 3 == 0:
            sfx.at(f0 + 20, "mob/zombie/say" + rnd.choice("123"), obj=z.rig, vol=0.4)
        z.finish()

    # ================= Сэр Грей =================
    g = S5.grey(loc=(G1[0], G1[1], Z), frame=F0, turn=34.0)
    g.pose(F0, "hold", extra={"head": (-4, -20, 0)})
    # медленно оборачивается к Командору (сначала голова, потом корпус)
    g.pose(T_TURN0, "hold", extra={"head": (-4, 30, 0), "chest": (0, 8, 0)}, easing="EASE_IN_OUT")
    g.place(T_TURN0 + 4, turn=34.0)
    g.place(T_TURN1, turn=turn_g)
    g.pose(T_TURN1, "hold", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    sfx.at(T_TURN0 + 8, "item/armor/equip_iron", obj=g.rig, vol=0.25)
    # снимает шлем левой рукой (как в s3_100)
    g.pose(T_OFF0, "hold", extra={"head": (6, 0, 0)})
    g.pose(T_OFF, "hold", extra={"arm_up.L": (-168, 0, -8), "arm_lo.L": (-24, 0, 0),
                                 "head": (8, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_OFF + 10, "hold", extra={"arm_up.L": (-178, 0, -6), "arm_lo.L": (-14, 0, 0),
                                      "head": (14, 0, 0)}, easing="EASE_OUT")
    g.pose(T_OFF + 26, "hold", extra={"arm_up.L": (-30, 0, 30), "arm_lo.L": (-30, 0, 0),
                                      "head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_HDROP - 2, "hold", extra={"arm_up.L": (-26, 0, 34), "arm_lo.L": (-24, 0, 0),
                                       "head": (-6, 0, 0)})
    g.pose(T_HDROP + 8, "hold", extra={"arm_up.L": (-6, 0, 10), "head": (-8, 0, 0)},
           easing="EASE_IN_OUT")
    g.face(T_OFF + 12, brows="angry", lids=0.25)
    # плащ: левая рука к правому плечу, рывок в сторону, держит на весу, бросает
    g.pose(T_GRAB, "hold", extra={"arm_up.L": (-92, 0, -58), "arm_lo.L": (-62, 0, 0),
                                  "chest": (4, 10, 0), "head": (6, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_RIP - 2, "hold", extra={"arm_up.L": (-96, 0, -62), "arm_lo.L": (-66, 0, 0),
                                     "chest": (6, 14, 0), "head": (8, 6, 0)})
    hold_out = {"arm_up.L": (-64, 0, 78), "arm_lo.L": (-8, 0, 0), "chest": (-4, -12, 0),
                "head": (-6, -8, 0)}
    g.pose(T_RIP + 4, "hold", extra=hold_out, easing="EASE_OUT")
    g.pose(T_CDROP - 1, "hold", extra=dict(hold_out, **{"arm_up.L": (-60, 0, 80),
                                                       "head": (-8, -4, 0)}))
    g.pose(T_CDROP + 8, "hold", extra={"arm_up.L": (-10, 0, 14), "head": (12, 0, 0)},
           easing="EASE_IN_OUT")
    # наступает на герб (правой ногой вперёд) и втаптывает
    step_to = (G1[0] + DIR[0] * 0.72, G1[1] + DIR[1] * 0.72, Z)
    t2 = g.walk(T_STEP, [(G1[0], G1[1], Z), step_to], speed=0.8, hold_item=True)
    g.place(t2 + 1, turn=turn_g)
    for k in range(3):
        f = t2 + 3 + k * 5
        g.place(f, turn=turn_g + (9 if k % 2 == 0 else -6))
        sfx.at(f, "step/cloth" + "1234"[k % 4], obj=g.rig, vol=0.7, pitch=0.8)
    g.place(t2 + 20, turn=turn_g)
    g.pose(t2 + 2, "hold", extra={"head": (16, 0, 0), "chest": (6, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(t2 + 18, "hold", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(F1 - 8, "guard", easing="EASE_IN_OUT")
    g.face(F1 - 10, brows="angry", lids=0.3, mouth=0.0)
    g.life(T_TURN1 + 4, T_OFF0 - 2, seed=5162, amount=0.2, blinks=False, gaze=False)
    g.finish()
    sfx.at(T_OFF + 6, "item/armor/equip_iron", obj=g.rig, vol=0.7)
    helm = S5.V.take_off(g.ch, g.helm, T_OFF + 8)
    S5.V.eyes_glow(g.ch, T_OFF + 14, strength=6.0, start=0.0, dur=16)
    side = (-DIR[1], DIR[0])                           # его левая сторона
    S5.drop_item(helm, T_HDROP, (G1[0] + side[0] * 0.45 + DIR[0] * 0.2,
                                 G1[1] + side[1] * 0.45 + DIR[1] * 0.2, Z + 0.28),
                 rot=(0.0, 84.0, turn_g + 20.0), fall=9, sound="item/armor/equip_iron", vol=0.6)
    sfx.at(T_HDROP + 9, "random/anvil_land", pos=(G1[0], G1[1], Z), vol=0.18, pitch=1.7)
    land = (G1[0] + DIR[0] * 0.42, G1[1] + DIR[1] * 0.42, Z + 0.02)
    S5.cape_tear(g, g.cape, T_RIP, T_CDROP, land, side="L",
                 yaw=-math.degrees(math.atan2(DIR[0], DIR[1])), fall=9)

    # ================= Командор =================
    cmd = S5.commander(loc=(CMD[0], CMD[1], Z), turn=360.0)
    cmd.pose(F0, "hold", extra={"head": (-4, 0, 0), "arm_up.L": (-12, 0, 18)})
    cmd.face(F0, brows="up", lids=0.0, mouth=0.2)
    for s in ("R", "L"):
        cmd.bone_scale(f"eye.{s}", F0, (0.6, 0.6, 0.6))
        cmd.bone_scale(f"eye.{s}", T_D + 6, (0.6, 0.6, 0.6))
        cmd.bone_scale(f"eye.{s}", T_D + 14, (1, 1, 1))
    cmd.face(T_D + 6, brows="up", lids=0.0, mouth=0.1)
    cmd.face(T_D + 14, brows="angry", lids=0.3, mouth=0.0)
    cmd.pose(T_D + 10, "hold", extra={"head": (-2, 0, 0), "chest": (4, 0, 0)}, easing="EASE_IN_OUT")
    cmd.pose(T_D + 24, "guard", easing="EASE_OUT")
    sfx.at(T_D + 22, "item/trident/riptide1", obj=cmd.rig, vol=0.35, pitch=1.2)
    sfx.at(T_D + 20, "item/armor/equip_iron", obj=cmd.rig, vol=0.4)
    to_g = math.degrees(math.atan2(G1[0] - CMD[0], -(G1[1] - CMD[1])))
    cmd.place(T_D + 12, turn=360.0)
    cmd.place(T_D + 22, turn=360.0 + ((to_g - 360.0 + 180) % 360 - 180))
    tc = cmd.walk(T_D + 30, [(CMD[0], CMD[1], Z), (CMD[0] - DIR[0] * 1.3, CMD[1] - DIR[1] * 1.3, Z)],
                  speed=1.6, hold_item=True)
    cmd.pose(tc + 2, "guard", easing="EASE_OUT")
    cmd.life(F0, T_D + 8, seed=5163, amount=0.15, blinks=False, gaze=False)
    cmd.finish()

    # ================= рыцари у восточной части двора встречают орду =================
    for i, (skin, x, y) in enumerate((("knight_05", 7.6, -20.0), ("knight_02", 6.0, -18.6),
                                      ("knight_07", 9.2, -19.0))):
        k = S5.knight(f"YardK{i}", skin, shield=(i != 1), loc=(x, y, Z), turn=-22.0 - 8 * i)
        k.pose(F0, "guard")
        for n in range(4):
            fb = 30 + i * 11 + n * 48 + rnd.randint(0, 8)
            k.swing(fb, "mc" if n % 2 else "thrust", base="guard", speed=1.1)
            k.pose(fb + 16, "guard")
        k.life(F0, F1, seed=5164 + i, amount=0.25, blinks=False)
        k.finish()

    # ================= камеры =================
    head_g = (G1[0], G1[1], Z + 1.55)
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        # Командор — у правого края (плечо), Грей — в центре, не за его головой
        (F0, (0.4, -20.2, Z + 1.95), (-1.8, -31.4, Z + 1.3), 32),
        (T_B - 1, (0.3, -20.4, Z + 1.95), (-2.3, -31.4, Z + 1.4), 36),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5160)
    camB = S5.camera("CamB", 38)
    S5.look.camera_move(camB, [
        (T_B, (-2.45, -29.25, Z + 1.62), head_g, 36),
        (T_OFF + 20, (-2.47, -29.45, Z + 1.62), head_g, 42),
        (T_C - 1, (-2.48, -29.5, Z + 1.6), (G1[0], G1[1], Z + 1.3), 34),
    ], ease="EASE_IN_OUT", shake=0.006, seed=5161)
    camC = S5.camera("CamC", 24)
    S5.look.camera_move(camC, [
        # выше и восточнее: столб с фонарём и цветы у его подножия не лезут в кадр
        (T_C, (-0.7, -28.0, Z + 0.95), (G1[0] + 0.4, G1[1] + 0.2, Z + 1.0), 30),
        (T_CDROP + 6, (-0.75, -28.2, Z + 0.9), (G1[0] + 0.45, G1[1] + 0.5, Z + 0.45), 30),
        (T_D - 1, (-0.8, -28.3, Z + 0.85), (G1[0] + 0.5, G1[1] + 0.6, Z + 0.7), 32),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5162)
    camD = S5.camera("CamD", 44)
    hd = (CMD[0], CMD[1], Z + 1.62)
    S5.look.camera_move(camD, [
        (T_D, (CMD[0] - 0.55, CMD[1] - 2.2, Z + 1.66), hd, 44),
        (T_D + 28, (CMD[0] - 0.6, CMD[1] - 2.4, Z + 1.6), hd, 40),
        (F1, (CMD[0] - DIR[0] * 1.3 - 0.75, CMD[1] - DIR[1] * 1.3 - 2.6, Z + 1.55),
         (CMD[0] - DIR[0] * 1.3, CMD[1] - DIR[1] * 1.3, Z + 1.4), 32),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5163)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    return dict(frames=(F0, F1))
