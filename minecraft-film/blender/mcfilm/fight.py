"""Рукопашный бой: кулаки, ноги, блоки, захваты, вырвать оружие и выкинуть.

Удары — позы поверх стойки FISTS (как anim.swing, но без оружия), реакция
соперника — hit(): голова откидывается от удара, корпус отшатывается, шаг
назад, звук удара. Захват — reach(): кисть ставится точно в точку (запястье
соперника) решателем сустава руки по прямой кинематике рига. Вырвать оружие —
disarm(): рука хватает руку с оружием, рывок, оружие переходит в руку
отнявшего (двойник предмета), и (по желанию) он его выкидывает — дальше
предмет летит и падает по физике (mcfilm.physics).

Порядок в шоте:
    f = fight.punch(a, 40, "cross")          # кадр попадания
    fight.hit(b, f, "head", side="L")
    fight.disarm_poses(a, b, 80, 92)         # позы рывка (до finish)
    a.finish(); b.finish()
    fight.disarm(a, b, b.weapon, 80, 92, throw=(104, (1, 0.3, 0.6), 6.0))
"""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import physics, sfx

R = math.radians

# Поворот вокруг вертикали (второе число у chest/head): + — влево, правое плечо
# вперёд; − — вправо, левое плечо вперёд (так у голов: + — взгляд влево).

# стойка бойца без оружия: левая впереди, кулаки у подбородка, корпус боком
FISTS = {"chest": (6, -14, 0), "head": (4, 12, 0),
         "arm_up.R": (-26, 0, 16), "arm_lo.R": (-118, 0, 0),
         "arm_up.L": (-42, 0, -14), "arm_lo.L": (-110, 0, 0),
         "leg_up.R": (14, 0, -4), "leg_lo.R": (16, 0, 0),
         "leg_up.L": (-20, 0, 4), "leg_lo.L": (18, 0, 0), "drop": -0.3}

# удары: (кадров до попадания, кадров после, [(доля, поза-прибавка к FISTS)])
# доля 0 — начало, 1 — попадание, >1 — возврат (доля от «после»)
PUNCH = {
    # прямой левой: быстро, корпус чуть доворачивает
    "jab": (4, 6, [(0.5, {"chest": (2, 6, 0), "arm_up.L": (-10, 0, 0)}),
                   (1.0, {"chest": (4, -14, 0), "head": (0, 8, 0),
                          "arm_up.L": (-48, 0, 8), "arm_lo.L": (104, 0, 0)})]),
    # прямой правой: доворот корпуса и толчок задней ноги
    "cross": (6, 8, [(0.45, {"chest": (0, -14, 0), "arm_up.R": (8, 0, 0)}),
                     (1.0, {"chest": (8, 42, 0), "head": (0, -30, 0),
                            "arm_up.R": (-62, 0, -10), "arm_lo.R": (112, 0, 0),
                            "leg_up.R": (-10, 0, 0), "drop": 0.15})]),
    # боковой правой: локоть вверх, кулак по дуге
    "hook": (7, 9, [(0.45, {"chest": (2, -26, 0), "arm_up.R": (-10, 0, -40),
                            "arm_lo.R": (30, 0, 0)}),
                    (1.0, {"chest": (6, 46, 0), "head": (0, -30, 0),
                           "arm_up.R": (-58, 0, -62), "arm_lo.R": (40, 0, 0)})]),
    # снизу правой: присел, кулак снизу вверх под подбородок
    "uppercut": (7, 9, [(0.5, {"chest": (16, -12, 0), "arm_up.R": (36, 0, 0),
                               "arm_lo.R": (8, 0, 0), "leg_up.R": (-14, 0, 0),
                               "leg_lo.R": (22, 0, 0), "leg_up.L": (-14, 0, 0),
                               "leg_lo.L": (22, 0, 0), "drop": 1.2}),
                        (1.0, {"chest": (-14, 26, 0), "head": (-6, -20, 0),
                               "arm_up.R": (-86, 0, -14), "arm_lo.R": (40, 0, 0),
                               "leg_up.R": (6, 0, 0), "leg_lo.R": (-10, 0, 0),
                               "drop": -0.2})]),
    # удар ногой вперёд (правой): колено вверх, разгибание, откинулся назад
    "kick": (8, 10, [(0.5, {"chest": (-6, 0, 0), "leg_up.R": (-96, 0, 4),
                            "leg_lo.R": (94, 0, 0)}),
                     (1.0, {"chest": (-18, 6, 0), "head": (10, 0, 0),
                            "leg_up.R": (-100, 0, 4), "leg_lo.R": (-14, 0, 0),
                            "arm_up.L": (14, 0, -18), "arm_up.R": (12, 0, 20)})]),
    # толчок ногой в живот (отбросить): ниже и сильнее
    "push_kick": (7, 10, [(0.5, {"chest": (-4, 0, 0), "leg_up.R": (-86, 0, 0),
                                 "leg_lo.R": (100, 0, 0)}),
                          (1.0, {"chest": (-22, 0, 0), "head": (12, 0, 0),
                                 "leg_up.R": (-78, 0, 0), "leg_lo.R": (-6, 0, 0),
                                 "arm_up.L": (16, 0, -22), "arm_up.R": (14, 0, 24)})]),
    # удар локтем (правым) в лицо вблизи
    "elbow": (5, 8, [(0.5, {"chest": (0, -20, 0), "arm_up.R": (-30, 0, -10),
                            "arm_lo.R": (-20, 0, 0)}),
                     (1.0, {"chest": (6, 40, 0), "head": (0, -26, 0),
                            "arm_up.R": (-64, 0, -48), "arm_lo.R": (-30, 0, 0)})]),
}

