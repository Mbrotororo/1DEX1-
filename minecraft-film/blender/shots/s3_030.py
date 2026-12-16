"""s3_030 · КРИПЕР (9 с = 216 кадров).

Крипер жонглирует тремя блоками TNT. Один улетает мимо руки и падает —
все у костра вздрагивают. Крипер ловит его ногой и подкидывает обратно в
руку. Стоп-кадр в зелёный.
"""

import math

from mathutils import Vector

from mcfilm import look, sfx, villains as V

from shots import s3_common as S3

F0, F1 = 1, 216
P = 7                   # такт: броски поочерёдно правой и левой
DWELL = 3               # сколько кадров блок в руке
H_UP = 0.85             # высота подброса
T_START = 10
T_MISS_BEAT = 13        # бросок, который уйдёт мимо
T_FREEZE = 186


def build():
    S3.camp((F0, F1))
    S3.bench()
    cast = S3.crowd((F0, F1), ["agent"], seed=30, finish=False, alive_until=110)

    dx, dy = S3.SPOTS["creeper"]
    turn = S3.face_fire(dx, dy)
    base = S3.at(dx, dy)
    cr = V.build("creeper", loc=base, turn=turn, frame=F0)
    jug = {"arm_up.R": (-34, 0, 6), "arm_lo.R": (-56, 0, 0),
           "arm_up.L": (-34, 0, -6), "arm_lo.L": (-56, 0, 0), "head": (-14, 0, 0)}
    cr.pose(F0, jug)
    # руки ходят вверх-вниз в такт броскам
    n_beats = (T_FREEZE - 30 - T_START) // P
    t_miss = T_START + T_MISS_BEAT * P
    for n in range(n_beats + 1):
        f = T_START + n * P
        side, other = ("R", "L") if n % 2 == 0 else ("L", "R")
        p = dict(jug)
        p[f"arm_up.{side}"] = (-46, 0, 6 if side == "R" else -6)
        p[f"arm_up.{other}"] = (-30, 0, 10 if other == "R" else -10)
        p["head"] = (-20 + 4 * math.sin(n * 0.9), 6 * math.sin(n * 0.5), 0)
        cr.pose(f, p, easing="EASE_IN_OUT")
        if f > t_miss:
            break
    # промах: блок летит мимо; правая нога вперёд — ловит носком
    t_foot = t_miss + 3 * P + 4
    cr.pose(t_miss + 6, dict(jug, head=(-10, 0, 0)))
    cr.pose(t_foot - 7, dict(jug, head=(30, 0, 0), chest=(12, 0, 0),
                             **{"leg_up.R": (-38, 0, 0), "leg_lo.R": (20, 0, 0)}),
            easing="EASE_OUT")
    cr.pose(t_foot, dict(jug, head=(30, 0, 0), chest=(14, 0, 0),
                         **{"leg_up.R": (-44, 0, 0), "leg_lo.R": (8, 0, 0)}))
    cr.pose(t_foot + 5, dict(jug, head=(10, 0, 0), chest=(6, 0, 0),
                             **{"leg_up.R": (-60, 0, 0), "leg_lo.R": (4, 0, 0)}),
            easing="EASE_OUT")
    t_back = t_foot + 16
    cr.pose(t_back, dict(jug, head=(-16, 0, 0)))
    # победно разводит руками с двумя блоками и третьим — и застыл
    cr.pose(T_FREEZE - 10, "arms_wide", extra={"head": (-10, 0, 0)}, easing="EASE_OUT")
    S3.hold_still(cr, T_FREEZE, 14)
    cr.life(F0, T_FREEZE - 2, seed=31, amount=0.25, blinks=False, gaze=False)
    cr.finish()

    S3.flinch(cast, t_miss + 3 * P - 4, seed=30,
              keys=[k for k in cast if k not in ("herobrine", "double")])
    hb = cast.get("herobrine")
    if hb is not None:                 # Херобрин даже не вздрогнул — только глаза
        hb.pose(t_miss + 3 * P, "sit", extra=dict(hb.seated, head=(2, -20, 0)))
        hb.pose(t_miss + 3 * P + 40, "sit", extra=hb.seated)
    for a in cast.values():
        a.finish()

    # руки в мире по кадрам (кулак чуть ниже кисти — блок лежит в ладони)
    RH = S3.bone_track(cr, "hand.R", F0, F1, step=2)
    LH = S3.bone_track(cr, "hand.L", F0, F1, step=2)
    FOOT = S3.bone_track(cr, "leg_lo.R", F0, F1, step=2)
    up = Vector((0, 0, 0.05))
    fwd = Vector((math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0))

    def hand(side, f):
        f = max(F0, min(F1, int(round(f))))
        return (RH if side == "R" else LH)[f] + up + fwd * 0.08

    def foot(f):
        f = max(F0, min(F1, int(round(f))))
        # кость голени — от колена; носок ниже на ~0,35 м и вперёд
        return FOOT[f] + Vector((0, 0, -0.33)) + fwd * 0.12

    TS = 0.45                     # блоки крупнее (были 0,34)
    tnts = [V.tnt(f"TNT{k}", size=TS) for k in range(3)]
    end = T_FREEZE - 10
    track = [dict() for _ in tnts]
    for k, ob in enumerate(tnts):
        spin = 0.0
        beat = k
        held_side = "R" if k % 2 == 0 else "L"
        for f in range(F0, F1 + 1):
            t_throw0 = T_START + k * P
            held = True
            if f < t_throw0:
                pos = hand("R" if k % 2 == 0 else "L", f)
            else:
                # последний бросок этого блока до f
                beat = k + 3 * ((f - t_throw0) // (3 * P))
                tb = T_START + beat * P
                side = "R" if beat % 2 == 0 else "L"
                other = "L" if side == "R" else "R"
                flight = 3 * P - DWELL
                if beat == T_MISS_BEAT and f >= tb:
                    # промах: мимо руки вниз, на носок, обратно в правую руку
                    tf = t_foot
                    if f <= tf:
                        u = (f - tb) / (tf - tb)
                        a0, a1 = hand(side, tb), foot(tf)
                        pos = a0.lerp(a1, u) + Vector((0, 0, 4 * 0.7 * u * (1 - u)))
                        spin += 14
                        held = False
                    elif f <= t_back:
                        u = (f - tf) / (t_back - tf)
                        a0, a1 = foot(tf), hand("R", t_back)
                        pos = a0.lerp(a1, u) + Vector((0, 0, 4 * 0.45 * u * (1 - u)))
                        spin += 10
                        held = False
                    else:
                        pos = hand("R", f)
                        held_side = "R"
                elif tb > t_miss or f >= end:
                    pos = hand(held_side, f)
                elif f - tb < flight:
                    u = (f - tb) / flight
                    a0, a1 = hand(side, tb), hand(other, tb + flight)
                    pos = a0.lerp(a1, u) + Vector((0, 0, 4 * H_UP * u * (1 - u)))
                    spin += 9
                    held_side = other
                    held = False
                else:
                    pos = hand(other, f)
            track[k][f] = [pos + Vector((0, 0, TS / 2)), spin, held]
    # блоки не должны входить друг в друга: в одной руке (в начале и после
    # промаха) верхний стоит на нижнем; только что брошенный/летящий проходит
    # над тем, что в руке. Подъём плавный (±2 кадра), без скачка.
    def separate(base, smooth):
        """Подъём каждого блока по кадрам, чтобы не входил в другие. В руке
        сверху тот, кого бросят раньше (меньший k)."""
        lift = [dict() for _ in tnts]
        for f in range(F0, F1 + 1):
            order = sorted(range(3), key=lambda k: (not track[k][f][2], -k))
            placed = []
            for j in order:
                pj = base(j, f)
                need = 0.0
                for i in placed:
                    pi = base(i, f) + Vector((0, 0, lift[i][f]))
                    # в руке стоят вплотную; в полёте блоки крутятся — углы
                    # торчат, нужен запас
                    gap = TS if track[i][f][2] and track[j][f][2] else TS * 1.3
                    if (pi - pj).xy.length < TS * 1.35 and abs(pj.z + need - pi.z) < gap:
                        need = max(need, pi.z + gap - pj.z)
                lift[j][f] = need
                placed.append(j)
        out = [dict() for _ in tnts]
        for k in range(3):
            for f in range(F0, F1 + 1):
                out[k][f] = max(lift[k].get(g, 0.0) * (1.0 - abs(g - f) / (smooth + 1.0))
                                for g in range(f - smooth, f + smooth + 1))
        return out

    # плавный подъём (±2 кадра), затем добор там, где сглаживание само свело блоки
    l1 = separate(lambda k, f: track[k][f][0], 2)
    l2 = separate(lambda k, f: track[k][f][0] + Vector((0, 0, l1[k][f])), 1)
    for k, ob in enumerate(tnts):
        for f in range(F0, F1 + 1):
            pos, spin, _ = track[k][f]
            ob.location = pos + Vector((0, 0, l1[k][f] + l2[k][f]))
            ob.rotation_euler = (math.radians(spin * 0.3), math.radians(spin), 0)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
    for n in range(0, T_MISS_BEAT + 1):
        f = T_START + n * P
        sfx.at(f, "step/wood1", obj=cr.rig, vol=0.12, pitch=1.4)
    sfx.at(t_miss + 3 * P - 6, "random/fuse", obj=cr.rig, vol=0.5)
    sfx.at(t_foot, "step/wood2", obj=cr.rig, vol=0.6, pitch=0.9)

    cam = look.camera("Cam", lens=30)
    cam.data.clip_end = 1500
    bx, by, bz = base
    f2 = fwd
    side_v = Vector((-f2.y, f2.x, 0))
    c0 = Vector((bx, by, bz)) + f2 * 3.4 + side_v * 1.4
    S3.camera_move(cam, [
        # блоки крупные и летают выше — кадр шире, взгляд выше
        (F0, tuple(c0 + Vector((0, 0, 1.4))), (bx, by, bz + 1.75), 24),
        (t_miss, tuple(c0 + Vector((0, 0, 1.3)) - f2 * 0.4), (bx, by, bz + 1.6), 24),
        # промах: камера уходит вниз за блоком, шире — видно, как все вздрогнули
        (t_foot, tuple(c0 + Vector((0, 0, 0.8)) + f2 * 0.8 + side_v * 0.8),
         (bx + f2.x * 0.5, by + f2.y * 0.5, bz + 0.6), 24),
        (T_FREEZE, tuple(c0 + Vector((0, 0, 1.1)) + f2 * 0.3), (bx, by, bz + 1.2), 28),
        (F1, tuple(c0 + Vector((0, 0, 1.1)) + f2 * 0.3), (bx, by, bz + 1.2), 28),
    ], ease="EASE_IN_OUT", shake=0.01, seed=30)
    S3.freeze_tint(T_FREEZE, V.COLOR["creeper"])
    return dict(frames=(F0, F1))
