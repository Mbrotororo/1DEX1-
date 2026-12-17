"""s10_070 · Мечи о щиты (9 с = 216 кадров). «Mighty and Meek» (подъём).

Рыцари поднимаются с колен, поднимают щиты и бьют мечами о щиты: раз, два,
три, четыре, пять — грохот на весь двор. 1DEX1 оглядывается и улыбается.
Шеф вытирает глаза под тёмными очками. Ближний рыцарь косится на него. Шеф
замечает, достаёт из фартука луковицу и ножик и демонстративно режет её,
глядя рыцарю в глаза: это от лука. Рыцарь отводит взгляд.

A (1–80): общий план с юго-запада: двор, рыцари встают и бьют мечами о щиты.
B (81–150): с востока: Шеф (по пояс), за ним — рыцарь, который на него смотрит.
C (151–216): 1DEX1 крупно: улыбается, за ним рыцари бьют в щиты.
"""

import os

from mathutils import Vector

from mcfilm import fight, grip, items, look, paths, sfx

from shots import s5_common as S5
from shots import s10_common as S10

F0, F1 = 1, 216
CUT_B, CUT_C = 81, 151
STRIKES = [50, 68, 86, 104, 122]
# щит перед грудью, пластиной вверх-вперёд (поднятый к голове смотрел назад-
# вверх: меч доставал его только сквозь свою голову и плечо)
SHIELD_UP = {"arm_up.L": (-40, 0, 6), "arm_lo.L": (-10, 0, 0)}
KNIGHT_KNEEL = {"arm_up.L": (-32, 0, 6), "arm_lo.L": (-46, 0, 0), "head": (22, 0, 0),
                "chest": (8, 0, 0)}
WATCHER = 7                       # рыцарь восточного ряда ближе всех к Шефу
T_WIPE0, T_WIPE1 = 40, 84         # Шеф вытирает глаза
T_SEEN = 90                       # рыцарь косится
T_NOTICE = 98                     # Шеф замечает
T_ONION = 108                     # луковица и ножик в руках
CUTS = [122, 134, 146, 158]
T_AWAY = 164                      # рыцарь отводит взгляд


