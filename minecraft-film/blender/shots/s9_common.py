"""Общее для сцены 9 «Один на один»: поле перед замком (луг в долине, поляна
без елей — s8_common.FIELD_CLEAR), ночь, ливень и гроза, замок горит на горе.

Где кто стоит в начале сцены — как в конце s8_140: Херобрин там, где
спрыгнул с дракона (HB0), 1DEX1 — в ~10,8 м от него (DEX0).

Камеры сцены — с одной стороны от линии «Херобрин — 1DEX1» (+SIDE): в
кадре 1DEX1 слева, Херобрин справа (правило 180°)."""

import math

from mathutils import Matrix, Quaternion, Vector

from mcfilm import look, particles, sfx, weather
from shots import s5_common as S5
from shots import s7_out as SO
from shots import s8_common as S8

G_F = 9.81 * 1.6 / 576.0           # «киношная» гравитация, м/кадр²
WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}
PURPLE = S8.PURPLE


def gz(x, y):
    return S5.ground_z(x, y)


def ground(p):
    """Точка на земле под (x, y)."""
    return Vector((p[0], p[1], gz(p[0], p[1])))


HB0 = ground(S8.HB_LAND)
_TO_D = (ground(S8.DEX_STAND) - HB0).xy.to_3d().normalized()
DEX0 = ground(ground(S8.DEX_STAND) - _TO_D * 0.4)
# ось боя: от Херобрина к 1DEX1 и поперёк (влево от Херобрина)
AXIS = _TO_D.copy()
SIDE = Vector((-AXIS.y, AXIS.x, 0.0))
MID = ground(HB0.lerp(DEX0, 0.5))


def heading(frm, to):
    """Поворот персонажа (0 — смотрит в −Y) из frm в сторону to."""
    d = Vector(to) - Vector(frm)
    return math.degrees(math.atan2(d.x, -d.y))


def near(turn, ref):
    """Тот же поворот, но не дальше 180° от ref (без прокрутки на 360°)."""
    while turn - ref > 180:
        turn -= 360
    while turn - ref < -180:
        turn += 360
    return turn


def field_light(view, *, cam_fill=110.0):
    """Свет поля боя. Небесный заполняющий свет осады висит над замком, а поле
    в ~85 м от него — там бойцы были чёрными силуэтами (EEVEE-кадры s9_160).
    Свой мягкий свет неба над полем + слабая холодная подсветка от камеры
    (едет за активной камерой по склейкам): видны лица, скин, оружие."""
    look.area("FieldFill", tuple(MID + Vector((0.0, 6.0, 48.0))), tuple(MID), size=90.0,
              power=2800.0, color=(0.38, 0.47, 0.92), shadow=False)
    ob = look.point("CamFill", tuple(MID), color=(0.62, 0.7, 1.0), power=cam_fill, radius=0.6)
    ob.data.use_shadow = False
    c = ob.constraints.new("COPY_LOCATION")
    c.target = view
    ob.location = (0.0, 0.0, 0.0)
    c.use_offset = True
    ob.location = (0.0, 0.0, 1.1)               # чуть выше объектива — тени вниз
    return ob


