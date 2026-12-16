"""s8_070 · Грей (9,6 с = 230 кадров). Кровь, отрубленные конечности.

A (1–47): со двора, низко: дракон проносится над двором, 1DEX1 спрыгивает
   со спины прямо на Сэра Грея — топор над головой. Грей вскидывает щит.
B (48–93): сбоку: удар топором в щит — ЩИТ ВЫКЛЮЧЕН (как в игре: щит
   отлетает вниз, Грей шатается). Грей замахивается копьём. За его спиной
   беззвучно опускается дракон.
C (94–155): общий: пасть смыкается на Грее сзади, дракон вскидывает его в
   воздух и треплет — рука со щитом, нога, рука с копьём отлетают, кровь
   хлещет на камни. Дракон отшвыривает тело.
D (156–230): из-за плеча 1DEX1: дракон опускает к нему морду, с пасти капает
   кровь. Моргает. Поворачивает голову к воротам и ревёт на остатки орды.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, blood, dragon, gore, look, particles, sfx
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 230
CUT_B, CUT_C, CUT_D = 48, 94, 156
G0 = (4.0, -10.0)                # где стоит Грей
DEX_LAND = (5.65, -10.0)         # куда приземляется 1DEX1
T_JUMP = 30                      # 1DEX1 отрывается от спины
T_DLAND = 90                     # дракон садится за спиной Грея
T_BITE = 100                     # пасть смыкается
T_REL = 136                      # дракон отшвыривает тело
FACE_E = 90.0                    # turn: лицом на восток (+X)
FACE_W = -90.0
Y = S8.YOUNG_SCALE
HZ = S8.LEG_H["crouch"] * dragon.MPX * Y        # высота корня дракона в присяде


def ST(**kw):
    base = dict(wings="fold_lie", legs="crouch", tail_curl=10, tail_lift=-2)
    base.update(kw)
    return S8.dstate(**base)


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = env["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=8701)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3)], (F0, F1), seed=8702)
    for i, (x, y) in enumerate(((-6.0, -18.0), (8.0, -16.0), (-2.0, -4.0))):
        particles.smoke(f"BreathMist{i}", (x, y, Z + 0.2), (F0, F1), kind="breath", rate=1.4,
                        life=(60, 110), rise=0.25, drift=(0.35, 0.1), size=(1.2, 3.4),
                        spread=1.6, camera=view, seed=8703 + i)
    look.point("MistGlow", (0.0, -14.0, Z + 1.2), color=(0.62, 0.2, 1.0), power=3000.0,
               radius=3.0)
    for x, y in ((G0[0], G0[1]), (DEX_LAND[0], DEX_LAND[1]), (G0[0] - 5.2, G0[1]),
                 (G0[0] - 1.5, G0[1] - 4.5)):
        print(f"S8_070 ground {x},{y} -> {S5.ground_z(x, y, w, Z) - Z:.2f}")
    gz = float(Z)

    # ================= дракон =================
    D_LAND = Vector((G0[0] - 6.4, G0[1], Z + HZ))
    path = [(F0, (40.0, -12.5, Z + 18.0)), (12, (24.0, -11.0, Z + 11.0)),
            (T_JUMP, (13.5, -10.3, Z + 6.4)), (44, (3.5, -9.0, Z + 8.0)),
            (58, (-9.0, -3.0, Z + 11.0)), (68, (-15.0, -9.0, Z + 10.0)),
            (80, (-10.5, -10.6, Z + 5.4)), (T_DLAND, tuple(D_LAND))]
    d = dragon.build("Dragon", location=path[0][1], facing=FACE_W, scale=Y, eye_glow=16.0)
    pos = dragon.fly(d, F0, T_DLAND, path, period=0.9, glide=[(10, 40), (70, T_DLAND)])
    sfx.at(14, "mob/enderdragon/wings3", obj=d.rig, vol=0.8)
    sfx.at(24, "synth/whoosh", obj=d.rig, vol=0.8, pitch=0.7)
    sfx.at(T_DLAND, "random/anvil_land", obj=d.rig, vol=0.25, pitch=0.4)
    for i in (0, 1):                     # на земле тело ровно (полёт оставил тангаж)
        d.rig.rotation_euler[i] = 0.0
        d.rig.keyframe_insert("rotation_euler", index=i, frame=T_DLAND + 4)

    # ---- на земле: подкрадывается, бросок, укус ----
    keys = []
    keys.append((T_DLAND + 4, ST(neck_base=-24, neck=10, head=(10, 0), jaw=0.6),
                 D_LAND, FACE_E))
    keys.append((T_BITE - 6, ST(neck_base=-34, neck=16, head=(30, 0), jaw=3.4),
                 D_LAND - Vector((0.3, 0, 0)), FACE_E))                 # голова назад: замах
    BITE = ST(neck_base=-14, neck=36, head=(20, 0), jaw=2.6)
    # корень так, чтобы середина пасти пришлась на грудь Грея
    target = Vector((G0[0] - 0.3, G0[1], gz + 1.15))
    S8.key(d, T_BITE, BITE, loc=tuple(D_LAND), turn=FACE_E)
    jp = S8.jaw_point(d, T_BITE)
    root_bite = D_LAND + (target - jp)
    root_bite.z = D_LAND.z
    keys.append((T_BITE, BITE, root_bite, FACE_E))
    keys.append((T_BITE + 2, ST(neck_base=-14, neck=36, head=(20, 0), jaw=0.35),
                 root_bite, FACE_E))
    LIFT = dict(neck_base=-32, neck=20, head=(26, 0), jaw=0.35)
    keys.append((T_BITE + 12, ST(**LIFT), root_bite - Vector((0.4, 0, 0)), FACE_E))
    # треплет: шея вправо-влево
    shake = []
    f = T_BITE + 14
    k = 0
    while f < T_REL - 4:
        yaw = 30 if k % 2 == 0 else -30
        keys.append((f, ST(**dict(LIFT, neck_yaw=yaw, roll=-yaw * 0.6)),
                     root_bite - Vector((0.4, 0, 0)), FACE_E))
        shake.append((f, yaw))
        f += 5
        k += 1
    # отшвырнуть: голова резко вправо (на юг), пасть настежь
    keys.append((T_REL - 2, ST(**dict(LIFT, neck_yaw=34, roll=-20)),
                 root_bite - Vector((0.4, 0, 0)), FACE_E))
    keys.append((T_REL + 2, ST(neck_base=-24, neck=24, neck_yaw=-52, head=(18, -10), jaw=2.8,
                               roll=16), root_bite - Vector((0.4, 0, 0)), FACE_E))
    # к 1DEX1: морда опускается к нему, пасть закрыта, кровь капает
    near = ST(neck_base=-6, neck=26, head=(4, 0), jaw=0.3)
    keys.append((T_REL + 22, near, root_bite - Vector((0.2, 0, 0)), FACE_E))
    keys.append((196, ST(neck_base=-4, neck=24, head=(8, 6), jaw=0.3), root_bite, FACE_E))
    # рёв на ворота (юг): шея вправо
    keys.append((206, ST(neck_base=-30, neck=10, neck_yaw=-48, head=(-6, -16), jaw=0.6),
                 root_bite, FACE_E))
    keys.append((212, ST(neck_base=-28, neck=8, neck_yaw=-52, head=(-10, -18), jaw=3.4),
                 root_bite, FACE_E))
    keys.append((F1, ST(neck_base=-26, neck=8, neck_yaw=-54, head=(-12, -18), jaw=3.2),
                 root_bite, FACE_E))
    for fr, st, loc, tn in keys:
        S8.key(d, fr, st, loc=tuple(loc), turn=tn)
    S8.blink(d, 190)
    sfx.at(T_BITE - 6, "mob/enderdragon/growl1", obj=d.rig, vol=0.9, pitch=1.2)
    sfx.at(T_BITE, "mob/enderdragon/hit2", obj=d.rig, vol=1.0)
    sfx.at(T_REL, "mob/enderdragon/growl3", obj=d.rig, vol=0.9)
    sfx.at(210, "mob/enderdragon/growl4", obj=d.rig, vol=1.0, pitch=0.9)
    print(f"S8_070 root_bite={tuple(round(v, 2) for v in root_bite)} jaw0={tuple(round(v, 2) for v in jp)}")

    # ================= 1DEX1: прыжок со спины =================
    seat0 = S8.seat_matrix(d, F0)
    a = S7.dex(frame=F0, loc=tuple(seat0.translation), turn=FACE_W)
    S7.axe_in_hand_from_start(a, F0)
    S8.ride(a, d, F0, T_JUMP, step=1)
    keep = {k2: v for k2, v in S8.RIDE.items() if not k2.endswith(".R") or k2.startswith("leg")}
    AXE = {"arm_up.R": (-40, 0, -10), "arm_lo.R": (-46, 0, 0)}
    a.pose(F0, "kneel", extra={**keep, **AXE, "chest": (22, 0, 0), "head": (6, 0, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.3)
    a.pose(T_JUMP - 8, "crouch", extra={**AXE, "chest": (30, 0, 0), "head": (-4, 0, 0)},
           easing="EASE_IN_OUT")
    p0 = S8.seat_matrix(d, T_JUMP).translation.copy()
    a.tilt(T_JUMP, 0, 0)
    a.place(T_JUMP, tuple(p0), turn=FACE_W)
    f_land = S8.leap(a, T_JUMP + 1, tuple(p0), (DEX_LAND[0], DEX_LAND[1], gz), vz0=2.4)
    T_HIT = f_land
    UPAX = {"arm_up.R": (-172, 0, -10), "arm_lo.R": (-12, 0, 0), "arm_up.L": (-150, 0, 14),
            "arm_lo.L": (-20, 0, 0), "chest": (-12, 0, 0), "head": (-8, 0, 0)}
    a.pose(T_JUMP + 3, "tuck", extra=UPAX, easing="EASE_OUT")
    a.pose(f_land - 5, {**UPAX, "leg_up.R": (-40, 0, 0), "leg_lo.R": (50, 0, 0),
                        "leg_up.L": (-30, 0, 0), "leg_lo.L": (44, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_JUMP + 2, brows="angry", mouth=0.8, lids=0.0)
    # приземление с ударом: на одно колено, топор вниз — в щит
    a.pose(T_HIT, "kneel", extra={"arm_up.R": (-58, 0, -6), "arm_lo.R": (-6, 0, 0),
                                  "arm_up.L": (-30, 0, 30), "arm_lo.L": (-20, 0, 0),
                                  "chest": (34, 0, 0), "head": (-14, 0, 0)}, easing="EASE_IN")
    sfx.mark(a.rig, T_HIT, "land", amp=1.0)
    sfx.at(T_HIT - 4, "entity/player/attack/sweep", obj=a.rig, vol=0.9)
    a.pose(T_HIT + 10, "kneel", extra={"arm_up.R": (-50, 0, -8), "arm_lo.R": (-20, 0, 0),
                                       "chest": (20, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(T_HIT + 20, "guard", easing="EASE_IN_OUT")
    a.place(T_HIT + 20, (DEX_LAND[0], DEX_LAND[1], gz), turn=FACE_W)
    a.place(T_HIT + 30, (DEX_LAND[0] + 0.35, DEX_LAND[1] + 0.05, gz), turn=FACE_W - 4)
    a.face(T_HIT + 22, brows="angry", mouth=0.0, lids=0.25)
    # Грей замахивается — 1DEX1 в стойке; пасть за спиной Грея — отпрянул
    a.pose(T_BITE - 2, "guard", extra={"chest": (2, 0, 0), "head": (-6, 0, 0)})
    a.pose(T_BITE + 4, "idle", extra={"chest": (-14, 0, 0), "head": (-16, 0, 0),
                                      "arm_up.R": (-40, 0, -24), "arm_lo.R": (-30, 0, 0),
                                      "arm_up.L": (-50, 0, 20), "arm_lo.L": (-30, 0, 0)},
           easing="EASE_OUT")
    a.place(T_BITE + 10, (DEX_LAND[0] + 1.1, DEX_LAND[1] + 0.1, gz), turn=FACE_W - 8)
    a.face(T_BITE + 2, brows="up", mouth=0.8, lids=0.0)
    a.pose(T_BITE + 24, "idle", extra={"head": (-24, 0, 0), "arm_up.R": (-30, 0, -10),
                                       "arm_lo.R": (-24, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_REL + 4, brows="down", mouth=0.2, lids=0.15)
    a.pose(T_REL + 24, "idle", extra={"head": (-8, 0, 0), "chest": (2, 0, 0),
                                      "arm_up.R": (-26, 0, -6), "arm_lo.R": (-20, 0, 0)},
           easing="EASE_IN_OUT")
    a.blink(T_REL + 30)
    a.pose(194, "idle", extra={"head": (6, 0, 0), "chest": (4, 0, 0),
                               "arm_up.R": (-26, 0, -6), "arm_lo.R": (-20, 0, 0)},
           easing="EASE_IN_OUT")                    # кивок дракону
    a.pose(200, "idle", extra={"head": (-6, 0, 0), "arm_up.R": (-26, 0, -6),
                               "arm_lo.R": (-20, 0, 0)}, easing="EASE_IN_OUT")
    a.face(198, brows=0, mouth=0.3, lids=0.1)
    a.life(F0, F1, seed=8710, amount=0.12, gaze=False)
    a.finish()
    # камни трескаются под приземлением
    particles.burst("LandDust", (DEX_LAND[0], DEX_LAND[1], gz + 0.1), T_HIT, kind="poof",
                    count=16, speed=(1.0, 2.6), life=(14, 26), size=(0.5, 0.9), gravity=0.4,
                    camera=view, seed=8711, radius=0.5)
    particles.burst("LandChips", (DEX_LAND[0], DEX_LAND[1], gz + 0.05), T_HIT, kind="chip",
                    count=14, speed=(1.5, 3.5), life=(12, 22), size=(0.1, 0.05), gravity=-12.0,
                    camera=view, seed=8712, radius=0.4)

    # ================= Сэр Грей =================
    g = S5.grey(loc=(G0[0], G0[1], gz), frame=F0, turn=FACE_W + 40, helmet=False, cape=False,
                shield=True)
    g._loc = (G0[0], G0[1], gz)
    SPR = {"arm_up.R": (-30, 0, -14), "arm_lo.R": (-60, 0, 0)}   # копьё стоймя
    g.pose(F0, "hold", extra={**SPR, "head": (-4, 30, 0), "chest": (0, 10, 0)})
    g.face(F0, brows="angry", mouth=0.0, lids=0.2)
    g.place(14, turn=FACE_W + 40)
    g.place(24, turn=FACE_E)                     # слышит крылья — разворачивается
    g.pose(24, "hold", extra={**SPR, "head": (-20, 0, 0)}, easing="EASE_IN_OUT")
    BLOCK = {"arm_up.L": (-84, 0, 26), "arm_lo.L": (-44, 0, 0), "chest": (6, 12, 0),
             "head": (-6, -8, 0), "arm_up.R": (-28, 0, -22), "arm_lo.R": (-62, 0, 0)}
    g.pose(T_HIT - 8, "hold", extra=BLOCK, easing="EASE_OUT")
    g.pose(T_HIT - 1, "hold", extra={**BLOCK, "leg_up.R": (14, 0, 0), "leg_lo.R": (10, 0, 0)})
    # щит выключен: рука со щитом отлетает вниз-в-сторону, Грей шатается
    OFF = {"arm_up.L": (18, 0, 56), "arm_lo.L": (-8, 0, 0), "chest": (-14, -10, 0),
           "head": (-18, 10, 0), "arm_up.R": (-20, 0, -36), "arm_lo.R": (-56, 0, 0)}
    g.pose(T_HIT + 3, "hold", extra=OFF, easing="EASE_OUT")
    g.place(T_HIT, (G0[0], G0[1], gz), turn=FACE_E)
    g.place(T_HIT + 8, (G0[0] - 0.45, G0[1] - 0.05, gz), turn=FACE_E + 10)
    g.face(T_HIT + 2, brows="up", mouth=0.7, lids=0.0)
    sfx.at(T_HIT, "item/shield/block2", obj=g.rig, vol=1.0, pitch=0.8)
    sfx.at(T_HIT + 1, "random/break", obj=g.rig, vol=0.8, pitch=0.7)
    # оправился, замахивается копьём (рука со щитом висит)
    g.pose(T_HIT + 16, "hold", extra={**SPR, "arm_up.L": (6, 0, 20), "arm_lo.L": (-10, 0, 0),
                                      "chest": (4, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    g.place(T_HIT + 18, (G0[0] - 0.3, G0[1], gz), turn=FACE_E)
    g.face(T_HIT + 14, brows="angry", mouth=0.5, lids=0.1)
    RAISE = {"arm_up.R": (-168, 0, -12), "arm_lo.R": (-18, 0, 0), "arm_up.L": (8, 0, 22),
             "arm_lo.L": (-10, 0, 0), "chest": (-14, 0, 0), "head": (-10, 0, 0),
             "leg_up.R": (16, 0, 0), "leg_lo.R": (12, 0, 0)}
    g.pose(T_BITE - 8, "hold", extra=RAISE, easing="EASE_OUT")
    g.pose(T_BITE - 1, "hold", extra={**RAISE, "chest": (-18, 0, 0)})
    g.face(T_BITE - 6, brows="angry", mouth=0.9, lids=0.0)
    sfx.at(T_BITE - 6, "mob/zombie/say1", obj=g.rig, vol=0.4, pitch=0.6)
    # в пасти: дёргается, ноги висят
    HANG = {"chest": (-20, 0, 0), "head": (-30, 0, 0), "arm_up.R": (-120, 0, -30),
            "arm_lo.R": (-30, 0, 0), "arm_up.L": (-60, 0, 50), "arm_lo.L": (-40, 0, 0),
            "leg_up.R": (-20, 0, 0), "leg_lo.R": (30, 0, 0), "leg_up.L": (10, 0, 0),
            "leg_lo.L": (20, 0, 0)}
    g.pose(T_BITE + 2, HANG, easing="EASE_OUT")
    g.face(T_BITE + 1, brows="up", mouth=1.0, lids=0.0)
    for f, yaw in shake:
        s = 1 if yaw > 0 else -1
        g.pose(f, {**HANG, "chest": (-14, 0, -10 * s), "head": (-24, 0, 14 * s),
                   "arm_up.R": (-90 - 30 * s, 0, -50), "arm_up.L": (-90 + 30 * s, 0, 60),
                   "leg_up.R": (-30 * s, 0, 10), "leg_up.L": (24 * s, 0, -10)},
               easing="EASE_IN_OUT")
    sfx.at(T_BITE + 2, "mob/zombie/hurt2", obj=g.rig, vol=0.9, pitch=0.7)
    S8.hold_in_jaw(g, d, T_BITE, T_REL, drop=1.15)
    # отброшен: дуга на камни, лежит
    sc.frame_set(T_REL)
    jr = S8.jaw_point(d, T_REL)
    LAND_G = (G0[0] - 1.2, G0[1] - 4.6, gz + 0.12)
    S8.toss(g, T_REL, T_REL + 14, (jr.x, jr.y, jr.z - 1.15), LAND_G, height=1.0, spin=0.0)
    g.place(T_REL + 14, turn=FACE_E + 120)
    g.tilt(T_REL, 0, 0)
    g.tilt(T_REL + 14, anim.LIE, 20, interp="LINEAR")
    g.tilt(T_REL + 17, anim.LIE + 6, 20)
    g.tilt(T_REL + 20, anim.LIE, 20)
    g.pose(T_REL + 6, "sprawl", easing="EASE_OUT")
    g.face(T_REL + 14, brows="down", mouth=0.4, lids=1.0)
    sfx.at(T_REL + 14, "damage/fallbig", obj=g.rig, vol=0.8)
    g._free.append((T_REL, F1))
    g.life(F0, T_BITE, seed=8713, amount=0.1, gaze=False)
    g.finish()

    # ---- кровь и куски ----
    sc.frame_set(T_BITE)
    jb = S8.jaw_point(d, T_BITE + 1)
    blood.spurt("BiteSpurt", tuple(jb), T_BITE + 1, (0.6, 0.0, 0.8), count=40, speed=(1.5, 4.0),
                spread=50, seed=8714, stagger=6)
    blood.spurt("BiteSpurt2", tuple(jb), T_BITE + 8, (0.2, -0.6, 0.4), count=24,
                speed=(1.0, 3.0), spread=60, seed=8715, stagger=6)
    # щит падает вместе с рукой, копьё — с правой рукой
    sev = [("arm_up.L", 0, (0.6, 2.4, 2.4)), ("leg_up.R", 1, (-0.8, -1.8, 1.8)),
           ("arm_up.R", 2, (0.4, -2.6, 2.6))]
    for bone, i, push in sev:
        fs = (T_BITE + 16, T_BITE + 23, T_BITE + 30)[i]
        out = gore.sever(g, bone, fs, push=push, spin=9.0, seed=8720 + i, twitch=3)
        land = tuple(out["path"][-1]) if out.get("path") is not None else None
        print(f"S8_070 sever {bone} at {fs} land={land}")
        if bone == "arm_up.L" and g.shield is not None:
            lp = Vector(land) if land is not None else Vector((G0[0] - 2, G0[1] + 3, gz))
            S5.drop_item(g.shield, fs, (lp.x + 0.5, lp.y + 0.4, gz + 0.06), rot=(90, 0, 40),
                         fall=12, via=(lp.x, lp.y, gz + 2.4), spin=(300, 0, 0),
                         sound="item/shield/block4", vol=0.5)
        if bone == "arm_up.R" and g.weapon is not None:
            lp = Vector(land) if land is not None else Vector((G0[0], G0[1] - 3, gz))
            S5.drop_item(g.weapon, fs, (lp.x - 0.6, lp.y - 0.3, gz + 0.04), rot=(90, 0, 120),
                         fall=12, via=(lp.x - 0.3, lp.y, gz + 2.6), spin=(0, 0, 540),
                         sound="random/anvil_land", vol=0.2)
    blood.pool("GreyPool", (LAND_G[0], LAND_G[1], gz), T_REL + 16, F1, size=1.6, seed=8730)
    blood.stain("GreyStain", (G0[0] - 0.5, G0[1], gz + 0.01), (0, 0, 1), T_BITE + 6, size=0.9,
                seed=8731)
    blood.drip("JawDrip", lambda fr: tuple(S8.jaw_point(d, int(fr))), T_REL + 4, F1 - 6,
               every=(5, 10), seed=8732)

    # ================= камеры =================
    # A: со двора с юго-востока: дракон влетает справа, 1DEX1 прыгает на Грея
    look.camera_move(cams["A"], [
        (F0, (-1.2, -19.8, Z + 1.2), (11.0, -9.0, Z + 7.5), 22),
        (T_JUMP, (-1.0, -19.8, Z + 1.2), (9.0, -9.5, Z + 4.5), 22),
        (CUT_B - 1, (-0.6, -19.6, Z + 1.2), (5.0, -10.0, Z + 1.8), 24),
    ], shake=0.014, seed=8740)
    # B: сбоку с юга, средний: удар в щит, замах копья, за спиной — пасть
    look.camera_move(cams["B"], [
        (CUT_B, (4.9, -15.4, Z + 1.35), (4.7, -10.0, Z + 1.45), 28),
        (CUT_C - 1, (4.6, -15.8, Z + 1.5), (3.9, -10.0, Z + 2.0), 26),
    ], shake=0.01, seed=8741)
    S5.jolt(cams["B"], T_HIT, amp=0.10, dur=12, seed=8742)
    # C: общий с юго-запада: укус, трёпка, бросок
    look.camera_move(cams["C"], [
        (CUT_C, (1.0, -20.5, Z + 1.6), (1.5, -10.0, Z + 2.4), 22),
        (T_REL, (1.4, -20.8, Z + 1.7), (2.0, -11.0, Z + 2.6), 22),
        (CUT_D - 1, (1.8, -21.0, Z + 1.6), (1.8, -12.5, Z + 1.4), 22),
    ], shake=0.012, seed=8743)
    S5.jolt(cams["C"], T_BITE, amp=0.12, dur=14, seed=8744)
    # D: из-за плеча 1DEX1 на морду дракона; на реве — шире
    dx = DEX_LAND[0] + 1.1
    look.camera_move(cams["D"], [
        (CUT_D, (dx + 1.9, G0[1] - 1.0, Z + 1.85), (G0[0] - 0.5, G0[1] + 0.2, Z + 1.9), 30),
        (200, (dx + 2.1, G0[1] - 1.1, Z + 1.9), (G0[0] - 0.8, G0[1] + 0.1, Z + 2.0), 30),
        (F1, (dx + 2.9, G0[1] - 2.2, Z + 2.1), (G0[0] - 2.5, G0[1] - 1.5, Z + 3.0), 26),
    ], shake=0.01, seed=8745)
    S5.jolt(cams["D"], 212, amp=0.10, dur=16, seed=8746)
    _ = random, math, pos
    return dict(frames=(F0, F1))
