"""s8_050 · Дыхание (9 с = 216 кадров).

A (1–84): из двора у южной стены, на север: орда бредёт к башне яйца. Из-за
   башни вылетает дракон, пикирует низко над двором и выдыхает фиолетовое
   облако — волна катится по орде, зомби вспыхивают и падают.
B (85–150): на южной стене: скелеты с луками целятся в небо — дракон
   проносится над стеной, хвост сметает их, они рассыпаются в воздухе.
C (151–216): со двора вверх: дракон разворачивается над горящим замком,
   1DEX1 на спине поднимает топор; внизу клубится фиолетовое облако.
"""

import math
import random

from mathutils import Vector

from mcfilm import blood, dragon, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 216
CUT_B, CUT_C = 85, 151
T_BREATH = (44, 92)
WALL_Y = -34.85
SKELS = (14.0, 15.8, 17.6, 19.4)
T_TAIL = 112          # хвост проходит над стеной


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = env["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=35, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=8501)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3)], (F0, F1), seed=8502)
    rnd = random.Random(8503)

    # ================= дракон =================
    Y = S8.YOUNG_SCALE
    d = dragon.build("Dragon", location=(-6.0, 70.0, Z + 44.0), facing=0.0, scale=Y,
                     eye_glow=16.0)
    path = [(F0, (-6.0, 70.0, Z + 44.0)), (24, (-3.0, 34.0, Z + 32.0)),
            (T_BREATH[0], (0.0, 6.0, Z + 12.0)), (70, (3.0, -14.0, Z + 8.5)),
            (T_BREATH[1], (9.0, -25.0, Z + 15.0)), (T_TAIL - 8, (14.0, -32.0, Z + 17.4)),
            (T_TAIL + 6, (20.0, -43.0, Z + 18.0)),
            (140, (26.0, -58.0, Z + 22.0)), (172, (30.0, -36.0, Z + 28.0)),
            (F1, (8.0, -8.0, Z + 32.0))]
    pos = dragon.fly(d, F0, F1, path, period=0.95, glide=[(18, 40), (96, 124)],
                     roar=[(T_BREATH[0] - 4, T_BREATH[1])])
    sfx.at(T_BREATH[0] - 6, "mob/enderdragon/growl3", obj=d.rig, vol=1.0, pitch=0.9)
    sfx.at(T_BREATH[0], "mob/enderdragon/end", obj=d.rig, vol=0.35, pitch=1.6)
    sfx.at(T_TAIL - 6, "synth/whoosh", obj=d.rig, vol=0.9, pitch=0.6)
    sfx.at(186, "mob/enderdragon/growl1", obj=d.rig, vol=0.9)

    # дыхание: струи из пасти вперёд-вниз, на земле клубится облако
    hits = []
    for i, f in enumerate(range(T_BREATH[0], T_BREATH[1] + 1, 3)):
        nz = S8.nose(d, f)
        v = pos(f + 1) - pos(f - 1)
        v.z = 0.0
        v.normalize()
        dirv = (v * 1.0 + Vector((0, 0, -0.75))).normalized()
        particles.spray(f"Breath{i:02d}", tuple(nz), tuple(dirv), f, kind="breath", count=10,
                        speed=(8.0, 13.0), spread=16.0, life=(14, 24), size=(0.6, 2.6),
                        gravity=-2.0, camera=view, seed=8510 + i, radius=0.2, steps=6)
        g = nz + dirv * ((nz.z - Z) / max(0.2, -dirv.z))     # где струя у земли
        hits.append((f + 6, Vector((g.x, g.y, Z))))
        if i % 2 == 0:
            particles.burst(f"BreathPool{i:02d}", (g.x, g.y, Z + 0.4), f + 6, kind="breath",
                            count=8, speed=(0.6, 1.8), life=(50, 90), size=(1.4, 3.2),
                            gravity=0.15, camera=view, seed=8560 + i, radius=1.6)
    li = look.point("BreathGlow", (0, 0, 0), color=(0.62, 0.2, 1.0), power=0.0, radius=2.0)
    for f, e in ((T_BREATH[0] - 2, 0.0), (T_BREATH[0] + 4, 30000.0), (T_BREATH[1], 26000.0),
                 (T_BREATH[1] + 30, 6000.0), (F1, 3000.0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=f)
    for f, p in hits[::2]:
        li.location = (p.x, p.y, Z + 2.0)
        li.keyframe_insert("location", frame=f)

    # ================= орда во дворе =================
    zs = S5.horde("ZB", 14, (2.0, -22.0), F0,
                  lambda s, r: [(s[0] + r.uniform(-1.0, 1.0), s[1] + 7.0),
                                (s[0] + r.uniform(-2.0, 2.0), s[1] + 16.0)],
                  spread=(5.5, 3.5), speed=(0.8, 1.1), seed=8504, w=w, Z=Z)
    for k, z in enumerate(zs):
        # когда до него докатилась волна
        f_hit = None
        for f, p in hits:
            sc.frame_set(f)
            q = z.rig.matrix_world.translation
            if (Vector((q.x, q.y)) - p.xy).length < 3.2:
                f_hit = f
                break
        if f_hit is not None:
            z.pose(f_hit, "idle", extra={"arm_up.R": (-150, 0, 20), "arm_up.L": (-150, 0, -20),
                                         "head": (-30, 0, 0)}, easing="EASE_OUT")
            S5.mob_die(z, f_hit + 2, side=1 if k % 2 else -1, camera=view)
        z.finish()

    # ================= скелеты на стене =================
    top = Z + 15.0
    skels = []
    # где хвост и концы крыльев около стены (раз на кадр)
    parts = {}
    M = dragon.MPX * d.scale
    for fr in range(T_TAIL - 24, T_TAIL + 24):
        sc.frame_set(fr)
        mw = d.rig.matrix_world
        parts[fr] = [mw @ (d.rig.pose.bones[bn].matrix @ (Vector(off) * M))
                     for bn, off in (("tail6", (0, 5, 0)), ("tail9", (0, 5, 0)),
                                     ("tail11", (0, 5, 0)), ("wingtip.R", (-40, 0, 0)),
                                     ("wingtip.L", (40, 0, 0)))]
    for i, x in enumerate(SKELS):
        s = V.skeleton(f"WallSkel{i}", (x, WALL_Y, top), 0.0 + rnd.uniform(-10, 10), frame=F0)
        AIM = {"arm_up.L": (-100, 0, 0), "arm_lo.L": (0, 0, 0), "arm_up.R": (-96, 0, 20),
               "arm_lo.R": (-60, 0, 0), "head": (-30, 0, 0), "chest": (-14, 0, 0)}
        s.pose(F0, "idle", extra={"head": (-10, 0, 0)})
        s.place(CUT_B - 10, (x, WALL_Y, top), turn=180.0 + rnd.uniform(-20, 20))
        s.pose(CUT_B - 6, "idle", extra=AIM, easing="EASE_OUT")      # целится вверх
        # хвост сметает: когда ближе всего хвост/крыло — дуга наружу с кувырком
        best = (1e9, T_TAIL)
        for fr, qs in parts.items():
            for q in qs:
                dd = (q - Vector((x, WALL_Y, top + 1.2))).length
                if dd < best[0]:
                    best = (dd, fr)
        print(f"S8_050 skel{i} x={x} nearest={best[0]:.2f} at {best[1]}")
        f0 = best[1]
        x1, y1 = x + rnd.uniform(-1.5, 1.5) + 2.0, WALL_Y - rnd.uniform(7.0, 10.0)
        S8.toss(s, f0, f0 + 16, (x, WALL_Y, top), (x1, y1, top - 5.0), height=2.0, spin=0.0)
        s.tilt(f0, 0, 0)
        s.tilt(f0 + 14, rnd.choice((-1, 1)) * 200.0, rnd.uniform(-80, 80), interp="LINEAR")
        s.pose(f0 + 2, "knocked", easing="EASE_OUT")
        sc.frame_set(f0 + 13)
        p = s.rig.matrix_world @ s.rig.pose.bones["chest"].head
        particles.burst(f"SkelBones{i}", tuple(p), f0 + 14, kind="poof", count=14,
                        speed=(1.5, 4.0), life=(14, 26), size=(0.3, 0.12), gravity=-6.0,
                        camera=view, seed=8520 + i, radius=0.4)
        particles.burst(f"SkelChips{i}", tuple(p), f0 + 14, kind="chip", count=12,
                        speed=(2.0, 5.0), life=(16, 28), size=(0.14, 0.06), gravity=-12.0,
                        camera=view, seed=8530 + i, radius=0.3)
        S5.hide_from(s, f0 + 14)
        sfx.at(f0 + 1, "mob/skeleton/hurt1", obj=s.rig, vol=0.7)
        sfx.at(f0 + 14, "mob/skeleton/death", obj=s.rig, vol=0.6)
        blood.hurt(s, f0 + 1, dur=12, strength=0.5)
        s.finish()
        skels.append(s)

    # ================= 1DEX1 на спине =================
    seat0 = S8.seat_matrix(d, F0)
    a = S7.dex(frame=F0, loc=tuple(seat0.translation), turn=0.0)
    S7.axe_in_hand_from_start(a, F0)
    S8.ride(a, d, F0, F1, step=1)
    keep = {k: v for k, v in S8.RIDE.items() if not k.endswith(".R") or k.startswith("leg")}
    AXE = {"arm_up.R": (-40, 0, -10), "arm_lo.R": (-46, 0, 0)}
    a.pose(F0, "kneel", extra={**keep, **AXE, "chest": (24, 0, 0), "head": (-12, 0, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.25)
    a.pose(T_BREATH[0], "kneel", extra={**keep, **AXE, "chest": (30, 0, 0), "head": (6, 0, 0)},
           easing="EASE_IN_OUT")                    # смотрит вниз на орду
    a.pose(T_TAIL, "kneel", extra={**keep, **AXE, "chest": (20, 0, 0), "head": (-6, 30, 0)},
           easing="EASE_IN_OUT")                    # оглядывается на стену
    a.face(T_TAIL + 4, brows=0, mouth=0.4, lids=0.0)
    UPX = {"arm_up.R": (-170, 0, 12), "arm_lo.R": (-10, 0, 0)}
    a.pose(172, "kneel", extra={**keep, **UPX, "chest": (-6, 0, 0), "head": (-14, 0, 0)},
           easing="EASE_OUT")                       # топор вверх
    a.face(172, brows="angry", mouth=0.9, lids=0.0)
    a.pose(F1, "kneel", extra={**keep, **UPX, "arm_up.R": (-176, 0, 8), "chest": (-8, 0, 0),
                               "head": (-16, 0, 0)})
    sfx.at(172, "entity/player/attack/sweep", obj=a.rig, vol=0.6)
    a.life(F0, F1, seed=8505, amount=0.1, gaze=False)
    a.finish()

    # ================= камеры =================
    look.camera_move(cams["A"], [
        (F0, (9.0, -31.0, Z + 1.7), (0.0, 10.0, Z + 18.0), 26),
        (T_BREATH[0], (9.0, -31.5, Z + 1.7), (1.0, -6.0, Z + 6.0), 26),
        (CUT_B - 1, (9.5, -32.0, Z + 1.6), (3.0, -22.0, Z + 4.0), 26),
    ], shake=0.015, seed=8506)
    S5.jolt(cams["A"], T_BREATH[0] + 20, amp=0.18, dur=20, seed=8507)
    look.camera_move(cams["B"], [
        (CUT_B, (25.0, -33.4, top + 1.9), (14.5, -35.6, top + 2.8), 28),
        (T_TAIL - 6, (25.2, -33.3, top + 1.9), (15.0, -36.0, top + 3.4), 28),
        (CUT_C - 1, (25.4, -33.2, top + 2.0), (15.5, -40.0, top + 1.5), 28),
    ], shake=0.01, seed=8508)
    S5.jolt(cams["B"], T_TAIL, amp=0.25, dur=18, seed=8509)
    kc = []
    for f in list(range(CUT_C, F1, 8)) + [F1]:
        p = pos(f)
        kc.append((f, (-1.5, -13.0, Z + 1.1), (p.x, p.y, p.z + 0.5), 32))
    look.camera_move(cams["C"], kc, ease="AUTO", shake=0.01, seed=8510)
    return dict(frames=(F0, F1))
