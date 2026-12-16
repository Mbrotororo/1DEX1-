"""Сцена 8 «Дракон»: общие куски — дракончик, позы дракона без полёта
(сидит, тянет шею, крылья сложены), рост, всадник на спине."""

import math

import bpy
from mathutils import Vector

from mcfilm import dragon
from mcfilm import world as _world

NN, NT = dragon.N_NECK, dragon.N_TAIL

# крылья: сложены вдоль тела / раскрыты в стороны (поворот игры: x, y, z)
WINGS = {
    "fold": ((0.0, 1.25, 0.35), -1.6),
    "half": ((0.0, 0.55, 0.15), -0.9),
    "open": ((0.0, 0.0, 0.1), -0.1),
    "up":   ((0.0, 0.1, 0.85), -0.4),
    "fold_lie": ((0.0, 1.25, 0.06), -1.1),    # сложены, когда лежит (концы не в земле)
}
# ноги: стоит / сидит / в полёте (как в игре)
LEGS = {
    "stand": dict(frontleg=0.0, frontlegtip=0.0, frontfoot=0.0,
                  rearleg=0.0, rearlegtip=0.0, rearfoot=0.0),
    "sit":   dict(frontleg=-0.2, frontlegtip=0.2, frontfoot=0.0,
                  rearleg=-0.9, rearlegtip=1.6, rearfoot=-0.7),
    "fly":   dict(frontleg=1.3, frontlegtip=-0.5, frontfoot=0.75,
                  rearleg=1.0, rearlegtip=0.5, rearfoot=0.75),
    # стоит на земле, пригнувшись (лапы согнуты, все четыре на одном уровне)
    "crouch": dict(frontleg=-0.6, frontlegtip=1.2, frontfoot=-0.6,
                   rearleg=-0.9, rearlegtip=1.6, rearfoot=-0.7),
    # лёг: передние лапы вперёд, задние поджаты
    "lie":   dict(frontleg=1.1, frontlegtip=-2.0, frontfoot=0.9,
                  rearleg=-1.0, rearlegtip=2.0, rearfoot=-1.0),
}
# высота середины тела над землёй (px модели) — подошвы на земле (замер в Blender)
LEG_H = {"crouch": 43.4, "lie": 32.8}
# всадник: на спине между 1-м и 2-м шипом (px от шарнира кости body)
SEAT = (0.0, 6.0, 0.0)
# луг в долине перед замком (высоты 16–18): здесь 1DEX1 падает и бьётся с
# Херобрином; ели в круге не стоят (во всех шотах сцены 8 — для склейки)
FIELD_CLEAR = (-52.0, -95.0, 21.0)
_world.CLEARINGS = [FIELD_CLEAR]
FIELD = (-46.0, -100.0)      # над этой точкой дракон отпускает 1DEX1 (s8_110)
DEX_KNEEL = (-54.44, -88.75)   # где 1DEX1 встал на колено после кувырка (s8_110)
DEX_STAND = (-54.93, -90.27)   # куда он шагнул, крича дракону (s8_120) — там и стоит
HB_LAND = (-47.0, -97.0)      # куда Херобрин спрыгивает с умирающего дракона (s8_130/140)
# фиолетовая кровь дракона
PURPLE = [(0.30, 0.04, 0.50), (0.42, 0.08, 0.68), (0.22, 0.02, 0.38), (0.55, 0.15, 0.80)]
YOUNG_SCALE = 0.9            # молодой дракон: 15 м с хвостом, спина 1,35 м шириной


def dstate(*, neck=0.0, neck_yaw=0.0, head=(0.0, 0.0), roll=0.0, jaw=0.0, wings="fold",
           tail_curl=0.0, tail_lift=0.0, legs="stand", wing_l=None, neck_base=0.0):
    """Поза дракона без полёта. Углы в градусах:
    neck — наклон всей шеи (− вверх, + вниз), neck_yaw — поворот шеи (+ влево),
    neck_base — наклон уже у основания шеи (шея «лебедем»: сразу вверх),
    head — (наклон, поворот) головы сверх шеи, roll — наклон головы набок,
    tail_curl — изгиб хвоста вбок (по всей длине), tail_lift — + вниз, − вверх."""
    st = dragon.rest_state(0.25)
    r = math.radians
    st["neck"] = [(r(neck_base + neck * (i + 1) / NN), r(neck_yaw) * (i + 1) / NN, 0.0)
                  for i in range(NN)]
    st["head"] = (r(neck_base + neck + head[0]), r(neck_yaw + head[1]), r(roll))
    st["jaw"] = jaw
    st["bob"] = 0.0
    st["bank"] = 0.0
    w, wt = WINGS[wings] if isinstance(wings, str) else wings
    st["wing"], st["wingtip"] = w, wt
    if wing_l is not None:
        wl, wtl = WINGS[wing_l] if isinstance(wing_l, str) else wing_l
        st["wing.L"], st["wingtip.L"] = wl, wtl
    st.update(LEGS[legs] if isinstance(legs, str) else legs)
    st["tail"] = [(r(tail_lift) * (k + 1) / NT, r(tail_curl) * (k + 1) / NT, 0.0)
                  for k in range(NT)]
    return st


