"""s8_110 · Падение (9 с = 216 кадров).

A (1–36): камера падает рядом с 1DEX1, смотрит вверх: он кувыркается вниз
   сквозь дождь, а над ним дракон складывает крылья и пикирует следом.
B (37–100): сбоку: дракон догоняет, выставляет передние лапы и хватает 1DEX1
   поперёк груди, раскрывает крылья и выходит из пике над самой землёй.
C (101–216): с травы поля перед замком: дракон проносится низко, отпускает
   1DEX1 — тот падает в мокрую траву, перекатывается и встаёт на колено.
   Дракон с Херобрином на спине уходит вверх, в грозу. 1DEX1 смотрит вслед.
"""

import math

from mathutils import Vector

from mcfilm import anim, dragon, fight, look, particles, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 216
CUT_B, CUT_C = 37, 101
T_CATCH = 40                 # лапы сомкнулись
T_DROP = 104                 # отпустил над травой
FIELD = (-46.0, -100.0)      # поле перед замком (долина к юго-западу, под горой)
G_F = 9.81 * 1.6 / (24.0 * 24.0)
# где 1DEX1 в лапах: в осях тела дракона (px от шарнира body): грудь между
# передними ступнями (ступни ~3 м ниже спины и 1,2 м впереди)
CLAW = (0.0, -26.0, -76.0)
# поза лап «схватить»: вперёд и вниз
CATCH = {"frontleg": -0.6, "frontlegtip": 0.5, "frontfoot": -0.3}


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = env["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=30, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=11001)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=11002)
    particles.WIND = (1.2, 0.4, 0.0)
    weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=0.55, lean=0.18, seed=11003)
    weather.rain_sound((F0, F1), vol=0.4, seed=11004)
    sfx.at(F0, "synth/wind", vol=0.7, flat=True, var=0.0, dur=4.5)
    sfx.at(CUT_C, "synth/wind", vol=0.3, flat=True, var=0.0, dur=5.0)

    def gz(x, y):
        return S5.ground_z(x, y)

    # ================= 1DEX1 падает =================
    fx, fy = FIELD
    p = Vector((fx + 2.2, fy - 31.0, gz(fx + 2, fy - 31) + 85.0))
    v = Vector((-0.02, 0.06, -0.55))
    fall = {F0: p.copy()}
    for f in range(F0 + 1, T_CATCH + 1):
        v.z -= G_F
        v *= 0.996
        p = p + v
        fall[f] = p.copy()
    p_c = fall[T_CATCH]
    print(f"S8_110 поймал на высоте {p_c.z - gz(p_c.x, p_c.y):.1f} м над землёй")

    # ================= дракон: пике, захват, выход над полем =================
    def at_h(x, y, h):
        return (x, y, gz(x, y) + h)

    # в кадр захвата риг ~на 3,6 м выше ног 1DEX1 и чуть позади
    path = [(F0, (p_c.x + 0.2, p_c.y - 12.0, p_c.z + 72.0)),
            (20, (p_c.x + 0.1, p_c.y - 6.0, p_c.z + 36.0)),
            (T_CATCH, (p_c.x, p_c.y - 0.8, p_c.z + 3.9)),
            (52, (p_c.x - 0.3, p_c.y + 5.0, p_c.z - 12.0)),
            (64, at_h(fx - 0.8, fy - 17.0, 16.0)),
            (78, at_h(fx - 1.0, fy - 10.0, 9.5)),
            (92, at_h(fx - 0.6, fy - 9.0, 7.0)),
            # отпускает раньше: кувырок кончается на ровном (y −89…−100 — высота 17)
            (T_DROP, at_h(fx, fy - 5.0, 6.6)),
            (116, at_h(fx + 0.4, fy, 7.6)),
            # к северу — гора замка (за ней дракона не видно): уходит на запад,
            # над низиной, где открытое небо, и набирает высоту
            (140, at_h(fx - 2.0, fy + 10.0, 14.0)),
            (170, at_h(fx - 12.0, fy + 12.0, 24.0)),
            (200, at_h(fx - 28.0, fy + 8.0, 34.0)),
            (F1, at_h(fx - 36.0, fy + 6.0, 40.0))]
    d = dragon.build("Dragon", location=path[0][1], facing=180.0, scale=S8.YOUNG_SCALE,
                     eye_glow=16.0)

    def legs(f):
        if 30 <= f <= T_DROP + 10:
            t = min((f - 30) / 8.0, (T_DROP + 10 - f) / 8.0, 1.0)
            return (t * t * (3 - 2 * t), CATCH)
        return None

    pos = dragon.fly(d, F0, F1, path, period=0.8, tuck=[(F0, 34)], glide=[(46, 120)],
                     roar=[(4, 16), (126, 138)], pitch_gain=4.0, extra=legs)
    sfx.at(4, "mob/enderdragon/growl2", obj=d.rig, vol=1.0, pitch=1.1)
    sfx.at(T_CATCH, "mob/enderdragon/wings6", obj=d.rig, vol=1.0, pitch=0.8)
    for f in range(56, F1, 20):
        sfx.at(f, "mob/enderdragon/wings2", obj=d.rig, vol=0.8)
    sfx.at(126, "mob/enderdragon/growl1", obj=d.rig, vol=0.9)
    low = min(pos(f).z - gz(pos(f).x, pos(f).y) for f in range(60, 150, 2))
    print(f"S8_110 самый низкий пролёт рига над землёй {low:.1f} м")

    def M(f, off=(0.0, 0.0, 0.0), bone="body"):
        return S8.seat_matrix(d, f, off, bone)

    a = S7.dex(frame=F0, loc=tuple(fall[F0]), turn=0.0)
    S7.axe_in_hand_from_start(a, F0)
    # до захвата — по своей траектории; последние 6 кадров стягивается к лапам
    for f in range(F0, T_CATCH + 1):
        q = fall[f]
        if f > T_CATCH - 6:
            t = (f - (T_CATCH - 6)) / 6.0
            t = t * t * (3 - 2 * t)
            q = q.lerp(M(f, CLAW).translation, t)
        a.place(f, tuple(q), interp="LINEAR")
    a.place(F0, turn=-150.0)
    a.place(T_CATCH - 6, turn=-150.0)
    # в лапах: место и поворот — от тела дракона
    S8.ride(a, d, T_CATCH, T_DROP, offset=CLAW)
    # отпустил: летит вперёд-вниз со скоростью лап, падает в траву
    m0, m1 = M(T_DROP - 1, CLAW), M(T_DROP, CLAW)
    p0 = m1.translation.copy()
    vel = m1.translation - m0.translation
    q = p0.copy()
    vv = vel.copy()
    f = T_DROP
    while True:
        f += 1
        vv.z -= G_F
        q = q + vv
        g_here = gz(q.x, q.y)
        if q.z <= g_here:
            q.z = g_here
            a.place(f, tuple(q), interp="LINEAR")
            break
        a.place(f, tuple(q), interp="LINEAR")
    f_land = f
    a.tilt(T_DROP, 0.0, 0.0, interp="LINEAR")
    a.tilt(f_land, 0.0, 0.0)
    a._loc = tuple(q)
    hv = Vector((vv.x, vv.y, 0.0))
    speed = hv.length
    hdir = hv.normalized()
    turn_run = math.degrees(math.atan2(hdir.x, -hdir.y))
    while turn_run - a._turn > 180:          # без прокрутки на 360° от курса в лапах
        turn_run -= 360
    while turn_run - a._turn < -180:
        turn_run += 360
    print(f"S8_110 отпустил на {p0.z - gz(p0.x, p0.y):.2f} м, коснулся травы на {f_land}, "
          f"скорость {speed * 24:.1f} м/с")
    a.place(f_land, turn=turn_run)
    # кувырок вперёд по траве: гасит скорость
    n_roll = 14
    roll_end = None
    for k in range(1, n_roll + 1):
        t = k / n_roll
        s_ = speed * n_roll * (t - 0.5 * t * t)          # тормозит
        pp = q + hdir * s_
        pp.z = gz(pp.x, pp.y) + 0.25 * math.sin(math.pi * t)
        a.place(f_land + k, tuple(pp), interp="LINEAR")
        roll_end = pp
    f_roll = f_land + n_roll
    a._loc = (roll_end.x, roll_end.y, gz(roll_end.x, roll_end.y))
    a.place(f_roll + 1, a._loc)
    # проскользил на колене по мокрой траве
    slide_to = roll_end + hdir * 0.9
    slide_to.z = gz(slide_to.x, slide_to.y)
    a.place(f_roll + 8, tuple(slide_to), interp="BEZIER")
    a._loc = tuple(slide_to)
    # к концу разворачивается вслед дракону
    def heading_to(pt, frm):
        dv = Vector(pt) - Vector(frm)
        return math.degrees(math.atan2(dv.x, -dv.y))

    t_end = heading_to(pos(F1), slide_to)
    while t_end - turn_run > 180:
        t_end -= 360
    while t_end - turn_run < -180:
        t_end += 360
    a.place(f_roll + 24, turn=turn_run)
    a.place(F1 - 18, turn=t_end)
    print(f"S8_110 приземление {f_land}, кувырок до {f_roll}, "
          f"на колене в ({slide_to.x:.2f}, {slide_to.y:.2f}, {slide_to.z:.2f}), "
          f"поворот {t_end:.1f}")

    # позы
    FALL = fight._add(anim.POSES["arms_wide"], {
        "head": (-20, 0, 0), "leg_up.R": (-30, 0, -14), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (10, 0, 14), "leg_lo.L": (20, 0, 0)})

    def tumble(f):
        t = (f - F0) / (T_CATCH - F0)
        return (-150.0 - 210.0 * t, 40.0 - 40.0 * t, 0.0)

    for k, f in enumerate(range(F0, T_CATCH - 5, 5)):
        sw = math.sin(k * 1.1)
        a.pose(f, fight._add(FALL, {"cog": tumble(f), "arm_up.R": (24 * sw, 0, 0),
                                    "arm_up.L": (-24 * sw, 0, 0),
                                    "leg_up.R": (18 * sw, 0, 0), "leg_up.L": (-18 * sw, 0, 0)}))
    # схвачен: руки поверх лап, ноги болтаются
    HELD = fight._add(anim.POSES["stand"], {
        "arm_up.R": (-30, 0, -24), "arm_lo.R": (-50, 0, 0),
        "arm_up.L": (-40, 0, 30), "arm_lo.L": (-60, 0, 0),
        "head": (-10, 0, 0), "chest": (6, 0, 0),
        "leg_up.R": (-10, 0, -4), "leg_lo.R": (20, 0, 0),
        "leg_up.L": (8, 0, 4), "leg_lo.L": (14, 0, 0)})
    a.pose(T_CATCH - 3, fight._add(HELD, {"cog": (-360.0, 0.0, 0.0), "chest": (30, 0, 0),
                                          "head": (20, 0, 0)}), easing="EASE_OUT")
    a.pose(T_CATCH, fight._add(HELD, {"cog": (-360.0, 0.0, 0.0), "chest": (24, 0, 0),
                                      "head": (16, 0, 0)}))
    # cog −360 == 0: после захвата держим −360 (без обратной прокрутки)
    for k, f in enumerate(range(T_CATCH + 6, T_DROP - 1, 8)):
        sw = 1 if k % 2 else -1
        a.pose(f, fight._add(HELD, {"cog": (-360.0, 0.0, 0.0),
                                    "leg_up.R": (-10 * sw, 0, 0), "leg_up.L": (10 * sw, 0, 0),
                                    "head": (-14, 6 * sw, 0)}), easing="EASE_IN_OUT")
    a.pose(T_DROP - 1, fight._add(HELD, {"cog": (-360.0, 0.0, 0.0)}))
    a.face(F0, brows="up", mouth=0.6, lids=0.0)
    a.face(T_CATCH, brows="up", mouth=0.3, lids=0.5)
    a.face(T_CATCH + 10, brows="angry", mouth=0.0, lids=0.2)
    sfx.at(T_CATCH, "damage/hit1", obj=a.rig, vol=0.8)
    # отпустил: группируется, кувырок (cog −360 → −720), колено
    a.pose(T_DROP + 2, fight._add(anim.POSES["crouch"], {"cog": (-360.0, 0.0, 0.0),
                                                         "arm_up.R": (-40, 0, -10),
                                                         "arm_up.L": (-50, 0, 20)}),
           easing="EASE_OUT")
    a.pose(f_land, fight._add(anim.POSES["crouch"], {"cog": (-360.0, 0.0, 0.0), "drop": 1.0}))
    a.pose(f_land + 3, fight._add(anim.POSES["tuck"], {"cog": (-420.0, 0.0, 0.0)}),
           easing="EASE_IN")
    a.pose(f_roll - 3, fight._add(anim.POSES["tuck"], {"cog": (-690.0, 0.0, 0.0)}))
    KNEE = fight._add(anim.POSES["kneel"], {"cog": (-720.0, 0.0, 0.0), "chest": (20, 0, 0),
                                            "head": (10, 0, 0), "arm_up.R": (-30, 0, -20),
                                            "arm_lo.R": (-40, 0, 0), "arm_up.L": (-20, 0, 30),
                                            "arm_lo.L": (-10, 0, 0)})
    a.pose(f_roll, KNEE, easing="EASE_OUT")
    a.pose(f_roll + 8, fight._add(KNEE, {"chest": (10, 0, 0)}), easing="EASE_IN_OUT")
    LOOKUP = fight._add(anim.POSES["kneel"], {"cog": (-720.0, 0.0, 0.0), "chest": (-6, 0, 0),
                                              "head": (-34, 0, 0), "arm_up.R": (-24, 0, -10),
                                              "arm_lo.R": (-30, 0, 0)})
    a.pose(f_roll + 30, LOOKUP, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LOOKUP, {"head": (-40, 0, 0)}), easing="EASE_IN_OUT")
    a.face(f_land, brows="sad", mouth=0.5, lids=0.7)
    a.face(f_roll + 8, brows="angry", mouth=0.0, lids=0.3)
    a.face(f_roll + 30, brows="up", mouth=0.1, lids=0.1)
    sfx.at(f_land, "damage/fallsmall", obj=a.rig, vol=1.0)
    for k, f in enumerate(range(f_land + 2, f_roll + 9, 3)):
        sfx.at(f, f"step/grass{1 + k % 4}", obj=a.rig, vol=0.6)
    a.life(F0, F1, seed=11005, amount=0.08, gaze=False)

    # ================= Херобрин держится на спине =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(M(F0, S8.BACK_FRONT).translation),
                    turn=0.0)
    WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}
    HB_GRIP = fight._add(anim.POSES["crouch"], {
        **WIDE, "chest": (30, 0, 0), "head": (-40, 0, 0),
        "leg_up.R": (-14, 0, 0), "leg_lo.R": (20, 0, 0),
        "leg_up.L": (-14, 0, 0), "leg_lo.L": (20, 0, 0),
        "arm_up.L": (-20, 0, 8), "arm_lo.L": (-30, 0, 0),
        "arm_up.R": (-40, 0, -20), "arm_lo.R": (-30, 0, 0), "drop": 0.5})
    hb.pose(F0, HB_GRIP)
    hb.pose(70, fight._add(HB_GRIP, {"head": (-20, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(140, fight._add(HB_GRIP, {"chest": (10, 0, 0), "head": (-10, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_GRIP, {"chest": (6, 0, 0), "head": (-6, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=14.0, start=14.0, dur=1)
    hb.life(F0, F1, seed=11006, amount=0.05, blinks=False, gaze=False)
    S8.ride(hb, d, F0, F1, offset=S8.BACK_FRONT, step=2, yaw=180.0)

    a.finish(ground=False)
    hb.finish(ground=False)

    # брызги и капли в траве при падении и кувырке
    pl = Vector(a._loc)
    particles.dust("LandSplash", (q.x, q.y, gz(q.x, q.y) + 0.05), f_land, count=18,
                   radius=0.4, speed=(1.2, 3.2), up=(0.4, 1.4), life=(18, 34),
                   size=(0.12, 0.3), color=(0.55, 0.6, 0.62), camera=view, seed=11007)
    particles.dust("RollSplash", (pl.x, pl.y, pl.z + 0.05), f_roll, count=12,
                   radius=0.3, speed=(0.8, 2.2), up=(0.3, 0.9), life=(16, 30),
                   size=(0.1, 0.25), color=(0.55, 0.6, 0.62), camera=view, seed=11008)
    # ветер от крыльев прибивает дождь и траву: брызги под драконом
    for k, f in enumerate((96, 102, 108)):
        pd = pos(f)
        particles.dust(f"WingWash{k}", (pd.x, pd.y, gz(pd.x, pd.y) + 0.1), f, count=20,
                       radius=1.8, speed=(2.5, 5.0), up=(0.1, 0.6), life=(20, 40),
                       size=(0.2, 0.5), color=(0.6, 0.64, 0.66), camera=view, seed=11010 + k)

    # молния над полем
    weather.bolt("BoltF", (fx + 40.0, fy + 70.0, gz(fx + 40, fy + 70)), 150, height=160.0,
                 seed=11031, listener=(fx, fy, gz(fx, fy)))
    weather.flash_sky(150, strength=1.6)

    # ================= камеры =================
    # A: падает рядом, ниже и сбоку, смотрит вверх на него и на дракона
    keysA = []
    for f in list(range(F0, CUT_B, 3)) + [CUT_B - 1]:
        pa_ = fall[f] + Vector((0, 0, 0.9))
        pd = pos(f)
        side = Vector((1.0, 0.25, 0.0)).normalized()
        cam_p = pa_ + side * 4.5 + Vector((0, 0, -3.5))
        # смотрит по биссектрисе «на него» и «на дракона», объектив — чтобы
        # влезли оба (дракон сверху кадра, 1DEX1 снизу)
        u1 = (pa_ - cam_p).normalized()
        u2 = (pd - cam_p).normalized()
        ang = u1.angle(u2)
        aim = cam_p + (u1 + u2).normalized() * 6.0
        fov = ang + 0.42
        lens = max(16.0, min(34.0, 10.125 / math.tan(fov / 2.0)))
        keysA.append((f, tuple(cam_p), tuple(aim), lens))
    look.camera_move(cams["A"], keysA, shake=0.03, seed=11041, ease="AUTO")
    # B: сбоку (с запада), камера ведёт дракона до выхода из пике
    keysB = []
    for f in list(range(CUT_B, CUT_C, 3)) + [CUT_C - 1]:
        pd = pos(f)
        cam_p = pd + Vector((-15.0, -3.0 + 0.05 * (f - CUT_B), -1.0))
        g_ = gz(cam_p.x, cam_p.y)
        cam_p.z = max(cam_p.z, g_ + 2.0)
        k_ = min(1.0, max(0.0, (f - 66) / 14.0))
        aim = pd + Vector((0, 0, -1.0 - 1.4 * k_))
        keysB.append((f, tuple(cam_p), tuple(aim), 32))
    look.camera_move(cams["B"], keysB, shake=0.02, seed=11042, ease="AUTO")
    S5.jolt(cams["B"], T_CATCH, amp=0.1, dur=12, seed=11043)
    # C: с травы: дракон проносится низко, отпускает; потом — вслед ему вверх
    cC = Vector((fx + 5.5, fy + 9.0, 0.0))
    cC.z = gz(cC.x, cC.y) + 1.1
    pl0 = Vector(slide_to)
    # в конце — из-за плеча 1DEX1 (он на колене снизу кадра), дракон уходит в небо
    awayF = (pos(F1) - pl0).xy.to_3d().normalized()
    sideF = Vector((-awayF.y, awayF.x, 0.0))
    # подальше от головы (иначе затылок во весь кадр), смотрит по биссектрисе
    # «голова — дракон», объектив — чтобы влезли оба
    cEnd = pl0 - awayF * 2.8 + sideF * 1.4 + Vector((0, 0, 0.5))
    hd0 = pl0 + Vector((0, 0, 1.1))
    u1 = (hd0 - cEnd).normalized()
    u2 = (pos(F1) - cEnd).normalized()
    aimEnd = cEnd + (u1 + u2).normalized() * 6.0
    lensE = max(16.0, min(30.0, 10.125 / math.tan((u1.angle(u2) + 0.35) / 2.0)))
    print(f"S8_110 финал C: объектив {lensE:.1f}")
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(pos(CUT_C) + Vector((0, 0, -2.0))), 26),
        (T_DROP, tuple(cC), tuple(pos(T_DROP) + Vector((0, 0, -3.0))), 26),
        (f_land + 2, tuple(cC + Vector((0.0, -0.3, 0.0))), (q.x, q.y, q.z + 0.6), 28),
        (f_roll + 10, tuple(cC + Vector((-0.4, -0.8, -0.2))), (pl0.x, pl0.y, pl0.z + 0.7), 30),
        (f_roll + 30, tuple(cC.lerp(cEnd, 0.35)),
         tuple(pl0.lerp(pos(f_roll + 30), 0.3) + Vector((0, 0, 1.0))), 24),
        (F1, tuple(cEnd), tuple(aimEnd), lensE),
    ], shake=0.012, seed=11044, ease="AUTO")
    S5.jolt(cams["C"], T_DROP - 4, amp=0.05, dur=12, seed=11045)
    _ = w
    return dict(frames=(F0, F1))