def setup(F0, F1, names, cuts_at, *, seed, rain=0.55, thunder=(), crater=False, extra=None,
          rain_fade=None):
    """Ночь, ливень, огни замка, дым. names — буквы камер, cuts_at — кадры
    склеек (первая — F0). crater=True — в поле кратер (с s9_090).
    extra(w) — правка блоков мира до сборки (напр. blast_hole — дыра в мосту).
    rain_fade=(fa, fb[, rest]) — дождь стихает (струи и шум).
    Возвращает (env, cams, view)."""
    if crater:
        from mcfilm import world
        world.HMOD = crater_hmod
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9, exposure=1.3, extra=extra)
    Z = env["Z"]
    sc = env["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=30, loc=(0, 0, 0)) for n in names}
    cuts = [(f, cams[n]) for f, n in zip(cuts_at, names)]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cuts[0][1]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=seed + 1)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=seed + 2)
    particles.WIND = (1.2, 0.4, 0.0)
    field_light(view)
    if rain:
        weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=rain, lean=0.18, seed=seed + 3,
                     fade=rain_fade)
        weather.rain_sound((F0, F1), vol=0.45, seed=seed + 4, fade=rain_fade)
    sfx.at(F0, "synth/wind", vol=0.3, flat=True, var=0.0, dur=(F1 - F0) / 24.0 + 0.5)
    for k, f in enumerate(thunder):
        weather.bolt(f"Bolt{k}", tuple(MID + Vector((40.0 - 25 * k, 70.0 + 10 * k, 0.0))), f,
                     height=160.0, seed=seed + 10 + k, listener=tuple(MID))
        weather.flash_sky(f, strength=1.6)
    return env, cams, view


def splash(name, p, frame, *, count=14, size=(0.12, 0.3), seed=0, view=None):
    """Брызги мокрой травы под ногой/телом."""
    particles.dust(name, (p[0], p[1], gz(p[0], p[1]) + 0.05), frame, count=count, radius=0.3,
                   speed=(1.0, 3.0), up=(0.4, 1.3), life=(16, 30), size=size,
                   color=(0.55, 0.6, 0.62), camera=view, seed=seed)


