"""s10_090 · Меч или топор (11 с = 264 кадра). «Mighty and Meek».

У стойки во дворе. На стойке теперь настоящие рыцарские мечи (железные).
1DEX1 с надеждой показывает на них, потом на себя: а мне? Командор (обломок
трезубца воткнут в гравий рядом) улыбается, снимает со стойки меч левой
рукой и протягивает. 1DEX1 тянется — и Командор замечает алмазный топор в
его правой руке. Задумывается, вешает меч обратно и сам накрывает ладонью
кулак 1DEX1 на рукояти топора. Кивает: оставь себе топор.

Стоят лицом друг к другу по оси запад–восток, стойка — к югу от обоих: левая
рука Командора и правая (с топором) у 1DEX1 — со стороны стойки.

A (1–103): профиль с севера — оба и стойка.
B (104–183): с севера-северо-запада — Командор протягивает меч (руки в просвете
   между ними: стойка с юга загородила бы их).
C (184–264): с севера-северо-востока — лицо 1DEX1, ладонь на его кулаке.
"""

import math

import bpy
from mathutils import Matrix, Vector

from mcfilm import fight, grip, items, look, sets, sfx

from shots import s10_common as S10

F0, F1 = 1, 264
CUT_B, CUT_C = 104, 184

D = (10.2, -26.95)                 # 1DEX1 (после поворота — лицом на восток)
C1 = (11.62, -27.25)               # Командор у стойки (лицом на запад)
C2 = (11.2, -27.1)                 # шаг к 1DEX1 с мечом
C3 = (11.12, -26.95)               # шаг к 1DEX1 без меча
TRIDENT_AT = (12.6, -27.7)         # обломок трезубца воткнут в гравий
TAKE_I = 2                         # меч у восточного столба (x 11.4)

T_LOOK, T_POINT, T_TAPS = 6, 24, [54, 62]
T_TURN0, T_TURN1 = 66, 82
T_GRAB, T_LIFT = 80, 100           # кисть на рукояти; меч поднят
T_OFFER = 116                      # протянул
T_SEE = 134                        # взгляд на топор
T_BACK = 156                       # передумал: назад к стойке
T_HANG = 192                       # меч на крюке (рука отпускает к T_HANG + 4)
T_COVER = 226                      # ладонь на кулаке 1DEX1
T_NOD = 234


def _yaw(turn, frm, to, lim=70.0):
    """Поворот головы (как в anim: + влево) с позиции frm на точку to."""
    rel = (S10.heading(frm, to) - turn + 180.0) % 360.0 - 180.0
    return max(min(-rel, lim), -lim)


def _mpath(keys):
    """Путь по ключам [(кадр, fn(кадр) → Vector)]: точки могут двигаться вместе
    с телом (локальные) или стоять в мире; между ключами — плавно."""
    def at(f):
        if f <= keys[0][0]:
            return keys[0][1](f)
        for (fa, pa), (fb, pb) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                u = (f - fa) / max(fb - fa, 1)
                u = u * u * (3 - 2 * u)
                return pa(f).lerp(pb(f), u)
        return keys[-1][1](f)
    return at


def _const(p):
    p = Vector(p)
    return lambda f: p


def _shoulder(a, side, f):
    bpy.context.scene.frame_set(f)
    rig = a.rig
    return rig.matrix_world @ rig.pose.bones[f"arm_up.{side}"].head


