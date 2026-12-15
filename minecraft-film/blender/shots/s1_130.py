"""s1_130 · Снова сарай. 1DEX1 один, и это совсем другой человек (11 с = 264 кадра).
Музыка «Clenched Teeth».

1. Подбрасывает чурбан и рассекает его в воздухе: половинки разлетаются,
   падают, подпрыгивают и ложатся (простая физика коробок), летят щепки.
2. Крутит топор вокруг кисти: два оборота вперёд, один назад, ловит.
3. Смотрит на дальний пень, бросает топор из-за головы: топор летит,
   кувыркаясь, и втыкается в пень (дрожит). 1DEX1 бежит и выдёргивает его
   на бегу, тормозит юзом, разворачивается, топор на плечо, ухмылка.

Камеры: A — общий с юга (подброс, разруб), B — средний спереди (кисть),
C — из-за правого плеча (бросок), D — низко у пня (втыкается, рывок, юз).
"""

import math

import bpy
from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, blocks, character, items, look, particles, sets, sfx, world

F0, F1 = 1, 264
DEX0 = (30.9, -26.5)        # за чурбаном (блок 29,-27), лицом на запад
BLOCK = (29.0, -27.0, 30.0, -26.0)     # чурбан-колода: верх Z+1
STUMP = (19.0, -27.0, 20.0, -26.0)     # дальний пень: верх Z+1
G = 9.81 * 1.3              # «киношная» гравитация
FPS = 24

T_TOSS = 19                 # отпустил чурбан
T_CHOP = 27                 # начало удара «chop» (16 кадров)
T_CUT = 36                  # топор проходит сквозь чурбан (рука горизонтально)
T_B = 66                    # монтаж: камера B
T_TW = 74                   # кручение топора
T_C = 124                   # монтаж: камера C
T_WIND = 126                # замах для броска
T_REL = 138                 # топор вылетел из руки
T_STICK = 152               # топор в пне
T_D = 149                   # монтаж: камера D (вставка у пня)
T_E = 172                   # монтаж: камера E (бег, захват, юз)

# поза: держит чурбан в левой руке перед собой
HOLD_CHUNK = {"arm_up.L": (-35, 0, 10), "arm_lo.L": (-45, 0, 0),
              "arm_up.R": (-18, 0, -3), "arm_lo.R": (-14, 0, 0)}
# рука отведена в сторону: топор крутится сбоку, а не перед лицом
TWIRL = {"arm_up.R": (-34, 0, -40), "arm_lo.R": (-56, 0, 0),
         "arm_up.L": (0, 0, 4), "arm_lo.L": (-8, 0, 0), "head": (10, -14, 0)}
WIND = {"chest": (-14, 22, 0), "head": (-4, -18, 0),
        "arm_up.R": (-172, 0, -12), "arm_lo.R": (-75, 0, 0),
        "arm_up.L": (-70, 0, 10), "arm_lo.L": (-10, 0, 0),
        "leg_up.R": (14, 0, 0), "leg_lo.R": (8, 0, 0),
        "leg_up.L": (-22, 0, 0), "leg_lo.L": (14, 0, 0), "drop": 0.8}
# выпуск: рука чуть снаружи (z > 0 у поднятой правой) — топор над плечом, не над макушкой
THROW_MID = dict(WIND, **{"chest": (4, 8, 0), "arm_up.R": (-160, 0, 8),
                          "arm_lo.R": (-20, 0, 0)})
THROW = {"chest": (26, -12, 0), "head": (-14, 8, 0),
         "arm_up.R": (-92, 0, 8), "arm_lo.R": (-4, 0, 0),
         "arm_up.L": (-20, 0, 12), "arm_lo.L": (-40, 0, 0),
         "leg_up.R": (22, 0, 0), "leg_lo.R": (26, 0, 0),
         "leg_up.L": (-36, 0, 0), "leg_lo.L": (22, 0, 0), "drop": 1.6}
# колун сверху (как SWINGS["chop"], но левая рука уже вверху после подброса)
CHOP_UP = {"chest": (-12, -6, 0), "head": (-10, 0, 0),
           "arm_up.R": (-183, 0, 5), "arm_lo.R": (-69, 0, 0),
           "arm_up.L": (-150, 0, -7), "arm_lo.L": (-66, 0, 0)}
