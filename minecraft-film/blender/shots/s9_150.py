"""s9_150 · Парные порталы (1,3 с = 31 кадр). Фаза 4 «Возвращение».

A (1–11): из-за плеча Херобрина: 1DEX1 бросает топор, как в сарае; топор
   крутится в полёте. Херобрин поднимает ладонь — перед ним раскрывается
   воронка и глотает топор.
B (12–31): сбоку, широко: у Херобрина за пятками, на траве, раскрывается
   ВТОРАЯ воронка — пара первой. Топор выстреливает из неё вверх и бьёт его в
   поясницу. Херобрин впервые краснеет от урона, глаза мигают; топор,
   кувыркаясь, взлетает высоко над ним. 1DEX1 уже бежит — и прыжком рыбкой
   ныряет в первую воронку (вылетает из второй — в s9_160).

Хореография (вторая воронка, полёт топора и 1DEX1) — общая с s9_160: geo(),
axe_pos(), dex_com().
"""

import math

from mathutils import Matrix, Vector

from mcfilm import anim, blood, character, fight, items, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 31
CUT_B = 12
T_THROW = 7                  # топор срывается с руки
T_P1 = 6                     # первая воронка (перед Херобрином)
T_IN = 16                    # топор в первой — и тут же из второй
T_P2 = 12                    # вторая — на траве у него за пятками
T_HIT = 20                   # в поясницу
T_RUN = 18                   # 1DEX1 бежит к воронке
T_LEAP = 27                  # прыжок рыбкой
T_X = 31                     # его центр масс проходит воронку (в s9_160 — вылет)
T_CATCH = T_X + 7            # ловит топор над собой (s9_160)
P2_TILT = 76.0               # вторая воронка: раструб вверх, на 14° к Херобрину
V_EXIT = 0.38                # м/кадр: воронка выстреливает его вверх…
DRIFT = 0.025                # …и чуть к Херобрину
LEAP_V = (0.25, 0.32)        # прыжок в первую воронку: вперёд, вверх (м/кадр)
WIDE = S9.WIDE
UP = Vector((0.0, 0.0, 1.0))


def key_mw(ob, frame, mw):
    loc, rot, _sc = mw.decompose()
    ob.location = loc
    ob.rotation_quaternion = rot
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


def geo():
    """Общая геометрия s9_150/s9_160 (dict): где 1DEX1 и Херобрин, ось боя
    ax (от 1DEX1 к Херобрину), side (правая рука обоих, пока они смотрят на
    −ax), воронки p1 (стоит перед Херобрином) и p2 (лежит у него за пятками),
    n2 — куда смотрит раструб p2, back — куда топор бьёт, out2 — где он
    вылетает из p2, p_stag — куда Херобрина качнуло от удара."""
    _chest, hb0, _roll, dex0 = S9.p140()
    dex0, hb0 = S9.ground(dex0), S9.ground(hb0)
    ax = (hb0 - dex0).xy.to_3d().normalized()
    side = Vector((-ax.y, ax.x, 0.0))
    p1 = hb0 - ax * 0.95 + UP * 0.8
    p2 = S9.ground(hb0 + ax * 1.0 - side * 0.3) + UP * 0.25
    t = math.radians(P2_TILT)
    n2 = -ax * math.cos(t) + UP * math.sin(t)
    back = hb0 + ax * 0.21 - side * 0.05 + UP * 1.0     # топор у спины, не в ней
    out2 = back - n2 * (back - p2).dot(n2)
    # качнуло вперёд и вбок — не к первой воронке (голова была в её раструбе)
    p_stag = S9.ground(hb0 - ax * 0.15 + side * 0.2)
    return dict(dex0=dex0, hb0=hb0, ax=ax, side=side, p1=p1, p2=p2, n2=n2, back=back,
                out2=out2, p_stag=p_stag, t_d=S9.heading(dex0, hb0), t_h=S9.heading(hb0, dex0))


def dex_com(r, g=None):
    """Центр масс 1DEX1 через r кадров после того, как он прошёл вторую
    воронку (r < 0 — ещё «внутри», под травой)."""
    g = g or geo()
    G = S9.G_F
    return g["p2"] - g["ax"] * DRIFT * r + UP * (V_EXIT * r - 0.5 * G * r * r)


def catch_point(g=None):
    """Где правая рука 1DEX1 ловит топор (T_CATCH): над головой, чуть назад."""
    g = g or geo()
    return dex_com(T_CATCH - T_X, g) + UP * 0.95 + g["ax"] * 0.22 + g["side"] * 0.22


