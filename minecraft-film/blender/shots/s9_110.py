"""s9_110 · В траве (9 с = 216 кадров). Фаза 3 «Дно».

A (1–75): у самой травы, за головой 1DEX1: он лежит на спине (скин —
   3-й уровень: порвано, кровь, грязь), тяжело дышит, медленно моргает. За
   кратером Херобрин трогается с места и идёт в обход.
B (76–150): низко сбоку: Херобрин идёт вдоль кратера, меч опущен; вспышка
   молнии — по лезвию пробегает блик.
C (151–216): глазами 1DEX1, снизу: Херобрин подходит к его ногам и
   нависает. 1DEX1 перед этим косит глаза вправо — там, в траве, его топор.
"""

import math

from mathutils import Vector

from mcfilm import anim, character, fight, look, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 216
CUT_B, CUT_C = 76, 151
T_WALK = 8
T_GLINT = 112
T_TO_AXE = 128               # косит на топор
WIDE = S9.WIDE


def head_cam(a, f, out=0.42, up=-0.04):
    """Точка «его глазами»: перед лицом, снаружи головы (лицо — локальная +Z кости head)."""
    import bpy
    bpy.context.scene.frame_set(f)
    hm = a.rig.matrix_world @ a.rig.pose.bones["head"].matrix
    centre = hm @ Vector((0.0, 0.235, 0.0))
    facen = (hm.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
    top = (hm.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized()
    return centre + facen * out + top * up


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=110000, crater=True,
                               thunder=(T_GLINT,), rain=0.6)
    cr = Vector(S9.CRATER)
    rim = Vector(S9.RIM)
    lie = Vector(S9.LIE_REST)
    tdir = Vector(S9.LIE_DIR)
    face = -tdir
    right = Vector((face.y, -face.x, 0.0))               # правая рука 1DEX1 (там топор)
    head_p = lie + tdir * 1.75                           # макушка

    # ================= топор в траве =================
    S9.ground_axe("AxeGround")

    # ================= 1DEX1 лежит =================
    p_bed = Vector((lie.x, lie.y, lie.z + 0.14))
    a = S7.dex(frame=F0, loc=tuple(p_bed), turn=S9.LIE_TURN)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    a.free(F0, F1)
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
    a.pose(F0, fight._add(LIE, {"head": (6, 18, 0)}))
    a.pose(40, fight._add(LIE, {"head": (0, 10, 0), "chest": (2, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(96, fight._add(LIE, {"head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    # косит вправо — топор в траве; голова чуть следом
    a.pose(T_TO_AXE + 8, fight._add(LIE, {"head": (-2, -34, 0),
                                          "arm_up.R": (-6, 0, -8)}), easing="EASE_IN_OUT")
    a.pose(T_TO_AXE + 34, fight._add(LIE, {"head": (-2, -38, 0)}), easing="EASE_IN_OUT")
    # шаги у ног — глаза обратно на Херобрина, голова чуть приподнята
    a.pose(184, fight._add(LIE, {"head": (22, -6, 0), "chest": (4, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LIE, {"head": (24, -4, 0), "chest": (5, 0, 0)}), easing="EASE_IN_OUT")
    for f, side in ((T_TO_AXE, -1), (T_TO_AXE + 30, -1), (176, 0)):
        a.look(f, side)
    # медленно моргает: веки тяжёлые
    for f, lids in ((F0, 0.6), (20, 1.0), (26, 0.55), (70, 1.0), (78, 0.6), (120, 1.0),
                    (126, 0.45), (176, 0.4), (200, 1.0), (206, 0.5)):
        a.face(f, brows="sad", mouth=0.25, lids=lids)
    a.life(F0, F1, seed=110010, amount=0.35, blinks=False, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)

    # ================= Херобрин: в обход кратера =================
    R = S9.CR_R2 + 0.45
    p_stand = Vector(S9.HB_STAND)

    def ang(p):
        return math.atan2(p.y - cr.y, p.x - cr.x)
    a0, a1 = ang(rim), ang(p_stand)
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    # дуга не должна проходить мимо его ног (угол тела): иначе — в обход с другой стороны
    ab = (ang(lie) - a0 + math.pi) % (2 * math.pi) - math.pi
    if (0.0 < ab < da) or (da < ab < 0.0):
        da -= math.copysign(2 * math.pi, da)
    # радиус дуги — чтобы весь путь шёл по ровному верху (z как у места, где
    # он встанет): у края воронки есть карманы на блок ниже — в них ноги
    # проходили сквозь соседние блоки (до 60 см)
    z_top = S9.gz(p_stand.x, p_stand.y)
    r0, r1 = (rim - cr).xy.length, (p_stand - cr).xy.length

    def radius(t, Rm):
        w = math.sin(math.pi * t)
        return (r0 * (1 - t) + r1 * t) * (1 - w) + Rm * w

    def flat(Rm, why=False):
        for k in range(5, 46):              # у старта (край воронки) и у цели — как есть
            t = k / 50
            aa = a0 + da * t
            c = cr + Vector((math.cos(aa), math.sin(aa), 0.0)) * radius(t, Rm)
            for dx in (-0.35, 0.0, 0.35):
                for dy in (-0.35, 0.0, 0.35):
                    if abs(S9.gz(c.x + dx, c.y + dy) - z_top) > 0.01:
                        if why:
                            print(f"S9_110 R {Rm:.2f}: t {t:.2f} ({c.x:.2f}, {c.y:.2f}) "
                                  f"z {S9.gz(c.x + dx, c.y + dy):.2f} при {z_top:.2f}")
                        return False
        return True
    R_arc = R
    for k in range(13):
        if flat(R + 0.15 * k):
            R_arc = R + 0.15 * k
            break
    print(f"S9_110 дуга обхода: радиус {R_arc:.2f} м (было {R:.2f}), ровно: {flat(R_arc)}")
    pts = [tuple(rim)]
    n = 10
    for k in range(1, n):
        t = k / n
        aa = a0 + da * t
        pts.append(tuple(S9.ground(cr + Vector((math.cos(aa), math.sin(aa), 0.0)) * radius(t, R_arc))))
    pts.append(tuple(p_stand))
    hb = S5.villain("herobrine", frame=F0, loc=tuple(rim), turn=S9.heading(rim, cr))
    hb.place(F0, tuple(rim), turn=S9.heading(rim, Vector(S9.throat_hold()) + tdir * 3.0))
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    hb.pose(F0, fight._add(HB_LOW, {"head": (2, 6, 0)}))
    # дуга шире (по ровному) — шаг чуть быстрее (1,3 → 1,48), к ногам 1DEX1
    # к тому же кадру ~157, что и раньше (под план C)
    f_arr = hb.walk(T_WALK, pts, speed=1.48, hold_item=True)
    t_end = S9.HB_STAND_TURN
    hb.place(f_arr + 6, tuple(p_stand), turn=t_end)
    # нависает: смотрит вниз
    LOOM = fight._add(HB_LOW, {"head": (34, 0, 0), "chest": (10, 0, 0),
                               "arm_up.R": (-20, 0, -26)})
    hb.pose(f_arr + 8, LOOM, easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(LOOM, {"head": (38, -4, 0)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=40.0, start=40.0, dur=1)
    V.eyes_glow(hb.ch, f_arr + 8, strength=56.0, start=40.0, dur=8)
    hb.life(F0, F1, seed=110012, amount=0.05, blinks=False, gaze=False)

    hb.finish()
    a.finish(ground=False)
    # лёжа: голова на земле, а не в ней (корпус чуть наклонён от ног)
    up, ang = a.lie_contact(F0, F1)
    print(f"S9_110 лёжа: подъём {up * 100:.1f} см, наклон корпуса {ang:.1f}°")
    S9.glint(hb.weapon, T_GLINT + 1, dur=10)
    weather.flash_sky(T_GLINT, strength=3.0)
    print(f"S9_110 Херобрин дошёл к кадру {f_arr} (путь {len(pts)} точек, дуга "
          f"{math.degrees(da):.0f}°), стоит в {tuple(round(v, 2) for v in p_stand)}")

    # ================= камеры =================
    # A: у травы за головой 1DEX1: его лицо в профиль на переднем плане, кратер и
    # Херобрин — за ним
    # (голова — передний план, но не полкадра: камера в 1,3 м за макушкой)
    cA = S9.ground(head_p + tdir * 1.25 - right * 0.8) + Vector((0, 0, 0.42))
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(rim + Vector((0, 0, 0.6))), 34),
        (CUT_B - 1, tuple(cA + right * 0.05), tuple(rim.lerp(p_stand, 0.2) + Vector((0, 0, 0.6))),
         36),
    ], shake=0.006, seed=110040, ease="AUTO")
    # B: низко, сбоку от его пути — ведёт его
    keysB = []
    for f in list(range(CUT_B, CUT_C, 6)) + [CUT_C - 1]:
        p = Vector(S9.root(hb, f))
        out = (p - cr).xy.to_3d().normalized()
        c = S9.ground(p + out * 3.2 + Vector((-out.y, out.x, 0.0)) * 0.8) + Vector((0, 0, 0.35))
        keysB.append((f, tuple(c), tuple(p + Vector((0, 0, 1.0))), 26))
    look.camera_move(cams["B"], keysB, shake=0.01, seed=110041, ease="AUTO")
    # C: его глазами — снизу, от головы вдоль тела к ногам
    # камера — над лицом (не внутри головы!): идёт за головой, когда он её
    # приподнимает
    keysC = []
    for f in list(range(CUT_C, F1, 8)) + [F1]:
        c = head_cam(a, f)
        t = Vector(S9.root(hb, f)) + Vector((0, 0, 1.1)) if f < f_arr + 4 else \
            p_stand + Vector((0, 0, 1.45))
        keysC.append((f, tuple(c), tuple(t), 24))
    look.camera_move(cams["C"], keysC, shake=0.006, seed=110042, ease="AUTO")
    _ = env, sfx
    return dict(frames=(F0, F1))