def clash(name, p, frame, *, seed=0, view=None, flash=1.0):
    """Сталь о сталь: искры и вспышка света."""
    import bpy
    particles.burst(f"{name}_sp", tuple(p), frame, kind="spark", count=int(26 * flash),
                    speed=(2.0, 6.0), life=(6, 16), size=(0.06, 0.02), gravity=-9.0,
                    camera=view, seed=seed, radius=0.05)
    lt = bpy.data.lights.new(f"{name}_lt", "POINT")
    lt.color = (1.0, 0.85, 0.6)
    lt.shadow_soft_size = 0.1
    ob = bpy.data.objects.new(f"{name}_lt", lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = p
    for f, e in ((frame - 1, 0.0), (frame, 900.0 * flash), (frame + 5, 0.0)):
        lt.energy = e
        lt.keyframe_insert("energy", frame=f)
    sfx.clash(frame, pos=tuple(p), vol=1.0)


def pt(base, along=0.0, side=0.0, up=0.0):
    """Точка от base: вдоль оси боя (к 1DEX1), вбок (+SIDE), вверх."""
    return Vector(base) + AXIS * along + SIDE * side + Vector((0.0, 0.0, up))


# ------------------------------------------------------------------ чурбан
# обломок дубового бревна из ворот: 10×10 px в сечении, 12 px длиной (ось — z)
LOG_A, LOG_B = (3, 3, 2), (13, 13, 14)
LOG_SIDE = 10 / 16
LOG_LEN = 12 / 16


def log_chunk(name):
    from mcfilm import blocks
    return blocks.prop(name, "oak_log", LOG_A, LOG_B)


def log_halves(name):
    """Две половинки (разрез по локальной X), срез — светлая древесина."""
    from mcfilm import blocks
    a = blocks.prop(f"{name}A", "oak_log", LOG_A, (8, 13, 14), faces={"+x": "stripped_oak_log"})
    b = blocks.prop(f"{name}B", "oak_log", (8, 3, 2), LOG_B, faces={"-x": "stripped_oak_log"})
    return a, b


class Keyer:
    """Ключи матрицы объекта покадрово, без перескоков кватерниона."""

    def __init__(self, ob):
        self.ob, self.prev = ob, None
        ob.rotation_mode = "QUATERNION"

    def __call__(self, frame, m):
        loc, rot, _sc = m.decompose()
        if self.prev is not None and rot.dot(self.prev) < 0:
            rot.negate()
        self.prev = rot
        self.ob.location = loc
        self.ob.rotation_quaternion = rot
        self.ob.keyframe_insert("location", frame=frame)
        self.ob.keyframe_insert("rotation_quaternion", frame=frame)


def log_lying(direction):
    """Поворот чурбана, лежащего поперёк direction (ось бревна — поперёк, катится
    вдоль direction): локальная X → direction, Y → вниз, Z → вбок."""
    d = Vector(direction).xy.to_3d().normalized()
    sd = Vector((-d.y, d.x, 0.0))
    m = Matrix((d, Vector((0, 0, -1.0)), sd)).transposed()
    return m.to_quaternion(), sd


def roll_box(ob, f0, f1, start, direction, n_quarters, *, side=LOG_SIDE, hop=(0, 0.0),
             thud=None, view=None, seed=0):
    """Квадратное бревно катится по траве через рёбра: n четвертей оборота от
    start (центр на земле) вдоль direction, с замедлением до полной остановки
    в f1. hop = (кадров, высота) — сначала летит низко над землёй после пинка.
    Ключи на каждый кадр; стук и брызги — на каждую упавшую грань.
    → точка, где лёг (центр)."""
    q0, axis = log_lying(direction)
    d = Vector(direction).xy.to_3d().normalized()
    g0 = Vector(start)
    R = side / math.sqrt(2.0)
    D = n_quarters * side
    key = Keyer(ob)
    last_k = 0
    n = f1 - f0
    end = None
    for f in range(f0, f1 + 1):
        u = (f - f0) / n
        s_ = D * (1.0 - (1.0 - u) ** 2.2)
        th = 90.0 * s_ / side
        k = min(int(th // 90.0), n_quarters - 1)
        phi = th - 90.0 * k
        piv = g0 + d * ((k + 0.5) * side)
        al = math.radians(135.0 - phi)
        c = piv + d * (R * math.cos(al))
        c.z = gz(c.x, c.y) + R * math.sin(al)
        if hop[0] and f - f0 < hop[0]:
            t = (f - f0) / hop[0]
            c.z += hop[1] * 4.0 * t * (1.0 - t)
        q = Quaternion(axis, math.radians(th)) @ q0
        key(f, Matrix.Translation(c) @ q.to_matrix().to_4x4())
        kk = int(th // 90.0)
        if kk > last_k and f - f0 >= hop[0]:
            last_k = kk
            vol = 0.25 + 0.5 * (1.0 - u)
            sfx.at(f, "dig/wood", pos=tuple(c), vol=vol, pitch=0.8)
            if kk % 2 == 0:
                splash(f"{ob.name}_sp{kk}", c, f, count=8, size=(0.08, 0.2), seed=seed + kk,
                       view=view)
        end = c
    return end


# ------------------------------------------------------------------ точки
DEX_STOP = ground(HB0 + AXIS * 6.6)              # где 1DEX1 остановился (s9_030)
PORT_DIVE = HB0 + AXIS * 5.0 + Vector((0, 0, 0.95))  # Херобрин нырнул (s9_030)
PORT_BACK = DEX_STOP + AXIS * 3.4 + Vector((0, 0, 1.35))  # вылетел у него за спиной (s9_040)
# после сцепки (конец s9_040): поменялись местами — 1DEX1 ближе к HB0
P40_DEX = ground(DEX_STOP - AXIS * 3.3)
P40_HB = ground(DEX_STOP - AXIS * 0.9)
# конец s9_050: 1DEX1 после кувырков на колене (за HB0), Херобрин после удара ногой
P50_DEX = ground(HB0 - AXIS * 3.4)
P50_HB = ground(HB0 + AXIS * 2.85)
# подброс (s9_060): верхняя точка, где 1DEX1 завис; там — бой в воздухе (s9_070)
SKY = P50_DEX - AXIS * 0.8 + Vector((0, 0, 10.0))
# s9_080: воронка в траве, куда вбили 1DEX1, и где сел Херобрин
GPORT = ground(SKY - AXIS * 3.0) + Vector((0, 0, 0.32))
HB80 = ground(GPORT + AXIS * 1.8 + SIDE * 0.5)
# s9_090: кратер, куда 1DEX1 упал из воронки в небе (центр, уровень травы)
CRATER = ground(HB80 + AXIS * 2.0 - SIDE * 3.5)
CR_R1, CR_R2 = 1.6, 2.7          # до R1 — на 2 блока вглубь, до R2 — на 1


# s9_090: Херобрин на краю кратера (с той стороны, где стоял)
RIM = None                       # задаётся ниже, после crater_hmod (нужна земля без кратера)
# s9_050: где лёг выбитый топор 1DEX1 (печатает s9_050: «топор лёг в»)
AXE_REST = Vector((-44.1387, -92.9443, 18.0377))
AXE_YAW = 0.0
AXE_MW = (0.1269, -0.9919, 0.0006, -44.1387, -0.9919, -0.1269, -0.0005, -92.9443,
          -0.0005, 0.0006, 1.0, 18.0377, 0.0, 0.0, 0.0, 1.0)   # s9_050: «AXE_MW = …»


def ground_axe(name="AxeGround"):
    """Топор 1DEX1 лежит в траве, где упал в s9_050 (тот же поворот)."""
    from mathutils import Matrix
    from mcfilm import items
    ob = items.build("diamond_axe", obj_name=name)
    if AXE_MW is not None:
        ob.matrix_world = Matrix([AXE_MW[i * 4:(i + 1) * 4] for i in range(4)])
    else:
        ob.matrix_world = Matrix.Translation(AXE_REST) @ Matrix.Rotation(AXE_YAW, 4, "Z")
    return ob


def crater_hmod(X, Y, H):
    """world.HMOD: вырыть кратер в рельефе (клетки по центрам)."""
    import numpy as np
    d = np.hypot(X + 0.5 - CRATER.x, Y + 0.5 - CRATER.y)
    return H - np.where(d < CR_R1, 2.0, np.where(d < CR_R2, 1.0, 0.0))


_TO_HB = (HB80 - CRATER).xy.to_3d().normalized()
RIM = ground(CRATER + _TO_HB * (CR_R2 + 0.45))


def lie_spot(p_from):
    """s9_100: куда Херобрин бросил 1DEX1 — на спину, ногами к нему, топор
    справа, чуть дальше руки (s9_130: дотянуться, проведя рукой по траве).
    → (ноги в момент удара о землю, ноги в покое, куда летел).

    Плечо (ось руки) у 1DEX1 — 1,26 м от ног и 0,29 м вбок, до рукояти в
    кулаке 0,5 м: рукоять (начало координат топора) — в 0,42 м от плеча,
    рука отведена на 65° от тела."""
    tdir = (AXE_REST - p_from).xy.to_3d().normalized()
    for _ in range(3):
        face = -tdir
        right = Vector((face.y, -face.x, 0.0))
        rest = ground(AXE_REST - right * 0.674 - tdir * 1.082)
        tdir = (rest - p_from).xy.to_3d().normalized()

    def body_z(p):
        # лежит плашмя: высота — по самой высокой клетке под телом (ноги могут
        # свисать над краем кратера, но тело не уходит в ступеньку)
        return max(gz(*(p + tdir * k).xy) for k in (0.05, 0.6, 1.2, 1.75))
    rest = Vector((rest.x, rest.y, body_z(rest)))
    land = rest - tdir * 0.7
    land = Vector((land.x, land.y, body_z(land)))
    return land, rest, tdir


def throat_hold():
    """s9_100: где 1DEX1 висит, схваченный за горло (ноги)."""
    fwd = (CRATER - RIM).xy.to_3d().normalized()
    left = Vector((-fwd.y, fwd.x, 0.0))
    # горло (0,04 над шеей) должно быть в длине руки (0,5 м) от его левого плеча
    p = RIM + fwd * 0.5 + left * 0.33
    p.z = RIM.z + 0.08
    return p


LIE_LAND, LIE_REST, LIE_DIR = lie_spot(throat_hold())
# 1DEX1 лежит: ноги в LIE_REST, смотрит (лицом вверх) «на» Херобрина: голова — по LIE_DIR
LIE_TURN = heading(LIE_REST, LIE_REST - LIE_DIR)
LIE_RIGHT = Vector((-LIE_DIR.y, LIE_DIR.x, 0.0))   # правая рука лежащего 1DEX1 (там топор)
# s9_110–s9_140: Херобрин стоит над ним справа, у колен (лезвие топора — у бедра,
# в 0,5 м от него), лицом к груди
HB_STAND = ground(LIE_REST + LIE_DIR * 0.1 + LIE_RIGHT * 1.15)
HB_STAND_TURN = heading(HB_STAND, LIE_REST + LIE_DIR * 1.0)


def p140():
    """s9_140: (где была грудь 1DEX1 — там меч в земле, где рубил Херобрин,
    где 1DEX1 встал после переката, куда отошёл). Считать внутри шота (кратер)."""
    chest = ground(LIE_REST + LIE_DIR * 1.1)
    v = (HB_STAND - chest).xy.to_3d().normalized()
    hb = ground(chest + v * 0.85)
    roll = ground(LIE_REST - LIE_RIGHT * 0.62)
    away = (roll - hb).xy.to_3d().normalized()
    # отходит по ровному: всё под ногами (±0,35 м) — на высоте, где встал
    # (раньше уходил в «карман» кратера спиной к стенке — нога в ней)
    dex = None
    for k in range(13):
        for sgn in (1.0, -1.0):
            ang = math.radians(5.0 * k) * sgn
            d = Vector((away.x * math.cos(ang) - away.y * math.sin(ang),
                        away.x * math.sin(ang) + away.y * math.cos(ang), 0.0))
            q = ground(roll + d * 1.6)
            if all(abs(gz(q.x + dx, q.y + dy) - roll.z) < 0.01
                   for dx in (-0.35, 0.0, 0.35) for dy in (-0.35, 0.0, 0.35)):
                dex = q
                break
        if dex is not None:
            break
    if dex is None:
        dex = ground(roll + away * 1.6)
    return chest, hb, roll, dex


def crater_cells():
    """Блоки, которых в кратере нет: [(x, y, z блока, верхний ли), ...] —
    z блока = его нижняя грань (как в мире)."""
    out = []
    cx, cy = CRATER.x, CRATER.y
    for x in range(math.floor(cx - CR_R2) - 1, math.floor(cx + CR_R2) + 2):
        for y in range(math.floor(cy - CR_R2) - 1, math.floor(cy + CR_R2) + 2):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            n = 2 if d < CR_R1 else 1 if d < CR_R2 else 0
            top = int(CRATER.z) - 1          # верхний блок травы (z грани − 1)
            for k in range(n):
                out.append((x, y, top - k, k == 0))
    return out


def root(a, f):
    """Ноги персонажа (кость root) в мире в кадре f."""
    import bpy
    bpy.context.scene.frame_set(f)
    return a.rig.matrix_world @ a.rig.pose.bones["root"].head


def white_flash(cam, frame, *, hold=2, fade=10, strength=1.0, name="WhiteFlash"):
    """Белая вспышка на весь кадр (сталь о сталь): белый лист перед объективом
    камеры cam, гаснет за fade кадров."""
    import bpy
    m = bpy.data.materials.new(f"{name}_mat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.97, 0.92, 1.0)
    em.inputs["Strength"].default_value = 3.0 * strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    val = nt.nodes.new("ShaderNodeValue")
    val.name = "Fade"
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(val.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = cam
    ob.location = (0.0, 0.0, -0.12)
    ob.visible_shadow = False
    for f, v in ((frame - 1, 0.0), (frame, 1.0), (frame + hold, 1.0), (frame + hold + fade, 0.0)):
        val.outputs[0].default_value = v
        val.outputs[0].keyframe_insert("default_value", frame=f)
    return ob


def back_rolls(a, frame, n=2, dist=2.8, dur=11, end_pose=None):
    """Кувырки назад по траве (после удара): n раз, всего dist м, с торможением.
    Ноги — от текущего place, против взгляда. → кадр конца (присел)."""
    from mcfilm import anim
    x0, y0, z0 = a._loc
    fx, fy = a._fwd()
    path = 'pose.bones["cog"].rotation_euler'
    f_end = frame + n * dur
    a.key(path, 0, frame, 0.0, "BEZIER", "cog")
    a.key(path, 0, f_end - 1, math.radians(-360.0 * n), "BEZIER", "cog")
    a.key(path, 0, f_end, 0.0, "CONSTANT", "cog")
    a.pose(frame, "tuck", extra={"drop": 6})
    a.pose(f_end - 2, "tuck", extra={"drop": 6})
    steps = max(4, f_end - frame)
    for k in range(steps + 1):
        t = k / steps
        s_ = dist * (1.0 - (1.0 - t) ** 1.6)
        p = Vector((x0 - fx * s_, y0 - fy * s_, 0.0))
        p.z = gz(p.x, p.y) + 0.22 * abs(math.sin(math.pi * n * t))
        a.place(frame + k, tuple(p), interp="LINEAR")
    p = Vector((x0 - fx * dist, y0 - fy * dist, 0.0))
    a._loc = (p.x, p.y, gz(p.x, p.y))
    a.place(f_end, a._loc)
    a.pose(f_end, end_pose or "crouch", easing="EASE_OUT")
    for k in range(n):
        sfx.mark(a.rig, frame + k * dur + dur // 2, "roll")
    _ = anim
    return f_end


def dutch(cam, tgt, angle, view_dir):
    """Завал горизонта: камера (TRACK_TO на tgt из look.camera_move) берёт «верх»
    от оси Z цели, а цель повёрнута на angle° вокруг направления взгляда."""
    con = next(c for c in cam.constraints if c.type == "TRACK_TO")
    con.use_target_z = True
    tgt.rotation_mode = "QUATERNION"
    tgt.rotation_quaternion = Quaternion(Vector(view_dir).normalized(), math.radians(angle))


def glint(weapon, frame, *, dur=9, strength=60.0, name="Glint"):
    """Блик бежит по лезвию от гарды к острию (frame … frame+dur)."""
    import bpy
    bb = [Vector(c) for c in weapon.bound_box]
    lo = Vector((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    me = bpy.data.meshes.new(f"{name}_mesh")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(f"{name}_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.95, 0.9, 1.0)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(mat)
    ob.parent = weapon
    ob.matrix_parent_inverse.identity()
    sc_w = weapon.matrix_world.to_scale()
    r = 0.035 / max(1e-6, abs(sc_w.x))
    for k, (u, s) in enumerate(((0.35, 0.0), (0.45, 1.0), (0.8, 1.3), (0.95, 0.0))):
        f = frame + round(dur * k / 3)
        p = lo.lerp(hi, u)
        ob.location = (p.x, p.y, hi.z + 0.01 / max(1e-6, abs(sc_w.z)))
        ob.scale = (r * s, r * s, r * s)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)
    ob.visible_shadow = False
    return ob


# ---------------------------------------------------------------------------
# После s9_160: где стоят 1DEX1 и Херобрин, где легла отрубленная рука
# (числа — из сборки s9_160: печатает «S9_160 конец / FOREARM_REST / HILT_REST»)
# ---------------------------------------------------------------------------
D160 = Vector((-44.499, -92.901, 18.0))
D160_TURN = 62.3
H160 = Vector((-43.299, -93.973, 18.0))
H160_TURN = -93.7
FOREARM_REST = Matrix(((0.1049, 0.6777, 0.7278, -42.3658),
                       (0.0918, -0.7353, 0.6715, -92.4151),
                       (0.9902, -0.0037, -0.1394, 18.1121),
                       (0.0, 0.0, 0.0, 1.0)))
HILT_REST = Matrix(((0.9508, 0.2914, 0.1049, -42.5643),
                    (-0.3011, 0.9492, 0.0918, -92.1997),
                    (-0.0728, -0.1189, 0.9902, 18.1132),
                    (0.0, 0.0, 0.0, 1.0)))
BREAK_AT = 0.55              # где сломан красный меч (доля от рукояти)


def lying_arm(hb, frame):
    """Херобрин уже без правого предплечья (обрубок у локтя), меча в руке
    нет, а сама рука с обломком меча лежит в траве — как легла в s9_160.
    frame — кадр среза (до начала шота). → dict(stump, arm, hilt)."""
    import bpy
    from mcfilm import gore, physics, tex
    keep = sfx.at
    sfx.at = lambda *a, **k: None          # без крика: это было в прошлом шоте
    try:
        res = gore.sever(hb.ch, "arm_lo.R", frame, push=(0.0, 0.0, 0.0), spin=0.0, seed=1,
                         life=0.3, spray=False)
    finally:
        sfx.at = keep
    arm = res["piece"]
    sc = bpy.context.scene
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    m_bone = hb.rig.matrix_world @ hb.rig.pose.bones["arm_lo.R"].matrix
    mp0 = arm.matrix_world.copy()
    for fc in tex.fcurves(arm):
        if fc.data_path in ("location", "rotation_quaternion"):
            fc.keyframe_points.clear()
    arm.matrix_world = FOREARM_REST @ m_bone.inverted() @ mp0
    arm.keyframe_insert("location", frame=frame)
    arm.keyframe_insert("rotation_quaternion", frame=frame)
    # обломок меча: клинок сломан там же, где в s9_160
    w = hb.weapon
    bb = [Vector(c) for c in w.bound_box]
    tip = max(bb, key=lambda c: c.x * c.x + c.y * c.y)
    d = Vector((tip.x, tip.y, 0.0))
    piece = S5.break_item(w, d * BREAK_AT, d.normalized(), name=f"{w.name}_tipgone")
    bpy.data.objects.remove(piece)
    hilt, _mw = physics._free_copy(w, frame)
    hilt.matrix_world = HILT_REST
    hilt["grip_free"] = 0
    w["grip_free"] = 0
    w["_kept_hidden"] = True               # show_from его не покажет
    return dict(stump=res["stump"], arm=arm, hilt=hilt)


# ---------------------------------------------------------------------------
# Дыра в мосту от TNT (s9_190 — взрыв, дальше — дыра). TNT стоял в клетке
# S5.DROP_CELL на западном бревне; доски и брёвна вокруг вынесло.
# ---------------------------------------------------------------------------
BLAST_CELLS = [(-3, -46), (-3, -45), (-3, -44), (-2, -46), (-2, -45), (-2, -44),
               (-1, -45), (-1, -44)]


def _deck_z(w):
    """Высота слоя досок моста (клетка z) — ищем по самому мосту."""
    for z in range(0, 300):
        if w.get((-1, -47, z)) == "spruce_planks":
            return z
    raise RuntimeError("не нашёл доски моста")


def blast_hole(w):
    """extra для setup: убрать клетки настила, которые вынесло взрывом."""
    z = _deck_z(w)
    for x, y in BLAST_CELLS:
        w.set((x, y, z), None)


def deck_blocks(Z, f_gone=None):
    """Те же клетки настила отдельными блоками (до взрыва мост целый):
    в кадре f_gone они исчезают — их место занимают летящие обломки."""
    from mcfilm import blocks
    out = []
    for x, y in BLAST_CELLS:
        log = x in (-3, 3)
        ob = blocks.prop(f"DeckBlk_{x}_{y}", "spruce_log" if log else "spruce_planks")
        ob.location = (x + 0.5, y + 0.5, Z - 0.5)
        if log:                                       # бревно вдоль моста (ось y)
            ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        if f_gone is not None:
            S5.key_visible(ob, f_gone, False)
        out.append(ob)
    return out
