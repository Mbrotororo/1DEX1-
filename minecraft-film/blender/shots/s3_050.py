"""s3_050 · ЗАРАЖЁННЫЙ (8 с = 192 кадра).

Из тумана между деревьями выходит Заражённый — наполовину человек,
наполовину зомби. За ним в темноте загораются десятки зелёных глаз: его
орда. Крупно: человеческий глаз моргает, зомби-глаз — нет. Стоп-кадр в
зелёный.
"""

import math
import random

from mathutils import Vector

from mcfilm import look, sfx, villains as V

from shots import s3_common as S3

F0, F1 = 1, 192
T_EYES = 18            # глаза орды загораются (волной)
T_STOP = 118           # дошёл
T_BLINK = 140
T_FREEZE = 164


def _horde_spot_ok(x, y, placed, solid):
    """Зомби орды встаёт сюда: под ногами ровно (±0,35 м), вокруг тела и
    вытянутых рук (0,9 м во все стороны — повёрнут к костру) до 2 м над
    землёй нет ни блока, ни рельефа, до соседа не меньше 1,2 м."""
    z = S3.ground_z(x, y)
    for ox in (-0.35, 0.35):
        for oy in (-0.35, 0.35):
            if S3.ground_z(x + ox, y + oy) != z:
                return False
    for ox in (-0.9, -0.45, 0.0, 0.45, 0.9):
        for oy in (-0.9, -0.45, 0.0, 0.45, 0.9):
            for dz in (0.1, 0.7, 1.3, 1.9):
                if solid.at(x + ox, y + oy, z + dz) is not None:
                    return False
    return all(math.hypot(x - px, y - py) >= 1.2 for px, py in placed)


def build():
    S3.camp((F0, F1))
    S3.bench()
    dx, dy = S3.SPOTS["infected"]
    ix, iy, iz = S3.at(dx, dy)
    # идёт с востока, из темноты
    # по низине (ряд клеток dy 2,5..3,5 — на блок ниже поляны), посередине
    # ряда: южнее, над клетками dy < 2,5, поляна выше — рука и нога были бы в ней
    start = (S3.FIRE[0] + 9.0, S3.FIRE[1] + 3.05)
    cast = S3.crowd((F0, F1), ["agent", "creeper", "reaper"], seed=50,
                    look_at=(40, (start[0], start[1], iz + 1.5)))

    inf = V.build("infected", loc=(start[0], start[1], S3.ground_z(*start)),
                  turn=-90.0, frame=F0)        # лицом на запад, вдоль низины (рука не над поляной)
    inf.pose(F0, "idle")
    # по земле со ступеньками: заскакивает, а не идёт сквозь край блока
    # вдоль низины на запад, потом на юг — на свой блок поперёк края (заскакивает)
    path = S3.climb_path([(start[0] - S3.FIRE[0], start[1] - S3.FIRE[1]), (dx, 3.05), (dx, dy)])
    f = inf.walk(10, path, speed=1.6, extra={"chest": (8, 0, 0), "head": (6, 0, 0)},
                 override={"arm_up.L": (-70, 0, -6), "arm_lo.L": (-10, 0, 0)})
    # последний шаг — на юг; дальше поворот лицом к камере (крупный план глаз)
    inf.place(f + 9, turn=V.anim.Anim.heading(-1.25, -0.25))
    inf.pose(f + 4, "idle", extra={"head": (-4, 0, 0), "arm_up.L": (-20, 0, -4)})
    print(f"s3_050: arrive={f}")
    # смотрит в камеру; моргает только человеческий (правый) глаз
    inf.lids(T_BLINK - 1, 0.0, side="R")
    inf.lids(T_BLINK + 2, 1.0, side="R")
    inf.lids(T_BLINK + 5, 1.0, side="R")
    inf.lids(T_BLINK + 8, 0.0, side="R")
    inf.lids(T_BLINK, 0.0, side="L")
    S3.hold_still(inf, T_FREEZE, 14)
    inf.life(F0, T_FREEZE - 2, seed=51, amount=0.3, blinks=False, gaze=False)
    inf.finish()
    sfx.at(30, "mob/zombie/say", pos=(start[0], start[1], iz), vol=0.5, pitch=0.8)

    # орда: зомби стоят между деревьями на востоке, видны только глаза
    rnd = random.Random(52)
    k = 0
    from mcfilm.solid import Solid
    solid = Solid()
    placed = []
    for _ in range(2000):
        if k >= 22:
            break
        a = math.radians(rnd.uniform(-48, 34))
        r = rnd.uniform(11.0, 19.0)
        x = S3.FIRE[0] + r * math.cos(a)
        y = S3.FIRE[1] + r * math.sin(a)
        if any(math.hypot(x - t[0], y - t[1]) < 1.6 for t in S3.TREES):
            continue
        if not _horde_spot_ok(x, y, placed, solid):
            continue
        placed.append((x, y))
        z = S3.ground_z(x, y)
        zo = V.zombie(f"Horde{k}", (x, y, z), turn=S3.face_fire(x - S3.FIRE[0], y - S3.FIRE[1]),
                      eyes_glow=7.0)
        zo.pose(F0, V.ZOMBIE_ARMS if rnd.random() < 0.6 else "idle",
                extra={"head": (rnd.uniform(-6, 10), rnd.uniform(-20, 20), 0)})
        zo.life(F0, F1, seed=60 + k, amount=0.5, blinks=False, gaze=False)
        zo.finish()
        V.eyes_glow(zo.ch, T_EYES + int(r * 2.5) + rnd.randint(0, 10), strength=7.0, dur=4)
        k += 1
    for fr in (26, 70, 120):
        sfx.at(fr, "mob/zombie/say", pos=(S3.FIRE[0] + 14, S3.FIRE[1], iz), vol=0.3,
               pitch=rnd.uniform(0.7, 0.9))

    # камера у огня смотрит на восток, в темноту; в конце — его лицо
    cam = S3.camera("Cam", 26)
    fx, fy = S3.FIRE
    c0 = Vector((fx + 0.6, fy + 1.0, iz + 1.4))
    S3.camera_move(cam, [
        (F0, tuple(c0), (fx + 14, fy + 3.0, iz + 1.6), 26),
        (70, tuple(c0 + Vector((0.4, 0.2, 0.0))), (fx + 10, fy + 2.8, iz + 1.5), 30),
        (T_STOP, (ix - 1.9, iy - 0.4, iz + 1.6), (ix, iy, iz + 1.62), 30),
        (T_BLINK - 6, (ix - 1.25, iy - 0.25, iz + 1.66), (ix, iy, iz + 1.66), 40),
        (F1, (ix - 1.1, iy - 0.2, iz + 1.66), (ix, iy, iz + 1.66), 42),
    ], ease="EASE_IN_OUT", shake=0.01, seed=50)
    S3.freeze_tint(T_FREEZE, V.COLOR["infected"])
    _ = cast
    return dict(frames=(F0, F1))
