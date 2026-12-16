"""s9_090 · Кратер (7 с = 168 кадров). Фаза 3 «Дно».

A (1–~49): снизу, из-за спины Херобрина: высоко над полем раскрывается
   воронка, смотрит в землю. Из неё на спине вываливается 1DEX1 и летит вниз,
   руки и ноги болтаются. Херобрин провожает его взглядом.
B (~50–~96): у травы, сбоку: удар о землю — кратер, блоки травы и земли
   разлетаются твёрдыми телами, кольцо пыли и брызг, камеру трясёт.
C (~97–168): сверху с края кратера: 1DEX1 лежит на дне, пытается поднять
   голову, рука на груди. Херобрин подходит к краю и смотрит вниз.
"""

import math
import random

from mathutils import Quaternion, Vector

from mcfilm import anim, blocks, character, fight, look, particles, physics, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 168
T_SKYP = 4                   # воронка в небе раскрывается
T_OUT = 20                   # 1DEX1 вываливается
H_PORT = 19.0                # высота воронки над травой
V0 = 0.12                    # м/кадр вниз на выходе
WIDE = S9.WIDE


def _impact_frame():
    """Кадр удара о дно кратера (до setup: нужен для склеек)."""
    z0 = S9.CRATER.z + H_PORT - 0.5
    z_floor = S9.CRATER.z - 2.0 + 0.14
    n = 0
    while True:
        n += 1
        if z0 - (V0 * n + 0.5 * S9.G_F * n * n) <= z_floor:
            return T_OUT + n, z0, z_floor


