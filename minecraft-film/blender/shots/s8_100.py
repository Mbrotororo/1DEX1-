"""s8_100 · Бой на драконе (12 с = 288 кадров).

A (1–56): спереди-слева от летящего дракона (за ним — замок в грозе):
   Херобрин перепрыгивает с шеи на спину, к 1DEX1. Оба в стойке.
B (57–150): сбоку, камера летит с драконом: красный меч против топора на
   ветру. Удар Херобрина — 1DEX1 парирует топором (искры); 1DEX1 рубит
   сверху — Херобрин принимает на меч; выпад Херобрина — 1DEX1 уходит
   корпусом и бьёт левой в лицо, потом локтем. Херобрин отшатывается.
C1 (151–170): Херобрин крупно: вспышка молнии, глаза разгораются.
C2 (171–206): дракон круто идёт вверх. Херобрин пригибается, хватается
   левой за шип на спине — и толкает 1DEX1 ногой в грудь. 1DEX1 отлетает,
   падает на спину и катится вниз по крутой спине к хвосту.
D (207–232): у основания хвоста: 1DEX1 в последний момент цепляется рукой
   за край хвоста и висит над пропастью, топор в другой руке. Пальцы
   соскальзывают.
E (233–288): камера падает вместе с ним: 1DEX1 кувыркается вниз, над ним
   уходит вверх дракон с Херобрином. Дракон кричит.
"""

import math

from mathutils import Matrix, Vector

from mcfilm import anim, dragon, fight, look, particles, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8
from shots import s9_160 as P160
from shots import s9_186 as P186

F0, F1 = 1, 288
CUT_B, CUT_C1, CUT_C2, CUT_D, CUT_E = 57, 151, 171, 207, 233
WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}
T_HOP = (12, 26)
T_SLASH, T_CHOP, T_THR = 60, 80, 100
T_JAB, T_ELB = 108, 119
SWORD_GAP = (0.0, 26.0, 0.0)  # между 2-м и 3-м шипом: 2,2 м до Херобрина
T_KICK = 180                 # начало толчка ногой (попадание — +7)
T_LAND_BACK = 196            # 1DEX1 упал на спину
T_TAIL = 206                 # докатился до основания хвоста
T_GRAB, T_SLIP = 207, 226    # висит на хвосте
G_F = 9.81 * 1.6 / (24.0 * 24.0)     # киношная g, м/кадр²


def _path(Z):
    # продолжение s8_090 (конец: (−60, −16, Z+54), курс на запад-северо-запад):
    # дуга влево над западной долиной к югу, потом крутой набор высоты
    return [(F0, (-60.0, -16.0, Z + 54.0)), (30, (-80.0, -18.0, Z + 53.6)),
            (70, (-96.0, -40.0, Z + 52.6)), (120, (-92.0, -80.0, Z + 50.6)),
            (165, (-72.0, -104.0, Z + 49.0)), (200, (-58.0, -114.0, Z + 59.0)),
            (240, (-48.0, -120.0, Z + 74.0)), (F1, (-42.0, -124.0, Z + 92.0))]


