"""s9_100 · За горло (7 с = 168 кадров). Фаза 3 «Дно».

A (1–49): сбоку от кратера: Херобрин на краю протягивает ладонь — перед ним
   встаёт воронка, а под 1DEX1 на дне раскрывается вторая. Он поднимает
   голову, видит свет — и проваливается сквозь дно.
B (50–103): вплотную: 1DEX1 вылетает из воронки прямо в руку Херобрина —
   тот держит его за горло на весу. 1DEX1 цепляется за запястье, ноги
   болтаются. Удар головой в лицо в упор: кровь, скин — 3-й уровень.
C (104–168): широко: Херобрин швыряет его через кратер. 1DEX1 летит,
   падает на спину в мокрую траву, проезжает и замирает.
"""

import math

from mathutils import Vector

from mcfilm import anim, blood, character, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 168
CUT_B, CUT_C = 50, 104
T_PALM = 10                  # ладонь вперёд
T_P1, T_P2 = 14, 16          # воронки: перед Херобрином / на дне под 1DEX1
T_SINK = (34, 42)            # проваливается
T_OUT = 54                   # вылетает из воронки — в руку
T_PUNCH = 84                 # удар лбом в лицо
T_THROW = 112                # бросок
N_FLY = 24                   # кадров полёта
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=100000, crater=True,
                               thunder=(30,))
    S9.ground_axe("AxeGround")              # топор лежит, где упал (s9_050)
    cr = Vector(S9.CRATER)
    rim = Vector(S9.RIM)
    fwd = (cr - rim).xy.to_3d().normalized()          # Херобрин смотрит в кратер
    left = Vector((-fwd.y, fwd.x, 0.0))               # его левая рука
    floor_c = Vector((cr.x, cr.y, cr.z - 2.0))
    t_h = S9.heading(rim, cr)
    to_hb = -fwd

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(cr + to_hb * 0.9), turn=S9.heading(cr, rim))
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    a.free(F0, F1)
    # лежит на дне, как в конце s9_090
    SPLAT = fight._add(anim.POSES["stand"], {
        "head": (-10, 0, 0), "arm_up.R": (-20, 0, 70), "arm_lo.R": (-10, 0, 0),
        "arm_up.L": (-24, 0, -64), "arm_lo.L": (-16, 0, 0),
        "leg_up.R": (-14, 0, -14), "leg_lo.R": (10, 0, 0),
        "leg_up.L": (-6, 0, 18), "leg_lo.L": (6, 0, 0)})
    LIE = fight._add(SPLAT, {"head": (4, -20, 0), "arm_up.R": (10, 0, -48),
                             "arm_up.L": (8, 0, 10), "leg_up.R": (-20, 0, 0),
                             "leg_lo.R": (30, 0, 0)})
    LIE_HEAD = fight._add(LIE, {"head": (14, -10, 0), "arm_up.L": (-46, 0, 30),
                                "arm_lo.L": (-96, 0, 0)})
    a.pose(F0, LIE_HEAD)
    # свет под ним: поднимает голову, руками — в землю
    a.pose(T_P2 + 8, fight._add(LIE, {"head": (36, 10, 0), "chest": (12, 0, 0),
                                      "arm_up.R": (20, 0, -40), "arm_up.L": (20, 0, 40)}),
           easing="EASE_IN_OUT")
    a.pose(T_SINK[0], fight._add(LIE, {"head": (30, -6, 0), "chest": (16, 0, 0),
                                       "arm_up.R": (-40, 0, 60), "arm_up.L": (-50, 0, -60)}),
           easing="EASE_IN_OUT")
    z_floor = floor_c.z + 0.14
    p_bed = Vector((cr.x, cr.y, z_floor)) + to_hb * 0.9
    t_bed = S9.heading(cr, rim)
    a.place(F0, tuple(p_bed), turn=t_bed + 4.0)
    a.tilt(F0, -90.0, 0.0)
    a.place(T_SINK[0], tuple(p_bed), turn=t_bed + 4.0)
    a.place(T_SINK[1], tuple(p_bed - Vector((0, 0, 1.2))), turn=t_bed + 4.0, interp="LINEAR")
    S5.hide_from(a, T_SINK[1])
    # из воронки — в руку: стоит лицом к Херобрину, ноги над краем кратера
    # на вытянутой руке и на весу: перед его левым плечом, 0,65 м от края,
    # ноги на 0,2 м выше (точка s9_common.throat_hold — 0,5 м: головы
    # сходились на 22 см; дальше 0,65 м рука до горла не достаёт)
    p_hold = S9.throat_hold() + fwd * 0.15 + Vector((0, 0, 0.12))
    # к удару — рывком к себе, прямо перед собой (лоб в лицо), и обратно
    # на вытянутую руку
    p_punch = Vector((rim.x, rim.y, rim.z + 0.1)) + fwd * 0.9
    S5.show_from(a, T_OUT)
    t_d = S9.heading(p_hold, rim)
    t_p = S9.near(S9.heading(p_punch, rim), t_d)
    a.place(T_OUT - 1, tuple(p_hold + fwd * 0.5 + Vector((0, 0, 0.1))), turn=t_d)
    a.tilt(T_OUT - 1, 0.0, 0.0)
    a.place(T_OUT + 3, tuple(p_hold), turn=t_d)
    # болтается: чуть покачивается вперёд-назад
    for f in range(T_OUT + 6, T_THROW, 6):
        if T_PUNCH - 10 <= f <= T_PUNCH + 10:
            continue
        s = math.sin(0.4 * (f - T_OUT))
        a.place(f, tuple(p_hold + fwd * 0.03 * s + Vector((0, 0, 0.015 * s))), turn=t_d + 3 * s)
    a.place(T_PUNCH - 8, tuple(p_hold), turn=t_d)
    a.place(T_PUNCH - 1, tuple(p_punch), turn=t_p)
    a.place(T_PUNCH + 3, tuple(p_punch.lerp(p_hold, 0.4) + fwd * 0.06), turn=t_p + 8)
    a.place(T_PUNCH + 10, tuple(p_hold), turn=t_d)
    HANG = fight._add(anim.POSES["stand"], {
        "head": (-24, 0, 0), "chest": (-4, 0, 0),
        "arm_up.R": (-110, 0, -24), "arm_lo.R": (-70, 0, 0),
        "arm_up.L": (-110, 0, 24), "arm_lo.L": (-70, 0, 0),
        "leg_up.R": (-10, 0, 0), "leg_lo.R": (24, 0, 0), "leg_up.L": (8, 0, 0),
        "leg_lo.L": (14, 0, 0)})
    KICK1 = fight._add(HANG, {"leg_up.R": (-26, 0, 0), "leg_lo.R": (40, 0, 0),
                              "leg_up.L": (16, 0, 0), "leg_lo.L": (6, 0, 0)})
    KICK2 = fight._add(HANG, {"leg_up.R": (14, 0, 0), "leg_lo.R": (10, 0, 0),
                              "leg_up.L": (-24, 0, 0), "leg_lo.L": (36, 0, 0)})
    a.pose(T_OUT, fight._add(HANG, {"head": (-10, 0, 0), "arm_up.R": (60, 0, 0),
                                    "arm_up.L": (60, 0, 0)}))
    a.pose(T_OUT + 4, HANG, easing="EASE_OUT")
    for k, f in enumerate(range(T_OUT + 9, T_PUNCH - 2, 7)):
        a.pose(f, KICK1 if k % 2 == 0 else KICK2, easing="EASE_IN_OUT")
    # удар в лицо: голова назад, руки слабеют
    a.pose(T_PUNCH, KICK2)
    a.pose(T_PUNCH + 2, fight._add(HANG, fight._add(fight.REACT["head"],
                                                    {"head": (-26, 22, 0)})), easing="EASE_OUT")
    # обмяк: голова запрокинута (держат за горло — вперёд ей некуда: там кулак)
    # руки повисли вдоль тела (вперёд — там рука Херобрина)
    LIMP = fight._add(HANG, {"head": (-4, 12, 0), "arm_up.R": (116, 0, 18),
                             "arm_up.L": (114, 0, -18), "arm_lo.R": (60, 0, 0),
                             "arm_lo.L": (62, 0, 0), "leg_up.R": (6, 0, 0)})
    a.pose(T_PUNCH + 12, LIMP, easing="EASE_IN_OUT")
    a.pose(T_THROW - 6, fight._add(LIMP, {"head": (-4, 6, 0)}), easing="EASE_IN_OUT")
    # бросок: летит спиной вперёд, кувырок назад и плашмя на спину
    p_rel = Vector(p_hold)
    # куда упадёт — как у следующих шотов (s9_110…): точка из s9_common
    land, rest, tdir = S9.LIE_LAND, S9.LIE_REST, S9.LIE_DIR
    t_fly = S9.LIE_TURN                      # лицом к Херобрину
    z_land = land.z + 0.14
    vz = (z_land - p_rel.z + 0.5 * S9.G_F * N_FLY * N_FLY) / N_FLY
    a.place(T_THROW, tuple(p_rel), turn=t_d)
    for k in range(1, N_FLY + 1):
        u = k / N_FLY
        p = p_rel.lerp(Vector((land.x, land.y, 0.0)), u)
        p.z = p_rel.z + vz * k - 0.5 * S9.G_F * k * k
        a.place(T_THROW + k, tuple(p), turn=t_d + (S9.near(t_fly, t_d) - t_d) * min(1.0, u * 2),
                interp="LINEAR")
    t_land = T_THROW + N_FLY
    a.tilt(T_THROW, 0.0, 0.0)
    a.tilt(T_THROW + 8, -70.0, 0.0)
    a.tilt(t_land - 2, -96.0, 0.0)
    a.tilt(t_land + 3, -90.0, 0.0)
    rest_p = Vector((rest.x, rest.y, rest.z + 0.14))
    a.place(t_land + 3, tuple(Vector((land.x, land.y, z_land)).lerp(rest_p, 0.55) +
                              Vector((0, 0, 0.12))), turn=t_fly)
    a.place(t_land + 12, tuple(rest_p), turn=t_fly)
    FLY = fight._add(anim.POSES["stand"], {
        "head": (20, 0, 0), "chest": (16, 0, 0), "arm_up.R": (-120, 0, 30),
        "arm_lo.R": (-30, 0, 0), "arm_up.L": (-110, 0, -30), "arm_lo.L": (-30, 0, 0),
        "leg_up.R": (-60, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-40, 0, 0),
        "leg_lo.L": (40, 0, 0)})
    a.pose(T_THROW + 4, FLY, easing="EASE_OUT")
    a.pose(t_land, fight._add(FLY, {"arm_up.R": (60, 0, 20), "arm_up.L": (60, 0, -20)}),
           easing="EASE_IN_OUT")
    a.pose(t_land + 2, SPLAT, easing="EASE_OUT")
    a.pose(t_land + 16, LIE, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LIE, {"head": (6, 18, 0)}), easing="EASE_IN_OUT")
    a.face(F0, brows="sad", mouth=0.2, lids=0.55)
    a.face(T_P2 + 8, brows="up", mouth=0.5, lids=0.0)
    a.face(T_OUT + 2, brows="sad", mouth=0.9, lids=0.3)
    a.face(T_PUNCH + 1, brows="sad", mouth=0.6, lids=1.0)
    a.face(T_PUNCH + 14, brows="sad", mouth=0.3, lids=0.75)
    a.face(t_land + 1, brows="sad", mouth=0.8, lids=1.0)
    a.face(F1, brows="sad", mouth=0.2, lids=0.7)
    a.life(F0, F1, seed=100010, amount=0.15, gaze=False)
    character.damage("1DEX1", [(F0, 2), (T_PUNCH + 1, 3)], seed=95012)
    sfx.at(T_OUT + 3, "damage/hit2", obj=a.rig, vol=0.8, pitch=0.9)
    sfx.at(t_land, "damage/fallbig", obj=a.rig, vol=1.0)
    sfx.at(t_land + 3, "dig/wet_grass", obj=a.rig, vol=1.0, pitch=0.8)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(rim), turn=t_h)
    hb.place(F0, tuple(rim), turn=t_h)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    hb.pose(F0, fight._add(HB_LOW, {"head": (40, 4, 0), "chest": (16, 0, 0)}))
    PALM = fight._add(HB_LOW, {"arm_up.L": (-96, 0, -4), "arm_lo.L": (-4, 0, 0),
                               "head": (24, 0, 0), "chest": (8, 0, 0)})
    hb.pose(T_PALM, PALM, easing="EASE_OUT")
    hb.pose(T_SINK[1], fight._add(PALM, {"head": (6, 0, 0)}), easing="EASE_IN_OUT")
    # держит за горло, приподнимая
    GRIP = fight._add(HB_LOW, {"arm_up.L": (-104, 0, -4), "arm_lo.L": (-6, 0, 0),
                               "head": (-6, 0, 0), "chest": (-4, 0, 0)})
    hb.pose(T_OUT + 3, GRIP, easing="EASE_OUT")
    hb.pose(T_PUNCH - 12, GRIP, easing="EASE_IN_OUT")
    # удар в упор — головой: откинулся — и лбом в лицо. Меч всё это время в
    # опущенной руке клинком назад (удар кулаком с мечом на 0,75 м проносил
    # клинок сквозь обе головы)
    COCK = fight._add(GRIP, {"chest": (-12, 8, 0), "head": (-22, -4, 0)})
    STRIKE = fight._add(GRIP, {"chest": (18, -4, 0), "head": (24, 0, 0)})
    hb.pose(T_PUNCH - 6, COCK, easing="EASE_IN_OUT")
    hb.pose(T_PUNCH, STRIKE, easing="EASE_IN")
    hb.pose(T_PUNCH + 10, fight._add(GRIP, {"chest": (4, -6, 0)}), easing="EASE_IN_OUT")
    # клинок в опущенной руке — назад-вниз, мимо 1DEX1 (без переворота
    # опущенная рука держит его остриём вперёд-вверх — в 1DEX1)
    hb.rig["grip_pref_R"] = [float(F0), 0.0, float(T_PUNCH - 8), -150.0, float(T_PUNCH + 14),
                             -150.0, float(T_PUNCH + 22), 0.0]
    # бросок: рука назад-вниз, корпус разворот — и вверх-вперёд
    HEAVE0 = fight._add(HB_LOW, {"arm_up.L": (-40, 0, -30), "arm_lo.L": (-20, 0, 0),
                                 "chest": (-2, 10, 0), "head": (-4, -6, 0), "drop": 0.5})
    HEAVE1 = fight._add(HB_LOW, {"arm_up.L": (-150, 0, 20), "arm_lo.L": (-6, 0, 0),
                                 "chest": (-12, -30, 0), "head": (-14, 10, 0)})
    hb.pose(T_THROW - 7, HEAVE0, easing="EASE_IN_OUT")
    hb.pose(T_THROW, HEAVE1, easing="EASE_IN")
    hb.pose(T_THROW + 14, fight._add(HB_LOW, {"head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_LOW, {"head": (2, 6, 0)}), easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.35, mouth=0.0)
    hb.face(T_OUT + 4, brows="angry", lids=0.15, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=40.0, start=40.0, dur=1)
    V.eyes_glow(hb.ch, T_PALM, strength=56.0, start=40.0, dur=4)
    hb.life(F0, F1, seed=100012, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_PUNCH, "entity/player/attack/strong", obj=hb.rig, vol=1.0)
    sfx.at(T_PUNCH, "damage/hit3", obj=a.rig, vol=1.0)
    sfx.at(T_PUNCH + 1, "entity/player/attack/crit", obj=a.rig, vol=0.7)
    sfx.at(T_THROW - 2, "entity/player/attack/sweep", obj=hb.rig, vol=0.6, pitch=0.6)

    hb.finish()
    a.finish(ground=False)
    # лёжа: голова на земле, а не в ней (корпус чуть наклонён от ног)
    up, ang = a.lie_contact(F0, F1)
    print(f"S9_100 лёжа: подъём {up * 100:.1f} см, наклон корпуса {ang:.1f}°")

    # проваливается в воронку на дне: тело не уходит в землю, а уменьшается
    # к её центру (низ тела — не глубже диска; как в s9_150/160/170)
    import bpy
    import numpy as np
    from mcfilm import hitbox
    sc = bpy.context.scene
    p_sink = Vector((cr.x, cr.y, floor_c.z + 0.03))
    lead = 0.05
    dex_boxes = [b for b in hitbox.boxes(hitbox.bodies()) if b[0] is a.rig]
    shrink = {}
    for gg in range(T_SINK[0], T_SINK[1]):
        sc.frame_set(gg)
        z_low = 1e9
        for _rn, _part, inv, lo, hi in hitbox.frame_parts(dex_boxes):
            m = np.linalg.inv(inv)
            for cx in (lo[0], hi[0]):
                for cy in (lo[1], hi[1]):
                    for cz in (lo[2], hi[2]):
                        z_low = min(z_low, float((m @ np.array((cx, cy, cz, 1.0)))[2]))
        dz = p_sink.z - z_low
        if dz > lead:
            shrink[gg] = max(0.03, lead / dz)
    if shrink:
        # через delta-каналы: кривая положения не трогается (её сглаживание
        # по всей длине иначе сдвигает его и после провала)
        f_a = min(shrink) - 1
        a.rig.delta_location = (0.0, 0.0, 0.0)
        a.rig.delta_scale = (1.0, 1.0, 1.0)
        for f_k in (f_a, T_OUT - 1):                  # T_OUT − 1 — уже скрыт
            a.rig.keyframe_insert("delta_location", frame=f_k)
            a.rig.keyframe_insert("delta_scale", frame=f_k)
        for gg, s_ in sorted(shrink.items()):
            sc.frame_set(gg)
            loc = Vector(a.rig.location)
            a.rig.delta_location = (p_sink - loc) * (1.0 - s_)
            a.rig.keyframe_insert("delta_location", frame=gg)
            a.rig.delta_scale = (s_, s_, s_)
            a.rig.keyframe_insert("delta_scale", frame=gg)
    print("S9_100 в воронку: масштаб " + " ".join(f"{k}:{v:.2f}" for k, v in sorted(shrink.items())))

    # лоб — ровно в лицо: Херобрин подаётся вперёд на недостающее (до того,
    # как кисть ставится на горло — она поедет вместе с ним)
    import bpy
    from mcfilm import hitbox
    from shots import s9_186 as P186
    sc = bpy.context.scene
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())

    def head_c(rig, f):
        sc.frame_set(f)
        return rig.matrix_world @ rig.pose.bones["head"].matrix @ Vector((0, 0.25, 0))
    d_hh = head_c(a.rig, T_PUNCH) - head_c(hb.rig, T_PUNCH)
    d_hh.z = 0.0
    d_n = d_hh.normalized()
    lunge = d_hh.length - 0.51
    if abs(lunge) > 0.005:
        P186.shift_from(hb, d_n * lunge, T_PUNCH - 3, T_PUNCH, back=(T_PUNCH + 2, T_PUNCH + 9))
    for _ in range(4):
        sc.frame_set(T_PUNCH)
        o = P186.depth(hb, ("head",), a)
        if o <= 0.012:
            break
        P186.shift_from(hb, -d_n * (o - 0.006), T_PUNCH - 3, T_PUNCH,
                        back=(T_PUNCH + 2, T_PUNCH + 9))
        lunge -= o - 0.006
    print(f"S9_100 удар головой: Херобрин подался на {lunge:.3f} м, лоб в лице {o * 100:.1f} см")

    # кисть Херобрина — на горле (после finish)
    def throat(f):
        sc_ = __import__("bpy").context.scene
        sc_.frame_set(f)
        rig = a.rig
        nb = rig.pose.bones["chest"]
        m = rig.matrix_world @ nb.matrix
        p_neck = m @ Vector((0.0, nb.length, 0.0))
        up_c = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
        fw_c = (rig.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        # кулак под подбородком: перед грудью (туловище 4 px, кулак 4 px),
        # верх кулака — под нижней гранью головы
        return p_neck + fw_c * 0.27 - up_c * 0.14
    frames = list(range(T_OUT + 2, T_THROW + 1))

    def throat_c(f):
        p0 = throat(f)
        rig = a.rig
        fw_c = (rig.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        sd = (rig.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        return [p0 + fw_c * dfw + Vector((0, 0, -ddn)) + sd * dsd
                for dfw in (0.0, 0.04, 0.08, 0.12, 0.16, 0.2) for ddn in (0.0, 0.04, 0.08)
                for dsd in (-0.05, 0.0, 0.05)]
    miss, dth, _ = fight.reach_clear(hb, "L", frames, throat_c, [a])
    print(f"S9_100 кисть Херобрина у горла: промах {miss:.3f} м, в 1DEX1 {dth * 100:.1f} см")
    # после удара его грудь подаётся вперёд, на предплечье: тут кисть может
    # чуть сползти с горла — лишь бы рука не входила в грудь
    def throat_w(f):
        p0 = throat(f)
        rig = a.rig
        fw_c = (rig.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        sd = (rig.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        return [p0 + fw_c * dfw + Vector((0, 0, -ddn)) + sd * dsd
                for dfw in (0.0, 0.06, 0.12, 0.18, 0.24, 0.3) for ddn in (0.0, 0.06, 0.12, 0.18)
                for dsd in (-0.08, 0.0, 0.08)]
    f_kb = list(range(T_PUNCH + 4, T_PUNCH + 11))
    miss2, dth2, _ = fight.reach_clear(hb, "L", f_kb, throat_w, [a], w_miss=0.8)
    print(f"S9_100 после удара кисть у горла: промах {miss2:.3f} м, в 1DEX1 {dth2 * 100:.1f} см")

    # руки 1DEX1 — на его предплечье: точки вокруг предплечья (кулак 4 px —
    # в 0,27 м от оси), из них — где рука 1DEX1 не входит в Херобрина
    def ring(f):
        sc_ = __import__("bpy").context.scene
        sc_.frame_set(f)
        rig = hb.rig
        p_lo = rig.matrix_world @ rig.pose.bones["arm_lo.L"].head
        p_hd = rig.matrix_world @ rig.pose.bones["hand.L"].head
        ax = (p_hd - p_lo).normalized()
        u = ax.orthogonal().normalized()
        w = ax.cross(u)
        out = []
        for t in (0.35, 0.55, 0.75, 0.95):
            for k in range(16):
                ang = 2 * math.pi * k / 16
                for r in (0.285, 0.32):
                    out.append(p_lo.lerp(p_hd, t) + (u * math.cos(ang) + w * math.sin(ang)) * r)
        return out
    # после удара руки обмякли — висят вдоль тела, мимо его руки
    def hang(side):
        def fn(f):
            sc_ = __import__("bpy").context.scene
            sc_.frame_set(f)
            rig = a.rig
            m3 = rig.matrix_world.to_3x3()
            sh = rig.matrix_world @ rig.pose.bones[f"arm_up.{side}"].head
            dn, fw_, sd = (m3 @ Vector((0, 0, -1))).normalized(), \
                (m3 @ Vector((0, -1, 0))).normalized(), (m3 @ Vector((1, 0, 0))).normalized()
            out_ = 1.0 if side == "L" else -1.0
            return [sh + dn * 0.5 + fw_ * df + sd * out_ * ds
                    for df in (-0.12, -0.04, 0.04, 0.12) for ds in (0.0, 0.08, 0.16)]
        return fn
    T_HOLD = T_PUNCH + 4                 # ещё держится за руку, голова откинута
    f_grip = list(range(T_OUT + 1, T_HOLD + 1))
    f_limp = list(range(T_HOLD + 1, T_THROW + 1))
    mR, dR, gotR = fight.reach_clear(a, "R", f_grip, ring, [hb])
    mR2, dR2, _ = fight.reach_clear(a, "R", f_limp, hang("R"), [hb])
    # левый кулак — не в правом (4 px: центры не ближе 0,27 м)
    def apart(f, t):
        q = gotR.get(f)
        return 0.0 if q is None else max(0.0, 0.27 - (t - q).length) * 2.0
    mL, dL, _ = fight.reach_clear(a, "L", f_grip, ring, [hb], extra=apart, w_miss=1.0)
    mL2, dL2, _ = fight.reach_clear(a, "L", f_limp, hang("L"), [hb])
    dR, dL = max(dR, dR2), max(dL, dL2)
    print(f"S9_100 руки 1DEX1 на предплечье: промах {mR:.3f} / {mL:.3f} м, "
          f"в Херобрине {dR * 100:.1f} / {dL * 100:.1f} см")

    # ================= воронки =================
    p1 = rim + fwd * 1.3 + Vector((0, 0, 1.15))
    S5.portal("HandVortex", tuple(p1), S9.heading(p1, rim), T_P1, f_close=T_OUT + 8,
              radius=0.95, depth=1.0, spin=0.5, seed=100013, light=700.0)
    p2 = Vector((cr.x, cr.y, floor_c.z + 0.03))
    S5.portal("FloorVortex", tuple(p2), 0.0, T_P2, f_close=T_SINK[1] + 1, radius=1.25,
              depth=0.0, spin=0.6, seed=100014, pitch=-90.0, light=900.0)
    particles.burst("DexThrough", tuple(p1 - fwd * 0.1), T_OUT, kind="portal", count=20,
                    speed=(1.0, 3.0), life=(12, 22), size=(0.1, 0.04), gravity=0.0,
                    camera=view, seed=100015, radius=0.5)
    sfx.at(T_OUT, "portal/travel", pos=tuple(p1), vol=0.4, pitch=1.4, dur=1.0)
    # кровь из носа и губ — от удара
    face_p = Vector(S9.root(a, T_PUNCH + 1)) + Vector((0, 0, 1.68)) + to_hb * 0.16
    blood.spurt("PunchBlood", tuple(face_p), T_PUNCH + 1,
                direction=tuple(fwd * 0.7 + Vector((0, 0, 0.5))), count=16, speed=(1.5, 3.5),
                spread=34.0, seed=100016)
    blood.hurt(a, T_PUNCH + 1)
    # приземление: брызги, пыль, борозда
    S9.splash("LandSplash", land, t_land + 1, count=30, size=(0.14, 0.32), seed=100017,
              view=view)
    particles.dust("LandDust", (land.x, land.y, land.z + 0.05), t_land + 1, count=16,
                   radius=0.5, speed=(1.5, 3.5), up=(0.1, 0.5), life=(24, 40),
                   size=(0.25, 0.45), color=(0.5, 0.55, 0.58), camera=view, seed=100018)
    S9.splash("SlideSplash", rest, t_land + 9, count=14, seed=100019, view=view)
    print(f"S9_100 1DEX1 лёг в {tuple(round(v, 2) for v in rest)} (летел {N_FLY} кадров), "
          f"топор в {tuple(round(v, 2) for v in S9.AXE_REST)}")

    # ================= камеры =================
    # A: сбоку от кратера, низко на краю: Херобрин и дно в одном кадре
    cA = S9.ground(cr + left * 5.2 + to_hb * 1.2) + Vector((0, 0, 1.3))
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(cr.lerp(rim, 0.45) + Vector((0, 0, -0.2))), 24),
        (CUT_B - 1, tuple(cA + (cr - cA).normalized() * 0.5), tuple(cr.lerp(rim, 0.4)), 24),
    ], shake=0.012, seed=100040, ease="AUTO")
    # B: вплотную, сбоку-сзади от 1DEX1 — его затылок, рука на горле, лицо Херобрина
    mid = rim.lerp(p_hold, 0.5)
    cB = mid - left * 1.9 + fwd * 0.9 + Vector((0, 0, 1.55 - (mid.z - rim.z)))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(mid + Vector((0, 0, 1.6))), 30),
        (CUT_C - 1, tuple(cB + (mid - cB).normalized() * 0.3), tuple(mid + Vector((0, 0, 1.65))),
         32),
    ], shake=0.015, seed=100041, ease="AUTO")
    S5.jolt(cams["B"], T_PUNCH, amp=0.08, dur=10, seed=100042)
    # C: широко с той стороны, куда он летит: дуга над кратером и падение
    cC = S9.ground(rest + tdir * 4.0 - Vector((-tdir.y, tdir.x, 0.0)) * 4.5) + Vector((0, 0, 1.3))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(rim.lerp(rest, 0.45) + Vector((0, 0, 1.4))), 22),
        (t_land, tuple(cC), tuple(rim.lerp(rest, 0.75) + Vector((0, 0, 0.6))), 24),
        (F1, tuple(cC + (rest - cC).normalized() * 0.6), tuple(rest.lerp(rim, 0.2) +
                                                               Vector((0, 0, 0.5))), 26),
    ], shake=0.012, seed=100043, ease="AUTO")
    S5.jolt(cams["C"], t_land, amp=0.06, dur=10, seed=100044)
    _ = env
    return dict(frames=(F0, F1))
