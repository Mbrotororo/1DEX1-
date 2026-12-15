"""Оружие «живое» вне боя: персонаж не держит меч/топор/лук в одной позе, а
время от времени что-то с ним делает: осматривает лезвие, крутит в кисти,
подбрасывает и ловит, постукивает по ладони, лениво взмахивает.

    from mcfilm import fidget
    fidget.weapon_idle(a, axe, F0, F1, side="R", seed=3)     # до a.finish()

Движения ставятся только в «свободные окна»: персонаж стоит на месте, и у руки
(и головы) нет своих ключей внутри окна — сцена важнее. Все смещения
добавляются к тому, что уже есть (поза шота), поэтому до и после окна ничего
не меняется. Предмет вращается вокруг оси кисти (как items.regrip), повороты
кватернионом без «перескоков».
"""

import math
import random

from mathutils import Quaternion, Vector

from . import tex

R = math.radians


# ---------------------------------------------------------------------------
# Движения: (длительность в кадрах, ключи). Ключ: (t 0..1, {кость: Δ°}, хват°,
# подброс (м вверх) или None, взгляд глаз -1/0/1 или None). Сторона — правая;
# для левой руки оси Y, Z и имена костей зеркалятся.
# ---------------------------------------------------------------------------

MOVES = {
    # осмотреть: предплечье вперёд — топор стоит торчком перед лицом; повернуть
    # одной стороной, другой; голова наклонена к лезвию
    "inspect": (74, [
        (0.20, {"arm_up.R": (-30, 0, 18), "arm_lo.R": (-64, 0, 0), "head": (10, -12, 0)}, 40, None, -1),
        (0.40, {"arm_up.R": (-32, 0, 20), "arm_lo.R": (-66, 0, 0), "head": (12, -8, 4)}, 12, None, -1),
        (0.62, {"arm_up.R": (-30, 0, 16), "arm_lo.R": (-64, 0, 0), "head": (8, -15, -3)}, 70, None, 0),
        (0.80, {"arm_up.R": (-26, 0, 12), "arm_lo.R": (-56, 0, 0), "head": (5, -8, 0)}, 48, None, 0),
    ]),
    # крутануть в кисти два раза: рука чуть в сторону, топор вращается сбоку от неё
    "twirl": (36, [
        (0.14, {"arm_up.R": (-26, 0, -12), "arm_lo.R": (-30, 0, 0)}, 0, (0, 0.08, 0.04), None),
        (0.22, {"arm_up.R": (-28, 0, -12), "arm_lo.R": (-34, 0, 0)}, 90, (0, 0.15, 0.06), None),
        (0.30, {}, 180, (0, 0.15, 0.06), None),
        (0.38, {}, 270, (0, 0.15, 0.06), None),
        (0.46, {"arm_lo.R": (-28, 0, 0)}, 360, (0, 0.15, 0.06), None),
        (0.54, {}, 450, (0, 0.15, 0.06), None),
        (0.62, {}, 540, (0, 0.15, 0.06), None),
        (0.70, {}, 630, (0, 0.15, 0.06), None),
        (0.80, {"arm_up.R": (-22, 0, -10), "arm_lo.R": (-28, 0, 0)}, 720, (0, 0.12, 0.04), None),
        (0.90, {"arm_up.R": (-12, 0, -8), "arm_lo.R": (-16, 0, 0)}, 720, (0, 0.06, 0.02), None),
    ]),
    # подбросить и поймать (два оборота в воздухе) — вверх и чуть вперёд, голова следит
    "toss": (40, [
        (0.12, {"arm_up.R": (-28, 0, -8), "arm_lo.R": (-50, 0, 0)}, 40, (0, 0, 0), None),
        (0.22, {"arm_up.R": (-24, 0, -8), "arm_lo.R": (-40, 0, 0), "head": (6, 0, 0)}, 40, (0, 0, 0), None),
        (0.30, {"arm_up.R": (-34, 0, -8), "arm_lo.R": (-36, 0, 0), "head": (-6, -4, 0)}, 160,
         (0.30, 0.10, 0.30), None),
        (0.40, {"head": (-18, -6, 0)}, 340, (0.55, 0.12, 0.36), None),
        (0.50, {"head": (-22, -6, 0)}, 490, (0.64, 0.12, 0.38), None),
        (0.60, {"head": (-12, -4, 0)}, 640, (0.44, 0.11, 0.34), None),
        (0.68, {"arm_up.R": (-32, 0, -8), "arm_lo.R": (-36, 0, 0), "head": (2, 0, 0)}, 760,
         (0.06, 0.05, 0.15), None),
        (0.76, {"arm_up.R": (-22, 0, -6), "arm_lo.R": (-38, 0, 0), "head": (6, 0, 0)}, 750, (0, 0, 0), None),
        (0.86, {"arm_up.R": (-16, 0, -4), "arm_lo.R": (-28, 0, 0)}, 735, (0, 0, 0), None),
    ]),
    # плашмя постучать по ладони другой руки
    "tap": (58, [
        (0.18, {"arm_up.R": (-34, 0, 14), "arm_lo.R": (-50, 0, 0), "arm_up.L": (-34, 0, -16),
                "arm_lo.L": (-62, 0, 0), "head": (18, -4, 0)}, -62, None, 0),
        (0.30, {"arm_lo.R": (-40, 0, 0)}, -62, None, None),
        (0.38, {"arm_lo.R": (-52, 0, 0)}, -62, None, None),
        (0.48, {"arm_lo.R": (-40, 0, 0)}, -62, None, None),
        (0.56, {"arm_lo.R": (-52, 0, 0)}, -62, None, None),
        (0.66, {"arm_lo.R": (-40, 0, 0)}, -62, None, None),
        (0.74, {"arm_up.R": (-32, 0, 12), "arm_lo.R": (-52, 0, 0), "arm_up.L": (-30, 0, -14),
                "arm_lo.L": (-58, 0, 0), "head": (12, -4, 0)}, -62, None, None),
    ]),
    # лениво взмахнуть: «восьмёрка» в воздухе, в стороне от тела
    "swish": (30, [
        (0.20, {"arm_up.R": (-50, 0, -14), "arm_lo.R": (-22, 0, 0), "chest": (0, -6, 0)}, 30, None, None),
        (0.45, {"arm_up.R": (-22, 0, -26), "arm_lo.R": (-14, 0, 0), "chest": (0, 7, 0)}, 0, None, None),
        (0.68, {"arm_up.R": (-40, 0, -18), "arm_lo.R": (-20, 0, 0), "chest": (0, -3, 0)}, 26, None, None),
    ]),
    # лук: подёргать тетиву пальцами (лук в левой, тетива — правой рукой)
    "pluck": (60, [
        (0.20, {"arm_up.L": (-58, 0, 10), "arm_lo.L": (-24, 0, 0), "arm_up.R": (-56, 0, -24),
                "arm_lo.R": (-48, 0, 0), "head": (14, 10, 0)}, 0, None, 1),
        (0.34, {"arm_lo.R": (-40, 0, 0)}, 0, None, None),
        (0.44, {"arm_lo.R": (-50, 0, 0)}, 0, None, None),
        (0.56, {"arm_lo.R": (-40, 0, 0)}, 0, None, None),
        (0.76, {"arm_up.L": (-50, 0, 8), "arm_lo.L": (-22, 0, 0), "arm_up.R": (-40, 0, -16),
                "arm_lo.R": (-40, 0, 0), "head": (8, 6, 0)}, 0, None, 0),
    ]),
}

