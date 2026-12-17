"""s10_060 · Герб (11 с = 264 кадра). «Mighty and Meek».

Продолжение s10_050: 1DEX1 стоит на колене, глаза закрыты. Командор
достаёт из-за пояса герб Ордена — тот самый, который Грей втоптал в грязь, —
и вытирает его о свою грудь. 1DEX1 распрямляется (глаза ещё закрыты),
Командор шагает ближе, прикрепляет герб ему на грудь и отступает на полшага.
1DEX1 открывает глаза и смотрит на герб. Командор протягивает руку, 1DEX1
берётся за неё и встаёт. Командор отступает на два шага и сам склоняет
голову. За ним весь двор — рыцари, Шеф, Белый — опускается на одно колено,
а Хранительница с яйцом кланяется. 1DEX1 оглядывается: все стоят на коленях
перед ним.

A (1–100): сбоку с запада, оба в профиль: герб, вытирает, прикрепляет.
B (101–170): спереди-снизу на 1DEX1: открыл глаза, герб на груди; рука;
   встаёт (в кадре — рука Командора).
C (171–264): сзади-сверху за 1DEX1: Командор кланяется, двор опускается на
   колени волной от него к воротам.
"""

from mathutils import Vector

from mcfilm import fight, grip, items, look, sfx
from mcfilm.anim import _add

from shots import s5_common as S5
from shots import s10_common as S10

F0, F1 = 1, 264
CUT_B, CUT_C = 101, 171
T_BELT = 14            # рука к поясу
T_SHOW = 26            # герб перед собой, смотрит на него
T_WIPE = 40            # вытирает о грудь
T_STEP = 64            # шаг ближе
T_PIN = 96             # герб на груди 1DEX1
T_EYES = 104
T_OFFER = 124          # рука протянута
T_GRAB = 138           # взялись
T_UP0, T_UP1 = 142, 162  # встаёт
T_LET = 168            # отпустили
T_BACK = 172           # Командор отходит
T_BOW = 192            # и кланяется
T_KNEEL = 196          # двор: волна
T_STRAIGHT0, T_STRAIGHT1 = 56, 78   # 1DEX1 распрямляется перед шагом Командора
BOWED = {"chest": (22, 0, 0), "head": (28, 0, 0)}
UPRIGHT = {"chest": (0, 0, 0), "head": (0, 0, 0)}
KNIGHT_KNEEL = {"arm_up.L": (-32, 0, 6), "arm_lo.L": (-46, 0, 0), "head": (22, 0, 0),
                "chest": (8, 0, 0)}
BEATS = [30, 90, 150, 210]


