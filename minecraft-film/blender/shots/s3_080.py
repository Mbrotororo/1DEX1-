"""s3_080 · МАСКА (9 с = 216 кадров).

Маска появляется на верхушке тёмного дуба, прыгает с кроны на крону и
последним прыжком — сальто — приземляется у костра. Встаёт, поворачивается
к огню и по-смайликовски наклоняет голову набок. Стоп-кадр в лаймовый.
"""

import math

from mathutils import Vector

from mcfilm import sfx, villains as V

from shots import s3_common as S3

F0, F1 = 1, 216
J1 = 20                 # прыжок с кроны на крону
J2 = 70                 # сальто вниз, к костру
DUR_J1, DUR_J2 = 30, 34
T_CUT = J2 + 22         # склейка в воздухе
T_TILT = 146
T_FREEZE = 180


def _pick_trees():
    sx, sy = S3.SPOTS["mask"]
    ang = math.degrees(math.atan2(sy, sx))
    t2 = S3.tree_near(ang, r_max=14.0, r_min=8.0) or S3.tree_near(ang + 25, 16.0, 8.0)
    t1 = None
    for da in (22, -22, 40, -40, 60):
        t1 = S3.tree_near(ang + da, r_max=24.0, r_min=13.0)
        if t1 is not None and math.hypot(t1[0] - t2[0], t1[1] - t2[1]) < 11.0:
            break
    return t1, t2


def _leaf_top(x, y):
    """Верх листвы/ствола тёмного дуба в столбце (x, y) или None."""
    from mcfilm import blocks as B
    bx, by = math.floor(x), math.floor(y)
    top = None
    for w, _ob in B.BUILT:
        for bz in range(0, 400):
            b = w.blocks.get((bx, by, bz))
            if b is not None and b[0] in ("dark_oak_leaves", "dark_oak_log"):
                top = bz + 1 if top is None else max(top, bz + 1)
    return top


def _clear(a, b, step=0.1):
    """Между a и b нет ни одного блока (листва тоже закрывает вид)."""
    from mcfilm import blocks as B
    d = b - a
    n = max(1, int(d.length / step))
    for i in range(1, n):
        q = a + d * (i / n)
        key = (math.floor(q.x), math.floor(q.y), math.floor(q.z))
        for w, _ob in B.BUILT:
            bl = w.blocks.get(key)
            if bl is not None and bl[0] not in ("short_grass", "fern", "dead_bush"):
                return False
    return True


def _crown_edge(t, reach=1.6):
    """Точка на верху кроны дерева t, сдвинутая к костру насколько можно:
    под стопой (±0,3 м) листва одного верха, не ниже верха над стволом
    больше чем на блок. Высота — по листве под ногами (у кроны бывают
    одиночные блоки выше: по ним Маска висела в 2 м над листвой)."""
    fx, fy = S3.FIRE
    d = Vector((fx - t[0], fy - t[1], 0.0)).normalized()
    z_c = _leaf_top(t[0], t[1]) or S3.tree_top(t)
    best = None
    k = 0.0
    while k <= reach + 1e-6:
        x, y = t[0] + d.x * k, t[1] + d.y * k
        tops = [_leaf_top(x + ox, y + oy) for ox in (-0.3, 0.3) for oy in (-0.3, 0.3)]
        if tops[0] is not None and all(z == tops[0] for z in tops) and tops[0] >= z_c - 1:
            best = (x, y, float(tops[0]))
        k += 0.1
    return best or (t[0], t[1], float(z_c))