def _heading(v):
    return math.degrees(math.atan2(v.x, -v.y))


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = env["scene"]
    names = ["A", "B", "C1", "C2", "D", "E"]
    cams = {n: look.camera(f"Cam{n}", lens=30, loc=(0, 0, 0)) for n in names}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C1, cams["C1"]), (CUT_C2, cams["C2"]),
            (CUT_D, cams["D"]), (CUT_E, cams["E"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=10001)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=10002)
    particles.WIND = (1.2, 0.4, 0.0)
    weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=0.55, lean=0.18, seed=10003)
    weather.rain_sound((F0, F1), vol=0.35, seed=10004)
    sfx.at(F0, "synth/wind", vol=0.5, flat=True, var=0.0, dur=12.5)

    # ================= дракон =================
    path = _path(Z)
    d = dragon.build("Dragon", location=path[0][1], facing=-70.0, scale=S8.YOUNG_SCALE,
                     eye_glow=16.0)
    pos = dragon.fly(d, F0, F1, path, period=0.85, glide=[(F0, 150)],
                     roar=[(244, 258)], pitch_gain=20.0)
    for f in range(160, F1, 22):
        sfx.at(f, "mob/enderdragon/wings4", obj=d.rig, vol=0.7)
    sfx.at(244, "mob/enderdragon/growl3", obj=d.rig, vol=1.0, pitch=1.15)
    # запас высоты над замком/рельефом по пути
    clear = min(pos(f).z - max(S5.ground_z(pos(f).x, pos(f).y), (S5.top_at(
        w, pos(f).x, pos(f).y, Z, 90) or 0)) for f in range(F0, F1 + 1, 8))
    print(f"S8_100 запас высоты дракона {clear:.1f} м")

    def M(f, off=(0.0, 0.0, 0.0), bone="body"):
        return S8.seat_matrix(d, f, off, bone)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(M(F0, S8.SEAT).translation), turn=0.0)
    S7.axe_in_hand_from_start(a, F0)
    G = anim.POSES["guard"]
    A_G = fight._add(G, {**WIDE, "chest": (8, 0, 0), "head": (-6, 0, 0)})
    GUARD_D = fight._add(anim.POSES["crouch"],
                         {**WIDE, "chest": (-14, 0, 0), "head": (-14, 0, 0),
                          "arm_up.R": (-120, 0, 18), "arm_lo.R": (-14, 0, 0),
                          "arm_up.L": (-68, 0, -24), "arm_lo.L": (-10, 0, 0)})
    # прибавки к стойке guard (у неё рука уже поднята: −38 / −62)
    A_PARRY = fight._add(A_G, {"arm_up.R": (-57, 0, 40), "arm_lo.R": (2, 0, 0),
                               "chest": (4, 24, 0), "head": (-6, -14, 0)})
    # перед замахом левая опускается вниз-наружу: Херобрин пригибается вперёд,
    # и его голова оказывается там, где левая рука стоит в стойке
    A_G_LOW = fight._add(A_G, {"arm_up.L": (34, 0, 14), "arm_lo.L": (34, 0, 0)})
    # замах одной правой, левая внизу для равновесия
    CHOP_UP = fight._add(A_G_LOW, {"chest": (-12, -6, 0), "head": (-10, 0, 0),
                                   "arm_up.R": (-150, 0, 24), "arm_lo.R": (-30, 0, 0)})
    a.pose(F0, GUARD_D)
    a.pose(16, A_G, easing="EASE_IN_OUT")
    a.face(F0, brows="angry", mouth=0.0, lids=0.2)
    # парирует удар меча топором
    a.pose(T_SLASH + 3, A_G)
    a.pose(T_SLASH + 6, A_PARRY, easing="EASE_OUT")
    a.pose(T_SLASH + 11, fight._add(A_PARRY, {"chest": (-6, 6, 0), "drop": 0.3}))
    a.pose(T_SLASH + 18, A_G, easing="EASE_IN_OUT")
    # рубит сверху
    a.swing(T_CHOP, "chop", base=A_G)
    # уходит от выпада корпусом и бьёт левой, потом локтем
    a.pose(T_THR + 2, A_G)
    a.pose(T_THR + 6, fight._add(A_G, {"chest": (4, -26, -16), "head": (0, 16, 8),
                                       "drop": 0.4}), easing="EASE_OUT")
    f_jab = fight.punch(a, T_JAB, "jab", base=A_G, speed=1.1)
    # локоть — левый, свободной рукой: правым (с топором) лезвие шло в свою голову
    f_elb = fight.punch(a, T_ELB, "elbow_l", base=A_G)
    a.pose(140, fight._add(A_G, {"head": (-4, 0, -8)}), easing="EASE_IN_OUT")
    a.pose(160, fight._add(A_G, {"head": (-4, 0, -4)}), easing="EASE_IN_OUT")
    a.face(f_jab, brows="angry", mouth=0.3, lids=0.3)
    a.face(f_elb + 6, brows="angry", mouth=0.0, lids=0.25)
    # замах сверху — и получает ногой в грудь
    a.pose(171, A_G_LOW, easing="EASE_IN_OUT")
    a.pose(181, CHOP_UP, easing="EASE_OUT")
    f_hit = T_KICK + 7
    a.pose(f_hit, CHOP_UP)
    KNOCK = fight._add(anim.POSES["stand"], {
        "chest": (30, 0, 0), "head": (24, 0, 0),
        "arm_up.R": (-70, 0, -40), "arm_lo.R": (-30, 0, 0),
        "arm_up.L": (-80, 0, 40), "arm_lo.L": (-30, 0, 0),
        "leg_up.R": (-50, 0, -6), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (-36, 0, 6), "leg_lo.L": (30, 0, 0)})
    a.pose(f_hit + 3, KNOCK, easing="EASE_OUT")
    a.face(f_hit + 1, brows="up", mouth=0.6, lids=0.6)
    sfx.at(f_hit, "damage/hit2", obj=a.rig, vol=1.0)
    sfx.at(f_hit, "entity/player/attack/knockback", obj=a.rig, vol=0.9)
    # на спине, катится: руки в стороны ищут, за что схватиться
    SLIDE = fight._add(anim.POSES["stand"], {
        "head": (-30, 0, 0), "chest": (-6, 0, 0),
        "arm_up.R": (-20, 0, -70), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-40, 0, 80), "arm_lo.L": (-10, 0, 0),
        "leg_up.R": (-30, 0, -10), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (-10, 0, 10), "leg_lo.L": (14, 0, 0)})
    a.pose(T_LAND_BACK - 1, KNOCK)
    a.pose(T_LAND_BACK + 2, SLIDE, easing="EASE_OUT")
    a.pose(T_LAND_BACK + 6, fight._add(SLIDE, {"arm_up.L": (-60, 0, 10),
                                               "leg_up.L": (-20, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_TAIL, fight._add(SLIDE, {"arm_up.L": (-120, 0, 20), "head": (10, 0, 0)}),
           easing="EASE_IN_OUT")
    sfx.at(T_LAND_BACK, "damage/fallsmall", obj=a.rig, vol=0.9)
    for k, f in enumerate(range(T_LAND_BACK + 1, T_TAIL, 3)):
        sfx.at(f, f"step/stone{1 + k % 4}", obj=a.rig, vol=0.45, pitch=0.8)
    a.face(T_LAND_BACK, brows="sad", mouth=0.5, lids=0.5)
    # висит на хвосте: левая вверх (рука ставится в точку после finish), ноги болтаются
    HANG = fight._add(anim.POSES["stand"], {
        "arm_up.L": (-176, 0, -6), "arm_lo.L": (-4, 0, 0),
        "arm_up.R": (-20, 0, -30), "arm_lo.R": (-30, 0, 0),
        "head": (-30, -10, 0), "chest": (-4, 0, 0),
        "leg_up.R": (-14, 0, -4), "leg_lo.R": (24, 0, 0),
        "leg_up.L": (8, 0, 4), "leg_lo.L": (10, 0, 0)})
    a.pose(T_GRAB, HANG)
    a.pose(T_GRAB + 6, fight._add(HANG, {"leg_up.R": (-20, 0, 0), "leg_up.L": (20, 0, 0),
                                         "arm_up.R": (-30, 0, -20)}), easing="EASE_IN_OUT")
    a.pose(T_GRAB + 12, fight._add(HANG, {"leg_up.R": (18, 0, 0), "leg_up.L": (-24, 0, 0),
                                          "arm_up.R": (-60, 0, -30), "head": (-40, 6, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_SLIP - 1, fight._add(HANG, {"head": (-50, 0, 0)}), easing="EASE_IN_OUT")
    a.face(T_GRAB, brows="angry", mouth=0.4, lids=0.4)
    a.face(T_GRAB + 14, brows="up", mouth=0.2, lids=0.1)
    a.face(T_SLIP, brows="up", mouth=0.7, lids=0.0)
    sfx.at(T_GRAB, "entity/player/attack/weak", obj=a.rig, vol=0.6)
    sfx.at(T_SLIP, "step/stone2", obj=a.rig, vol=0.5, pitch=1.3)
    # падает: руки и ноги врозь, кувыркается
    FALL = fight._add(anim.POSES["arms_wide"], {
        "head": (-20, 0, 0), "leg_up.R": (-30, 0, -14), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (10, 0, 14), "leg_lo.L": (20, 0, 0)})
    # кувырок вокруг центра тела (кость cog): pose() ставит cog в каждой позе,
    # поэтому угол кувырка — в самих позах
    def tumble(f):
        t = max(0.0, (f - T_SLIP) / (F1 - T_SLIP))
        return (-420.0 * t ** 1.3, 40.0 * t, 0.0)

    for k, f in enumerate(range(T_SLIP + 4, F1 + 1, 6)):
        sw = math.sin(k * 1.1)
        a.pose(f, fight._add(FALL, {"cog": tumble(f),
                                    "arm_up.R": (24 * sw, 0, 0), "arm_up.L": (-24 * sw, 0, 0),
                                    "leg_up.R": (18 * sw, 0, 0), "leg_up.L": (-18 * sw, 0, 0)}))
    if (F1 - T_SLIP - 4) % 6:
        a.pose(F1, fight._add(FALL, {"cog": tumble(F1)}))
    a.life(F0, F1, seed=10005, amount=0.08, gaze=False)

    # где он: на спине (до удара), полёт назад, катится к хвосту
    S8.ride_path(a, d, [
        (F0, S8.SEAT, "body"), (18, S8.SEAT, "body"),
        (30, SWORD_GAP, "body", 0.3),               # шаг назад через шип: дистанция меча
        (T_THR + 1, SWORD_GAP, "body"),
        (T_JAB, S8.SEAT, "body", 0.3),              # нырнул под выпад — вплотную
        (f_hit, S8.SEAT, "body"),
        (T_LAND_BACK, (0.0, 24.0, 6.0), "body", 0.45, -90.0),
        (T_LAND_BACK + 5, (0.0, 38.0, 6.0), "body", 0.0, -90.0),
        (T_TAIL, (0.0, 0.0, 9.0), "tail1", 0.0, -90.0)])
    # висит на левом краю хвоста (рука — у края шипа tail2)
    GRIP = (6.0, 0.0, 5.0)
    hang_root = {}
    for f in range(T_GRAB, T_SLIP + 1):
        mt = M(f, GRIP, "tail2")
        mb = M(f)
        left = (mb.to_3x3() @ Vector((1.0, 0.0, 0.0)))
        left.z = 0.0
        left.normalize()
        fwd = Vector((-left.y, left.x, 0.0))          # нос дракона (влево от «лево» — вперёд)
        fwd = -fwd if (mb.to_3x3() @ Vector((0.0, -1.0, 0.0))).dot(fwd) < 0 else fwd
        k = f - T_GRAB
        sway = 0.16 * math.sin(k * 0.33) * math.exp(-k / 30.0)
        hand = mt.translation
        root = hand + left * 0.18 - fwd * (0.33 - sway) - Vector((0.0, 0.0, 1.9))
        hang_root[f] = root
        a.place(f, tuple(root), turn=_heading(-left), interp="LINEAR")
        a.tilt(f, 0.0, math.degrees(sway * 0.5), interp="LINEAR")
    # сорвался: дальше — свободное падение с той скоростью, что была у руки
    p = hang_root[T_SLIP].copy()
    v = hang_root[T_SLIP] - hang_root[T_SLIP - 1]
    fall_pts = {}
    for f in range(T_SLIP + 1, F1 + 1):
        v.z -= G_F
        v *= 0.996
        p = p + v
        fall_pts[f] = p.copy()
        a.place(f, tuple(p), interp="LINEAR")
        a.tilt(f, 0.0, 0.0, interp="LINEAR")
    a._loc = tuple(p)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(M(F0, S8.NECK_SEAT, "neck2").translation),
                    turn=0.0)
    HB_G = fight._add(G, {**WIDE, "head": (-4, 0, 0)})
    RAISE = fight._add(HB_G, {"arm_up.R": (-60, 0, 6), "arm_lo.R": (52, 0, 0),
                              "head": (-8, 0, 0)})
    # меч над головой поперёк (итог: плечо −128/30, локоть −40)
    HB_BLOCK = fight._add(HB_G, {"arm_up.R": (-90, 0, 40), "arm_lo.R": (22, 0, 0),
                                 "chest": (-6, 6, 0), "head": (-12, 0, 0),
                                 "arm_up.L": (-74, 0, -42), "arm_lo.L": (0, 0, 0)})
    CROUCH = fight._add(anim.POSES["crouch"], WIDE)
    # глубокий присед: шип всего 0,34 м над спиной, иначе левая не дотянется
    # (высоту корня ставит seat_feet после finish — стопы на спине)
    HB_GRIP = fight._add(anim.POSES["crouch"], {
        **WIDE, "chest": (40, 0, 0), "head": (-48, 0, 0),
        "leg_up.R": (-34, 0, 0), "leg_lo.R": (50, 0, 0),
        "leg_up.L": (-34, 0, 0), "leg_lo.L": (50, 0, 0),
        "arm_up.R": (-40, 0, -20), "arm_lo.R": (-30, 0, 0), "drop": 0.5})
    # корпус наклонён сильнее: в ударе он откидывается (−22°), а рука на шипе
    HB_KICK = fight._add(HB_GRIP, {"chest": (22, 0, 0), "head": (-18, 0, 0)})
    # толчок ногой из глубокого приседа: колено к груди, потом разгибание —
    # бедро поднимается меньше, чем в push_kick от обычного приседа (стопа в живот)
    fight.PUNCH.setdefault("push_kick_low", (7, 10, [
        (0.5, {"chest": (-4, 0, 0), "leg_up.R": (-60, 0, 0)}),
        (1.0, {"chest": (-22, 0, 0), "head": (12, 0, 0), "leg_up.R": (-61, 0, 0),
               "leg_lo.R": (-125, 0, 0), "arm_up.R": (14, 0, 24)})]))
    hb.pose(F0, RAISE)
    hb.pose(T_HOP[0] - 4, RAISE)
    hb.pose(T_HOP[0], fight._add(CROUCH, {"arm_up.R": (-40, 0, 0)}), easing="EASE_IN")
    hb.pose(T_HOP[0] + 4, fight._add(anim.POSES["tuck"], {"arm_up.R": (-60, 0, 10)}),
            easing="EASE_OUT")
    hb.pose(T_HOP[1] - 2, fight._add(anim.POSES["stand"], {
        **WIDE, "leg_up.R": (-30, 0, -12), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (-24, 0, 12), "leg_lo.L": (30, 0, 0), "arm_up.R": (-60, 0, 10)}))
    hb.pose(T_HOP[1], fight._add(CROUCH, {"drop": 0.6}), easing="EASE_OUT")
    hb.pose(T_HOP[1] + 10, HB_G, easing="EASE_IN_OUT")
    sfx.at(T_HOP[1], "step/stone3", obj=hb.rig, vol=0.7, pitch=0.8)
    sfx.mark(hb.rig, T_HOP[0], "jump")
    # удар справа — парирован
    hb.swing(T_SLASH, "slash", base=HB_G)
    # принимает рубку на меч над головой
    hb.pose(T_CHOP + 4, HB_G)
    hb.pose(T_CHOP + 8, HB_BLOCK, easing="EASE_OUT")
    hb.pose(T_CHOP + 11, fight._add(HB_BLOCK, {"drop": 0.5, "chest": (8, 0, 0)}))
    hb.pose(T_CHOP + 18, HB_G, easing="EASE_IN_OUT")
    # выпад — 1DEX1 уходит
    hb.swing(T_THR, "thrust", base=HB_G, speed=1.3)
    # получает левой и локтем
    fight.hit(hb, f_jab, "head", side="R", back=0.0, base=HB_G, recover=6, seed=10006)
    fight.hit(hb, f_elb, "head", side="R", power=1.25, back=0.0, base=HB_G, recover=8,
              seed=10007)
    hb.pose(f_elb + 16, fight._add(HB_G, {"head": (18, 0, 6), "chest": (8, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(CUT_C1 + 2, fight._add(HB_G, {"head": (14, 0, 6), "chest": (8, 0, 0)}))
    hb.pose(CUT_C1 + 14, fight._add(HB_G, {"head": (-6, 0, 10)}), easing="EASE_IN_OUT")
    hb.pose(CUT_C2 - 1, fight._add(HB_G, {"head": (-8, 0, 12)}))
    hb.face(CUT_C1, brows="angry", lids=0.35, mouth=0.0)
    hb.face(CUT_C1 + 10, brows="angry", lids=0.1, mouth=0.0)
    # пригнулся, левой за шип — и толкает ногой
    hb.pose(T_KICK - 6, HB_GRIP, easing="EASE_IN_OUT")
    f_k = fight.punch(hb, T_KICK, "push_kick_low", base=HB_KICK, speed=1.0)
    assert f_k == f_hit, (f_k, f_hit)
    hb.pose(T_TAIL, fight._add(HB_GRIP, {"head": (-6, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_SLIP + 6, fight._add(HB_GRIP, {"head": (6, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_GRIP, {"head": (10, -10, 0), "chest": (20, 0, 0)}))
    hb.face(T_KICK, brows="angry", lids=0.25, mouth=0.0)
    sfx.at(f_hit, "entity/player/attack/strong", obj=hb.rig, vol=0.8)
    V.eyes_glow(hb.ch, F0, strength=12.0, start=12.0, dur=1)
    V.eyes_glow(hb.ch, 156, strength=24.0, start=12.0, dur=3)
    V.eyes_glow(hb.ch, 168, strength=14.0, start=24.0, dur=10)
    hb.life(F0, F1, seed=10008, amount=0.05, blinks=False, gaze=False)
    S8.ride_path(hb, d, [
        (F0, S8.NECK_SEAT, "neck2"), (T_HOP[0], S8.NECK_SEAT, "neck2"),
        (T_HOP[1], S8.BACK_FRONT, "body", 0.8),
        (f_jab, S8.BACK_FRONT, "body"), (f_jab + 5, (0.0, -14.5, 0.0), "body"),
        (f_elb, (0.0, -14.5, 0.0), "body"), (f_elb + 6, (0.0, -15.5, 0.0), "body"),
        (CUT_C1 + 14, (0.0, -15.0, 0.0), "body"), (T_KICK - 10, S8.BACK_FRONT, "body"),
        (F1, S8.BACK_FRONT, "body")], yaw=180.0)

    a.finish(ground=False)
    hb.finish(ground=False)

    # ================= стопы Херобрина на спине (после finish) =================
    # опора — спина дракона, не блоки: корень по высоте так, чтобы нижняя
    # стопа стояла на спине (как стоит в стойке — FOOT_Z над местом)
    FOOT_Z = 0.06
    f_seat = T_KICK - 12
    lift = {}
    for f in range(f_seat, F1 + 1):
        m = M(f, S8.BACK_FRONT)
        # в ударе опора — левая; правая в это время в воздухе
        feet = "L" if T_KICK <= f <= f_hit + 12 else "LR"
        z = min((m.inverted() @ P186.sole(hb, s_)).z for s_ in feet)
        lift[f] = m.to_3x3() @ Vector((0.0, 0.0, FOOT_Z - z))

    def seat_d(f):
        f = int(round(f))
        if f < f_seat:
            return Vector()
        return lift[min(f, F1)] * P160.smooth((f - f_seat) / 6.0)
    P160.shift_root(hb, seat_d)

    # ================= руки в точку (после finish) =================
    SPIKE = (1.0, -9.0, 6.0)        # передний край первого шипа спины, сверху, левее
    grip_fr = list(range(T_KICK - 4, F1, 2)) + [F1]
    miss = fight.reach(hb, "L", grip_fr, lambda f: M(f, SPIKE).translation, ease_in=6)
    f_low = min(range(T_KICK - 6, F1 + 1, 6), key=lambda f: (M(f, S8.BACK_FRONT).inverted()
                                                              @ P186.sole(hb, "L")).z)
    print(f"S8_100 Херобрин держится за шип: промах {miss:.3f} м, опущен до "
          f"{max(v.length for v in lift.values()):.2f} м, стопа на {f_low}: "
          f"{(M(f_low, S8.BACK_FRONT).inverted() @ P186.sole(hb, 'L')).z:.3f}")
    hang_fr = list(range(T_GRAB, T_SLIP, 2)) + [T_SLIP - 1]
    miss = fight.reach(a, "L", hang_fr, lambda f: M(f, GRIP, "tail2").translation)
    # рука не дотянулась — подвинуть самого висящего (корень) на недостачу:
    # прикидка места тела под кистью неточная; падение — с того же сдвига
    shift = Vector()
    for _ in range(4):
        if miss <= 0.01:
            break
        err = {f: M(f, GRIP, "tail2").translation - fight.hand_point(a, "L", f) for f in hang_fr}

        def d_at(f, err=err):
            if f < T_GRAB:
                return Vector()
            if f >= hang_fr[-1]:
                return err[hang_fr[-1]]
            j = max(k for k in range(len(hang_fr)) if hang_fr[k] <= f)
            f0_, f1_ = hang_fr[j], hang_fr[j + 1]
            return err[f0_].lerp(err[f1_], (f - f0_) / (f1_ - f0_))
        P160.shift_root(a, d_at)
        shift += err[hang_fr[-1]]
        miss = fight.reach(a, "L", hang_fr, lambda f: M(f, GRIP, "tail2").translation)
    for f in fall_pts:
        fall_pts[f] = fall_pts[f] + shift
    print(f"S8_100 1DEX1 висит на хвосте: промах {miss:.3f} м (тело сдвинуто на {shift.length:.2f} м)")

    # ================= звон клинков: искры =================
    for nm, f in (("ClashA", T_SLASH + 7), ("ClashB", T_CHOP + 9)):
        pa_ = S5.bone_at(a, f, "hand.R")
        ph_ = S5.bone_at(hb, f, "hand.R")
        pc = pa_.lerp(ph_, 0.5) + Vector((0.0, 0.0, 0.35))
        sfx.clash(f, pos=tuple(pc), vol=1.2)
        particles.burst(nm, tuple(pc), f, kind="spark", count=16, speed=(1.5, 5.0),
                        life=(6, 14), size=(0.05, 0.02), gravity=-6.0, camera=view,
                        seed=10010 + f)
        particles.burst(nm + "L", tuple(pc), f, kind="light", count=4, speed=(0.3, 1.0),
                        life=(3, 6), size=(0.25, 0.1), gravity=0.0, camera=view,
                        seed=10020 + f)
    sfx.at(T_THR + 4, "entity/player/attack/sweep", obj=hb.rig, vol=0.6, pitch=0.8)

    # ================= молнии =================
    pC = pos(156)
    weather.bolt("BoltC", (pC.x + 50.0, pC.y - 40.0, 20.0), 156, height=170.0, seed=10031,
                 listener=tuple(pC))
    weather.flash_sky(156, strength=1.6)
    pE = pos(262)
    weather.bolt("BoltE", (pE.x - 60.0, pE.y + 30.0, 20.0), 262, height=190.0, seed=10032,
                 listener=tuple(pE))
    weather.flash_sky(262, strength=1.4)

    # ================= камеры =================
    # A: спереди-слева, за драконом — замок
    keysA = []
    for f in list(range(F0, CUT_B, 4)) + [CUT_B - 1]:
        hv = pos(f + 1) - pos(f - 1)
        hv.z = 0.0
        hv.normalize()
        lv = Vector((-hv.y, hv.x, 0.0))
        P = pos(f)
        keysA.append((f, tuple(P + hv * (13.0 - 0.06 * f) + lv * 6.0 + Vector((0, 0, 2.6))),
                      tuple(P + Vector((0, 0, 1.0)) - hv * 0.6), 32))
    look.camera_move(cams["A"], keysA, shake=0.02, seed=10041, ease="AUTO")

    def ride_keys(f0, f1, cam_local, aim_local, lens, step=2):
        out = []
        for f in list(range(f0, f1, step)) + [f1]:
            m = M(f)
            t = (f - f0) / max(1, f1 - f0)
            cl = Vector(cam_local[0]).lerp(Vector(cam_local[1]), t)
            al = Vector(aim_local[0]).lerp(Vector(aim_local[1]), t)
            out.append((f, tuple(m @ cl), tuple(m @ al), lens))
        return out

    # B: сбоку (слева от дракона), между бойцами
    look.camera_move(cams["B"], ride_keys(CUT_B, CUT_C1 - 1,
                                          ((6.2, -0.2, 1.2), (5.4, 0.2, 1.5)),
                                          ((0.0, 0.35, 1.0), (0.0, -0.2, 1.1)), 30),
                     shake=0.025, seed=10042, ease="AUTO")
    # C1: из-за левого плеча 1DEX1 (та же сторона, что B; топор — за ним) — Херобрин крупно
    look.camera_move(cams["C1"], ride_keys(CUT_C1, CUT_C2 - 1,
                                           ((2.2, 2.0, 1.9), (2.0, 1.8, 1.85)),
                                           ((0.0, -0.85, 1.55), (0.0, -0.85, 1.55)), 50),
                     shake=0.015, seed=10043, ease="AUTO")
    # C2: над шеей, из-за спины пригнувшегося Херобрина — дракон идёт вверх,
    # удар ногой в лицо камере, 1DEX1 катится вниз по спине к хвосту (сбоку
    # взмах крыла закрывал обоих, сзади 1DEX1 закрывал Херобрина)
    look.camera_move(cams["C2"], ride_keys(CUT_C2, CUT_D - 1,
                                           ((1.5, -4.0, 2.3), (1.8, -3.4, 3.0)),
                                           ((0.0, 0.2, 0.9), (0.0, 2.6, 0.4)), 28),
                     shake=0.03, seed=10044, ease="AUTO")
    S5.jolt(cams["C2"], f_hit, amp=0.08, dur=10, seed=10045)
    # D: сбоку-снизу от хвоста: висит над пропастью
    keysD = []
    for f in list(range(CUT_D, CUT_E, 2)) + [CUT_E - 1]:
        mt = M(f, GRIP, "tail2")
        mb = M(f)
        left = (mb.to_3x3() @ Vector((1.0, 0.0, 0.0)))
        left.z = 0.0
        left.normalize()
        nose = mb.to_3x3() @ Vector((0.0, -1.0, 0.0))
        nose.z = 0.0
        nose.normalize()
        h = mt.translation
        keysD.append((f, tuple(h + left * 2.8 - nose * 2.2 + Vector((0, 0, -1.5))),
                      tuple(h + left * 0.3 + Vector((0, 0, -0.9))), 30))
    look.camera_move(cams["D"], keysD, shake=0.02, seed=10046, ease="AUTO")
    # E: падает вместе с ним: ниже и сбоку, смотрит вверх на него и на дракона
    keysE = []
    for f in list(range(CUT_E, F1, 3)) + [F1]:
        pa_ = fall_pts.get(f, Vector(a._loc))
        pd = pos(f)
        side = (pd - pa_)
        side.z = 0.0
        side = Vector((-side.y, side.x, 0.0)).normalized() if side.length > 0.1 else Vector((1, 0, 0))
        cam_p = pa_ + side * 3.4 + Vector((0, 0, -1.6))
        aim = pa_ + Vector((0, 0, 0.8)) + (pd - pa_).normalized() * 2.2
        keysE.append((f, tuple(cam_p), tuple(aim), 24))
    look.camera_move(cams["E"], keysE, shake=0.03, seed=10047, ease="AUTO")
    _ = Matrix
    return dict(frames=(F0, F1))