def key(d, frame, st, *, loc=None, turn=None, interp="BEZIER"):
    """Ключ позы (кватернионы костей) + место/курс рига."""
    dragon.hold_state(d, frame, st, loc=loc, turn=turn)


def poses(d, keys):
    """keys = [(кадр, dstate(...)), ...] — по ключу на кадр."""
    for f, st in keys:
        key(d, f, st)


def eyes(d, frame, glow):
    dragon.eyes(d, frame, glow)


def blink(d, frame, glow=8.0):
    for f, g in ((frame - 1, glow), (frame, 0.0), (frame + 3, 0.0), (frame + 4, glow)):
        dragon.eyes(d, f, g)


def nose(d, frame):
    """Кончик морды дракона в мире на кадре frame."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    rig = d.rig
    pb = rig.pose.bones["head"]
    # морда — 24 px вперёд от шарнира головы (по −Y кости в наших осях)
    tip = pb.matrix @ Vector((0.0, -26.0 * dragon.MPX * d.scale, 0.0))
    return rig.matrix_world @ tip


def bone_world(d, bone, frame, offset=(0.0, 0.0, 0.0)):
    sc = bpy.context.scene
    sc.frame_set(frame)
    pb = d.rig.pose.bones[bone]
    off = Vector(offset) * dragon.MPX * d.scale
    return d.rig.matrix_world @ (pb.matrix @ off)


# ------------------------------------------------------------------ скорлупа
def egg_cup(name, *, scale=0.62, seed=0, collection=None):
    """Нижняя половина яйца дракона после вылупления: стенки толщиной 1,5 px,
    рваный край (зубцы), дно. Начало — середина низа (как у props3d.dragon_egg)."""
    import random
    from mcfilm import blocks, props3d
    rnd = random.Random(seed)
    m = props3d._egg_material()
    mesh = blocks._Mesh()
    o = (-0.5, -0.5, 0.0)

    def box(a, b):
        blocks._box_px(mesh, o, a, b, props3d._uv_box(a, b), m)

    box((3, 3, 0), (13, 13, 1))
    box((2, 2, 1), (14, 14, 3))
    t = 1.5
    lo, hi, z0, z1 = 1, 15, 3, 8
    box((lo, lo, z0), (lo + t, hi, z1))
    box((hi - t, lo, z0), (hi, hi, z1))
    box((lo + t, lo, z0), (hi - t, lo + t, z1))
    box((lo + t, hi - t, z0), (hi - t, hi, z1))
    # зубцы рваного края
    for side in range(4):
        x = lo
        while x < hi - 1:
            w = rnd.uniform(1.2, 2.6)
            h = rnd.choice((0.0, 0.0, 1.0, 1.5, 2.5, 3.0))
            if h > 0:
                x1 = min(hi, x + w)
                if side == 0:
                    a, b = (x, lo, z1), (x1, lo + t, z1 + h)
                elif side == 1:
                    a, b = (x, hi - t, z1), (x1, hi, z1 + h)
                elif side == 2:
                    a, b = (lo, x, z1), (lo + t, x1, z1 + h)
                else:
                    a, b = (hi - t, x, z1), (hi, x1, z1 + h)
                box(a, b)
            x += w
    ob = mesh.build(name, collection)
    ob.scale = (scale,) * 3
    return ob


def baby(name="BabyDragon", *, loc=(0, 0, 0), turn=0.0, scale=0.055, eye_glow=0.0,
         head=1.5, taper=0.9):
    """Дракончик: пропорции малыша — шея короче и тоньше к голове (taper на
    звено), голова крупнее (head). Масштаб костей наследуется по цепочке."""
    d = dragon.build(name, location=loc, facing=turn, scale=scale, eye_glow=eye_glow)
    pb = d.rig.pose.bones
    cum = 1.0
    for i in range(1, NN):
        pb[f"neck{i}"].scale = (taper,) * 3
        cum *= taper
    pb["head"].scale = (head / cum,) * 3
    return d


# ------------------------------------------------------------------ уступ (сцена 8)
class Ledge:
    """Где кто на скале в начале сцены 8 (s8_010–s8_030): 1DEX1 на коленях,
    перед ним скорлупа с дракончиком, Хранительница позади-слева."""

    def __init__(self):
        from shots.s7_080 import DEX, TO_CASTLE
        from shots import s7_out as SO
        self.turn = TO_CASTLE
        self.fx = math.sin(math.radians(TO_CASTLE))
        self.fy = -math.cos(math.radians(TO_CASTLE))
        self.rx, self.ry = self.fy, -self.fx          # вправо от него
        self.FL = SO.FLOOR
        self.pos = (DEX[0] + self.fx * 0.2, DEX[1] + self.fy * 0.2)
        self.egg = self.at(0.8, 0.0)
        self.keeper = self.at(-0.75, -0.85)

    def at(self, ahead, right, base=None):
        b = base or self.pos
        return (b[0] + self.fx * ahead + self.rx * right, b[1] + self.fy * ahead + self.ry * right)

    def heading(self, p, q):
        return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))


BABY_SCALE = 0.09
BABY_Z = 0.19
BABY_PITCH = -28.0
BABY_ST = dict(wings="fold", legs="sit", tail_curl=330, tail_lift=30)
BABY_UP = dict(BABY_ST, neck_base=-50, neck=10)


def baby_pose(**kw):
    return dstate(**{**BABY_UP, **kw})


def cup_and_baby(L, frame=1, *, egg_scale=0.62, light=60.0, seed=8013):
    """Скорлупа на камне перед 1DEX1 и дракончик в ней (сидит, смотрит на него).
    → (cup, baby, light)."""
    from mcfilm import look, props3d
    cup = egg_cup("EggCup", scale=egg_scale, seed=seed)
    cup.location = (L.egg[0], L.egg[1], L.FL)
    cup.rotation_euler = (0.0, 0.0, math.radians(L.turn))
    cup.active_material = props3d._egg_material()
    # свет перед скорлупой, низко: не пересвечивает мордочку
    li = look.point("EggLight", (L.egg[0] - L.fx * 0.38, L.egg[1] - L.fy * 0.38, L.FL + 0.28),
                    color=(0.62, 0.22, 1.0),
                    power=light, radius=0.15)
    b = baby(scale=BABY_SCALE, turn=L.turn + 180.0,
             loc=(L.egg[0] - L.fx * 0.03, L.egg[1] - L.fy * 0.03, L.FL + BABY_Z))
    b.rig.rotation_mode = "XYZ"
    b.rig.rotation_euler = (math.radians(BABY_PITCH), 0.0, math.radians(L.turn + 180.0))
    eyes(b, frame, 7.0)
    return cup, b, li


def baby_turn(b, frame, turn, *, pitch=BABY_PITCH):
    """Ключ курса дракончика (поворачивается в скорлупе)."""
    b.rig.rotation_euler = (math.radians(pitch), 0.0, math.radians(turn))
    b.rig.keyframe_insert("rotation_euler", frame=frame)


# ------------------------------------------------------------------ всадник
def seat_matrix(d, frame, offset=SEAT, bone="body"):
    """Мировая матрица места всадника на спине (без масштаба рига); bone —
    на какой кости сидит (body — спина, neck2 — шея)."""
    from mathutils import Matrix
    sc = bpy.context.scene
    sc.frame_set(frame)
    pb = d.rig.pose.bones[bone]
    off = Vector(offset) * dragon.MPX * d.scale
    m = d.rig.matrix_world @ pb.matrix @ Matrix.Translation(off)
    loc, rot, _s = m.decompose()
    return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()


def ride(a, d, f0, f1, *, offset=SEAT, step=1, bone="body", yaw=0.0):
    """Всадник a едет на спине дракона d с кадра f0 по f1: каждый кадр риг
    персонажа ставится в место на спине (место, курс и крен тела дракона).
    yaw — повернуть всадника на месте (180 — лицом к хвосту).
    Позы (колени, руки) задаются отдельно — a.pose(...)."""
    from mathutils import Matrix
    prev = None
    rz = Matrix.Rotation(math.radians(yaw), 4, "Z")
    for f in list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else []):
        m = seat_matrix(d, f, offset, bone) @ rz
        e = m.to_euler("XYZ", prev) if prev is not None else m.to_euler("XYZ")
        prev = e
        a.place(f, tuple(m.translation), turn=math.degrees(e.z), interp="LINEAR")
        a.tilt(f, math.degrees(e.x), math.degrees(e.y), interp="LINEAR")


def ride_path(a, d, keys, *, yaw=0.0, step=1):
    """Всадник ходит по дракону: keys = [(кадр, offset, кость[, дуга м[, лёжа°]]),
    ...] — где он стоит в эти кадры (px от шарнира кости); между ключами —
    плавный переход (место и поворот — смесь мировых матриц двух точек на
    летящем драконе); дуга — прыжок вверх на столько метров по пути к этому
    ключу; лёжа — наклон тела вокруг оси x (−90 — на спине головой назад,
    к хвосту), поднят на полтолщины тела над опорой.
    Например, с шеи (NECK_SEAT, neck2) на перед спины (BACK_FRONT, body).
    yaw — число или функция кадр → градусы (развернуться на месте)."""
    from mathutils import Matrix
    yaw_fn = yaw if callable(yaw) else (lambda f, y=yaw: y)
    keys = sorted(keys, key=lambda k: k[0])
    f0, f1 = keys[0][0], keys[-1][0]
    prev = None
    frames = list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else [])
    for f in frames:
        j = 0
        while j + 1 < len(keys) - 1 and keys[j + 1][0] <= f:
            j += 1
        ka, kb = keys[j], keys[min(j + 1, len(keys) - 1)]
        ma = seat_matrix(d, f, ka[1], ka[2])
        lie_a = ka[4] if len(ka) > 4 else 0.0
        lie_b = kb[4] if len(kb) > 4 else 0.0
        if kb[0] == ka[0] or f <= ka[0]:
            m = ma
            lie = lie_a
        else:
            t0 = min(1.0, (f - ka[0]) / (kb[0] - ka[0]))
            arc = kb[3] if len(kb) > 3 else 0.0
            t = t0 if arc else t0 * t0 * (3 - 2 * t0)
            mb = seat_matrix(d, f, kb[1], kb[2])
            loc = ma.translation.lerp(mb.translation, t)
            loc.z += arc * 4.0 * t0 * (1.0 - t0)
            q = ma.to_quaternion().slerp(mb.to_quaternion(), t)
            m = Matrix.Translation(loc) @ q.to_matrix().to_4x4()
            lie = lie_a + (lie_b - lie_a) * (t0 * t0 * (3 - 2 * t0))
        m = m @ Matrix.Rotation(math.radians(yaw_fn(f)), 4, "Z")
        if lie:
            lift = 0.12 * abs(math.sin(math.radians(lie)))
            m = m @ Matrix.Translation((0.0, 0.0, lift)) @ Matrix.Rotation(math.radians(lie), 4, "X")
        e = m.to_euler("XYZ", prev) if prev is not None else m.to_euler("XYZ")
        prev = e
        a.place(f, tuple(m.translation), turn=math.degrees(e.z), interp="LINEAR")
        a.tilt(f, math.degrees(e.x), math.degrees(e.y), interp="LINEAR")


# перед спины: за ним шея, сзади — первый шип (шипы спины: y −10..2, 10..22, 30..42)
BACK_FRONT = (0.0, -13.0, 0.0)


def toss(a, f0, f1, p0, p1, *, height=1.5, spin=360.0):
    """Полёт персонажа по дуге из p0 (кадр f0) в p1 (кадр f1) с сальто spin
    (градусы вокруг центра тела, + вперёд). Позы «группировка» — снаружи."""
    n = max(2, f1 - f0)
    for k in range(n + 1):
        t = k / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t + 4 * height * t * (1 - t)
        a.place(f0 + k, (x, y, z), interp="LINEAR")
    if spin:
        path = 'pose.bones["cog"].rotation_euler'
        a.key(path, 0, f0, 0.0, "BEZIER", "cog", "EASE_IN_OUT")
        a.key(path, 0, f1, math.radians(spin), "CONSTANT", "cog")
        a.key(path, 0, f1 + 1, 0.0, "CONSTANT", "cog")
    a._free.append((f0 + 1, f1 - 1))
    a._loc = tuple(p1)


# стоит на шее: стык звеньев neck2/neck3 (между шипами), подошвы на верхней
# грани (кубы шеи 10 px, верх — +5 px от шарнира)
NECK_SEAT = (0.0, -4.6, 5.0)


def key_shown(objs, f_hide, f_show=None):
    """Объекты (и их дети) не видны с f_hide; с f_show — снова видны."""
    seen = []
    stack = list(objs)
    while stack:
        o = stack.pop()
        if o in seen:
            continue
        seen.append(o)
        stack += list(o.children)
    keys = [(f_hide - 1, False), (f_hide, True)]
    if f_show is not None:
        keys += [(f_show - 1, True), (f_show, False)]
    # уже спрятанное (топор за спиной, когда он в руке) не трогаем
    sc = bpy.context.scene
    sc.frame_set(f_hide - 1)
    seen = [o for o in seen if not o.hide_render]
    for o in seen:
        for fr, hid in keys:
            o.hide_render = o.hide_viewport = hid
            o.keyframe_insert("hide_render", frame=fr)
            o.keyframe_insert("hide_viewport", frame=fr)


def flight_time_vz(p0z, p1z, n_frames):
    """Начальная вертикальная скорость, чтобы прыжок из p0z в p1z длился
    n_frames кадров (для leap)."""
    T = n_frames / 24.0
    return (p1z - p0z + 0.5 * G_FILM * T * T) / T


G_FILM = 9.81 * 1.6          # «киношная» гравитация (как у anim.jump)


def leap(a, f_off, p0, p1, *, vz0=3.2):
    """Прыжок/падение по-настоящему: вертикаль — баллистика (киношная g), по
    горизонтали — равномерно (как сохранённая скорость). Время полёта — из
    высоты, начальной вертикальной скорости vz0 и g. → кадр приземления."""
    from mcfilm import sfx
    dz = p0[2] - p1[2]
    T = (vz0 + math.sqrt(max(0.0, vz0 * vz0 + 2 * G_FILM * dz))) / G_FILM
    n = max(8, round(T * 24))
    for k in range(n + 1):
        s = k / n
        t = s * T
        z = p0[2] + vz0 * t - 0.5 * G_FILM * t * t
        a.place(f_off + k, (p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s, z),
                interp="LINEAR")
    a._free.append((f_off + 1, f_off + n - 1))
    a._loc = tuple(p1)
    sfx.mark(a.rig, f_off, "jump")
    return f_off + n


JAW = (0.0, -16.0, -3.0)     # середина пасти в осях кости head (px): тут зажата добыча


def jaw_point(d, frame):
    return bone_world(d, "head", frame, JAW)


def hold_in_jaw(a, d, f0, f1, *, drop=1.1, turn_off=0.0):
    """Добыча в пасти: каждый кадр корень персонажа — под серединой пасти на
    drop м (схвачен за грудь), курс — по курсу головы дракона + turn_off."""
    prev = None
    for f in range(f0, f1 + 1):
        sc = bpy.context.scene
        sc.frame_set(f)
        m = d.rig.matrix_world @ d.rig.pose.bones["head"].matrix
        fwd = m.to_3x3() @ Vector((0.0, -1.0, 0.0))
        t = math.degrees(math.atan2(fwd.x, -fwd.y)) + turn_off
        if prev is not None:
            t = prev + ((t - prev + 180.0) % 360.0 - 180.0)
        prev = t
        p = jaw_point(d, f)
        a.place(f, (p.x, p.y, p.z - drop), turn=t, interp="LINEAR")
    a._free.append((f0, f1))


def young_spot(L):
    """Где стоит выросший дракон на уступе (как в s8_030): → (DO, D_TURN, dat),
    dat(ahead, right, z) — точка в его осях (z от пола уступа)."""
    d_turn = L.turn + 8.0
    fx, fy = math.sin(math.radians(d_turn)), -math.cos(math.radians(d_turn))
    rx, ry = fy, -fx
    DO = (L.egg[0] - fx * 3.4, L.egg[1] - fy * 3.4)

    def dat(ahead, right, z=0.0):
        return (DO[0] + fx * ahead + rx * right, DO[1] + fy * ahead + ry * right, L.FL + z)
    return DO, d_turn, dat


# конец s8_030: дракон стоит, смотрит на замок
YOUNG_END = dict(neck_base=-33, neck=-5, head=(18, 2), wings="fold_lie", legs="crouch",
                 tail_curl=60, tail_lift=-4)
RIDE = {"leg_up.R": (70, 0, 0), "leg_lo.R": (20, 0, 0), "chest": (14, 0, 0), "head": (-6, 0, 0),
        "arm_up.R": (-34, 0, 8), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-34, 0, -8), "arm_lo.L": (-20, 0, 0)}
