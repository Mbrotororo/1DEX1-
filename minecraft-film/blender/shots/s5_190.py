"""s5_190 · Командор против Херобрина (20 с = 480 кадров). Коротко и жёстко.

A (1–44): сбоку (как конец s5_180): клинки скрещены. Херобрин отталкивает
Командора, тот колет — Херобрин спиной уходит в воронку, она схлопывается.
B (45–110): из-за правого плеча Командора: тишина, он озирается — слева
раскрывается второй портал, оттуда выпад красным мечом. Блок, ответ, блок,
удар сверху, блок — и Херобрин снова отступает в портал.
C (111–175): снизу, с севера: Командор один. Над ним в воздухе открывается
портал — он поднимает голову. Херобрин падает сверху, меч над головой, —
ЛЕДЯНОЙ ТРЕЗУБЕЦ ЛОМАЕТСЯ: наконечник с зубцами улетает, ледяные осколки.
D (176–200): крупно: Командор смотрит на обломок древка в руке.
E (201–300): общий: удар ногой — Командор летит через двор и разносит
телегу в щепки. Лежит, приподнимается.
F (301–380): из-за плеча Агента: тот выходит из тени ворот, вскидывает
арбалет — цепь со свистом обматывает Командора; рывок — Командор лицом в
землю, руки прижаты.
G (381–480): сверху, общий: Агент держит цепь, Грей поднимается с колена,
рыцари вдалеке замирают. Херобрин, не оглядываясь, идёт к башне яйца и
поднимает глаза на неё — на красную луну.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, debris, particles, sfx

from shots import s5_common as S5
from shots.s5_170 import C5, G4, U, ARMS, _heading, _near, lying_props

F0, F1 = 1, 480
T_B, T_C, T_D, T_E, T_F, T_G = 45, 111, 176, 201, 301, 381
# A
T_SHOVE = 6
T_THR = 14
T_BACK = 20                         # Херобрин отскакивает в воронку
T_GONE = 30
# B
T_P2 = 50
T_OUT2 = 60
T_SLASH2 = 66
T_CTR = 80
T_CHOP2 = 90
T_BACK2 = 100
T_GONE2 = 109
# C
T_P3 = 126
T_LOOKUP = 128
T_DROP = 136
T_LAND = 145
T_BREAK = 146
# E
T_KICK = 214
T_SIT = 276
# F
T_SHOOT = 320
T_HIT = 326
T_YANK = 342
# G
T_GREY = 384
T_SEE = 392
T_WALK = 404

C1 = (C5[0] - U[0] * 0.3, C5[1] - U[1] * 0.3)      # Командора оттолкнули
H1 = (C5[0] + U[0] * 1.3, C5[1] + U[1] * 1.3)      # Херобрин в конце s5_180
PORTAL1 = (C5[0] + U[0] * 2.4, C5[1] + U[1] * 2.4)
P2 = (C1[0] - 2.3, C1[1] + 0.2)                    # второй портал — на западе
H2 = (C1[0] - 1.2, C1[1] + 0.1)
H3 = (C1[0] - 0.95, C1[1])                         # куда падает сверху
H3K = (C1[0] - 0.62, C1[1])                        # шаг к удару ногой
C2 = (C1[0] + 0.25, C1[1])                         # отшатнулся после слома
FLY = 5.2                                          # насколько отлетает
CART = (3, -29)                                    # клетка запад-юг телеги
A0, A1 = (0.6, -34.4), (1.0, -31.6)                # Агент: из прохода ворот
LIFT_END = {"arm_up.R": (-118, 0, -10), "arm_lo.R": (-30, 0, 0), "chest": (16, 4, 0),
            "head": (-8, 0, 0), "arm_up.L": (-96, 0, -20), "arm_lo.L": (-40, 0, 0)}
HB_BLOCK = {"arm_up.R": (-120, 0, 30), "arm_lo.R": (-40, 0, 0), "chest": (-4, 6, 0),
            "head": (-10, 0, 0), "arm_up.L": (-100, 0, -24), "arm_lo.L": (-50, 0, 0)}
PARRY = {"arm_up.R": (-64, 0, 34), "arm_lo.R": (-52, 0, 0), "chest": (6, 22, 0),
         "head": (-4, -12, 0)}
HIGH = {"arm_up.R": (-158, 0, 30), "arm_lo.R": (-26, 0, 0), "chest": (-8, 6, 0),
        "head": (-26, 0, 0), "arm_up.L": (-150, 0, -24), "arm_lo.L": (-30, 0, 0)}
PINNED = {"arm_up.R": (-4, 0, -2), "arm_lo.R": (-6, 0, 0),
          "arm_up.L": (-4, 0, 2), "arm_lo.L": (-6, 0, 0)}


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z = env["Z"]
    sc = S5.bpy.context.scene
    rnd = random.Random(5190)
    portc = S5.portcullis(Z)
    portc.location.z = 5.0
    portc.keyframe_insert("location", index=2, frame=F0)
    S5.lever(Z, down=False)

    # ---------- телега (отдельным объектом: её разнесёт) ----------
    cx, cy = CART
    cells = []
    for i in range(4):
        for j in (1, 2):
            cells.append(((j, i, 1), "spruce_slab", None))
    for i in (0, 3):
        for j in (0, 3):
            cells.append(((j, i, 0), "dark_oak_log", "x"))
    cells += [((1, 1, 2), "hay_block", None), ((2, 2, 2), "barrel", None),
              ((1, 2, 2), "hay_block", None)]
    cart = S5.prop_world("CartProp", cells, (cx, cy, Z), frames=(F0, F1))

    # ---------- порталы ----------
    S5.portal("Vortex", (PORTAL1[0], PORTAL1[1], Z + 1.45), _heading(PORTAL1, C5), -40,
              f_close=T_GONE + 2, radius=1.4, depth=1.6, spin=0.4, seed=5191, sound=False)
    sfx.at(T_GONE + 2, "portal/travel", pos=(PORTAL1[0], PORTAL1[1], Z + 1.4), vol=0.4,
           pitch=1.5, dur=1.2)
    S5.portal("Vortex2", (P2[0], P2[1], Z + 1.35), 90.0, T_P2, f_close=T_GONE2 + 1,
              radius=1.1, depth=1.3, spin=0.5, seed=5192)
    S5.portal("Vortex3", (H3[0], H3[1], Z + 4.3), 0.0, T_P3, f_close=T_LAND + 8,
              radius=1.05, depth=1.2, spin=0.55, seed=5193, pitch=90.0)

    # ---------- рыцари вдалеке добивают зомби ----------
    knights = []
    for i, (skin, x, y) in enumerate((("knight_05", 8.6, -20.0), ("knight_02", 7.0, -18.6),
                                      ("knight_07", 10.2, -19.0))):
        k = S5.knight(f"YardK{i}", skin, shield=(i != 1), loc=(x, y, Z), turn=-22.0 - 8 * i)
        k.pose(F0, "guard")
        zx, zy = x + 0.45, y + 1.15
        z = S5.V.zombie(f"YZ{i}", (zx, zy, Z), _heading((zx, zy), (x, y)), frame=F0,
                        eyes_glow=4.0)
        z.pose(F0, S5.V.ZOMBIE_ARMS)
        S5.zombie_push(z, F0, 150 + 70 * i, seed=5194 + i)
        for n in range(6):
            fb = 14 + i * 11 + n * 34 + rnd.randint(0, 6)
            if fb > 150 + 70 * i - 18:
                break
            k.swing(fb, "mc" if n % 2 else "thrust", base="guard", speed=1.1)
            k.pose(fb + 14, "guard")
        S5.mob_die(z, 150 + 70 * i, side=1 if i % 2 else -1)
        z.finish()
        k.pose(T_SEE - 4, "guard")
        look = _heading((x, y), (4.2, -28.4))
        k.place(T_SEE, turn=-22.0 - 8 * i)
        k.place(T_SEE + 14, turn=_near(-22.0 - 8 * i, look))
        k.pose(T_SEE + 14, "hold", extra={"head": (6, 0, 0)}, easing="EASE_IN_OUT")
        k.face(T_SEE + 10, brows="up", lids=0.0, mouth=0.3)
        k.life(F0, F1, seed=5197 + i, amount=0.25, blinks=True, gaze=False)
        k.finish()
        knights.append(k)

    # ================= Грей =================
    g = S5.grey(loc=(G4[0], G4[1], Z), frame=F0, turn=_heading(G4, C5), helmet=False,
                cape=False, shield=True)
    clutch = {"arm_up.R": (-62, 0, 52), "arm_lo.R": (-84, 0, 0), "chest": (2, 8, 0),
              "head": (-26, 0, 0), "arm_up.L": (-6, 0, 10), "arm_lo.L": (-8, 0, 0)}
    g.pose(F0, "kneel", extra=clutch)
    g.face(F0, brows="one_up", lids=0.3, mouth=0.1)
    g.pose(T_C, "kneel", extra=dict(clutch, head=(-8, 0, 0)), easing="EASE_IN_OUT")
    g.place(T_E, turn=_heading(G4, C5))
    g.place(T_E + 30, turn=_near(_heading(G4, C5), _heading(G4, (4.2, -28.1))))
    g.pose(T_GREY - 4, "kneel", extra=dict(clutch, head=(0, 0, 0)))
    g.pose(T_GREY + 16, "hold", extra=dict(clutch, head=(-4, 0, 0), chest=(4, 6, 0)),
           easing="EASE_IN_OUT")
    sfx.at(T_GREY + 10, "item/armor/equip_iron", obj=g.rig, vol=0.4)
    g.face(T_GREY + 24, brows="one_up", lids=0.35, mouth=0.15)
    g.life(F0, F1, seed=5198, amount=0.12, blinks=False, gaze=False)
    g.finish()
    lying_props(Z, g, F0)
    S5.V.eyes_glow(g.ch, F0, strength=6.0, start=6.0, dur=1)

    # ================= Командор =================
    to_h = _heading(C5, H1)
    WEST = _near(to_h, 270.0)
    cmd = S5.commander(loc=(C5[0], C5[1], Z), turn=to_h)
    tri = cmd.weapon
    cmd.pose(F0, "hold", extra=LIFT_END)
    cmd.face(F0, brows="angry", lids=0.35, mouth=0.1)
    # оттолкнули
    cmd.place(T_SHOVE, (C5[0], C5[1], Z), turn=to_h)
    cmd.place(T_SHOVE + 6, (C1[0], C1[1], Z), turn=to_h)
    cmd.pose(T_SHOVE + 5, "guard", extra={"chest": (-10, 0, 0), "head": (-8, 0, 0)},
             easing="EASE_OUT")
    sfx.at(T_SHOVE + 2, "entity/player/attack/knockback1", obj=cmd.rig, vol=0.6)
    cmd.swing(T_THR, "thrust", base="guard", speed=1.4)
    cmd.pose(T_THR + 14, "guard")
    # озирается
    cmd.pose(T_B + 2, "guard", extra={"head": (0, 30, 0)}, easing="EASE_IN_OUT")
    cmd.pose(T_B + 10, "guard", extra={"head": (0, -34, 0)}, easing="EASE_IN_OUT")
    cmd.place(T_P2, turn=to_h)
    cmd.place(T_P2 + 10, turn=WEST)
    cmd.pose(T_P2 + 10, "guard", extra={"head": (0, 0, 0)}, easing="EASE_IN_OUT")
    cmd.face(T_P2 + 2, brows="up", lids=0.0, mouth=0.0)
    cmd.face(T_P2 + 10, brows="angry", lids=0.3, mouth=0.0)
    # блок — ответ — блок сверху
    cmd.pose(T_SLASH2 + 3, "guard", extra=PARRY, easing="EASE_OUT")
    cmd.pose(T_SLASH2 + 10, "guard", easing="EASE_IN_OUT")
    cmd.swing(T_CTR, "thrust", base="guard", speed=1.5)
    cmd.pose(T_CHOP2 + 3, "guard", extra=HIGH, easing="EASE_OUT")
    cmd.pose(T_CHOP2 + 8, "guard", extra=dict(HIGH, chest=(4, 6, 0)), easing="EASE_IN_OUT")
    cmd.pose(T_BACK2 + 4, "guard", easing="EASE_IN_OUT")
    # один: поворачивается туда-сюда
    cmd.place(T_C + 2, turn=WEST)
    cmd.place(T_C + 9, turn=WEST - 28)
    cmd.place(T_C + 17, turn=WEST + 22)
    cmd.place(T_P3 + 2, turn=WEST)
    cmd.pose(T_C + 9, "guard", extra={"head": (0, -16, 0)}, easing="EASE_IN_OUT")
    cmd.pose(T_C + 17, "guard", extra={"head": (0, 14, 0)}, easing="EASE_IN_OUT")
    cmd.pose(T_LOOKUP, "guard", easing="EASE_IN_OUT")
    cmd.pose(T_LOOKUP + 5, "guard", extra={"head": (-42, 0, 0), "chest": (-8, 0, 0)},
             easing="EASE_OUT")
    cmd.face(T_LOOKUP + 2, brows="up", lids=0.0, mouth=0.25)
    # трезубец над головой — и удар ломает его
    cmd.pose(T_DROP + 4, "guard", extra=dict(HIGH, head=(-36, 0, 0)), easing="EASE_OUT")
    cmd.pose(T_BREAK, "guard", extra=dict(HIGH, head=(-30, 0, 0)))
    cmd.place(T_BREAK, (C1[0], C1[1], Z), turn=WEST)
    cmd.place(T_BREAK + 6, (C2[0], C2[1], Z), turn=WEST)
    recoil = {"arm_up.R": (-96, 0, 20), "arm_lo.R": (-30, 0, 0), "chest": (-14, -6, 0),
              "head": (-10, 8, 0), "arm_up.L": (-70, 0, -10), "arm_lo.L": (-20, 0, 0)}
    cmd.pose(T_BREAK + 5, "guard", extra=recoil, easing="EASE_OUT")
    # смотрит на обломок
    stare = {"arm_up.R": (-58, 0, -14), "arm_lo.R": (-74, 0, 0), "chest": (6, 0, 0),
             "head": (22, -14, 0), "arm_up.L": (-14, 0, 10), "arm_lo.L": (-10, 0, 0)}
    cmd.pose(T_BREAK + 18, "guard", extra=stare, easing="EASE_IN_OUT")
    cmd.pose(T_E + 6, "guard", extra=dict(stare, head=(18, -10, 0)))
    cmd.face(T_BREAK + 4, brows="up", lids=0.0, mouth=0.5)
    cmd.face(T_BREAK + 30, brows="sad", lids=0.2, mouth=0.25)
    # поднимает взгляд — и получает ногой в грудь
    cmd.pose(T_KICK - 4, "guard", extra=dict(stare, head=(-4, 0, 0)), easing="EASE_IN_OUT")
    cmd.face(T_KICK - 4, brows="up", lids=0.0, mouth=0.1)
    cmd._loc = (C2[0], C2[1], Z)
    cmd._turn = WEST
    f_lie = cmd.fall_back(T_KICK, dist=FLY, dur=16, height=0.9)
    cmd._free.append((T_KICK, F1))
    cmd.face(T_KICK + 1, brows="sad", lids=0.7, mouth=0.7)
    x_land = C2[0] + FLY
    t_crash = (cx - C2[0]) / FLY
    f_crash = T_KICK + round(16 * t_crash)
    # лежит, поднимает голову, садится
    cmd.pose(f_lie + 20, "sprawl", extra={"head": (-28, 0, 0)}, easing="EASE_IN_OUT")
    cmd.face(f_lie + 10, brows="sad", lids=0.5, mouth=0.3)
    L = 12 * S5.PX
    sx = x_land + L                                    # таз на месте, ноги — к нему
    cmd.tilt(T_SIT - 12, x=anim.LIE)
    cmd.place(T_SIT - 12, (x_land, C2[1], Z + 0.12))
    cmd.tilt(T_SIT, x=0.0)
    cmd.place(T_SIT, (sx, C2[1], Z))
    cmd.pose(T_SIT, "sit_ground", extra={"chest": (12, 0, 0), "head": (6, 0, 0)},
             easing="EASE_IN_OUT")
    cmd.pose(T_SIT + 20, "sit_ground", extra={"chest": (16, 0, 0), "head": (-6, 10, 0)},
             easing="EASE_IN_OUT")
    cmd.face(T_SIT + 4, brows="angry", lids=0.4, mouth=0.2)
    # цепь: руки прижаты к бокам
    cmd.pose(T_HIT, "sit_ground", extra={"chest": (16, 0, 0), "head": (-6, 10, 0)})
    cmd.pose(T_HIT + 3, "sit_ground", extra=dict(PINNED, chest=(6, 0, 0), head=(-10, -6, 0)),
             easing="EASE_OUT")
    cmd.face(T_HIT + 1, brows="up", lids=0.0, mouth=0.6)
    # рывок: лицом в землю, проволокло к Агенту
    d = Vector((A1[0] - sx, A1[1] - C2[1])).normalized()
    to_a = _near(WEST, _heading((sx, C2[1]), A1))
    pull_end = (sx + d.x * 0.8, C2[1] + d.y * 0.8)
    cmd.place(T_YANK, (sx, C2[1], Z), turn=WEST)
    cmd.tilt(T_YANK, x=0.0)
    cmd.place(T_YANK + 5, (sx + d.x * 0.3, C2[1] + d.y * 0.3, Z + 0.05), turn=to_a)
    cmd.tilt(T_YANK + 5, x=36.0)
    cmd.pose(T_YANK + 5, "kneel", extra=dict(PINNED, chest=(20, 0, 0), head=(-20, 0, 0)),
             easing="EASE_OUT")
    cmd.place(T_YANK + 11, (pull_end[0], pull_end[1], Z + 0.13), turn=to_a)
    cmd.tilt(T_YANK + 11, x=-anim.LIE)
    cmd.pose(T_YANK + 11, "stand", extra=dict(PINNED, head=(-34, 0, 0)), easing="EASE_IN")
    cmd.tilt(T_YANK + 14, x=-anim.LIE - 4)
    cmd.tilt(T_YANK + 17, x=-anim.LIE)
    sfx.mark(cmd.rig, T_YANK + 11, "fall")
    # бьётся в цепях
    for k, f in enumerate(range(T_YANK + 24, F1 - 10, 22)):
        s = 1 if k % 2 else -1
        cmd.pose(f, "stand", extra=dict(PINNED, head=(-34, 14 * s, 0), chest=(0, 6 * s, 0),
                                        **{"leg_up.R": (14 * s, 0, 0), "leg_up.L": (-14 * s, 0, 0)}),
                 easing="EASE_IN_OUT")
        if k % 2 == 0:
            sfx.at(f + 2, f"block/chain/step{1 + k % 6}", obj=cmd.rig, vol=0.5)
    cmd.face(T_YANK + 12, brows="angry", lids=0.5, mouth=0.4)
    cmd.face(T_G + 20, brows="angry", lids=0.4, mouth=0.0)
    cmd.life(F0, T_KICK, seed=5199, amount=0.12, blinks=True, gaze=False)
    cmd.finish()
    sfx.at(f_crash, "random/break", pos=(cx + 1.0, cy + 1.5, Z + 0.8), vol=1.0, pitch=0.7)
    sfx.at(f_crash, "dig/wood2", pos=(cx + 1.0, cy + 1.5, Z + 0.8), vol=1.0)
    sfx.at(f_crash + 1, "dig/wood4", pos=(cx + 1.0, cy + 1.5, Z + 0.8), vol=0.8, pitch=0.8)
    sfx.at(f_crash + 2, "damage/hit3", obj=cmd.rig, vol=0.8)
    sfx.at(T_KICK, "entity/player/attack/knockback1", obj=cmd.rig, vol=1.0)
    sfx.at(T_KICK, "damage/hit1", obj=cmd.rig, vol=0.9)

    # ================= Херобрин =================
    to_c = _heading(H1, C5)
    hb = S5.villain("herobrine", loc=(H1[0], H1[1], Z), turn=to_c, frame=F0)
    hb.pose(F0, "hold", extra=HB_BLOCK)
    hb.face(F0, brows="angry", lids=0.3)
    hb.pose(T_SHOVE, "hold", extra=HB_BLOCK)
    hb.pose(T_SHOVE + 3, "hold", extra=dict(HB_BLOCK, chest=(14, 4, 0)), easing="EASE_OUT")
    hb.pose(T_THR + 2, "hold", extra={"head": (-4, 0, 0), "arm_up.R": (-30, 0, -8)},
            easing="EASE_IN_OUT")
    back1 = (H1[0] + U[0] * 0.95, H1[1] + U[1] * 0.95)
    hb.place(T_BACK, turn=to_c)
    S5.side_hop(hb, T_BACK, (back1[0], back1[1], Z), height=0.18, n_air=8)
    S5.hide_from(hb, T_GONE)
    particles.burst("HbIn1", (back1[0], back1[1], Z + 1.2), T_GONE, kind="portal", count=16,
                    speed=(1.0, 3.0), life=(12, 22), size=(0.1, 0.04), gravity=0.0, seed=5201)
    # второй выход — с запада
    p2m = (P2[0] + 0.15, P2[1])
    hb.place(T_OUT2 - 1, (p2m[0], p2m[1], Z), turn=90.0)
    hb.pose(T_OUT2 - 1, "hold", extra={"head": (6, 0, 0)})
    S5.show_from(hb, T_OUT2)
    t = hb.walk(T_OUT2, [(p2m[0], p2m[1], Z), (H2[0], H2[1], Z)], speed=2.4, hold_item=True)
    hb.place(t + 1, turn=90.0)
    hb.swing(T_SLASH2, "slash", base="hold", speed=1.2)
    hb.pose(T_SLASH2 + 12, "hold", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_CTR + 4, "hold", extra=HB_BLOCK, easing="EASE_OUT")
    hb.pose(T_CTR + 12, "hold", easing="EASE_IN_OUT")
    hb.swing(T_CHOP2 - 4, "chop", base="hold", speed=1.3)
    hb.pose(T_CHOP2 + 12, "hold", easing="EASE_IN_OUT")
    hb._loc = (H2[0], H2[1], Z)
    hb._turn = 90.0
    S5.side_hop(hb, T_BACK2, (p2m[0] - 0.4, p2m[1], Z), height=0.18, n_air=8)
    S5.hide_from(hb, T_GONE2)
    particles.burst("HbIn2", (p2m[0] - 0.4, p2m[1], Z + 1.2), T_GONE2, kind="portal", count=16,
                    speed=(1.0, 3.0), life=(12, 22), size=(0.1, 0.04), gravity=0.0, seed=5202)
    sfx.at(T_GONE2, "portal/travel", pos=(P2[0], P2[1], Z + 1.3), vol=0.35, pitch=1.6, dur=1.2)
    # сверху: падает из воронки с мечом над головой
    over = {"arm_up.R": (-168, 0, 14), "arm_lo.R": (-18, 0, 0), "arm_up.L": (-160, 0, -14),
            "arm_lo.L": (-24, 0, 0), "chest": (-10, 0, 0), "head": (-6, 0, 0),
            "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-8, 0, 0),
            "leg_lo.L": (20, 0, 0)}
    hb.place(T_DROP - 1, (H3[0], H3[1], Z + 3.1), turn=90.0)
    hb.pose(T_DROP - 1, "hold", extra=over)
    S5.show_from(hb, T_DROP)
    for k in range(T_LAND - T_DROP + 1):
        tt = k / (T_LAND - T_DROP)
        hb.place(T_DROP + k, (H3[0], H3[1], Z + 3.1 * (1 - tt * tt)), turn=90.0, interp="LINEAR")
    hb._free.append((T_DROP - 1, T_LAND))
    hb._loc = (H3[0], H3[1], Z)
    f_sw = hb.swing(T_BREAK - 7, "chop", base=dict(anim.POSES["hold"], **over), speed=1.3)
    land = dict(anim.POSES["crouch"], **{"arm_up.R": (-60, 0, 10), "arm_lo.R": (-10, 0, 0),
                                         "head": (-14, 0, 0), "chest": (30, 0, 0)})
    hb.pose(T_LAND + 2, land, easing="EASE_OUT")
    hb.pose(max(f_sw, T_LAND + 4), land)              # конец взмаха — уже присел
    sfx.mark(hb.rig, T_LAND, "land", amp=0.9)
    hb.pose(T_BREAK + 14, land)
    hb.pose(T_BREAK + 30, "hold", extra={"head": (-6, 8, 0)}, easing="EASE_IN_OUT")
    hb.face(T_DROP, brows="angry", lids=0.2)
    # шаг — и ногой в грудь
    t = hb.walk(T_KICK - 16, [(H3[0], H3[1], Z), (H3K[0], H3K[1], Z)], speed=0.9,
                hold_item=True)
    hb.place(t + 1, turn=90.0)
    wind = {"leg_up.R": (-58, 0, 0), "leg_lo.R": (84, 0, 0), "chest": (-6, 0, 0),
            "arm_up.L": (-40, 0, 26), "head": (4, 0, 0)}
    kick = {"leg_up.R": (-98, 0, 0), "leg_lo.R": (4, 0, 0), "chest": (-22, 0, 0),
            "arm_up.R": (-24, 0, -30), "arm_up.L": (-60, 0, 40), "arm_lo.L": (-20, 0, 0),
            "head": (14, 0, 0)}
    hb.pose(T_KICK - 4, "hold", extra=wind, easing="EASE_IN_OUT")
    hb.pose(T_KICK, "hold", extra=kick, easing="EASE_OUT")
    hb.pose(T_KICK + 5, "hold", extra=kick)
    hb.pose(T_KICK + 14, "hold", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    hb._free.append((T_KICK - 4, T_KICK + 12))
    # смотрит; кивает Агенту
    hb.place(T_SHOOT - 30, turn=90.0)
    to_ag = _near(90.0, _heading(H3K, A1))
    hb.pose(T_SHOOT - 24, "hold", extra={"head": (6, 40, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_HIT + 10, "hold", extra={"head": (16, 40, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_HIT + 18, "hold", extra={"head": (4, 40, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_HIT + 30, "hold", extra={"head": (0, 0, 0)}, easing="EASE_IN_OUT")
    # уходит к башне яйца
    path = [(H3K[0], H3K[1], Z), (-1.6, -25.0, Z), (-1.0, -21.5, Z), (-0.6, -19.0, Z)]
    t = hb.walk(T_WALK, path, speed=1.2, hold_item=True)
    hb.pose(t + 4, "hold", extra={"head": (-34, 0, 0)}, easing="EASE_IN_OUT")
    hb.life(F0, F1, seed=5203, amount=0.1, blinks=False, gaze=False)
    hb.finish()
    _ = to_ag

    # ================= Агент =================
    to_cm = _heading(A1, (sx, C2[1]))
    ag = S5.villain("agent", loc=(A0[0], A0[1], Z), turn=180.0, frame=F0)
    ag.pose(F0, "hold")
    t = ag.walk(T_SIT - 4, [(A0[0], A0[1], Z), (A1[0], A1[1], Z)], speed=1.3, hold_item=True)
    ag.place(t + 1, turn=180.0)
    ag.place(t + 8, turn=_near(180.0, to_cm))
    aim = {"arm_up.R": (-90, 0, -4), "arm_lo.R": (-4, 0, 0), "arm_up.L": (-86, 0, 34),
           "arm_lo.L": (-26, 0, 0), "head": (4, -6, 0), "chest": (0, -6, 0)}
    ag.pose(T_SHOOT - 8, "hold", extra=aim, easing="EASE_IN_OUT")
    ag.pose(T_SHOOT, "hold", extra=aim)
    ag.pose(T_SHOOT + 3, "hold", extra=dict(aim, **{"arm_up.R": (-104, 0, -4),
                                                   "chest": (-6, -6, 0)}), easing="EASE_OUT")
    ag.pose(T_HIT + 6, "hold", extra=aim, easing="EASE_IN_OUT")
    pull = {"arm_up.R": (-40, 0, -10), "arm_lo.R": (-80, 0, 0), "arm_up.L": (-50, 0, 30),
            "arm_lo.L": (-70, 0, 0), "chest": (-18, -10, 0), "head": (6, -4, 0),
            "leg_up.R": (-20, 0, 0), "leg_up.L": (16, 0, 0)}
    ag.pose(T_YANK - 3, "hold", extra=aim)
    ag.pose(T_YANK + 4, "hold", extra=pull, easing="EASE_OUT")
    ag.pose(T_YANK + 20, "hold", extra=dict(pull, chest=(-10, -8, 0)), easing="EASE_IN_OUT")
    ag.face(T_SHOOT - 8, brows="angry", lids=0.4)
    ag.life(F0, F1, seed=5204, amount=0.12, blinks=True, gaze=False)
    ag.finish()
    sfx.at(T_SHOOT - 6, "item/crossbow/loading_end", obj=ag.rig, vol=0.5)
    sfx.at(T_SHOOT, "item/crossbow/shoot1", obj=ag.rig, vol=1.0)
    sfx.at(T_SHOOT + 2, "block/chain/step2", obj=ag.rig, vol=0.6, pitch=1.3)
    sfx.at(T_HIT, "block/chain/break1", obj=cmd.rig, vol=1.0)
    sfx.at(T_HIT + 1, "block/chain/step4", obj=cmd.rig, vol=0.7)
    sfx.at(T_YANK + 2, "block/chain/step1", obj=ag.rig, vol=0.9, pitch=0.8)
    sfx.at(T_YANK + 4, "block/chain/break3", obj=cmd.rig, vol=0.7, pitch=0.8)

    # ================= трезубец ломается =================
    px = 0.068
    piece = S5.break_item(tri, (1.625 * px, 1.625 * px, 0.0), (1.0, 1.0, 0.0),
                          name="IceTrident_head")
    pb = S5.bone_at(cmd, T_BREAK, "hand.R")
    head_land = (C1[0] + 1.3, C1[1] + 1.7, Z + 0.04)
    via = ((pb.x + head_land[0]) / 2, (pb.y + head_land[1]) / 2, pb.z + 1.6)
    fr = S5.drop_item(piece, T_BREAK, head_land, rot=(0.0, 0.0, 40.0), fall=18, via=via,
                      spin=(0.0, 0.0, 900.0), sound="random/glass2", vol=0.4)
    fr["grip_free"] = 0
    sfx.at(T_BREAK, "random/glass1", obj=cmd.rig, vol=1.0, pitch=0.8)
    sfx.at(T_BREAK, "random/glass3", obj=cmd.rig, vol=0.8, pitch=1.2)
    sfx.clash(T_BREAK, obj=cmd.rig, vol=1.3)
    sfx.at(T_BREAK + 1, "entity/player/attack/crit1", obj=cmd.rig, vol=0.7)
    debris.blast("IceShards", tuple(pb + Vector((0, 0, 0.2))), T_BREAK, textures=("ice",
                 "packed_ice", "blue_ice"), count=18, speed=(2.0, 5.5), up=0.4,
                 size=(0.03, 0.09), life=2.5, seed=5205, floor=Z)
    particles.burst("BreakSpark", tuple(pb), T_BREAK, kind="spark", count=18, speed=(2.0, 5.0),
                    life=(6, 14), size=(0.06, 0.02), gravity=-6.0, seed=5206)
    particles.burst("BreakFlash", tuple(pb), T_BREAK, kind="light", count=6, speed=(0.5, 1.5),
                    life=(4, 8), size=(0.3, 0.1), gravity=0.0, seed=5207)
    # обломок древка вылетает из руки при ударе ногой
    stick_land = (C2[0] + 2.2, C2[1] + 0.9, Z + 0.04)
    p_st = S5.bone_at(cmd, T_KICK + 4, "hand.R")
    fr2 = S5.drop_item(tri, T_KICK + 4, stick_land, rot=(0.0, 0.0, -30.0), fall=14,
                       via=((p_st.x + stick_land[0]) / 2, (p_st.y + stick_land[1]) / 2,
                            p_st.z + 1.0), spin=(0.0, 0.0, 540.0), sound="dig/wood1", vol=0.4)
    fr2["grip_free"] = 0
    # клинки: искры по каждому столкновению
    for nm, f, who in (("Clash1", T_SLASH2 + 6, cmd), ("Clash2", T_CTR + 5, hb),
                       ("Clash3", T_CHOP2 + 4, cmd)):
        p = S5.bone_at(who, f, "hand.R")
        sfx.clash(f, obj=who.rig, vol=1.0)
        particles.burst(nm, tuple(p), f, kind="spark", count=12, speed=(1.5, 4.5),
                        life=(6, 12), size=(0.05, 0.02), gravity=-6.0, seed=5210 + f)

    # ================= телега вдребезги =================
    S5.key_visible(cart, f_crash, False)
    debris.blast("CartBits", (cx + 1.6, cy + 2.0, Z + 0.9), f_crash,
                 textures=("spruce_planks", "dark_oak_log", "hay_block_side", "barrel_side",
                           "spruce_planks"),
                 count=30, speed=(3.0, 8.0), up=0.45, direction=(1.0, 0.1, 0.35), spread=65,
                 size=(0.12, 0.3), life=4.0, seed=5208, floor=Z)
    particles.burst("CartDust", (cx + 1.6, cy + 2.0, Z + 0.5), f_crash, kind="smoke", count=14,
                    speed=(0.6, 2.0), life=(20, 40), size=(0.5, 1.2), gravity=0.3, seed=5209)

    # ================= цепь =================
    def ends(f):
        ar = ag.rig
        a = ar.matrix_world @ ar.pose.bones["hand.R"].tail
        pc = cmd.rig.pose.bones["chest"]
        b = cmd.rig.matrix_world @ pc.head.lerp(pc.tail, 0.5)
        if f < T_HIT:
            a0 = a
            tt = (f - T_SHOOT) / (T_HIT - T_SHOOT)
            b = a0.lerp(b, max(0.02, tt))
        return a, b

    S5.chain_line("ChainLine", T_SHOOT, F1, ends, width=0.09, tile=0.35)
    for nm, zz in (("ChainLoop1", 18.5 * S5.PX), ("ChainLoop2", 15.0 * S5.PX)):
        S5.chain_loop(nm, cmd, zz, rx=0.5, ry=0.16, width=0.08, tile=0.3, frame=T_HIT + 1)
    sc.frame_set(T_HIT)
    ph = cmd.rig.matrix_world @ cmd.rig.pose.bones["chest"].head
    particles.burst("ChainHit", tuple(ph), T_HIT, kind="spark", count=10, speed=(1.0, 3.0),
                    life=(6, 10), size=(0.05, 0.02), gravity=-6.0, seed=5211)

    # ================= камеры =================
    mid = ((C5[0] + H1[0]) / 2, (C5[1] + H1[1]) / 2)
    P = (U[1], -U[0])
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (mid[0] - P[0] * 4.0, mid[1] - P[1] * 4.0, Z + 1.45), (mid[0], mid[1], Z + 1.7), 30),
        (T_B - 1, (mid[0] - P[0] * 4.1, mid[1] - P[1] * 4.1, Z + 1.5),
         (PORTAL1[0] - 0.4, PORTAL1[1] - 0.8, Z + 1.5), 28),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5190)
    S5.jolt(camA, T_SHOVE + 2, amp=0.04, dur=8, seed=1)
    camB = S5.camera("CamB", 28)
    S5.look.camera_move(camB, [
        (T_B, (C1[0] + 1.6, C1[1] + 0.95, Z + 1.75), (C1[0] - 0.6, C1[1] - 0.2, Z + 1.5), 30),
        (T_P2 + 6, (C1[0] + 1.55, C1[1] + 0.95, Z + 1.75), (P2[0] + 0.4, P2[1], Z + 1.35), 28),
        (T_C - 1, (C1[0] + 1.5, C1[1] + 1.0, Z + 1.7), (H2[0] - 0.2, H2[1], Z + 1.35), 28),
    ], ease="EASE_IN_OUT", shake=0.014, seed=5191)
    for f in (T_SLASH2 + 6, T_CTR + 5, T_CHOP2 + 4):
        S5.jolt(camB, f, amp=0.04, dur=8, seed=f)
    camC = S5.camera("CamC", 22)
    S5.look.camera_move(camC, [
        (T_C, (C1[0] - 0.2, C1[1] + 3.4, Z + 0.6), (C1[0] - 0.2, C1[1], Z + 1.7), 24),
        (T_P3 + 4, (C1[0] - 0.25, C1[1] + 3.45, Z + 0.55), (C1[0] - 0.6, C1[1], Z + 2.9), 22),
        (T_D - 1, (C1[0] - 0.3, C1[1] + 3.5, Z + 0.55), (C1[0] - 0.4, C1[1], Z + 1.7), 22),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5192)
    S5.jolt(camC, T_BREAK, amp=0.09, dur=14, seed=4)
    camD = S5.camera("CamD", 40)
    S5.look.camera_move(camD, [
        (T_D, (C2[0] - 0.6, C2[1] + 0.95, Z + 1.5), (C2[0], C2[1], Z + 1.45), 40),
        (T_E - 1, (C2[0] - 0.55, C2[1] + 0.9, Z + 1.5), (C2[0], C2[1] - 0.05, Z + 1.4), 44),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5193)
    camE = S5.camera("CamE", 20)
    S5.look.camera_move(camE, [
        (T_E, (1.8, -21.8, Z + 1.7), (0.2, -28.1, Z + 1.0), 22),
        (T_KICK, (1.8, -21.8, Z + 1.7), (0.6, -28.1, Z + 1.0), 22),
        (f_crash + 4, (1.9, -21.9, Z + 1.7), (3.4, -28.1, Z + 0.8), 20),
        (T_F - 1, (2.0, -22.1, Z + 1.6), (3.0, -28.4, Z + 0.8), 22),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5194)
    S5.jolt(camE, T_KICK, amp=0.05, dur=8, seed=7)
    S5.jolt(camE, f_crash, amp=0.12, dur=16, seed=8)
    fx_, fy_ = math.sin(math.radians(to_cm)), -math.cos(math.radians(to_cm))
    lx, ly = -fy_, fx_
    cf = (A1[0] - fx_ * 1.0 + lx * 0.45, A1[1] - fy_ * 1.0 + ly * 0.45)
    camF = S5.camera("CamF", 30)
    S5.look.camera_move(camF, [
        (T_F, (cf[0], cf[1], Z + 1.85), (sx, C2[1], Z + 0.9), 30),
        (T_YANK, (cf[0] + 0.05, cf[1] + 0.05, Z + 1.8), (sx - 0.2, C2[1] - 0.2, Z + 0.8), 30),
        (T_G - 1, (cf[0] + 0.1, cf[1] + 0.1, Z + 1.8), (pull_end[0], pull_end[1], Z + 0.5), 28),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5195)
    S5.jolt(camF, T_SHOOT, amp=0.03, dur=6, seed=9)
    S5.jolt(camF, T_YANK + 4, amp=0.06, dur=10, seed=10)
    camG = S5.camera("CamG", 22)
    S5.look.camera_move(camG, [
        (T_G, (-5.6, -20.4, Z + 3.4), (1.2, -28.0, Z + 0.8), 22),
        (F1, (-5.2, -20.9, Z + 3.2), (0.2, -25.6, Z + 1.6), 24),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5196)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD), (T_E, camE), (T_F, camF),
             (T_G, camG)])
    _ = (ARMS, x_land)
    return dict(frames=(F0, F1))
