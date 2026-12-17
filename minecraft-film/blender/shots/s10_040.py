"""s10_040 · Кивок (7 с = 168 кадров). «Mighty and Meek».

После вставки из Легенды — обратно к ним: такое же кольцо, такое же яйцо.
A (1–72): двое спереди, крупнее: Хранительница медленно кивает. 1DEX1
   улыбается сквозь слёзы.
B (73–121): камера плавно поднимается и отъезжает: кольцо на лугу, двое в
   нём, камера поворачивает туда, куда они смотрят — к горе.
C (122–168): с высоты, из-за поля: замок на вершине горы в утреннем свете,
   дым уходит в небо; камера медленно поднимается (кадр как в начале
   s10_010 — рамка всей сцены).
   (Смысл: драконы не уходят насовсем.)
"""

from mathutils import Vector

from mcfilm import grip, look, sfx

from shots import s10_common as S10

F0, F1 = 1, 168
CUT_B = 73
CUT_C = 122
T_NOD = 18                   # она кивает
T_SMILE = 34                 # он улыбается
BEATS = [10, 44, 84, 120, 156]


def build():
    env = S10.field(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10040, egg=False)
    cams, view = env["cams"], env["view"]
    sc = env["scene"]
    tdir, right = S10.TDIR, S10.RIGHT
    kp = S10.ground(S10.KNEEL_AT)

    a = S10.dex(frame=F0, loc=tuple(kp), turn=S10.kneel_turn())
    up = dict(S10.HOLD_END, head=(-28, -36, 0), chest=(-4, -8, 0))
    a.pose(F0, S10.KNEEL, extra=up)
    a.face(F0, brows="sad", mouth=0.08, lids=0.25)
    a.face(T_SMILE, brows="up", mouth=0.3, lids=0.35)            # улыбка, глаза щурятся
    a.pose(T_SMILE + 30, S10.KNEEL, extra=dict(up, head=(-18, -24, 0)), easing="EASE_IN_OUT")
    # снова смотрит на яйцо
    a.pose(CUT_B + 40, S10.KNEEL, extra=dict(S10.HOLD_END, head=(16, -4, 0)),
           easing="EASE_IN_OUT")
    a.pose(F1, S10.KNEEL, extra=dict(S10.HOLD_END, head=(20, 0, 0)), easing="EASE_IN_OUT")
    a.face(CUT_B + 40, brows="up", mouth=0.2, lids=0.2)
    a.life(F0, F1, seed=10041, amount=0.2, blinks=True, gaze=False)
    a.finish()
    held, glow = S10.held_egg(a, F0, view=view, F1=F1, beats=BEATS, seed=10040)

    # справа-сзади: перебор по коробкам тел — тут ни голова, ни рука не входят
    # в него, а ладонь достаёт до плеча (ближе — головы сталкиваются)
    stand = S10.ground(kp + right * 0.9 - tdir * 0.28)
    k = S10.keeper(frame=F0, loc=tuple(stand), turn=S10.heading(stand, kp + tdir * 0.8))
    rest = {"head": (30, 16, 0), "chest": (6, 6, 0),
            "arm_up.L": (-60, 0, -30), "arm_lo.L": (-20, 0, 0)}
    k.pose(F0, "hold", extra=rest)
    k.face(F0, brows=0, mouth=0.0, lids=0.15)
    # медленный кивок: вниз — вверх
    k.pose(T_NOD, "hold", extra=dict(rest, head=(44, 16, 0)), easing="EASE_IN_OUT")
    k.pose(T_NOD + 14, "hold", extra=rest, easing="EASE_IN_OUT")
    k.face(T_NOD + 16, brows=0, mouth=0.06, lids=0.2)            # тень улыбки
    k.pose(CUT_B + 40, "hold", extra=dict(rest, head=(20, 6, 0)), easing="EASE_IN_OUT")
    k.pose(F1, "hold", extra=dict(rest, head=(14, 0, 0), chest=(2, 2, 0)),
           easing="EASE_IN_OUT")
    k.life(F0, F1, seed=10042, amount=0.15, blinks=True, gaze=False)
    k.finish()

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    miss, depth = S10.hand_on_shoulder(k, "L", a, list(range(F0, F1 + 1)))
    miss_egg = S10.hug(a, held, list(range(F0, F1 + 1)))
    quiet.__exit__(None, None, None)
    sfx.at(T_SMILE + 2, "synth/heartbeat", obj=held, vol=0.4, var=0.0)

    mid = kp.lerp(stand, 0.5)
    ca = mid + tdir * 2.6 + right * 0.5 + Vector((0, 0, 0.85))
    look.camera_move(cams["A"], [
        (F0, tuple(ca), tuple(mid + Vector((0, 0, 1.22))), 33),
        (CUT_B - 1, tuple(ca + tdir * -0.25), tuple(mid + Vector((0, 0, 1.22))), 35),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10043)
    # B: кран вверх и назад: двое в кольце на лугу, камера поворачивает к горе
    castle = Vector((0.0, -6.0, kp.z + 84.0))
    to_castle = (castle - kp).xy.to_3d().normalized()
    cb0 = mid - to_castle * 3.2 + Vector((0, 0, 1.4))
    cbm = mid - to_castle * 8.0 + Vector((0, 0, 6.0))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cb0), tuple(mid + Vector((0, 0, 0.8))), 28),
        (CUT_C - 1, tuple(cbm), tuple(mid + to_castle * 6.0 + Vector((0, 0, 2.0))), 26),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10044)
    # C: замок на горе (84 м над полем). С луга и даже с 16 м над ним его
    # закрывает край скалы (проверено лучами) — видно только с высоты: точки
    # s10_010 A (74…80 м за кольцом, 63…70 м над полем), здесь в обратную
    # сторону — камера поднимается
    ring = S10.ground(S10.RING)
    away = (ring - Vector((0.0, 2.0, ring.z))).xy.to_3d().normalized()   # от замка к кольцу
    side = Vector((-away.y, away.x, 0.0))
    c0 = ring + away * 74.0 + side * 17.0 + Vector((0, 0, 63.0))
    c1 = ring + away * 80.0 + side * 20.0 + Vector((0, 0, 70.0))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(c0), tuple(castle + Vector((0, 0, -3.0))), 28),
        (F1, tuple(c1), tuple(castle), 28),
    ], ease="EASE_IN_OUT", shake=0.003, seed=10045)
    print(f"S10_040 промах ладони {miss:.3f} м (в теле {depth:.3f} м), кисти на яйце {miss_egg:.3f} м")
    return dict(frames=(F0, F1))
