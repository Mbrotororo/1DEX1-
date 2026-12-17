"""s9_140 · Под колено (7 с = 168 кадров). Фаза 4 «Возвращение».

A (1–35): низко, из-за головы 1DEX1: Херобрин над ним заносит меч, шаг
   ближе — и 1DEX1 бьёт его ногой под колено. Нога Херобрина подламывается.
B (36–77): у самой травы: Херобрин всё же рубит — 1DEX1 перекатывается в
   сторону, меч уходит в землю там, где была его грудь (комья, брызги).
   1DEX1 отжимается от земли и вскакивает, разворачиваясь с топором.
C (78–168): сбоку, оба в профиль: Херобрин дёргает застрявший меч; 1DEX1
   отходит на два шага, дышит, топор наготове. Меч вырван с комьями.
   Пауза под дождём; 1DEX1 перехватывает топор — замах на бросок (s9_150).
"""

import math

from mathutils import Matrix, Vector

from mcfilm import anim, character, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 168
CUT_B, CUT_C = 36, 78
T_TOP = 12                   # меч на самом верху
T_STEP = (14, 22)            # Херобрин шагает ближе
T_WIND = 19                  # 1DEX1 подтягивает колено
T_KICK = 26                  # пятка в колено
T_STRIKE = 40                # меч в земле (1DEX1 к этому кадру уже откатился)
T_ROLL = (27, 38)            # перекат влево (на живот)
T_RISE = (42, 54)            # отжался и вскочил
T_BACK = 58                  # отходит на два шага
T_TUG = (46, 62)             # дёргает застрявший меч
T_PULL = 96                  # вырвал
T_WINDUP = 140               # перехват топора на бросок
WIDE = S9.WIDE
DEPTH = 0.42                 # на сколько клинок ушёл в землю (м)
LEAN = 15.0                  # наклон воткнутого меча от вертикали (°)
LEAN_SIDE = 70.0             # рукоять клонится вправо от Херобрина (° от направления на него)
KNEEL_IN = 0.25              # на колено — ближе к мечу (м); встав, отступает назад


