"""s5_020 · Залп (8 с = 192 кадра).

A (1–64): на стене пятеро рыцарей с бело-голубыми луками натягивают тетиву —
залп! (камера вдоль строя лучников).
B (65–120): из-за спин лучников: туча стрел дугой летит над площадкой под
красной луной и дождём падает на орду у гребня.
C (121–192): у гребня, сбоку: стрелы втыкаются в землю, зомби падают и
рассыпаются дымом. В Херобрина летит стрела — он, не глядя, разрубает её
мечом в полуметре от лица. Глаза ровно светятся.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, arrows, look, particles, sfx, villains as V

from shots import s5_common as S5
from shots.s5_010 import LINE

F0, F1 = 1, 192
T_LOOSE = 36
T_CUT_B, T_CUT_C = 65, 121
T_SLICE = 150
ARCHERS = [(13.5, "knight_01"), (15.5, "knight_03"), (17.5, "knight_06"),
           (19.5, "knight_02"), (21.5, "knight_09")]

# лук натянут: левая рука с луком вперёд и вверх, правая тянет тетиву к щеке
DRAW = {"chest": (-8, 18, 0), "head": (-12, -16, 0),
        "arm_up.L": (-112, 0, -6), "arm_lo.L": (-4, 0, 0),
        "arm_up.R": (-104, 0, 34), "arm_lo.R": (-62, 0, 0)}
LOOSE = dict(DRAW, **{"arm_up.R": (-96, 0, 10), "arm_lo.R": (-24, 0, 0)})
NOCK = {"chest": (4, 6, 0), "head": (4, -6, 0), "arm_up.L": (-40, 0, -4),
        "arm_lo.L": (-20, 0, 0), "arm_up.R": (-36, 0, 18), "arm_lo.R": (-50, 0, 0)}


def build():
    env = S5.siege(F0, F1, moon_el=17.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(520)
    top = Z + 15.0

    # ================= лучники на стене =================
    srcs = []
    for i, (x, skin) in enumerate(ARCHERS):
        k = S5.knight(f"Archer{i}", skin, bow=True, loc=(x, -34.85, top), turn=-6.0 + i * 3)
        k.pose(F0, NOCK)
        k.pose(T_LOOSE - 20 + i, DRAW, easing="EASE_OUT")
        tl = T_LOOSE + rnd.randint(-2, 3)
        k.pose(tl - 1, DRAW)
        k.pose(tl + 2, LOOSE, easing="EASE_OUT")
        k.pose(tl + 16, NOCK, easing="EASE_IN_OUT")
        k.pose(tl + 34, DRAW, easing="EASE_OUT")          # второй залп
        k.pose(tl + 46, LOOSE, easing="EASE_OUT")
        k.pose(tl + 64, NOCK, easing="EASE_IN_OUT")
        k.life(F0, F1, seed=521 + i, amount=0.2, blinks=False)
        k.finish()
        srcs.append(((x, -35.4, top + 1.55), tl))
        srcs.append(((x, -35.4, top + 1.55), tl + 46))

    # ================= орда у гребня =================
    zs = []
    zpos = [(-3.2, -52.0), (-1.2, -53.6), (1.8, -52.4), (3.6, -54.0), (-5.6, -54.6),
            (5.4, -52.2), (-7.4, -51.6), (8.4, -53.2), (0.2, -55.8), (-3.0, -56.4),
            (6.8, -56.0), (-8.6, -55.4)]
    for i, (x, y) in enumerate(zpos):
        zz = S5.ground_z(x, y, w, Z)
        if i % 5 == 4:
            a = V.skeleton(f"ZS{i:02d}", (x, y, zz), 180.0, frame=F0)
            a.pose(F0, "idle", extra={"head": (-12, 0, 0)})
        else:
            a = V.zombie(f"ZS{i:02d}", (x, y, zz), 180.0 + rnd.uniform(-15, 15), frame=F0,
                         eyes_glow=4.0)
            a.pose(F0, V.ZOMBIE_ARMS, extra={"head": (-10, 0, 0)})
        a.life(F0, F1, seed=530 + i, amount=0.5, blinks=False, gaze=False)
        zs.append(a)

    # команда Херобрина стоит впереди
    team = {}
    for k in ("herobrine", "agent", "reaper", "double", "creeper"):
        ex, ey = LINE[k]
        a = V.build(k, f"{k}_s", loc=(ex, ey, S5.ground_z(ex, ey, w, Z)), turn=180.0,
                    frame=F0)
        a.pose(F0, "idle", extra={"head": (-14, 0, 0)})
        a.life(F0, F1, seed=540 + len(team), amount=0.3,
               blinks=k not in ("herobrine",), gaze=False)
        team[k] = a
    hb = team["herobrine"]

    # ================= стрелы =================
    def target(r):
        x = r.uniform(-9.0, 9.0)
        y = r.uniform(-57.0, -49.0)
        return (x, y, S5.ground_z(x, y, w, Z))

    vol = []
    for j, (p, f) in enumerate(srcs):
        for m in range(3):                         # с каждого лука — пучок
            q = (p[0] + rnd.uniform(-0.3, 0.3), p[1], p[2] + rnd.uniform(-0.1, 0.1))
            vol += arrows.volley(f"Vol{j:02d}_{m}", [q], target, f, time=(1.9, 2.3),
                                 stagger=2, seed=550 + j * 7 + m, sound_every=2)
    # попадания в зомби (4 штуки) — падают и исчезают дымом
    for n, i in enumerate((0, 2, 5, 9)):
        a = zs[i]
        x, y = zpos[i]
        f = T_CUT_C + 4 + n * 9
        p0 = (16.5 - n * 2.0, -35.4, top + 1.55)
        tgt = (x, y, S5.ground_z(x, y, w, Z) + 1.15)
        arw = arrows.shot(f"Hit{n}", p0, tgt, f - 48, time=2.0)
        arrows.hit_body(arw, a, "chest")
        S5.mob_die(a, f + 1, side=rnd.choice((-1, 1)))
    for a in zs:
        a.finish()

    # стрела в Херобрина: разрублена мечом в полуметре от лица
    hx, hy = LINE["herobrine"]
    hz = S5.ground_z(hx, hy, w, Z)
    near_face = (hx, hy + 0.65, hz + 1.65)
    arw = arrows.shot("HeroArrow", (17.5, -35.4, top + 1.55), near_face, T_SLICE + 2 - 46,
                      time=46 / 24.0, stick=False, sound=False)
    hb.swing(T_SLICE - 4, "slash", base="idle", speed=1.4)
    hb.pose(T_SLICE + 12, "idle", extra={"head": (-8, 0, 0)}, easing="EASE_IN_OUT")
    sfx.at(T_SLICE + 1, "item/shield/block1", obj=hb.rig, vol=0.6, pitch=1.5)
    particles.burst("SliceSpark", near_face, T_SLICE + 2, kind="spark", count=10,
                    speed=(1.0, 2.6), life=(6, 12), size=(0.08, 0.03))
    # половинки стрелы падают
    for s, side in enumerate((-1, 1)):
        h = arrows.shot(f"HeroArrowHalf{s}", near_face,
                        (hx + side * 0.9, hy + 0.9, hz + 0.05), T_SLICE + 2, time=0.5,
                        sound=False, quiver=False)
        h.scale = (0.5, 0.5, 0.5)
    hb.face(T_SLICE + 6, brows="angry")
    for a in team.values():
        a.finish()

    # ================= камеры =================
    camA = S5.camera("CamA", 30)
    look.camera_move(camA, [
        (F0, (24.2, -34.2, top + 1.7), (12.0, -35.6, top + 1.6), 30),
        (T_CUT_B - 1, (24.0, -34.3, top + 1.75), (12.5, -36.2, top + 2.0), 32),
    ], ease="EASE_IN_OUT", shake=0.01, seed=520)
    camB = S5.camera("CamB", 26)
    look.camera_move(camB, [
        (T_CUT_B, (17.0, -31.8, top + 4.6), (2.0, -56.0, Z - 2.0), 26),
        (T_CUT_C - 1, (16.6, -32.6, top + 4.3), (1.0, -54.0, Z - 1.0), 28),
    ], ease="EASE_IN_OUT", shake=0.012, seed=521)
    camC = S5.camera("CamC", 32)
    look.camera_move(camC, [
        (T_CUT_C, (-6.8, -46.6, hz + 1.3), (hx + 1.0, hy - 1.5, hz + 1.2), 32),
        (T_SLICE - 6, (-5.6, -47.4, hz + 1.45), (hx, hy, hz + 1.55), 40),
        (F1, (-5.2, -47.6, hz + 1.5), (hx, hy, hz + 1.6), 44),
    ], ease="EASE_IN_OUT", shake=0.012, seed=522)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    _ = (math, Vector, anim)
    return dict(frames=(F0, F1))