# разруб в воздухе на уровне груди: полено не должно касаться колоды
CHOP_HIT = {"chest": (12, 0, 0), "head": (2, 0, 0),
            "arm_up.R": (-106, 0, 15), "arm_lo.R": (-12, 0, 0),
            "arm_up.L": (-84, 0, -13), "arm_lo.L": (-12, 0, 0), "drop": 0.8}
CHOP_FOLLOW = dict(CHOP_HIT, **{"chest": (26, 0, 0), "head": (10, 0, 0),
                                "arm_up.R": (-66, 0, 15), "arm_lo.R": (-18, 0, 0),
                                "arm_up.L": (-44, 0, -13), "arm_lo.L": (-12, 0, 0),
                                "drop": 1.5})
# тянется правой рукой вбок к рукояти — рука выше верха пня (Z+1), кулак у
# рукояти (подобрано перебором, dbg p130c); рывок — вверх-вперёд, не вниз сквозь пень
REACH = {"arm_up.R": (-30, 0, -85), "arm_lo.R": (0, 0, 0)}
# рывок: рука шире наружу (z −50), чем при захвате, — топор не у головы,
# а плечо ещё не в пне (−55 — плечо 6 см в пне; перебор dbg p130d)
PULL = {"arm_up.R": (-85, 0, -50), "arm_lo.R": (-30, 0, 0)}
RUN_AXE = {"arm_up.R": (-36, 0, -12), "arm_lo.R": (-62, 0, 0)}
SKID = {"chest": (-14, 10, 0), "head": (6, -10, 0),
        "arm_up.R": (-60, 0, -40), "arm_lo.R": (-40, 0, 0),
        "arm_up.L": (-50, 0, 55), "arm_lo.L": (-20, 0, 0),
        "leg_up.R": (-42, 0, -6), "leg_lo.R": (24, 0, 0),
        "leg_up.L": (18, 0, 8), "leg_lo.L": (46, 0, 0), "drop": 1.2}
# drop юза — сколько реально короче опорная (правая) нога: при 3 px
# ground_contact считал позу «задуманно ниже» и прижимал стопы не до конца
# финал: топор поднят у плеча, лезвием вверх — видно спереди
SHOW = {"arm_up.R": (-14, 0, -16), "arm_lo.R": (-92, 0, 0),
        "arm_up.L": (2, 0, 5), "arm_lo.L": (-10, 0, 0),
        "chest": (-4, 0, 0), "head": (-6, 6, 0)}

AXE_HEAD = Vector((0.27, 0.37, 0.0))     # центр топорища-головы от рукояти (м, оси спрайта)
AXE_EDGE = Vector((0.20, 0.45, 0.0))     # середина лезвия
AXE_COM = Vector((0.18, 0.26, 0.0))      # центр масс (для полёта)
EDGE_N = Vector((-1.0, 1.0, 0.0)).normalized()   # куда смотрит лезвие (оси спрайта)
HANDLE = Vector((1.0, 1.0, 0.0)).normalized()    # от рукояти к голове


def _vis(ob, spans):
    """Видим только в кадрах из spans = [(a, b), ...] (b не включая)."""
    keys = {F0: True}
    for a, b in spans:
        keys[a] = False
        keys[b] = True
    for f in sorted(keys):
        # только hide_render: скрытый во вьюпорте объект не считается, а нам
        # нужны его матрицы (топор в руке, пока летит его двойник)
        ob.hide_render = keys[f]
        ob.keyframe_insert("hide_render", frame=f)


class _Keyer:
    """Ключи матрицы объекта покадрово, без перескоков кватерниона."""

    def __init__(self, ob, basis=False):
        self.ob, self.basis, self.prev = ob, basis, None
        ob.rotation_mode = "QUATERNION"

    def __call__(self, frame, m):
        loc, rot, sc = m.decompose()
        if self.prev is not None and rot.dot(self.prev) < 0:
            rot.negate()
        self.prev = rot
        self.ob.location = loc
        self.ob.rotation_quaternion = rot
        self.ob.keyframe_insert("location", frame=frame)
        self.ob.keyframe_insert("rotation_quaternion", frame=frame)


def _ground(x, y, Z):
    for x0, y0, x1, y1 in (BLOCK, STUMP):
        if x0 <= x <= x1 and y0 <= y <= y1:
            return Z + 1.0
    return Z


