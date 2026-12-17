"""s10_080 · Белый (5 с = 120 кадров). «Mighty and Meek».

Белый стоит у края двора. Он ловит взгляд 1DEX1, кивает и улыбается — с
ним это редко. Коротко стучит себе кулаком по груди: два раза. 1DEX1
отвечает тем же: кивок, кулак к сердцу, рядом с новым гербом.

A (1–64): Белый по пояс, с точки 1DEX1 (рядом — Шеф с луковицей).
B (65–120): 1DEX1 по пояс, ответ.
"""

import os

from mathutils import Vector

from mcfilm import fight, grip, items, look, paths, sfx

from shots import s10_common as S10

F0, F1 = 1, 120
CUT_B = 65
T_NOD = 12
T_SMILE = 22
TAPS_W = [38, 46]
T_D_NOD = 72
TAPS_D = [90, 98]


def _taps(a, side, taps, at, rest_f):
    """Кулак к груди: два коротких удара. at(f, y) — точка у груди в осях рига
    (y — насколько впереди груди); кисть касается груди, а не входит в неё."""
    h0 = fight.hand_point(a, side, rest_f)
    keys = [(rest_f, h0)]
    for t in taps:
        keys += [(t - 4, at(t - 4, -0.31)), (t, at(t, -0.25))]
    keys += [(taps[-1] + 8, at(taps[-1] + 8, -0.26)), (taps[-1] + 20, h0)]
    return fight.reach(a, side, list(range(rest_f, taps[-1] + 21)), S10.path(keys))


def build():
    env = S10.yard(F0, F1, "AB", [F0, CUT_B], seed=10080)
    Z, sc, cams = env["Z"], env["scene"], env["cams"]
    ax = S10.AXIS_X
    kneel_pt = (ax, S10.DEX_KNEEL_Y)

    knights = S10.knights_corridor(Z, F0, F1, seed=10080)
    for i, k in enumerate(knights):
        k.life(F0, F1, seed=10380 + i, amount=0.4, blinks=True)
        k.finish()

    w_turn = S10.heading(S10.WHITE_AT, kneel_pt)
    w = S10.white(frame=F0, loc=(*S10.WHITE_AT, Z), turn=w_turn)
    w.pose(F0, "idle")
    w.face(F0, brows=0, mouth=0.0)
    w.pose(T_NOD, "idle", extra={"head": (16, 0, 0)}, easing="EASE_IN_OUT")
    w.pose(T_NOD + 8, "idle", extra={"head": (-2, 0, 0)}, easing="EASE_IN_OUT")
    w.face(T_SMILE, brows="up", mouth=0.14)
    w.pose(F1, "idle", extra={"head": (2, 0, 0)})
    w.life(F0, F1, seed=10081, amount=0.25, blinks=True, gaze=False)
    w.finish()

    chef_turn = S10.heading(S10.CHEF_AT, kneel_pt)
    chef = S10.chef(frame=F0, loc=(*S10.CHEF_AT, Z), turn=chef_turn)
    onion = items.build(os.path.join(paths.FILM, "props", "onion.png"), px=0.006, grip=(8, 9),
                        obj_name="Chef_onion")
    items.hold(chef.ch, onion, "L", tilt=0)
    chef.pose(F0, "idle", extra={"arm_up.L": (-30, 0, 0), "arm_lo.L": (-60, 0, 0),
                                 "head": (10, 30, 0)})
    chef.face(F0, brows="angry", mouth=0.0)
    chef.life(F0, F1, seed=10082, amount=0.4, blinks=True, gaze=False)
    chef.finish()

    # стоит к Белому всем корпусом: Белый за ним слева (≈106° от юга), а
    # голова поворачивается только на 70° — с точки Белого была видна спина
    d_turn = S10.heading(kneel_pt, S10.WHITE_AT)
    d = S10.dex(frame=F0, loc=(*kneel_pt, Z), turn=d_turn)
    pinned = S10.badge("Badge_on_chest")
    items.attach(pinned, d.rig, "chest", *S10.BADGE_ON_CHEST)
    to_w = (S10.heading(kneel_pt, S10.WHITE_AT) - d_turn + 180) % 360 - 180
    look_w = {"head": (2, max(min(-to_w, 70), -70), 0), "chest": (0, max(min(-to_w, 60), -60) * 0.3, 0)}
    d.pose(F0, "idle", extra=look_w)
    d.face(F0, brows="up", mouth=0.2)
    d.pose(T_D_NOD, "idle", extra=look_w)
    d.pose(T_D_NOD + 7, "idle", extra=dict(look_w, head=(16, look_w["head"][1], 0)),
           easing="EASE_IN_OUT")
    d.pose(T_D_NOD + 15, "idle", extra=look_w, easing="EASE_IN_OUT")
    d.face(T_D_NOD + 10, brows="sad", mouth=0.3, lids=0.15)
    d.pose(F1, "idle", extra=look_w)
    d.life(F0, F1, seed=10083, amount=0.25, blinks=True, gaze=False)
    d.finish()

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    # кулак к груди: Белый — к сердцу (левая сторона груди), 1DEX1 — тоже,
    # рядом с гербом (он посередине)
    miss = _taps(w, "R", TAPS_W, lambda f, y: S10.local_pt(w, (0.15, y, 1.22), f), T_SMILE)
    # 1DEX1 — левым кулаком: правая рука шла бы к сердцу через всю грудь и
    # предплечьем — сквозь герб посередине
    miss = max(miss, _taps(d, "L", TAPS_D, lambda f, y: S10.local_pt(d, (0.19, y, 1.2), f),
                           T_D_NOD + 8))
    for t in TAPS_W:
        sfx.at(t, "item/armor/equip_leather3", obj=w.rig, vol=0.3, pitch=0.8)
    for t in TAPS_D:
        sfx.at(t, "item/armor/equip_leather3", obj=d.rig, vol=0.3, pitch=0.8)

    quiet.__exit__(None, None, None)

    # камеры: A — на Белого со стороны 1DEX1, B — на 1DEX1 со стороны Белого
    wp = Vector((*S10.WHITE_AT, Z))
    dp = Vector((*kneel_pt, Z))
    u = (dp - wp).normalized()
    sd = Vector((-u.y, u.x, 0))
    look.camera_move(cams["A"], [
        (F0, tuple(wp + u * 2.2 + sd * 0.35 + Vector((0, 0, 1.55))), tuple(wp + Vector((0, 0, 1.45))),
         45),
        (CUT_B - 1, tuple(wp + u * 2.0 + sd * 0.3 + Vector((0, 0, 1.55))),
         tuple(wp + Vector((0, 0, 1.45))), 48),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10084)
    look.camera_move(cams["B"], [
        (CUT_B, tuple(dp - u * 2.0 - sd * 0.35 + Vector((0, 0, 1.55))), tuple(dp + Vector((0, 0, 1.4))),
         45),
        (F1, tuple(dp - u * 1.85 - sd * 0.3 + Vector((0, 0, 1.55))), tuple(dp + Vector((0, 0, 1.4))),
         48),
    ], ease="EASE_IN_OUT", shake=0.004, seed=10085)
    print(f"S10_080 промах кулаков {miss:.3f} м")
    return dict(frames=(F0, F1))
