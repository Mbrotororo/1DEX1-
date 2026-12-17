"""s10_030 · Хранительница (7 с = 168 кадров). «Mighty and Meek».

A (1–100): сзади-слева, низко: 1DEX1 на колене у кольца, яйцо у груди. Из
   тумана сзади-справа тихо подходит Хранительница с посохом, встаёт рядом и
   кладёт ладонь ему на правое плечо.
B (101–168): спереди-справа, снизу: он поднимает к ней глаза — в них слёзы;
   она смотрит сверху спокойно, прямо в глаза.

Дальше в монтаже — вставка из Легенды (s0_030, кадры 196–262): последний
дракон рассыпается в свет, на его месте в выжженном кольце — яйцо.
"""

from mathutils import Vector

from mcfilm import grip, look, sfx

from shots import s10_common as S10

F0, F1 = 1, 168
CUT_B = 101
T_WALK = 4
T_HAND = 84                  # ладонь на плече
T_LOOKUP = 112               # он поднимает глаза
BEATS = [30, 66, 124, 156]


def build():
    env = S10.field(F0, F1, "AB", [F0, CUT_B], seed=10030, egg=False)
    cams, view = env["cams"], env["view"]
    sc = env["scene"]
    tdir, right = S10.TDIR, S10.RIGHT
    kp = S10.ground(S10.KNEEL_AT)
    turn = S10.kneel_turn()

    # ------------------------------------------------ 1DEX1 на колене
    a = S10.dex(frame=F0, loc=tuple(kp), turn=turn)
    a.pose(F0, S10.KNEEL, extra=S10.HOLD_END)
    a.face(F0, brows="up", mouth=0.18, lids=0.2)
    a.pose(T_HAND - 4, S10.KNEEL, extra=dict(S10.HOLD_END, head=(14, 0, 0)))
    a.pose(T_HAND + 6, S10.KNEEL, extra=dict(S10.HOLD_END, head=(8, -10, 0)),
           easing="EASE_OUT")                                    # почувствовал руку
    a.face(T_HAND + 4, brows="up", mouth=0.05)
    # поднимает глаза к ней (она справа и выше): голова вверх и вправо
    up = dict(S10.HOLD_END, head=(-26, -34, 0), chest=(-4, -8, 0))
    a.pose(T_LOOKUP, S10.KNEEL, extra=up, easing="EASE_IN_OUT")
    a.pose(F1, S10.KNEEL, extra=dict(up, head=(-28, -36, 0)), easing="EASE_IN_OUT")
    a.face(T_LOOKUP, brows="sad", mouth=0.08, lids=0.25)
    a.life(F0, F1, seed=10031, amount=0.2, blinks=True, gaze=False)
    a.finish()
    held, glow = S10.held_egg(a, F0, view=view, F1=F1, beats=BEATS, seed=10030)

    # ------------------------------------------------ Хранительница
    # справа-сзади: перебор по коробкам тел — тут ни голова, ни рука не входят
    # в него, а ладонь достаёт до плеча (ближе — головы сталкиваются)
    stand = S10.ground(kp + right * 0.9 - tdir * 0.28)
    # ~2 м сзади-справа: дойти к ~70-му кадру (с 5 м доходила к 170-му — после
    # конца шота, и ладонь не доставала до плеча)
    start = S10.ground(stand + right * 0.8 - tdir * 1.85)
    k_turn = S10.heading(stand, kp + tdir * 0.8)
    k = S10.keeper(frame=F0, loc=tuple(start), turn=S10.heading(start, stand))
    k.face(F0, brows=0, mouth=0.0, lids=0.3)
    f_arr = k.walk(T_WALK, [tuple(start), tuple(stand)], speed=0.85, ease=0.7,
                   hold_item=True, extra={"chest": (2, 0, 0)})
    k.place(f_arr, tuple(stand), turn=k_turn)
    k.pose(f_arr, "hold", extra={"head": (16, 0, 0)}, easing="EASE_OUT")
    # левая рука — к его плечу (кисть точно ставит reach), голова к нему
    k.pose(T_HAND, "hold", extra={"head": (26, 14, 0), "chest": (6, 6, 0),
                                   "arm_up.L": (-60, 0, -30), "arm_lo.L": (-20, 0, 0)},
           easing="EASE_IN_OUT")
    k.pose(F1, "hold", extra={"head": (30, 16, 0), "chest": (6, 6, 0),
                               "arm_up.L": (-60, 0, -30), "arm_lo.L": (-20, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(T_LOOKUP + 6, brows=0, mouth=0.0, lids=0.15)
    k.life(F0, F1, seed=10032, amount=0.15, blinks=True, gaze=False)
    k.finish()

    # ладонь на правое плечо 1DEX1 сверху; рука приходит сверху-снаружи
    # (прямо — предплечье шло через его голову)
    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    miss, depth = S10.hand_on_shoulder(k, "L", a, list(range(T_HAND - 12, F1 + 1)), approach=12)
    miss_egg = S10.hug(a, held, list(range(F0, F1 + 1)))
    quiet.__exit__(None, None, None)
    sfx.at(T_HAND, "step/cloth1", obj=a.rig, vol=0.3, pitch=0.9)

    # ------------------------------------------------ камеры
    mid = kp.lerp(stand, 0.5)
    ca = kp - tdir * 3.0 - right * 1.6 + Vector((0, 0, 0.75))
    look.camera_move(cams["A"], [
        (F0, tuple(ca), tuple(mid + tdir * 0.8 + Vector((0, 0, 0.9))), 30),
        (CUT_B - 1, tuple(ca + tdir * 0.5 + Vector((0, 0, 0.05))),
         tuple(mid + tdir * 0.6 + Vector((0, 0, 1.0))), 32),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10033)
    # B: спереди-справа, снизу: оба лица в кадре — он поднимает глаза к ней,
    # она смотрит сверху; яйцо внизу кадра (вплотную снизу оно закрывало всё)
    cb = kp + tdir * 2.3 + right * 0.55 + Vector((0, 0, 0.62))
    faces = kp + right * 0.4 - tdir * 0.2 + Vector((0, 0, 1.35))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cb), tuple(faces), 32),
        (F1, tuple(cb - tdir * 0.2 + Vector((0, 0, 0.03))), tuple(faces + Vector((0, 0, 0.03))), 35),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10034)
    print(f"S10_030 Хранительница дошла {f_arr} (рука {T_HAND}), промах ладони {miss:.3f} м "
          f"(в теле {depth:.3f} м), "
          f"кисти на яйце {miss_egg:.3f} м")
    return dict(frames=(F0, F1))