def build():
    env = S10.yard(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10070)
    Z, sc, cams, view = env["Z"], env["scene"], env["cams"], env["view"]
    ax = S10.AXIS_X
    south = S10.heading((ax, 0.0), (ax, -10.0))
    north = S10.heading((ax, -10.0), (ax, 0.0))
    kneel_pt = (ax, S10.DEX_KNEEL_Y)
    cmd = (ax + 0.3, S10.CMD_Y - 0.2, Z)

    # ------------------------------------------------ рыцари
    knights = S10.knights_corridor(Z, F0, F1, seed=10070)
    for i, k in enumerate(knights):
        t_up = 4 + (i // 2) * 4 + (i % 2) * 2
        k.pose(F0, S10.KNEEL1, extra=KNIGHT_KNEEL)
        k.pose(t_up, S10.KNEEL1, extra=KNIGHT_KNEEL)
        k.pose(t_up + 16, "hold", easing="EASE_IN_OUT")
        sfx.at(t_up + 10, "item/armor/equip_iron2", obj=k.rig, vol=0.3, pitch=0.95 + 0.02 * i)
        k.pose(36, "hold", extra=SHIELD_UP, easing="EASE_IN_OUT")
        k.pose(STRIKES[-1] + 12, "hold", extra=SHIELD_UP)
        k.pose(STRIKES[-1] + 24, "hold", easing="EASE_IN_OUT")
        if i == WATCHER:                                   # косится на Шефа
            k.pose(T_SEEN - 6, "hold", extra=SHIELD_UP)
            k.pose(T_SEEN, "hold", extra=dict(SHIELD_UP, head=(4, 40, 0)), easing="EASE_OUT")
            k.pose(T_AWAY - 4, "hold", extra=dict(SHIELD_UP, head=(4, 40, 0)))
            k.pose(T_AWAY + 6, "hold", extra=dict(SHIELD_UP, head=(10, -6, 0)),
                   easing="EASE_IN_OUT")
            k.face(T_SEEN, brows="one_up")
            k.face(T_AWAY, brows=0)
        k.life(F0, F1, seed=10270 + i, amount=0.3, blinks=True, gaze=False)
        k.finish()

    # ------------------------------------------------ 1DEX1, Командор, Хранительница, Белый
    d = S10.dex(frame=F0, loc=(*kneel_pt, Z), turn=south)
    pinned = S10.badge("Badge_on_chest")
    items.attach(pinned, d.rig, "chest", *S10.BADGE_ON_CHEST)
    d.pose(F0, "idle", extra={"head": (2, 0, 0)})
    d.face(F0, brows="up", mouth=0.0)
    d.pose(30, "idle", extra={"head": (-4, 40, 0)}, easing="EASE_IN_OUT")
    d.face(54, brows="up", mouth=0.25)
    d.pose(70, "idle", extra={"head": (-4, 40, 0)})
    d.pose(96, "idle", extra={"head": (-6, -38, 0)}, easing="EASE_IN_OUT")
    d.pose(130, "idle", extra={"head": (-6, -38, 0)})
    d.pose(160, "idle", extra={"head": (0, 8, 0)}, easing="EASE_IN_OUT")
    d.face(162, brows="sad", mouth=0.3, lids=0.2)          # улыбка сквозь слёзы
    d.pose(F1, "idle", extra={"head": (0, 4, 0)})
    d.life(F0, F1, seed=10071, amount=0.3, blinks=True, gaze=False)
    d.finish()
    c = S10.commander(frame=F0, loc=cmd, turn=north)
    c.pose(F0, "hold", extra={"chest": (20, 0, 0), "head": (24, 0, 0)})
    c.pose(18, "hold", extra={"chest": (20, 0, 0), "head": (24, 0, 0)})
    c.pose(34, "hold", easing="EASE_IN_OUT")
    c.face(40, brows=0, mouth=0.1)
    c.life(F0, F1, seed=10072, amount=0.3, blinks=True, gaze=False)
    c.finish()
    keeper, egg, glow = S10.keeper_with_egg(F0, (*S10.KEEPER_AT, Z),
                                            S10.heading(S10.KEEPER_AT, kneel_pt), F1=F1, view=view,
                                            beats=[20, 70, 120, 170], seed=10070)
    bow = dict(S10.EGG_HUG, chest=(14, 0, 0), head=(18, 0, 0))
    keeper.pose(F0, "idle", extra=bow)
    keeper.pose(20, "idle", extra=bow)
    keeper.pose(36, "idle", extra=S10.EGG_HUG, easing="EASE_IN_OUT")
    keeper.life(F0, F1, seed=10073, amount=0.25, blinks=True, gaze=False)
    keeper.finish()
    white = S10.white(frame=F0, loc=(*S10.WHITE_AT, Z), turn=S10.heading(S10.WHITE_AT, kneel_pt))
    white.pose(F0, S10.KNEEL1, extra={"head": (16, 0, 0)})
    white.pose(10, S10.KNEEL1, extra={"head": (16, 0, 0)})
    white.pose(28, "idle", easing="EASE_IN_OUT")
    white.life(F0, F1, seed=10074, amount=0.3, blinks=True)
    white.finish()

    # ------------------------------------------------ Шеф
    chef_turn = S10.heading(S10.CHEF_AT, kneel_pt)
    chef = S10.chef(frame=F0, loc=(*S10.CHEF_AT, Z), turn=chef_turn)
    onion = items.build(os.path.join(paths.FILM, "props", "onion.png"), px=0.006, grip=(8, 9),
                        obj_name="Chef_onion")
    knife = items.build("iron_sword", px=0.016, obj_name="Chef_knife")
    items.hold(chef.ch, onion, "L", tilt=0)
    items.hold(chef.ch, knife, "R")
    chef.pose(F0, S10.KNEEL1, extra={"head": (20, 0, 0)})
    chef.pose(8, S10.KNEEL1, extra={"head": (20, 0, 0)})
    chef.pose(26, "idle", easing="EASE_IN_OUT")
    chef.pose(T_WIPE0, "idle", extra={"head": (8, 0, 0)}, easing="EASE_IN_OUT")
    chef.face(T_WIPE0, brows="sad", mouth=0.15)
    chef.pose(T_WIPE1, "idle", extra={"head": (8, 0, 0)})
    # заметил, что на него смотрят: голова к рыцарю, замер
    w_pos = knights[WATCHER].rig.matrix_world.translation
    to_w = S10.heading(S10.CHEF_AT, (w_pos.x, w_pos.y)) - chef_turn
    to_w = (to_w + 180) % 360 - 180
    chef.pose(T_NOTICE, "idle", extra={"head": (0, max(min(-to_w, 70), -70), 0)},
              easing="EASE_OUT")
    chef.face(T_NOTICE, brows="up", mouth=0.0)
    chef.pose(T_ONION - 2, "idle", extra={"head": (6, max(min(-to_w, 70), -70) * 0.8, 0)})
    chef.face(T_ONION + 4, brows="angry", mouth=0.0)
    chef.pose(F1, "idle", extra={"head": (6, max(min(-to_w, 70), -70) * 0.8, 0)})
    chef.life(F0, F1, seed=10075, amount=0.4, blinks=True, gaze=False)
    chef.finish()
    S5.key_visible(onion, T_ONION - 6, True)
    S5.key_visible(knife, T_ONION - 2, True)
    sfx.at(T_ONION - 6, "item/armor/equip_leather2", obj=chef.rig, vol=0.3)

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    # руки Шефа: правая — к глазам (под очки), трёт; потом в фартук; режет
    eye = S10.local_pt(chef, (-0.10, -0.30, 1.62), T_WIPE0)
    side = (S10.local_pt(chef, (1, 0, 0), T_WIPE0) - S10.local_pt(chef, (0, 0, 0), T_WIPE0))
    side.normalize()
    hr0 = fight.hand_point(chef, "R", T_WIPE0 - 8)
    hl0 = fight.hand_point(chef, "L", T_ONION - 14)
    rk = [(T_WIPE0 - 8, hr0), (T_WIPE0 + 6, eye)]
    for k in range(1, 8):
        rk.append((T_WIPE0 + 6 + 4 * k, eye + side * (0.04 if k % 2 else -0.03)))
    pocket_r = S10.local_pt(chef, (-0.15, -0.26, 0.95), T_ONION - 8)
    pocket_l = S10.local_pt(chef, (0.15, -0.26, 0.95), T_ONION - 8)
    board = S10.local_pt(chef, (0.04, -0.40, 1.08), T_ONION)     # луковица перед животом
    rk += [(T_WIPE1, eye), (T_NOTICE + 4, eye + Vector((0, 0, -0.12))),
           (T_ONION - 8, pocket_r), (T_ONION, board + side * -0.16 + Vector((0, 0, 0.12)))]
    lk = [(T_ONION - 14, hl0), (T_ONION - 8, pocket_l), (T_ONION, board), (F1, board)]
    fight.reach(chef, "L", list(range(T_ONION - 14, F1 + 1)), S10.path(lk))
    fight.reach(chef, "R", list(range(T_WIPE0 - 8, T_ONION + 1)), S10.path(rk))
    # ножик режет: острие — на верх луковицы и вниз сквозь неё
    tk = [(T_ONION + 1, S10.pose_tip(chef, knife, T_ONION + 1))]

    def tip_at(f):
        sc.frame_set(f)
        o = onion.matrix_world.translation + Vector((0.0, 0.0, 0.02))
        if f <= CUTS[0] - 6:
            u = (f - T_ONION - 1) / max(CUTS[0] - 6 - T_ONION - 1, 1)
            u = min(max(u, 0.0), 1.0)
            return tk[0][1].lerp(o + Vector((0, 0, 0.12)), u * u * (3 - 2 * u))
        for t in CUTS:
            if f <= t:
                u = (f - (t - 6)) / 6
                return o + Vector((0, 0, 0.12 - 0.13 * u * u))
            if f <= t + 6:
                u = (f - t) / 6
                return o + Vector((0, 0, -0.01 + 0.13 * u))
        return o + Vector((0, 0, 0.12))
    # кисть — там, где ножик не задевает его голову (повёрнута к рыцарю)
    miss_k = S10.lever_reach(chef, "R", knife, list(range(T_ONION + 1, F1 + 1)), tip_at,
                             blend=(8, 0), clear=40)
    for t in CUTS:
        sfx.at(t, "dig/cloth2", obj=chef.rig, vol=0.35, pitch=1.5)

    # ------------------------------------------------ мечи о щиты
    # Острие — на пластину щита (ближе к его правому краю), замах — над правым
    # плечом впереди. Обе точки в ~0,93 м от плеча, и между ними острие идёт
    # по дуге вокруг плеча: локоть почти прямой. (По прямой середина замаха
    # ближе к плечу, локоть сгибался, и клинок ложился вдоль своего плеча.)
    # Поворот руки вокруг оси «плечо → острие» — lever_reach(clear): клинок
    # не входит ни в своё тело, ни в пластину щита.
    worst = 0.0
    for i, k in enumerate(knights):
        sh = k.shield
        sw = k.weapon
        vs = [v.co for v in sh.data.vertices]
        y_front = min(v.y for v in vs)
        t_pl = (max(v.y for v in vs) - y_front) / 7            # пластина — 1 px из 7
        plate = (sh, (min(v.x for v in vs), y_front, min(v.z for v in vs)),
                 (max(v.x for v in vs), y_front + t_pl, max(v.z for v in vs)))
        off = (i % 3) - 1                                    # чуть вразнобой

        def face_pt(f, sh=sh, y_front=y_front, k=k):
            m = sh.matrix_world
            n = (m.to_3x3() @ Vector((0, -1, 0))).normalized()
            rt = k.rig.matrix_world.to_3x3() @ Vector((-1.0, 0.0, 0.0))  # вправо от него
            rt = (rt - n * rt.dot(n)).normalized()
            return m @ Vector((0.0, y_front, 0.0)) + rt * 0.2 + n * 0.035

        # кадр f уже стоит (lever_reach ставит его перед target_fn)
        def raised(f, k=k):
            return k.rig.matrix_world @ Vector((-0.5, -0.5, 2.05))

        def shoulder(f, k=k):
            return k.rig.matrix_world @ Vector((-0.293, 0.0, 1.289))

        t0, t1 = 34, STRIKES[-1] + 20
        p0 = S10.pose_tip(k, sw, t0)
        p1 = S10.pose_tip(k, sw, t1)
        marks = [(t0, "p0"), (t0 + 10, "up")]
        for t in STRIKES:
            marks += [(t + off - 8, "up"), (t + off, "hit"), (t + off + 3, "bounce"),
                      (t + off + 9, "up")]
        marks += [(t1, "p1")]

        def tip_at(f, marks=marks, p0=p0, p1=p1, face_pt=face_pt, raised=raised,
                   shoulder=shoulder):
            def where(tag):
                return {"p0": p0, "p1": p1}.get(tag) or (
                    raised(f) if tag == "up" else
                    face_pt(f) if tag == "hit" else
                    face_pt(f) + (raised(f) - face_pt(f)) * 0.15)
            for (fa, ta), (fb, tb) in zip(marks, marks[1:]):
                if fa <= f <= fb:
                    u = (f - fa) / max(fb - fa, 1)
                    u = u * u if tb == "hit" else u * u * (3 - 2 * u)   # удар — с разгоном
                    a_, b_ = where(ta), where(tb)
                    s_ = shoulder(f)
                    va, vb = a_ - s_, b_ - s_
                    if va.angle(vb, 0.0) < 1e-3:
                        return a_.lerp(b_, u)
                    v = va.normalized().slerp(vb.normalized(), u)
                    return s_ + v * (va.length + (vb.length - va.length) * u)
            return where(marks[-1][1])
        worst = max(worst, S10.lever_reach(k, "R", sw, list(range(t0, t1 + 1)), tip_at,
                                           blend=(8, 8), clear=40, obstacles=[plate]))
        for t in STRIKES:
            sfx.at(t + off, "item/shield/block", obj=k.rig, vol=0.55, pitch=0.9 + 0.05 * (i % 3))
    hug = S10.hug(keeper, egg, list(range(F0, F1 + 1)))

    quiet.__exit__(None, None, None)

    # ------------------------------------------------ камеры
    look.camera_move(cams["A"], [
        (F0, (ax - 6.5, S10.DEX_KNEEL_Y - 3.6, Z + 2.1), (ax + 0.4, -17.5, Z + 1.2), 24),
        (CUT_B - 1, (ax - 6.1, S10.DEX_KNEEL_Y - 3.2, Z + 2.0), (ax + 0.6, -17.5, Z + 1.3), 25),
    ], ease="EASE_IN_OUT", shake=0.006, seed=10076)
    ch_pos = Vector((*S10.CHEF_AT, Z))
    to_ax = (Vector((ax, S10.CHEF_AT[1], Z)) - ch_pos).normalized()
    # B — с востока-юга: Шеф ближе справа, рыцарь-наблюдатель за ним слева.
    # (С запада камера стояла в 1,2 м от этого рыцаря, и его меч на ударах о
    # щит махал прямо в объектив)
    w_xy = Vector((*S10.CORRIDOR[WATCHER], Z))
    look_b = ch_pos.lerp(w_xy, 0.25)
    look.camera_move(cams["B"], [
        (CUT_B, tuple(ch_pos - to_ax * 2.4 + Vector((0, -1.9, 1.55))),
         tuple(look_b + Vector((0, 0, 1.52))), 36),
        (CUT_C - 1, tuple(ch_pos - to_ax * 2.25 + Vector((0, -1.75, 1.5))),
         tuple(look_b + Vector((0, 0, 1.48))), 38),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10077)
    dp = Vector((ax, S10.DEX_KNEEL_Y, Z))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(dp + Vector((-0.9, -1.9, 1.62))), tuple(dp + Vector((0, 0, 1.55))), 45),
        (F1, tuple(dp + Vector((-0.75, -1.7, 1.6))), tuple(dp + Vector((0, 0, 1.55))), 48),
    ], ease="EASE_IN_OUT", shake=0.005, seed=10078)
    print(f"S10_070 промах острия мечей {worst:.3f} м, ножика {miss_k:.3f} м, кисти на яйце "
          f"{hug:.3f} м")
    return dict(frames=(F0, F1))
