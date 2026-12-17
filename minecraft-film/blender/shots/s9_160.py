"""s9_160 · Сверху (≈4,6 с = 110 кадров). Фаза 4 «Возвращение».

A (1–16): снизу, спереди-сбоку от Херобрина. Он оглядывается на воронку у
   себя за пятками — и из неё вверх вылетает 1DEX1. Время замедляется; топор,
   кувыркаясь, сам падает ему в ладонь.
B (17–58): сбоку, широко, в замедлении: сальто вперёд над Херобрином, тот
   ставит меч блоком перед лицом. Время разгоняется — удар сверху: красный
   клинок ломается, остриё, кувыркаясь, улетает в траву.
C (59–110): 1DEX1 падает в присед. Херобрин замахивается обломком — и 1DEX1
   снизу наискось отрубает ему правую руку по локоть. Рука с обломком меча,
   кувыркаясь, падает в траву; из обрубка — чёрный дым и белый свет.

Время: кадр шота g → время боя t(g) в кадрах s9_150 (полёт 1DEX1 и топора —
общие формулы s9_150: dex_com, axe_pos). В замедлении время идёт в 0,3.
Касания (топор о клинок, топор о локоть) подгоняются после поз: 1DEX1 в
воздухе сдвигается так, чтобы топор попал в середину клинка; Херобрин в
отшатывании — так, чтобы локоть оказался на пути топора.
"""

import math

from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, blood, character, fight, gore, items, look, particles, physics, sfx
from mcfilm import tex, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_150 as P
from shots import s9_common as S9

F0, F1 = 1, 110
T_START = 29.0               # время боя в первом кадре (за 2 кадра до вылета)
SLOW = 0.3                   # замедление
RAMP_IN = (4, 9)             # кадры шота: разгон → замедление
RAMP_OUT = (51, 56)          # замедление → обычное время
T_X = P.T_X                  # вылет из второй воронки (r = 0)
T_CATCH = P.T_CATCH          # топор в ладони
T_FLIP = (39.0, 48.0)        # сальто вперёд
T_WIND = 50.0                # топор над головой
T_IMP = 53.0                 # удар по клинку
T_GUARD = 47.0               # Херобрин в блоке
T_RAISE2 = 59.5              # Херобрин заносит обломок
T_SEV = 62.0                 # рука отрублена
H_COM = 0.95                 # центр масс над ступнями
BREAK_AT = 0.55              # где клинок ломается (доля от рукояти)
UP = Vector((0.0, 0.0, 1.0))
WIDE = S9.WIDE


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def speed(g):
    if g <= RAMP_IN[0]:
        return 1.0
    if g <= RAMP_IN[1]:
        return 1.0 - (1.0 - SLOW) * smooth((g - RAMP_IN[0]) / (RAMP_IN[1] - RAMP_IN[0]))
    if g <= RAMP_OUT[0]:
        return SLOW
    if g <= RAMP_OUT[1]:
        return SLOW + (1.0 - SLOW) * smooth((g - RAMP_OUT[0]) / (RAMP_OUT[1] - RAMP_OUT[0]))
    return 1.0


TT = [0.0, T_START]
for _g in range(2, F1 + 3):
    TT.append(TT[-1] + 0.5 * (speed(_g - 1) + speed(_g)))


def t_of(g):
    i = int(math.floor(g))
    return TT[i] + (TT[i + 1] - TT[i]) * (g - i)


def g_of(t):
    for i in range(1, len(TT) - 1):
        if TT[i + 1] >= t:
            return i + (t - TT[i]) / (TT[i + 1] - TT[i])
    return float(len(TT) - 2)


def gi(t):
    return int(round(g_of(t)))


G_CATCH, G_IMP, G_SEV = gi(T_CATCH), gi(T_IMP), gi(T_SEV)
CUT_B = G_CATCH + 3
CUT_C = G_IMP + 2


def flip_angle(t):
    return 360.0 * smooth((t - T_FLIP[0]) / (T_FLIP[1] - T_FLIP[0]))


def ov(base, d):
    """Поза base, где кости из d заменены (а не прибавлены, как в fight._add)."""
    out = dict(base)
    out.update(d)
    return out


def key_mw(ob, frame, mw):
    loc, rot, _sc = mw.decompose()
    ob.location = loc
    ob.rotation_quaternion = rot
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


def blade_local(weapon):
    """Клинок в осях предмета: (направление от рукояти к острию, длина)."""
    bb = [Vector(c) for c in weapon.bound_box]
    tip = max(bb, key=lambda c: c.x * c.x + c.y * c.y)
    d = Vector((tip.x, tip.y, 0.0))
    return d.normalized(), d.length


def held_matrix(ob, pref):
    """Мир предмета в руке с поворотом в кулаке pref (как его поставит grip
    при рендере: вокруг оси X предмета)."""
    import bpy
    mode = ob.rotation_mode
    keep_e = ob.rotation_euler.copy()
    keep_q = ob.rotation_quaternion.copy()
    q0 = ob.matrix_basis.to_quaternion()
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Quaternion((1.0, 0.0, 0.0), math.radians(pref)) @ q0
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.rotation_mode = mode
    ob.rotation_euler = keep_e
    ob.rotation_quaternion = keep_q
    bpy.context.view_layer.update()
    return mw