def _planted_trident(Z):
    """Обломок трезубца стоит в гравии: древко вниз на 12 см в землю, плашмя к северу."""
    from mcfilm import paths
    import os
    tri = items.build(os.path.join(paths.FILM, S10.TRIDENT_BROKEN), px=0.068, grip=(5.0, 11.0),
                      obj_name="IceTridentPlanted")
    vs = [v.co for v in tri.data.vertices]
    tip = S10.weapon_tip_local(tri)
    b = Vector((tip.x, tip.y, 0)).normalized()
    bottom = min(vs, key=lambda v: v.x * b.x + v.y * b.y)
    n = Vector((0, 0, 1))
    src = Matrix((b, n.cross(b), n)).transposed()
    up = Vector((0.08, 0.0, 1.0)).normalized()             # чуть наклонён к востоку
    N = Vector((0.0, 1.0, 0.0))
    N = (N - up * N.dot(up)).normalized()
    dst = Matrix((up, N.cross(up), N)).transposed()
    R = (dst @ src.transposed()).to_4x4()
    foot = R @ Vector((bottom.x, bottom.y, 0.0))
    tri.matrix_world = Matrix.Translation(Vector((*TRIDENT_AT, Z - 0.12)) - foot) @ R
    tri["grip_free"] = 0
    return tri


