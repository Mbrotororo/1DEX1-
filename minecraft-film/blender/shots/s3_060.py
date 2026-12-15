"""s3_060 · ТЕНЬ и ПРИЗРАК (10 с = 240 кадров).

ТЕНЬ выходит из тени дерева, как из двери: чёрный дым стекает со ствола, и
из него шагает он, катана на спине. Стоп-кадр.
ПРИЗРАК проходит сквозь ствол дерева — полупрозрачный, плывёт над землёй.
Стоп-кадр.
"""

import math

from mathutils import Vector

from mcfilm import look, particles, sfx, villains as V

from shots import s0_common as S0
from shots import s3_common as S3

F0, F1 = 1, 240
T_SH = 30              # Тень выходит
T_SH_FREEZE = 104
T_CUT = 120
T_GH = 134             # Призрак входит в ствол
T_GH_FREEZE = 210


def _from_tree(tree, spot, back=0.9):
    """Точка за стволом (со стороны леса) и точка у ствола (со стороны огня)."""
    tx, ty, _ = tree
    sx, sy = S3.FIRE[0] + spot[0], S3.FIRE[1] + spot[1]
    d = Vector((sx - tx, sy - ty, 0)).normalized()
    behind = Vector((tx, ty, 0)) - d * back
    front = Vector((tx, ty, 0)) + d * 1.35
    return behind, front, d