def _body_checker(f0, f1):
    """→ fn(ob, f_from): насколько глубоко (м) блок ob в полёте (кадры f_from…f1,
    по его ключам) входит в коробки тел. Позы тел — уже готовые (после finish)."""
    import bpy
    import numpy as np
    from mcfilm import hitbox, tex
    sc = bpy.context.scene
    blist = hitbox.boxes(hitbox.bodies())
    parts = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        parts[f] = hitbox.frame_parts(blist)

    def check(ob, f_from):
        bb = [Vector(c) for c in ob.bound_box]
        lo = Vector((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        pts = [Vector((lo.x + (hi.x - lo.x) * u, lo.y + (hi.y - lo.y) * v, lo.z + (hi.z - lo.z) * w))
               for u in (0.0, 0.5, 1.0) for v in (0.0, 0.5, 1.0) for w in (0.0, 0.5, 1.0)]
        loc = {fc.array_index: fc for fc in tex.fcurves(ob) if fc.data_path == "location"}
        rot = {fc.array_index: fc for fc in tex.fcurves(ob)
               if fc.data_path == "rotation_quaternion"}
        worst = 0.0
        for f in range(max(f_from, f0), f1 + 1):
            p = Vector([loc[k].evaluate(f) for k in range(3)])
            q = Quaternion([rot[k].evaluate(f) for k in range(4)]).normalized()
            R = q.to_matrix()
            pw = np.array([tuple(p + R @ v) for v in pts])[None]
            d, _who = hitbox.depth(pw, parts[f])
            worst = max(worst, float(d.max()))
        return worst
    return check


T_IMP, Z0, Z_FLOOR = _impact_frame()
CUT_B = T_IMP - 3
CUT_C = T_IMP + 46


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=99000, thunder=(140,),
                               crater=True)
    S9.ground_axe("AxeGround")              # топор лежит, где упал (s9_050)
    cr = Vector(S9.CRATER)
    hb0 = Vector(S9.HB80)
    to_hb = (hb0 - cr).xy.to_3d().normalized()
    perp = Vector((-to_hb.y, to_hb.x, 0.0))
    floor_c = Vector((cr.x, cr.y, cr.z - 2.0))
    skyp = cr + Vector((0, 0, H_PORT))
    t_f = S9.heading(cr, hb0)               # ногами к Херобрину, голова — от него

    # ================= 1DEX1: падение и удар =================
    root_h = cr + to_hb * 0.9                # ноги; центр тела — над центром кратера
    a = S7.dex(frame=F0, loc=tuple(root_h + Vector((0, 0, Z0 - cr.z))), turn=t_f)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    a.free(F0, F1)
    FALL = fight._add(anim.POSES["stand"], {
        "head": (24, 0, 0), "chest": (14, 0, 0),
        "arm_up.R": (-120, 0, 34), "arm_lo.R": (-30, 0, 0),
        "arm_up.L": (-104, 0, -40), "arm_lo.L": (-40, 0, 0),
        "leg_up.R": (-56, 0, 0), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (-24, 0, 0), "leg_lo.L": (30, 0, 0)})
    FLAIL = fight._add(FALL, {"arm_up.R": (30, 0, 20), "arm_up.L": (-30, 0, -10),
                              "leg_up.R": (30, 0, 0), "leg_up.L": (-26, 0, 0),
                              "head": (-14, 0, 0)})
    a.pose(F0, FALL)
    for k, f in enumerate(range(T_OUT, T_IMP - 2, 6)):
        a.pose(f, FLAIL if k % 2 else FALL, easing="EASE_IN_OUT")
    # о землю: всё раскинуто, потом обмяк
    SPLAT = fight._add(anim.POSES["stand"], {
        "head": (-10, 0, 0), "arm_up.R": (-20, 0, 70), "arm_lo.R": (-10, 0, 0),
        "arm_up.L": (-24, 0, -64), "arm_lo.L": (-16, 0, 0),
        "leg_up.R": (-14, 0, -14), "leg_lo.R": (10, 0, 0),
        "leg_up.L": (-6, 0, 18), "leg_lo.L": (6, 0, 0)})
    LIE = fight._add(SPLAT, {"head": (4, -20, 0), "arm_up.R": (10, 0, -20),
                             "arm_up.L": (8, 0, 10), "leg_up.R": (-20, 0, 0),
                             "leg_lo.R": (30, 0, 0)})
    a.pose(T_IMP - 1, FALL)
    a.pose(T_IMP + 1, SPLAT, easing="EASE_OUT")
    a.pose(T_IMP + 14, LIE, easing="EASE_IN_OUT")
    # пытается поднять голову, рука — на грудь
    t_head = CUT_C + 18
    UPHEAD = fight._add(LIE, {"head": (34, -6, 0), "chest": (10, 0, 0),
                              "arm_up.L": (-50, 0, 30), "arm_lo.L": (-100, 0, 0)})
    a.pose(t_head, UPHEAD, easing="EASE_IN_OUT")
    a.pose(t_head + 20, fight._add(UPHEAD, {"head": (22, 4, 0)}), easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LIE, {"head": (14, -10, 0), "arm_up.L": (-46, 0, 30),
                                "arm_lo.L": (-96, 0, 0)}), easing="EASE_IN_OUT")
    a.place(F0, tuple(root_h + Vector((0, 0, Z0 - cr.z))), turn=t_f)
    for k in range(0, T_IMP - T_OUT + 1):
        z = Z0 - (V0 * k + 0.5 * S9.G_F * k * k)
        z = max(z, Z_FLOOR)
        # кружит вокруг вертикали — медленно
        tw = 28.0 * math.sin(0.11 * k)
        p = Vector((root_h.x, root_h.y, z))
        a.place(T_OUT + k, tuple(p), turn=t_f + tw, interp="LINEAR")
    p_bed = Vector((root_h.x, root_h.y, Z_FLOOR))
    a.place(T_IMP + 3, tuple(p_bed + Vector((0, 0, 0.32))), turn=t_f + 6.0)
    a.place(T_IMP + 7, tuple(p_bed), turn=t_f + 4.0)
    a.tilt(F0, -90.0, 0.0)
    a.tilt(T_IMP + 3, -86.0, 6.0)
    a.tilt(T_IMP + 7, -90.0, 0.0)
    S5.hide_from(a, F0)
    S5.show_from(a, T_OUT)
    a.face(F0, brows="up", mouth=0.5, lids=0.0)
    a.face(T_IMP, brows="sad", mouth=0.8, lids=1.0)
    a.face(T_IMP + 16, brows="sad", mouth=0.3, lids=0.7)
    a.face(t_head, brows="angry", mouth=0.4, lids=0.45)
    a.face(F1, brows="sad", mouth=0.2, lids=0.55)
    a.life(T_IMP + 10, F1, seed=99010, amount=0.25, gaze=False)
    character.damage("1DEX1", [(F0, 2)], seed=95012)
    sfx.at(T_IMP, "random/explode", pos=tuple(cr), vol=0.8, pitch=0.8)
    sfx.at(T_IMP, "damage/fallbig", obj=a.rig, vol=1.0)
    sfx.at(T_IMP + 1, "damage/hit3", obj=a.rig, vol=0.7, pitch=0.8)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(hb0), turn=S9.heading(hb0, S9.GPORT))
    t_gp = S9.heading(hb0, S9.GPORT)
    t_cr = S9.near(S9.heading(hb0, cr), t_gp)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    hb.place(F0, tuple(hb0), turn=t_gp)
    hb.pose(F0, fight._add(HB_LOW, {"head": (-42, 2, 0), "chest": (-8, 0, 0)}))
    # оборачивается на свет воронки и провожает падение взглядом
    hb.place(T_SKYP + 4, tuple(hb0), turn=t_gp)
    hb.place(T_SKYP + 16, tuple(hb0), turn=t_cr)
    sfx.mark(hb.rig, T_SKYP + 8, "step")
    hb.pose(T_SKYP + 16, fight._add(HB_LOW, {"head": (-50, 0, 0), "chest": (-16, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(T_OUT + 10, fight._add(HB_LOW, {"head": (-40, 0, 0), "chest": (-12, 0, 0)}),
            easing="EASE_IN")
    hb.pose(T_IMP, fight._add(HB_LOW, {"head": (16, 0, 0), "chest": (6, 0, 0)}),
            easing="EASE_IN")
    hb.pose(T_IMP + 6, fight._add(HB_LOW, {"head": (12, 0, 0), "chest": (4, 0, 0),
                                           "arm_up.L": (-30, 0, 30)}), easing="EASE_OUT")
    hb.pose(T_IMP + 20, fight._add(HB_LOW, {"head": (20, 0, 0)}), easing="EASE_IN_OUT")
    # к краю кратера: пара шагов, смотрит вниз
    rim = S9.ground(cr + to_hb * (S9.CR_R2 + 0.45))
    f_w = hb.walk(CUT_C + 24, [tuple(hb0), tuple(rim)], speed=1.3, hold_item=True)
    hb.pose(f_w + 4, fight._add(HB_LOW, {"head": (38, 0, 0), "chest": (14, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_LOW, {"head": (40, 4, 0), "chest": (16, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.15, mouth=0.0)
    hb.face(T_IMP + 8, brows="angry", lids=0.35, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=44.0, start=44.0, dur=1)
    hb.life(F0, F1, seed=99012, amount=0.05, blinks=False, gaze=False)

    hb.finish()
    a.finish(ground=False)
    # лёжа: голова на земле, а не в ней (корпус чуть наклонён от ног)
    up, ang = a.lie_contact(F0, F1)
    print(f"S9_090 лёжа: подъём {up * 100:.1f} см, наклон корпуса {ang:.1f}°")

    # ================= воронка в небе =================
    S5.portal("SkyVortex", tuple(skyp), 0.0, T_SKYP, f_close=T_OUT + 10, radius=1.6, depth=1.8,
              spin=0.55, seed=99013, pitch=90.0, light=2500.0)
    particles.burst("DexOut", tuple(skyp - Vector((0, 0, 0.4))), T_OUT, kind="portal",
                    count=24, speed=(1.0, 3.0), life=(14, 24), size=(0.12, 0.05),
                    gravity=0.0, camera=view, seed=99014, radius=0.8)
    sfx.at(T_OUT, "portal/travel", pos=tuple(skyp), vol=0.5, pitch=1.2, dur=1.2)

    # ================= кратер: блоки разлетаются =================
    rnd = random.Random(99020)
    off_b = -perp * 9.5 - to_hb * 1.8
    to_camB = off_b.normalized()
    cells = S9.crater_cells()
    n_snd = 0
    n_retry, worst_in = 0, 0.0
    _block_in_body = _body_checker(T_IMP, F1)
    for i, (x, y, z, top) in enumerate(cells):
        ob = blocks.prop(f"CraterB{i:02d}", "grass_block" if top else "dirt")
        c = Vector((x + 0.5, y + 0.5, z + 0.5))
        ob.location = c
        d = (c - cr).xy.to_3d()
        r = d.length
        d = d.normalized() if r > 0.05 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()
        # к Херобрину не лететь: увести вбок
        if d.dot(to_hb) > 0.45:
            s = 1.0 if d.dot(perp) >= 0 else -1.0
            d = (d - to_hb * 0.9 + perp * s * 0.9).normalized()
        # и не в объектив камеры B
        if d.dot(to_camB) > 0.55:
            side_b = Vector((-to_camB.y, to_camB.x, 0.0))
            s = 1.0 if d.dot(side_b) >= 0 else -1.0
            d = (d - to_camB * 0.9 + side_b * s * 1.0).normalized()
        deep = not top
        sp = rnd.uniform(3.2, 5.5) * (1.15 - 0.25 * min(r, 2.7) / 2.7)
        up = rnd.uniform(5.0, 8.5) * (1.1 if not deep else 0.85)
        v0 = d * sp + Vector((0, 0, up))
        w0 = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() \
            * rnd.uniform(3.0, 8.0)
        f_go = T_IMP + (0 if r < S9.CR_R1 else 1)
        snd = "dig/wet_grass" if n_snd < 10 and rnd.random() < 0.45 else None
        n_snd += 1 if snd else 0
        # обломки не падают обратно в тела (физика блоков знает только мир):
        # полёт проверяется по коробкам тел, при входе — бросок сильнее наружу
        for k_try in range(8):
            ob.animation_data_clear()
            physics.simulate(ob, f_go, c, Quaternion(), v0, w0, sound=None, seed=99021 + i)
            hit = _block_in_body(ob, f_go + 2)
            if hit <= 0.02:
                break
            n_retry += 1
            v0 = Vector((v0.x * 1.3, v0.y * 1.3, v0.z * 1.08))
            w0 = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() \
                * rnd.uniform(3.0, 8.0)
        worst_in = max(worst_in, hit)
        if snd:                                    # тот же полёт, теперь со звуком ударов
            ob.animation_data_clear()
            physics.simulate(ob, f_go, c, Quaternion(), v0, w0, sound=snd, vol=0.6,
                             seed=99021 + i)
    print(f"S9_090 кратер {tuple(round(v, 2) for v in cr)}: блоков {len(cells)}, "
          f"удар в кадре {T_IMP}; обломки в телах: перебросов {n_retry}, "
          f"худший вход {worst_in * 100:.1f} см")
    # пыль, брызги, мелкие комья
    particles.dust("ImpactRing", (cr.x, cr.y, cr.z + 0.1), T_IMP, count=44, radius=1.6,
                   speed=(4.0, 9.0), up=(0.3, 1.6), life=(40, 80), size=(0.45, 0.95),
                   color=(0.5, 0.48, 0.45), camera=view, seed=99030)
    particles.dust("ImpactPuff", (floor_c.x, floor_c.y, floor_c.z + 0.2), T_IMP + 1, count=24,
                   radius=0.6, speed=(1.5, 3.5), up=(1.5, 3.5), life=(50, 90),
                   size=(0.5, 1.1), color=(0.45, 0.42, 0.4), camera=view, seed=99031)
    S9.splash("ImpactSplash", cr + to_hb * 2.9, T_IMP + 1, count=30, size=(0.14, 0.34),
              seed=99032, view=view)
    particles.pebbles("ImpactClods", tuple(floor_c + Vector((0, 0, 0.3))), T_IMP,
                      textures=("dirt", "grass_block_top"), count=22, speed=(3.0, 7.0), up=1.4,
                      size=(0.08, 0.18), seed=99033)

    # ================= камеры =================
    cA = S9.ground(hb0 + (hb0 - cr).xy.to_3d().normalized() * 3.0 + perp * 0.8) \
        + Vector((0, 0, 0.5))
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(cr + Vector((0, 0, 9.5))), 16),
        (CUT_B - 1, tuple(cA + Vector((0, 0, 0.1))), tuple(cr + Vector((0, 0, 7.0))), 17),
    ], shake=0.015, seed=99040, ease="AUTO")
    cB = S9.ground(cr + off_b) + Vector((0, 0, 2.0))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(cr + Vector((0, 0, 1.2))), 24),
        (CUT_C - 1, tuple(cB + (cr - cB).normalized() * 0.6), tuple(cr + Vector((0, 0, 0.5))), 26),
    ], shake=0.015, seed=99041, ease="AUTO")
    S5.jolt(cams["B"], T_IMP, amp=0.22, dur=20, seed=99042)
    # C: высоко с края кратера, сверху вниз: 1DEX1 на дне, потом над краем
    # появляется Херобрин. Сторона — где после удара не легли вылетевшие блоки
    # (подобрано лучами к его груди: с прежней точки напротив Херобрина его
    # закрывали CraterB)
    az_c = math.radians(170.0)
    cC = floor_c + Vector((math.cos(az_c) * 4.0, math.sin(az_c) * 4.0, 0.0)) \
        + Vector((0, 0, 0.5 + 4.3))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(floor_c + Vector((0, 0, 0.3)) + to_hb * 0.3), 32),
        (CUT_C + 30, tuple(cC + Vector((0, 0, -0.1))),
         tuple(floor_c + Vector((0, 0, 0.35)) + to_hb * 0.4), 32),
        (F1, tuple(cC + Vector((0, 0, -0.25)) + to_hb * 0.2),
         tuple(floor_c.lerp(rim + Vector((0, 0, 1.5)), 0.55)), 25),
    ], shake=0.01, seed=99043, ease="AUTO")
    _ = env
    return dict(frames=(F0, F1))
