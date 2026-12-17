"""s9_186 · Кулаки (≈8,2 с = 196 кадров). Фаза 4, мост перед воротами.

A (1–38): сбоку, двое под ливнем. Херобрин добегает и бьёт левой прямой —
   1DEX1 закрывается предплечьями; левый боковой — 1DEX1 ныряет под него.
B (39–61): сбоку, ниже: 1DEX1 подшагивает — левой в грудь, правой в корпус
   (Херобрин складывается, таз уходит назад) и апперкот в подбородок —
   голова откидывается, кровь.
C (62–94): сбоку, низко у досок: Херобрин мотает головой, глаза
   вспыхивают — толчок ногой в живот: 1DEX1 едет назад по мокрым доскам
   в низком выпаде, брызги, камера ведёт его панорамой.
D (95–142): сбоку: Херобрин бежит на него с размашистым левым — 1DEX1
   ныряет, выпрямляется: левой, правой в лицо (кровь из носа) и ногой в
   живот.
E (143–196): из-за спины 1DEX1: Херобрина отбрасывает назад, он пятится,
   спотыкается — и падает на колени у TNT. 1DEX1 медленно опускает кулаки.

Касания точные: после поз кулак (торец) ставится в точку на поверхности тела
соперника решателем руки (fight.solve_arm), стопа — сдвигом корня бьющего;
если коробка предплечья (голени) всё же вошла в тело, цель отводится до
касания. Не дотягивается — бьющий подшагивает. Дистанция не меньше ~0,8 м:
головы-кубы не входят друг в друга (проверка — check_bodies.py). Промахи
(боковой, размашистый) проверяются по расстоянию до головы.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, blood, character, fight, hitbox, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_160 as P
from shots import s9_183 as P183
from shots import s9_common as S9

F0, F1 = 1, 196
CUT_B, CUT_C, CUT_D, CUT_E = 39, 62, 95, 143
# начала ударов (попадание — через n_in кадров удара, см. fight.PUNCH)
T_JAB = 5          # Херобрин левой прямой → блок
T_HOOK = 16        # левый боковой → нырок
T_DJAB = 27        # 1DEX1 левой в живот
T_DCROSS = 33      # правой в корпус
T_UPPER = 42       # апперкот
T_PKICK = 68       # Херобрин ногой в живот
SLIDE = 15         # сколько кадров 1DEX1 едет
T_DUP = 94         # 1DEX1 поднялся
T_RUN2 = 92        # Херобрин бежит (1DEX1 ещё встаёт)
T_HAY = 107        # размашистый левый
T_DJAB2 = 118
T_DCROSS2 = 124
T_KICK = 133       # 1DEX1 ногой в живот
STAGGER = 22       # пятится
T_LOWER = 177      # 1DEX1 опускает кулаки
UP = Vector((0.0, 0.0, 1.0))
ov = P.ov
CAM_SEED = 186050

FIST = {"R": Vector((-0.352, 0.0, 0.70)), "L": Vector((0.352, 0.0, 0.70))}
GAP = 0.012          # зазор кулака/стопы до поверхности (м)
# дистанции между корнями (м): головы-кубы 0,53 м — ближе ~0,8 они слипаются
R_A = 1.05           # начало: прямой в блок, боковой
R_HAY = 1.05         # размашистый над нырком
# апперкот без глубокого наклона вперёд (голова не идёт навстречу сопернику)
fight.PUNCH.setdefault("uppercut_dip", (
    fight.PUNCH["uppercut"][0], fight.PUNCH["uppercut"][1],
    [(0.5, {**fight.PUNCH["uppercut"][2][0][1], "chest": (2, -12, 0), "drop": 2.4}),
     fight.PUNCH["uppercut"][2][1]]))


_BODIES = {}          # коробки частей тел (после finish, см. build)


def depth(att, parts, recv):
    """Насколько части parts бьющего вошли в тело recv на текущем кадре (м)."""
    worst = 0.0
    mine, his = [], []
    for rig, me, prt in _BODIES["bl"]:
        if rig not in (att.rig, recv.rig):
            continue
        cut = hitbox.severed(me, rig)
        for p_, (lo, hi) in prt.items():
            if p_ in cut:
                continue
            if rig == att.rig and p_ in parts:
                mine.append(hitbox.obb(rig, p_, lo, hi))
            elif rig == recv.rig:
                his.append(hitbox.obb(rig, p_, lo, hi))
    for A in mine:
        for B in his:
            worst = max(worst, hitbox.obb_overlap(A, B))
    return worst


def n_in(kind, speed=1.0):
    return max(2, round(fight.PUNCH[kind][0] / speed))


# ---------------------------------------------------------------- точки тела
def wpt(actor, bone, rest):
    """Мировая точка, привязанная к кости bone (координаты покоя рига)."""
    rig = actor.rig
    return rig.matrix_world @ (rig.pose.bones[bone].matrix
                               @ rig.data.bones[bone].matrix_local.inverted() @ Vector(rest))


def fist(actor, side):
    return wpt(actor, f"hand.{side}", FIST[side])


def sole(actor, side):
    x = actor.rig.data.bones[f"leg_up.{side}"].head_local.x
    return wpt(actor, f"leg_lo.{side}", (x, 0.0, 0.0))


def torso_front(actor, z_world, x=0.0):
    """Точка спереди туловища (с курткой) на высоте z_world, с зазором;
    x — сдвиг вбок в осях покоя (+X — левый бок получающего)."""
    root_z = actor.rig.matrix_world.translation.z
    z = min(1.3, max(0.78, z_world - root_z))
    bone = "chest" if z >= 1.06 else "hips"
    return wpt(actor, bone, (x, -0.133 - GAP, z))


def land_fist(actor, side, frames, target_fn, *, it=3, recv=None):
    """Торец кулака side — в точку target_fn(f) на кадрах frames (ключи рук).
    recv — по кому бьёт: если коробка предплечья всё же вошла в его тело
    (рука пришла под углом), цель отводится назад вдоль предплечья, пока не
    останется касание. → (худший промах, м; итоговая цель последнего кадра)."""
    import bpy
    sc = bpy.context.scene
    worst = 0.0
    tgt = None
    for f in frames:
        sc.frame_set(f)
        tgt = Vector(target_fn(f))
        for _press in range(6):
            t = tgt.copy()
            for _ in range(it):
                sc.frame_set(f)
                up, lo, _m = fight.solve_arm(actor, side, t)
                actor.bone_rot(f"arm_up.{side}", f, up)
                actor.bone_rot(f"arm_lo.{side}", f, lo)
                for fc in actor._fc.values():
                    fc.update()
                sc.frame_set(f)
                t = t + (tgt - fist(actor, side))
            sc.frame_set(f)
            if recv is None:
                break
            o = depth(actor, (f"arm_lo.{side}",), recv)
            if o <= 0.008:
                break
            elbow = actor.rig.matrix_world @ actor.rig.pose.bones[f"arm_lo.{side}"].head
            tgt = tgt - (fist(actor, side) - elbow).normalized() * (o + 0.004)
        sc.frame_set(f)
        worst = max(worst, (fist(actor, side) - tgt).length)
    return worst, tgt


def key_root(actor, frames):
    """Ключи корня в кадрах frames с текущими значениями: сдвиг ключей тогда
    точно попадает в эти кадры (между редкими ключами он бы размазался)."""
    import bpy
    sc = bpy.context.scene
    vals = {}
    for f in frames:
        sc.frame_set(int(f))
        vals[int(f)] = tuple(actor.rig.location)
    for f, v in vals.items():
        for i in range(3):
            actor.key("location", i, f, v[i], "BEZIER", "root")


def shift_from(actor, d, f0, f1, back=None):
    """Корень actor: с f0 до f1 плавно подъезжает на d, дальше держит сдвиг —
    до конца шота или, если back = (b0, b1), плавно отдаёт его между b0 и b1."""
    fr = [f0, f1] + (list(back) if back else [])
    key_root(actor, fr)

    def delta(f):
        if f <= f0:
            return Vector()
        if f < f1:
            return d * P.smooth((f - f0) / (f1 - f0))
        if back is None or f <= back[0]:
            return d
        if f >= back[1]:
            return Vector()
        return d * (1.0 - P.smooth((f - back[0]) / (back[1] - back[0])))
    P.shift_root(actor, delta)


def connect(att, side, f_hit, target_fn, recv, *, ramp=5, back=None):
    """Кулак side — в точку target_fn(f_hit) на теле recv. Не дотягивается —
    подшаг: корень бьющего подъезжает на недостающее с f_hit − ramp.
    → (подшаг, промах, вход предплечья в тело recv)."""
    import bpy
    sc = bpy.context.scene
    miss, eff = land_fist(att, side, [f_hit], target_fn, recv=recv)
    step = Vector()
    for _ in range(3):
        if miss <= 0.012:
            break
        sc.frame_set(f_hit)
        v = eff - fist(att, side)
        v.z = 0.0
        shift_from(att, v, f_hit - ramp, f_hit, back)
        step += v
        miss, eff = land_fist(att, side, [f_hit], target_fn, recv=recv)
    sc.frame_set(f_hit)
    return step.length, miss, depth(att, (f"arm_lo.{side}",), recv)


def kick_shift(kicker, side, f_hit, recv, *, ramp=6, back=None):
    """Стопа side бьющего — в туловище recv в кадре f_hit: корень бьющего
    подъезжает (подшаг) с f_hit − ramp; сдвиг держится до конца шота или,
    если back = (f0, f1), плавно сходит на нет между f0 и f1 (дальше — свой
    путь). → (сдвиг, промах)."""
    import bpy
    sc = bpy.context.scene
    sc.frame_set(f_hit)
    s_ = sole(kicker, side)
    tgt = torso_front(recv, s_.z)
    d = Vector(((tgt - s_).x, (tgt - s_).y, 0.0))
    shift_from(kicker, d, f_hit - ramp, f_hit, back)
    # голень под углом могла войти в тело — отступить по горизонтали
    for _ in range(4):
        sc.frame_set(f_hit)
        o = depth(kicker, (f"leg_lo.{side}",), recv)
        if o <= 0.008:
            break
        b = S9.root(kicker, f_hit) - S9.root(recv, f_hit)
        b.z = 0.0
        e = b.normalized() * (o + 0.004)
        shift_from(kicker, e, f_hit - ramp, f_hit, back)
        d += e
    sc.frame_set(f_hit)
    s_ = sole(kicker, side)
    return d.length, (s_ - torso_front(recv, s_.z)).length, depth(kicker, (f"leg_lo.{side}",), recv)


def min_gap(att, side, recv, frames):
    """Наименьшее расстояние от торца кулака до коробки головы recv (м, < 0 —
    вошёл), по кадрам frames. Голова — коробка ±0,264 (со шляпой)."""
    import bpy
    sc = bpy.context.scene
    rig = recv.rig
    best = (9.0, None)
    for f in frames:
        sc.frame_set(f)
        m = (rig.matrix_world @ rig.pose.bones["head"].matrix
             @ rig.data.bones["head"].matrix_local.inverted())
        q = m.inverted() @ fist(att, side)
        lo = Vector((-0.264, -0.264, 1.376))
        hi = Vector((0.264, 0.264, 1.905))
        dx = max(lo.x - q.x, 0.0, q.x - hi.x)
        dy = max(lo.y - q.y, 0.0, q.y - hi.y)
        dz = max(lo.z - q.z, 0.0, q.z - hi.z)
        dist = math.sqrt(dx * dx + dy * dy + dz * dz) - 0.117   # полкулака
        if dist < best[0]:
            best = (dist, f)
    return best


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "ABCDE", [F0, CUT_B, CUT_C, CUT_D, CUT_E], seed=186000,
                               rain=0.55, thunder=(T_PKICK - 6,))
    Z = env["Z"]
    K, D0 = P183.spots(Z)
    rnd = random.Random(186)
    k = (D0 - K).xy.to_3d().normalized()          # от Херобрина к 1DEX1 (на юг)
    side_v = Vector((-k.y, k.x, 0.0))
    dpos = D0 - k * 0.25                           # 1DEX1 после подшага (s9_183)
    run_to = dpos - k * R_A                        # добегает на дистанцию удара
    t_h = S9.heading(run_to, dpos)
    t_d = S9.heading(dpos, run_to)

    tnt = S5.tnt_block("TNT_dropped", S5.DROP_CELL, Z)
    axe = P183.deck_axe()

    # ================= Херобрин =================
    # обрубок висит вниз-наружу, а не вперёд (в 1DEX1 при нырке)
    HB_G = fight._add(ov(P183.HB_G, {"arm_up.R": (-4, 0, 16)}), {"chest": (-8, 0, 0)})

    def fold(f, power, push, seed, recover=5):
        """Удар в корпус: Херобрин складывается, но таз уходит назад (push, м,
        за 3 кадра) — голова не едет вперёд в соперника. Обрубок не дёргается."""
        r_ = random.Random(seed)
        d = {"chest": (24 * power, 0, 0), "head": (10 * power, r_.uniform(-8, 8), 0),
             "arm_up.L": (-14 * power, 0, -10 * power), "arm_lo.L": (-36 * power, 0, 0),
             "drop": 0.9 * power}
        hb.pose(f, "idle", extra=HB_G)
        hb.pose(f + 2, "idle", extra=fight._add(HB_G, d), easing="EASE_OUT")
        hb.pose(f + 2 + recover, "idle", extra=HB_G, easing="EASE_IN_OUT")
        if push:
            p0_ = Vector(hb._loc)
            hb.place(f, tuple(p0_), turn=t_h)
            hb.place(f + 3, tuple(p0_ - k * push), turn=t_h)
        sfx.at(f, f"damage/hit{r_.randint(1, 3)}", obj=hb.rig, vol=0.8)
        sfx.at(f, "entity/player/attack/" + ("strong" if power >= 1 else "knockback"),
               obj=hb.rig, vol=0.6 * power)
        hb.face(f + 1, brows="angry", lids=0.4, mouth=0.5)
        hb.face(f + 2 + recover, brows="angry", lids=0.15, mouth=0.2)
    hb = S5.villain("herobrine", frame=F0, loc=tuple(run_to - k * 0.5), turn=t_h)
    hb.place(F0, tuple(run_to - k * 0.5), turn=t_h)
    gone = S9.lying_arm(hb, F0 - 2)
    stump = gone["stump"]
    hb.pose(F0, "idle", extra=P183.HB_RUN)
    hb.walk(F0, [tuple(run_to - k * 0.5), tuple(run_to)], speed=5.0, ease=0.05,
            override=P183.HB_RUN)
    hb.place(T_JAB - 1, tuple(run_to), turn=t_h)
    f_jab = fight.punch(hb, T_JAB, "jab", base=HB_G)
    # боковые — на высоте головы (рука выше обычного бокового в корпус)
    HB_HIGH = fight._add(HB_G, {"arm_up.L": (-25, 0, 0)})
    f_hook = fight.punch(hb, T_HOOK, "hook_l", base=HB_HIGH)
    # получает: живот, корпус, подбородок
    f_dj = T_DJAB + n_in("jab")
    f_dc = T_DCROSS + n_in("cross")
    f_up = T_UPPER + n_in("uppercut_dip")
    fold(f_dj, 0.6, 0.10, 186001, recover=4)
    fold(f_dc, 0.8, 0.14, 186002, recover=4)
    # после ударов в корпус левая рука опущена — подбородок открыт под апперкот
    # (иначе предплечье 1DEX1 идёт сквозь его кулак у подбородка)
    LOWG = ov(HB_G, {"arm_up.L": (-6, 0, 12), "arm_lo.L": (-16, 0, 0)})
    hb.pose(f_dc + 6, LOWG, easing="EASE_IN_OUT")
    hb.pose(f_up - 1, LOWG, easing="EASE_IN_OUT")
    fight.hit(hb, f_up, "chin", side="L", power=1.4, back=0.45, base=LOWG, recover=10,
              seed=186003)
    # мотает головой, глаза вспыхивают
    hb.shake_head(f_up + 12, times=1, amp=16, period=6, base=fight._add(HB_G, {"head": (8, 0, 0)}))
    hb.pose(T_PKICK - 4, fight._add(HB_G, {"head": (-8, 0, 0), "chest": (-4, 0, 0)}),
            easing="EASE_IN_OUT")
    # нога выше обычного толчка — в живот, а не в колено
    f_pk = fight.punch(hb, T_PKICK, "push_kick", base=fight._add(HB_G, {"leg_up.R": (-44, 0, 0)}))
    # бежит на 1DEX1 (тот уехал назад) — размашистый левый
    slide_to = dpos + k * 1.5
    hay_at = slide_to - k * R_HAY
    p_now = tuple(hb._loc)
    hb.pose(T_RUN2, fight._add(HB_G, {"chest": (10, 0, 0), "drop": 0.6}), easing="EASE_IN")
    f_stop = hb.walk(T_RUN2, [p_now, tuple(hay_at)], speed=5.0, ease=0.15,
                     override=P183.HB_RUN)
    hb.place(max(T_HAY - 1, f_stop), tuple(hay_at), turn=t_h)
    f_hay = fight.punch(hb, T_HAY, "hook_l", base=fight._add(HB_HIGH, {"chest": (6, 0, 0),
                                                                     "arm_up.L": (-8, 0, 0)}),
                        speed=0.8)
    # получает: левой, правой в лицо, ногой в живот
    f_dj2 = T_DJAB2 + n_in("jab")
    f_dc2 = T_DCROSS2 + n_in("cross")
    f_k = T_KICK + n_in("kick")
    fight.hit(hb, f_dj2, "head", side="R", power=0.9, back=0.08, base=HB_G, recover=4,
              seed=186004)
    fight.hit(hb, f_dc2, "head", side="L", power=1.3, back=0.12, base=HB_G, recover=5,
              seed=186005)
    fold(f_k, 1.3, 0.0, 186006, recover=3)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    # пятится к TNT: шаги назад, корпус сложен от удара, рука ловит равновесие
    STUMBLE = P183.one_arm(fight._add(anim.POSES["stand"], {
        "chest": (30, 0, 0), "head": (18, 0, 0), "arm_up.L": (-70, 0, -40),
        "arm_lo.L": (-20, 0, 0), "drop": 0.6}))
    STEP_R = fight._add(STUMBLE, {"leg_up.R": (24, 0, 0), "leg_lo.R": (34, 0, 0),
                                  "leg_up.L": (-14, 0, 0)})
    STEP_L = fight._add(STUMBLE, {"leg_up.L": (24, 0, 0), "leg_lo.L": (34, 0, 0),
                                  "leg_up.R": (-14, 0, 0)})
    knee_at = Vector((K.x + 0.05, K.y - 0.3, Z))     # у TNT (TNT — справа-сзади)
    for i, f in enumerate(range(f_k + 3, f_k + STAGGER, 5)):
        hb.pose(f, STEP_R if i % 2 == 0 else STEP_L, easing="EASE_IN_OUT")
        sfx.mark(hb.rig, f + 2, "step")
    T_KNEES = f_k + STAGGER + 4
    hb.pose(T_KNEES - 4, P183.ONE_KNEE, easing="EASE_IN")
    hb.pose(T_KNEES, fight._add(P183.KNEEL, {"chest": (16, 0, 0), "head": (24, 0, 0),
                                             "arm_up.L": (-20, 0, 10)}), easing="EASE_OUT")
    BREATHE = fight._add(P183.KNEEL, {"chest": (22, 0, 0), "head": (28, 0, 0)})
    for i, f in enumerate(range(T_KNEES + 8, F1, 9)):
        hb.pose(f, BREATHE if i % 2 == 0 else fight._add(BREATHE, {"chest": (-6, 0, 0)}),
                easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.0, mouth=0.5)
    hb.face(f_up + 1, brows="up", lids=0.6, mouth=0.8)
    hb.face(T_PKICK - 6, brows="angry", lids=0.0, mouth=0.6)
    hb.face(f_k + 1, brows="up", lids=0.7, mouth=0.9)
    hb.face(T_KNEES + 4, brows="angry", lids=0.5, mouth=0.2)
    for f, s_, s0, du in ((F0, 600.0, 600.0, 1), (f_up + 1, 120.0, 600.0, 3),
                          (T_PKICK - 6, 700.0, 120.0, 4), (f_k + 1, 90.0, 700.0, 4),
                          (T_KNEES + 6, 200.0, 90.0, 12)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s0, dur=du)
    hb.life(F0, F1, seed=186012, amount=0.05, blinks=False, gaze=False)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(dpos), turn=t_d)
    S5.key_visible(a.axe_hand, F0, False)            # топор лежит на досках
    S5.key_visible(a.axe_back, F0, False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    a.place(F0, tuple(dpos), turn=t_d)
    DB = fight._add(fight.FISTS, {"chest": (4, 0, 0), "drop": 0.5})
    # нырок: вниз на коленях, корпус вперёд немного (не навстречу кулаку)
    # (колени на досках: бедро 20° вперёд, голень назад — таз ниже на 4 px)
    DUCK = ov(fight._add(DB, {"chest": (18, 0, 0), "head": (-16, 0, 0)}),
              {"leg_up.R": (-20, 0, 0), "leg_lo.R": (110, 0, 0),
               "leg_up.L": (-26, 0, 0), "leg_lo.L": (116, 0, 0), "drop": 3.97})
    # бьёт в корпус: корпус прямой, колени согнуты (плечо ниже — рука горизонтальна)
    DBP = fight._add(DB, {"chest": (-10, 0, 0), "head": (-4, 0, 0), "drop": 1.5,
                          "leg_up.R": (-8, 0, 0), "leg_lo.R": (12, 0, 0),
                          "leg_up.L": (-8, 0, 0), "leg_lo.L": (12, 0, 0)})
    DBF = fight._add(DB, {"chest": (-6, 0, 0), "head": (-4, 0, 0)})   # в лицо
    # блок: предплечья перед лицом, голова не подаётся вперёд
    GUARD = fight._add(DB, {"chest": (-2, 0, 0), "head": (-6, 0, 0),
                            "arm_up.R": (-62, 0, 30), "arm_lo.R": (-122, 0, 0),
                            "arm_up.L": (-62, 0, -30), "arm_lo.L": (-122, 0, 0), "drop": 0.3})
    a.pose(F0, "idle", extra=DB)
    a.pose(f_jab - 3, "idle", extra=GUARD, easing="EASE_OUT")
    a.pose(f_jab + 1, "idle", extra=fight._add(GUARD, {"chest": (-6, 0, 0), "drop": -0.2}))
    a.pose(f_jab + 6, "idle", extra=DB, easing="EASE_IN_OUT")
    sfx.at(f_jab, "entity/player/attack/knockback", obj=a.rig, vol=0.5)
    a.pose(f_hook - 6, "idle", extra=DUCK, easing="EASE_OUT")
    a.pose(f_hook + 1, "idle", extra=DUCK)
    fight.punch(a, T_DJAB, "jab", base=DBP, recover=False)
    fight.punch(a, T_DCROSS, "cross", base=DBP, recover=False)
    fight.punch(a, T_UPPER, "uppercut_dip", base=DBP)
    # ногой в живот — отлетает и едет назад по мокрым доскам
    fight.hit(a, f_pk, "body", side="L", power=1.4, back=0.0, base=DB, recover=4,
              seed=186007)
    # низкий выпад: правая нога впереди, левое колено почти на досках, кулаки
    # у лица — так и едет
    SLIDE_P = ov(anim.POSES["crouch"], {
        "chest": (48, 12, 0), "head": (-34, -8, 0),
        "arm_up.R": (-60, 0, 12), "arm_lo.R": (-70, 0, 0),
        "arm_up.L": (-40, 0, -30), "arm_lo.L": (-50, 0, 0),
        "leg_up.R": (-70, 0, -12), "leg_lo.R": (70, 0, 0),
        "leg_up.L": (-5, 0, 20), "leg_lo.L": (95, 0, 0), "drop": 3.5})
    a.pose(f_pk + 4, SLIDE_P, easing="EASE_OUT")
    a.pose(f_pk + 6, SLIDE_P, easing="EASE_IN_OUT")   # (hit ставил тут стойку — выпрямлялся)
    # в выпаде до T_DUP − 7, потом встаёт (раньше «встаёт» и «выпад» шли вперемешку)
    a.pose(T_DUP - 7, fight._add(SLIDE_P, {"chest": (-6, 0, 0)}), easing="EASE_IN_OUT")
    p0 = Vector(a._loc)
    for i in range(SLIDE + 1):
        u = i / SLIDE
        p = p0.lerp(slide_to, 1.0 - (1.0 - u) ** 2.2)
        a.place(f_pk + i, tuple(p), turn=t_d, interp="LINEAR")
    a.pose(T_DUP - 3, fight._add(DB, {"drop": 1.5, "chest": (10, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_DUP, "idle", extra=DB, easing="EASE_OUT")
    # размашистый — нырок, выпрямился с ударами
    a.pose(f_hay - 7, "idle", extra=DUCK, easing="EASE_OUT")
    a.pose(f_hay + 1, "idle", extra=fight._add(DUCK, {"chest": (6, 0, 0)}))
    fight.punch(a, T_DJAB2, "jab", base=DBF, speed=1.1, recover=False)
    fight.punch(a, T_DCROSS2, "cross", base=DBF, recover=False)
    fight.punch(a, T_KICK, "kick", base=fight._add(DBF, {"leg_up.R": (-20, 0, 0)}))
    a.pose(f_k + 14, "idle", extra=DB, easing="EASE_IN_OUT")
    # дышит тяжело, опускает кулаки
    TIRED = fight._add(anim.POSES["stand"], {**S9.WIDE, "chest": (14, 0, 0), "head": (6, 0, 0),
                                             "arm_up.R": (-14, 0, -8), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-14, 0, 8), "arm_lo.L": (-30, 0, 0)})
    a.pose(T_LOWER - 10, "idle", extra=fight._add(DB, {"chest": (6, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_LOWER, TIRED, easing="EASE_IN_OUT")
    a.pose(T_LOWER + 9, fight._add(TIRED, {"chest": (6, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(F1, TIRED, easing="EASE_IN_OUT")
    a.face(F0, brows="angry", mouth=0.0, lids=0.15)
    a.face(f_pk + 1, brows="up", lids=0.7, mouth=0.8)
    a.face(T_DUP, brows="angry", lids=0.1, mouth=0.2)
    a.face(f_k, brows="angry", lids=0.0, mouth=0.7)
    a.face(T_LOWER, brows="angry", lids=0.4, mouth=0.4)
    a.life(F0, F1, seed=186010, amount=0.2, blinks=True, gaze=False)

    hb.finish()
    a.finish()
    # нырки и выпад: «drop» глубже, чем дают согнутые ноги — колени и стопы на
    # досках, а не в них (корпус поднимается ровно настолько)
    # (в скольжении по доскам — низ тела ровно на них)
    up_d = max(a.lift_contact(F0, f_pk + 1, smooth=1),
               a.lift_contact(f_pk + 2, f_pk + SLIDE + 3, snap=True),
               a.lift_contact(f_pk + SLIDE + 4, F1, smooth=1))
    print(f"S9_186 1DEX1 на досках: подъём до {up_d * 100:.1f} см")
    # под размашистый — нырок с отходом назад (колени на досках не дают
    # уйти ниже), потом обратно на удары
    shift_from(a, k * 0.22, f_hay - 7, f_hay - 1, back=(f_hay + 3, T_DJAB2 - 1))

    # ================= касания (по порядку во времени) =================
    _BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    log = []
    # 1. прямой Херобрина — в предплечья блока (ближняя к нему грань)
    def block_pt(f):
        """Кулак — в ту точку предплечий блока, что дальше всех выдвинута к
        Херобрину (иначе его рука входит в руки 1DEX1)."""
        sc.frame_set(f)
        c_hb = wpt(hb, "chest", (0.0, 0.0, 1.3))
        c_a = wpt(a, "chest", (0.0, 0.0, 1.3))
        n = (c_hb - c_a).normalized()
        best = None
        for sd in ("L", "R"):
            x0 = 0.352 if sd == "L" else -0.352
            for xx in (x0 - 0.125, x0, x0 + 0.125):
                for yy in (-0.125, 0.0, 0.125):
                    for zz in (0.78, 0.84):
                        p_ = wpt(a, f"arm_lo.{sd}", (xx, yy, zz))
                        if best is None or p_.dot(n) > best.dot(n):
                            best = p_
        return best + n * GAP
    log.append(("прямой в блок: подшаг, промах, вход", connect(hb, "L", f_jab, block_pt, a, ramp=4,
                                                         back=(f_jab + 4, f_jab + 10))))
    # 2. боковой — мимо головы (нырок)
    log.append(("боковой мимо головы, зазор", min_gap(hb, "L", a, range(f_hook - 5, f_hook + 5))))
    # 3–5. 1DEX1: живот, корпус, подбородок (торец кулака снизу в край челюсти)
    sc.frame_set(f_dj)
    def at_torso(z, x):
        return lambda f: (sc.frame_set(f),
                          torso_front(hb, hb.rig.matrix_world.translation.z + z, x))[1]
    # левой — в правый бок груди Херобрина, правой — в левый (как встают кулаки)
    log.append(("левой в грудь: подшаг, промах, вход", connect(a, "L", f_dj, at_torso(1.12, -0.17), hb)))
    log.append(("правой в корпус: подшаг, промах, вход", connect(a, "R", f_dc, at_torso(1.08, 0.17), hb)))
    log.append(("апперкот: подшаг, промах, вход", connect(
        a, "R", f_up, lambda f: (sc.frame_set(f), wpt(hb, "head", (0.0, -0.31, 1.376 - GAP)))[1],
        hb)))
    # 6. нога Херобрина — в живот 1DEX1 (подшаг)
    log.append(("толчок ногой: подшаг, промах, вход", kick_shift(hb, "R", f_pk, a, ramp=8,
                                                          back=(T_RUN2, f_stop))))
    # Херобрин добегает ровно на R_HAY от того места, где 1DEX1 на самом деле
    sc.frame_set(f_stop)
    want = S9.root(a, f_stop) - k * R_HAY
    have = S9.root(hb, f_stop)
    d_shift = Vector(((want - have).x, (want - have).y, 0.0))
    shift_from(hb, d_shift, T_RUN2, f_stop)
    # 8. размашистый — над нырком
    log.append(("размашистый мимо головы, зазор", min_gap(hb, "L", a, range(f_hay - 6, f_hay + 6))))
    # 9–11. 1DEX1: левой, правой в лицо, ногой в живот (подшаг)
    log.append(("левой в лицо: подшаг, промах, вход", connect(
        a, "L", f_dj2, lambda f: (sc.frame_set(f), wpt(hb, "head", (-0.10, -0.264 - GAP, 1.5)))[1],
        hb)))
    log.append(("правой в лицо: подшаг, промах, вход", connect(
        a, "R", f_dc2, lambda f: (sc.frame_set(f), wpt(hb, "head", (0.10, -0.264 - GAP, 1.52)))[1],
        hb)))
    log.append(("ногой в живот: подшаг, промах, вход", kick_shift(a, "R", f_k, hb)))

    # Херобрина отбрасывает — пятится к TNT (после подшага: от точки удара)
    sc.frame_set(f_k)
    p_hit = S9.root(hb, f_k)
    path = []
    n_st = STAGGER + 4
    for i in range(n_st + 1):
        u = i / n_st
        e = 1.0 - (1.0 - u) ** 1.8
        path.append(p_hit.lerp(knee_at, e))

    def stagger_delta(f):
        i = int(round(f - f_k))
        if i <= 0:
            return Vector()
        return path[min(i, n_st)] - p_hit
    for i in range(n_st + 1):
        hb.place(f_k + i, tuple(path[i]), turn=t_h, interp="LINEAR")
    sc.frame_set(T_KNEES)

    # ================= кровь, брызги, звук =================
    sc.frame_set(f_up + 1)
    mouth = wpt(hb, "head", (0.0, -0.27, 1.47))
    blood.spurt("UpperBlood", tuple(mouth), f_up + 1, direction=tuple(-k * 0.4 + UP * 0.9),
                count=14, speed=(1.5, 3.2), spread=30.0, seed=186020)
    blood.hurt(hb, f_up + 1, dur=8, strength=0.5)
    sc.frame_set(f_dc2 + 1)
    nose = wpt(hb, "head", (0.0, -0.27, 1.6))
    blood.spurt("NoseBlood", tuple(nose), f_dc2 + 1, direction=tuple(-k * 0.8 + UP * 0.3),
                count=12, speed=(1.2, 2.8), spread=34.0, seed=186021)
    blood.hurt(hb, f_dc2 + 1, dur=8, strength=0.45)
    blood.hurt(a, f_pk + 1, dur=8, strength=0.3)
    for i, f in enumerate(range(f_pk + 1, f_pk + SLIDE, 3)):
        sc.frame_set(f)
        r = S9.root(a, f)
        S9.splash(f"SlideSpray{i}", Vector((r.x, r.y, Z)), f, count=12, size=(0.12, 0.3),
                  seed=186030 + i, view=view)
        sfx.at(f, "step/wood1" if i % 2 == 0 else "step/wood3", obj=a.rig, vol=0.5, pitch=0.7)
    sc.frame_set(T_KNEES)
    S9.splash("KneesSplash", Vector((knee_at.x, knee_at.y, Z)), T_KNEES, count=14,
              seed=186040, view=view)
    sfx.at(T_KNEES, "step/wood3", obj=hb.rig, vol=0.8, pitch=0.7)
    sfx.at(T_KNEES, "damage/hit2", obj=hb.rig, vol=0.5, pitch=0.6)
    for f in (f_jab,):
        sfx.at(f, "item/shield/block1", obj=a.rig, vol=0.25, pitch=1.4)
    for kk, gg in enumerate(range(F0, F1, 4)):
        sc.frame_set(gg)
        sp = stump.matrix_world.translation.copy()
        particles.burst(f"StumpSm{kk}", tuple(sp), gg, kind="dark_smoke", count=2,
                        speed=(0.2, 0.5), life=(18, 30), size=(0.12, 0.3), gravity=-0.8,
                        camera=view, seed=186100 + kk, radius=0.04)

    # ================= камеры =================
    # сбоку — строго поперёк линии боя (side_v), чтобы двое не слипались в кадре
    def mid_at(f):
        sc.frame_set(f)
        return S9.root(hb, f).lerp(S9.root(a, f), 0.5)
    m0 = mid_at(T_JAB)
    # A: сбоку с востока
    look.camera_move(cams["A"], [
        (F0, tuple(m0 + side_v * 4.0 + k * 0.2 + UP * 1.3), tuple(m0 + UP * 1.1), 30),
        (CUT_B - 1, tuple(m0 + side_v * 3.8 + k * 0.3 + UP * 1.25), tuple(m0 + k * 0.1 + UP * 1.05),
         31),
    ], shake=0.012, seed=CAM_SEED, ease="AUTO")
    # B: сбоку, ниже и ближе — живот, корпус, апперкот снизу в подбородок
    m1 = mid_at(f_up)
    look.camera_move(cams["B"], [
        (CUT_B, tuple(m1 + side_v * 2.9 + UP * 0.75), tuple(m1 + UP * 1.2), 28),
        (CUT_C - 1, tuple(m1 + side_v * 2.8 - k * 0.2 + UP * 0.7), tuple(m1 - k * 0.15 + UP * 1.35),
         28),
    ], shake=0.012, seed=CAM_SEED + 1, ease="AUTO")
    S5.jolt(cams["B"], f_up, amp=0.03, dur=5, seed=CAM_SEED + 2)
    # C: сбоку (с той же восточной стороны, линию не пересекаем), низко у досок:
    # толчок ногой и 1DEX1 едет назад — камера ведёт его панорамой
    sc.frame_set(f_pk + SLIDE)
    s_end = S9.root(a, f_pk + SLIDE)
    m_pk = mid_at(f_pk)
    pc = m_pk.lerp(s_end, 0.5) + side_v * 3.3 - k * 0.3 + UP * 0.5
    look.camera_move(cams["C"], [
        (CUT_C, tuple(pc), tuple(m_pk + UP * 0.95), 26),
        (f_pk + 2, tuple(pc + k * 0.05), tuple(m_pk + k * 0.2 + UP * 0.9), 26),
        (CUT_D - 1, tuple(pc + k * 0.5 + UP * 0.05), tuple(s_end - k * 0.5 + UP * 0.85), 27),
    ], shake=0.01, seed=CAM_SEED + 3, ease="AUTO")
    S5.jolt(cams["C"], f_pk, amp=0.03, dur=5, seed=CAM_SEED + 4)
    # D: сбоку — бег, нырок, удары, нога
    m2 = mid_at(f_hay)
    look.camera_move(cams["D"], [
        (CUT_D, tuple(m2 + side_v * 4.2 - k * 0.8 + UP * 1.25), tuple(m2 - k * 0.6 + UP * 1.05), 28),
        (CUT_E - 1, tuple(m2 + side_v * 3.6 + UP * 1.2), tuple(m2 + UP * 1.0), 30),
    ], shake=0.012, seed=CAM_SEED + 5, ease="AUTO")
    S5.jolt(cams["D"], f_k, amp=0.035, dur=6, seed=CAM_SEED + 6)
    # E: из-за спины 1DEX1, издали — Херобрин падает на колени у TNT
    sc.frame_set(f_k)
    dk_ = S9.root(a, f_k)
    fw_d = -k
    right_d = Vector((fw_d.y, -fw_d.x, 0.0))
    look.camera_move(cams["E"], [
        (CUT_E, tuple(dk_ + k * 3.3 + right_d * 1.9 + UP * 1.9),
         tuple(knee_at.lerp(dk_, 0.45) + UP * 0.85), 30),
        (F1, tuple(dk_ + k * 3.5 + right_d * 1.8 + UP * 1.85),
         tuple(knee_at.lerp(dk_, 0.25) + UP * 0.75), 32),
    ], shake=0.006, seed=CAM_SEED + 7, ease="AUTO")

    near = min(((S9.root(hb, f) - S9.root(a, f)).xy.length, f) for f in range(F0, F1 + 1))
    print(f"S9_186 ближе всего корни: {near[0]:.2f} м (кадр {near[1]})")
    sc.frame_set(F1)
    for nm_, act in (("1DEX1", a), ("Херобрин", hb)):
        r_ = S9.root(act, F1)
        print(f"S9_186 конец: {nm_} в ({r_.x:.3f}, {r_.y:.3f}), поворот "
              f"{act._turn:.1f}°")
    for nm, v in log:
        if isinstance(v, tuple):
            print(f"S9_186 {nm}: " + ", ".join(
                f"{x:.3f}" if isinstance(x, float) else str(x) for x in v))
        else:
            print(f"S9_186 {nm}: промах {v:.3f} м")
    print(f"S9_186 удары: блок {f_jab}, боковой {f_hook}, живот {f_dj}, корпус {f_dc}, "
          f"апперкот {f_up}, нога {f_pk}, размашистый {f_hay}, лицо {f_dj2}/{f_dc2}, "
          f"нога {f_k}, колени {T_KNEES} в {tuple(round(c, 2) for c in knee_at)}; "
          f"Херобрин добежал к {f_stop}")
    _ = (tnt, axe, rnd, stagger_delta)
    return dict(frames=(F0, F1))