def build():
    S3.camp((F0, F1))
    S3.bench()
    present = ["agent", "creeper", "reaper", "infected"]
    sh_spot, gh_spot = S3.SPOTS["shadow"], S3.SPOTS["ghost"]
    t_sh = S3.tree_near(math.degrees(math.atan2(sh_spot[1], sh_spot[0])))
    t_gh = S3.tree_near(math.degrees(math.atan2(gh_spot[1], gh_spot[0])))
    cast = S3.crowd((F0, F1), present, seed=60)

    # --- Тень ---
    behind, front, d = _from_tree(t_sh, sh_spot, back=0.2)
    sx, sy, sz = S3.at(*sh_spot)
    turn0 = math.degrees(math.atan2(d.x, -d.y))
    sh = V.build("shadow", loc=(front.x - d.x * 1.0, front.y - d.y * 1.0,
                                S3.ground_z(front.x, front.y)), turn=turn0, frame=F0)
    sh.pose(F0, "idle", extra={"chest": (10, 0, 0), "head": (14, 0, 0)})
    S0.show(sh.rig, T_SH, F1)
    p0 = (front.x - d.x * 1.0, front.y - d.y * 1.0, S3.ground_z(front.x, front.y))
    f = sh.walk(T_SH + 4, [p0, (front.x, front.y, p0[2]), (sx, sy, sz)], speed=1.5,
                extra={"chest": (6, 0, 0)})
    sh.place(f, turn=S3.face_fire(*sh_spot))
    sh.pose(f + 6, "idle", extra={"head": (-6, 0, 0)})
    sh.pose(T_SH_FREEZE - 8, "idle", extra={"head": (-8, -20, 0), "chest": (0, -8, 0),
                                            "arm_up.R": (-30, 0, 20), "arm_lo.R": (-40, 0, 0)})
    S3.hold_still(sh, T_SH_FREEZE, 14)
    sh.life(F0, T_SH_FREEZE - 2, seed=61, amount=0.3, blinks=False, gaze=False)
    sh.life(T_SH_FREEZE + 16, F1, seed=62, amount=0.4, blinks=False, gaze=False)
    sh.finish()
    tz = S3.ground_z(t_sh[0], t_sh[1])
    cam1 = S3.camera("Cam1", 28)
    cam2 = S3.camera("Cam2", 28)
    view = look.view_proxy([(F0, cam1), (T_CUT, cam2)])
    particles.smoke("ShadowDoor", (front.x - d.x * 0.6, front.y - d.y * 0.6, tz + 0.4),
                    (T_SH - 14, T_SH + 30), kind="dark_smoke", rate=22.0, life=(26, 44),
                    rise=0.5, drift=(0.0, 0.0), size=(0.6, 1.4), spread=0.5, camera=view,
                    seed=60)
    sfx.at(T_SH - 6, "portal/trigger", pos=(front.x, front.y, tz), vol=0.25, pitch=0.5)

    # --- Призрак ---
    behind, front, d = _from_tree(t_gh, gh_spot, back=1.6)
    gx, gy, gz = S3.at(*gh_spot)
    gh = V.build("ghost", loc=(behind.x, behind.y, S3.ground_z(behind.x, behind.y)),
                 turn=math.degrees(math.atan2(d.x, -d.y)), frame=F0)
    V.ghost(gh.ch, alpha=0.5)
    gh.pose(F0, "idle", extra={"arm_up.R": (-14, 0, -6), "arm_up.L": (-14, 0, 6),
                               "head": (6, 0, 0)})
    # плывёт по прямой сквозь ствол — ноги не идут, тело слегка покачивается
    pts = [(behind.x, behind.y), (front.x, front.y), (gx, gy)]
    gh.place(T_GH - 30, (pts[0][0], pts[0][1], S3.ground_z(*pts[0]) + 0.15))
    gh.place(T_GH + 40, (pts[1][0], pts[1][1], S3.ground_z(*pts[1]) + 0.15), interp="LINEAR")
    gh.place(T_GH_FREEZE - 8, (gx, gy, gz + 0.15))
    gh.place(T_GH_FREEZE - 7, turn=S3.face_fire(*gh_spot))
    V.hover(gh, F0, F1, height=0.0, amp=0.06, period=50, seed=63)
    gh.pose(T_GH_FREEZE - 8, "idle", extra={"head": (-10, 16, 8), "arm_up.R": (-60, 0, -20),
                                            "arm_lo.R": (-30, 0, 0)})
    S3.hold_still(gh, T_GH_FREEZE, 14)
    gh.life(F0, T_GH_FREEZE - 2, seed=64, amount=0.5, blinks=False, gaze=False)
    gh.finish(ground=False)
    sfx.at(T_GH, "ambient/cave/cave1", pos=(front.x, front.y, gz), vol=0.4)

    # камеры: 1 — у огня на дерево Тени; 2 — сбоку от дерева Призрака
    fx, fy = S3.FIRE
    ax, ay = t_sh[0], t_sh[1]
    c1 = Vector((fx, fy, 0)) + (Vector((sx, sy, 0)) - Vector((ax, ay, 0))).normalized() * 0.8
    S3.camera_move(cam1, [
        (F0, (c1.x, c1.y, sz + 1.5), (ax, ay, tz + 1.4), 26),
        (T_SH + 30, (c1.x, c1.y, sz + 1.45), ((ax + sx) / 2, (ay + sy) / 2, sz + 1.3), 28),
        (T_SH_FREEZE, (c1.x + 0.2, c1.y + 0.2, sz + 1.5), (sx, sy, sz + 1.5), 34),
        (T_CUT, (c1.x + 0.2, c1.y + 0.2, sz + 1.5), (sx, sy, sz + 1.5), 34),
    ], ease="EASE_IN_OUT", shake=0.01, seed=60)
    side = Vector((-d.y, d.x, 0))
    tx2, ty2 = t_gh[0], t_gh[1]
    tz2 = S3.ground_z(tx2, ty2)
    # дальше в сторону: Призрак идёт от дерева к огню мимо камеры —
    # при 3 м сбоку он проходил в метре от объектива и закрывал кадр
    c2 = Vector((tx2, ty2, 0)) + d * 2.4 + side * 4.4
    S3.camera_move(cam2, [
        (T_CUT, (c2.x, c2.y, tz2 + 1.5), (tx2, ty2, tz2 + 1.2), 28),
        (T_GH + 50, (c2.x, c2.y, tz2 + 1.4), (front.x, front.y, tz2 + 1.2), 28),
        (T_GH_FREEZE, (c2.x + d.x * 0.3, c2.y + d.y * 0.3, tz2 + 1.55), (gx, gy, gz + 1.4), 30),
        (F1, (c2.x + d.x * 0.3, c2.y + d.y * 0.3, tz2 + 1.55), (gx, gy, gz + 1.4), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=61)
    S3.cuts([(F0, cam1), (T_CUT, cam2)])
    S3.freeze_tint(T_SH_FREEZE, V.COLOR["shadow"])
    S3.freeze_tint(T_GH_FREEZE, V.COLOR["ghost"])
    _ = cast
    return dict(frames=(F0, F1))
