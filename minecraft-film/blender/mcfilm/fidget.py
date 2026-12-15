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
    # осмотреть: рука вперёд и чуть в сторону — оружие стоит торчком перед
    # лицом, на расстоянии вытянутой руки; рука поворачивает его одной
    # стороной, потом другой (поворот предплечья вокруг своей оси — Y у
    # arm_lo: кисть крутится вместе с оружием, хват в кулаке почти не
    # меняется); голова наклонена к лезвию. Поза подобрана перебором (posegrip):
    # у рыцаря в броне с мечом и у 1DEX1 с топором кисть свободна от −80° до 80°
    "inspect": (74, [
        (0.18, {"arm_up.R": (-46, 0, -19), "arm_lo.R": (-30, -60, 0), "head": (8, -12, 0)}, 46, None, -1),
        (0.38, {"arm_up.R": (-47, 0, -19), "arm_lo.R": (-31, -66, 0), "head": (10, -10, 3)}, 44, None, -1),
        (0.60, {"arm_up.R": (-46, 0, -18), "arm_lo.R": (-30, 55, 0), "head": (8, -16, -3)}, 48, None, 0),
        (0.78, {"arm_up.R": (-44, 0, -17), "arm_lo.R": (-28, 62, 0), "head": (6, -10, 0)}, 46, None, 0),
    ]),
    # крутануть «пропеллером» два раза: предплечье вперёд и чуть наружу, оружие
    # вращается вокруг оси предплечья (MOVE_AXIS), рукоять всё время в кулаке;
    # кисть ведёт вращение: предплечье поворачивается за клинком на ±50°
    # (Y у arm_lo), остальное прокручивают пальцы (угол хвата = полный − кисть);
    # клинок наклонён от локтя (MOVE_PRE) — круг раскрыт конусом вперёд, от тела.
    # Поза подобрана перебором (fidgetscan): у рыцаря в броне с железным мечом,
    # деревянным мечом и алмазным топором клинок не входит ни в голову, ни в
    # грудь, ни в ноги, ни в плечо на всех кадрах (запас ±10° по хвату)
    "twirl": (36, [
        (0.14, {"arm_up.R": (-32, 0, -20), "arm_lo.R": (-30, 0, 0)}, 0, None, None),
        (0.22, {"arm_up.R": (-34, 0, -20), "arm_lo.R": (-32, 50, 0)}, 40, None, None),
        (0.30, {"arm_lo.R": (-31, 0, 0)}, 180, None, None),
        (0.38, {"arm_lo.R": (-30, -50, 0)}, 320, None, None),
        (0.46, {"arm_lo.R": (-28, 0, 0)}, 360, None, None),
        (0.54, {"arm_lo.R": (-28, 50, 0)}, 400, None, None),
        (0.62, {"arm_lo.R": (-27, 0, 0)}, 540, None, None),
        (0.70, {"arm_lo.R": (-26, -50, 0)}, 680, None, None),
        (0.80, {"arm_up.R": (-30, 0, -19), "arm_lo.R": (-24, 0, 0)}, 720, None, None),
        (0.90, {"arm_up.R": (-14, 0, -12), "arm_lo.R": (-14, 0, 0)}, 720, None, None),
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
    # лениво взмахнуть: «восьмёрка» в воздухе, в стороне от тела; восьмёрку
    # рисует кисть — предплечье поворачивается туда-обратно вместе с клинком
    "swish": (30, [
        (0.20, {"arm_up.R": (-50, 0, -14), "arm_lo.R": (-22, 32, 0), "chest": (0, -6, 0)}, 20, None, None),
        (0.45, {"arm_up.R": (-22, 0, -26), "arm_lo.R": (-14, -32, 0), "chest": (0, 7, 0)}, 0, None, None),
        (0.68, {"arm_up.R": (-40, 0, -18), "arm_lo.R": (-20, 24, 0), "chest": (0, -3, 0)}, 16, None, None),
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

# ось поворота предмета в кулаке (кость кисти: X — вбок, Y — вдоль предплечья);
# по умолчанию X. Движения с полной амплитудой (amount их не ослабляет):
# у «пропеллера» рука должна стоять предплечьем вперёд, иначе круг заденет тело
MOVE_AXIS = {"twirl": (0.0, 1.0, 0.0)}
MOVE_FULL = {"twirl"}
# Перед вращением вокруг оси предплечья клинок наклоняется от локтя на столько
# градусов (сверх наклона хвата): круг раскрывается конусом ВПЕРЁД, от тела.
# Без этого конус смотрит назад, к локтю, и клинок проходит по груди и голове.
MOVE_PRE = {"twirl": 30.0}

# «toss» (подбросить) по умолчанию не ставится: оружие всегда в кулаке
DEFAULT = {"axe": ("inspect", "twirl", "swish"),
           "sword": ("inspect", "twirl", "swish"),
           "bow": ("inspect", "pluck", "twirl"),
           "spear": ("inspect", "twirl"),
           "trident": ("inspect", "twirl")}

# ---------------------------------------------------------------------------
# Положения ношения: оружие не висит всё время в одном хвате — персонаж то
# опускает его остриём к земле, то держит опущенным вперёд, то поднимает
# клинок перед собой и смотрит на него, то выставляет вперёд. Положение
# держится долго (с лёгким покачиванием кисти), вход и выход — плавные.
# Рука оружия — абсолютные углы (подобраны перебором поз и хвата по хитбоксам:
# у рыцаря в железной броне и у 1DEX1, с мечом, топором и деревянным мечом
# у каждого положения свободно больше ±40° хвата — клинок не входит ни в
# голову, ни в руку, ни в ноги); прочие кости — прибавка к позе шота.
# Хват — для наклона 15° (меч); у предметов с другим наклоном поправляется.
# (кости руки оружия, хват°, прибавки, взгляд глаз)
# ---------------------------------------------------------------------------

CARRIES = {
    # остриём к земле, кончик у самой земли, рука свободно опущена
    "rest_down": ({"arm_up.R": (-12, 0, -18), "arm_lo.R": (-6, 0, 0)}, 104,
                  {"chest": (2, 0, 0), "head": (5, 0, 0)}, None),
    # опущен вперёд, остриё смотрит в землю перед собой
    "low": ({"arm_up.R": (-10, 0, -16), "arm_lo.R": (-6, 0, 0)}, 66,
            {"head": (3, -4, 0)}, None),
    # клинок вверх перед плечом, взгляд на лезвие
    "upright": ({"arm_up.R": (-50, 0, -8), "arm_lo.R": (-30, 0, 0)}, 38,
                {"head": (-8, -14, 0)}, -1),
    # выставил вперёд, будто целится
    "point": ({"arm_up.R": (-50, 0, -8), "arm_lo.R": (-6, 0, 0)}, 62,
              {"chest": (0, -6, 0), "head": (-2, -4, 0)}, None),
}

DEFAULT_CARRY = {"axe": ("rest_down", "low", "upright", "point"),
                 "sword": ("rest_down", "low", "upright", "point"),
                 # копья, косы, посохи: древком к земле, наперевес, остриём вперёд
                 "spear": ("low", "upright", "point"),
                 "trident": ("low", "upright", "point")}
# строй рыцарей: спокойные положения, без «целится»
CROWD_CARRY = ("rest_down", "low", "upright")

ARM_BONES = ("arm_up.R", "arm_lo.R", "arm_up.L", "arm_lo.L")

# Движения (MOVES) подобраны от руки в хвате «hold» (рука с оружием опущена
# вдоль тела). Если в шоте рука уже поднята (держит меч перед собой), прибавка
# к ней увела бы оружие в голову: рука оружия тогда начинает движение не
# дальше ANCHOR_LIM° от «hold» по каждой оси. Для «hold» и «idle» — без изменений.
MOVE_REF = {"arm_up.R": (-18.0, 0.0, -3.0), "arm_lo.R": (-14.0, 0.0, 0.0)}
ANCHOR_LIM = 20.0


def _anchor(bone, base, side):
    """Опора движения для кости руки оружия: base, подтянутая к «hold»."""
    ref = None
    for b0, v in MOVE_REF.items():
        b, v = _mirror(b0, v) if side == "L" else (b0, v)
        if b == bone:
            ref = v
    if ref is None:
        return base
    return tuple(ref[i] + max(-ANCHOR_LIM, min(ANCHOR_LIM, base[i] - ref[i])) for i in range(3))

# поправка хвата (°) для «спокойных» ключей по типу предмета (подобрано
# проверкой ItemCheck: у меча гарда, ей нужно ещё +20°)
GRIP_OFFSET = {"sword": 20.0}


# кастомное оружие (weapons/): к какому типу движений относится
KIND_ALIAS = (("katana", "sword"), ("greatsword", "sword"), ("lance", "spear"),
              ("scythe", "spear"), ("staff", "spear"), ("crossbow", "bow"))


def _kind(ob):
    nm = ob.name.lower() + " " + " ".join(m.name for m in ob.data.materials if m)
    for k, v in KIND_ALIAS:
        if k in nm:
            return v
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


def _carries_for(ob):
    return DEFAULT_CARRY.get(_kind(ob), ())


# ---------------------------------------------------------------------------
# Поворот предмета в кулаке — кватернионом, с непрерывностью знака
# ---------------------------------------------------------------------------

def _item_q0(ob):
    if "_grip_q" not in ob:
        ob.rotation_mode = "QUATERNION"
        ob["_grip_q"] = list(ob.rotation_quaternion)
    return Quaternion(ob["_grip_q"])


def _key_item(ob, frame, angle, loc=None, axis=(1.0, 0.0, 0.0), pre=0.0):
    q0 = _item_q0(ob)
    q = Quaternion(axis, R(angle)) @ Quaternion((1.0, 0.0, 0.0), R(pre)) @ q0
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

def weapon_idle(a, ob, f0, f1, *, side="R", seed=0, moves=None, carries=None, gap=(8, 34),
                amount=1.0, first=(6, 30), hold=(50, 130), log=True):
    """Оживить оружие ob (в руке side) между f0 и f1: положения ношения
    (CARRIES, держатся hold кадров) чередуются с движениями (MOVES: осмотреть,
    крутануть, подбросить...), между ними — короткая пауза gap в исходном хвате.
    moves / carries — имена (по умолчанию — по типу предмета; carries=() —
    только движения), amount — сила движений (0,5 — сдержанно).
    Возвращает список (имя, начало, конец)."""
    if ob is None:
        return []
    rnd = random.Random(seed)
    names = list(moves or _moves_for(ob))
    cnames = list(_carries_for(ob) if carries is None else carries)
    done = []
    f = f0 + rnd.randint(*first)
    last, last_kind = None, None
    while f < f1 - 20:
        mv = [("move", m) for m in names if m != last]
        cr = [("carry", c) for c in cnames if c != last]
        rnd.shuffle(mv)
        rnd.shuffle(cr)
        # чередовать: после положения — движение, после движения — положение
        cand = (mv + cr) if last_kind == "carry" else (cr + mv)
        placed = False
        for kind, name in cand:
            if kind == "move":
                dur, keys = MOVES[name]
                dur = int(dur * rnd.uniform(0.9, 1.15))
                bones = {(_mirror(b, (0, 0, 0))[0] if side == "L" else b)
                         for _t, d, *_r in keys for b in d}
            else:
                dur = min(rnd.randint(*hold), f1 - 2 - f)
                if dur < 40:
                    continue
                arm, _ang, extra, _eyes = CARRIES[name]
                bones = {(_mirror(b, (0, 0, 0))[0] if side == "L" else b)
                         for b in list(arm) + list(extra)}
            s, e = f, f + dur
            if e > f1 - 2:
                continue
            if not _still(a, s, e):
                continue
            if any(_keys_inside(a, b, s, e) for b in bones):
                continue
            if name == "pluck" and side != "L":
                continue              # лук держат в левой
            if kind == "move":
                _apply(a, ob, name, s, e, keys, side, amount, rnd)
            else:
                _apply_carry(a, ob, name, s, e, side, rnd)
            done.append((name, s, e))
            last, last_kind = name, kind
            f = e + rnd.randint(*gap)
            placed = True
            break
        if not placed:
            f += 12
    if log:
        print(f"[fidget] {ob.name}: " + ", ".join(f"{n} {s}-{e}" for n, s, e in done), flush=True)
    return done


def _apply_carry(a, ob, name, s, e, side, rnd):
    """Положение ношения на окне s..e: вход, долгое удержание с лёгким
    покачиванием кисти и хвата, выход в исходный хват."""
    arm, ang, extra, eyes = CARRIES[name]
    ang = ang + (float(ob.get("grip_tilt", 15.0)) - 15.0)
    dur = e - s
    t_in = min(14, max(9, dur // 6))
    t_out = min(14, max(9, dur // 6))
    tgt = {}
    for b0, v in arm.items():
        b, v = _mirror(b0, v) if side == "L" else (b0, v)
        tgt[b] = ("abs", v)
    for b0, v in extra.items():
        b, v = _mirror(b0, v) if side == "L" else (b0, v)
        tgt[b] = ("add", v)
    tgt = {b: v for b, v in tgt.items() if b in a.bones}
    v_s = {b: _val(a, b, s) for b in tgt}
    v_e = {b: _val(a, b, e) for b in tgt}

    def at(b, fr, jit=(0.0, 0.0, 0.0)):
        mode, v = tgt[b]
        u = (fr - s) / dur
        base = tuple(v_s[b][i] + (v_e[b][i] - v_s[b][i]) * u for i in range(3))
        val = v if mode == "abs" else tuple(base[i] + v[i] for i in range(3))
        return tuple(val[i] + jit[i] for i in range(3))

    for b in tgt:
        a.bone_rot(b, s, v_s[b])
        a.bone_rot(b, e, v_e[b])
    _key_item(ob, s, 0.0)
    # вход
    f_in, f_out = s + t_in, e - t_out
    for b in tgt:
        a.bone_rot(b, f_in, at(b, f_in), easing="EASE_IN_OUT")
    _key_item(ob, f_in, ang)
    if eyes is not None and hasattr(a, "look"):
        a.look(f_in, eyes if side == "R" else -eyes)
    # удержание: каждые ~22–34 кадра чуть меняет руку и поворачивает оружие
    # кистью (предплечье вокруг своей оси, Y у arm_lo) — клинок поворачивается
    # вместе с рукой, а не сам по себе в неподвижном кулаке
    fr = f_in + rnd.randint(22, 34)
    while fr < f_out - 12:
        for b in tgt:
            if b.startswith("arm_lo"):
                jit = (rnd.uniform(-2.0, 2.0), rnd.uniform(-14.0, 14.0), 0.0)
            else:
                amp = 3.0 if b.startswith("arm_") else 4.0
                jit = (rnd.uniform(-amp, amp), 0.0, rnd.uniform(-amp, amp) * 0.6)
            a.bone_rot(b, fr, at(b, fr, jit), easing="EASE_IN_OUT")
        _key_item(ob, fr, ang + rnd.uniform(-3.0, 3.0))
        fr += rnd.randint(22, 34)
    for b in tgt:
        a.bone_rot(b, f_out, at(b, f_out), easing="EASE_IN_OUT")
    _key_item(ob, f_out, ang)
    # выход
    _key_item(ob, e, 0.0)
    if eyes is not None and hasattr(a, "look"):
        a.look(f_out, 0)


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
    axis = MOVE_AXIS.get(name, (1.0, 0.0, 0.0))
    pre = 0.0
    if name in MOVE_PRE:
        pre = float(ob.get("grip_tilt", 15.0)) + MOVE_PRE[name]
    if name in MOVE_FULL:
        amount = 1.0
    for t, d, ang, lift, eyes in keys:
        fr = s + max(1, round(t * dur))
        k = 1.0
        for b0, dd in d.items():
            b, dd = _mirror(b0, dd) if side == "L" else (b0, dd)
            if b not in a.bones:
                continue
            base = tuple(v_s[b][i] + (v_e[b][i] - v_s[b][i]) * t for i in range(3))
            base = _anchor(b, base, side)
            a.bone_rot(b, fr, tuple(base[i] + dd[i] * amount * k for i in range(3)),
                       easing="EASE_IN_OUT")
        if ang is not None:
            q_ang = ang * (1.0 if abs(ang) >= 360 else amount)
            if name in ("inspect", "swish", "tap"):
                q_ang += GRIP_OFFSET.get(_kind(ob), 0.0)
            loc = None
            if lift is not None and basis is not None:
                lu, lo_, lf = lift if isinstance(lift, tuple) else (lift, 0.0, 0.0)
                # вбок — не ослаблять: клинок крутится в плоскости руки и
                # должен пройти снаружи плеча, а не сквозь него
                loc = base_loc + (basis[0] * lu + basis[2] * lf) * amount + basis[1] * lo_
            _key_item(ob, fr, q_ang, loc, axis, pre)
        if eyes is not None and hasattr(a, "look"):
            a.look(fr, eyes if side == "R" else -eyes)
    # конец: хват как был (кратный 720 — тот же кватернион, знак держим)
    end_ang = round(q_ang / 720.0) * 720.0 if abs(q_ang) >= 300 else 0.0
    _key_item(ob, e, end_ang, base_loc if toss else None, axis)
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


def crowd(anims, f0, f1, *, seed=0, amount=0.6, gap=(30, 90), moves=None, side="R",
          carries=CROWD_CARRY, hold=(70, 180)):
    """Массовка (рыцари в строю, стража): редкие сдержанные движения оружием,
    у каждого — своё время. Вызывать до finish()."""
    out = {}
    rnd = random.Random(seed * 7919 + 13)
    span = max(30, (f1 - f0) // 2)
    for i, a in enumerate(anims):
        ob = held(a, side)
        if ob is None:
            continue
        if len(anims) > 2 and rnd.random() < 0.2:
            continue                      # не все сразу: часть строя стоит смирно
        first = (10 + rnd.randint(0, span // 2), 10 + span)
        out[ob.name] = weapon_idle(a, ob, f0, f1, side=side, seed=seed * 101 + i * 7,
                                   moves=moves, gap=gap, amount=amount, first=first,
                                   carries=carries, hold=hold)
    return out
