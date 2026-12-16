"""s8_060 · Цепи (10 с = 240 кадров).

A (1–65): из двора на юг: рыцари в цепях на коленях, над ними на краю стены —
   Белый. За стеной проносится дракон. Белый прыгает со стены прямо в стог
   сена у её подножия (сено гасит падение, как в игре).
B (66–87): снизу спереди: Белый на стоге натягивает лук и стреляет.
C (88–175): спереди на рыцарей: стрела бьёт в цепь между ними — рикошет со
   снопом искр, цепь лопается; вторая стрела со стога — вторая цепь. Кольца
   лопаются (руки рывком в стороны), рыцари встают, растирают запястья и
   поднимают свои мечи, брошенные перед ними. Сзади подходит Белый.
D (176–240): у двери кухни: Шеф выводит раненого рыцаря (рука у него на
   плече), второй ковыляет следом. Над крышей пролетает дракон с 1DEX1 —
   фиолетовый отсвет; все задирают головы, очки Шефа съезжают на нос.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, arrows, blood, character, dragon, items, look, particles, sfx
from shots import s4_common as S4
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8
from shots.s5_020 import DRAW, LOOSE, NOCK

F0, F1 = 1, 240
CUT_B, CUT_C, CUT_D = 66, 88, 176
T_JUMP = 10
PINNED = {"arm_up.R": (-4, 0, -2), "arm_lo.R": (-6, 0, 0),
          "arm_up.L": (-4, 0, 2), "arm_lo.L": (-6, 0, 0)}
KN = (("steve", -17.1, -23.4), ("kai", -15.5, -23.7), ("noor", -13.9, -23.4))
HAY = (-15, -33)                 # юго-западная клетка стога 2×2, высота 2
EDGE = (-14.2, -33.25)           # где Белый стоит на краю стены (внутр. грань y = −33)
ON_HAY = (-14.2, -32.0)
BOWL = {"arm_up.L": (-26, 0, 10), "arm_lo.L": (-24, 0, 0)}    # лук в левой у бедра
DOOR = (30.5, 8.0)               # дверь кухни (южная стена кухни, ряд y = 8)


def _hay(Z):
    cells = [((dx, dy, dz), "hay_block", None)
             for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)]
    cells += [((2, 0, 0), "hay_block", None), ((-1, 1, 0), "hay_block", None)]
    return S5.prop_world("HayStack", cells, (HAY[0], HAY[1], Z))


def _swords(Z):
    """Мечи рыцарей брошены перед ними — издёвка охраны."""
    out = []
    for i, (_, x, y) in enumerate(KN):
        ob = items.build("iron_sword", obj_name=f"FloorSword{i}")
        S4.lie(ob, (x + 0.15, y + 0.95, Z), yaw=60 + 35 * i)
        out.append(ob)
    return out


def bow_tip(bow):
    return bow.matrix_world.translation.copy()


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
    SO.castle_fires(env, F0, F1, view=view, seed=8601)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=8602)
    # остатки дыхания дракона: фиолетовая дымка стелется по двору
    for i, (x, y) in enumerate(((-6.0, -27.0), (2.0, -22.0), (5.0, -12.0), (-3.0, -16.0))):
        particles.smoke(f"BreathMist{i}", (x, y, Z + 0.2), (F0, F1), kind="breath", rate=1.6,
                        life=(60, 110), rise=0.25, drift=(0.35, 0.1), size=(1.2, 3.4),
                        spread=1.6, camera=view, seed=8604 + i)
    look.point("MistGlow", (-1.0, -22.0, Z + 1.2), color=(0.62, 0.2, 1.0), power=4000.0,
               radius=3.0)
    for y in range(-37, -30):
        print(f"S8_060 col x=-15 y={y} top={S5.top_at(w, -15, y, Z, 20)}")
    _hay(Z)
    floor_sw = _swords(Z)

    # ================= дракон с 1DEX1 =================
    path = [(F0, (-52.0, -50.0, Z + 30.0)), (20, (-24.0, -44.0, Z + 25.0)),
            (46, (4.0, -46.0, Z + 27.0)), (92, (46.0, -22.0, Z + 32.0)),
            (140, (66.0, 18.0, Z + 30.0)), (172, (44.0, 46.0, Z + 24.0)),
            (204, (31.0, 13.0, Z + 15.0)), (220, (29.0, -6.0, Z + 10.5)),
            (F1, (22.0, -34.0, Z + 16.0))]
    d = dragon.build("Dragon", location=path[0][1], facing=0.0, scale=S8.YOUNG_SCALE,
                     eye_glow=16.0)
    pos = dragon.fly(d, F0, F1, path, period=0.95, glide=[(20, 48), (192, 226)],
                     roar=[(200, 214)])
    sfx.at(22, "mob/enderdragon/growl2", obj=d.rig, vol=0.9, pitch=0.95)
    sfx.at(198, "synth/whoosh", obj=d.rig, vol=0.8, pitch=0.6)
    sfx.at(204, "mob/enderdragon/growl3", obj=d.rig, vol=1.0)
    dl = look.point("DragonGlow", (0, 0, 0), color=(0.62, 0.2, 1.0), power=0.0, radius=2.0)
    for f in range(F0, F1 + 1, 4):
        p = pos(f)
        dl.location = (p.x, p.y, p.z - 2.5)
        dl.keyframe_insert("location", frame=f)
    for f, e in ((F0, 0.0), (CUT_D, 0.0), (194, 9000.0), (210, 14000.0), (F1, 6000.0)):
        dl.data.energy = e
        dl.data.keyframe_insert("energy", frame=f)

    seat0 = S8.seat_matrix(d, F0)
    a = S7.dex(frame=F0, loc=tuple(seat0.translation), turn=0.0)
    S7.axe_in_hand_from_start(a, F0)
    S8.ride(a, d, F0, F1, step=2)
    keep = {k: v for k, v in S8.RIDE.items() if not k.endswith(".R") or k.startswith("leg")}
    AXE = {"arm_up.R": (-40, 0, -10), "arm_lo.R": (-46, 0, 0)}
    a.pose(F0, "kneel", extra={**keep, **AXE, "chest": (22, 0, 0), "head": (-10, 0, 0)})
    a.pose(204, "kneel", extra={**keep, **AXE, "chest": (26, 0, 0), "head": (10, 24, 0)},
           easing="EASE_IN_OUT")                     # смотрит вниз, на кухню
    a.face(F0, brows="angry", mouth=0.0, lids=0.25)
    a.life(F0, F1, seed=8605, amount=0.1, gaze=False)
    a.finish()

    # ================= Белый: прыжок со стены в стог =================
    wz = float(S5.top_at(w, math.floor(EDGE[0]), math.floor(EDGE[1]), Z, z_max=20))
    hay_top = float(Z + 2)
    print(f"S8_060 wall z={wz - Z:.2f} hay_top={hay_top - Z:.2f}")
    wh = S4.white(Z, bow_on_wall=False)
    bow = items.build("beliy_bow", obj_name="Beliy_bow8")
    items.hold(wh.ch, bow, "L", tilt=-10, twist=90)
    wh.place(F0, (EDGE[0], EDGE[1], wz), turn=180.0)
    wh._loc = (EDGE[0], EDGE[1], wz)
    wh.pose(F0, "idle", extra={**BOWL, "chest": (14, 0, 0), "head": (26, 0, 0)})
    wh.face(F0, brows="angry", mouth=0.0, lids=0.3)
    wh.pose(T_JUMP, "idle", extra={**BOWL, "chest": (8, 0, 0), "head": (10, 0, 0)},
            easing="EASE_IN_OUT")
    wh.pose(T_JUMP + 6, "crouch", extra=BOWL, easing="EASE_IN")
    f_off = T_JUMP + 8
    f_land = S8.leap(wh, f_off, (EDGE[0], EDGE[1], wz), (ON_HAY[0], ON_HAY[1], hay_top))
    n_air = f_land - f_off
    UP = {**BOWL, "arm_up.R": (-150, 0, -20), "arm_lo.R": (-10, 0, 0), "chest": (-8, 0, 0)}
    wh.pose(f_off + 1, "idle", extra=UP, easing="EASE_OUT")
    wh.pose(f_off + 5, "tuck", extra=BOWL, easing="EASE_OUT")            # ноги к груди
    wh.pose(f_off + 14, {**BOWL, "arm_up.R": (-70, 0, -70), "arm_lo.R": (-10, 0, 0),
                         "chest": (-4, 0, 0), "head": (16, 0, 0),
                         "leg_up.R": (-22, 0, 0), "leg_lo.R": (34, 0, 0),
                         "leg_up.L": (-36, 0, 0), "leg_lo.L": (50, 0, 0)},
            easing="EASE_IN_OUT")
    wh.pose(f_land - 5, {**BOWL, "arm_up.R": (-60, 0, -40), "arm_lo.R": (-10, 0, 0),
                         "chest": (10, 0, 0), "head": (6, 0, 0),
                         "leg_up.R": (-40, 0, 0), "leg_lo.R": (50, 0, 0),
                         "leg_up.L": (-40, 0, 0), "leg_lo.L": (50, 0, 0)}, easing="EASE_IN_OUT")
    wh.pose(f_land, "crouch", extra={**BOWL, "chest": (40, 0, 0), "head": (-16, 0, 0)},
            easing="EASE_OUT")
    wh.pose(f_land + 8, "crouch", extra={**BOWL, "chest": (30, 0, 0), "head": (-10, 0, 0)},
            easing="EASE_IN_OUT")
    wh.face(f_off, brows="angry", mouth=0.6, lids=0.0)
    wh.face(f_land + 4, brows="down", mouth=0.0, lids=0.2)
    sfx.mark(wh.rig, f_land, "land", amp=0.6)
    sfx.at(f_land, "dig/grass1", obj=wh.rig, vol=1.0, pitch=0.8)
    sfx.at(f_land + 1, "dig/grass3", obj=wh.rig, vol=0.7, pitch=0.7)
    particles.burst("HayBurst", (ON_HAY[0], ON_HAY[1], hay_top + 0.15), f_land, kind="chip",
                    count=28, speed=(1.5, 4.0), life=(18, 34), size=(0.16, 0.08),
                    gravity=-7.0, camera=view, seed=8606, radius=0.6)
    print(f"S8_060 leap n_air={n_air} land={f_land}")

    # ================= рыцари в цепях =================
    kn = []
    for i, (sk, x, y) in enumerate(KN):
        kz = S5.ground_z(x, y, w, Z)
        k = S5.knight(f"Chained{i}", sk, weapon="iron_sword", loc=(x, y, kz), turn=180.0,
                      frame=F0)
        k._loc = (x, y, kz)
        k.pose(F0, "kneel", extra={**PINNED, "chest": (14, 0, 0), "head": (22, 8 * (i - 1), 0)})
        k.face(F0, brows="down", mouth=0.0, lids=0.3)
        # глухой удар за спиной — оглядываются через плечо
        k.pose(f_land + 2 + 3 * i, "kneel",
               extra={**PINNED, "chest": (4, 0, -14), "head": (-16, -52, 0)}, easing="EASE_OUT")
        k.face(f_land + 4 + 3 * i, brows="up", mouth=0.3, lids=0.0)
        kn.append(k)
    loops = [S5.chain_loop(f"ChainLoopK{i}", k, 15.0 * S5.PX, rx=0.5, ry=0.16, width=0.08,
                           tile=0.3, frame=F0) for i, k in enumerate(kn)]

    # ================= Белый: две стрелы в цепь =================
    ch12 = Vector(((KN[1][1] + KN[2][1]) / 2, (KN[1][2] + KN[2][2]) / 2, 0.0))
    ch01 = Vector(((KN[0][1] + KN[1][1]) / 2, (KN[0][2] + KN[1][2]) / 2, 0.0))

    def aim_turn(p):
        return anim.Anim.heading(p.x - ON_HAY[0], p.y - ON_HAY[1])

    wh.pose(f_land + 14, "idle", extra={**BOWL, "head": (10, 0, 0)}, easing="EASE_IN_OUT")
    DOWN = {"chest": (12, 0, 0), "head": (6, 0, 0)}
    shots = []
    f = f_land + 16
    for j, cp in enumerate((ch12, ch01)):
        tn = aim_turn(cp) - 12.0
        wh.place(f, turn=tn)
        wh.pose(f, NOCK, easing="EASE_IN_OUT")
        wh.pose(f + 9, DRAW, extra=DOWN, easing="EASE_OUT")
        wh.pose(f + 13, DRAW, extra=DOWN)
        t_l = f + 14
        wh.pose(t_l + 2, LOOSE, extra=DOWN, easing="EASE_OUT")
        wh.face(f + 9, brows="angry", mouth=0.0, lids=0.45)
        shots.append((t_l, cp))
        f = t_l + 6
    wh.pose(f + 4, "idle", extra={**BOWL, "head": (6, 0, 0)}, easing="EASE_IN_OUT")
    wh.face(f + 4, brows=0, mouth=0.0, lids=0.15)

    # цепи между рыцарями: живут до попадания
    def link(p, q):
        def ends(fr):
            a1 = p.rig.matrix_world @ p.rig.pose.bones["chest"].head
            b1 = q.rig.matrix_world @ q.rig.pose.bones["chest"].head
            return a1, b1
        return ends

    # кадр рук/лука при выстреле нужен после того, как позы рыцарей готовы: время
    # попадания задаём заранее (стрела летит ~0,3 с), сами стрелы — ниже
    T_HIT = [t + 7 for t, _ in shots]
    T_CUT1, T_CUT2 = T_HIT
    print(f"S8_060 cut1={T_CUT1} cut2={T_CUT2}")

    # освобождение: кольцо лопается — руки рывком в стороны, искры, звенья
    T_FREE = {2: T_CUT1 + 5, 1: T_CUT2 + 5, 0: T_CUT2 + 9}
    T_UP = {}
    for i, k in enumerate(kn):
        tf = T_FREE[i]
        k.pose(tf - 4, "kneel", extra={**PINNED, "chest": (18, 0, 0), "head": (8, 0, 0)},
               easing="EASE_IN_OUT")
        k.pose(tf, "kneel", extra={"arm_up.R": (-30, 0, -78), "arm_lo.R": (-24, 0, 0),
                                   "arm_up.L": (-30, 0, 78), "arm_lo.L": (-24, 0, 0),
                                   "chest": (-8, 0, 0), "head": (-14, 0, 0)}, easing="EASE_OUT")
        k.face(tf, brows="angry", mouth=0.7, lids=0.0)
        S5.key_visible(loops[i], tf, False)
        sc.frame_set(tf)
        pc = k.rig.matrix_world @ k.rig.pose.bones["chest"].head
        particles.burst(f"LoopSparks{i}", tuple(pc), tf, kind="spark", count=16,
                        speed=(1.5, 3.5), life=(8, 16), size=(0.08, 0.03), gravity=-6.0,
                        camera=view, seed=8610 + i, radius=0.4)
        particles.burst(f"LoopLinks{i}", tuple(pc), tf, kind="chip", count=10,
                        speed=(1.0, 3.0), life=(14, 22), size=(0.1, 0.06), gravity=-12.0,
                        camera=view, seed=8620 + i, radius=0.35)
        sfx.at(tf, "block/chain/break1", obj=k.rig, vol=0.9, pitch=0.9 + 0.1 * i)
        # встаёт, растирает запястья, поднимает свой меч
        ts = tf + 8
        k.pose(ts, "crouch", extra={"arm_up.R": (-20, 0, -14), "arm_lo.R": (-40, 0, 0),
                                    "arm_up.L": (-20, 0, 14), "arm_lo.L": (-40, 0, 0)},
               easing="EASE_IN_OUT")
        k.pose(ts + 12, "idle", extra={"arm_up.R": (-34, 0, 18), "arm_lo.R": (-70, 0, 0),
                                       "arm_up.L": (-34, 0, -18), "arm_lo.L": (-70, 0, 0),
                                       "head": (16, 0, 0)}, easing="EASE_IN_OUT")
        k.face(ts + 6, brows=0, mouth=0.0, lids=0.15)
        tg = ts + 20
        k.pose(tg, "crouch", extra={"arm_up.R": (-62, 0, -4), "arm_lo.R": (-8, 0, 0),
                                    "head": (20, 0, 0)}, easing="EASE_IN_OUT")
        S5.key_visible(k.weapon, tg + 3, True)
        S5.key_visible(floor_sw[i], tg + 3, False)
        sfx.at(tg + 3, "item/armor/equip_iron1", obj=k.rig, vol=0.5, pitch=0.9 + 0.08 * i)
        k.pose(tg + 10, "hold", extra={"chest": (-2, 0, 0), "head": (-4, 0, 0)},
               easing="EASE_IN_OUT")
        k.face(tg + 8, brows="angry", mouth=0.0, lids=0.2)
        T_UP[i] = tg + 10
    # Кай кивает Белому через плечо
    kn[1].pose(T_UP[1] + 6, "hold", extra={"chest": (-2, 0, 8), "head": (6, 34, 0)},
               easing="EASE_IN_OUT")
    kn[1].face(T_UP[1] + 8, brows="angry", mouth=0.3, lids=0.1)
    print(f"S8_060 free={T_FREE} up={T_UP}")

    # Белый спрыгивает со стога и подходит к рыцарям
    wh.place(f + 6, turn=180.0)
    f_g = wh.hop_down(f + 8, 1.4, -2.0, height=0.35, n_air=10, land_pose="idle",
                      override=BOWL)
    gx, gy, _ = wh._loc
    f_w = wh.walk(f_g + 2, [(gx, gy, Z), (-14.7, -27.4, Z)], speed=3.0, override=BOWL)
    wh.pose(f_w + 6, "idle", extra={**BOWL, "head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    wh.face(f_w + 4, brows=0, mouth=0.3, lids=0.1)
    print(f"S8_060 beliy ground={f_g} walk_end={f_w}")

    for k in kn:
        k.life(F0, F1, seed=8640 + kn.index(k), amount=0.14, gaze=False)
        k.finish()
    wh.life(F0, F1, seed=8645, amount=0.1, gaze=False)
    wh.finish()
    S5.chain_line("ChainK12", F0, T_CUT1, link(kn[1], kn[2]), width=0.07, tile=0.3)
    S5.chain_line("ChainK01", F0, T_CUT2, link(kn[0], kn[1]), width=0.07, tile=0.3)

    # стрелы: от лука в цепь, рикошет в камни
    for j, ((t_l, cp), t_hit) in enumerate(zip(shots, T_HIT)):
        sc.frame_set(t_l)
        p0 = bow_tip(bow)
        sc.frame_set(t_hit)
        kp = link(kn[1], kn[2]) if j == 0 else link(kn[0], kn[1])
        e0, e1 = kp(t_hit)
        hitp = (e0 + e1) / 2
        arw = arrows.shot(f"ChainArrow{j}", tuple(p0), tuple(hitp), t_l,
                          time=(t_hit - t_l) / 24.0, stick=False, seed=8670 + j)
        dirv = Vector(arw["dir"])
        bounce = Vector((dirv.x + (0.5 if j == 0 else -0.5), dirv.y, abs(dirv.z) + 0.25))
        bounce.normalize()
        land = hitp + bounce * 2.6
        land.z = Z + 0.02
        arrows.shot(f"ChainArrowB{j}", tuple(hitp), tuple(land), t_hit, time=0.25,
                    sound=False, seed=8672 + j)
        particles.burst(f"ChainSparks{j}", tuple(hitp), t_hit, kind="spark", count=26,
                        speed=(2.0, 5.5), life=(6, 14), size=(0.1, 0.03), gravity=-8.0,
                        camera=view, seed=8630 + j, radius=0.08)
        li = look.point(f"ChainFlash{j}", tuple(hitp), color=(1.0, 0.8, 0.5), power=0.0,
                        radius=0.2)
        for fr, e in ((t_hit - 1, 0.0), (t_hit, 900.0), (t_hit + 4, 0.0)):
            li.data.energy = e
            li.data.keyframe_insert("energy", frame=fr)
        sfx.at(t_hit, "random/anvil_land", pos=tuple(hitp), vol=0.4, pitch=1.9)
        sfx.at(t_hit + 1, "block/chain/break2", pos=tuple(hitp), vol=1.0)

    # ================= кухня: Шеф и раненые =================
    gzk = S5.ground_z(DOOR[0], DOOR[1] - 1.0, w, Z)
    chef = character.build("Chef", "skins/04_shef.png")
    c = anim.Anim(chef)
    w1 = S5.knight("Wounded1", "knight_05", weapon=None)
    w2 = S5.knight("Wounded2", "knight_09", weapon=None)
    SUP_R = {"arm_up.R": (24, 0, -40), "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0)}
    LEAN_L = {"arm_up.L": (16, 0, 112), "arm_lo.L": (-12, 0, 0), "chest": (10, 0, 0),
              "head": (16, 0, 0), "arm_up.R": (-12, 0, 14), "arm_lo.R": (-70, 0, 0)}
    HURT = {"arm_up.R": (-30, 0, 24), "arm_lo.R": (-78, 0, 0), "arm_up.L": (-8, 0, 4),
            "arm_lo.L": (-12, 0, 0), "chest": (10, 0, 0), "head": (12, 0, 0)}
    GAP = 0.72
    cx0, cy0 = DOOR[0] + 0.3, DOOR[1] - 0.9
    cy1 = cy0 - 2.6
    c.place(F0, (cx0, cy0, gzk), turn=0.0)
    c._loc = (cx0, cy0, gzk)
    w1.place(F0, (cx0 - GAP, cy0, gzk), turn=0.0)
    w1._loc = (cx0 - GAP, cy0, gzk)
    c.pose(F0, "idle", extra=SUP_R)
    w1.pose(F0, "idle", extra=LEAN_L)
    f_c = c.walk(124, [(cx0, cy0, gzk), (cx0, cy1, gzk)], speed=0.95, override=SUP_R)
    w1.walk(124, [(cx0 - GAP, cy0, gzk), (cx0 - GAP, cy1, gzk)], speed=0.95,
            override=LEAN_L)
    c.face(F0, brows="down", mouth=0.0, lids=0.2)
    w1.face(F0, brows="down", mouth=0.2, lids=0.45)
    # второй раненый выходит из двери следом, держится за руку
    w2.place(F0, (DOOR[0], DOOR[1] + 1.0, gzk), turn=0.0)
    w2._loc = (DOOR[0], DOOR[1] + 1.0, gzk)
    w2.pose(F0, "idle", extra=HURT)
    f_w2 = w2.walk(120, [(DOOR[0], DOOR[1] + 1.0, gzk), (DOOR[0], DOOR[1] - 0.7, gzk),
                         (DOOR[0] + 0.8, DOOR[1] - 1.9, gzk)], speed=1.0, override=HURT)
    w2.face(F0, brows="down", mouth=0.0, lids=0.35)
    print(f"S8_060 chef walk_end={f_c} w2 walk_end={f_w2}")
    # дракон над крышей: все задирают головы
    for ch_a, base, dly in ((c, SUP_R, 0), (w1, LEAN_L, 3), (w2, HURT, 5)):
        t0 = max(206 + dly, (f_c if ch_a is not w2 else f_w2) + 2)
        ch_a.pose(t0, "idle", extra={**base, "head": (-38, -10, 0), "chest": (-4, 0, 0)},
                  easing="EASE_OUT")
        ch_a.face(t0 + 2, brows="up", mouth=0.6, lids=0.0)
        ch_a.pose(F1, "idle", extra={**base, "head": (-34, 16, 0), "chest": (-4, 0, 0)})
    c.face(222, brows="up", mouth=0.9, lids=0.0)
    gb = chef.rig.pose.bones["glasses"]
    PX = character.PX
    for fr, dy in ((F0, 0.0), (210, 0.0), (213, -0.35), (217, -1.125)):
        gb.location = (0, dy * PX, (-0.15 if dy else 0.0) * PX)
        gb.keyframe_insert("location", frame=fr)
    for ch_a, sd in ((c, 8650), (w1, 8651), (w2, 8652)):
        ch_a.life(F0, F1, seed=sd, amount=0.2, gaze=False)
        ch_a.finish()
    # кровь: капает с раненых на камни
    blood.drip("W1Drip", blood.wound_point(w1.rig, "chest", (0.1, 0.25, -0.12)), CUT_D - 10,
               F1 - 4, every=(6, 12), seed=8653)
    blood.drip("W2Drip", blood.wound_point(w2.rig, "arm_lo.L", (0.0, -0.3, 0.0)), CUT_D - 10,
               F1 - 4, every=(8, 14), seed=8654)

    # ================= камеры =================
    # A: из двора на юг, низко: рыцари, стена, Белый; вниз за прыжком
    look.camera_move(cams["A"], [
        (F0, (-12.8, -11.4, Z + 1.0), (-14.1, -33.0, Z + 9.0), 20),
        (f_off, (-12.8, -11.6, Z + 1.0), (-14.1, -33.0, Z + 8.6), 20),
        (f_land, (-12.8, -12.2, Z + 0.95), (-14.3, -31.5, Z + 3.6), 22),
        (CUT_B - 1, (-12.8, -12.5, Z + 0.95), (-14.4, -30.5, Z + 3.0), 22),
    ], shake=0.012, seed=8660)
    S5.jolt(cams["A"], f_land, amp=0.12, dur=14, seed=8661)
    # B: снизу спереди-слева: Белый на стоге с луком, за ним стена
    look.camera_move(cams["B"], [
        (CUT_B, (-12.3, -28.4, Z + 1.4), (ON_HAY[0], ON_HAY[1], hay_top + 1.25), 30),
        (CUT_C - 1, (-12.4, -28.6, Z + 1.45), (ON_HAY[0], ON_HAY[1], hay_top + 1.35), 32),
    ], shake=0.008, seed=8662)
    # C: спереди-сбоку на рыцарей
    look.camera_move(cams["C"], [
        (CUT_C, (-11.1, -20.5, Z + 1.55), (-15.3, -24.3, Z + 0.95), 24),
        (CUT_D - 1, (-11.4, -20.8, Z + 1.7), (-15.5, -24.6, Z + 1.3), 24),
    ], shake=0.01, seed=8663)
    # D: у кухни, на дверь; в конце камера задирается вслед дракону
    kd = [(CUT_D, (28.4, -5.0, Z + 1.4), (30.3, 7.0, Z + 2.6), 24),
          (196, (28.4, -4.9, Z + 1.4), (30.3, 7.5, Z + 3.4), 24)]
    for fr in range(200, 213, 4):
        p = pos(fr)
        kd.append((fr, (28.4, -4.9 + 0.02 * (fr - 196), Z + 1.4), (p.x, p.y, p.z - 0.5), 22))
    kd.append((F1, (28.4, -4.4, Z + 1.35), (p.x - 0.4, p.y + 0.5, p.z + 0.4), 22))
    look.camera_move(cams["D"], kd, ease="AUTO", shake=0.01, seed=8665)
    S5.jolt(cams["D"], 208, amp=0.08, dur=16, seed=8666)
    _ = random
    return dict(frames=(F0, F1))