# реакции на удар: прибавки к текущей позе
REACT = {
    "head": {"head": (-20, 0, 0), "chest": (-10, 0, 0),
             "arm_up.R": (10, 0, -6), "arm_up.L": (10, 0, 6)},
    "body": {"chest": (26, 0, 0), "head": (16, 0, 0),
             "arm_up.R": (-20, 0, 14), "arm_lo.R": (-50, 0, 0),
             "arm_up.L": (-20, 0, -14), "arm_lo.L": (-50, 0, 0), "drop": 0.8},
    "chin": {"head": (-34, 0, 0), "chest": (-16, 0, 0),
             "arm_up.R": (16, 0, -14), "arm_up.L": (16, 0, 14)},
}

BLOCK = {"chest": (10, 0, 0), "head": (14, 0, 0),
         "arm_up.R": (-62, 0, 30), "arm_lo.R": (-122, 0, 0),
         "arm_up.L": (-62, 0, -30), "arm_lo.L": (-122, 0, 0), "drop": 0.3}


def mirror(pose):
    """Зеркальная поза: правое ↔ левое, повороты вокруг Y и Z — с обратным знаком
    (X — кивок/мах вперёд-назад — тот же)."""
    out = {}
    for k, v in pose.items():
        if k == "drop":
            out[k] = v
            continue
        if k.endswith(".R"):
            k = k[:-2] + ".L"
        elif k.endswith(".L"):
            k = k[:-2] + ".R"
        out[k] = (v[0], -v[1], -v[2])
    return out


# удары другой рукой/ногой: "hook_l" — боковой левой, "kick_l" — левой ногой…
for _k in [k for k in PUNCH if k != "jab"]:
    _n_in, _n_out, _keys = PUNCH[_k]
    PUNCH[_k + "_l"] = (_n_in, _n_out, [(t, mirror(d)) for t, d in _keys])
PUNCH["jab_r"] = (PUNCH["jab"][0], PUNCH["jab"][1],
                  [(t, mirror(d)) for t, d in PUNCH["jab"][2]])


def _add(a, b):
    out = dict(a)
    for k, v in b.items():
        if k == "drop":
            out[k] = out.get(k, 0) + v
        elif k in out:
            out[k] = tuple(x + y for x, y in zip(out[k], v))
        else:
            out[k] = v
    return out


def stance(a, frame, *, extra=None, easing="EASE_IN_OUT"):
    """Встать в кулачную стойку."""
    a.pose(frame, "idle", extra=_add(FISTS, extra or {}), easing=easing)
    return frame


