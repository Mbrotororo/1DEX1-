"""s10_050 · Посвящение (14 с). «Mighty and Meek».

Двор замка, утро. Рыцари стоят двумя шеренгами лицом друг к другу: коридор
от середины двора к стойке с мечами. По нему идёт 1DEX1 — в ранах, топор за
спиной. В конце ждёт Командор: левая рука перевязана, в правой — обломок
ледяного трезубца. Рядом Хранительница держит новое яйцо, у восточного края
двора стоят Шеф и Белый.

1DEX1 встаёт на одно колено, опускает голову и закрывает глаза. Так же он
«посвящал» сам себя деревянным мечом на стене (s4_030), только теперь всё
всерьёз. Командор поднимает трезубец над головой и касается им правого
плеча 1DEX1, потом левого.

A (1–110): сзади-сверху, над коридором: он идёт между рыцарями, Командор в конце.
B (111–200): из-за плеча Командора, низко: 1DEX1 идёт на камеру.
C (201–конец): сбоку, с запада (солнце за камерой): оба в профиль — колено,
   касания трезубцем.
"""

import math

from mathutils import Vector

from mcfilm import grip, items, look, sfx

from shots import s10_common as S10

F0, F1 = 1, 348
CUT_B, CUT_C = 111, 201
T_WALK = 8
SPEED = 1.0
START_Y = -14.9                   # между второй и третьей парой рыцарей
BOWED = {"chest": (22, 0, 0), "head": (30, 0, 0)}
# корпус чуть назад (−9°), голова наклонена влево — прочь от поднятой руки:
# обломок древка торчит из кулака назад ~19 см и шёл ему в висок. В начале
# замаха корпус ещё и влево (RAISE_IN), к концу — прямо: с наклоном на обратном
# пути древко задевало его же плечо
RAISE = {"arm_up.R": (-166, 0, 6), "arm_lo.R": (-8, 0, 0), "chest": (-9, 0, 0),
         "head": (0, 0, -16)}
RAISE_IN = dict(RAISE, chest=(-9, 0, -5))
# подъём и опускание трезубца — дугой снаружи: склонённая голова 1DEX1 прямо
# перед его правым плечом на высоте плеча, и прямая дуга вперёд проводила кулак
# через неё. Ключи проверены по ригу: кисть всё время на 11–35 см снаружи от
# плеча (Y < 0 у руки вперёд и Z > 0 у поднятой — наружу, у опущенной — Z < 0)
ARC = [{"arm_up.R": (-130, -30, 20), "arm_lo.R": (-10, 0, 0), "chest": (-7, 0, 0)},   # вверх-наружу
       {"arm_up.R": (-82, -35, -8), "arm_lo.R": (-12, 0, 0), "chest": (-6, 0, 0)},    # вбок-вперёд
       {"arm_up.R": (-38, -10, -25), "arm_lo.R": (-14, 0, 0), "chest": (-4, 0, 0)}]   # вниз сбоку
UP = Vector((0.0, 0.0, 0.125))    # острие — над верхом плеча (2 px над осью плеча + зазор)
OUT = 0.06                        # и чуть снаружи от шеи
HIGH = 0.55                       # над плечом перед касанием
BEATS = [40, 100, 160, 220, 280, 330]