DEFAULT = {"axe": ("inspect", "twirl", "toss", "swish"),
           "sword": ("inspect", "twirl", "swish"),
           "bow": ("inspect", "pluck", "twirl"),
           "spear": ("inspect", "twirl"),
           "trident": ("inspect", "twirl")}

ARM_BONES = ("arm_up.R", "arm_lo.R", "arm_up.L", "arm_lo.L")

# поправка хвата (°) для «спокойных» ключей по типу предмета (подобрано
# проверкой ItemCheck: у меча гарда, ей нужно ещё +20°)
GRIP_OFFSET = {"sword": 20.0}


def _kind(ob):
    nm = ob.name.lower() + " " + " ".join(m.name for m in ob.data.materials if m)
    for k in ("sword", "axe", "bow", "spear", "trident"):
        if k in nm:
            return k
    return "sword"


def _mirror(bone, d):
    if bone.endswith(".R"):
        bone = bone[:-2] + ".L"
    elif bone.endswith(".L"):
        bone = bone[:-2] + ".R"
    return bone, (d[0], -d[1], -d[2])


def _moves_for(ob):
    return DEFAULT.get(_kind(ob), DEFAULT["sword"])


# ---------------------------------------------------------------------------
# Поворот предмета в кулаке — кватернионом, с непрерывностью знака
# ---------------------------------------------------------------------------