def _box_sim(keyer, f0, f1, pos, vel, q, w, ext, Z, sub=4):
    """Коробка (полуразмеры ext) летит, падает на землю, подпрыгивает, ложится."""
    pos, vel, w = Vector(pos), Vector(vel), Vector(w)
    q = q.copy()
    rest_q, landed, still = None, 0, False
    dt = 1.0 / FPS / sub
    for f in range(f0, f1 + 1):
        keyer(f, Matrix.Translation(pos) @ q.to_matrix().to_4x4())
        if still:
            continue
        for _ in range(sub):
            vel.z -= G * dt
            pos += vel * dt
            if w.length > 1e-6:
                q = Quaternion(w.normalized(), w.length * dt) @ q
            if rest_q is not None:
                q = q.slerp(rest_q, 0.12)
            r = q.to_matrix()
            low = sum(abs(r[2][i]) * ext[i] for i in range(3))
            gz = _ground(pos.x, pos.y, Z)
            if pos.z - low <= gz:
                pos.z = gz + low
                if vel.z < 0:
                    landed += 1
                    if landed <= 2:                  # стук половинки о землю
                        sfx.at(f, "dig/wood" if landed == 1 else "step/wood",
                               pos=tuple(pos), vol=0.55 if landed == 1 else 0.3)
                    vel.z = -vel.z * (0.32 if landed == 1 else 0.15)
                    vel.x *= 0.55
                    vel.y *= 0.55
                    w *= 0.35
                    if rest_q is None:
                        # ляжет на ту грань, что ближе всего к земле
                        i = max(range(3), key=lambda k: abs(r[2][k]) / ext[k] * min(ext))
                        ax = Vector((r[0][i], r[1][i], r[2][i]))
                        want = Vector((0, 0, 1 if ax.z > 0 else -1))
                        rest_q = ax.rotation_difference(want) @ q
                vel.x *= 0.9
                vel.y *= 0.9
                if landed >= 3 or (landed and abs(vel.z) < 0.25):
                    vel.z = max(vel.z, 0.0)
            if landed and vel.length < 0.12 and (rest_q is None or
                                                 q.rotation_difference(rest_q).angle < 0.02):
                still = True
                break
    return pos


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    # камеры сразу: частицы смотрят на свою камеру
    camA = look.camera("CamA", lens=28, loc=(30.3, -29.3, Z + 1.75))
    camB = look.camera("CamB", lens=34, loc=(28.9, -25.0, Z + 1.45), fstop=4.0, focus=2.43)
    camC = look.camera("CamC", lens=32, loc=(33.4, -25.7, Z + 2.5))
    camD = look.camera("CamD", lens=32, loc=(18.35, -28.3, Z + 1.25))
    camE = look.camera("CamE", lens=30, loc=(15.6, -30.4, Z + 1.55))

    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.hold(dex, items.build("diamond_axe"), "R", tilt=20)
    a = anim.Anim(dex)
    x0, y0 = DEX0
    a.place(F0, (x0, y0, Z), turn=-90)

    # --- 1. подброс и разруб ---
    a.pose(F0, HOLD_CHUNK, extra={"head": (26, 14, 0)})
    a.face(F0, brows=0, mouth=0.02)
    a.face(8, brows="one_up", mouth=0.1)
    a.pose(10, HOLD_CHUNK, extra={"head": (24, 10, 0)})
    a.pose(14, dict(HOLD_CHUNK, **{"arm_up.L": (-18, 0, 6), "arm_lo.L": (-28, 0, 0)}),
           extra={"head": (16, 6, 0), "drop": 0.8})
    a.pose(T_TOSS, {"arm_up.L": (-145, 0, -8), "arm_lo.L": (-10, 0, 0),
                    "arm_up.R": (-18, 0, -3), "arm_lo.R": (-14, 0, 0),
                    "head": (-26, 0, 0), "chest": (-6, 0, 0)}, easing="EASE_OUT")
    a.pose(T_CHOP, {"arm_up.L": (-120, 0, -8), "arm_lo.L": (-20, 0, 0),
                    "arm_up.R": (-18, 0, -3), "arm_lo.R": (-14, 0, 0),
                    "head": (-30, 0, 0), "chest": (-6, 0, 0)})
    a.face(T_CHOP, brows="angry", mouth=0.05, lids=0.2)
    a.pose(T_CHOP + 5, CHOP_UP, easing="EASE_OUT")
    a.pose(T_CHOP + 6, CHOP_UP, extra={"arm_up.R": (-4, 0, 0)})
    a.pose(T_CUT, CHOP_HIT, easing="EASE_IN")
    a.pose(T_CUT + 2, CHOP_FOLLOW)
    f = a.pose(T_CUT + 10, "hold")
    a.face(T_CUT, mouth=0.45)
    a.face(T_CUT + 8, brows=0, mouth=0.05, lids=0.0)
    # смотрит, как падают половинки: на юг, потом на север
    a.pose(f + 2, "hold", extra={"head": (24, 18, 0), "chest": (6, 0, 0)})
    a.pose(54, "hold", extra={"head": (20, -22, 0), "chest": (4, 0, 0)})
    a.pose(60, "hold", extra={"head": (6, 0, 0)})
    a.face(58, brows="one_up", mouth=0.12)
    a.pose(T_TW - 6, TWIRL)

    # --- 2. кручение топора (матрица предмета у кисти) ---
    a.pose(T_TW, TWIRL)
    for k in range(0, 40, 4):          # кисть «подгоняет» топор
        a.pose(T_TW + k, TWIRL, extra={"arm_lo.R": (8 if k % 8 == 0 else -6, 0, 0)})
    a.pose(T_TW + 40, TWIRL, extra={"arm_lo.R": (-12, 0, 0)})
    a.pose(T_TW + 44, TWIRL)
    a.face(T_TW + 4, brows="up", mouth=0.18)
    a.face(T_TW + 38, brows="one_up", mouth=0.1)
    # взгляд вдаль, на пень: прищур
    a.pose(T_TW + 48, TWIRL, extra={"head": (-12, 14, 0)})
    a.face(T_TW + 48, brows="angry", lids=0.35, mouth=0.02)
    a.pose(T_C, TWIRL, extra={"head": (-10, 14, 0), "arm_up.R": (-6, 0, 0)})

    # --- 3. бросок ---
    a.pose(T_WIND, TWIRL, extra={"head": (-10, 14, 0)})
    # рука идёт вверх сбоку, снаружи: по прямой топор прошёл бы сквозь голову
    a.pose(T_WIND + 4, {"arm_up.R": (-110, 0, 40), "arm_lo.R": (-50, 0, 0)}, reset=False)
    a.pose(T_WIND + 8, WIND, easing="EASE_OUT")
    a.pose(T_REL - 1, WIND, extra={"arm_up.R": (-6, 0, 0)})
    a.pose(T_REL, THROW_MID, easing="EASE_IN")
    a.pose(T_REL + 3, THROW, easing="EASE_OUT")
    a.face(T_REL, mouth=0.5, lids=0.0, brows="angry")
    a.face(T_REL + 8, mouth=0.1)

    # бег за топором: вокруг колоды с севера (там нет половинок), мимо пня
    # с юга (рукоять — справа от него), юзом
    run0 = T_REL + 7
    path = [(x0, y0, Z), (30.7, -25.45, Z), (28.6, -25.4, Z), (22.5, -27.3, Z),
            (17.0, -27.36, Z), (14.0, -27.3, Z)]
    a.place(T_REL + 5, (x0, y0, Z), turn=-90)    # до старта стоит ровно на запад
    a.place(run0, (x0, y0, Z), turn=-90)
    f_end = a.walk(run0, path, speed=6.6, ease=0.42, turn_rate=720)
    a.finish()

    # кадр захвата: рука над рукоятью (корень чуть позади рукояти)
    m_stuck, edge_pt, grip_pt, axis = None, None, None, None
    # сначала узнаем, как топор лежит в руке в момент броска
    sc.frame_set(T_REL)
    m_rel = axe.matrix_world.copy()
    n0 = (m_rel.to_3x3() @ Vector((0, 0, 1))).normalized()
    axis = Vector((0, n0.y, 0)).normalized() if abs(n0.y) > 0.3 else n0
    # лежит в пне: рукоять вверх-на восток под 30°, лезвие вниз в торец
    h_t = Vector((-math.cos(math.radians(30)), 0, -math.sin(math.radians(30))))
    h_t = (h_t - axis * h_t.dot(axis)).normalized()
    r_rel = m_rel.to_3x3().normalized()
    h0 = r_rel @ HANDLE
    h0 = (h0 - axis * h0.dot(axis)).normalized()
    phi = math.atan2(axis.dot(h0.cross(h_t)), h0.dot(h_t))
    # вперёд (верх уходит на запад) — какой знак вокруг axis
    fwd_sign = 1.0 if axis.dot(Vector((0, 0, 1)).cross(Vector((-1, 0, 0)))) > 0 else -1.0
    while phi * fwd_sign < 0:
        phi += 2 * math.pi * fwd_sign
    theta = phi + fwd_sign * 2 * math.pi          # ещё полный оборот в полёте
    q_rel = r_rel.to_quaternion()
    q_stuck = Quaternion(axis, theta) @ q_rel
    r_stuck = q_stuck.to_matrix()
    edge_dir = r_stuck @ EDGE_N
    edge_pt = Vector((STUMP[0] + 0.66, (STUMP[1] + STUMP[3]) / 2, Z + 0.86))
    grip_pt = edge_pt - r_stuck @ AXE_EDGE
    m_stuck = Matrix.Translation(grip_pt) @ r_stuck.to_4x4()
    print(f"s1_130: axis={tuple(round(v, 2) for v in axis)} theta={math.degrees(theta):.0f} "
          f"edge_dir={tuple(round(v, 2) for v in edge_dir)} grip={tuple(round(v, 2) for v in grip_pt)}")

    # кадр захвата: ближе всего плечо к рукояти
    fx = a.fcurve("location", 0)
    t_g = min(range(run0 + 10, f_end), key=lambda fr: abs(fx.evaluate(fr) - (grip_pt.x + 0.25)))
    # правая рука: из бега — к рукояти — топор вверх
    keys_r = ("arm_up.R", "arm_lo.R")

    def cur(bone, fr):
        p = f'pose.bones["{bone}"].rotation_euler'
        return tuple(math.degrees(a.fcurve(p, i).evaluate(fr)) for i in range(3))

    start = {b: cur(b, t_g - 6) for b in keys_r}
    for fr in range(t_g - 5, f_end + 1):
        if fr <= t_g - 1:
            u = (fr - (t_g - 6)) / 5
            tgt = {b: tuple(start[b][i] + (REACH[b][i] - start[b][i]) * u for i in range(3))
                   for b in keys_r}
        elif fr <= t_g + 1:
            tgt = REACH
        elif fr == t_g + 2:
            tgt = PULL
        elif fr <= t_g + 6:
            u = (fr - (t_g + 2)) / 4
            tgt = {b: tuple(PULL[b][i] + (RUN_AXE[b][i] - PULL[b][i]) * u for i in range(3))
                   for b in keys_r}
        else:
            tgt = RUN_AXE
        a.pose(fr, tgt, reset=False)
    a.face(t_g - 4, brows="angry", mouth=0.2)
    a.face(t_g + 4, brows="up", mouth=0.35)

    # юз (торможение самого walk) с разворотом на юго-восток, топор на плечо
    ex, ey, _ = path[-1]
    f_sk = f_end - 9
    body = [f'pose.bones["{b}"].rotation_euler' for b in anim.BODY] + \
        ['pose.bones["cog"].location']
    for (dp, idx), fc in list(a._fc.items()):
        if dp in body or (dp == "rotation_euler" and idx == 2):
            for kp in reversed(list(fc.keyframe_points)):
                if f_sk < kp.co.x <= F1:
                    fc.keyframe_points.remove(kp)
    turn_sk = math.degrees(a.fcurve("rotation_euler", 2).evaluate(f_sk))
    a.place(f_end + 2, turn=turn_sk + 110)
    a.pose(f_sk + 4, SKID)
    a.tilt(f_sk, x=0)
    a.tilt(f_sk + 5, x=-6)
    a.tilt(f_end + 2, x=0)
    a.pose(f_end + 2, SKID, extra={"drop": 0.4})
    a.pose(f_end + 9, "crouch", extra={k: v for k, v in SHOW.items()
                                        if k.startswith("arm")})
    a.pose(f_end + 17, SHOW)
    a.pose(F1, SHOW, extra={"head": (-10, 10, 0)})
    a.face(f_end + 14, brows="one_up", mouth=0.14, lids=0.0)
    a.face(F1 - 10, brows="one_up", mouth=0.2)
    a.look(f_end + 18, -1)
    a.look(f_end + 34, 0)
    a.life(1, F1, seed=130, amount=0.35, blinks=True)
    a.finish()

    # --- топор у кисти: матрица предмета относительно кости ---
    ka = _Keyer(axe)
    b0 = axe.matrix_basis.copy()
    up_x_fwd = Vector((0, 0, 1)).cross(Vector((-1, 0, 0)))

    def fwd_sign(fr):
        """+1, если поворот вокруг оси спрайта уводит голову топора вперёд."""
        sc.frame_set(fr)
        nn = (axe.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        return 1.0 if nn.dot(up_x_fwd) > 0 else -1.0

    def ease(u):
        return u * u * (3 - 2 * u)

    # разруб: кисть «докручивает» топор вперёд — он вытягивается по руке
    s_c = fwd_sign(T_CUT)
    chop = {T_CHOP + 4: 0.0, T_CHOP + 6: -10.0, T_CUT - 1: 35.0, T_CUT: 58.0,
            T_CUT + 2: 80.0, T_CUT + 10: 0.0}
    ks = sorted(chop)
    ka(F0, b0)
    for fr in range(ks[0], ks[-1] + 1):
        i = max(j for j in range(len(ks)) if ks[j] <= fr)
        if i == len(ks) - 1:
            ang = chop[ks[-1]]
        else:
            u = (fr - ks[i]) / (ks[i + 1] - ks[i])
            ang = chop[ks[i]] + (chop[ks[i + 1]] - chop[ks[i]]) * ease(u)
        ka(fr, b0 @ Matrix.Rotation(math.radians(s_c * ang), 4, "Z"))
    # кручение: два оборота вперёд, пауза, один назад
    s = fwd_sign(T_TW)
    ka(T_TW - 1, b0)
    for k in range(0, 41):
        if k <= 20:
            ang = s * 4 * math.pi * ease(k / 20)
        elif k <= 26:
            ang = s * 4 * math.pi
        else:
            ang = s * (4 * math.pi - 2 * math.pi * ease((k - 26) / 14))
        ka(T_TW + k, b0 @ Matrix.Rotation(ang, 4, "Z"))
    ka(T_TW + 41, b0)

    # --- чурбан в руке, полёт, разруб ---
    chunk = blocks.prop("Chunk", "oak_log", (4, 4, 3), (12, 12, 13))
    half_a = blocks.prop("ChunkA", "oak_log", (4, 4, 3), (8, 12, 13),
                         faces={"+x": "stripped_oak_log"})
    half_b = blocks.prop("ChunkB", "oak_log", (8, 4, 3), (12, 12, 13),
                         faces={"-x": "stripped_oak_log"})
    _vis(chunk, [(F0, T_CUT)])
    _vis(half_a, [(T_CUT, F1 + 1)])
    _vis(half_b, [(T_CUT, F1 + 1)])
    pb_l = dex.rig.pose.bones["hand.L"]
    # ориентация в момент разруба: ось разреза (local X) — мировая Y
    q_cut = Quaternion((0, 0, 1), math.radians(90)) @ Quaternion((1, 0, 0), math.radians(8))
    SPIN = math.radians(250)
    q_toss = q_cut @ Quaternion((1, 0, 0), -SPIN)
    kc = _Keyer(chunk)

    def hand_l(fr):
        sc.frame_set(fr)
        mw = dex.rig.matrix_world
        hd, tl = mw @ pb_l.head, mw @ pb_l.tail
        return tl + (tl - hd).normalized() * 0.17

    for fr in range(F0, T_TOSS + 1):
        kc(fr, Matrix.Translation(hand_l(fr)) @ q_toss.to_matrix().to_4x4())
    s_pt = hand_l(T_TOSS)
    # где голова топора в кадр разруба
    sc.frame_set(T_CUT)
    p_cut = axe.matrix_world @ AXE_HEAD
    T = (T_CUT - T_TOSS) / FPS
    v0 = (p_cut - s_pt - Vector((0, 0, -0.5 * G * T * T))) / T
    for k in range(1, T_CUT - T_TOSS + 1):
        t = k / FPS
        p = s_pt + v0 * t + Vector((0, 0, -0.5 * G * t * t))
        u = k / (T_CUT - T_TOSS)
        q = q_cut @ Quaternion((1, 0, 0), -SPIN * (1 - u))
        kc(T_TOSS + k, Matrix.Translation(p) @ q.to_matrix().to_4x4())
    v_cut = v0 + Vector((0, 0, -G * T))
    print(f"s1_130: toss from {tuple(round(v, 2) for v in s_pt)} cut at "
          f"{tuple(round(v, 2) for v in p_cut)} v0={tuple(round(v, 2) for v in v0)}")
    ext = (0.125, 0.25, 0.3125)
    for half, side, seed in ((half_a, -1, 1), (half_b, 1, 2)):
        r = q_cut.to_matrix()
        off = r @ Vector((side * 0.125, 0, 0))
        kh = _Keyer(half)
        for fr in range(F0, T_CUT):
            kh(fr, Matrix.Translation(p_cut + off) @ q_cut.to_matrix().to_4x4())
        # подскок вверх — чтобы южная половинка не осталась стоять на колоде
        # (иначе закрывает крупный план B), а слетела на землю
        vel = v_cut * 0.25 + Vector((-0.9, 0, 1.5)) + off.normalized() * 3.0
        w = Vector((-side * 3.4, 0, side * 0.8))     # раскрываются, как книга
        end = _box_sim(kh, T_CUT, F1, p_cut + off, vel, q_cut, w, ext, Z)
        print(f"s1_130: half {side:+d} rests at {tuple(round(v, 2) for v in end)}")
    particles.burst("Chips", tuple(p_cut), T_CUT, kind="chip", count=12, speed=(0.8, 2.2),
                    life=(10, 18), size=(0.07, 0.04), gravity=-6.0, camera=camA, seed=131,
                    radius=0.12)

    # --- полёт топора, в пне, рывок на бегу ---
    fly = items.build("diamond_axe", obj_name="Axe_fly")
    fly["grip_skip"] = ["1DEX1_RIG:arm_lo.R"]          # бросает и выдёргивает он сам
    _vis(axe, [(F0, T_REL), (t_g + 4, F1 + 1)])
    _vis(fly, [(T_REL, t_g + 4)])
    kf = _Keyer(fly)
    n = T_STICK - T_REL
    cen0, cen1 = m_rel @ AXE_COM, m_stuck @ AXE_COM
    for k in range(n + 1):
        u = k / n
        q = Quaternion(axis, theta * u) @ q_rel
        r = q.to_matrix()
        cen = cen0.lerp(cen1, u) + Vector((0, 0, 0.45 * 4 * u * (1 - u)))
        kf(T_REL + k, Matrix.Translation(cen - r @ AXE_COM) @ r.to_4x4())
    for k in range(1, 22):
        ang = math.radians(8) * math.exp(-k / 5) * math.sin(2 * math.pi * k / 4.5)
        wob = Matrix.Translation(edge_pt) @ Matrix.Rotation(ang, 4, axis) @ \
            Matrix.Translation(-edge_pt)
        kf(T_STICK + k, wob @ m_stuck)
    kf(T_STICK + 22, m_stuck)
    kf(t_g - 1, m_stuck)
    # выдёргивает: рукоять идёт за кистью, поворот — к тому, как топор лежит в руке
    for k in range(0, 5):
        sc.frame_set(t_g + k)
        mh = axe.matrix_world.copy()
        u = (k + 1) / 5
        q = m_stuck.to_quaternion().slerp(mh.to_quaternion(), u)
        p = m_stuck.translation.lerp(mh.translation, min(1.0, u * 1.6))
        kf(t_g + k, Matrix.Translation(p) @ q.to_matrix().to_4x4())
    sc.frame_set(t_g)
    hand_gap = (axe.matrix_world.translation - grip_pt).length
    print(f"s1_130: grab at {t_g}, hand-to-grip {hand_gap:.2f} m, run end {f_end}")
    particles.burst("StumpChips", tuple(edge_pt), T_STICK, kind="chip", count=10,
                    speed=(0.6, 1.8), life=(10, 18), size=(0.07, 0.04), gravity=-6.0,
                    camera=camD, seed=132, radius=0.08)
    particles.burst("SkidDust", (ex + 0.6, ey, Z + 0.1), f_end - 7, kind="poof", count=12,
                    speed=(0.4, 1.4), life=(14, 24), size=(0.25, 0.4), gravity=0.4,
                    camera=camE, seed=133, radius=0.3)
    sc.frame_set(F0)

    # --- звуки: подброс, разруб, кручение, бросок, топор в пне, рывок, юз ---
    sfx.at(T_TOSS, "synth/whoosh", obj=a.rig, vol=0.2, pitch=1.4)
    sfx.at(T_CUT - 2, "entity/player/attack/sweep", obj=a.rig, vol=0.6)
    sfx.at(T_CUT, "item/axe/strip", obj=a.rig, vol=0.9)
    sfx.at(T_CUT, "dig/wood", obj=a.rig, vol=0.9, pitch=0.9)
    for k in (0, 9, 18, 27):
        sfx.at(T_TW + k, "entity/player/attack/sweep", obj=a.rig, vol=0.22, pitch=1.45)
    sfx.at(T_TW + 40, "dig/wood", obj=a.rig, vol=0.2, pitch=1.5)       # поймал рукоять
    sfx.at(T_REL - 2, "entity/player/attack/sweep", obj=a.rig, vol=0.6, pitch=0.9)
    sfx.at(T_REL + 3, "synth/whoosh", obj=a.rig, vol=0.4)
    stump = ((STUMP[0] + STUMP[2]) / 2, (STUMP[1] + STUMP[3]) / 2, Z + 1.0)
    sfx.at(T_STICK, "item/trident/pierce", pos=stump, vol=0.9)
    sfx.at(T_STICK, "dig/wood", pos=stump, vol=0.9, pitch=0.85)
    sfx.at(t_g + 1, "item/axe/strip", pos=stump, vol=0.6, pitch=1.2)    # выдернул на бегу
    sfx.mark(a.rig, f_end - 7, "roll", amp=0.9)                       # тормозит юзом
    sfx.mark(a.rig, f_end - 3, "roll", amp=0.6)

    # --- свет ---
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    look.point("Shed_fill", (30.2, -27.6, Z + 3.4), color=(1.0, 0.86, 0.7), power=380,
               radius=1.2)
    # солнце «заглядывает» под навес с юго-запада: ключевой свет на героя
    look.spot("Sun_patch", (23.6, -31.6, Z + 3.8), (30.6, -26.5, Z + 1.2),
              color=(1.0, 0.86, 0.64), power=2600, angle=26, blend=0.6, radius=0.3)
    # отражённый от освещённого двора тёплый свет через открытую сторону навеса
    look.area("Shed_bounce", (26.4, -30.4, Z + 1.3), (30.6, -26.5, Z + 1.4),
              size=3.0, power=420, color=(1.0, 0.84, 0.62))

    # --- камеры и монтаж ---
    for cam in (camA, camB, camC, camD, camE):
        cam.data.clip_end = 2200
    # A: профиль с юга — подброс, дуга топора и удар над колодой читаются целиком,
    # половинки разлетаются к камере и от неё
    look.camera_move(camA, [
        (F0, (30.3, -29.3, Z + 1.75), (30.3, -26.3, Z + 1.55), 28),
        (T_B, (30.2, -29.2, Z + 1.7), (30.2, -26.3, Z + 1.4), 30),
    ], ease="EASE_IN_OUT", shake=0.03, seed=21)
    # B: ниже глаз (чтобы чёлка не прятала глаза), 3/4 слева — топор крутится
    # в правой руке с дальней стороны и не закрывает лицо
    look.camera_move(camB, [
        (T_B, (28.75, -27.05, Z + 1.5), (30.85, -26.35, Z + 1.45), 34),
        (T_C, (28.9, -26.95, Z + 1.52), (30.85, -26.35, Z + 1.5), 38),
    ], ease="EASE_IN_OUT", shake=0.02, seed=22)
    # C: из-за спины, над головой — он в левой трети, пень вдали по центру
    look.camera_move(camC, [
        (T_C, (33.4, -25.7, Z + 2.5), (21.0, -26.9, Z + 1.0), 32),
        (T_D, (33.5, -25.75, Z + 2.55), (20.0, -26.7, Z + 0.95), 38),
    ], ease="EASE_IN_OUT", shake=0.03, seed=23)
    # D: вставка — топор влетает в пень и дрожит
    look.camera_move(camD, [
        (T_D, (18.35, -28.3, Z + 1.25), (19.85, -26.6, Z + 1.1), 32),
        (T_E, (18.3, -28.35, Z + 1.22), (19.85, -26.6, Z + 1.12), 36),
    ], ease="EASE_OUT", shake=0.02, seed=24)
    # E: общий у пня — бежит, выдёргивает на бегу, юз, поза
    look.camera_move(camE, [
        (T_E, (15.6, -30.4, Z + 1.55), (21.5, -26.8, Z + 1.2), 30),
        (t_g + 4, (15.8, -30.4, Z + 1.5), (17.5, -27.2, Z + 1.2), 28),
        (f_end + 10, (16.6, -30.5, Z + 1.4), (14.0, -27.3, Z + 1.3), 32),
        (F1, (16.4, -30.4, Z + 1.35), (14.0, -27.3, Z + 1.45), 38),
    ], ease="EASE_IN_OUT", shake=0.03, seed=25)
    for fr, cam in ((F0, camA), (T_B, camB), (T_C, camC), (T_D, camD), (T_E, camE)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s1_130: cut={T_CUT} rel={T_REL} stick={T_STICK} grab={t_g} end={f_end}")
    return dict(frames=(F0, F1))