def axe_pos(f, g=None):
    """Топор (точка хвата) в абсолютном кадре f ≥ T_IN: из второй воронки —
    в поясницу — рикошетом вверх (баллистика) до руки 1DEX1 в T_CATCH."""
    g = g or geo()
    G = S9.G_F
    if f <= T_HIT:
        u = max(0.0, (f - T_IN) / (T_HIT - T_IN))
        return g["out2"].lerp(g["back"], u)
    n = T_CATCH - T_HIT
    c = catch_point(g)
    v0 = (c - g["back"]) / n + UP * (0.5 * G * n)
    k = f - T_HIT
    return g["back"] + v0 * k - UP * (0.5 * G * k * k)


def build():
    env, cams, view = S9.setup(F0, F1, "AB", [F0, CUT_B], seed=150000, crater=True, rain=0.6)
    g = geo()
    dex0, hb0, ax, side = g["dex0"], g["hb0"], g["ax"], g["side"]
    p1, p2, back = g["p1"], g["p2"], g["back"]
    t_d, t_h = g["t_d"], g["t_h"]

    # ================= 1DEX1: бросок, бег, прыжок рыбкой =================
    a = S7.dex(frame=F0, loc=tuple(dex0), turn=t_d)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, T_THROW, False)
    a.place(F0, tuple(dex0), turn=t_d)
    STANCE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -10),
                                              "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0),
                                              "head": (-6, 0, 0),
                                              "leg_up.R": (-10, 0, 0), "leg_lo.R": (16, 0, 0)})
    WIND = fight._add(STANCE, {"arm_up.R": (-150, 0, 30), "arm_lo.R": (-50, 0, 0),
                               "arm_up.L": (-50, 0, 24), "arm_lo.L": (-20, 0, 0),
                               "chest": (-10, 18, 0), "head": (-4, -14, 0),
                               "leg_up.R": (14, 0, 0), "leg_lo.R": (20, 0, 0)})
    REL = fight._add(STANCE, {"arm_up.R": (-70, 0, -6), "arm_lo.R": (-4, 0, 0),
                              "arm_up.L": (-20, 0, 30), "arm_lo.L": (-30, 0, 0),
                              "chest": (22, -20, 0), "head": (-14, 14, 0),
                              "leg_up.L": (-30, 0, 0), "leg_lo.L": (20, 0, 0),
                              "leg_up.R": (20, 0, 0), "leg_lo.R": (10, 0, 0)})
    a.pose(F0, fight._add(WIND, {"arm_up.R": (-6, 0, 0)}))
    a.pose(T_THROW - 3, fight._add(WIND, {"arm_up.R": (-14, 0, 0), "chest": (-6, 6, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_THROW, REL, easing="EASE_IN")
    a.pose(T_THROW + 6, fight._add(REL, {"arm_up.R": (30, 0, 0), "chest": (6, 0, 0)}),
           easing="EASE_OUT")
    a.rig["grip_pref_R"] = [float(F0), 70.0, float(T_THROW), 70.0]
    sfx.at(T_THROW - 1, "entity/player/attack/sweep", obj=a.rig, vol=0.8, pitch=1.1)
    # разбег: откуда прыгнуть, чтобы по дуге LEAP_V пройти первую воронку в T_X
    G = S9.G_F
    n_leap = T_X - T_LEAP
    vh, vz = LEAP_V
    h_com = 0.95                                  # центр масс над ступнями
    # толчок с земли (центр масс — на высоте присевшего), вертикальная
    # скорость — чтобы за n_leap кадров попасть в центр воронки (раньше
    # точка толчка по LEAP_V выходила на 1,1 м под землёй)
    com0 = p1 - ax * (vh * n_leap)
    p_take = S9.ground(com0 - ax * 0.15)
    com0.z = p_take.z + 0.9
    vz = (p1.z - com0.z + 0.5 * G * n_leap * n_leap) / n_leap
    f_run = a.walk(T_RUN, [tuple(dex0), tuple(p_take)], speed=5.0, ease=0.15)
    f_run = min(f_run, T_LEAP - 2)
    a.place(T_LEAP - 2, tuple(p_take), turn=t_d)
    a.pose(T_LEAP - 2, fight._add(anim.POSES["crouch"], {"arm_up.R": (-50, 0, 0),
                                                         "arm_up.L": (-50, 0, 0)}),
           easing="EASE_IN")
    DIVE = fight._add(anim.POSES["stand"], {"arm_up.R": (-176, 0, 6), "arm_up.L": (-176, 0, -6),
                                            "arm_lo.R": (-4, 0, 0), "arm_lo.L": (-4, 0, 0),
                                            "head": (-30, 0, 0),
                                            "leg_up.R": (6, 0, 0), "leg_up.L": (12, 0, 0)})
    a.pose(T_LEAP + 1, DIVE, easing="EASE_OUT")
    a.free(T_LEAP - 2, F1)
    for k in range(0, F1 - T_LEAP + 1):
        com = com0 + ax * (vh * k) + UP * (vz * k - 0.5 * G * k * k)
        # тело ложится по скорости (от 20° в толчке)
        tilt_v = 90.0 - math.degrees(math.atan2(vz - G * k, vh))
        tilt = 20.0 + (tilt_v - 20.0) * min(1.0, k / 2.5)
        bodyv = ax * math.sin(math.radians(tilt)) + UP * math.cos(math.radians(tilt))
        a.place(T_LEAP + k, tuple(com - bodyv * h_com), turn=t_d, interp="LINEAR")
        a.tilt(T_LEAP + k, tilt, 0.0, interp="LINEAR")
    a.tilt(T_LEAP - 2, 0.0, 0.0)
    S5.hide_from(a, T_X + 3)
    a.face(F0, brows="angry", mouth=0.0, lids=0.1)
    a.face(T_THROW, brows="angry", mouth=0.6, lids=0.0)
    a.face(T_HIT + 2, brows="angry", mouth=0.1, lids=0.15)
    a.life(F0, F1, seed=150010, amount=0.2, blinks=False, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    sfx.at(T_LEAP, "entity/player/attack/sweep", obj=a.rig, vol=0.4, pitch=0.7)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(hb0), turn=t_h)
    hb.place(F0, tuple(hb0), turn=t_h)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-6, 0, 0)})
    PALM = fight._add(HB_LOW, {"arm_up.L": (-90, 0, -6), "arm_lo.L": (-4, 0, 0),
                               "chest": (0, -10, 0), "head": (-4, 6, 0)})
    hb.pose(F0, HB_LOW)
    hb.pose(T_P1, PALM, easing="EASE_OUT")
    hb.pose(T_IN - 1, fight._add(PALM, {"head": (2, 14, 8)}), easing="EASE_IN_OUT")
    # удар снизу в поясницу: таз вперёд, грудь и голова — вперёд-вниз (от топора)
    HIT = fight._add(HB_LOW, {"chest": (22, 0, 0), "head": (16, 0, 0), "hips": (-14, 0, 0),
                              "arm_up.L": (-30, 0, 50), "arm_up.R": (-40, 0, -50),
                              "arm_lo.L": (-10, 0, 0), "leg_up.L": (-26, 0, 0),
                              "leg_lo.L": (30, 0, 0)})
    STAG = fight._add(HB_LOW, {"chest": (16, 0, 0), "head": (6, 0, 0),
                               "arm_up.L": (-20, 0, 24), "leg_up.L": (-30, 0, 0),
                               "leg_lo.L": (40, 0, 0), "drop": 0.3})
    hb.pose(T_HIT, HIT, easing="EASE_OUT")
    hb.place(T_HIT, tuple(hb0), turn=t_h)
    p_stag = g["p_stag"]
    hb.place(T_HIT + 7, tuple(p_stag), turn=t_h - 8)
    hb.pose(T_HIT + 7, STAG, easing="EASE_OUT")
    # оборачивается через правое плечо: что это было? — вниз, на воронку
    LOOKB = fight._add(HB_LOW, {"head": (14, -44, 0), "chest": (6, -26, 0)})
    hb.pose(F1, LOOKB, easing="EASE_IN_OUT")
    hb.place(F1, tuple(p_stag), turn=t_h - 30)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_IN, brows="one_up", lids=0.25, mouth=0.0)
    hb.face(T_HIT, brows="up", lids=0.0, mouth=0.6)
    hb.face(T_HIT + 8, brows="angry", lids=0.4, mouth=0.1)
    # глаза мигают
    for f, s_ in ((F0, 72.0), (T_HIT, 72.0), (T_HIT + 1, 0.0), (T_HIT + 3, 90.0),
                  (T_HIT + 5, 0.0), (T_HIT + 8, 80.0)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s_, dur=1)
    hb.life(F0, F1, seed=150012, amount=0.05, blinks=False, gaze=False)
    blood.hurt(hb, T_HIT, dur=10, strength=0.5)
    sfx.at(T_HIT, "entity/player/attack/strong", obj=hb.rig, vol=1.0)
    sfx.at(T_HIT, "entity/player/attack/crit", obj=hb.rig, vol=0.8)
    sfx.at(T_HIT + 1, "damage/hit3", obj=hb.rig, vol=0.9, pitch=0.6)

    hb.finish()
    a.finish(ground=False)
    # стоя и в толчке — ступни на траве (поза после броска и присед не в ней)
    # (высоту на кадрах броска закрепляем как есть: новые ключи подъёма иначе
    # меняют ручки кривой — и тело сдвигается к уже летящему топору)
    fz_ = a.fcurve("location", 2, "root")
    for f in range(F0, T_THROW + 5):
        a.key("location", 2, f, fz_.evaluate(f), "BEZIER", "root")
    fz_.update()
    up_ = a.lift_contact(T_THROW + 5, T_LEAP + 1, smooth=1)
    print(f"S9_150 ступни на траве: подъём до {up_ * 100:.1f} см")

    # ================= затягивает в воронку =================
    # тело сжимается к центру воронки: голова и кулаки — не дальше 0,3 м за
    # её плоскостью (глубина раструба 0,6; дальше — Херобрин), к T_X + 3 — в
    # точку (тогда и прячется)
    import bpy
    from shots import s9_186 as P186
    sc = bpy.context.scene
    lead = 0.22
    f_in = None
    shrink = {}
    for f in range(T_LEAP, T_X + 4):
        sc.frame_set(f)
        PB = a.rig.pose.bones
        pts = [a.rig.matrix_world @ PB["head"].matrix @ Vector((0, 0.5, 0)),
               P186.fist(a, "R"), P186.fist(a, "L")]
        d = max((q - p1).dot(ax) for q in pts)
        if f_in is None and d > lead:
            f_in = f - 1
        if f_in is None:
            continue
        s_lin = max(0.0, 1.0 - (f - f_in) / float(T_X + 3 - f_in))
        shrink[f] = max(0.02, min(s_lin, lead / d if d > lead else 1.0))
    for f, s_ in sorted(shrink.items()):
        sc.frame_set(f)
        loc = Vector(a.rig.location)
        a.rig.location = p1 + (loc - p1) * s_
        a.rig.keyframe_insert("location", frame=f)
        a.rig.scale = (s_, s_, s_)
        a.rig.keyframe_insert("scale", frame=f)
    if f_in is not None:
        a.rig.scale = (1.0, 1.0, 1.0)
        a.rig.keyframe_insert("scale", frame=f_in)
    print(f"S9_150 затягивает: с кадра {f_in}, масштаб "
          + " ".join(f"{f}:{v:.2f}" for f, v in sorted(shrink.items())))

    # ================= топор в полёте =================
    from mcfilm import tex
    sc.frame_set(T_THROW)
    m0 = a.axe_hand.matrix_world.copy()
    fly = items.build("diamond_axe", obj_name="AxeFly")
    fly.rotation_mode = "QUATERNION"
    S5.key_visible(fly, T_THROW, True)
    p0 = m0.translation.copy()
    r0 = m0.to_quaternion().to_matrix().to_4x4()
    spin_ax = ax.cross(UP).normalized()
    # 1) к первой воронке
    n1 = T_IN - T_THROW
    # брошенный: предплечье бросавшего не считаем (как у других бросков);
    # с руки уходит быстро (дальше — тише), не висит у руки и головы
    fly["grip_skip"] = [f"{a.rig.name}:arm_lo.R"]
    for k in range(n1 + 1):
        u = 1.0 - (1.0 - k / n1) ** 1.5
        p = p0.lerp(p1, u) + UP * (0.2 * 4 * u * (1 - u))
        rot = Matrix.Rotation(-2 * math.pi * 1.2 * u, 4, spin_ax) @ r0
        key_mw(fly, T_THROW + k, Matrix.Translation(p) @ rot)
    # 2) в следующий же кадр — из второй (на траве за пятками), вверх в поясницу
    r_in = Matrix.Rotation(-2 * math.pi * 1.2, 4, spin_ax) @ r0
    spin2 = g["n2"].cross(side).normalized()
    for k in range(1, T_HIT - T_IN + 1):
        u = k / (T_HIT - T_IN)
        rot = Matrix.Rotation(-2 * math.pi * 0.5 * u, 4, spin2) @ r_in
        key_mw(fly, T_IN + k, Matrix.Translation(axe_pos(T_IN + k - 0.5, g)) @ rot)
    for fc in tex.fcurves(fly):
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - T_IN) < 0.5:
                kp.interpolation = "CONSTANT"
    # 3) рикошет: вверх, кувыркаясь (дальше — s9_160)
    r_hit = Matrix.Rotation(-2 * math.pi * 0.5, 4, spin2) @ r_in
    for k in range(1, F1 - T_HIT + 1):
        rot = Matrix.Rotation(2 * math.pi * 0.09 * k, 4, spin_ax) @ r_hit
        key_mw(fly, T_HIT + k, Matrix.Translation(axe_pos(T_HIT + k, g)) @ rot)
    top = max((axe_pos(f, g) for f in range(T_HIT, T_CATCH + 1)), key=lambda p: p.z)
    print(f"S9_150 топор: из воронки {tuple(round(c, 2) for c in g['out2'])}, в поясницу "
          f"{tuple(round(c, 2) for c in back)}, вершина {tuple(round(c, 2) for c in top)} "
          f"({top.z - hb0.z:.2f} м над травой), ловит в {T_CATCH} в "
          f"{tuple(round(c, 2) for c in catch_point(g))}")

    # ================= воронки =================
    S5.portal("SwallowP", tuple(p1), S9.heading(p1, dex0), T_P1, f_close=T_X + 4, radius=0.75,
              depth=0.6, spin=0.6, seed=150013, light=700.0)
    S5.portal("PairP", tuple(p2), S9.heading(p2, p2 - ax), T_P2, f_close=T_X + 3, radius=0.8,
              depth=0.22, spin=0.6, seed=150014, light=900.0, pitch=-P2_TILT)
    particles.burst("AxeIn", tuple(p1), T_IN, kind="portal", count=16, speed=(0.8, 2.2),
                    life=(10, 20), size=(0.1, 0.04), gravity=0.0, camera=view, seed=150015,
                    radius=0.4)
    particles.burst("AxeOut", tuple(g["out2"]), T_IN + 1, kind="portal", count=16,
                    speed=(0.8, 2.4), life=(10, 20), size=(0.1, 0.04), gravity=0.0, camera=view,
                    seed=150016, radius=0.3)
    sfx.at(T_IN, "portal/travel", pos=tuple(p1), vol=0.4, pitch=1.6, dur=0.6)
    sfx.at(T_IN + 1, "portal/trigger", pos=tuple(p2), vol=0.4, pitch=1.8)
    sfx.at(T_LEAP + 1, "portal/travel", pos=tuple(p1), vol=0.5, pitch=1.2, dur=0.8)
    # в поясницу: чёрный дым и белые искры вместо крови
    particles.burst("BackSmoke", tuple(back), T_HIT, kind="dark_smoke", count=10,
                    speed=(0.4, 1.2), life=(20, 36), size=(0.25, 0.5), gravity=-0.2,
                    camera=view, seed=150017, radius=0.12)
    particles.burst("BackLight", tuple(back), T_HIT, kind="light", count=14, speed=(1.0, 3.0),
                    life=(8, 16), size=(0.08, 0.03), gravity=0.0, camera=view, seed=150018,
                    radius=0.1)

    # ================= камеры =================
    # A: из-за правого плеча Херобрина на 1DEX1; первая воронка — на переднем плане
    cA = hb0 + ax * 2.1 - side * 0.75 + UP * 1.6
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(dex0 + UP * 1.2), 30),
        (CUT_B - 1, tuple(cA + ax * 0.2), tuple(dex0.lerp(p1, 0.5) + UP * 1.1), 30),
    ], shake=0.008, seed=150040, ease="AUTO")
    # B: сбоку, широко — обе воронки, Херобрин, 1DEX1 (со стороны, где нет кратера)
    sB = side if (S9.ground(hb0 + side * 4) - Vector(S9.CRATER)).xy.length > \
        (S9.ground(hb0 - side * 4) - Vector(S9.CRATER)).xy.length else -side
    mid = dex0.lerp(hb0, 0.6)
    cB = S9.ground(mid + sB * 6.4) + UP * 1.3
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(mid + UP * 1.3 + ax * 0.5), 24),
        (F1, tuple(cB - ax * 0.25), tuple(mid + UP * 1.6 + ax * 0.6), 24),
    ], shake=0.01, seed=150041, ease="AUTO")
    S5.jolt(cams["B"], T_HIT, amp=0.06, dur=10, seed=150042)
    print(f"S9_150 1DEX1 {tuple(round(c, 2) for c in dex0)} → прыжок с "
          f"{tuple(round(c, 2) for c in p_take)} (добежал к {f_run}), воронка "
          f"{tuple(round(c, 2) for c in p1)}, пара {tuple(round(c, 2) for c in p2)}; "
          f"Херобрин {tuple(round(c, 2) for c in hb0)}")
    _ = env
    return dict(frames=(F0, F1))