def _item_q0(ob):
    if "_grip_q" not in ob:
        ob.rotation_mode = "QUATERNION"
        ob["_grip_q"] = list(ob.rotation_quaternion)
    return Quaternion(ob["_grip_q"])


def _key_item(ob, frame, angle, loc=None):
    q0 = _item_q0(ob)
    q = Quaternion((1.0, 0.0, 0.0), R(angle)) @ q0
    prev = ob.get("_fid_prev")
    if prev is not None and Quaternion(prev).dot(q) < 0:
        q = -q
    ob["_fid_prev"] = list(q)
    ob.rotation_quaternion = q
    ob.keyframe_insert("rotation_quaternion", frame=frame)
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=frame)


# ---------------------------------------------------------------------------
# Окна
# ---------------------------------------------------------------------------

def _val(a, bone, frame):
    path = f'pose.bones["{bone}"].rotation_euler'
    fcs = {f.array_index: f for f in tex.fcurves(a.rig) if f.data_path == path}
    return tuple(math.degrees(fcs[i].evaluate(frame)) if i in fcs else 0.0 for i in range(3))


def _keys_inside(a, bone, s, e):
    path = f'pose.bones["{bone}"].rotation_euler'
    for fc in tex.fcurves(a.rig):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if s < kp.co[0] < e:
                    return True
    return False


def _still(a, s, e):
    fcs = [f for f in tex.fcurves(a.rig) if f.data_path == "location"]
    if not fcs:
        return True
    for f in fcs:
        vals = [f.evaluate(s + (e - s) * k / 6) for k in range(7)]
        if max(vals) - min(vals) > 0.02:
            return False
    return True


# ---------------------------------------------------------------------------
# Главное
# ---------------------------------------------------------------------------

def weapon_idle(a, ob, f0, f1, *, side="R", seed=0, moves=None, gap=(40, 130), amount=1.0,
                first=(8, 40), log=True):
    """Расставить живые движения с оружием ob (в руке side) между f0 и f1.
    moves — имена из MOVES (по умолчанию — по типу предмета), gap — пауза между
    движениями (кадры), amount — сила (0,5 — сдержанно, для строя рыцарей).
    Возвращает список (движение, начало, конец)."""
    if ob is None:
        return []
    rnd = random.Random(seed)
    names = list(moves or _moves_for(ob))
    other = "L" if side == "R" else "R"
    done = []
    f = f0 + rnd.randint(*first)
    last = None
    while f < f1 - 20:
        cand = [m for m in names if m != last] or names
        rnd.shuffle(cand)
        placed = False
        for name in cand:
            dur, keys = MOVES[name]
            dur = int(dur * rnd.uniform(0.9, 1.15))
            s, e = f, f + dur
            if e > f1 - 2:
                continue
            bones = set()
            for _t, d, *_r in keys:
                for b in d:
                    b2 = _mirror(b, (0, 0, 0))[0] if side == "L" else b
                    bones.add(b2)
            if not _still(a, s, e):
                continue
            if any(_keys_inside(a, b, s, e) for b in bones):
                continue
            if name == "pluck" and side != "L":
                continue              # лук держат в левой
            _apply(a, ob, name, s, e, keys, side, amount, rnd)
            done.append((name, s, e))
            last = name
            f = e + rnd.randint(*gap)
            placed = True
            break
        if not placed:
            f += 12
    if log:
        print(f"[fidget] {ob.name}: " + ", ".join(f"{n} {s}-{e}" for n, s, e in done), flush=True)
    return done


