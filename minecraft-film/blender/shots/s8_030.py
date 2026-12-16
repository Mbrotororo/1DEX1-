"""s8_030 · Рост (12 с = 288 кадров).

A (1–57): глаза дракончика горят, из скорлупы вьются фиолетовые искры, свет
   растёт. 1DEX1 встаёт и отходит вправо, заслоняя глаза; Хранительница — влево.
B (58–107): вспышка. Скорлупа разлетается, дракончик растёт, пока не встанет
   на уступе молодым драконом Края (15 м с хвостом), крылья раскрываются.
R (108–149): рёв на горящий замок.
C (150–205): дракон ложится, изгибает шею и кладёт голову на землю перед
   1DEX1. Тот запрыгивает ему на голову.
D (206–288): дракон поднимает голову с 1DEX1 и подкидывает его: сальто —
   и 1DEX1 на коленях у него на спине, между шипами. Дракон встаёт и смотрит
   на замок. Хранительница поднимает посох.
"""

import math

from mathutils import Vector

from mcfilm import look, particles, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_out as SO
from shots import s8_common as S8
from shots.s7_080 import keeper_on_ledge

F0, F1 = 1, 288
CUT_B, CUT_R, CUT_C, CUT_D = 58, 108, 150, 206
T_UP = 14            # 1DEX1 встаёт
T_FLASH = 58
T_GROWN = 98
T_ROAR = (114, 144)
T_LIE = (152, 176)
T_JUMP = 184         # прыжок на голову (приземление T_JUMP + 20)
T_LIFT = 206         # голова поднимается
T_REL = 224          # подкидывает
T_LAND = 244
T_STAND = (252, 272)
KNEES = {"leg_up.R": (70, 0, 0), "leg_lo.R": (20, 0, 0)}
HANDS_REST = {"arm_up.R": (10, 0, 10), "arm_lo.R": (-30, 0, 0),
              "arm_up.L": (10, 0, -10), "arm_lo.L": (-30, 0, 0)}
SHIELD = {"arm_up.L": (-150, 0, 18), "arm_lo.L": (-40, 0, 0)}
# на спине: колени, ладони на шипе впереди
RIDE = {**KNEES, "chest": (14, 0, 0), "head": (-6, 0, 0),
        "arm_up.R": (-34, 0, 8), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-34, 0, -8), "arm_lo.L": (-20, 0, 0)}
