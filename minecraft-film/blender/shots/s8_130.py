"""s8_130 · Свет (≈8 с = 200 кадров). Музыка: «Achilles» продолжается.

A (1–60): с поля, из-за спины 1DEX1: раненый дракон бьётся в небе, из его
   тела вырываются первые лучи света (как в игре, когда дракон умирает).
B (61–120): рядом с драконом: лучей всё больше, вокруг тела хлопают
   взрывы, шкура начинает таять по шуму; Херобрин на шее, меч в руке,
   свет на его лице.
C (121–200): с поля: 1DEX1 падает на колени. Херобрин спрыгивает с
   дракона (сальто назад) и летит вниз; дракон тает и вспыхивает белым —
   сверху, как снег, сыплются пепел и фиолетовые искры.
"""

import math

from mathutils import Vector

from mcfilm import anim, dragon, fight, look, particles, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 200
CUT_B, CUT_C = 61, 121
T_RAYS = 20                  # первые лучи
T_GONE = 160                 # дракон растаял: вспышка
T_DIS = 96                   # шкура начинает таять
T_KNEEL = 124                # 1DEX1 на колени
T_JUMP = 136                 # Херобрин спрыгивает
G_F = 9.81 * 1.6 / 576.0
WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}


def _pain(f):
    """Шея и голова задраны вверх, голова мотается (крик)."""
    r = math.radians
    neck = [(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (r(-12.0), r(4.0 * math.sin(f * 0.5)), 0.0),
            (r(-30.0), r(8.0 * math.sin(f * 0.5 - 0.6)), 0.0),
            (r(-45.0), r(12.0 * math.sin(f * 0.5 - 1.2)), 0.0)]
    return {"neck": neck, "head": (r(-60.0), r(16.0 * math.sin(f * 0.6 - 1.6)), 0.0)}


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
    SO.castle_fires(env, F0, F1, view=view, seed=13001)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=13002)
    particles.WIND = (1.2, 0.4, 0.0)
    weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=0.55, lean=0.18, seed=13003)
    weather.rain_sound((F0, F1), vol=0.35, seed=13004)

    def gz(x, y):
        return S5.ground_z(x, y)

    fx, fy = S8.FIELD
    H = gz(fx, fy) + 44.0

    # ================= дракон: тормозит, всплывает, умирает =================
    path = [(F0, (fx - 8.0, fy - 16.0, H - 1.0)), (40, (fx + 1.0, fy - 12.0, H + 0.5)),
            (80, (fx + 5.0, fy - 9.5, H + 3.0)), (T_GONE, (fx + 7.0, fy - 8.0, H + 8.0)),
            (F1, (fx + 7.5, fy - 7.8, H + 10.0))]
    d = dragon.build("Dragon", location=path[0][1], facing=112.0, scale=S8.YOUNG_SCALE,
                     eye_glow=16.0)

    def period(f):
        return 0.9 + 1.4 * min(1.0, f / 120.0)

    def pain(f):
        return (0.75, _pain(f))

    pos = dragon.fly(d, F0, F1, path, period=period, glide=[(T_GONE - 20, F1)],
                     roar=[(F0, 40), (70, 110), (128, T_GONE)], pitch_gain=4.0, extra=pain)
    dragon.eyes(d, T_DIS, 16.0)
    dragon.eyes(d, T_GONE - 10, 40.0)
    dragon.death(d, T_RAYS, T_GONE, dissolve=(T_DIS, T_GONE), rays=60, seed=13050,
                 camera=view)
    sfx.at(F0 + 2, "mob/enderdragon/growl3", obj=d.rig, vol=1.1, pitch=0.7)
    sfx.at(70, "mob/enderdragon/growl2", obj=d.rig, vol=1.0, pitch=0.6)
    sfx.at(128, "mob/enderdragon/growl4", obj=d.rig, vol=1.0, pitch=0.55)
    for f in range(12, T_GONE, 30):
        sfx.at(f, "mob/enderdragon/wings3", obj=d.rig, vol=0.5, pitch=0.8)

    # вспышка: дракон рассыпается в свет
    pg = pos(T_GONE)
    for k in range(3):
        particles.burst(f"GoneLight{k}", tuple(pg), T_GONE + k * 2, kind="light", count=40,
                        speed=(3.0, 11.0), life=(20, 44), size=(0.7, 0.2), gravity=-0.5,
                        camera=view, seed=13060 + k, radius=3.0)
    particles.burst("GonePortal", tuple(pg), T_GONE, kind="portal", count=50,
                    speed=(2.0, 8.0), life=(30, 60), size=(0.25, 0.08), gravity=-2.0,
                    camera=view, seed=13063, radius=3.5)
    import bpy
    lt = bpy.data.lights.new("GoneFlash", "POINT")
    lt.color = (1.0, 0.92, 1.0)
    lt.shadow_soft_size = 6.0
    lob = bpy.data.objects.new("GoneFlash", lt)
    sc.collection.objects.link(lob)
    lob.location = pg
    for f, e in ((T_GONE - 1, 0.0), (T_GONE + 2, 900000.0), (T_GONE + 30, 0.0)):
        lt.energy = e
        lt.keyframe_insert("energy", frame=f)
    weather.flash_sky(T_GONE, strength=2.2)
    sfx.at(T_GONE, "random/explode2", pos=tuple(pg), vol=1.2, pitch=0.6, reach=12.0)
    sfx.at(T_GONE + 1, "random/explode4", pos=tuple(pg), vol=1.0, pitch=0.5, reach=12.0)
    # риг убираем: после вспышки дракона нет
    d.rig.keyframe_insert("scale", frame=T_GONE + 1)
    d.rig.scale = (0.0, 0.0, 0.0)
    d.rig.keyframe_insert("scale", frame=T_GONE + 2)
    d.rig.scale = (1.0, 1.0, 1.0)

    # пепел и искры, как снег: высоко — от вспышки, у поля — вокруг 1DEX1
    dx_, dy_ = S8.DEX_STAND
    gd = gz(dx_, dy_)
    particles.fall("AshHigh", (pg.x, pg.y, pg.z - 4.0), (T_GONE, T_GONE + 12), radius=9.0,
                   z=(0.0, 8.0), kind="ash", count=90, size=(0.12, 0.08), life=(60, 90),
                   camera=view, seed=13070)
    mid = Vector((dx_, dy_, gd)).lerp(Vector((pg.x, pg.y, gd)), 0.4)
    particles.fall("Ash", tuple(mid), (T_GONE + 4, F1), radius=14.0, z=(1.0, 16.0),
                   kind="ash", count=170, size=(0.07, 0.05), life=(70, 110), camera=view,
                   seed=13071)
    particles.fall("Sparks", tuple(mid), (T_GONE + 6, F1), radius=12.0, z=(2.0, 16.0),
                   kind="portal", count=60, gravity=-3.0, size=(0.05, 0.03), life=(60, 90),
                   camera=view, seed=13072)

    def M(f, off=(0.0, 0.0, 0.0), bone="body"):
        return S8.seat_matrix(d, f, off, bone)

    # ================= Херобрин: на шее, потом спрыгивает =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(M(F0, S8.NECK_SEAT, "neck1").translation),
                    turn=0.0)
    BAL = fight._add(anim.POSES["stand"], {
        **WIDE, "chest": (8, 0, 0), "head": (-6, 0, 0),
        "arm_up.R": (-30, 0, -30), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-10, 0, 60), "arm_lo.L": (-10, 0, 0)})
    LOW = fight._add(anim.POSES["crouch"], {**WIDE, "chest": (20, 0, 0), "head": (-30, 0, 0),
                                             "arm_up.R": (-30, 0, -20), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-30, 0, 40), "drop": 0.4})
    hb.pose(F0, fight._add(BAL, {"arm_up.R": (-30, 0, 20), "head": (16, 0, 0)}))
    hb.pose(12, LOW, easing="EASE_IN_OUT")
    hb.pose(40, fight._add(LOW, {"head": (-20, 30, 0)}), easing="EASE_IN_OUT")
    hb.pose(70, fight._add(LOW, {"head": (-10, -30, 0), "chest": (14, 0, 0)}),
            easing="EASE_IN_OUT")
    # стоит в свете, меч опущен — смотрит вниз, на поле
    LOOKDN = fight._add(BAL, {"head": (30, 10, 0), "chest": (10, 0, 0),
                              "arm_up.R": (-6, 0, -10), "arm_lo.R": (-10, 0, 0)})
    hb.pose(96, LOOKDN, easing="EASE_IN_OUT")
    hb.pose(T_JUMP - 8, fight._add(LOOKDN, {"head": (34, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_JUMP - 2, fight._add(anim.POSES["crouch"], {**WIDE, "chest": (20, 0, 0),
                                                         "arm_up.R": (30, 0, -10),
                                                         "arm_up.L": (30, 0, 10),
                                                         "drop": 0.6}), easing="EASE_IN")
    S8.ride(hb, d, F0, T_JUMP, offset=S8.NECK_SEAT, bone="neck1")
    # прыжок: баллистика с места на шее в HB_LAND (рядом с 1DEX1)
    p0 = M(T_JUMP, S8.NECK_SEAT, "neck1").translation.copy()
    tgt = Vector((S8.HB_LAND[0], S8.HB_LAND[1], gz(*S8.HB_LAND)))
    vz0 = 0.12
    T = (vz0 + math.sqrt(vz0 * vz0 + 2.0 * G_F * (p0.z - tgt.z))) / G_F
    vxy = (tgt - p0).xy / T
    f_land = T_JUMP + int(round(T))
    print(f"S8_130 Херобрин прыгает с {p0.z - tgt.z:.1f} м, падает {T:.1f} кадров "
          f"(до кадра {f_land}), вбок {vxy.length * 24:.1f} м/с")
    to_dex = Vector((S8.DEX_STAND[0], S8.DEX_STAND[1], 0.0)) - Vector((tgt.x, tgt.y, 0.0))
    turn_land = math.degrees(math.atan2(to_dex.x, -to_dex.y))
    turn0 = hb._turn
    while turn_land - turn0 > 180:
        turn_land -= 360
    while turn_land - turn0 < -180:
        turn_land += 360
    for k in range(1, int(T) + 1):
        f = T_JUMP + k
        if f > F1 + 2:
            break
        t = k
        q = Vector((p0.x + vxy.x * t, p0.y + vxy.y * t,
                    p0.z + vz0 * t - 0.5 * G_F * t * t))
        u = min(1.0, k / 40.0)
        hb.place(f, tuple(q), turn=turn0 + (turn_land - turn0) * (u * u * (3 - 2 * u)),
                 interp="LINEAR")
        hb.tilt(f, 0.0, 0.0, interp="LINEAR")
    hb._loc = tuple(tgt)
    # сальто назад (cog +360), потом падает раскинув руки, к земле — группируется
    FALL = fight._add(anim.POSES["arms_wide"], {"head": (-10, 0, 0), "leg_up.R": (-20, 0, -10),
                                                "leg_lo.R": (30, 0, 0), "leg_up.L": (6, 0, 10),
                                                "leg_lo.L": (20, 0, 0)})
    TUCKP = anim.POSES["tuck"]
    hb.pose(T_JUMP + 2, fight._add(TUCKP, {"cog": (60.0, 0.0, 0.0)}), easing="EASE_OUT")
    hb.pose(T_JUMP + 10, fight._add(TUCKP, {"cog": (220.0, 0.0, 0.0)}))
    hb.pose(T_JUMP + 18, fight._add(FALL, {"cog": (360.0, 0.0, 0.0)}), easing="EASE_OUT")
    for k, f in enumerate(range(T_JUMP + 24, F1 - 8, 6)):
        sw = 1 if k % 2 else -1
        hb.pose(f, fight._add(FALL, {"cog": (360.0, 0.0, 0.0), "arm_up.R": (10 * sw, 0, 0),
                                     "arm_up.L": (-10 * sw, 0, 0), "head": (-14, 0, 0)}),
                easing="EASE_IN_OUT")
    LANDP = fight._add(anim.POSES["crouch"], {"cog": (360.0, 0.0, 0.0), "chest": (10, 0, 0),
                                              "arm_up.R": (-50, 0, -30), "arm_up.L": (-40, 0, 40),
                                              "head": (10, 0, 0)})
    hb.pose(F1, LANDP, easing="EASE_IN_OUT")
    pref = [float(F0), 0.0]
    hb.rig["grip_pref_R"] = pref
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=16.0, start=16.0, dur=1)
    V.eyes_glow(hb.ch, T_JUMP, strength=24.0, start=16.0, dur=8)
    hb.life(F0, F1, seed=13006, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_JUMP, "entity/player/attack/sweep", obj=hb.rig, vol=0.5, pitch=0.6)

    # ================= 1DEX1 на поле =================
    pdx = Vector((dx_, dy_, gd))

    def turn_to(pt, frm):
        dv = Vector(pt) - Vector(frm)
        return math.degrees(math.atan2(dv.x, -dv.y))

    a = S7.dex(frame=F0, loc=tuple(pdx), turn=turn_to(pos(F0), pdx))
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(pdx), turn=turn_to(pos(F0), pdx))
    a.place(T_KNEEL, turn=turn_to(pos(T_KNEEL), pdx))
    SHOUT = fight._add(anim.POSES["stand"], {"head": (-50, 0, 0), "chest": (-16, 0, 0),
                                             "arm_up.R": (-40, 0, -40), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-50, 0, 50), "arm_lo.L": (-40, 0, 0),
                                             "leg_up.R": (-10, 0, 0), "leg_up.L": (8, 0, 0)})
    a.pose(F0, fight._add(SHOUT, {"head": (-4, 0, 0)}))
    STARE = fight._add(anim.POSES["stand"], {"head": (-46, 0, 0), "chest": (-6, 0, 0),
                                             "arm_up.R": (-10, 0, -10), "arm_lo.R": (-20, 0, 0),
                                             "arm_up.L": (-6, 0, 8)})
    a.pose(30, STARE, easing="EASE_IN_OUT")
    a.pose(T_KNEEL - 6, fight._add(STARE, {"head": (-40, 0, 0), "chest": (4, 0, 0)}),
           easing="EASE_IN_OUT")
    KNEEL = fight._add(anim.POSES["kneel"], {"chest": (14, 0, 0), "head": (-30, 0, 0),
                                             "arm_up.R": (-20, 0, -14), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-10, 0, 14)})
    a.pose(T_KNEEL + 6, KNEEL, easing="EASE_IN")
    sfx.at(T_KNEEL + 6, "step/grass3", obj=a.rig, vol=0.8, pitch=0.8)
    a.pose(T_KNEEL + 20, fight._add(KNEEL, {"head": (-38, 0, 0), "chest": (6, 0, 0)}),
           easing="EASE_IN_OUT")
    # вспышка: закрывается рукой
    SHIELD = fight._add(KNEEL, {"arm_up.L": (-120, 0, -30), "arm_lo.L": (-70, 0, 0),
                                "head": (-10, 0, 0), "chest": (20, 0, 0)})
    a.pose(T_GONE + 3, SHIELD, easing="EASE_OUT")
    a.pose(T_GONE + 14, SHIELD)
    a.pose(T_GONE + 28, fight._add(KNEEL, {"head": (-24, 0, 0), "chest": (10, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(F1, fight._add(KNEEL, {"head": (-14, 0, 0), "chest": (18, 0, 0)}),
           easing="EASE_IN_OUT")
    a.face(F0, brows="sad", mouth=0.8, lids=0.2)
    a.face(40, brows="sad", mouth=0.1, lids=0.2)
    a.face(T_KNEEL + 6, brows="sad", mouth=0.0, lids=0.5)
    a.face(T_GONE + 3, brows="sad", mouth=0.2, lids=0.9)
    a.face(T_GONE + 28, brows="sad", mouth=0.0, lids=0.4)
    a.life(F0, F1, seed=13007, amount=0.1, gaze=False)
    a._loc = tuple(pdx)

    hb.finish(ground=False)
    a.finish()

    # ================= камеры =================
    head_dex = pdx + Vector((0, 0, 1.6))

    def ground_cam(f, back_m, side_m, up_m, lens, lift=0.0, head=None):
        hd = head or head_dex
        tod = (pos(min(f, T_GONE)) - pdx).xy.to_3d().normalized()
        side = Vector((-tod.y, tod.x, 0.0))
        cam = pdx - tod * back_m + side * side_m + Vector((0, 0, up_m))
        u1 = (hd - cam).normalized()
        u2 = (pos(min(f, T_GONE)) + Vector((0, 0, lift)) - cam).normalized()
        aim = cam + (u1 + u2).normalized() * 6.0
        # голова и дракон по краям кадра — объектив шире, чтобы оба были с запасом
        ang = u1.angle(u2)
        lens = max(15.0, min(lens, 10.125 / math.tan((ang + 0.32) / 2.0)))
        return (f, tuple(cam), tuple(aim), lens)

    look.camera_move(cams["A"], [ground_cam(f, 3.4, 1.3, 0.5, 22) for f in (F0, 30, CUT_B - 1)],
                     shake=0.012, seed=13041, ease="AUTO")

    def ride_keys(f0, f1, cam_local, aim_local, lens, step=2):
        out = []
        for f in list(range(f0, f1, step)) + [f1]:
            m = M(f)
            t = (f - f0) / max(1, f1 - f0)
            cl = Vector(cam_local[0]).lerp(Vector(cam_local[1]), t)
            al = Vector(aim_local[0]).lerp(Vector(aim_local[1]), t)
            out.append((f, tuple(m @ cl), tuple(m @ al), lens))
        return out

    look.camera_move(cams["B"], ride_keys(CUT_B, CUT_C - 1, ((11.0, -1.5, 2.0), (9.0, -2.5, 2.6)),
                                          ((0.0, -0.6, 0.6), (0.0, -1.4, 1.0)), 24),
                     shake=0.03, seed=13042, ease="AUTO")
    S5.jolt(cams["B"], 100, amp=0.06, dur=10, seed=13043)
    # C: над плечом 1DEX1 (он на коленях), дракон — вверху кадра; после вспышки
    # камера опускается к нему, пепел сыплется
    kneel_head = pdx + Vector((0, 0, 1.15))
    keysC = [ground_cam(f, 2.4, 1.0, 0.55, 20, head=kneel_head)
             for f in (CUT_C, 140, T_GONE)]
    fC, camC, _aim, _l = keysC[-1]
    camC = Vector(camC)
    keysC.append((T_GONE + 20, tuple(camC + Vector((0, 0, -0.1))),
                  tuple(kneel_head.lerp(pos(T_GONE), 0.12)), 22))
    keysC.append((F1, tuple(camC + Vector((0, 0, -0.15)) + (kneel_head - camC).normalized() * 0.5),
                  tuple(kneel_head.lerp(pos(T_GONE), 0.07)), 24))
    look.camera_move(cams["C"], keysC, shake=0.012, seed=13044, ease="AUTO")
    S5.jolt(cams["C"], T_GONE, amp=0.08, dur=18, seed=13045)
    _ = w
    return dict(frames=(F0, F1))