def shift_root(actor, delta_at):
    """Сдвинуть корень персонажа: ключ в кадре f += delta_at(f) (Vector)."""
    for fc in tex.fcurves(actor.rig):
        if fc.data_path != "location":
            continue
        i = fc.array_index
        for kp in fc.keyframe_points:
            d = delta_at(kp.co[0])[i]
            kp.co[1] += d
            kp.handle_left[1] += d
            kp.handle_right[1] += d
        fc.update()


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=160000, crater=True,
                               rain=0)
    # дождь: обычный — до замедления и после, медленный — в замедлении
    g_slow0, g_slow1 = (RAMP_IN[0] + RAMP_IN[1]) // 2, (RAMP_OUT[0] + RAMP_OUT[1]) // 2
    weather.rain("Rain", (F0, g_slow0 - 1), view, radius=9.0, alpha=0.6, lean=0.18, seed=160003)
    weather.rain("RainSlow", (g_slow0, g_slow1 - 1), view, radius=9.0, alpha=0.6, lean=0.18,
                 speed=2.6 * SLOW, seed=160004)
    weather.rain("Rain2", (g_slow1, F1), view, radius=9.0, alpha=0.6, lean=0.18, seed=160005)
    weather.rain_sound((F0, F1), vol=0.45, seed=160006)

    g = P.geo()
    hb0, ax, side = g["hb0"], g["ax"], g["side"]
    p2, p_stag, t_h = g["p2"], g["p_stag"], g["t_h"]
    fwd = -ax                                 # куда смотрит 1DEX1 (на Херобрина)
    t_hb = t_h - 180.0                        # Херобрин обернулся (через правое плечо)

    # ================= 1DEX1: вылет, ловит топор, сальто, удар =================
    def com_at(t):
        return P.dex_com(t - T_X, g)

    def root_at(t):
        th = math.radians(flip_angle(t))
        b = UP * math.cos(th) + fwd * math.sin(th)
        return com_at(t) - b * H_COM, flip_angle(t)

    # где ноги коснутся травы (после удара, на спуске)
    g_touch = None
    for gg in range(G_IMP + 1, F1):
        c = com_at(t_of(gg))
        if c.z - H_COM <= S9.ground(c).z:
            g_touch = gg
            break
    assert g_touch is not None
    land = S9.ground(com_at(t_of(g_touch)))

    r0, _ = root_at(t_of(F0))
    a = S7.dex(frame=F0, loc=tuple(r0), turn=t_h)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    S5.key_visible(a.axe_hand, G_CATCH, True)
    for gg in range(F0, g_touch):
        p, th = root_at(t_of(gg))
        a.place(gg, tuple(p), turn=t_h, interp="LINEAR")
        a.tilt(gg, th, 0.0, interp="LINEAR")
    a.free(F0, g_touch - 1)
    a.place(g_touch, tuple(land), turn=t_h)
    a.tilt(g_touch, 360.0, 0.0)
    a.place(g_touch + 4, tuple(land), turn=t_h)
    a.tilt(F1, 360.0, 0.0)
    # шаг левой вперёд перед вторым ударом
    p_step = S9.ground(land + fwd * 0.35)
    a.place(G_SEV - 3, tuple(p_step), turn=t_h - 6)
    a.place(F1, tuple(p_step), turn=t_h - 6)

    DIVE = fight._add(anim.POSES["stand"], {"arm_up.R": (-176, 0, 6), "arm_up.L": (-176, 0, -6),
                                            "arm_lo.R": (-4, 0, 0), "arm_lo.L": (-4, 0, 0),
                                            "head": (-24, 0, 0),
                                            "leg_up.R": (6, 0, 0), "leg_up.L": (12, 0, 0)})
    SPREAD = fight._add(anim.POSES["stand"], {"arm_up.R": (-20, 0, -70), "arm_up.L": (-20, 0, 70),
                                              "arm_lo.R": (-20, 0, 0), "arm_lo.L": (-20, 0, 0),
                                              "head": (10, 0, 0), "chest": (6, 0, 0),
                                              "leg_up.R": (-20, 0, -6), "leg_lo.R": (30, 0, 0),
                                              "leg_up.L": (10, 0, 6), "leg_lo.L": (20, 0, 0)})
    RISE = ov(SPREAD, {"head": (-36, 0, 0), "chest": (-6, 0, 0),
                               "arm_up.R": (-90, 0, -30), "arm_lo.R": (-30, 0, 0),
                               "arm_up.L": (-10, 0, 60)})
    TUCK = ov(anim.POSES["tuck"], {"arm_up.R": (-120, 0, 90), "arm_lo.R": (-10, 0, 0)})
    OPEN = fight._add(anim.POSES["stand"], {"arm_up.R": (-130, 0, 20), "arm_lo.R": (-40, 0, 0),
                                            "arm_up.L": (-40, 0, 50), "arm_lo.L": (-20, 0, 0),
                                            "chest": (10, 0, 0), "head": (6, 0, 0),
                                            "leg_up.R": (-40, 0, -4), "leg_lo.R": (60, 0, 0),
                                            "leg_up.L": (-10, 0, 4), "leg_lo.L": (40, 0, 0)})
    WIND1 = ov(OPEN, {"arm_up.R": (-165, 0, 45), "arm_lo.R": (-30, 0, 0),
                              "chest": (-12, 0, 0), "head": (2, 0, 0)})
    CHOP1 = fight._add(anim.POSES["stand"], {"arm_up.R": (-60, 0, 6), "arm_lo.R": (-8, 0, 0),
                                             "arm_up.L": (-20, 0, 50), "arm_lo.L": (-20, 0, 0),
                                             "chest": (30, 0, 0), "head": (12, 0, 0),
                                             "leg_up.R": (-30, 0, -8), "leg_lo.R": (50, 0, 0),
                                             "leg_up.L": (-14, 0, 8), "leg_lo.L": (30, 0, 0)})
    FOLLOW1 = ov(CHOP1, {"arm_up.R": (-36, 0, -16), "arm_lo.R": (-20, 0, 0),
                                 "chest": (34, -10, 0)})
    LAND = fight._add(anim.POSES["stand"], {"arm_up.R": (-26, 0, 20), "arm_lo.R": (-30, 0, 0),
                                            "arm_up.L": (-30, 0, 40), "chest": (18, 0, 0),
                                            "leg_up.R": (-24, 0, -4), "leg_lo.R": (30, 0, 0),
                                            "leg_up.L": (-14, 0, 4), "leg_lo.L": (20, 0, 0)})
    CROUCH = ov(anim.POSES["crouch"], {"arm_up.R": (10, 0, -20), "arm_lo.R": (-30, 0, 0),
                                               "arm_up.L": (-40, 0, 40), "chest": (30, 20, 0),
                                               "head": (-26, -10, 0)})
    # замах снизу справа: топор у правого бедра, правое плечо назад
    LOWR = ov(CROUCH, {"arm_up.R": (40, 0, -32), "arm_lo.R": (-16, 0, 0),
                               "chest": (16, 30, 0), "head": (-14, -26, 0), "drop": 1.2})
    # снизу наискось через себя влево-вверх (рука — в точку, см. касание 2)
    SLASH = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-80, 0, 0),
                                             "arm_lo.R": (-8, 0, 0),
                                             "arm_up.L": (16, 0, 34), "arm_lo.L": (-20, 0, 0),
                                             "chest": (6, -32, 0), "head": (-6, 18, 0),
                                             "leg_up.L": (-30, 0, 0), "leg_lo.L": (30, 0, 0),
                                             "leg_up.R": (10, 0, 0), "leg_lo.R": (20, 0, 0)})
    FOLLOW2 = ov(SLASH, {"arm_up.R": (-100, -30, 0), "arm_lo.R": (-10, 0, 0),
                                 "chest": (0, -30, 0), "head": (-8, 22, 0)})
    LOWER2 = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-60, -20, -10),
                                              "arm_lo.R": (-30, 0, 0), "chest": (4, -14, 0),
                                              "head": (-6, 10, 0)})
    STANCE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -10),
                                              "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0),
                                              "head": (-6, 0, 0),
                                              "leg_up.R": (-10, 0, 0), "leg_lo.R": (16, 0, 0)})
    a.pose(F0, DIVE)
    a.pose(gi(T_X + 1.5), SPREAD, easing="EASE_OUT")
    a.pose(gi(T_X + 4.0), RISE, easing="EASE_IN_OUT")
    a.pose(G_CATCH, RISE, easing="EASE_IN_OUT")
    a.pose(gi(T_FLIP[0] + 1.5), TUCK, easing="EASE_IN_OUT")
    a.pose(gi(T_FLIP[1] - 2.0), TUCK, easing="EASE_IN_OUT")
    a.pose(gi(T_FLIP[1]), OPEN, easing="EASE_OUT")
    a.pose(gi(T_WIND), WIND1, easing="EASE_IN_OUT")
    a.pose(G_IMP, CHOP1, easing="EASE_IN")
    a.pose(G_IMP + 2, FOLLOW1, easing="EASE_OUT")
    a.pose(g_touch, LAND, easing="EASE_IN_OUT")
    a.pose(g_touch + 3, CROUCH, easing="EASE_OUT")
    a.pose(G_SEV - 3, LOWR, easing="EASE_IN_OUT")
    a.pose(G_SEV - 1, ov(SLASH, {"arm_up.R": (-50, 0, -45), "arm_lo.R": (-10, 0, 0)}),
           easing="EASE_IN")
    a.pose(G_SEV, SLASH, easing="EASE_IN")
    a.pose(G_SEV + 3, FOLLOW2, easing="EASE_OUT")
    a.pose(G_SEV + 8, LOWER2, easing="EASE_IN_OUT")
    a.pose(G_SEV + 16, STANCE, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(STANCE, {"chest": (10, 0, 0), "head": (-2, -6, 0)}),
           easing="EASE_IN_OUT")
    sfx.mark(a.rig, g_touch, "step")
    sfx.mark(a.rig, G_SEV - 3, "step")
    a.rig["grip_pref_R"] = [float(F0 - 1), 70.0, float(F1 + 1), 70.0]
    a.face(F0, brows="angry", mouth=0.5, lids=0.0)
    a.face(G_CATCH, brows="angry", mouth=0.0, lids=0.1)
    a.face(G_IMP, brows="angry", mouth=0.8, lids=0.0)
    a.face(G_IMP + 6, brows="angry", mouth=0.2, lids=0.1)
    a.face(G_SEV, brows="angry", mouth=0.8, lids=0.0)
    a.face(G_SEV + 10, brows="angry", mouth=0.0, lids=0.2)
    a.life(F0, F1, seed=160010, amount=0.15, blinks=False, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(p_stag), turn=t_h - 30)
    hb.place(F0, tuple(p_stag), turn=t_h - 30)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-6, 0, 0)})
    LOOKB = fight._add(HB_LOW, {"head": (14, -44, 0), "chest": (6, -26, 0)})
    SEE = ov(HB_LOW, {"head": (-20, -30, 0), "chest": (0, -30, 0),
                              "arm_up.L": (-20, 0, 30)})
    TURN_A = ov(HB_LOW, {"head": (-30, -10, 0), "chest": (-4, -14, 0),
                                 "leg_up.R": (-24, 0, 0), "leg_lo.R": (30, 0, 0)})
    LOOKUP = ov(HB_LOW, {"head": (-38, 0, 0), "chest": (-10, 0, 0),
                                 "arm_up.L": (-24, 0, 26), "arm_up.R": (-40, 0, -10),
                                 "arm_lo.R": (-40, 0, 0)})
    GUARD = ov(HB_LOW, {"arm_up.R": (-110, 0, 50), "arm_lo.R": (-20, 90, 0),
                                "arm_up.L": (-30, 0, 40), "arm_lo.L": (-20, 0, 0),
                                "chest": (-4, 0, 0), "head": (-16, 0, 0),
                                "leg_up.L": (-16, 0, 12), "leg_lo.L": (20, 0, 0)})
    BLOCKED = fight._add(GUARD, {"drop": 1.2, "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0),
                                 "leg_up.L": (-30, 0, 0), "leg_lo.L": (50, 0, 0),
                                 "chest": (4, 0, 0), "head": (-12, 0, 0)})
    RECOIL = ov(HB_LOW, {"arm_up.R": (-30, 0, -40), "arm_lo.R": (-40, 0, 0),
                                 "arm_up.L": (-50, 0, 40), "chest": (-14, 10, 0),
                                 "head": (-6, 14, 0),
                                 "leg_up.L": (20, 0, 0), "leg_lo.L": (20, 0, 0)})
    RAISE2 = ov(HB_LOW, {"arm_up.R": (-160, 0, 30), "arm_lo.R": (-30, 0, 0),
                                 "arm_up.L": (-40, 0, 30), "chest": (-14, 0, 0),
                                 "head": (-4, 0, 0),
                                 "leg_up.R": (-34, 0, 0), "leg_lo.R": (40, 0, 0)})
    STRIKE = ov(HB_LOW, {"arm_up.R": (-130, 0, 16), "arm_lo.R": (-36, 0, 0),
                                 "chest": (10, 0, 0), "head": (2, 0, 0),
                                 "leg_up.R": (-30, 0, 0), "leg_lo.R": (24, 0, 0)})
    STUMP = ov(HB_LOW, {"arm_up.R": (-50, 0, 20), "arm_lo.R": (0, 0, 0),
                                "arm_up.L": (-58, 0, -40), "arm_lo.L": (-50, 0, 0),
                                "chest": (26, 0, 0), "head": (28, 10, 0), "drop": 0.6})
    GLARE = ov(STUMP, {"head": (2, 0, 0), "chest": (14, 0, 0)})
    hb.pose(F0, LOOKB)
    hb.pose(gi(T_X + 1.0), SEE, easing="EASE_OUT")
    hb.pose(gi(T_X + 4.0), TURN_A, easing="EASE_IN_OUT")
    hb.place(gi(T_X + 1.0), tuple(p_stag), turn=t_h - 36)
    hb.place(gi(T_X + 6.0), tuple(p_stag), turn=t_hb)
    hb.pose(gi(T_X + 7.0), LOOKUP, easing="EASE_IN_OUT")
    hb.pose(gi(T_GUARD - 3.0), LOOKUP, easing="EASE_IN_OUT")
    hb.pose(gi(T_GUARD), GUARD, easing="EASE_OUT")
    hb.pose(G_IMP - 1, GUARD, easing="EASE_IN_OUT")
    hb.place(G_IMP, tuple(p_stag), turn=t_hb)
    hb.pose(G_IMP + 1, BLOCKED, easing="EASE_OUT")
    hb.pose(G_IMP + 4, RECOIL, easing="EASE_OUT")
    p_rec = S9.ground(p_stag - ax * 0.22)
    hb.place(G_IMP + 5, tuple(p_rec), turn=t_hb + 8)
    hb.pose(gi(T_RAISE2), RAISE2, easing="EASE_IN_OUT")
    p_strike = S9.ground(p_rec + ax * 0.25)
    hb.place(G_SEV - 1, tuple(p_strike), turn=t_hb)
    hb.place(G_SEV, tuple(p_strike), turn=t_hb)
    hb.pose(G_SEV, STRIKE, easing="EASE_IN")
    hb.pose(G_SEV + 4, STUMP, easing="EASE_OUT")
    p_back = S9.ground(p_strike - ax * 0.7 + side * 0.1)
    hb.place(G_SEV + 6, tuple(S9.ground(p_strike - ax * 0.35)), turn=t_hb + 12)
    hb.place(G_SEV + 12, tuple(p_back), turn=t_hb + 18)
    hb.pose(G_SEV + 3, fight._add(STUMP, {"leg_up.L": (24, 0, 0), "leg_lo.L": (30, 0, 0)}),
            easing="EASE_OUT")
    hb.pose(G_SEV + 8, fight._add(STUMP, {"leg_up.R": (24, 0, 0), "leg_lo.R": (30, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(G_SEV + 12, STUMP, easing="EASE_IN_OUT")
    hb.pose(F1 - 12, GLARE, easing="EASE_IN_OUT")
    hb.pose(F1, GLARE, easing="EASE_IN_OUT")
    sfx.mark(hb.rig, gi(T_X + 3.0), "step")
    sfx.mark(hb.rig, G_IMP + 5, "step")
    sfx.mark(hb.rig, G_SEV + 6, "step")
    sfx.mark(hb.rig, G_SEV + 12, "step")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.weapon["grip_free"] = 0          # клинок ставим сами (по нему бьёт топор)
    hb.face(F0, brows="angry", lids=0.4, mouth=0.1)
    hb.face(gi(T_X + 1.0), brows="up", lids=0.0, mouth=0.4)
    hb.face(gi(T_GUARD), brows="angry", lids=0.2, mouth=0.2)
    hb.face(G_IMP + 1, brows="up", lids=0.0, mouth=0.7)
    hb.face(gi(T_RAISE2), brows="angry", lids=0.3, mouth=0.6)
    hb.face(G_SEV + 1, brows="up", lids=0.0, mouth=1.0)
    hb.face(G_SEV + 14, brows="angry", lids=0.5, mouth=0.3)
    hb.face(F1 - 10, brows="angry", lids=0.3, mouth=0.0)
    for f, s_ in ((F0, 80.0), (G_IMP, 80.0), (G_IMP + 1, 0.0), (G_IMP + 3, 90.0),
                  (G_SEV, 80.0), (G_SEV + 1, 0.0), (G_SEV + 3, 100.0), (G_SEV + 6, 0.0),
                  (G_SEV + 9, 90.0), (F1 - 10, 120.0)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s_, dur=1)
    hb.life(F0, F1, seed=160012, amount=0.05, blinks=False, gaze=False)

    hb.finish()
    a.finish()

    # ---- вылет из воронки: пока тело ниже раструба, оно растёт из его
    # центра (низ тела — не глубже 0,21 м под диском: там дно воронки,
    # а под ним трава) ----
    import numpy as np
    from mcfilm import hitbox
    lead = 0.21
    dex_boxes = [b for b in hitbox.boxes(hitbox.bodies()) if b[0] is a.rig]
    grow = {}
    for gg in range(F0, G_CATCH):
        sc.frame_set(gg)
        z_low = 1e9
        for _rn, _part, inv, lo, hi in hitbox.frame_parts(dex_boxes):
            m = np.linalg.inv(inv)
            for cx in (lo[0], hi[0]):
                for cy in (lo[1], hi[1]):
                    for cz in (lo[2], hi[2]):
                        z_low = min(z_low, float((m @ np.array((cx, cy, cz, 1.0)))[2]))
        dz = p2.z - z_low
        if dz <= lead:
            break
        grow[gg] = max(0.03, lead / dz)
    for gg, s_ in sorted(grow.items()):
        sc.frame_set(gg)
        loc = Vector(a.rig.location)
        a.rig.location = p2 + (loc - p2) * s_
        a.rig.keyframe_insert("location", frame=gg)
        a.rig.scale = (s_, s_, s_)
        a.rig.keyframe_insert("scale", frame=gg)
    if grow:
        a.rig.scale = (1.0, 1.0, 1.0)
        a.rig.keyframe_insert("scale", frame=max(grow) + 1)
    print("S9_160 из воронки: масштаб " + " ".join(f"{k}:{v:.2f}" for k, v in sorted(grow.items())))

    # ---- меч Херобрина: блок поперёк перед лицом (кулак справа впереди лба,
    # клинок — влево), до и после — поворот в кулаке, где клинок ни в руке,
    # ни в теле, ни в траве (меч ставим сами: grip_free = 0) ----
    hb_boxes = [b for b in hitbox.boxes(hitbox.bodies()) if b[0] in (hb.rig, a.rig)]
    g_g0, g_g1 = gi(T_GUARD), G_IMP + 1
    H_LOC = Vector((-0.28, -0.42, 1.70))        # (−вправо, −вперёд, вверх) в осях рига
    # подъём в блок — через руку вперёд (там клинок поворачивается, не задев
    # голову): дуга от кулака в LOOKUP к точке перед грудью и к блоку
    g_l0 = gi(T_GUARD - 3.0)
    p_l0 = fight.hand_point(hb, "R", g_l0)
    F_LOC = Vector((-0.30, -0.62, 1.25))

    def guard_t(f):
        sc.frame_set(f)
        M = hb.rig.matrix_world
        if f >= g_g0:
            return M @ H_LOC
        u = smooth((f - g_l0) / float(g_g0 - g_l0))
        q0 = p_l0.lerp(M @ F_LOC, u)
        q1 = (M @ F_LOC).lerp(M @ H_LOC, u)
        return q0.lerp(q1, u)
    fight.reach(hb, "R", list(range(g_l0 + 1, g_g1 + 1)), guard_t)
    wpn = hb.weapon
    w_pts = np.hstack([hitbox.item_points(wpn), np.ones((len(hitbox.item_points(wpn)), 1))])
    sc.frame_set(F0)
    w_loc, w_q0, w_sc = wpn.matrix_basis.decompose()

    def w_basis(ang):
        return (Matrix.Translation(w_loc) @ Quaternion((1.0, 0.0, 0.0), math.radians(ang)).to_matrix().to_4x4()
                @ w_q0.to_matrix().to_4x4() @ Matrix.Diagonal((*w_sc, 1.0)))

    # предплечье — повернуть вокруг своей оси (кулак на месте): клинок в
    # кулаке ходит в плоскости кисти, и только так он ляжет поперёк влево
    _dl0, _Ll0 = blade_local(wpn)
    _tip_l = np.array(list(_dl0 * _Ll0) + [1.0])
    fg = g_g0 + 3
    want_g = (Vector((1.0, -0.25, 0.1))).normalized()
    path_lo = 'pose.bones["arm_lo.R"].rotation_euler'
    fc_tw = hb.fcurve(path_lo, 1, "arm_lo.R")

    def guard_score(f):
        par = np.array(wpn.matrix_world @ wpn.matrix_basis.inverted())
        fp = hitbox.frame_parts(hb_boxes)
        D = np.array(hb.rig.matrix_world.to_3x3() @ want_g)
        best = 1e9
        for A in range(-180, 180, 10):
            M = par @ np.array(w_basis(float(A)))
            pw = (w_pts @ M.T)[:, :3]
            dep, _w = hitbox.depth(pw[None], fp, skip={(hb.rig.name, "arm_lo.R")})
            d = (M @ _tip_l)[:3] - M[:3, 3]
            best = min(best, 5.0 * (1.0 - float(d @ D) / float(np.linalg.norm(d))) + 20.0 * float(dep[0]))
        return best
    sc.frame_set(fg)
    PB_h = hb.rig.pose.bones
    y0 = PB_h["arm_lo.R"].rotation_euler[1]
    tw_best = None
    for tau in range(-180, 180, 10):
        PB_h["arm_lo.R"].rotation_euler[1] = y0 + math.radians(tau)
        bpy.context.view_layer.update()
        sc_ = guard_score(fg) + 0.002 * abs(tau)
        if tw_best is None or sc_ < tw_best[0]:
            tw_best = (sc_, tau)
    tau = tw_best[1]
    for kp in fc_tw.keyframe_points:
        f = kp.co[0]
        if g_l0 < f <= g_g1:
            w = 1.0 if f >= g_g0 else smooth((f - g_l0) / float(g_g0 - g_l0))
            d = math.radians(tau) * w
            kp.co[1] += d
            kp.handle_left[1] += d
            kp.handle_right[1] += d
    fc_tw.update()
    print(f"S9_160 блок: предплечье повёрнуто на {tau}° (цена {tw_best[0]:.2f})")

    # поворот в кулаке по кадрам: Витерби по углу (шаг 5°, не быстрее 30° за
    # кадр): клинок ни в теле, ни в траве; в блоке — поперёк, влево
    angs = np.arange(-180, 180, 5)
    rots = [np.array(w_basis(float(A))) for A in angs]
    _dl, _Ll = blade_local(wpn)
    _keep = (w_pts[:, :3] - np.array(_dl * (_Ll * BREAK_AT))) @ np.array(_dl) <= 0.0
    w_pts_h = w_pts[_keep]                     # после слома — только обломок с рукоятью
    def w_viterbi(frames_w, j_start=None):
        cost = np.zeros((len(frames_w), len(angs)))
        for i, f in enumerate(frames_w):
            sc.frame_set(f)
            par = np.array(wpn.matrix_world @ wpn.matrix_basis.inverted())
            fp = hitbox.frame_parts(hb_boxes)
            want = None
            if g_g0 <= f <= g_g1:
                want = np.array((hb.rig.matrix_world.to_3x3() @ Vector((1.0, -0.25, 0.1))).normalized())
            for j, R in enumerate(rots):
                M = par @ R
                pw = ((w_pts if f <= G_IMP else w_pts_h) @ M.T)[:, :3]
                dep, _w = hitbox.depth(pw[None], fp, skip={(hb.rig.name, "arm_lo.R")})
                gz = S9.ground(Vector(pw.mean(axis=0))).z
                c = 20.0 * float(dep[0]) + 20.0 * max(0.0, gz + 0.03 - float(pw[:, 2].min()))
                if want is not None:
                    k = np.argmax(np.linalg.norm(pw - M[:3, 3], axis=1))
                    d = pw[k] - M[:3, 3]
                    c += 5.0 * (1.0 - float(d @ want) / float(np.linalg.norm(d)))
                cost[i, j] = c
        dA = np.abs(((angs[:, None] - angs[None, :]) + 180) % 360 - 180)
        trans = np.where(dA <= 30, 0.002 * dA, 1e5)
        acc = cost[0] + 0.0005 * np.abs(angs)
        if j_start is not None:
            acc = np.where(np.arange(len(angs)) == j_start, acc, 1e9)
        back = []
        for i in range(1, len(frames_w)):
            tot = acc[:, None] + trans
            bi = np.argmin(tot, axis=0)
            back.append(bi)
            acc = tot[bi, np.arange(len(angs))] + cost[i]
        j = int(np.argmin(acc))
        path = [j]
        for bi in reversed(back):
            j = int(bi[j])
            path.append(j)
        path.reverse()
        wpn.rotation_mode = "QUATERNION"
        q_prev = None
        if j_start is not None:
            sc.frame_set(frames_w[0])
            q_prev = wpn.rotation_quaternion.copy()
        for f, j in zip(frames_w, path):
            q = w_basis(float(angs[j])).to_quaternion()
            if q_prev is not None and q.dot(q_prev) < 0:
                q.negate()
            q_prev = q
            wpn.rotation_quaternion = q
            wpn.keyframe_insert("rotation_quaternion", frame=f)
        worst_w = max(cost[i, j] for i, (f, j) in enumerate(zip(frames_w, path)))
        print("S9_160 меч Херобрина в кулаке (кадр:угол): "
              + " ".join(f"{f}:{int(angs[j])}({cost[i, j]:.2f})"
                         for i, (f, j) in enumerate(zip(frames_w, path)) if i % 3 == 0)
              + f"; худшая цена {worst_w:.3f}")
        return dict(zip(frames_w, path))
    w_path = w_viterbi(list(range(F0, F1 + 1)))

    # ---- ловля топора: правая рука тянется к нему и ждёт ----
    catch = P.catch_point(g) + side * 0.35 + UP * 0.12      # справа над головой, не над ней
    fight.reach(a, "R", list(range(gi(T_X + 4.5), G_CATCH + 1)), lambda f: catch, ease_in=4)

    # ---- касание 1: топор — в клинок (сдвиг 1DEX1 в воздухе) ----
    d_l, L_l = blade_local(hb.weapon)
    p_break_l = d_l * (L_l * BREAK_AT)
    ad, aL = blade_local(a.axe_hand)
    head_l = ad * (aL * 0.88)
    sc.frame_set(G_IMP)
    B = hb.weapon.matrix_world @ p_break_l
    H = held_matrix(a.axe_hand, 70.0) @ head_l
    delta = B - H
    t_imp_w = (G_CATCH, G_IMP)

    def d1(f):
        if f <= t_imp_w[0]:
            return Vector()
        if f <= t_imp_w[1]:
            return delta * smooth((f - t_imp_w[0]) / (t_imp_w[1] - t_imp_w[0]))
        dz = delta.z * (1.0 - smooth((f - G_IMP) / max(1, g_touch - 1 - G_IMP)))
        return Vector((delta.x, delta.y, dz))
    shift_root(a, d1)
    sc.frame_set(G_IMP)
    H1 = held_matrix(a.axe_hand, 70.0) @ head_l
    print(f"S9_160 касание 1: сдвиг 1DEX1 {tuple(round(c, 2) for c in delta)} "
          f"({delta.length:.2f} м), промах {(H1 - B).length:.3f} м")

    # ---- касание 2: топор — в локоть (высота — наклоном руки 1DEX1, дальше —
    # сдвиг Херобрина при отшатывании) ----
    sc.frame_set(G_SEV)
    E = hb.rig.matrix_world @ hb.rig.pose.bones["arm_lo.R"].head

    S1 = a.rig.matrix_world @ a.rig.pose.bones["arm_up.R"].head
    T = E - (E - S1).normalized() * 0.5
    for _it in range(6):
        fight.reach(a, "R", [G_SEV], lambda f: T, ease_in=2)
        sc.frame_set(G_SEV)
        err = E - held_matrix(a.axe_hand, 70.0) @ head_l
        if err.length < 0.01:
            break
        T = T + err * 0.9
    # проводка: кисть дальше вверх-влево по ходу удара
    swing = (UP * 0.6 + fwd * 0.35 - side * 0.5).normalized()   # мимо себя, вперёд-вверх
    for k in (1, 2, 3):
        fight.reach(a, "R", [G_SEV + k], lambda f, k=k: T + swing * (0.16 * k), ease_in=1)
    print(f"S9_160 удар 2: рука 1DEX1 в точку, промах {err.length:.3f} м "
          f"(по высоте {err.z:+.3f})")
    sc.frame_set(G_SEV)
    H2 = held_matrix(a.axe_hand, 70.0) @ head_l
    d2v = Vector(((H2 - E).x, (H2 - E).y, 0.0))

    def d2(f):
        if f <= G_IMP + 1:
            return Vector()
        return d2v * smooth((f - G_IMP - 1) / max(1, G_SEV - 2 - G_IMP))
    shift_root(hb, d2)
    sc.frame_set(G_SEV)
    E2 = hb.rig.matrix_world @ hb.rig.pose.bones["arm_lo.R"].head
    print(f"S9_160 касание 2: сдвиг Херобрина {tuple(round(c, 2) for c in d2v)} "
          f"({d2v.length:.2f} м), промах {(H2 - E2).length:.3f} м (по высоте "
          f"{H2.z - E2.z:+.3f})")

    # ---- отступает на ровное: не на край кратера (обе ступни на одной высоте;
    # отсюда начинается s9_170) ----
    lvl = S9.ground(S9.root(hb, G_SEV)).z

    def flat(q):
        return all(abs(S9.gz(q.x + dx, q.y + dy) - lvl) < 0.01
                   for dx in (-0.35, 0.0, 0.35) for dy in (-0.35, 0.0, 0.35))
    for f_b, tb in ((G_SEV + 12, t_hb + 18),):
        r_b = S9.root(hb, f_b)
        if flat(r_b):
            continue
        cands = [r_b + Vector((0.1 * i, 0.1 * j, 0.0)) for i in range(-8, 9) for j in range(-8, 9)]
        q = min((c for c in cands if flat(c)), key=lambda c: (c - r_b).length)
        hb.place(f_b, (q.x, q.y, lvl), turn=tb)
        print(f"S9_160 отступ (кадр {f_b}): с края кратера на ровное, сдвиг {(q - r_b).xy.length:.2f} м")

    # после удара по локтю — ступни на траве (шаг вперёд на склоне)
    up2 = a.lift_contact(G_SEV + 4, F1, smooth=2)
    print(f"S9_160 ступни после удара: подъём до {up2 * 100:.1f} см")

    # после слома 1DEX1 и Херобрин сдвинуты (касания) — обломок в кулаке
    # ставим заново (с того же угла в кадре удара)
    w_viterbi(list(range(G_IMP, F1 + 1)), j_start=w_path[G_IMP])

    # ================= топор в полёте: в ладонь =================
    sc.frame_set(G_CATCH)
    mh = held_matrix(a.axe_hand, 70.0)
    q_h = mh.to_quaternion()
    p_h = mh.translation.copy()
    fly = items.build("diamond_axe", obj_name="AxeFly")
    fly.rotation_mode = "QUATERNION"
    S5.key_visible(fly, F0, True)
    S5.key_visible(fly, G_CATCH, False)
    spin_ax = ax.cross(UP).normalized()
    w_spin = 2 * math.pi * 0.09
    corr = p_h - P.axe_pos(T_CATCH, g)
    for gg in range(F0, G_CATCH + 1):
        t = t_of(gg)
        p = P.axe_pos(t, g) + corr * smooth((t - (T_CATCH - 5.0)) / 5.0)
        rot = Quaternion(spin_ax, -w_spin * (T_CATCH - t)) @ q_h
        key_mw(fly, gg, Matrix.Translation(p) @ rot.to_matrix().to_4x4())
    fly["grip_free"] = 0
    fly["grip_skip"] = [f"{a.rig.name}:arm_lo.R"]      # ловит этой рукой

    # ================= клинок ломается =================
    tip = S5.break_item(hb.weapon, p_break_l, d_l, name="Herobrine_w_tip")
    v_tip = side * 1.6 + ax * 0.2 + UP * 1.3      # влево-вверх от его лица
    tip_free, tip_rest = physics.release(tip, G_IMP, vel=tuple(v_tip),
                                         spin=tuple((ax + UP).normalized() * 15.0), seed=160020)
    tip_free["grip_free"] = 0
    S9.clash("Break", B, G_IMP, seed=160021, view=view, flash=1.4)
    particles.burst("BreakRed", tuple(B), G_IMP, kind="chip", count=12, speed=(1.5, 4.0),
                    life=(10, 22), size=(0.05, 0.02), gravity=-9.0, camera=view, seed=160022,
                    radius=0.05)
    sfx.at(G_IMP, "random/break", pos=tuple(B), vol=1.0, pitch=0.7)
    sfx.at(G_IMP, "entity/player/attack/crit", pos=tuple(B), vol=0.9)
    sfx.at(G_IMP, "entity/player/attack/strong", obj=a.rig, vol=0.9)
    S5.jolt(cams["B"], G_IMP, amp=0.08, dur=10, seed=160023)
    blood.hurt(hb, G_IMP + 1, dur=8, strength=0.3)

    # ================= рука отрублена =================
    v_arm = UP * 3.4 - side * 1.3 - ax * 0.9
    res = gore.sever(hb.ch, "arm_lo.R", G_SEV, push=tuple(v_arm), spin=10.0, seed=160030,
                     life=4.0, twitch=0, spray=False)
    arm, stump = res["piece"], res["stump"]
    hilt, _mw = physics._free_copy(hb.weapon, G_SEV)
    sc.frame_set(G_SEV)
    pm = arm.matrix_world.copy()
    hilt.parent = arm
    hilt.matrix_parent_inverse = pm.inverted()
    hilt["grip_free"] = 0
    hilt["grip_skip"] = [f"{hb.rig.name}:arm_lo.R"]    # выпал из этого кулака
    # рука с обломком — одно тело: форма из обеих сеток, полёт заново
    to_arm = pm.inverted() @ hilt.matrix_world
    pts = [v.co.copy() for v in arm.data.vertices] + \
          [to_arm @ v.co for v in hilt.data.vertices]
    me = bpy.data.meshes.new("ArmHilt_shape")
    me.from_pydata([tuple(p) for p in pts], [], [])
    tmp = bpy.data.objects.new("ArmHilt_shape", me)
    shape = physics._shape(tmp)
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(me)
    for fc in tex.fcurves(arm):
        if fc.data_path in ("location", "rotation_quaternion"):
            fc.keyframe_points.clear()
    arm.rotation_mode = "QUATERNION"
    p0 = pm @ shape[0]
    q0 = pm.to_quaternion()
    spin_arm = (side * 0.6 + ax * 0.8).normalized() * 11.0
    arm_rest = physics.simulate(arm, G_SEV, p0, q0, v_arm, spin_arm, shape=shape,
                                sound=physics.metal_sound(hb.weapon), vol=0.6, seed=160031)
    sc.frame_set(G_SEV)
    m_bone = hb.rig.matrix_world @ hb.rig.pose.bones["arm_lo.R"].matrix
    sc.frame_set(F1)
    fa = arm.matrix_world @ pm.inverted() @ m_bone
    print("S9_160 FOREARM_REST", [[round(v, 4) for v in row] for row in fa])
    print("S9_160 HILT_REST", [[round(v, 4) for v in row] for row in hilt.matrix_world])
    print(f"S9_160 рука с обломком легла к кадру {arm_rest} в "
          f"{tuple(round(c, 2) for c in arm.matrix_world.translation)}; остриё — к "
          f"{tip_rest} в {tuple(round(c, 2) for c in tip_free.matrix_world.translation)}")
    sfx.at(G_SEV, "entity/player/attack/crit", obj=hb.rig, vol=1.0)
    sfx.at(G_SEV, "entity/player/attack/sweep", obj=a.rig, vol=0.8, pitch=0.9)
    sfx.at(G_SEV + 1, "damage/hit3", obj=hb.rig, vol=1.0, pitch=0.5)
    blood.hurt(hb, G_SEV, dur=12, strength=0.6)
    # из обрубка: чёрный дым и белый свет (вместо крови)
    for k, gg in enumerate(range(G_SEV, F1 + 1, 3)):
        sc.frame_set(gg)
        sp = stump.matrix_world.translation.copy() if stump else E2
        particles.burst(f"StumpSm{k}", tuple(sp), gg, kind="dark_smoke", count=2,
                        speed=(0.2, 0.6), life=(18, 30), size=(0.12, 0.32), gravity=-0.8,
                        camera=view, seed=160040 + k, radius=0.04)
        if k % 2 == 0:
            particles.burst(f"StumpLt{k}", tuple(sp), gg, kind="light", count=3,
                            speed=(0.3, 1.0), life=(6, 12), size=(0.06, 0.02), gravity=0.0,
                            camera=view, seed=160080 + k, radius=0.03)
    sc.frame_set(G_SEV)
    particles.burst("SevLight", tuple(E2), G_SEV, kind="light", count=16, speed=(1.0, 3.0),
                    life=(8, 16), size=(0.08, 0.03), gravity=0.0, camera=view, seed=160120,
                    radius=0.06)
    particles.burst("SevSmoke", tuple(E2), G_SEV, kind="dark_smoke", count=8,
                    speed=(0.5, 1.4), life=(20, 34), size=(0.2, 0.45), gravity=-0.3,
                    camera=view, seed=160121, radius=0.08)

    # ================= воронки, вылет =================
    S5.portal("SwallowP", tuple(g["p1"]), S9.heading(g["p1"], g["dex0"]), F0 - 30,
              f_close=gi(T_X + 4.0), radius=0.75, depth=0.6, spin=0.6, seed=160013,
              light=700.0, sound=False)
    S5.portal("PairP", tuple(p2), S9.heading(p2, p2 - ax), F0 - 30, f_close=gi(T_X + 3.0),
              radius=0.8, depth=0.22, spin=0.6, seed=160014, light=900.0, pitch=-P.P2_TILT,
              sound=False)
    g_out = gi(T_X)
    particles.burst("DexOut", tuple(p2 + UP * 0.2), g_out, kind="portal", count=26,
                    speed=(1.0, 3.0), life=(12, 26), size=(0.12, 0.05), gravity=0.0,
                    camera=view, seed=160015, radius=0.4)
    S9.splash("DexOutSplash", p2, g_out, count=18, seed=160016, view=view)
    sfx.at(g_out, "portal/trigger", pos=tuple(p2), vol=0.6, pitch=1.4)
    sfx.at(G_CATCH, "item/armor/equip_diamond1", obj=a.rig, vol=0.7, pitch=0.8)
    sfx.at(gi(T_FLIP[0]), "entity/player/attack/sweep", obj=a.rig, vol=0.5, pitch=0.5)
    sfx.at(gi(T_WIND), "entity/player/attack/sweep", obj=a.rig, vol=0.7, pitch=0.8)
    S9.splash("Land", land, g_touch, count=20, seed=160017, view=view)
    sfx.at(g_touch, "step/wet_grass1", obj=a.rig, vol=0.9, pitch=0.8)

    # ================= камеры =================
    sB = side if (S9.ground(hb0 + side * 4) - Vector(S9.CRATER)).xy.length > \
        (S9.ground(hb0 - side * 4) - Vector(S9.CRATER)).xy.length else -side
    mid = hb0 + ax * 0.3
    # A: снизу, из-за второй воронки: 1DEX1 вылетает прямо перед камерой,
    # за ним — оглянувшийся Херобрин (первая воронка — у него за спиной)
    cA = S9.ground(p2 + ax * 2.4 + sB * 1.4) + UP * 0.35
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(hb0 + ax * 0.4 + UP * 1.3), 20),
        (CUT_B - 1, tuple(cA + UP * 0.05), tuple(hb0 + ax * 0.8 + UP * 2.0), 20),
    ], shake=0.01, seed=160050, ease="AUTO")
    # B: сбоку, широко — сальто и удар
    cB = S9.ground(mid + sB * 5.6) + UP * 1.4
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(mid + UP * 2.3), 24),
        (CUT_C - 1, tuple(cB - sB * 0.5 + UP * 0.1), tuple(mid + UP * 1.8 - ax * 0.2), 26),
    ], shake=0.008, seed=160051, ease="AUTO")
    # C: 3/4 сбоку — приземление, вторая рука, обрубок
    sc.frame_set(G_SEV)
    m2 = S9.root(a, G_SEV).lerp(S9.root(hb, G_SEV), 0.5)
    cC = S9.ground(m2 + sB * 3.4 + ax * 1.2) + UP * 1.0
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC + ax * 0.2), tuple(m2 + UP * 1.2), 26),
        (G_SEV + 10, tuple(cC), tuple(m2 + UP * 1.1 - ax * 0.15), 26),
        (F1, tuple(cC - ax * 0.15 + sB * 0.1), tuple(m2 + UP * 1.0 - ax * 0.3), 28),
    ], shake=0.01, seed=160052, ease="AUTO")
    S5.jolt(cams["C"], G_SEV, amp=0.06, dur=10, seed=160053)
    sc.frame_set(F1)
    print(f"S9_160 конец: 1DEX1 {tuple(round(c, 3) for c in S9.root(a, F1))}, "
          f"Херобрин {tuple(round(c, 3) for c in S9.root(hb, F1))}, поворот Херобрина "
          f"{math.degrees(hb.rig.rotation_euler[2]):.1f}, 1DEX1 "
          f"{math.degrees(a.rig.rotation_euler[2]):.1f}")
    print(f"S9_160 кадры: ловит {G_CATCH}, удар {G_IMP}, рука {G_SEV}, касание травы "
          f"{g_touch}; склейки B {CUT_B}, C {CUT_C}; t(F1) = {t_of(F1):.1f}")
    _ = env
    return dict(frames=(F0, F1))