HEAD_TOP = (0.0, -7.0, 8.0)        # где стоять на голове (px от шарнира головы)
SNOUT = (0.0, -24.0, -1.0)         # кончик морды
NB, NK, NY, HY = 10, 24, -120, -10  # голова на земле: основание шеи, шея, поворот, голова


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=35, loc=(0, 0, 0)) for n in "ABRCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_R, cams["R"]), (CUT_C, cams["C"]),
            (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(O, F0, F1, view=view)
    L = S8.Ledge()
    FL = L.FL
    E = L.egg

    # ---------------- рамка дракона: смотрит на замок ----------------
    D_TURN = L.turn + 8.0
    dfx, dfy = math.sin(math.radians(D_TURN)), -math.cos(math.radians(D_TURN))
    drx, dry = dfy, -dfx
    DO = (E[0] - dfx * 3.4, E[1] - dfy * 3.4)

    def dat(ahead, right, z=0.0):
        return (DO[0] + dfx * ahead + drx * right, DO[1] + dfy * ahead + dry * right, FL + z)

    SAFE_K = dat(1.5, -4.0)[:2]            # Хранительница слева
    Y = S8.YOUNG_SCALE

    # ================= скорлупа и дракончик → молодой дракон =================
    cup, d, li = S8.cup_and_baby(L, F0)
    t1 = D_TURN
    S8.baby_turn(d, F0, t1)
    P = S8.baby_pose
    S8.poses(d, [
        (F0, P(neck=-12, neck_yaw=72, head=(44, 42))),
        (18, P(neck=-20, neck_yaw=20, head=(30, 10))),
        (36, P(neck=-30, head=(10, 0), jaw=0.3)),          # тянется вверх, глаза горят
        (T_FLASH - 4, P(neck=-34, head=(0, 0), jaw=0.5)),
    ])
    S8.eyes(d, F0, 28.0)
    S8.eyes(d, T_FLASH, 40.0)
    S8.eyes(d, T_GROWN, 18.0)
    S8.eyes(d, F1, 14.0)

    # рост: масштаб рига, место (ноги на земле), наклон → 0
    rig = d.rig
    s0 = S8.BABY_SCALE
    k_end = Y / s0
    z0 = FL + S8.BABY_Z
    pb = rig.pose.bones
    for bn in [f"neck{i}" for i in range(1, S8.NN)] + ["head"]:
        sv = tuple(pb[bn].scale)
        pb[bn].scale = sv
        pb[bn].keyframe_insert("scale", frame=T_FLASH)
        pb[bn].scale = (1.0, 1.0, 1.0)
        pb[bn].keyframe_insert("scale", frame=T_GROWN - 10)
    for f in range(T_FLASH, T_GROWN + 1, 2):
        t = _smooth((f - T_FLASH) / (T_GROWN - T_FLASH))
        g = t ** 1.4
        k = 1.0 + (k_end - 1.0) * g
        s_now = s0 * k
        p = min(1.0, (f - T_FLASH) / 14.0)
        x = E[0] + (DO[0] - E[0]) * g
        y = E[1] + (DO[1] - E[1]) * g
        z_stand = FL + S8.LEG_H["crouch"] * s_now / 16.0
        z = z0 + (z_stand - z0) * _smooth(p * 1.5)
        rig.scale = (k, k, k)
        rig.keyframe_insert("scale", frame=f)
        rig.location = (x, y, z)
        rig.keyframe_insert("location", frame=f)
        rig.rotation_euler = (math.radians(S8.BABY_PITCH) * (1 - _smooth(p)), 0.0,
                              math.radians(t1))
        rig.keyframe_insert("rotation_euler", frame=f)
    S8.key(d, T_FLASH + 12, S8.dstate(neck_base=-40, neck=0, head=(30, 0), legs="crouch",
                                      wings="half", tail_curl=160, tail_lift=10, jaw=0.6))
    z_c = FL + S8.LEG_H["crouch"] * Y / 16.0
    z_l = FL + S8.LEG_H["lie"] * Y / 16.0
    DOc = (DO[0], DO[1], z_c)
    DOl = (DO[0], DO[1], z_l)
    ST = dict(legs="crouch", tail_curl=60, tail_lift=-4)
    S8.key(d, T_GROWN, S8.dstate(neck_base=-34, neck=-4, head=(24, 0), wings="open", **ST),
           loc=DOc)
    # вдох — и рёв на замок
    S8.key(d, T_ROAR[0] - 6, S8.dstate(neck_base=-46, neck=-14, head=(12, 0), wings="up",
                                       **ST), loc=DOc)
    S8.key(d, T_ROAR[0] + 4, S8.dstate(neck_base=-22, neck=-8, head=(-14, 0), jaw=3.4,
                                       wings="open", **ST), loc=DOc)
    S8.key(d, T_ROAR[1] - 4, S8.dstate(neck_base=-20, neck=-6, head=(-18, 0), jaw=3.2,
                                       wings="open", **ST), loc=DOc)
    S8.key(d, T_ROAR[1] + 6, S8.dstate(neck_base=-30, neck=-2, head=(16, 0), jaw=0.2,
                                       wings="fold_lie", **ST), loc=DOc)
    # ложится, изгибает шею вправо и кладёт голову на землю (макушка ровно)
    LIE = dict(legs="lie", tail_curl=90, tail_lift=-2, wings="fold_lie")
    HEAD_DOWN = S8.dstate(neck_base=NB, neck=NK, neck_yaw=NY, head=(-(NB + NK), HY), **LIE)
    S8.key(d, T_LIE[0], S8.dstate(neck_base=-24, neck=0, neck_yaw=-30, head=(18, -10),
                                  wings="fold_lie", **ST), loc=DOc)
    S8.key(d, T_LIE[0] + 12, S8.dstate(neck_base=-10, neck=8, neck_yaw=-100, head=(0, -10),
                                       **LIE), loc=DOl)
    S8.key(d, T_LIE[1], HEAD_DOWN, loc=DOl)
    S8.key(d, T_LIFT, HEAD_DOWN, loc=DOl)
    # поднимает голову (макушка ровно), потом вскидывает
    S8.key(d, T_REL - 4, S8.dstate(neck_base=-36, neck=-10, neck_yaw=-55, head=(46, -4), **LIE),
           loc=DOl)
    S8.key(d, T_REL + 4, S8.dstate(neck_base=-44, neck=-16, neck_yaw=-40, head=(30, 0), **LIE),
           loc=DOl)
    # следит, как он летит, и поворачивает голову к нему
    S8.key(d, T_LAND, S8.dstate(neck_base=-30, neck=0, neck_yaw=-30, head=(34, -40), **LIE),
           loc=DOl)
    S8.key(d, T_STAND[0], S8.dstate(neck_base=-30, neck=0, neck_yaw=-24, head=(30, -36), **LIE),
           loc=DOl)
    S8.key(d, T_STAND[1], S8.dstate(neck_base=-32, neck=-4, head=(20, 0), wings="fold_lie", **ST),
           loc=DOc)
    S8.key(d, F1, S8.dstate(neck_base=-33, neck=-5, head=(18, 2), wings="fold_lie", **ST), loc=DOc)
    S8.blink(d, 190, 14.0)

    # куда легла голова → где стоит 1DEX1 (перед мордой)
    tip = S8.bone_world(d, "head", T_LIE[1], SNOUT)
    top = S8.bone_world(d, "head", T_LIE[1], HEAD_TOP)
    jaw = S8.bone_world(d, "jaw", T_LIE[1], (0.0, -8.0, -4.0))
    hd = Vector((tip.x - top.x, tip.y - top.y, 0.0)).normalized()
    SAFE = (tip.x + hd.x * 0.55, tip.y + hd.y * 0.55)
    print(f"S8_030 top={tuple(round(v, 2) for v in top)} jaw_z={jaw.z - FL:.2f} "
          f"safe={tuple(round(v, 2) for v in SAFE)} DO={tuple(round(v, 2) for v in DO)}")

    # скорлупа разлетается
    S5.key_visible(cup, T_FLASH, True)
    S5.key_visible(cup, T_FLASH + 1, False)
    top0 = (E[0], E[1], FL + 0.35)
    particles.burst("GrowShell", top0, T_FLASH + 1, kind="shell", count=40, speed=(2.0, 5.0),
                    life=(16, 30), size=(0.16, 0.08), gravity=-9.0, seed=8301, radius=0.2)
    particles.burst("GrowFlash", top0, T_FLASH, kind="portal", count=60, speed=(2.0, 6.0),
                    life=(14, 30), size=(0.22, 0.1), gravity=0.5, seed=8302, radius=0.3)
    particles.burst("GrowLight", top0, T_FLASH, kind="light", count=24, speed=(3.0, 7.0),
                    life=(10, 22), size=(0.3, 0.12), gravity=0.0, seed=8303, radius=0.3)
    for i, fr in enumerate(range(8, T_FLASH - 2, 6)):          # искры вьются вверх
        particles.spray(f"GrowSwirl{i}", (E[0], E[1], FL + 0.3), (0.0, 0.0, 1.0), fr,
                        kind="portal", count=10 + i * 2, speed=(0.4, 1.4), spread=40.0,
                        life=(14, 26), size=(0.06, 0.03), gravity=0.6, seed=8310 + i,
                        radius=0.25)
    for i, fr in enumerate(range(T_FLASH + 6, T_GROWN, 8)):    # и с растущего тела
        c = (E[0] + (DO[0] - E[0]) * 0.6, E[1] + (DO[1] - E[1]) * 0.6, FL + 1.0 + i * 0.3)
        particles.burst(f"GrowDust{i}", c, fr, kind="portal", count=16, speed=(1.0, 3.0),
                        life=(12, 24), size=(0.14, 0.06), gravity=0.8, seed=8320 + i,
                        radius=1.2)
    # свет: растёт → вспышка → ровное свечение у груди
    for fr, e in ((F0, 150.0), (40, 400.0), (T_FLASH - 2, 900.0), (T_FLASH, 6000.0),
                  (T_FLASH + 10, 1800.0), (T_GROWN, 300.0), (F1, 200.0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=fr)
    li.location = (E[0], E[1], FL + 0.55)
    li.keyframe_insert("location", frame=T_FLASH)
    li.location = dat(2.4, 0.0, 1.4)
    li.keyframe_insert("location", frame=T_GROWN)
    sfx.at(10, "synth/heartbeat", obj=cup, vol=0.5)
    sfx.at(T_FLASH, "random/explode2", obj=cup, vol=0.6, pitch=1.4)
    sfx.at(T_FLASH, "random/glass1", obj=cup, vol=0.9, pitch=0.7)
    sfx.at(T_FLASH + 14, "mob/enderdragon/growl3", obj=cup, vol=0.7, pitch=1.4)
    sfx.at(T_GROWN, "mob/enderdragon/wings3", obj=rig, vol=0.8, pitch=1.0)
    sfx.at(T_ROAR[0], "mob/enderdragon/growl1", obj=rig, vol=1.0, pitch=0.95)
    sfx.at(T_ROAR[0] + 14, "mob/enderdragon/growl2", obj=rig, vol=0.8, pitch=0.85)
    sfx.at(T_LIE[1] + 6, "mob/enderdragon/growl2", obj=rig, vol=0.3, pitch=1.5)
    sfx.at(T_REL, "mob/enderdragon/wings1", obj=rig, vol=0.6, pitch=1.2)

    # ================= 1DEX1 =================
    a = S5.dex(axe_in_hand=False, frame=F0, loc=(L.pos[0], L.pos[1], FL), turn=L.turn)
    base = {**HANDS_REST, **KNEES, "chest": (12, 0, 0), "head": (16, 0, 0)}
    a.pose(F0, "kneel", extra=base)
    a.face(F0, brows="up", mouth=0.0, lids=0.15)
    a.pose(T_UP - 4, "kneel", extra={**base, "chest": (-6, 0, 0), "head": (6, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_UP - 2, brows="up", mouth=0.4, lids=0.0)
    a.pose(T_UP + 6, "idle", extra={"chest": (-6, 0, 0), "head": (-4, 0, 0)},
           easing="EASE_IN_OUT")
    a.place(T_UP + 6, (L.pos[0], L.pos[1], FL), turn=L.turn)
    # отходит вправо, заслоняя глаза левой рукой
    f = a.walk(T_UP + 8, [(L.pos[0], L.pos[1], FL), (*L.at(-0.4, 1.3), FL), (SAFE[0], SAFE[1], FL)],
               speed=1.6, override=SHIELD)
    a_turn = L.heading(SAFE, dat(2.0, 0.0))
    a.place(f + 4, (SAFE[0], SAFE[1], FL), turn=a_turn)
    a.pose(f + 4, "idle", extra={**SHIELD, "chest": (-8, 0, 0), "head": (-20, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(min(f + 4, T_FLASH), brows="up", mouth=0.3, lids=0.9)
    # опускает руку, смотрит вверх на дракона
    look_up = {"chest": (-10, 0, 0), "head": (-34, 0, 0)}
    a.pose(max(f + 14, T_FLASH + 26), "idle",
           extra={**look_up, "arm_up.L": (-20, 0, -8), "arm_lo.L": (-20, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_FLASH + 26, brows="up", mouth=0.5, lids=0.0)
    a.pose(T_ROAR[0] + 4, "idle", extra={**look_up, "head": (-40, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_ROAR[0] + 6, brows="up", mouth=0.7, lids=0.0)
    a.pose(T_ROAR[1] + 8, "idle", extra={"chest": (-4, 0, 0), "head": (-22, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_ROAR[1] + 10, brows=0, mouth=0.15, lids=0.1)
    # голова ложится к его ногам: поворачивается к ней, смотрит вниз
    h_turn = L.heading(SAFE, top)
    a.place(T_LIE[0] + 6, (SAFE[0], SAFE[1], FL), turn=a_turn)
    a.place(T_LIE[1] - 4, (SAFE[0], SAFE[1], FL), turn=h_turn)
    a.pose(T_LIE[1], "idle", extra={"chest": (6, 0, 0), "head": (18, 0, 0),
                                    "leg_up.L": (-14, 0, 0), "leg_lo.L": (10, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_LIE[1] + 2, brows="up", mouth=0.2, lids=0.0)
    a.blink(T_LIE[1] + 6)
    a.face(T_JUMP - 2, brows="angry", mouth=0.3, lids=0.1)       # «ну, давай»
    # прыжок на макушку
    dist = (Vector((top.x, top.y)) - Vector(SAFE)).length
    f_on = a.jump(T_JUMP, height=1.5, dist=dist, dz=top.z - FL, dur=16, land_pose="crouch")
    HOLD = {"chest": (30, 0, 0), "head": (-10, 0, 0),
            "arm_up.R": (-40, 0, 10), "arm_lo.R": (-30, 0, 0),
            "arm_up.L": (-40, 0, -10), "arm_lo.L": (-30, 0, 0)}
    a.pose(f_on, "crouch", extra={"arm_up.R": (-40, 0, 0), "arm_up.L": (-40, 0, 0)})
    a.pose(T_LIFT, "crouch", extra=HOLD)
    a.face(f_on, brows="angry", mouth=0.5, lids=0.0)
    # на голове: место — макушка, курс — вдоль головы к шее
    for fr in range(T_LIFT, T_REL + 1):
        sc.frame_set(fr)
        m = d.rig.matrix_world @ d.rig.pose.bones["head"].matrix
        fwd = m.to_3x3() @ Vector((0.0, -1.0, 0.0))
        p_top = S8.bone_world(d, "head", fr, HEAD_TOP)
        a.place(fr, tuple(p_top), turn=L.heading((0, 0), (-fwd.x, -fwd.y)), interp="LINEAR")
    a._free.append((T_LIFT, T_REL))
    a.pose(T_REL - 4, "crouch", extra={**HOLD, "chest": (40, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_REL - 6, brows="up", mouth=0.8, lids=0.0)
    # полёт с сальто → на колени на спину
    seat = S8.seat_matrix(d, T_LAND)
    p0 = tuple(S8.bone_world(d, "head", T_REL, HEAD_TOP))
    S8.toss(a, T_REL, T_LAND, p0, tuple(seat.translation), height=1.6, spin=360.0)
    a.pose(T_REL + 3, "tuck")
    a.pose(T_LAND - 4, "tuck")
    a.face(T_REL + 2, brows="up", mouth=0.8, lids=0.0)
    a.place(T_LAND, turn=math.degrees(seat.to_euler("XYZ").z))
    S8.ride(a, d, T_LAND, F1, step=2)
    a.pose(T_LAND, "kneel", extra={**RIDE, "chest": (34, 0, 0), "head": (10, 0, 0)})
    a.pose(T_LAND + 8, "kneel", extra=RIDE, easing="EASE_IN_OUT")
    a.face(T_LAND + 2, brows="up", mouth=0.6, lids=0.0)
    a.face(T_LAND + 16, brows=0, mouth=0.3, lids=0.0)          # ухмылка
    a.pose(T_STAND[1], "kneel", extra={**RIDE, "head": (-2, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_STAND[1] + 4, brows="angry", mouth=0.0, lids=0.2)
    a.pose(F1, "kneel", extra={**RIDE, "head": (-4, 2, 0)})
    sfx.at(T_LAND, "synth/thud", obj=a.rig, vol=0.5, pitch=0.8)
    a.life(F0, F1, seed=8304, amount=0.12, gaze=False)
    a.finish()

    # ================= Хранительница =================
    KN = L.at(0.72, -0.62)
    k = keeper_on_ledge(F0, KN, L.heading(KN, E))
    STAFF_R = {"arm_up.R": (-24, 0, 8), "arm_lo.R": (-36, 0, 0), "chest": (14, 0, 0)}
    REST_L = {"arm_up.L": (10, 0, -10), "arm_lo.L": (-30, 0, 0)}
    kb = {**STAFF_R, **REST_L, **KNEES, "head": (24, 0, 0)}
    k.pose(F0, "kneel", extra=kb)
    k.face(F0, brows="up", mouth=0.1, lids=0.3)
    Sx = S6.STAFF_ACROSS
    k.pose(T_UP + 4, "idle", extra={**Sx, "head": (4, 0, 0)}, easing="EASE_IN_OUT")
    k.place(T_UP + 4, (KN[0], KN[1], FL), turn=L.heading(KN, E))
    f = k.walk(T_UP + 8, [(KN[0], KN[1], FL), (SAFE_K[0], SAFE_K[1], FL)], speed=1.4,
               hold_item=True, override=Sx)
    k.place(f + 4, (SAFE_K[0], SAFE_K[1], FL), turn=L.heading(SAFE_K, E))
    k.pose(f + 4, "idle", extra={**Sx, "arm_up.L": (-140, 0, -16), "arm_lo.L": (-40, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(f + 4, brows="up", mouth=0.2, lids=0.7)
    k.pose(T_FLASH + 26, "idle", extra={**Sx, "head": (-30, 0, 0), "chest": (-8, 0, 0)},
           easing="EASE_IN_OUT")
    k.place(T_GROWN, (SAFE_K[0], SAFE_K[1], FL), turn=L.heading(SAFE_K, dat(2.0, 0.0)))
    k.face(T_FLASH + 26, brows="up", mouth=0.4, lids=0.0)
    k.pose(T_ROAR[1] + 10, "idle", extra={**Sx, "head": (-20, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_LAND + 6, brows=0, mouth=0.3, lids=0.1)
    # поднимает посох: «лети»
    UP = {"arm_up.R": (-170, 0, 10), "arm_lo.R": (-6, 0, 0), "head": (-26, 0, 0),
          "chest": (-8, 0, 0)}
    k.pose(T_STAND[0] + 6, "idle", extra=UP, easing="EASE_IN_OUT")
    k.pose(F1, "idle", extra={**UP, "arm_up.R": (-176, 0, 6)})
    k.life(F0, F1, seed=8305, amount=0.12, gaze=False)
    k.finish()
    sfx.at(F0, "synth/wind", vol=0.35, flat=True, var=0.0, dur=12.5)

    # ================= камеры =================
    look.camera_move(cams["A"], [
        (F0, (*L.at(2.4, 2.2, E), FL + 1.0), (*L.at(-0.6, 0.4, E), FL + 0.8), 28),
        (CUT_B - 1, (*L.at(2.1, 2.0, E), FL + 1.05), (*L.at(-0.9, 0.6, E), FL + 0.85), 28),
    ], shake=0.006, seed=8306)
    # B: широко, низко, сзади-справа (за 1DEX1): дракон растёт
    look.camera_move(cams["B"], [
        (CUT_B, dat(-4.5, 9.5, 1.3), dat(2.0, 0.0, 1.6), 24),
        (CUT_R - 1, dat(-5.5, 10.5, 1.6), dat(1.5, 0.0, 3.0), 24),
    ], shake=0.012, seed=8307)
    # R: снизу, спереди-справа (над обрывом): рёв
    look.camera_move(cams["R"], [
        (CUT_R, dat(9.5, 8.5, 0.4), dat(2.4, 0.0, 5.0), 24),
        (CUT_C - 1, dat(9.0, 8.0, 0.5), dat(2.6, 0.0, 5.2), 26),
    ], shake=0.01, seed=8308)
    # C: сбоку от 1DEX1 и головы: ложится, голова к его ногам, прыжок
    mid = Vector(((SAFE[0] + top.x) / 2, (SAFE[1] + top.y) / 2, FL))
    side = Vector((-hd.y, hd.x, 0.0))
    if (Vector(dat(6.0, 0.0)[:2] + (0.0,)) - mid).dot(side) < 0:
        side = -side                        # со стороны обрыва: за ним уступ и дракон
    c0 = mid + side * 5.2 + hd * 1.2
    look.camera_move(cams["C"], [
        (CUT_C, (c0.x, c0.y, FL + 1.5), (mid.x, mid.y, FL + 1.6), 28),
        (CUT_D - 1, (c0.x, c0.y, FL + 1.4), (mid.x, mid.y, FL + 1.2), 30),
    ], shake=0.006, seed=8309)
    # D: широко спереди-справа: голова с ним вверх, сальто, посадка, всадник
    look.camera_move(cams["D"], [
        (CUT_D, dat(6.2, 8.0, 2.2), dat(1.6, 2.4, 2.8), 28),
        (T_LAND, dat(7.0, 9.5, 2.6), dat(0.0, 0.5, 3.0), 24),
        (F1, dat(6.0, 8.0, 3.2), dat(0.4, 0.0, 3.4), 28),
    ], shake=0.006, seed=8310)
    SO.far_clip()
    return dict(frames=(F0, F1))
