"""s3_060 · ТЕНЬ и ПРИЗРАК (10 с = 240 кадров).

ТЕНЬ выходит из тени дерева, как из двери: чёрный дым стекает со ствола, и
из него шагает он, катана на спине. Стоп-кадр.
ПРИЗРАК проходит сквозь ствол дерева — полупрозрачный, плывёт над землёй.
Стоп-кадр.

Оба выходят НА камеру и замирают в 2,5–3 м от неё, лицом к зрителю. Раньше
камеры стояли у огня, за 10 м: Тень была двумя точками глаз, Призрак — спиной.
"""

import math

import bpy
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


def _along(tree, d, a, side=0.0):
    """Точка в a м от ствола к огню, side — вбок: (x, y)."""
    return tree[0] + d.x * a - d.y * side, tree[1] + d.y * a + d.x * side


def _rim(name, anim, spots, aim, *, energy, color):
    """Контровой свет только на персонажа: чёрный силуэт отделяется от леса."""
    only = bpy.data.collections.new(name + "Only")
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.parent == anim.rig:
            only.objects.link(ob)
    for k, loc in enumerate(spots):
        ld = bpy.data.lights.new(f"{name}{k}", "AREA")
        ld.energy, ld.color, ld.size = energy, color, 0.8
        ld.volume_factor = 0.0
        lo = bpy.data.objects.new(f"{name}{k}", ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.light_linking.receiver_collection = only
        lo.location = loc
        lo.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def build():
    S3.camp((F0, F1))
    S3.bench()
    present = ["agent", "creeper", "reaper", "infected"]
    sh_spot, gh_spot = S3.SPOTS["shadow"], S3.SPOTS["ghost"]
    t_sh = S3.tree_near(math.degrees(math.atan2(sh_spot[1], sh_spot[0])))
    t_gh = S3.tree_near(math.degrees(math.atan2(gh_spot[1], gh_spot[0])))
    cast = S3.crowd((F0, F1), present, seed=60)

    # --- Тень ---
    _, front, d = _from_tree(t_sh, sh_spot)
    d_sh = d                             # ниже d — уже от дерева Призрака
    # ровная полоса на блок ниже корней: 1,5..3,5 м от ствола — по ней и выходит
    p1 = _along(t_sh, d, 2.9)
    sz = S3.ground_z(*p1)
    p0 = (*_along(t_sh, d, 0.35), sz)
    c1 = _along(t_sh, d, 5.6, 0.6)
    to_cam = V.anim.Anim.heading(c1[0] - p1[0], c1[1] - p1[1])
    sh = V.build("shadow", loc=p0, turn=math.degrees(math.atan2(d.x, -d.y)), frame=F0)
    sh.pose(F0, "idle", extra={"chest": (10, 0, 0), "head": (14, 0, 0)})
    S0.show(sh.rig, T_SH, F1)
    f = sh.walk(T_SH + 4, [p0, (*p1, sz)], speed=1.5, extra={"chest": (6, 0, 0)})
    sh.place(f + 8, turn=to_cam)
    sh.pose(f + 6, "idle", extra={"head": (-6, 0, 0)})
    sh.pose(T_SH_FREEZE - 8, "idle", extra={"head": (-4, -8, 0), "chest": (0, -8, 0),
                                            "arm_up.R": (-30, 0, 20), "arm_lo.R": (-40, 0, 0)})
    S3.hold_still(sh, T_SH_FREEZE, 14)
    sh.life(F0, T_SH_FREEZE - 2, seed=61, amount=0.3, blinks=False, gaze=False)
    sh.life(T_SH_FREEZE + 16, F1, seed=62, amount=0.4, blinks=False, gaze=False)
    sh.finish()
    tz = sz
    _rim("ShadowRim", sh, [(*_along(t_sh, d, 2.3, 1.7), sz + 2.6), (*_along(t_sh, d, 2.3, -1.7), sz + 2.2)],
         (*p1, sz + 1.2), energy=45.0, color=(0.55, 0.62, 1.0))
    cam1 = S3.camera("Cam1", 28)
    cam2 = S3.camera("Cam2", 28)
    view = look.view_proxy([(F0, cam1), (T_CUT, cam2)])
    particles.smoke("ShadowDoor", (front.x - d.x * 0.6, front.y - d.y * 0.6, tz + 0.4),
                    (T_SH - 14, T_SH + 30), kind="dark_smoke", rate=22.0, life=(26, 44),
                    rise=0.5, drift=(0.0, 0.0), size=(0.6, 1.4), spread=0.5, camera=view,
                    seed=60)
    sfx.at(T_SH - 6, "portal/trigger", pos=(front.x, front.y, tz), vol=0.25, pitch=0.5)

    # --- Призрак ---
    # 1,9 м за стволом: ближе он ещё до выхода стоял голенью в нём (7–26)
    behind, front, d = _from_tree(t_gh, gh_spot, back=1.9)
    gx, gy = _along(t_gh, d, 2.6)
    gz = S3.ground_z(gx, gy)
    c2 = _along(t_gh, d, 5.4, 1.4)
    gh = V.build("ghost", loc=(behind.x, behind.y, S3.ground_z(behind.x, behind.y)),
                 turn=math.degrees(math.atan2(d.x, -d.y)), frame=F0)
    V.ghost(gh.ch, alpha=0.5)
    gh.pose(F0, "idle", extra={"arm_up.R": (-14, 0, -6), "arm_up.L": (-14, 0, 6),
                               "head": (6, 0, 0)})
    # плывёт по прямой сквозь ствол — ноги не идут, тело слегка покачивается
    gh.place(T_CUT - 24, (behind.x, behind.y, S3.ground_z(behind.x, behind.y) + 0.15))
    gh.place(T_GH + 16, (front.x, front.y, gz + 0.15), interp="LINEAR")
    gh.place(T_GH + 42, (gx, gy, gz + 0.15))
    gh.place(T_GH + 43, turn=math.degrees(math.atan2(d.x, -d.y)))
    gh.place(T_GH + 56, turn=V.anim.Anim.heading(c2[0] - gx, c2[1] - gy))
    V.hover(gh, F0, F1, height=0.0, amp=0.06, period=50, seed=63)
    gh.pose(T_GH + 44, "idle", extra={"arm_up.R": (-14, 0, -6), "arm_up.L": (-14, 0, 6),
                                      "head": (6, 0, 0)})
    gh.pose(T_GH_FREEZE - 8, "idle", extra={"head": (-6, 8, 8), "arm_up.R": (-60, 0, -20),
                                            "arm_lo.R": (-30, 0, 0)})
    S3.hold_still(gh, T_GH_FREEZE, 14)
    gh.life(F0, T_GH_FREEZE - 2, seed=64, amount=0.5, blinks=False, gaze=False)
    gh.finish(ground=False)
    sfx.at(T_GH, "ambient/cave/cave1", pos=(front.x, front.y, gz), vol=0.4)

    # камеры: напротив дерева, чуть сбоку; злодей выходит прямо на них
    S3.camera_move(cam1, [
        (F0, (*c1, sz + 0.95), (*_along(t_sh, d_sh, 1.0), sz + 1.5), 26),
        (T_SH + 30, (*c1, sz + 0.95), (*_along(t_sh, d_sh, 1.8), sz + 1.3), 28),
        (T_SH_FREEZE, (*_along(t_sh, d_sh, 5.4, 0.55), sz + 1.0), (*p1, sz + 1.35), 32),
        (T_CUT, (*_along(t_sh, d_sh, 5.4, 0.55), sz + 1.0), (*p1, sz + 1.35), 32),
    ], ease="EASE_IN_OUT", shake=0.01, seed=60)
    S3.camera_move(cam2, [
        (T_CUT, (*c2, gz + 1.9), (*_along(t_gh, d, 1.0), gz + 1.4), 28),
        (T_GH + 42, (*c2, gz + 1.8), (gx, gy, gz + 1.25), 30),
        (T_GH_FREEZE, (*_along(t_gh, d, 5.2, 1.3), gz + 1.8), (gx, gy, gz + 1.3), 32),
        (F1, (*_along(t_gh, d, 5.2, 1.3), gz + 1.8), (gx, gy, gz + 1.3), 32),
    ], ease="EASE_IN_OUT", shake=0.01, seed=61)
    S3.cuts([(F0, cam1), (T_CUT, cam2)])
    S3.freeze_tint(T_SH_FREEZE, V.COLOR["shadow"])
    S3.freeze_tint(T_GH_FREEZE, V.COLOR["ghost"])
    _ = cast
    return dict(frames=(F0, F1))