def punch(a, frame, kind="cross", *, base=None, speed=1.0, recover=True):
    """Удар (кулак/нога/локоть) с кадра frame. → кадр попадания."""
    n_in, n_out, keys = PUNCH[kind]
    n_in = max(2, round(n_in / speed))
    n_out = max(3, round(n_out / speed))
    base = base or FISTS
    f_hit = frame + n_in
    a.pose(frame, "idle", extra=base)
    for t, d in keys:
        f = frame + max(1, round(t * n_in))
        a.pose(f, "idle", extra=_add(base, d), easing="EASE_IN" if t < 1 else "EASE_OUT")
    if recover:
        a.pose(f_hit + n_out, "idle", extra=base, easing="EASE_IN_OUT")
    sfx.at(frame + max(1, n_in // 2), "entity/player/attack/sweep", obj=a.rig, vol=0.35,
           pitch=1.25)
    return f_hit


def hit(b, frame, where="head", *, side="L", power=1.0, back=0.35, base=None,
        sound=True, recover=10, seed=0):
    """Получил удар в кадре frame: where — head / chin / body; side — с какой
    стороны прилетело (голова отворачивается в другую). back — на сколько м
    отшатнулся назад. → кадр, когда пришёл в себя."""
    rnd = random.Random(seed)
    base = base or FISTS
    d = dict(REACT[where])
    # прилетело слева — голова уходит вправо (−), справа — влево (+)
    yaw = (-26 if side == "L" else 26) * power if where == "head" else 0.0
    if "head" in d:
        h = d["head"]
        d["head"] = (h[0] * power, h[1] + yaw, h[2] + rnd.uniform(-6, 6))
    if "chest" in d:
        c = d["chest"]
        d["chest"] = (c[0] * power, c[1] + yaw * 0.4, c[2])
    b.pose(frame, "idle", extra=base)
    b.pose(frame + 2, "idle", extra=_add(base, d), easing="EASE_OUT")
    b.pose(frame + 2 + recover, "idle", extra=base, easing="EASE_IN_OUT")
    if back:
        x, y, z = b._loc
        fx, fy = b._fwd()
        b.place(frame, (x, y, z))
        p1 = (x - fx * back * power, y - fy * back * power, z)
        b.place(frame + 6, p1, interp="BEZIER")
        b._loc = p1
    if sound:
        sfx.at(frame, f"damage/hit{rnd.randint(1, 3)}", obj=b.rig, vol=0.8)
        sfx.at(frame, f"entity/player/attack/{'strong' if power >= 1 else 'knockback'}",
               obj=b.rig, vol=0.6 * power)
    b.face(frame + 1, brows="angry", lids=0.7 if where != "body" else 0.4,
           mouth=0.4 if where == "body" else 0.2)
    b.face(frame + 2 + recover, brows="angry", lids=0.15, mouth=0.0)
    return frame + 2 + recover


def block(b, frame, dur=8, *, base=None):
    """Закрылся предплечьями (удар пришёлся в блок)."""
    base = base or FISTS
    b.pose(frame - 3, "idle", extra=_add(base, BLOCK), easing="EASE_OUT")
    b.pose(frame + 1, "idle", extra=_add(base, _add(BLOCK, {"chest": (-6, 0, 0),
                                                         "drop": -0.2})))
    b.pose(frame + dur, "idle", extra=base, easing="EASE_IN_OUT")
    sfx.at(frame, "entity/player/attack/knockback", obj=b.rig, vol=0.5)


# ------------------------------------------------------------------ рука в точку
def _hand_world(a, side, up, lo, cache):
    """Прямая кинематика руки при углах up (XYZ) и lo (YXZ), радианы.
    cache — матрицы кадра (грудь в мире, покой костей)."""
    up_m = Euler(up, "XYZ").to_matrix().to_4x4()
    lo_m = Euler(lo, "YXZ").to_matrix().to_4x4()
    m = cache["chest"] @ cache["up_rel"] @ up_m @ cache["lo_rel"] @ lo_m @ cache["hand_rel"]
    return m.translation.copy()


def _cache(a, side):
    rig = a.rig
    B = rig.data.bones
    P = rig.pose.bones
    ch, up, lo, hd = (B["chest"], B[f"arm_up.{side}"], B[f"arm_lo.{side}"], B[f"hand.{side}"])
    return {
        "chest": rig.matrix_world @ P["chest"].matrix,
        "up_rel": ch.matrix_local.inverted() @ up.matrix_local,
        "lo_rel": up.matrix_local.inverted() @ lo.matrix_local,
        "hand_rel": lo.matrix_local.inverted() @ hd.matrix_local @ P[f"hand.{side}"].matrix_basis,
    }


def solve_arm(a, side, target, *, start=None, elbow_floor=None):
    """Углы руки (градусы: up XYZ, lo YXZ), чтобы кисть была в target (мир).
    Точно для двух костей: сгиб локтя — из длины до цели, плечо — поворот на
    цель, локоть смотрит вниз-наружу. elbow_floor — z мира, ниже которого
    центр локтя не опускать (лёжа «вниз» — это земля). Сцена должна стоять на
    нужном кадре. → (up, lo, промах м)."""
    from mathutils import Matrix, Quaternion
    P = a.rig.pose.bones
    c = _cache(a, side)
    u_cur = P[f"arm_up.{side}"].rotation_euler.copy()
    l_cur = tuple(P[f"arm_lo.{side}"].rotation_euler)
    base = c["chest"] @ c["up_rel"]                 # пространство поворота плеча
    T = base.inverted() @ Vector(target)
    e = c["lo_rel"].translation.copy()              # локоть в осях плеча
    h = c["hand_rel"].translation.copy()            # кисть в осях предплечья
    d = T.length

    def v_of(x):
        return e + Euler((x, l_cur[1], l_cur[2]), "YXZ").to_matrix() @ h

    lo_x, hi_x = R(-155.0), R(5.0)
    dmin, dmax = v_of(lo_x).length, v_of(hi_x).length
    if dmin > dmax:
        lo_x, hi_x, dmin, dmax = hi_x, lo_x, dmax, dmin
    dd = min(max(d, dmin), dmax)
    a_, b_ = lo_x, hi_x
    for _ in range(40):                              # длина растёт к разогнутой
        m = (a_ + b_) / 2
        if v_of(m).length < dd:
            a_ = m
        else:
            b_ = m
    x = (a_ + b_) / 2
    v = v_of(x)
    tdir = T.normalized() if d > 1e-6 else Vector((0, -1, 0))
    q0 = v.normalized().rotation_difference(tdir)
    # поворот вокруг оси плечо→цель: локоть пониже и наружу
    sgn = 1.0 if side == "L" else -1.0
    best = None
    for k in range(48):
        ph = 2 * math.pi * k / 48
        q = Quaternion(tdir, ph) @ q0
        el = base @ (q.to_matrix() @ e)
        elw = el - base.translation
        out = (base.to_3x3() @ Vector((sgn, 0, 0))).normalized()
        score = elw.z - 0.35 * elw.dot(out)
        if elbow_floor is not None and el.z < elbow_floor:
            score += 100.0 * (elbow_floor - el.z)
        if best is None or score < best[0]:
            best = (score, q)
    q = best[1]
    up = q.to_matrix().to_euler("XYZ", u_cur)
    hp = _hand_world(a, side, tuple(up), (x, l_cur[1], l_cur[2]), c)
    _ = Matrix
    return (tuple(math.degrees(v_) for v_ in up),
            (math.degrees(x), math.degrees(l_cur[1]), math.degrees(l_cur[2])),
            (hp - Vector(target)).length)


def reach(a, side, frames, target_fn, *, ease_in=3, elbow_floor=None):
    """После finish(): кисть side на кадрах frames — в точке target_fn(кадр)
    (мир). Ключи только рук (на опору ног не влияют). ease_in — за сколько
    кадров до первого рука начинает тянуться (ключ «как было» не трогаем).
    elbow_floor — как у solve_arm (число или функция кадра)."""
    sc = bpy.context.scene
    P = a.rig.pose.bones
    worst = 0.0
    for f in frames:
        sc.frame_set(f)
        fl = elbow_floor(f) if callable(elbow_floor) else elbow_floor
        up, lo, miss = solve_arm(a, side, target_fn(f), elbow_floor=fl)
        worst = max(worst, miss)
        # lo — YXZ: (x, y, z) хранится как rotation_euler в порядке x, y, z
        a.bone_rot(f"arm_up.{side}", f, up)
        a.bone_rot(f"arm_lo.{side}", f, (lo[0], lo[1], lo[2]))
    for fc in a._fc.values():
        fc.update()
    _ = P
    return worst


def reach_clear(a, side, frames, cands_fn, avoid, *, w_miss=3.0, extra=None):
    """Как reach, но из точек-кандидатов cands_fn(кадр) на каждом кадре
    выбирается та, где рука (плечо и предплечье) меньше всего входит в тела
    avoid (те же коробки, что у check_bodies) — хват за чужую руку, шею и т.п.
    без «рука сквозь руку». extra(кадр, точка) — добавка к цене (например,
    чтобы кулаки не сходились). Ставить после finish() всех участников.
    → (худший промах, худшая глубина, {кадр: выбранная точка})."""
    import numpy as np
    from . import hitbox
    sc = bpy.context.scene
    boxes = hitbox.boxes(hitbox.bodies())
    parts = (f"arm_up.{side}", f"arm_lo.{side}")
    mine = {}
    for rig, _me, prt in boxes:
        if rig == a.rig:
            mine.update({p_: prt[p_] for p_ in parts if p_ in prt})
    rigs = {o.rig for o in avoid}

    def obb_m(M, lo, hi):
        m = np.array(M)
        c = m[:3, :3] @ ((lo + hi) * 0.5) + m[:3, 3]
        ax = m[:3, :3].copy()
        scl = np.linalg.norm(ax, axis=0)
        return c, ax / scl, (hi - lo) * 0.5 * scl

    worst_m = worst_d = 0.0
    chosen = {}
    reach_clear.per_frame = {}              # кадр → (промах, глубина) выбранной точки
    for f in frames:
        sc.frame_set(f)
        his = []
        for rig, me, prt in boxes:
            if rig in rigs:
                cut = hitbox.severed(me, rig)
                his += [hitbox.obb(rig, p_, lo, hi) for p_, (lo, hi) in prt.items()
                        if p_ not in cut]
        c = _cache(a, side)
        best = None
        for t in cands_fn(f):
            up, lo, miss = solve_arm(a, side, t)
            m_up = c["chest"] @ c["up_rel"] @ Euler([math.radians(v) for v in up],
                                                    "XYZ").to_matrix().to_4x4()
            m_lo = m_up @ c["lo_rel"] @ Euler([math.radians(v) for v in lo],
                                              "YXZ").to_matrix().to_4x4()
            d = 0.0
            for p_, M in zip(parts, (m_up, m_lo)):
                if p_ in mine:
                    A = obb_m(M, *mine[p_])
                    for B in his:
                        d = max(d, hitbox.obb_overlap(A, B))
            cost = d + w_miss * miss + (extra(f, Vector(t)) if extra else 0.0)
            if best is None or cost < best[0]:
                best = (cost, up, lo, miss, d, Vector(t))
        _, up, lo, miss, d, t = best
        a.bone_rot(f"arm_up.{side}", f, up)
        a.bone_rot(f"arm_lo.{side}", f, (lo[0], lo[1], lo[2]))
        worst_m, worst_d = max(worst_m, miss), max(worst_d, d)
        chosen[f] = t
        reach_clear.per_frame[f] = (miss, d)
    for fc in a._fc.values():
        fc.update()
    return worst_m, worst_d, chosen


def hand_point(a, side, frame):
    sc = bpy.context.scene
    sc.frame_set(frame)
    rig = a.rig
    return (rig.matrix_world @ rig.pose.bones[f"hand.{side}"].matrix).translation.copy()


# ------------------------------------------------------------------ вырвать оружие
def disarm_poses(a, b, f_grab, f_take, *, side_a="L", side_b="R", base_a=None, base_b=None,
                 close=1.05):
    """Позы рывка (до finish): a тянется к руке b с оружием, хватает, дёргает
    на себя и выворачивает; у b рука уходит вперёд, кисть вывернута, его
    качает к a. Кисть a в точке ставит disarm() после finish."""
    base_a = base_a or FISTS
    base_b = base_b or {}
    sa = 1 if side_a == "L" else -1
    # шаг вплотную: до руки соперника рука дотягивается только вблизи
    ax, ay, az = a._loc
    bx, by, _bz = b._loc
    d = math.hypot(bx - ax, by - ay)
    if d > close:
        k = (d - close) / d
        a.place(f_grab - 7, (ax, ay, az))
        p1 = (ax + (bx - ax) * k, ay + (by - ay) * k, az)
        a.place(f_grab - 1, p1, interp="BEZIER")
        a._loc = p1
        sfx.mark(a.rig, f_grab - 3, "step")
    a.pose(f_grab - 6, "idle", extra=base_a)
    # плечо хватающей руки — вперёд (поворот груди: +y уводит левое плечо
    # назад; раньше знаки были наоборот — рука не дотягивалась на 0,2 м)
    a.pose(f_grab, "idle", extra=_add(base_a, {"chest": (14, -20 * sa, 0), "head": (6, 10 * sa, 0),
                                                "leg_up.L": (-14, 0, 0), "leg_lo.L": (20, 0, 0),
                                                "drop": 0.6}), easing="EASE_OUT")
    # рывок на себя с разворотом корпуса
    a.pose(f_take, "idle", extra=_add(base_a, {"chest": (-10, 14 * sa, 0),
                                                "head": (0, -8 * sa, 0),
                                                "leg_up.R": (12, 0, 0), "drop": 0.3}),
           easing="EASE_IN")
    sb = 1 if side_b == "R" else -1
    arm = f"arm_up.{side_b}"
    lo = f"arm_lo.{side_b}"
    b.pose(f_grab, "idle", extra=_add(base_b, {}), easing="EASE_IN_OUT")
    b.pose(f_take - 2, "idle", extra=_add(base_b, {arm: (-70, 30 * sb, -10 * sb), lo: (-10, 0, 0),
                                                    "chest": (18, 16 * sb, 0),
                                                    "head": (-12, -10 * sb, 0)}),
           easing="EASE_IN")
    b.pose(f_take + 6, "idle", extra=_add(base_b, {arm: (-30, 0, -4 * sb), lo: (-60, 0, 0),
                                                    "chest": (10, 0, 0)}),
           easing="EASE_OUT")
    b.face(f_take - 2, brows="angry", lids=0.6, mouth=0.5)
    b.face(f_take + 12, brows="angry", lids=0.2, mouth=0.0)


def throw_poses(a, f_throw, *, side="L", base=None, up=0.0):
    """Позы броска (до finish): замах за плечо и бросок рукой side в кадре
    f_throw (кисть идёт вперёд-вверх — физика возьмёт её скорость)."""
    base = base or FISTS
    s = 1 if side == "L" else -1
    arm, lo = f"arm_up.{side}", f"arm_lo.{side}"
    a.pose(f_throw - 7, "idle", extra=_add(base, {arm: (-150, 0, 10 * s), lo: (-40, 0, 0),
                                                   "chest": (-8, 26 * s, 0)}),
           easing="EASE_OUT")
    a.pose(f_throw, "idle", extra=_add(base, {arm: (-80 - up, 0, -10 * s), lo: (-6, 0, 0),
                                               "chest": (12, -24 * s, 0)}), easing="EASE_IN")
    a.pose(f_throw + 8, "idle", extra=base, easing="EASE_IN_OUT")
    sfx.at(f_throw - 2, "entity/player/attack/sweep", obj=a.rig, vol=0.5, pitch=0.9)


def disarm(a, b, weapon, f_grab, f_take, *, side_a="L", side_b="R", throw=None,
           reach_from=None, seed=0, clear=0.0):
    """После finish(): кисть a в руке b (f_grab..f_take — держит его запястье),
    в f_take оружие b исчезает у него и появляется в руке a (двойник).
    throw = (кадр, направление, скорость м/с) — выкинуть: двойник вылетает из
    руки со скоростью кисти + толчок по направлению и падает по физике.
    → (двойник в руке, копия в полёте или None)."""
    from . import items
    reach_from = reach_from or (f_grab - 4)
    # кисть a — на запястье b (чуть выше кисти: схватил за руку, не за клинок)
    frames = list(range(reach_from, f_take + 1))

    def tgt(f):
        sc = bpy.context.scene
        sc.frame_set(f)
        rig = b.rig
        pb = rig.pose.bones[f"arm_lo.{side_b}"]
        hb = rig.pose.bones[f"hand.{side_b}"]
        p_wr = (rig.matrix_world @ pb.matrix).translation
        p_hd = (rig.matrix_world @ hb.matrix).translation
        return p_hd.lerp(p_wr, 0.25)

    # на первом кадре рука ещё в позе — тянем плавно: цель от кисти к запястью
    start = hand_point(a, side_a, reach_from)
    full = {f: tgt(f) for f in frames}
    n0 = max(1, f_grab - reach_from)

    def blend(f):
        if f >= f_grab:
            return full[f]
        t = (f - reach_from) / n0
        t = t * t * (3 - 2 * t)
        return start.lerp(full[f], t)

    if clear > 0.0:
        # кулак — вплотную к его запястью (clear м от оси предплечья), а не
        # внутри: из точек вокруг — где рука a меньше всего входит в b
        def ring(f):
            sc = bpy.context.scene
            sc.frame_set(f)
            rig = b.rig
            p_wr = (rig.matrix_world @ rig.pose.bones[f"arm_lo.{side_b}"].matrix).translation
            p_hd = (rig.matrix_world @ rig.pose.bones[f"hand.{side_b}"].matrix).translation
            ax = (p_wr - p_hd).normalized()
            u = ax.orthogonal().normalized()
            w = ax.cross(u)
            return [p_hd.lerp(p_wr, t) + (u * math.cos(an) + w * math.sin(an)) * r
                    for t in (0.15, 0.35, 0.55, 0.75) for r in (clear, clear + 0.05, clear + 0.1)
                    for an in (2 * math.pi * k / 16 for k in range(16))]
        held = list(range(f_grab, f_take + 1))
        # лучше кулак на пару см мимо запястья, чем рука сквозь руку
        miss, deep, got = reach_clear(a, side_a, held, ring, [b], w_miss=0.5)
        first = got[f_grab]
        pre = [f for f in frames if f < f_grab]
        if pre:
            def blend2(f):
                t = (f - reach_from) / n0
                t = t * t * (3 - 2 * t)
                return start.lerp(first, t)
            miss = max(miss, reach(a, side_a, pre, blend2))
        print(f"fight.disarm: кисть {a.rig.name} у руки {b.rig.name}, промах {miss:.3f} м, "
              f"рука в {b.rig.name} до {deep * 100:.1f} см")
    else:
        miss = reach(a, side_a, frames, blend)
        print(f"fight.disarm: кисть {a.rig.name} у руки {b.rig.name}, промах {miss:.3f} м")
    # оружие переходит
    from shots import s5_common as S5
    twin = weapon.copy()
    twin.animation_data_clear()
    twin.name = weapon.name + "_taken"
    for c in weapon.users_collection:
        c.objects.link(twin)
    twin.parent = None
    twin.constraints.clear()
    items.hold(a.ch, twin, side_a)
    S5.key_visible(weapon, f_take, False)
    S5.key_visible(twin, f_take, True)
    sfx.at(f_take, "item/shield/block", obj=a.rig, vol=0.4, pitch=1.3)
    flying = None
    if throw:
        f_throw, d, speed = throw
        dv = Vector(d).normalized() * speed
        flying, _rest = physics.release(twin, f_throw, add=tuple(dv), inherit=0.6, seed=seed)
    return twin, flying
