"""s10_010 · Рассвет (8 с = 192 кадра). Музыка «Mighty and Meek» (тихое начало).

A (1–72): с высоты, из-за поля: замок на горе в утреннем солнце, над ним
   тянется дым, в долине — дымка. Камера медленно опускается.
B (73–130): у травы, из-за выжженного кольца: в середине мягко светится
   фиолетовым. Справа медленно идёт 1DEX1 — весь в ранах, топор за спиной.
C (131–192): спереди-сбоку, камера пятится перед ним: идёт тяжело, голова
   опущена. Поднимает глаза — впереди свет. Останавливается у края кольца.
"""

import math

from mathutils import Vector

from mcfilm import look, sfx

from shots import s10_common as S10

F0, F1 = 1, 192
CUT_B = 73
CUT_C = 131
T_WALK = 6                   # трогается
T_LOOKUP = 150               # поднимает голову: впереди свет
SPEED = 0.92                 # устал: медленно


def build():
    env = S10.field(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10010)
    cams, view = env["cams"], env["view"]
    ring = S10.ground(S10.RING)
    p0 = S10.ground(S10.APPROACH)
    p1 = S10.ground(S10.STOP)
    turn = S10.heading(p0, p1)

    a = S10.dex(frame=F0, loc=tuple(p0), turn=turn)
    a.pose(F0, "idle", extra=S10.TIRED)
    a.face(F0, brows="sad", mouth=0.0, lids=0.35)
    f_end = a.walk(T_WALK, [tuple(p0), tuple(p1)], speed=SPEED, ease=0.6, extra=S10.TIRED)
    # поднимает глаза на свет: голова вверх, брови вверх
    a.face(T_LOOKUP, brows="up", mouth=0.05, lids=0.0)
    a.pose(f_end, "idle", extra={"chest": (4, 0, 0), "head": (14, 0, 0)}, easing="EASE_OUT")
    a.pose(F1, "idle", extra={"chest": (3, 0, 0), "head": (18, 0, 0)}, easing="EASE_IN_OUT")
    a.life(F0, F1, seed=10011, amount=0.35, blinks=True, gaze=False)
    a.finish()
    sfx.at(T_LOOKUP + 2, "synth/heartbeat", obj=env["egg"], vol=0.35, var=0.0, reach=2.0)

    # --- камеры ---
    fwd = (p1 - p0).xy.to_3d().normalized()               # куда он идёт (на запад)
    left = Vector((-fwd.y, fwd.x, 0.0))                   # его левая рука (к югу)
    # A: с высоты, из-за поля, на замок (подобрано пробами: 80 м за кольцом,
    # 70 м над полем — замок целиком над краем скалы)
    away = (ring - Vector((0.0, 2.0, ring.z))).xy.to_3d().normalized()   # от замка к кольцу
    side = Vector((-away.y, away.x, 0.0))
    castle = Vector((0.0, -6.0, ring.z + 84.0))
    a0 = ring + away * 80.0 + side * 20.0 + Vector((0, 0, 70.0))
    a1 = ring + away * 74.0 + side * 17.0 + Vector((0, 0, 63.0))
    look.camera_move(cams["A"], [
        (F0, tuple(a0), tuple(castle), 28),
        (CUT_B - 1, tuple(a1), tuple(castle + Vector((0, 0, -3.0))), 28),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10012)

    # B: у травы, из-за кольца: свет в кольце, справа идёт он
    to_castle = -away
    bis = (to_castle + fwd * -1.0).normalized()          # между замком и ним
    ca = ring - bis * 4.6 + Vector((0, 0, 0.9))
    lo = ca + bis * 20.0 + Vector((0, 0, 20.0 * math.tan(math.radians(9))))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(ca), tuple(lo), 19),
        (CUT_C - 1, tuple(ca + bis * 0.4), tuple(lo), 19),
    ], ease="EASE_IN_OUT", shake=0.006, seed=10014)

    # C: спереди-слева от него, камера пятится вместе с ним
    def at_f(f):
        import bpy
        bpy.context.scene.frame_set(f)
        return a.rig.matrix_world.translation.copy()
    keys = []
    for f in (CUT_C, 160, F1):
        p = at_f(min(f, f_end))
        cp = p + fwd * 3.3 + left * 1.25 + Vector((0, 0, 1.3))
        tg = p + Vector((0, 0, 1.2)) + fwd * 0.2
        keys.append((f, tuple(cp), tuple(tg), 45))
    look.camera_move(cams["C"], keys, ease="AUTO", shake=0.008, seed=10013)
    print(f"S10_010 идёт {T_WALK}→{f_end} (от {tuple(round(v, 2) for v in p0)} "
          f"до {tuple(round(v, 2) for v in p1)}), склейки {CUT_B}, {CUT_C}")
    return dict(frames=(F0, F1))