def _ss(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def build():
    env = S10.yard(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10050)
    Z, sc, cams, view = env["Z"], env["scene"], env["cams"], env["view"]
    ax = S10.AXIS_X
    south = S10.heading((ax, 0.0), (ax, -10.0))
    north = S10.heading((ax, -10.0), (ax, 0.0))
    kneel_pt = (ax, S10.DEX_KNEEL_Y)
    p0 = (ax, START_Y, Z)
    p1 = (ax, S10.DEX_KNEEL_Y, Z)

    # ------------------------------------------------ рыцари, Шеф, Белый
    knights = S10.knights_corridor(Z, F0, F1, seed=10050)
    for i, k in enumerate(knights):
        k.life(F0, F1, seed=10060 + i, amount=0.4, blinks=True)
        k.finish()
    chef = S10.chef(frame=F0, loc=(*S10.CHEF_AT, Z), turn=S10.heading(S10.CHEF_AT, kneel_pt))
    chef.pose(F0, "idle")
    chef.life(F0, F1, seed=10071, amount=0.45, blinks=True)
    chef.finish()
    white = S10.white(frame=F0, loc=(*S10.WHITE_AT, Z), turn=S10.heading(S10.WHITE_AT, kneel_pt))
    white.pose(F0, "idle")
    white.life(F0, F1, seed=10072, amount=0.3, blinks=True)
    white.finish()

    # ------------------------------------------------ Хранительница с яйцом
    kp_turn = S10.heading(S10.KEEPER_AT, kneel_pt)
    keeper, egg, glow = S10.keeper_with_egg(F0, (*S10.KEEPER_AT, Z), kp_turn, F1=F1, view=view,
                                            beats=BEATS, seed=10050)
    keeper.pose(F1, "idle", extra=S10.EGG_HUG)
    keeper.life(F0, F1, seed=10073, amount=0.25, blinks=True, gaze=False)
    keeper.finish()

    # ------------------------------------------------ 1DEX1
    d = S10.dex(frame=F0, loc=p0, turn=south)
    d.pose(F0, "idle", extra=S10.TIRED)
    d.face(F0, brows="sad", mouth=0.0, lids=0.2)
    f_arr = d.walk(T_WALK, [p0, p1], speed=SPEED, ease=0.6, extra=S10.TIRED)
    t_kn = f_arr + 4
    d.pose(t_kn, "idle", extra={"chest": (6, 0, 0), "head": (8, 0, 0)}, easing="EASE_OUT")
    d.pose(t_kn + 18, S10.KNEEL1, extra={"chest": (8, 0, 0), "head": (10, 0, 0)},
           easing="EASE_IN_OUT")
    sfx.at(t_kn + 16, "step/gravel2", obj=d.rig, vol=0.55, pitch=0.85)
    d.pose(t_kn + 30, S10.KNEEL1, extra=BOWED, easing="EASE_IN_OUT")
    d.pose(F1, S10.KNEEL1, extra=dict(BOWED, head=(28, 0, 0)))
    d.face(t_kn + 22, brows="sad", mouth=0.0, lids=0.4)
    d.face(t_kn + 32, brows=0, mouth=0.0, lids=1.0)        # закрыл глаза
    d.life(F0, F1, seed=10051, amount=0.25, blinks=False, gaze=False)
    d.finish()

    # ------------------------------------------------ Командор
    c = S10.commander(frame=F0, loc=(ax, S10.CMD_Y, Z), turn=north)
    c.pose(F0, "hold")
    c.face(F0, brows=0, mouth=0.0)
    t_raise = t_kn + 14
    w0 = t_kn + 34                                          # трезубец поднят
    t_tap1 = w0 + 26
    t_tap2 = w0 + 58
    w1 = w0 + 82                                            # снова поднят
    c.pose(t_raise, "hold")
    for i, key in enumerate(reversed(ARC)):                 # подъём: вниз сбоку → вверх
        c.pose(t_raise + 5 * (i + 1), "idle", extra=key)
    c.pose(w0, "idle", extra=RAISE_IN, easing="EASE_OUT")
    c.pose(w1, "idle", extra=RAISE)
    for i, key in enumerate(ARC):                           # опускание: вверх → вниз сбоку
        c.pose(w1 + 6 + 5 * i, "idle", extra=key)
    c.pose(w1 + 22, "hold", easing="EASE_OUT")
    c.pose(F1, "hold")
    c.face(t_raise, brows="down", mouth=0.0)
    c.life(F0, F1, seed=10052, amount=0.25, blinks=True, gaze=False)
    c.finish()
    # трезубец «посохом» (наклон 48°) → остриём вдоль поднятой руки, и обратно
    items.regrip(c.weapon, t_raise, 0)
    items.regrip(c.weapon, w0 - 2, 134)
    items.regrip(c.weapon, w1 + 2, 134)
    items.regrip(c.weapon, w1 + 22, 0)
    sfx.at(t_raise + 6, "item/armor/equip_chain3", obj=c.rig, vol=0.4, pitch=0.9)

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    # касания: острие — над правым плечом, вниз, вверх и дугой над головой —
    # к левому, вверх, обратно над Командором
    sc.frame_set(t_tap1)
    P = d.rig.pose.bones
    sh_r = d.rig.matrix_world @ P["arm_up.R"].head
    sh_l = d.rig.matrix_world @ P["arm_up.L"].head
    side = (sh_l - sh_r).normalized()                      # от правого плеча к левому
    t_r = sh_r + UP - side * OUT
    t_l = sh_l + UP + side * OUT
    hi = Vector((0.0, 0.0, HIGH))
    tip0 = S10.pose_tip(c, c.weapon, w0)
    tip1 = S10.pose_tip(c, c.weapon, w1)
    # сначала острие уходит вверх-вперёд, от его же головы, потом — на плечо
    lift = tip0.lerp(t_r + hi, 0.45) + Vector((0.0, 0.0, 0.45))
    keys = [(w0, tip0), (w0 + 8, lift), (w0 + 16, t_r + hi), (t_tap1, t_r), (t_tap1 + 5, t_r),
            (t_tap1 + 13, t_r + hi * 0.7), (t_tap2 - 13, t_l + hi * 0.7), (t_tap2, t_l),
            (t_tap2 + 5, t_l), (t_tap2 + 14, t_l + hi), (w1, tip1)]

    def tip_at(f):
        for (fa, pa), (fb, pb) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                u = _ss((f - fa) / max(fb - fa, 1))
                p = pa.lerp(pb, u)
                if (fa, fb) == (t_tap1 + 13, t_tap2 - 13):          # дуга над головой
                    p = p + Vector((0, 0, 0.32 * math.sin(u * math.pi)))
                return p
        return keys[-1][1]

    # кисть Командора: у правого плеча 1DEX1 — к себе внутрь (древко сверху-слева),
    # у левого — наружу, на восток (древко ложится на плечо сбоку, не перед лицом)
    # пока трезубец опускается с высоты (w0 … w0+18), кисть — снаружи, справа
    # от его головы: у обломка торчит из кулака назад ~19 см древка, и при
    # кисти «внутрь» он шёл Командору в лицо. Внутрь — только у самого плеча
    def out_w(f):
        a_, b_ = t_tap1 + 13, t_tap2 - 13
        if f <= w0 + 18:
            return 0.7
        if f <= t_tap1 - 6:
            return 0.7 - 1.05 * _ss((f - w0 - 18) / max(t_tap1 - 6 - w0 - 18, 1))
        if f <= a_:
            return -0.35
        if f >= b_:
            return 0.7
        u = _ss((f - a_) / (b_ - a_))
        return -0.35 + 1.05 * u

    miss = S10.lever_reach(c, "R", c.weapon, list(range(w0, w1 + 1)), tip_at, blend=(12, 12),
                           out_w=out_w)
    miss_f = S10.lever_reach.worst_f
    for f in (t_tap1, t_tap2):
        sfx.at(f, "item/trident/return1", obj=d.rig, vol=0.35, pitch=1.25)
        sfx.at(f, "block/amethyst/place1", obj=d.rig, vol=0.25, pitch=1.4)
    hug = S10.hug(keeper, egg, list(range(F0, F1 + 1)))

    quiet.__exit__(None, None, None)

    # ------------------------------------------------ камеры
    # A: сзади-сверху над коридором; в конце — Командор и стойка
    look.camera_move(cams["A"], [
        (F0, (ax + 1.1, START_Y + 6.6, Z + 4.3), (ax, S10.CMD_Y + 1.0, Z + 0.9), 30),
        (CUT_B - 1, (ax + 0.9, START_Y + 5.0, Z + 3.7), (ax, S10.CMD_Y + 1.0, Z + 1.0), 32),
    ], ease="EASE_IN_OUT", shake=0.006, seed=10053)
    # B: из-за правого плеча Командора, низко: 1DEX1 идёт на камеру
    look.camera_move(cams["B"], [
        (CUT_B, (ax + 0.95, S10.CMD_Y - 1.75, Z + 1.55), (ax - 0.1, -17.0, Z + 1.45), 40),
        (CUT_C - 1, (ax + 0.9, S10.CMD_Y - 1.65, Z + 1.5), (ax - 0.1, -19.2, Z + 1.3), 42),
    ], ease="EASE_IN_OUT", shake=0.006, seed=10054)
    # C: сбоку с запада: оба в профиль, солнце за камерой
    mid_y = (S10.DEX_KNEEL_Y + S10.CMD_Y) / 2
    look.camera_move(cams["C"], [
        (CUT_C, (ax - 4.6, mid_y + 0.3, Z + 1.35), (ax, mid_y, Z + 1.25), 30),
        (F1, (ax - 4.1, mid_y + 0.1, Z + 1.3), (ax, mid_y, Z + 1.3), 32),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10055)
    print(f"S10_050 дошёл {f_arr}, колено {t_kn + 18}, касания {t_tap1}/{t_tap2}, "
          f"трезубец опущен {w1 + 22} (F1 {F1}); промах острия {miss:.3f} м (кадр {miss_f}), кисти на яйце "
          f"{hug:.3f} м")
    return dict(frames=(F0, F1))
