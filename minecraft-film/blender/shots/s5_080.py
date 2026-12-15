"""s5_080 · Жнец и огненные стрелы (8 с = 192 кадра).

A (1–74): край площадки на юго-западе: Жнец в фиолетовой ауре поднимает
косу — из земли один за другим вылезают скелеты-лучники (комья земли,
фиолетовые искры).
B (75–128): из-за спин скелетов: наконечники стрел вспыхивают огнём —
залп дугой над стеной в сторону конюшни.
C (129–192): крыша конюшни: огненные стрелы втыкаются в черепицу, огонь
бежит по скату, валит дым. Внизу рыцари с вёдрами (бегут к колодцу).
"""

import random

from mcfilm import arrows, particles, sfx

from shots import s5_common as S5

F0, F1 = 1, 192
T_RAISE = 14
T_RISE0 = 24                     # первый скелет начинает вылезать
T_NOCK, T_LOOSE = 82, 100
T_CUT_B, T_CUT_C = 75, 129
ROOF = [(x, y) for y in (-24, -23, -22) for x in range(-38, -29, 2)]   # северный скат
ROOF_H = {-22: 9, -23: 10, -24: 11, -25: 12}

DRAW = {"chest": (-8, 18, 0), "head": (-14, -16, 0),
        "arm_up.L": (-118, 0, -6), "arm_lo.L": (-4, 0, 0),
        "arm_up.R": (-108, 0, 34), "arm_lo.R": (-62, 0, 0)}
LOOSE = dict(DRAW, **{"arm_up.R": (-100, 0, 10), "arm_lo.R": (-24, 0, 0)})