def sword_stuck(weapon, entry, v_hb, lean=25.0):
    """Матрица меча, воткнутого в землю: остриё на DEPTH ниже точки entry,
    клинок наклонён рукоятью к Херобрину (v_hb — от entry к нему).
    → (мир, рукоять, w — направление клинка от рукояти к острию)."""
    import bpy
    bpy.context.view_layer.update()
    sc = weapon.matrix_world.to_scale()
    bb = [Vector(c) for c in weapon.bound_box]
    tip_l = max(bb, key=lambda c: c.x * c.x + c.y * c.y)
    d = Vector((tip_l.x, tip_l.y, 0.0)).normalized()
    L = Vector((tip_l.x * sc.x, tip_l.y * sc.y, 0.0)).length
    v = Vector((v_hb.x, v_hb.y, 0.0)).normalized()
    w = (Vector((0, 0, -1)) * math.cos(math.radians(lean)) - v * math.sin(math.radians(lean)))
    w.normalize()
    n = Vector((0, 0, 1)).cross(v).normalized()
    ez = Vector((0, 0, 1))
    m_l = Matrix((d, ez, d.cross(ez))).transposed()
    m_w = Matrix((w, n, w.cross(n))).transposed()
    rot = (m_w @ m_l.transposed()).to_4x4()
    tip = entry + w * DEPTH
    grip = tip - w * L
    mw = Matrix.Translation(grip) @ rot @ Matrix.Diagonal((sc.x, sc.y, sc.z, 1.0))
    return mw, grip, w


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=140000, crater=True,
                               rain=0.6, thunder=(T_PULL + 2,))
    lie = Vector(S9.LIE_REST)
    tdir = Vector(S9.LIE_DIR)
    right = Vector(S9.LIE_RIGHT)
    chest_g, p_strike, p_roll, p_back = S9.p140()      # где была его грудь, …
    stand = Vector(S9.HB_STAND)
    v = (stand - chest_g).xy.to_3d().normalized()       # от груди к Херобрину
    t_hb = S9.heading(p_strike, chest_g)

    # ================= 1DEX1 =================
    p_bed = Vector((lie.x, lie.y, lie.z + 0.14))
    a = S7.dex(frame=F0, loc=tuple(p_bed), turn=S9.LIE_TURN)
    S7.axe_in_hand_from_start(a, F0)
    a.free(F0, T_RISE[1])                 # дальше стоит и ходит — ноги на опоре
    a.place(F0, tuple(p_bed), turn=S9.LIE_TURN)
    a.tilt(F0, -90.0, 0.0)
    SPLAT = fight._add(anim.POSES["stand"], {
        "head": (-10, 0, 0), "arm_up.R": (-20, 0, 70), "arm_lo.R": (-10, 0, 0),
        "arm_up.L": (-24, 0, -64), "arm_lo.L": (-16, 0, 0),
        "leg_up.R": (-14, 0, -14), "leg_lo.R": (10, 0, 0),
        "leg_up.L": (-6, 0, 18), "leg_lo.L": (6, 0, 0)})
    LIE = fight._add(SPLAT, {"head": (4, -20, 0), "arm_up.R": (10, 0, -48),
                             "arm_up.L": (8, 0, 10), "leg_up.R": (-20, 0, 0),
                             "leg_lo.R": (30, 0, 0)})
    READY = fight._add(LIE, {"head": (28, -6, 0), "chest": (8, -4, 0),
                             "arm_up.L": (-16, 0, -22), "arm_up.R": (0, 0, -30),
                             "arm_lo.R": (-24, 0, 0),
                             "leg_up.L": (-34, 0, 14), "leg_lo.L": (56, 0, 0)})
    a.pose(F0, READY)
    # колено к груди — и пяткой вбок, в колено Херобрину
    CHAMBER = fight._add(READY, {"leg_up.R": (-70, 0, -24), "leg_lo.R": (100, 0, 0),
                                 "head": (30, -26, 0)})
    KICK = fight._add(READY, {"leg_up.R": (-30, 0, -62), "leg_lo.R": (-18, 0, 0),
                              "chest": (10, -10, 0), "head": (24, -30, 0)})
    a.pose(T_WIND, CHAMBER, easing="EASE_IN_OUT")
    a.pose(T_KICK - 1, KICK, easing="EASE_IN")
    a.pose(T_KICK + 1, fight._add(KICK, {"leg_lo.R": (10, 0, 0)}), easing="EASE_OUT")
    # перекат влево на живот: руки к груди, топор сверху
    TUCKR = fight._add(anim.POSES["stand"], {
        "head": (20, 0, 0), "chest": (14, 0, 0),
        "arm_up.R": (-60, 0, 20), "arm_lo.R": (-80, 0, 0),
        "arm_up.L": (-50, 0, -10), "arm_lo.L": (-90, 0, 0),
        "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0),
        "leg_up.L": (-24, 0, 0), "leg_lo.L": (40, 0, 0)})
    a.pose(T_ROLL[0] + 3, TUCKR, easing="EASE_IN_OUT")
    a.pose(T_ROLL[1], fight._add(TUCKR, {"arm_up.L": (-70, 0, -30), "arm_lo.L": (-40, 0, 0),
                                         "head": (-20, 0, 0)}), easing="EASE_OUT")
    sgn = 1.0                                          # +y — перекат влево (проверено)
    t_lie = S9.LIE_TURN
    p0 = Vector(p_bed)
    n_r = T_ROLL[1] - T_ROLL[0]
    for k in range(n_r + 1):
        u = k / n_r
        e = u * u * (3 - 2 * u)
        phi = 180.0 * e
        p = p0.lerp(Vector((p_roll.x, p_roll.y, p0.z)), e)
        # высота — по самой высокой клетке под телом (как lie_spot): ступни
        # на краю «кармана» кратера, по ним тело на 1 м уходило в землю
        lie_z = max(S9.gz(*(p + Vector(S9.LIE_DIR) * kk).xy) for kk in (0.05, 0.6, 1.2, 1.75))
        p.z = lie_z + 0.14 + 0.12 * abs(math.sin(math.radians(phi)))
        a.place(T_ROLL[0] + k, tuple(p), turn=t_lie, interp="LINEAR")
        a.tilt(T_ROLL[0] + k, -90.0, sgn * phi, interp="LINEAR")
    # то же положение, но «ничком»: дальше встаёт вращением у ног
    t1 = T_ROLL[1]
    a.tilt(t1, -90.0, sgn * 180.0, interp="CONSTANT")
    a.place(t1, (p_roll.x, p_roll.y, p_roll.z + 0.14), turn=t_lie, interp="CONSTANT")
    a.tilt(t1 + 1, 90.0, 0.0)
    a.place(t1 + 1, (p_roll.x, p_roll.y, p_roll.z + 0.14), turn=t_lie + 180.0)
    # отжался — и на ноги, разворачиваясь к Херобрину
    t_face = S9.heading(p_roll, p_strike)
    t_up = S9.near(t_face, t_lie + 180.0)
    a.tilt(T_RISE[0], 84.0, 0.0)
    a.place(T_RISE[0], (p_roll.x, p_roll.y, p_roll.z + 0.12), turn=t_lie + 180.0)
    a.tilt(T_RISE[0] + 6, 40.0, 0.0, interp="LINEAR")
    # разворот — когда почти выпрямился: наклонённый, он вёл голову и плечо
    # дугой сквозь Херобрина
    a.place(T_RISE[0] + 6, (p_roll.x, p_roll.y, p_roll.z + 0.04), turn=t_lie + 180.0)
    a.tilt(T_RISE[1] - 3, 12.0, 0.0, interp="LINEAR")
    a.place(T_RISE[1] - 3, (p_roll.x, p_roll.y, p_roll.z + 0.01),
            turn=t_lie + 180.0 + (t_up - t_lie - 180.0) * 0.25)
    a.tilt(T_RISE[1], 0.0, 0.0, interp="BEZIER")
    a.place(T_RISE[1], tuple(p_roll), turn=t_up)
    PUSH = fight._add(anim.POSES["stand"], {
        "head": (-30, 0, 0), "chest": (-6, 0, 0),
        "arm_up.R": (-30, 0, 30), "arm_lo.R": (-60, 0, 0),
        "arm_up.L": (-70, 0, -14), "arm_lo.L": (-10, 0, 0),
        "leg_up.R": (-50, 0, 0), "leg_lo.R": (90, 0, 0),
        "leg_up.L": (-10, 0, 0), "leg_lo.L": (20, 0, 0)})
    a.pose(T_RISE[0], PUSH, easing="EASE_OUT")
    CROUCHA = fight._add(anim.POSES["crouch"], {"arm_up.R": (-50, 0, -10), "arm_lo.R": (-50, 0, 0),
                                                "head": (-10, 0, 0)})
    a.pose(T_RISE[0] + 7, CROUCHA, easing="EASE_IN_OUT")
    STANCE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -10),
                                              "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0),
                                              "head": (-6, 0, 0),
                                              "leg_up.R": (-10, 0, 0), "leg_lo.R": (16, 0, 0)})
    a.pose(T_RISE[1] + 2, fight._add(STANCE, {"drop": 0.12}), easing="EASE_OUT")
    a._loc = tuple(p_roll)
    a._turn = t_up
    # два шага назад, лицом к нему
    away = (p_roll - p_strike).xy.to_3d().normalized()
    a.place(T_BACK, tuple(p_roll), turn=t_up)
    a.place(T_BACK + 9, tuple(S9.ground(p_roll.lerp(p_back, 0.5))), turn=t_up + 4)
    a.place(T_BACK + 18, tuple(p_back), turn=S9.near(S9.heading(p_back, p_strike), t_up))
    a.pose(T_BACK + 4, fight._add(STANCE, {"leg_up.L": (20, 0, 0), "leg_lo.L": (30, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_BACK + 9, STANCE, easing="EASE_IN_OUT")
    a.pose(T_BACK + 13, fight._add(STANCE, {"leg_up.R": (24, 0, 0), "leg_lo.R": (30, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_BACK + 18, STANCE, easing="EASE_IN_OUT")
    sfx.mark(a.rig, T_BACK + 6, "step")
    sfx.mark(a.rig, T_BACK + 15, "step")
    a.pose(110, fight._add(STANCE, {"chest": (12, 0, 0), "head": (-8, 0, 0)}),
           easing="EASE_IN_OUT")
    # перехват: топор за голову — сейчас бросит
    WIND = fight._add(STANCE, {"arm_up.R": (-150, 0, 30), "arm_lo.R": (-50, 0, 0),
                               "arm_up.L": (-50, 0, 24), "arm_lo.L": (-20, 0, 0),
                               "chest": (-10, 18, 0), "head": (-4, -14, 0),
                               "leg_up.R": (14, 0, 0), "leg_lo.R": (20, 0, 0)})
    a.pose(T_WINDUP, fight._add(STANCE, {"chest": (6, 6, 0)}), easing="EASE_IN_OUT")
    a.pose(F1 - 4, WIND, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(WIND, {"arm_up.R": (-6, 0, 0)}), easing="EASE_IN_OUT")
    # хват: лёжа — топор плашмя у бедра; в стойке — обухом вверх
    a.rig["grip_pref_R"] = [float(F0), 70.0, float(T_ROLL[0]), 70.0, float(T_ROLL[1]), 90.0,
                            float(T_RISE[1]), 20.0, float(T_WINDUP), 20.0, float(F1), 70.0]
    a.look(F0, 0)
    a.face(F0, brows="angry", mouth=0.0, lids=0.15)
    a.face(T_KICK, brows="angry", mouth=0.7, lids=0.0)
    a.face(T_ROLL[1], brows="angry", mouth=0.4, lids=0.2)
    a.face(T_RISE[1] + 4, brows="angry", mouth=0.2, lids=0.1)
    a.face(F1, brows="angry", mouth=0.1, lids=0.05)
    a.life(F0, F1, seed=140010, amount=0.25, blinks=True, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    sfx.at(T_ROLL[0] + 4, "step/wet_grass", obj=a.rig, vol=0.7, pitch=0.9)
    sfx.at(T_ROLL[1] - 2, "step/wet_grass", obj=a.rig, vol=0.6, pitch=0.8)
    sfx.at(T_RISE[1] - 2, "step/wet_grass", obj=a.rig, vol=0.5)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(stand), turn=S9.HB_STAND_TURN)
    # куда воткнётся меч: рукоять клонится вправо от Херобрина (к лицу — и
    # навершие у него в голове), сам он на колене развёрнут так, что рукоять —
    # под правым плечом
    t_hs = t_hb + 25.0
    p_kneel = Vector(p_strike)
    for _it in range(6):
        tr = math.radians(t_hs)
        r_hb = Vector((-math.cos(tr), -math.sin(tr), 0.0))
        ls = math.radians(LEAN_SIDE)
        v_lean = (v * math.cos(ls) + r_hb * math.sin(ls)).normalized()
        mw, grip, w_bl = sword_stuck(hb.weapon, chest_g, v_lean, lean=LEAN)
        gd = (grip - p_strike).xy.to_3d()
        p_kneel = p_strike + gd.normalized() * KNEEL_IN
        g_h = (grip - p_kneel).xy
        t_hs = S9.heading(p_kneel, grip) + math.degrees(math.asin(min(0.9, 0.34 / g_h.length)))
    tr = math.radians(t_hs)
    print(f"S9_140 рукоять от Херобрина: вперёд {g_h.x * math.sin(tr) - g_h.y * math.cos(tr):.2f}, "
          f"вправо {-g_h.x * math.cos(tr) - g_h.y * math.sin(tr):.2f}, высота {grip.z - p_strike.z:.2f}; "
          f"поворот {t_hs - t_hb:+.1f}° от «лицом к груди»")
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    RAISE0 = fight._add(HB_LOW, {"head": (30, 0, 0), "chest": (-4, 0, 0),
                                 "arm_up.R": (-120, 0, 30), "arm_lo.R": (-30, 0, 0),
                                 "arm_up.L": (-30, 0, 10)})          # меч — за правым плечом
    RAISE = fight._add(HB_LOW, {"head": (26, 0, 0), "chest": (-12, 0, 0),
                                "arm_up.R": (-160, 0, 30), "arm_lo.R": (-26, 0, 0),
                                "arm_up.L": (-40, 0, 20), "arm_lo.L": (-20, 0, 0)})
    hb.pose(F0, RAISE0)
    hb.pose(T_TOP, RAISE, easing="EASE_OUT")
    hb.place(T_STEP[0], tuple(stand), turn=S9.HB_STAND_TURN)
    hb.place(T_STEP[1], tuple(p_strike), turn=S9.near(t_hs, S9.HB_STAND_TURN))
    hb.pose(T_STEP[0] + 4, fight._add(RAISE, {"leg_up.L": (-30, 0, 0), "leg_lo.L": (34, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(T_STEP[1], fight._add(RAISE, {"head": (32, 0, 0)}), easing="EASE_IN_OUT")
    sfx.mark(hb.rig, T_STEP[1] - 1, "step")
    # колено, ближнее к 1DEX1, подламывается
    face_hb = -v
    rhb = Vector((face_hb.y, -face_hb.x, 0.0))
    near_side = "R" if (lie + tdir * 0.75 - p_strike).dot(rhb) > 0 else "L"
    far_side = "L" if near_side == "R" else "R"

    def legs(p, up_n, lo_n, up_f, lo_f, drop):
        """Ноги заданы целиком (не добавкой к WIDE): подбитое колено — к земле."""
        q = dict(p)
        q.update({f"leg_up.{near_side}": (up_n, 0, 0), f"leg_lo.{near_side}": (lo_n, 0, 0),
                  f"leg_up.{far_side}": (up_f, 0, 0), f"leg_lo.{far_side}": (lo_f, 0, 0),
                  "drop": drop})
        return q
    # подламывается — и на колено (как POSES["kneel"], на подбитую ногу);
    # низ тела на земле — snap после finish()
    BUCKLE = legs(fight._add(RAISE, {"chest": (6, 0, 10 if near_side == "R" else -10),
                                     "head": (16, 0, 0)}), -12, 84, -55, 55, 3.2)
    hb.pose(T_KICK, fight._add(RAISE, {"head": (32, 0, 0)}), easing="EASE_IN")
    hb.pose(T_KICK + 4, BUCKLE, easing="EASE_OUT")
    # и всё равно рубит — вниз, с колена
    STRIKE = legs(fight._add(HB_LOW, {"chest": (50, 0, 0), "head": (6, 0, 0),
                                      "arm_up.R": (-60, 0, -6), "arm_lo.R": (-10, 0, 0),
                                      "arm_up.L": (-20, 0, 30), "arm_lo.L": (-30, 0, 0)}),
                  0, 90, -70, 70, 3.95)
    hb.pose(T_STRIKE - 5, fight._add(BUCKLE, {"arm_up.R": (-12, 0, 0)}), easing="EASE_IN")
    hb.pose(T_STRIKE, STRIKE, easing="EASE_IN")
    # дёргает: меч сидит
    TUG = fight._add(STRIKE, {"chest": (12, 0, 0), "head": (-14, 0, 0),
                              "arm_up.L": (-40, 0, 30)})
    hb.pose(T_TUG[0] - 3, STRIKE, easing="EASE_IN_OUT")
    hb.pose(T_TUG[0], TUG, easing="EASE_OUT")
    hb.pose(T_TUG[0] + 6, STRIKE, easing="EASE_IN_OUT")
    hb.pose(T_TUG[1], TUG, easing="EASE_OUT")
    hb.pose(T_TUG[1] + 8, fight._add(STRIKE, {"head": (-20, 24, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_PULL - 8, fight._add(STRIKE, {"head": (-24, 26, 0), "chest": (24, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(T_PULL - 2, fight._add(TUG, {"chest": (16, 0, 0)}), easing="EASE_IN")
    HB_UP = fight._add(HB_LOW, {"arm_up.R": (-120, 0, -14), "arm_lo.R": (-30, 0, 0),
                                "chest": (-8, 0, 0), "head": (-8, 0, 0)})
    # рывок: меч выходит из земли вдоль клинка (кулак тянет), потом — вверх
    hb.pose(T_PULL + 3, fight._add(TUG, {"chest": (-20, 0, 0), "head": (-10, 0, 0)}),
            easing="EASE_OUT")
    # меч — вниз, к правому боку (вскинутый над головой, он при повороте
    # в кулаке проходил сквозь голову и корпус)
    hb.pose(T_PULL + 8, fight._add(HB_LOW, {"chest": (16, 0, 0), "head": (-10, 0, 0),
                                            "arm_up.R": (-40, 0, -34)}), easing="EASE_OUT")
    hb.pose(T_PULL + 18, fight._add(HB_LOW, {"arm_up.R": (-30, 0, -24)}), easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_LOW, {"arm_up.R": (-34, 0, -22), "head": (-6, 0, 0)}),
            easing="EASE_IN_OUT")
    hb_face = S9.heading(p_strike, Vector(p_back))
    hb.place(T_PULL + 4, tuple(p_strike), turn=S9.near(t_hs, t_hb))
    hb.place(T_PULL + 18, tuple(p_strike), turn=S9.near(hb_face, t_hs))
    # хват: в замахе клинок поворачивается вперёд-вниз (к удару, от себя),
    # вырвав — вниз, потом прокручивает вперёд к обычному
    hb.rig["grip_pref_R"] = [float(F0), -40.0, float(T_TOP), -60.0, float(T_STRIKE - 6), -60.0,
                             float(T_STRIKE - 2), -160.0, float(T_STRIKE - 1), -165.0,
                             float(T_PULL + 3), 180.0, float(T_PULL + 12), 180.0,
                             float(T_PULL + 28), 0.0, float(F1), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_KICK + 2, brows="angry", lids=0.6, mouth=0.3)
    hb.face(T_STRIKE + 4, brows="angry", lids=0.2, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=72.0, start=72.0, dur=1)
    V.eyes_glow(hb.ch, T_PULL, strength=90.0, start=60.0, dur=8)
    hb.life(F0, F1, seed=140012, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_KICK, "damage/hit2", obj=hb.rig, vol=0.9, pitch=0.8)
    sfx.at(T_KICK, "entity/player/attack/knockback", obj=hb.rig, vol=0.7)
    sfx.at(T_STRIKE - 3, "entity/player/attack/sweep", obj=hb.rig, vol=0.8, pitch=0.6)

    hb.finish()
    a.finish()
    # лёжа: голова на земле, а не в ней (корпус чуть наклонён от ног)
    up, ang = a.lie_contact(F0, T_ROLL[0] - 1)
    print(f"S9_140 лёжа: подъём {up * 100:.1f} см, наклон корпуса {ang:.1f}°")
    # перекат и отжимание — по земле (низ тела на траве), подъём — не в ней
    r1 = a.lift_contact(T_ROLL[0], T_RISE[0] + 2, snap=True)
    r2 = a.lift_contact(T_RISE[0] + 3, T_RISE[1], smooth=0)
    print(f"S9_140 перекат по земле: поправка до {r1 * 100:.1f} см, подъём {r2 * 100:.1f} см")


    import bpy
    import os
    sc = bpy.context.scene
    # пятка — в колено снаружи, и нога не сквозь Херобрина: перебор углов
    # бедра и голени на кадре удара (коробки — как у check_bodies)
    from mcfilm import hitbox
    from shots import s9_186 as P186
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    PB = a.rig.pose.bones
    legs_a = ("leg_up.R", "leg_lo.R")
    SOLE = (-0.117, 0.0, 0.0)          # середина подошвы правой ноги (покой)

    def sole():
        return P186.wpt(a, "leg_lo.R", SOLE)

    def kick_fit(f, gap):
        sc.frame_set(f)
        knee = hb.rig.matrix_world @ hb.rig.pose.bones[f"leg_lo.{near_side}"].head
        hip = a.rig.matrix_world @ PB["leg_up.R"].head
        n = hip - knee
        n.z = 0.0
        n.normalize()
        tgt = knee + n * gap
        u0 = PB["leg_up.R"].rotation_euler.copy()
        l0 = PB["leg_lo.R"].rotation_euler.copy()
        best = None
        for ux in range(-100, 21, 10):
            for uz in range(-110, 21, 10):
                for lx in range(0, 106, 15):
                    PB["leg_up.R"].rotation_euler = (math.radians(ux), u0[1], math.radians(uz))
                    PB["leg_lo.R"].rotation_euler = (math.radians(lx), l0[1], l0[2])
                    bpy.context.view_layer.update()
                    heel = sole()
                    dep = P186.depth(a, legs_a, hb)
                    c = (heel - tgt).length + 20.0 * max(0.0, dep - 0.008)
                    if best is None or c < best[0]:
                        best = (c, ux, uz, lx, (heel - tgt).length, dep)
        PB["leg_up.R"].rotation_euler = (math.radians(best[1]), u0[1], math.radians(best[2]))
        PB["leg_lo.R"].rotation_euler = (math.radians(best[3]), l0[1], l0[2])
        bpy.context.view_layer.update()
        miss_v = tgt - sole()
        PB["leg_up.R"].rotation_euler = u0
        PB["leg_lo.R"].rotation_euler = l0
        return best, (math.degrees(u0[1]), math.degrees(l0[1]), math.degrees(l0[2])), miss_v
    if os.environ.get("DBG140"):
        sc.frame_set(T_KICK - 1)
        hipR = a.rig.matrix_world @ PB["leg_up.R"].head
        hipL = a.rig.matrix_world @ PB["leg_up.L"].head
        kn = {s_: hb.rig.matrix_world @ hb.rig.pose.bones[f"leg_lo.{s_}"].head for s_ in "RL"}
        rel = lambda q: (round((q - hipR).dot(tdir), 2), round((q - hipR).dot(right), 2), round(q.z - hipR.z, 2))
        print(f"DBG140 KICK оси 1DEX1 (вдоль к голове, вправо, вверх) от бедра R: бедро L {rel(hipL)} "
              f"колено HB R {rel(kn['R'])} L {rel(kn['L'])} корень HB {rel(hb.rig.matrix_world.translation)}")
    # вплотную пятке не разогнаться: шагает он не до конца — на длину удара,
    # а после удара валится вперёд на колено, к месту у меча (p_strike)
    # (колено — на длине прямой ноги + полтолщины его ноги от её бедра:
    # низкий прямой удар вбок, подошвой)
    sc.frame_set(T_KICK - 1)
    hip_r = a.rig.matrix_world @ PB["leg_up.R"].head
    knee0 = hb.rig.matrix_world @ hb.rig.pose.bones[f"leg_lo.{near_side}"].head
    dh = knee0 - hip_r
    dz = dh.z
    dh.z = 0.0
    reach_h = math.sqrt(max(0.0, (0.70 + 0.15) ** 2 - dz * dz))
    lurch = dh.normalized() * max(0.0, reach_h - dh.length)
    P186.shift_from(hb, lurch, T_STEP[0], T_STEP[1], back=(T_KICK + 1, T_KICK + 7))
    # валится на колено — ближе к мечу; вырвав, встаёт и отступает на место
    P186.shift_from(hb, p_kneel - p_strike, T_KICK + 1, T_KICK + 7,
                    back=(T_PULL + 6, T_PULL + 18))
    # 1DEX1 откатывается чуть дальше от него (иначе, отжимаясь, левой рукой
    # задевал его руку и меч); сдвиг сходит на нет за два шага назад
    away_r = (p_roll - p_kneel).xy.to_3d().normalized()
    P186.shift_from(a, away_r * 0.2, T_ROLL[0] + 4, T_ROLL[1], back=(T_BACK, T_BACK + 18))
    kb, (uy, ly, lz), _mv = kick_fit(T_KICK - 1, 0.14)
    _c, ux, uz, lx, kmiss, kdep = kb
    print(f"S9_140 удар ногой: Херобрин встал дальше на {lurch.length * 100:.1f} см")
    a.bone_rot("leg_up.R", T_KICK - 1, (ux, uy, uz))
    a.bone_rot("leg_lo.R", T_KICK - 1, (lx, ly, lz))
    # сразу назад: он валится вперёд — не на вытянутую ногу
    ch_u, ch_l = CHAMBER["leg_up.R"], CHAMBER["leg_lo.R"]
    a.bone_rot("leg_up.R", T_KICK + 1, ((ux + ch_u[0]) / 2, uy, (uz + ch_u[2]) / 2))
    a.bone_rot("leg_lo.R", T_KICK + 1, ((lx + ch_l[0]) / 2, ly, lz))
    # и сразу назад — колено к груди (Херобрин падает на колено)
    a.bone_rot("leg_up.R", T_KICK + 3, CHAMBER["leg_up.R"])
    a.bone_rot("leg_lo.R", T_KICK + 3, CHAMBER["leg_lo.R"])
    sc.frame_set(T_WIND)
    print(f"DBG140 CHAMBER {CHAMBER['leg_up.R']} / "
          f"{tuple(round(math.degrees(x_), 1) for x_ in PB['leg_up.R'].rotation_euler)}")
    print(f"S9_140 удар ногой: бедро ({ux}, {uz}), голень {lx}; пятка от точки "
          f"{kmiss * 100:.1f} см, нога в нём {kdep * 100:.1f} см")
    # пятка в колено: проверка
    sc.frame_set(T_KICK)
    foot = sole()
    knee = hb.rig.matrix_world @ hb.rig.pose.bones[f"leg_lo.{near_side}"].head
    print(f"S9_140 пятка—колено: {(foot - knee).length:.2f} м (колено {near_side})")
    # на колене: низ тела ровно на земле (колено, носок задней ноги)
    r3 = hb.lift_contact(T_KICK + 1, T_PULL + 18, snap=True)
    print(f"S9_140 Херобрин на колене: поправка до {r3 * 100:.1f} см")

    # ================= меч в землю =================
    wpn = hb.weapon
    stuck = bpy.data.objects.new("SwordStuck", None)
    sc.collection.objects.link(stuck)
    stuck.matrix_world = mw
    con = wpn.constraints.new("COPY_TRANSFORMS")
    con.target = stuck
    # в кадр удара — сразу «воткнутый» (на полпути клинок шёл бы вдоль своей
    # же руки и у головы); на быстром ударе скачок поворота не виден
    for f, inf in ((T_STRIKE - 1, 0.0), (T_STRIKE, 1.0), (T_PULL + 4, 1.0), (T_PULL + 10, 0.0)):
        con.influence = inf
        con.keyframe_insert("influence", frame=f)
    from mcfilm import tex
    for fc in tex.fcurves(wpn):
        if fc.data_path.endswith(".influence"):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) == T_STRIKE - 1:
                    kp.interpolation = "CONSTANT"
    # дрожь клинка после удара и на рывках
    for f0_, amp in ((T_STRIKE, 4.0), (T_TUG[0], 3.0), (T_TUG[1], 3.0)):
        for k, s_ in enumerate((1, -0.7, 0.45, -0.25, 0.1, 0.0)):
            stuck.matrix_world = Matrix.Translation(grip) @ Matrix.Rotation(
                math.radians(amp * s_), 4, Vector((0, 0, 1)).cross(v_lean).normalized()) @ \
                Matrix.Translation(-grip) @ mw
            stuck.keyframe_insert("rotation_euler", frame=f0_ + k)
            stuck.keyframe_insert("location", frame=f0_ + k)
    # кисть Херобрина: к рукояти в ударе и держит, пока сидит
    sc.frame_set(T_STRIKE - 6)
    h_top = fight.hand_point(hb, "R", T_STRIKE - 6)
    fwd_hs = Vector((math.sin(math.radians(t_hs)), -math.cos(math.radians(t_hs)), 0.0))
    h_arc = (h_top + grip) * 0.5 + fwd_hs * 0.45 + Vector((0, 0, 0.15))

    h_up = fight.hand_point(hb, "R", T_PULL + 10)         # кисть у правого бока
    out = grip - w_bl * (DEPTH + 0.06)                    # остриё вышло из земли

    def hb_hand(f):
        if f < T_STRIKE:                                  # дугой вперёд, не у лица
            u = (f - (T_STRIKE - 6)) / 6.0
            u = u * u
            return h_top * (1 - u) ** 2 + h_arc * (2 * u * (1 - u)) + grip * (u * u)
        if f <= T_PULL:
            return grip
        if f <= T_PULL + 4:                               # тянет вдоль клинка
            u = (f - T_PULL) / 4.0
            return grip.lerp(out, u * (2.0 - u))
        u = (f - T_PULL - 4) / 6.0
        return out.lerp(h_up, u * u * (3.0 - 2.0 * u))
    miss = fight.reach(hb, "R", list(range(T_STRIKE - 5, T_PULL + 11)), hb_hand, ease_in=2)
    # меч, пока выходит и переходит в хват, — рукоятью в кулаке (меняется
    # только поворот)
    for f in range(T_PULL, T_PULL + 11):
        sc.frame_set(f)
        stuck.location = hb.rig.matrix_world @ hb.rig.pose.bones["hand.R"].head
        stuck.keyframe_insert("location", frame=f)
    print(f"S9_140 кисть Херобрина на рукояти: промах {miss:.3f} м")
    # комья, брызги, звук
    particles.pebbles("StrikeClods", tuple(chest_g + Vector((0, 0, 0.12))), T_STRIKE,
                      textures=("dirt", "grass_block_top"), count=12, speed=(1.5, 3.6), up=1.2,
                      size=(0.05, 0.11), seed=140031)
    particles.dust("StrikeDust", (chest_g.x, chest_g.y, chest_g.z + 0.05), T_STRIKE, count=10,
                   radius=0.25, speed=(0.8, 2.0), up=(0.05, 0.3), life=(16, 28),
                   size=(0.14, 0.26), color=(0.4, 0.36, 0.3), camera=view, seed=140032)
    S9.splash("StrikeSplash", chest_g, T_STRIKE, count=16, seed=140033, view=view)
    sfx.at(T_STRIKE, "dig/gravel", pos=tuple(chest_g), vol=1.0, pitch=0.7)
    sfx.at(T_STRIKE, "damage/fallbig", pos=tuple(chest_g), vol=0.6, pitch=1.2)
    for f in T_TUG:
        sfx.at(f, "dig/grass", pos=tuple(chest_g), vol=0.6, pitch=0.7)
    particles.pebbles("PullClods", tuple(chest_g + Vector((0, 0, 0.15))), T_PULL + 1,
                      textures=("dirt", "grass_block_top"), count=10, speed=(1.5, 3.0), up=1.4,
                      size=(0.05, 0.1), seed=140034)
    particles.dust("PullDust", (chest_g.x, chest_g.y, chest_g.z + 0.05), T_PULL + 1, count=8,
                   radius=0.2, speed=(0.6, 1.6), up=(0.1, 0.4), life=(14, 26),
                   size=(0.12, 0.22), color=(0.4, 0.36, 0.3), camera=view, seed=140035)
    sfx.at(T_PULL, "dig/gravel", pos=tuple(chest_g), vol=0.8, pitch=0.9)
    sfx.at(T_PULL + 3, "entity/player/attack/sweep", obj=hb.rig, vol=0.5, pitch=0.8)

    # ================= камеры =================
    # A: низко из-за головы 1DEX1 (с его левой стороны): Херобрин над ним
    head_g = lie + tdir * 1.8
    cA = S9.ground(head_g + tdir * 1.3 - right * 0.9) + Vector((0, 0, 0.42))
    tA = lie.lerp(p_strike, 0.5) + tdir * 0.4 + Vector((0, 0, 1.0))
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(tA), 22),
        (CUT_B - 1, tuple(cA + (tA - cA).normalized() * 0.25), tuple(tA + Vector((0, 0, -0.2))),
         24),
    ], shake=0.006, seed=140040, ease="AUTO")
    S5.jolt(cams["A"], T_KICK, amp=0.05, dur=8, seed=140041)
    # B: у травы, вдоль его тела со стороны головы: меч в землю, он откатывается
    cB = S9.ground(chest_g + tdir * 2.1 - right * 0.25) + Vector((0, 0, 0.28))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(chest_g + Vector((0, 0, 0.35)) - right * 0.15), 26),
        (CUT_C - 1, tuple(cB + Vector((0, 0, 0.25))),
         tuple(chest_g.lerp(p_roll, 0.5) + Vector((0, 0, 0.9))), 24),
    ], shake=0.008, seed=140042, ease="AUTO")
    S5.jolt(cams["B"], T_STRIKE, amp=0.08, dur=12, seed=140043)
    # C: сбоку, оба в профиль
    mid = p_strike.lerp(p_back, 0.5)
    ax_ = (p_back - p_strike).xy.to_3d().normalized()
    perp = Vector((-ax_.y, ax_.x, 0.0))
    # с той стороны, где нет кратера
    if (S9.ground(mid + perp * 3.0) - Vector(S9.CRATER)).xy.length < \
            (S9.ground(mid - perp * 3.0) - Vector(S9.CRATER)).xy.length:
        perp = -perp
    cC = S9.ground(mid + perp * 5.2) + Vector((0, 0, 1.0))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(mid + Vector((0, 0, 0.95))), 28),
        (F1, tuple(cC - perp * 0.5 + Vector((0, 0, -0.1))), tuple(mid + Vector((0, 0, 1.0))), 30),
    ], shake=0.008, seed=140044, ease="AUTO")
    print(f"S9_140 меч в земле у {tuple(round(c, 2) for c in chest_g)}; 1DEX1 встал в "
          f"{tuple(round(c, 2) for c in p_roll)}, отошёл в {tuple(round(c, 2) for c in p_back)}; "
          f"Херобрин в {tuple(round(c, 2) for c in p_strike)}")
    _ = env
    return dict(frames=(F0, F1))