def _apply(a, ob, name, s, e, keys, side, amount, rnd):
    import bpy
    dur = e - s
    # кости движения (с зеркалом), их значения в начале и в конце окна
    bones = []
    for _t, d, *_r in keys:
        for b in d:
            bb = _mirror(b, (0, 0, 0))[0] if side == "L" else b
            if bb not in bones and bb in a.bones:
                bones.append(bb)
    v_s = {b: _val(a, b, s) for b in bones}
    v_e = {b: _val(a, b, e) for b in bones}
    for b in bones:
        a.bone_rot(b, s, v_s[b])
        a.bone_rot(b, e, v_e[b])
    # предмет: исходный хват в начале и в конце
    q_ang = 0.0
    _key_item(ob, s, 0.0)
    toss = any(k[3] is not None for k in keys)
    base_loc = Vector(ob.location)
    basis = None
    if toss:
        # (вверх, наружу, вперёд) мира → оси родителя предмета (кость кисти)
        sc = bpy.context.scene
        keep = sc.frame_current
        sc.frame_set(s)
        Q = ob.matrix_world @ ob.matrix_basis.inverted()
        inv = Q.to_3x3().inverted()
        rw = a.rig.matrix_world.to_3x3().normalized()
        left, fwd = rw @ Vector((1, 0, 0)), rw @ Vector((0, -1, 0))
        out = -left if side == "R" else left
        basis = (inv @ Vector((0.0, 0.0, 1.0)), inv @ out, inv @ fwd)
        sc.frame_set(keep)
        ob.location = base_loc
        ob.keyframe_insert("location", frame=s)
    for t, d, ang, lift, eyes in keys:
        fr = s + max(1, round(t * dur))
        k = 1.0
        for b0, dd in d.items():
            b, dd = _mirror(b0, dd) if side == "L" else (b0, dd)
            if b not in a.bones:
                continue
            base = tuple(v_s[b][i] + (v_e[b][i] - v_s[b][i]) * t for i in range(3))
            a.bone_rot(b, fr, tuple(base[i] + dd[i] * amount * k for i in range(3)),
                       easing="EASE_IN_OUT")
        if ang is not None:
            q_ang = ang * (1.0 if abs(ang) >= 360 else amount)
            if name in ("inspect", "swish", "tap"):
                q_ang += GRIP_OFFSET.get(_kind(ob), 0.0)
            loc = None
            if lift is not None and basis is not None:
                lu, lo_, lf = lift if isinstance(lift, tuple) else (lift, 0.0, 0.0)
                loc = base_loc + (basis[0] * lu + basis[1] * lo_ + basis[2] * lf) * amount
            _key_item(ob, fr, q_ang, loc)
        if eyes is not None and hasattr(a, "look"):
            a.look(fr, eyes if side == "R" else -eyes)
    # конец: хват как был (кратный 720 — тот же кватернион, знак держим)
    end_ang = round(q_ang / 720.0) * 720.0 if abs(q_ang) >= 300 else 0.0
    _key_item(ob, e, end_ang, base_loc if toss else None)
    if hasattr(a, "look"):
        a.look(e, 0)


# ---------------------------------------------------------------------------
# Удобства для шотов
# ---------------------------------------------------------------------------

WEAPON_KINDS = ("sword", "axe", "bow", "spear", "trident")


def held(a, side="R"):
    """Оружие в руке side персонажа a (предмет, прикреплённый к кости hand.side).
    Еда, щит и прочее — не оружие: None."""
    import bpy
    rig = a.rig
    for ob in bpy.data.objects:
        if ob.parent is rig and ob.parent_bone == f"hand.{side}" and ob.type == "MESH":
            nm = ob.name.lower() + " " + " ".join(m.name.lower() for m in ob.data.materials if m)
            if "shield" in nm:
                continue
            if any(k in nm for k in WEAPON_KINDS):
                return ob
    return None


def crowd(anims, f0, f1, *, seed=0, amount=0.6, gap=(90, 220), moves=None, side="R"):
    """Массовка (рыцари в строю, стража): редкие сдержанные движения оружием,
    у каждого — своё время. Вызывать до finish()."""
    out = {}
    rnd = random.Random(seed * 7919 + 13)
    span = max(30, (f1 - f0) // 2)
    for i, a in enumerate(anims):
        ob = held(a, side)
        if ob is None:
            continue
        if len(anims) > 2 and rnd.random() < 0.35:
            continue                      # не все сразу: часть строя стоит смирно
        first = (10 + rnd.randint(0, span // 2), 10 + span)
        out[ob.name] = weapon_idle(a, ob, f0, f1, side=side, seed=seed * 101 + i * 7,
                                   moves=moves, gap=gap, amount=amount, first=first)
    return out