def build():
    env = S10.yard(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=10090)
    Z, cams = env["Z"], env["cams"]
    west, east = -90.0, 90.0

    rack = S10.rack_iron_swords(Z)
    sword = rack[TAKE_I]
    rest_m = sword.matrix_world.copy()
    G = rest_m.translation.copy()                          # рукоять на крюке
    _planted_trident(Z)

    # --- Командор: у стойки, лицом на запад; левая рука снимает меч ---
    c = S10.commander(frame=F0, loc=(*C1, Z), turn=west, trident=False)
    c.pose(F0, "idle")
    bpy.context.scene.frame_set(F0)
    held = items.build("iron_sword", obj_name="Cmd_sword_held")
    items.hold(c.ch, held, "L")
    look_d = {"head": (2, _yaw(west, C1, D), 0)}
    look_rack = {"head": (14, _yaw(west, C1, G.xy), 0), "chest": (0, 6, 0)}
    c.face(F0, brows=0, mouth=0.04)
    c.pose(F0, "idle", extra=look_d)
    c.face(40, brows=0, mouth=0.14)
    c.face(56, brows="up", mouth=0.16)
    c.pose(60, "idle", extra=look_d)
    c.pose(70, "idle", extra=look_rack, easing="EASE_IN_OUT")
    c.pose(T_LIFT - 4, "idle", extra=look_rack)
    c.pose(T_LIFT + 4, "idle", extra=look_d, easing="EASE_IN_OUT")
    sfx.at(T_GRAB, "dig/wood", pos=tuple(G), vol=0.3, pitch=1.25)
    sfx.at(T_GRAB + 3, "item/armor/equip_iron1", obj=c.rig, vol=0.3, pitch=1.1)
    # шаг к 1DEX1 и протягивает меч
    f = c.walk(T_LIFT, [(*C1, Z), (*C2, Z)], speed=1.0)
    c.place(f + 4, (*C2, Z), turn=west)
    c.pose(f + 4, "idle", extra=look_d)
    look_axe = {"head": (22, _yaw(west, C2, (D[0] + 0.3, D[1] - 0.3)), 0), "chest": (4, 0, 0)}
    c.pose(T_SEE - 4, "idle", extra=look_d)
    c.pose(T_SEE + 4, "idle", extra=look_axe, easing="EASE_IN_OUT")
    c.face(T_SEE + 4, brows="one_up", mouth=0.04)
    c.pose(T_SEE + 14, "idle", extra=dict(look_axe, head=(18, look_axe["head"][1], 8)))
    c.pose(T_BACK - 2, "idle", extra=dict(look_d, head=(4, look_d["head"][1], 6)),
           easing="EASE_IN_OUT")
    c.face(T_BACK - 4, brows=0, mouth=0.12)
    # назад к стойке (не поворачиваясь), меч — на крюк
    f = S10.step_back(c, T_BACK, (*C2, Z), (*C1, Z), west, base="idle",
                      extra=dict(look_d, head=(4, look_d["head"][1], 0)), n=16)
    c.pose(T_HANG - 14, "idle", extra=look_rack, easing="EASE_IN_OUT")
    c.pose(T_HANG + 4, "idle", extra=look_rack)
    sfx.at(T_HANG, "dig/wood", pos=tuple(G), vol=0.3, pitch=1.2)
    sfx.at(T_HANG + 1, "item/armor/equip_iron2", pos=tuple(G), vol=0.25, pitch=1.1)
    # к 1DEX1 — накрыть кулак с топором
    c.pose(T_HANG + 10, "idle", extra=look_d, easing="EASE_IN_OUT")
    f = c.walk(T_HANG + 8, [(*C1, Z), (*C3, Z)], speed=1.0)
    c.place(f + 4, (*C3, Z), turn=west)
    look_fist = {"head": (14, _yaw(west, C3, (D[0] + 0.3, D[1] - 0.3)), 0)}
    c.pose(f + 4, "idle", extra=look_d)
    c.pose(T_COVER - 2, "idle", extra=look_fist, easing="EASE_IN_OUT")
    c.pose(T_NOD - 4, "idle", extra=dict(look_d, head=(0, look_d["head"][1], 0)),
           easing="EASE_IN_OUT")
    c.pose(T_NOD + 3, "idle", extra=dict(look_d, head=(16, look_d["head"][1], 0)),
           easing="EASE_IN_OUT")
    c.pose(T_NOD + 10, "idle", extra=dict(look_d, head=(0, look_d["head"][1], 0)),
           easing="EASE_IN_OUT")
    c.face(T_NOD, brows=0, mouth=0.2)
    c.pose(F1, "idle", extra=look_d)
    c.life(F0, F1, seed=10091, amount=0.25, blinks=True, gaze=False)
    c.finish()

    # --- 1DEX1: с топором в правой, герб на груди ---
    d = S10.dex(frame=F0, loc=(*D, Z), turn=0.0, axe_in_hand=True)
    pinned = S10.badge("Badge_on_chest")
    items.attach(pinned, d.rig, "chest", *S10.BADGE_ON_CHEST)
    t_rack = S10.heading(D, (10.9, sets.RACK_Y))
    d.place(F0, (*D, Z), turn=t_rack)
    d.pose(F0, "idle", extra={"head": (14, 0, 0)})
    d.face(F0, brows="up", mouth=0.1)
    d.pose(T_POINT + 10, "idle", extra={"head": (6, _yaw(t_rack, D, C1), 0)}, easing="EASE_IN_OUT")
    d.face(T_POINT + 12, brows="up", mouth=0.22)
    # поворот к Командору (на восток) — переступает
    d.place(T_TURN0, (*D, Z), turn=t_rack)
    d.pose(T_TURN0, "idle", extra={"head": (4, _yaw(t_rack, D, C1), 0)})
    d.pose(T_TURN0 + 6, "idle", extra={"leg_up.R": (14, 0, 0), "leg_lo.R": (16, 0, 0),
                                       "head": (4, _yaw(t_rack, D, C1) * 0.5, 0)})
    d.place(T_TURN1, (*D, Z), turn=east)
    look_c = {"head": (2, _yaw(east, D, C2), 0)}
    d.pose(T_TURN1, "idle", extra=look_c)
    d.face(T_GRAB + 6, brows="up", mouth=0.38, lids=0.0)
    d.pose(T_OFFER, "idle", extra=look_c)
    # Командор смотрит на топор — 1DEX1 тоже опускает глаза на свой топор
    look_own = {"head": (24, -14, 0)}
    d.pose(T_SEE + 6, "idle", extra=look_c)
    d.pose(T_SEE + 14, "idle", extra=look_own, easing="EASE_IN_OUT")
    d.face(T_SEE + 12, brows="sad", mouth=0.06)
    d.pose(T_BACK, "idle", extra=look_c, easing="EASE_IN_OUT")
    d.face(T_BACK + 6, brows="one_up", mouth=0.0)
    look_hang = {"head": (6, _yaw(east, D, G.xy), 0)}
    d.pose(T_BACK + 20, "idle", extra=look_hang, easing="EASE_IN_OUT")
    d.pose(T_HANG + 6, "idle", extra=look_hang)
    d.pose(T_HANG + 16, "idle", extra=look_c, easing="EASE_IN_OUT")
    d.pose(T_COVER - 4, "idle", extra={"head": (22, -10, 0)}, easing="EASE_IN_OUT")
    d.pose(T_COVER + 6, "idle", extra={"head": (22, -10, 0)})
    d.pose(T_NOD - 2, "idle", extra=look_c, easing="EASE_IN_OUT")
    d.face(T_NOD - 2, brows="up", mouth=0.3)
    d.pose(T_NOD + 8, "idle", extra=look_c)
    d.pose(T_NOD + 15, "idle", extra=dict(look_c, head=(16, look_c["head"][1], 0)),
           easing="EASE_IN_OUT")
    d.pose(T_NOD + 23, "idle", extra=look_c, easing="EASE_IN_OUT")
    d.face(T_NOD + 16, brows="up", mouth=0.42)
    d.pose(F1, "idle", extra=look_c)
    d.life(F0, F1, seed=10092, amount=0.25, blinks=True, gaze=False)
    d.finish()

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    # --- руки (после finish) ---
    # 1DEX1: показывает левой на мечи, потом два раза на себя: «а мне?»
    sh = _shoulder(d, "L", T_POINT)
    aim = Vector((rack[1].matrix_world.translation.x, sets.RACK_Y, Z + 1.3))
    pt = sh + (aim - sh).normalized() * 0.47
    h0 = fight.hand_point(d, "L", 12)
    miss = fight.reach(d, "L", list(range(12, 51)),
                       S10.path([(12, h0), (T_POINT, pt), (T_POINT + 16, pt + Vector((0, 0, 0.03))),
                                 (50, fight.hand_point(d, "L", 50))]))
    sfx.at(T_POINT, "item/armor/equip_leather1", obj=d.rig, vol=0.2, pitch=1.2)

    def me(f, y):
        return S10.local_pt(d, (0.16, y, 1.16), f)
    keys = [(50, fight.hand_point(d, "L", 50))]
    for t in T_TAPS:
        keys += [(t - 4, me(t - 4, -0.31)), (t, me(t, -0.25))]
    keys += [(T_TAPS[-1] + 12, fight.hand_point(d, "L", T_TAPS[-1] + 12))]
    miss = max(miss, fight.reach(d, "L", list(range(50, T_TAPS[-1] + 13)), S10.path(keys)))

    # Командор: левая кисть на рукоять на крюке, снимает, протягивает
    def cl(p):
        return lambda f: S10.local_pt(c, p, f)
    c_rest = fight.hand_point(c, "L", 64)
    above = G + Vector((0, 0.08, 0.08))           # снять с крюка: чуть вверх и к себе
    offer = (0.26, -0.50, 1.24)
    hang_path = _mpath([
        (64, _const(c_rest)), (72, _const(G + Vector((0, 0.12, 0.14)))),   # над краем стойки
        (T_GRAB - 2, _const(G)), (T_GRAB + 6, _const(G)),
        (T_GRAB + 12, _const(above)), (T_LIFT + 4, cl((0.3, -0.3, 1.3))),
        (T_OFFER, cl(offer)), (T_BACK + 2, cl(offer)), (T_BACK + 14, cl((0.3, -0.3, 1.3))),
        (T_HANG - 10, _const(above)), (T_HANG - 2, _const(G)), (T_HANG + 6, _const(G)),
        (T_HANG + 18, cl((0.33, -0.1, 0.98))),
    ])
    c_miss = fight.reach(c, "L", list(range(64, T_HANG + 19)), hang_path)
    g_miss = 0.0                                   # до free_carry: потом held спрятан
    for fr in (T_GRAB, T_HANG + 4):                # и не пересчитывается
        bpy.context.scene.frame_set(fr)
        g_miss = max(g_miss, (held.matrix_world.translation - G).length)
    S10.free_carry(sword, held, list(range(F0, F1 + 1)), [(T_GRAB, T_HANG + 4)], rest_m, blend=4,
                   keep_rot=True)
    sword["grip_skip"] = ["Commander_RIG:arm_lo.L"]

    # 1DEX1 тянется к мечу — и останавливается: Командор смотрит на топор
    def toward(f):
        bpy.context.scene.frame_set(f)
        hilt = sword.matrix_world.translation.copy()
        p = hilt + (Vector((*D, hilt.z)) - hilt).normalized() * 0.3 + Vector((0, 0, -0.04))
        p.y = max(p.y, D[1] + 0.14)        # левая не заходит за грудь (герб): с северной
        p.x = max(p.x, D[0] + 0.36)        # стороны и подальше вперёд
        return p
    r0 = T_OFFER + 2
    miss = max(miss, fight.reach(d, "L", list(range(r0, T_SEE + 21)), _mpath([
        (r0, _const(fight.hand_point(d, "L", r0))), (T_SEE - 2, toward),
        (T_SEE + 6, toward), (T_SEE + 20, _const(fight.hand_point(d, "L", T_SEE + 20)))])))

    # 1DEX1 поднимает кулак с топором; Командор накрывает его ладонью
    fist = S10.local_pt(d, (-0.27, -0.34, 1.02), T_COVER)
    r0 = T_HANG + 8
    miss = max(miss, fight.reach(d, "R", list(range(r0, F1 + 1)), _mpath([
        (r0, _const(fight.hand_point(d, "R", r0))), (T_COVER - 8, _const(fist)),
        (T_NOD + 14, _const(fist)), (F1, _const(fist + Vector((0, 0, 0.08))))])))

    def on_fist(f):
        return fight.hand_point(d, "R", f) + Vector((0.27, 0.0, 0.03))
    r0 = T_HANG + 19
    c_miss = max(c_miss, fight.reach(c, "L", list(range(r0, F1 + 1)), _mpath([
        (r0, _const(fight.hand_point(c, "L", r0))), (T_COVER, on_fist),
        (T_NOD + 14, on_fist), (F1 - 6, _const(S10.local_pt(c, (0.33, -0.1, 0.98), F1)))])))
    sfx.at(T_COVER, "item/armor/equip_leather3", obj=d.rig, vol=0.3, pitch=0.9)

    quiet.__exit__(None, None, None)

    # --- камеры ---
    mid = Vector((10.95, -27.3, Z))
    look.camera_move(cams["A"], [
        (F0, (10.55, -23.2, Z + 1.8), tuple(mid + Vector((0, -0.1, 1.15))), 32),
        (CUT_B - 1, (10.75, -23.6, Z + 1.75), tuple(mid + Vector((0.1, -0.1, 1.15))), 34),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10093)
    look.camera_move(cams["B"], [
        (CUT_B, (10.15, -24.6, Z + 1.95), (10.85, -27.25, Z + 1.2), 34),
        (CUT_C - 1, (10.2, -24.75, Z + 1.92), (10.85, -27.25, Z + 1.2), 37),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10094)
    look.camera_move(cams["C"], [
        (CUT_C, (11.15, -24.7, Z + 1.95), (10.6, -27.2, Z + 1.15), 36),
        (F1, (11.1, -24.85, Z + 1.92), (10.6, -27.2, Z + 1.12), 40),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10095)
    print(f"S10_090 промах кистей 1DEX1 {miss:.3f} м, Командора {c_miss:.3f} м, "
          f"рукоять на крюке {g_miss:.3f} м")
    return dict(frames=(F0, F1))