def build():
    env = S5.siege(F0, F1, moon_el=23.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(580)
    rx, ry = S5.REAPER_AT
    rz = S5.ground_z(rx, ry, w, Z)
    # куда смотрят: на конюшню
    turn = S5.anim.Anim.heading(-34.0 - rx, -27.0 - ry)

    reaper = S5.villain("reaper", loc=(rx, ry, rz), turn=turn, frame=F0)
    reaper.pose(F0, "idle", extra={"head": (-6, 0, 0)})
    reaper.pose(T_RAISE, "idle", extra={"arm_up.R": (-168, 0, -10), "arm_lo.R": (-6, 0, 0),
                                         "head": (-16, 0, 0), "chest": (-6, 0, 0)},
                easing="EASE_OUT")
    reaper.pose(T_RISE0 + 50, "idle", extra={"arm_up.R": (-160, 0, -10), "head": (-12, 0, 0)})
    reaper.pose(T_LOOSE - 6, "idle", extra={"arm_up.R": (-80, 0, -10), "head": (-6, 0, 0)},
                easing="EASE_IN_OUT")
    reaper.pose(T_LOOSE + 2, "idle", extra={"arm_up.R": (-100, 0, -40), "head": (-6, 0, 0)},
                easing="EASE_OUT")                          # косой — «пли!»
    reaper.face(T_RAISE, brows="angry")
    sfx.at(T_RAISE + 2, "mob/skeleton/say1",
           obj=reaper.rig, vol=0.2)
    reaper.life(F0, F1, seed=581, amount=0.3, blinks=False)
    reaper.finish()

    # скелеты вылезают из земли
    spots = [(rx - 3.2, ry + 1.2), (rx - 1.4, ry + 2.6), (rx + 1.6, ry + 2.4),
             (rx + 3.4, ry + 1.0), (rx - 4.8, ry - 0.2), (rx + 4.9, ry - 0.4),
             (rx - 2.4, ry - 1.4), (rx + 2.6, ry - 1.5)]
    skels, srcs = [], []
    for i, (x, y) in enumerate(spots):
        z = S5.ground_z(x, y, w, Z)
        t0 = T_RISE0 + i * 5 + rnd.randint(0, 3)
        a = S5.V.skeleton(f"Raised{i}", (x, y, z - 1.95), turn + rnd.uniform(-8, 8), frame=F0)
        a.pose(F0, "crouch", extra={"arm_up.R": (-170, 0, -10), "arm_up.L": (-170, 0, 10),
                                    "head": (-30, 0, 0)})
        a.place(t0, (x, y, z - 1.95))
        a.place(t0 + 16, (x, y, z), interp="BEZIER")
        a.pose(t0 + 10, "crouch", extra={"arm_up.R": (-150, 0, -30), "arm_up.L": (-150, 0, 30),
                                         "head": (-20, 0, 0)}, easing="EASE_OUT")
        a.pose(t0 + 22, "idle", extra={"head": (10, rnd.uniform(-20, 20), 0)},
               easing="EASE_OUT")
        a.pose(t0 + 34, "idle", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")
        particles.burst(f"Dirt{i}", (x, y, z + 0.1), t0 + 4, kind="chip", count=10,
                        speed=(1.0, 2.6), life=(10, 18), size=(0.09, 0.05), seed=582 + i)
        particles.burst(f"Soul{i}", (x, y, z + 0.4), t0 + 6, kind="aura_purple", count=6,
                        speed=(0.3, 0.9), life=(14, 24), size=(0.22, 0.08), gravity=-0.6,
                        seed=590 + i)
        sfx.at(t0 + 4, "dig/gravel1" if i % 2 else "dig/gravel2", pos=(x, y, z), vol=0.6)
        sfx.at(t0 + 14, "mob/skeleton/step2", pos=(x, y, z), vol=0.4)
        tl = T_LOOSE + rnd.randint(-2, 3)
        a.pose(T_NOCK + i, DRAW, easing="EASE_OUT")
        a.pose(tl - 1, DRAW)
        a.pose(tl + 2, LOOSE, easing="EASE_OUT")
        a.pose(tl + 20, "idle", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
        a.life(F0, F1, seed=600 + i, amount=0.2, blinks=False, gaze=False)
        a._free.append((F0, t0 + 16))
        a.finish(ground=False)
        skels.append(a)
        srcs.append(((x, y, z + 1.55), tl))

    # огонь на наконечниках перед выстрелом
    for i, ((x, y, z), tl) in enumerate(srcs):
        particles.burst(f"TipFire{i}", (x, y, z + 0.1), T_NOCK + 6, kind="spark", count=4,
                        speed=(0.1, 0.4), life=(8, 14), size=(0.05, 0.02), gravity=-1.0,
                        seed=610 + i)
    sfx.at(T_NOCK + 6, "fire/ignite", pos=(rx, ry, rz), vol=0.7)

    # залп огненными стрелами по крыше конюшни
    def roof_target(r):
        x, y = r.choice(ROOF)
        return (x + r.uniform(0.1, 0.9), y + r.uniform(0.1, 0.9), Z + ROOF_H[y] + 0.02)

    vol = []
    for i, (p, tl) in enumerate(srcs):
        vol += arrows.volley(f"FireVol{i}", [p], roof_target, tl, time=(1.5, 1.8), stagger=1,
                             fire=True, seed=620 + i, sound_every=2)
    t_land = T_LOOSE + 38
    cells = [(x, y, Z + ROOF_H[y]) for x, y in ROOF]
    rnd.shuffle(cells)
    arrows.fire_patch("StableRoof", cells, t_land, spread=3, seed=630)
    S5.smoke_columns(Z, [(-34.0, -23.0, Z + 11.0), (-30.0, -23.5, Z + 11.0)], (t_land + 8, F1),
                     seed=631)

    # рыцари внизу бегут (к колодцу) — массовка
    for i, (x, y) in enumerate(((-26.0, -17.0), (-24.4, -18.2), (-27.6, -16.0))):
        k = S5.knight(f"Bucket{i}", ("knight_03", "knight_05", "knight_07")[i], weapon=None,
                      loc=(x, y, Z), turn=90.0)
        k.pose(F0, "idle")
        k.walk(t_land + 6 + i * 4, [(x, y, Z), (x + 9.0, y - 0.5, Z)], speed=4.2, ease=0.2)
        k.life(F0, F1, seed=640 + i, amount=0.2, blinks=False)
        k.finish()

    # ================= камеры =================
    camA = S5.camera("CamA", 24)
    S5.look.camera_move(camA, [
        (F0, (rx + 3.6, ry - 4.6, rz + 0.5), (rx - 0.6, ry + 1.4, rz + 2.2), 24),
        (T_CUT_B - 1, (rx + 3.2, ry - 4.2, rz + 0.4), (rx - 0.8, ry + 1.6, rz + 2.0), 26),
    ], shake=0.01, seed=580)
    camB = S5.camera("CamB", 30)
    S5.look.camera_move(camB, [
        (T_CUT_B, (rx + 1.8, ry - 3.8, rz + 1.9), (-32.0, -30.0, Z + 20.0), 30),
        (T_CUT_C - 1, (rx + 1.2, ry - 3.4, rz + 2.1), (-32.0, -30.0, Z + 23.0), 26),
    ], shake=0.012, seed=581)
    camC = S5.camera("CamC", 28)
    S5.look.camera_move(camC, [
        (T_CUT_C, (-22.0, -13.5, Z + 7.0), (-34.0, -23.0, Z + 10.0), 28),
        (F1, (-22.5, -14.0, Z + 7.4), (-33.5, -23.0, Z + 10.6), 30),
    ], shake=0.01, seed=582)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    _ = vol
    return dict(frames=(F0, F1))