def build():
    env = S10.yard(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10060)
    Z, sc, cams, view = env["Z"], env["scene"], env["cams"], env["view"]
    ax = S10.AXIS_X
    south = S10.heading((ax, 0.0), (ax, -10.0))
    north = S10.heading((ax, -10.0), (ax, 0.0))
    kneel_pt = (ax, S10.DEX_KNEEL_Y)
    cmd0 = (ax, S10.CMD_Y, Z)
    # шагнул ближе — наискосок, к его колену на земле: правая стопа 1DEX1
    # (впереди) остаётся в стороне
    # (на 0,6 м голова Командора в наклоне входила в его голову; на 0,7 м и
    # с прямой спиной 1DEX1 рука проходит под его подбородком — перебор поз)
    cmd1 = (ax + 0.3, S10.CMD_Y + 0.45, Z)
    # прикрепил — полшага назад: 1DEX1 опускает голову к гербу, а их головы
    # на 0,7 м в наклоне входили одна в другую на 16 см
    cmd1b = (ax + 0.3, S10.CMD_Y + 0.30, Z)
    cmd2 = (ax + 0.3, S10.CMD_Y - 0.2, Z)            # отступил

    # ------------------------------------------------ двор
    knights = S10.knights_corridor(Z, F0, F1, seed=10060)
    for i, k in enumerate(knights):
        # волна: ближние к 1DEX1 первыми (ряды — с юга на север)
        row = 3 - i // 2
        t = T_KNEEL + row * 7 + (i % 2) * 3
        k.pose(t, "hold")
        k.pose(t + 14, S10.KNEEL1, extra=KNIGHT_KNEEL, easing="EASE_IN_OUT")
        k.pose(F1, S10.KNEEL1, extra=KNIGHT_KNEEL)
        sfx.at(t + 12, "item/armor/equip_iron1", obj=k.rig, vol=0.35, pitch=0.9 + 0.03 * i)
        k.life(F0, F1, seed=10160 + i, amount=0.35, blinks=True)
        k.finish()
    chef = S10.chef(frame=F0, loc=(*S10.CHEF_AT, Z), turn=S10.heading(S10.CHEF_AT, kneel_pt))
    chef.pose(F0, "idle")
    chef.pose(T_KNEEL + 30, "idle")
    chef.pose(T_KNEEL + 46, S10.KNEEL1, extra={"head": (20, 0, 0)}, easing="EASE_IN_OUT")
    chef.pose(F1, S10.KNEEL1, extra={"head": (20, 0, 0)})
    chef.life(F0, F1, seed=10171, amount=0.4, blinks=True)
    chef.finish()
    white = S10.white(frame=F0, loc=(*S10.WHITE_AT, Z), turn=S10.heading(S10.WHITE_AT, kneel_pt))
    white.pose(F0, "idle")
    white.pose(T_KNEEL + 24, "idle")
    white.pose(T_KNEEL + 40, S10.KNEEL1, extra={"head": (16, 0, 0)}, easing="EASE_IN_OUT")
    white.pose(F1, S10.KNEEL1, extra={"head": (16, 0, 0)})
    white.life(F0, F1, seed=10172, amount=0.3, blinks=True)
    white.finish()
    keeper, egg, glow = S10.keeper_with_egg(F0, (*S10.KEEPER_AT, Z),
                                            S10.heading(S10.KEEPER_AT, kneel_pt), F1=F1, view=view,
                                            beats=BEATS, seed=10060)
    keeper.pose(T_KNEEL + 10, "idle", extra=S10.EGG_HUG)
    keeper.pose(T_KNEEL + 26, "idle", extra=dict(S10.EGG_HUG, chest=(14, 0, 0), head=(18, 0, 0)),
                easing="EASE_IN_OUT")
    keeper.pose(F1, "idle", extra=dict(S10.EGG_HUG, chest=(14, 0, 0), head=(18, 0, 0)))
    keeper.life(F0, F1, seed=10173, amount=0.25, blinks=True, gaze=False)
    keeper.finish()

    # ------------------------------------------------ 1DEX1
    d = S10.dex(frame=F0, loc=(*kneel_pt, Z), turn=south)
    pinned = S10.badge("Badge_on_chest")
    items.attach(pinned, d.rig, "chest", *S10.BADGE_ON_CHEST)
    d.pose(F0, S10.KNEEL1, extra=BOWED)
    d.face(F0, brows=0, mouth=0.0, lids=1.0)
    d.pose(T_STRAIGHT0, S10.KNEEL1, extra=BOWED)
    d.pose(T_STRAIGHT1, S10.KNEEL1, extra=UPRIGHT, easing="EASE_IN_OUT")   # распрямился
    d.pose(T_PIN + 6, S10.KNEEL1, extra=UPRIGHT)
    d.face(T_EYES - 4, lids=1.0)
    d.face(T_EYES + 4, brows="up", mouth=0.05, lids=0.0)
    d.pose(T_EYES + 14, S10.KNEEL1, extra={"chest": (6, 0, 0), "head": (30, 0, 0)},
           easing="EASE_IN_OUT")                                 # смотрит на герб
    d.pose(T_OFFER, S10.KNEEL1, extra={"chest": (6, 0, 0), "head": (-14, 0, 0)},
           easing="EASE_IN_OUT")                                 # поднял глаза
    d.face(T_OFFER, brows="sad", mouth=0.1)
    d.pose(T_UP0, S10.KNEEL1, extra={"chest": (10, 0, 0), "head": (-10, 0, 0)})
    d.pose(T_UP0 + 10, "idle", extra={"chest": (6, 0, 0), "head": (-8, 0, 0),
                                       "leg_up.L": (-30, 0, 0), "leg_lo.L": (40, 0, 0),
                                       "drop": 1.2}, easing="EASE_IN")
    d.pose(T_UP1, "idle", extra={"chest": (2, 0, 0), "head": (-6, 0, 0)}, easing="EASE_OUT")
    sfx.at(T_UP0 + 8, "step/gravel3", obj=d.rig, vol=0.5)
    d.face(T_BOW, brows="up", mouth=0.0)
    d.pose(T_BOW + 10, "idle", extra={"head": (6, 34, 0)}, easing="EASE_IN_OUT")   # оглядывается
    d.pose(T_BOW + 34, "idle", extra={"head": (6, -34, 0)}, easing="EASE_IN_OUT")
    d.pose(F1 - 8, "idle", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    d.face(F1 - 12, brows="sad", mouth=0.15, lids=0.15)
    d.life(F0, F1, seed=10061, amount=0.25, blinks=True, gaze=False)
    d.finish()

    # ------------------------------------------------ Командор
    c = S10.commander(frame=F0, loc=cmd0, turn=north)
    held = S10.badge("Badge_in_hand")
    items.hold(c.ch, held, "L", tilt=0)
    c.pose(F0, "hold")
    c.pose(T_SHOW, "hold", extra={"head": (26, 0, 0)}, easing="EASE_IN_OUT")
    c.pose(T_WIPE + 20, "hold", extra={"head": (22, 0, 0)})
    c.face(T_SHOW, brows="sad", mouth=0.0)
    f_st = c.walk(T_STEP, [cmd0, cmd1], speed=0.8, ease=0.3, extra={"head": (14, 0, 0)})
    c.place(f_st + 6, cmd1, north)                             # снова лицом к нему
    lean = {"chest": (4, 0, 0), "head": (8, 0, 0)}
    c.pose(f_st, "hold", extra=lean, easing="EASE_OUT")
    c.pose(T_PIN + 6, "hold", extra=lean)
    S10.step_back(c, T_PIN + 8, cmd1, cmd1b, north, base="hold",
                  extra={"chest": (-2, 0, 0), "head": (4, 0, 0)}, n=12)
    c.pose(T_OFFER, "hold", extra={"chest": (8, 0, 0), "head": (6, 0, 0)}, easing="EASE_IN_OUT")
    c.pose(T_UP1, "hold", extra={"chest": (-2, 0, 0), "head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    c.face(T_OFFER, brows=0, mouth=0.05)
    c.pose(T_LET + 2, "hold", extra={"head": (-4, 0, 0)})
    S10.step_back(c, T_BACK, cmd1b, cmd2, north, base="hold")
    c.pose(T_BOW, "hold", easing="EASE_IN_OUT")
    c.pose(T_BOW + 14, "hold", extra={"chest": (20, 0, 0), "head": (22, 0, 0)},
           easing="EASE_IN_OUT")
    c.pose(F1, "hold", extra={"chest": (20, 0, 0), "head": (24, 0, 0)})
    c.life(F0, F1, seed=10062, amount=0.25, blinks=True, gaze=False)
    c.finish()

    # герб: в руке с T_BELT + 6 до T_PIN, на груди 1DEX1 — с T_PIN
    S5.key_visible(held, T_BELT + 6, True)
    S5.key_visible(held, T_PIN, False)
    S5.key_visible(pinned, T_PIN, True)
    sfx.at(T_BELT + 6, "item/armor/equip_leather1", obj=c.rig, vol=0.35)
    sfx.at(T_PIN, "item/armor/equip_gold1", obj=d.rig, vol=0.45)

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    # ------------------------------------------------ руки
    hand0 = fight.hand_point(c, "L", T_BELT)
    sc.frame_set(T_PIN)
    bp = pinned.matrix_world.translation.copy()
    bn = pinned.matrix_world.col[2].xyz.normalized()            # наружу от груди
    # ладонь прижимает герб: точка кисти — в 17 см от него (кулак выходит за
    # кисть на ~10 см, коробка руки — 25 см толщиной; с 10 см предплечье
    # входило в герб на 5,7 см)
    pin = bp + bn * 0.17
    belt = S10.local_pt(c, (0.30, -0.2, 0.8), T_BELT + 6)
    # герб у груди, не на вытянутой руке: 1DEX1 в поклоне — в 1,15 м, и его
    # голова входила в предплечье на 5 см
    show = S10.local_pt(c, (0.12, -0.27, 1.27), T_SHOW)
    wipe = S10.local_pt(c, (-0.04, -0.29, 1.12), T_WIPE)
    side = (S10.local_pt(c, (1.0, 0, 0), T_WIPE) - S10.local_pt(c, (0, 0, 0), T_WIPE)).normalized()
    keys = [(T_BELT, hand0), (T_BELT + 6, belt), (T_SHOW, show), (T_WIPE, wipe)]
    for k in range(1, 7):                                       # три раза туда-обратно
        keys.append((T_WIPE + 3 * k, wipe + side * (0.06 if k % 2 else -0.04)))
    keys += [(T_STEP, wipe), (T_PIN - 10, pin + bn * 0.12), (T_PIN, pin), (T_PIN + 6, pin)]
    # рукопожатие: кулаки торцами друг к другу (не друг в друге: с ±12 см
    # предплечья входили одно в другое на 5,5 см), точка встречи — перед ним
    sc.frame_set(T_GRAB)
    clasp0 = Vector((ax - 0.22, S10.DEX_KNEEL_Y - 0.45, Z + 0.98))
    clasp1 = Vector((ax - 0.22, S10.DEX_KNEEL_Y - 0.42, Z + 1.16))
    fwd = Vector((0.0, 1.0, 0.0))                               # от Командора к 1DEX1
    HS = 0.155
    # прикрепил — рука к себе, к поясу: 1DEX1 опускает голову к гербу
    rest = S10.local_pt(c, (0.30, -0.30, 1.0), T_PIN + 18)
    keys += [(T_PIN + 18, rest), (T_OFFER - 8, rest),
             (T_OFFER, clasp0 - fwd * HS), (T_UP0, clasp0 - fwd * HS),
             (T_UP1, clasp1 - fwd * HS), (T_LET, clasp1 - fwd * HS)]
    cl = S10.path(keys)
    miss_c = fight.reach(c, "L", list(range(T_BELT, T_LET + 1)), cl)
    dh0 = fight.hand_point(d, "R", T_OFFER + 4)
    dk = [(T_OFFER + 4, dh0), (T_GRAB, clasp0 + fwd * HS), (T_UP0, clasp0 + fwd * HS),
          (T_UP1, clasp1 + fwd * HS), (T_LET, clasp1 + fwd * HS)]
    miss_d = fight.reach(d, "R", list(range(T_OFFER + 4, T_LET + 1)), S10.path(dk))
    hug = S10.hug(keeper, egg, list(range(F0, F1 + 1)))

    quiet.__exit__(None, None, None)

    # ------------------------------------------------ камеры
    mid_y = (S10.DEX_KNEEL_Y + S10.CMD_Y) / 2 + 0.2
    look.camera_move(cams["A"], [
        (F0, (ax - 3.9, mid_y + 0.2, Z + 1.4), (ax, mid_y, Z + 1.2), 34),
        (CUT_B - 1, (ax - 3.5, mid_y, Z + 1.3), (ax, mid_y, Z + 1.15), 36),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10063)
    # B: спереди-слева от него, снизу: лицо, герб, протянутая рука
    look.camera_move(cams["B"], [
        (CUT_B, (ax - 1.5, S10.DEX_KNEEL_Y - 1.55, Z + 0.75), (ax, S10.DEX_KNEEL_Y, Z + 1.05), 32),
        (CUT_C - 1, (ax - 1.7, S10.DEX_KNEEL_Y - 1.75, Z + 0.95), (ax, S10.DEX_KNEEL_Y, Z + 1.5),
         30),
    ], ease="EASE_IN_OUT", shake=0.006, seed=10064)
    # C: сзади-сверху за 1DEX1: Командор кланяется, двор на коленях
    look.camera_move(cams["C"], [
        (CUT_C, (ax + 1.2, S10.DEX_KNEEL_Y + 3.4, Z + 2.6), (ax, S10.DEX_KNEEL_Y - 1.0, Z + 1.0),
         26),
        (F1, (ax + 1.5, S10.DEX_KNEEL_Y + 4.6, Z + 3.4), (ax, S10.DEX_KNEEL_Y - 1.5, Z + 0.8), 24),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10065)
    print(f"S10_060 шаг {T_STEP}→{f_st}; промах кисти Командора {miss_c:.3f} м, 1DEX1 "
          f"{miss_d:.3f} м, кисти на яйце {hug:.3f} м")
    return dict(frames=(F0, F1))