def build():
    S3.camp((F0, F1))
    S3.bench()
    present = [k for k in S3.ORDER if k != "mask"]
    sdx, sdy = S3.SPOTS["mask"]
    spot = S3.at(sdx, sdy)
    cast = S3.crowd((F0, F1), present, seed=80, look_at=(J2 + 8, spot))

    t1, t2 = _pick_trees()
    # на краю кроны со стороны костра (из середины снизу её не видно);
    # первая крона — та, где Маску видно от костра (камера 1 стоит у огня
    # напротив второй кроны): раньше первая была в 22 м за чужой кроной
    p2 = _crown_edge(t2)
    fx0, fy0 = S3.FIRE
    aw = (Vector((fx0, fy0, 0)) - Vector((t2[0], t2[1], 0))).normalized()
    cq = Vector((fx0, fy0, 0)) + aw * 2.2 + Vector((aw.y, -aw.x, 0)) * 1.5
    cq.z = S3.GZ + 1.1
    sx_, sy_ = S3.SPOTS["mask"]
    ang0 = math.degrees(math.atan2(sy_, sx_)) + 22.0
    cands = []
    for t in S3.TREES:
        r_ = math.hypot(t[0] - fx0, t[1] - fy0)
        d2 = math.hypot(t[0] - t2[0], t[1] - t2[1])
        if t is t2 or not (10.0 <= r_ <= 24.0 and 4.0 <= d2 <= 11.0):
            continue
        da = abs(((math.degrees(math.atan2(t[1] - fy0, t[0] - fx0)) - ang0 + 180) % 360) - 180)
        cands.append((da, t))
    for _da, t in sorted(cands):
        q = _crown_edge(t)
        if all(_clear(cq, Vector(q) + Vector((0, 0, h_))) for h_ in (0.9, 1.3)):
            t1 = t
            break
    p1 = _crown_edge(t1)
    print(f"S3_080 кроны: {t1} → {t2}, прыжок {math.hypot(p1[0] - p2[0], p1[1] - p2[1]):.1f} м, "
          f"верх {p1[2]:.0f} / {p2[2]:.0f}")

    def near(prev, new):            # тот же угол, но ближайший к prev (без лишнего оборота)
        return prev + ((new - prev + 180) % 360 - 180)

    h1 = V.anim.Anim.heading(p2[0] - p1[0], p2[1] - p1[1])
    m = V.build("mask", loc=p1, turn=h1, frame=F0)
    # на кроне: сидит на корточках, смотрит вниз на лагерь
    m.pose(F0, "crouch", extra={"head": (22, 0, 0)})
    m.pose(J1 - 8, "crouch", extra={"head": (6, 0, 0)})
    sfx.at(F0 + 4, "step/grass", obj=m.rig, vol=0.35)
    d12 = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    m.jump(J1, height=1.9, dist=d12, dur=DUR_J1, dz=p2[2] - p1[2], land_pose="crouch")
    sfx.at(J1 + 6 + DUR_J1, "step/grass", obj=m.rig, vol=0.6)
    # на второй кроне — разворот к костру и прыжок вниз с сальто
    h = near(h1, V.anim.Anim.heading(spot[0] - p2[0], spot[1] - p2[1]))
    m.place(J1 + 6 + DUR_J1 + 4, turn=h1)      # в прыжке корпус не крутится
    m.place(J2 - 6, turn=h)
    d2s = math.hypot(spot[0] - p2[0], spot[1] - p2[1])
    end = m.jump(J2, height=1.4, dist=d2s, dur=DUR_J2, dz=spot[2] - p2[2], spin=360,
                 tuck=True, land_pose="crouch")
    f_land = J2 + 6 + DUR_J2
    sfx.at(J2 + 10, "synth/whoosh", obj=m.rig, vol=0.7, pitch=1.1)
    # приземление «как супергерой»: рука в землю, меч отведён
    m.pose(f_land, "crouch", extra={"arm_up.L": (-30, 0, 40), "arm_lo.L": (-10, 0, 0),
                                    "arm_up.R": (-40, 0, -50), "head": (20, 0, 0),
                                    "drop": 3})
    m.pose(f_land + 10, "crouch", extra={"arm_up.L": (-28, 0, 38), "arm_up.R": (-38, 0, -48),
                                         "head": (-4, 0, 0), "drop": 3})
    m.pose(end + 14, "hold", easing="EASE_IN_OUT")
    m.place(end + 14, turn=h)
    m.place(end + 30, turn=near(h, S3.face_fire(sdx, sdy)))
    # наклон головы набок (смайлик): медленно, потом чуть обратно
    m.bone_rot("head", T_TILT, (0, 0, 0))
    m.bone_rot("head", T_TILT + 10, (-6, 8, 28), easing="EASE_OUT")
    m.bone_rot("head", T_FREEZE - 2, (-6, 8, 31))
    m.life(end + 14, T_TILT - 4, seed=81, amount=0.3, blinks=False, gaze=False)
    V.alive(m, end + 16, T_FREEZE - 6, seed=82)
    S3.hold_still(m, T_FREEZE, 14)
    m.finish()
    # приземление в присед: стопы на земле, а не в ней
    m.lift_contact(J2 + 6 + DUR_J2 - 2, end + 16, smooth=1)

    # камера 1: у костра, снизу вверх на кроны — ведёт прыжки
    fx, fy = S3.FIRE
    gz = S3.GZ
    away = (Vector((fx, fy, 0)) - Vector((t2[0], t2[1], 0))).normalized()
    c1 = Vector((fx, fy, 0)) + away * 2.2 + Vector((away.y, -away.x, 0)) * 1.5
    mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, max(p1[2], p2[2]) + 1.6)
    cam1 = S3.camera("Cam1", 24)
    S3.camera_move(cam1, [
        (F0, (c1.x, c1.y, gz + 1.1), (p1[0], p1[1], p1[2] + 0.8), 30),
        (J1 + 6, (c1.x, c1.y, gz + 1.1), (p1[0], p1[1], p1[2] + 1.2), 30),
        (J1 + 6 + DUR_J1 // 2, (c1.x, c1.y, gz + 1.15), mid, 28),
        (J1 + 6 + DUR_J1, (c1.x, c1.y, gz + 1.2), (p2[0], p2[1], p2[2] + 0.8), 30),
        (J2 + 6, (c1.x, c1.y, gz + 1.2), (p2[0], p2[1], p2[2] + 1.4), 30),
        (T_CUT, (c1.x, c1.y, gz + 1.2),
         ((p2[0] + spot[0]) / 2, (p2[1] + spot[1]) / 2, (p2[2] + spot[2]) / 2 + 2.5), 26),
    ], ease="EASE_IN_OUT", shake=0.012, seed=80)
    # камера 2: низко у земли перед местом приземления — сальто входит в кадр
    to_fire = (Vector((fx, fy, 0)) - Vector((spot[0], spot[1], 0))).normalized()
    side = Vector((-to_fire.y, to_fire.x, 0))
    c2 = Vector((spot[0], spot[1], 0)) + to_fire * 3.0 + side * 1.2
    cam2 = S3.camera("Cam2", 24)
    S3.camera_move(cam2, [
        (T_CUT, (c2.x, c2.y, spot[2] + 0.5), (spot[0], spot[1], spot[2] + 2.6), 22),
        (f_land, (c2.x, c2.y, spot[2] + 0.55), (spot[0], spot[1], spot[2] + 0.9), 24),
        (T_TILT, tuple(Vector((spot[0], spot[1], 0)) + to_fire * 2.3 + side * 0.6
                       + Vector((0, 0, spot[2] + 1.55))), (spot[0], spot[1], spot[2] + 1.55), 34),
        (T_FREEZE, tuple(Vector((spot[0], spot[1], 0)) + to_fire * 1.9 + side * 0.5
                         + Vector((0, 0, spot[2] + 1.6))), (spot[0], spot[1], spot[2] + 1.62), 40),
        (F1, tuple(Vector((spot[0], spot[1], 0)) + to_fire * 1.9 + side * 0.5
                   + Vector((0, 0, spot[2] + 1.6))), (spot[0], spot[1], spot[2] + 1.62), 40),
    ], ease="EASE_IN_OUT", shake=0.01, seed=81)
    S3.cuts([(F0, cam1), (T_CUT, cam2)])
    S3.freeze_tint(T_FREEZE, V.COLOR["mask"])
    _ = cast
    return dict(frames=(F0, F1))
