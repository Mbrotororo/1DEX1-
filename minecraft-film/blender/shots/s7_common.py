"""Общее для сцены 7 «ТАЙНЫЕ ХОДЫ» (s7_010 … s7_050 — под замком).

Старая шахта под замком: тоннель 5 блоков в ширину и 4 в высоту, рельсы по
середине. Путь (осевая линия рельсов, уровень рельса z = 0):

    станция  y −8…3: зал 9×12, высота 6, в потолке люк (из проулка, s6_110);
             под люком — две сцепленные вагонетки; рельсы тут — «золотые»
             (powered), загораются, когда Хранительница бьёт посохом;
    прямой   y 3…228 вдоль +Y: опоры (брёвна в стенах + балка под потолком)
             каждые 6 м, фонари на каждой второй;
    гравий   y 150…176: потолок из гравия на свободных столбах (их рубят, s7_040);
    тьма     y 196…236: без фонарей, паутина — там Улыбка (s7_050);
    поворот  направо, на +X (радиус 7), дальше прямо к выходу на скалу.

Координаты сцены свои (это не мир замка): тоннель стоит отдельно, вокруг —
темнота. Вагонетки: 1DEX1 — в передней (Cart1), Хранительница — в задней.

    T = S7.tunnel(F0, F1)                  # мир, свет, путь T["track"]
    c1, c2, s_of = S7.carts(F0, F1, speeds=[(f, v), ...], s0=...)
    S7.seat(anim, cart)                    # седок в осях вагонетки
"""

import math
import random

import bpy
import numpy as np
from mathutils import Vector

from mcfilm import anim, blocks, items, look, minecart, particles, props3d, sfx, terrain
from shots import s5_common as S5
from shots import s6_common as S6

FLOOR = 0.0
AXIS_Z = 2.0                   # середина сечения тоннеля
HALF = 2.5                     # полуширина (5 блоков)
TOP = 4                        # потолок — блоки на z = 4 (воздух z 0…3)
STATION = dict(x=(-4, 4), y=(-9, 3), z=(0, 5))
HATCH_Y = (-4, -1)             # проём люка в потолке станции (x = 0)
HATCH_H = 7                    # высота шахты люка над потолком (z 6…12)
TURN_Y = 228.5
TURN_R = 7.0
EXIT_X = 60.5
ROUTE = [(0.5, -7.5, 0.0), (0.5, TURN_Y, 0.0), (EXIT_X, TURN_Y, 0.0)]
GRAVEL = (150, 176)            # потолок из гравия, свободные столбы
CHOP_Y = 174                   # балку этого ряда 1DEX1 подрубает (s7_040)
DARK = (196, 238)              # без фонарей
SUPPORT_EVERY = 6.0
POWERED = (-8, 8)              # «золотые» рельсы станции (y)
# вагонетки на станции: передняя (1DEX1) под люком y = −1,5, задняя за ней
CART1_S0 = 6.05                # s пути для y = −1.45
CART_GAP = minecart.GAP


def track():
    return minecart.Track(ROUTE, radius=TURN_R)


# ------------------------------------------------------------------ мир
def _path_xy(tr, step=0.1):
    n = int(tr.length / step) + 1
    return np.array([tuple(tr.pos(i * step))[:2] for i in range(n)]), step


def _dist_field(P, xs, ys):
    """Минимальное горизонтальное расстояние от середин клеток до пути."""
    X, Y = np.meshgrid(np.asarray(xs, float) + 0.5, np.asarray(ys, float) + 0.5)
    pts = np.stack([X.ravel(), Y.ravel()], 1)
    out = np.full(len(pts), 1e9)
    S = np.zeros(len(pts))
    for i in range(0, len(P), 400):
        seg = P[i:i + 400]
        d = ((pts[:, None, :] - seg[None, :, :]) ** 2).sum(-1)
        j = d.argmin(1)
        m = d[np.arange(len(pts)), j]
        better = m < out
        out[better] = m[better]
        S[better] = (i + j[better])
    return np.sqrt(out).reshape(X.shape), S.reshape(X.shape)


def _rail_cells(tr):
    """Клетки рельсов по пути (4-связно) по порядку."""
    cells = []
    s = 0.0
    while s <= tr.length:
        p = tr.pos(s)
        c = (math.floor(p.x), math.floor(p.y))
        if not cells or cells[-1] != c:
            if cells:
                px, py = cells[-1]
                if abs(c[0] - px) + abs(c[1] - py) == 2:      # диагональ — ступенька
                    mid = (c[0], py) if abs(p.x - (c[0] + 0.5)) < abs(p.y - (c[1] + 0.5)) \
                        else (px, c[1])
                    cells.append(mid)
            cells.append(c)
        s += 0.05
    return cells


# rail_corner.png как в файле соединяет −Y и +X; каждый поворот UV — на 90° по часовой
_CORNER = {frozenset(((0, -1), (1, 0))): 0, frozenset(((0, -1), (-1, 0))): 1,
           frozenset(((-1, 0), (0, 1))): 2, frozenset(((0, 1), (1, 0))): 3}


def _rail_types(cells):
    out = {}
    for i, c in enumerate(cells):
        nb = []
        if i > 0:
            nb.append((cells[i - 1][0] - c[0], cells[i - 1][1] - c[1]))
        if i + 1 < len(cells):
            nb.append((cells[i + 1][0] - c[0], cells[i + 1][1] - c[1]))
        if len(nb) == 1:
            nb.append((-nb[0][0], -nb[0][1]))
        a, b = nb
        if a[0] == -b[0] and a[1] == -b[1]:
            out[c] = ("rail", "y" if a[0] == 0 else "x")
        else:
            out[c] = ("rail_corner", _CORNER.get(frozenset((a, b)), 0))
    return out


def _wall_block(x, y, z, rng, seed):
    n1 = terrain.value_noise(x * 1.0 + z * 0.7, y * 1.0 - z * 0.4, seed, 5.0)
    n2 = terrain.value_noise(x * 0.8 - z * 0.5, y * 1.1 + z * 0.9, seed + 5, 4.0)
    r = rng.random()
    if r < 0.035:
        return "coal_ore"
    if r < 0.05:
        return "iron_ore"
    if r < 0.058:
        return "copper_ore"
    if n1 > 0.72:
        return "andesite"
    if n2 > 0.74:
        return "gravel" if z >= 1 else "dirt"
    if n2 < 0.2:
        return "tuff"
    if r > 0.93:
        return "cobblestone"
    return "stone"


def build_blocks(*, seed=7, gravel_drop=False):
    """World тоннеля. Возвращает (w, info): info — опоры, фонари, клетки
    рельсов, «золотые» рельсы и клетки гравия над столбами (для обвала)."""
    tr = track()
    rng = random.Random(seed)
    P, step = _path_xy(tr)
    x0, x1, y0, y1 = -12, int(EXIT_X) + 8, -14, int(TURN_Y) + 12
    xs, ys = range(x0, x1 + 1), range(y0, y1 + 1)
    D, Si = _dist_field(P, xs, ys)
    air = set()
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            if D[j, i] <= HALF:
                for z in range(0, TOP):
                    air.add((x, y, z))
    sx, sy, sz = STATION["x"], STATION["y"], STATION["z"]
    for x in range(sx[0], sx[1] + 1):
        for y in range(sy[0], sy[1] + 1):
            for z in range(sz[0], sz[1] + 1):
                air.add((x, y, z))
    # люк в потолке станции
    for y in range(HATCH_Y[0], HATCH_Y[1] + 1):
        for z in range(sz[1] + 1, sz[1] + 1 + HATCH_H):
            air.add((0, y, z))
    w = blocks.World()
    for (x, y, z) in air:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (x + dx, y + dy, z + dz)
                    if q not in air and q not in w.blocks:
                        w.set(q, _wall_block(*q, rng, seed))
    # пол: под рельсами камень/булыжник (без руды и гравия)
    for (x, y, z) in list(air):
        if z == 0 and (x, y, -1) in w.blocks:
            w.set((x, y, -1), "stone" if rng.random() < 0.7 else "cobblestone")
    # люк: обрамление досками, сверху — открытая крышка (prop) ставит шот
    for y in range(HATCH_Y[0] - 1, HATCH_Y[1] + 2):
        for x in (-1, 1):
            if (x, y, sz[1] + 1) in w.blocks:
                w.set((x, y, sz[1] + 1), "oak_planks")
    info = dict(track=tr, supports=[], lanterns=[], posts=[], gravel=[], powered=[])
    # станция: четыре фонаря под потолком по углам
    for x, y in ((-3, -7), (3, -7), (-3, 2), (3, 2)):
        w.set((x, y, sz[1]), "lantern", "hang")
        info["lanterns"].append((x, y, sz[1]))
    # рельсы
    cells = _rail_cells(tr)
    types = _rail_types(cells)
    for c in cells:
        name, meta = types[c]
        if POWERED[0] <= c[1] <= POWERED[1] and name == "rail" and c[0] == 0:
            info["powered"].append((c, meta))
            continue
        w.set((c[0], c[1], 0), name, meta)
    info["rails"] = cells
    # опоры: брёвна в стенах на уровне 0…3 и балка досок в потолке
    s = 14.0
    k = 0
    while s < tr.length - 4:
        p, t = tr.pos(s), tr.tangent(s)
        n = Vector((-t.y, t.x, 0.0))
        y = p.y
        in_station = STATION["y"][0] - 1 <= y <= STATION["y"][1] + 1 and p.x < 3
        if not in_station:
            for lat in (-3, 3):
                q = p + n * lat
                cx, cy = math.floor(q.x), math.floor(q.y)
                for z in range(0, TOP):
                    if (cx, cy, z) in w.blocks:
                        w.set((cx, cy, z), "oak_log")
            for lat in range(-3, 4):
                q = p + n * lat
                cx, cy = math.floor(q.x), math.floor(q.y)
                if (cx, cy, TOP) in w.blocks:
                    w.set((cx, cy, TOP), "oak_planks")
            info["supports"].append((s, (p.x, p.y)))
            dark = DARK[0] <= y <= DARK[1] and p.x < 3 or (p.x > 3 and p.x < 14)
            if not dark and not (GRAVEL[0] <= y <= GRAVEL[1]):
                q = p + n * -2
                cell = (math.floor(q.x), math.floor(q.y), TOP - 1)
                if cell in air:
                    w.set(cell, "lantern", "hang")
                    info["lanterns"].append(cell)
            k += 1
        s += SUPPORT_EVERY
    # гравий: потолок и над ним ещё два слоя; под ним — свободные столбы слева
    # gravel_drop: гравий над тоннелем (x −2…2) в рядах без балок и над
    # подрубленной балкой CHOP_Y — не в мире, а в info["gravel"] (его роняет шот);
    # сама балка CHOP_Y — в info["beam"]
    info["beam"] = []
    for y in range(GRAVEL[0], GRAVEL[1] + 1):
        beam_row = y % 4 == 2
        drop_row = gravel_drop and (not beam_row or y == CHOP_Y)
        for x in range(-3, 4):
            for z in (TOP, TOP + 1, TOP + 2):
                if drop_row and -2 <= x <= 2:
                    info["gravel"].append((x, y, z))
                else:
                    w.set((x, y, z), "gravel")
            w.set((x, y, TOP + 3), "stone")             # над гравием — камень
        if beam_row:
            for z in range(0, TOP - 1):
                w.set((-2, y, z), "oak_fence")
            info["posts"].append((-2, y))
            if y != CHOP_Y and (y - GRAVEL[0]) % 8 == 4:
                w.set((2, y, TOP - 2), "lantern", "hang")       # фонарь под балкой
                info["lanterns"].append((2, y, TOP - 2))
            for x in range(-2, 3):
                if gravel_drop and y == CHOP_Y:
                    info["beam"].append((x, y, TOP - 1))
                else:
                    w.set((x, y, TOP - 1), "oak_planks")
    # паутина в тёмной части (в верхних углах)
    for y in range(DARK[0], int(TURN_Y) - 3):
        if rng.random() < 0.18:
            x = rng.choice((-2, 2))
            if (x, y, TOP - 1) in air and w.get((x, y, TOP - 1)) is None:
                w.set((x, y, TOP - 1), "cobweb")
    info["air"] = air
    return w, info


def tunnel(F0, F1, *, seed=7, gravel_drop=False, station=True, exposure=0.0,
           dust=True, ambient=0.5, lantern_power=320.0):
    """Мир тоннеля + рендер + свет. Возвращает dict(ob, track, info, ...)."""
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    wd = look.world("night", fog_density=0, clouds=False)
    # под землёй неба нет: слабый тёплый «воздух шахты» вместо него (заполняющий)
    nt = wd.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    for ln in list(bg.inputs["Color"].links):
        nt.links.remove(ln)
    bg.inputs["Color"].default_value = (0.055, 0.045, 0.04, 1.0)
    bg.inputs["Strength"].default_value = ambient
    w, info = build_blocks(seed=seed, gravel_drop=gravel_drop)
    ob = w.build("Tunnel", frames=(F0, F1), sway=False, lights=True)
    # фонари шахты: тёплые, мягкие
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.parent is ob:
            o.data.energy = lantern_power
            o.data.shadow_soft_size = 0.25
            o.data.cutoff_distance = 18.0
    out = dict(ob=ob, world=w, track=info["track"], info=info)
    # «золотые» рельсы станции: выкл. и вкл. (переключает шот)
    cells_off = [((c[0], c[1], 0), "powered_rail", m) for c, m in info["powered"]]
    cells_on = [((c[0], c[1], 0), "powered_rail_on", m) for c, m in info["powered"]]
    out["powered_off"] = S5.prop_world("PoweredOff", cells_off, (0, 0, 0), frames=(F0, F1))
    out["powered_on"] = S5.prop_world("PoweredOn", cells_on, (0, 0, 0), frames=(F0, F1))
    if dust:
        d = look.dust("TunnelDust", (-6, -12, 0), (6, 5, 12), density=0.045,
                      color=(1.0, 0.85, 0.7))
        d["aura"] = 1          # camcheck (Workbench) его не рисует
    look.compositor(grade="neutral", bloom=0.75, vignette=0.45, threshold=0.8)
    sc.view_settings.exposure = 1.0 + exposure
    return out


def powered_switch(T, frame):
    """С кадра frame «золотые» рельсы горят (искры редстоуна)."""
    S5.key_visible(T["powered_off"], frame, False)
    S5.key_visible(T["powered_on"], frame, True)
    sfx.at(frame, "random/click", pos=(0.5, -1.5, 0.2), vol=0.8, pitch=0.8)


# ------------------------------------------------------------------ вагонетки
def carts(F0, F1, *, speeds, s0=CART1_S0, seed=70, lantern=False):
    """Две сцепленные вагонетки: Cart1 (впереди) и Cart2. → (c1, c2, s_of)."""
    tr = track()
    c1 = minecart.build("Cart1")
    c2 = minecart.build("Cart2")
    s_of = minecart.ride(c1, tr, F0, F1, s0=s0, speeds=speeds, seed=seed)
    minecart.ride(c2, tr, F0, F1, s_of=lambda f: s_of(f) - CART_GAP, seed=seed + 1)
    if lantern:
        cart_lantern(c1)
    return c1, c2, s_of


# столбик фонаря на переднем борту вагонетки (оси вагонетки, м): стоит на
# правом краю торца, перекладина вперёд, с неё на цепочке висит фонарь
LANTERN_POST = (0.40, 0.47, 0.535, 0.605)          # x0, x1, y0, y1
LANTERN_POST_TOP = 1.20
LANTERN_HANG = (0.435, 0.76)                       # x, y ушка фонаря
LANTERN_CHAIN = 0.08                               # длина цепочки до ушка


def _lantern_mount(cart):
    """Столбик + перекладина (доски) и цепочка — фонарю есть на чём висеть."""
    mesh = blocks._Mesh()
    wood = blocks._materials_for("oak_fence")["side"]
    chain = blocks._materials_for("iron_chain")["side"]
    px = 16.0
    x0, x1, y0, y1 = LANTERN_POST
    zt = LANTERN_POST_TOP
    uv = {f: (6, 0, 8, 16) for f in ("+x", "-x", "+y", "-y")}
    uv["+z"] = uv["-z"] = (6, 6, 8, 8)
    # столбик от верха борта
    blocks._box_px(mesh, (0, 0, 0), (x0 * px, y0 * px, minecart.WALL_TOP * px),
                   (x1 * px, y1 * px, zt * px), uv, wood)
    # перекладина вперёд до ушка
    hx, hy = LANTERN_HANG
    blocks._box_px(mesh, (0, 0, 0), (x0 * px, y1 * px, (zt - 0.06) * px),
                   (x1 * px, (hy + 0.04) * px, zt * px), uv, wood)
    # цепочка: два скрещённых узких квадрата
    za, zb = zt - 0.06 - LANTERN_CHAIN, zt - 0.06
    w = 1.5 / 16 / 2
    for (ax, ay), (bx, by) in (((hx - w, hy), (hx + w, hy)), ((hx, hy - w), (hx, hy + w))):
        q = [(ax, ay, za), (bx, by, za), (bx, by, zb), (ax, ay, zb)]
        mesh.quad(q, ((0, 1 - 2 / 16), (3 / 16, 1 - 2 / 16), (3 / 16, 1.0), (0, 1.0)), chain)
    ob = mesh.build(f"{cart.name}_LanternPost")
    ob.parent = cart
    return ob


def cart_lantern(cart, *, power=55.0, sway=True):
    """Фонарь на столбике переднего борта: висит на цепочке, качается на ходу,
    свет на седоков, едет с вагонеткой."""
    _lantern_mount(cart)
    lan = props3d.lantern(f"{cart.name}_Lantern", light=False)
    lan.parent = cart
    hx, hy = LANTERN_HANG
    z_ear = LANTERN_POST_TOP - 0.06 - LANTERN_CHAIN
    lan.location = (hx, hy, z_ear)
    if sway:
        sc = bpy.context.scene
        props3d.lantern_sway(lan, sc.frame_start, sc.frame_end, amp=9.0, period=22,
                             seed=len(cart.name))
    li = look.point(f"{cart.name}_LanternLight", (0, 0, 0), color=(1.0, 0.66, 0.35),
                    power=power, radius=0.12)
    li.parent = cart
    li.location = (hx, hy, z_ear - 0.27)
    li.data.shadow_soft_size = 0.12
    return lan, li


def cart_sound(cart, f0, f1, s_of, *, vol=0.9):
    """Грохот колёс кусками по 2 с; громкость — от скорости."""
    f = f0
    while f < f1:
        v = abs(s_of(f + 1) - s_of(f)) * 24
        if v > 0.8:
            sfx.at(f, "minecart/base", obj=cart, vol=vol * min(1.0, v / 7.0),
                   pitch=0.85 + 0.03 * min(v, 9), var=0.0, dur=2.1)
        f += 48


def seat(a, cart):
    minecart.seat(a, cart)


# ------------------------------------------------------------------ герои
def dex(*, frame=1, loc=(0, 0, 0), turn=0.0):
    """1DEX1: топор за спиной, готов выхватить (S5.draw_axe)."""
    a = S5.dex(axe_in_hand=True, frame=frame, loc=loc, turn=turn)
    a.axe_hand = a.weapon
    a.axe_back = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(a.ch, a.axe_back, "axe")
    return a


def axe_hidden_until(a, frame):
    """Топор в руке спрятан до frame (его выхватят draw_axe(frame − 5))."""
    S5.key_visible(a.axe_hand, frame, True)


def axe_in_hand_from_start(a, f0):
    S5.key_visible(a.axe_back, f0, False)


# яйцо под левой рукой у бедра (правая свободна — топор)
EGG_LEFT = {"arm_up.L": (-22, 0, 16), "arm_lo.L": (-62, 0, 0)}
EGG_AT_LEFT = (0.27, -0.13, 0.60)


EGG_ARM = (0.0, -0.40, 0.80)


def held_egg(a, frame=1, *, loc=EGG_ARM, light=True, power=12.0):
    """Яйцо у груди a (кость chest) с фиолетовым светом над ним. → (egg, light)."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    egg = props3d.dragon_egg("Egg_held", (0, 0, 0), scale=S6.EGG_SCALE)
    items.attach(egg, a.rig, "chest", loc, (0.0, 0.0, 0.0))
    egg["grip_free"] = 0
    egg["att_loc"] = list(loc)
    egg["att_base"] = list(egg.location)
    li = None
    if light:
        li = look.point("EggLight", (0, 0, 0), color=(0.62, 0.22, 1.0), power=power,
                        radius=0.15)
        S6.light_to_held(li, egg, frame, up=0.35)
    return egg, li


def egg_move(egg, a, keys, *, easing="EASE_IN_OUT"):
    """Переложить яйцо: keys = [(кадр, loc)] — loc в осях персонажа в покое,
    как у held_egg (EGG_ARM у груди, EGG_AT_LEFT под левой рукой)."""
    from mathutils import Vector
    bone = a.rig.data.bones["chest"]
    R = (bone.matrix_local.to_3x3() @ egg.matrix_parent_inverse.to_3x3()).inverted()
    base, at = Vector(egg["att_base"]), Vector(egg["att_loc"])
    for f, loc in keys:
        egg.location = base + R @ (Vector(loc) - at)
        egg.keyframe_insert("location", frame=f)
    from mcfilm import tex
    for fc in tex._fcurves(egg):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.easing = easing


def draw_axe_at(d, frame, *, base="kneel", extra=None, settle=14):
    """Как S5.draw_axe, но из любой стойки (на коленях в вагонетке): рука за
    плечо — хват (frame + 5) — топор к бою (frame + settle)."""
    extra = dict(extra or {})
    reach = {"arm_up.R": (-172, 0, -18), "arm_lo.R": (-70, 0, 0), "head": (-4, 10, 0),
             "chest": (-4, -10, 0)}
    pull = {"arm_up.R": (-150, 0, 10), "arm_lo.R": (-20, 0, 0), "chest": (-6, 8, 0)}
    ready = {"arm_up.R": (-34, 0, -6), "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0)}
    d.pose(frame, base, extra={**extra, **reach}, easing="EASE_OUT")
    S5.key_visible(d.axe_back, frame + 5, False)
    S5.key_visible(d.axe_hand, frame + 5, True)
    sfx.at(frame + 5, "item/armor/equip_iron", obj=d.rig, vol=0.6, pitch=1.3)
    d.pose(frame + 8, base, extra={**extra, **pull}, easing="EASE_IN")
    d.pose(frame + settle, base, extra={**extra, **ready}, easing="EASE_OUT")
    sfx.at(frame + 10, "entity/player/attack/sweep", obj=d.rig, vol=0.6)
    return frame + settle


def cart_y(s_of, frame, track_=None):
    """y передней вагонетки на прямом участке (трасса идёт по x = 0,5 на +Y)."""
    return ROUTE[0][1] + s_of(frame)


def on_cart(ob, cart):
    """Камеру / цель — в оси вагонетки (едут вместе с ней)."""
    ob.parent = cart
    ob.matrix_parent_inverse.identity()
    return ob


def surface_frames(name, *, wall_x=3.0, ceil_z=4.0):
    """Две вложенные пустышки для бега по стене и потолку (правая стена x = 3).
    Персонаж — дочерний к второй; его оси (lx, ly, lz):
      пол (оба поворота 0):        мир = (wall_x + ceil_z + lx, ly, lz)
      стена (первая −90° по Y):     мир = (wall_x − lz, ly, ceil_z + lx)
      потолок (обе −90°):          мир = (wall_x − lx, ly, ceil_z − lz)
    Поворот делать, когда ноги в углу (lx = −ceil_z для пол→стена, lx = 0 для
    стена→потолок): угол — ось поворота, ноги не уходят в камень. → (f1, f2)."""
    f1 = bpy.data.objects.new(f"{name}_Floor2Wall", None)
    f2 = bpy.data.objects.new(f"{name}_Wall2Ceil", None)
    for o in (f1, f2):
        bpy.context.scene.collection.objects.link(o)
        o.empty_display_size = 0.3
    f1.location = (wall_x, 0.0, 0.0)
    f2.parent = f1
    f2.matrix_parent_inverse.identity()
    f2.location = (ceil_z, 0.0, 0.0)
    return f1, f2


def surface_turn(fr, f_at, *, deg=-90.0, dur=4):
    """Пустышка fr поворачивается вокруг Y на deg за dur кадров с центром f_at."""
    for f, a in ((f_at - dur // 2, 0.0), (f_at + dur - dur // 2, math.radians(deg))):
        fr.rotation_euler = (0.0, a, 0.0)
        fr.keyframe_insert("rotation_euler", index=1, frame=f)


EGG_IN_CART = (-0.24, 0.3)        # яйцо на дне вагонетки (оси вагонетки x, y)
EGG_LOW = (0.30, -0.30, 0.30)     # у бедра низко (кладёт / берёт)


def egg_put_down(a, egg, light, cart, frame, *, where=EGG_IN_CART, dur=4):
    """Кладёт яйцо на дно вагонетки: в кадр frame яйцо из рук (кость) прячется,
    вместо него — яйцо в осях вагонетки, оно опускается на дно за dur кадров.
    → (egg2, light2)."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    w = egg.matrix_world.copy()
    egg2 = props3d.dragon_egg(f"{egg.name}_cart", (0, 0, 0), scale=S6.EGG_SCALE)
    egg2.parent = cart
    egg2.matrix_parent_inverse.identity()
    loc_c = cart.matrix_world.inverted() @ w.translation
    egg2.location = loc_c
    egg2.rotation_euler = (0.0, 0.0, 0.0)
    egg2.keyframe_insert("location", frame=frame)
    egg2.location = (where[0], where[1], minecart.FLOOR_Z)
    egg2.keyframe_insert("location", frame=frame + dur)
    S5.key_visible(egg, frame, False)
    S5.key_visible(egg2, frame, True)
    li2 = None
    if light is not None:
        S5.key_visible(light, frame, False)
        li2 = look.point(f"{light.name}_cart", (0, 0, 0), color=tuple(light.data.color),
                         power=light.data.energy, radius=0.15)
        li2.parent = egg2
        li2.matrix_parent_inverse.identity()
        li2.location = (0.0, 0.0, 1.5)
        S5.key_visible(li2, frame, True)
    sfx.at(frame + dur, "dig/stone1", obj=cart, vol=0.35, pitch=1.4)
    return egg2, li2


def egg_pick_up(a, egg_c, light_c, cart, frame, *, loc=EGG_LOW, dur=4, power=12.0):
    """Обратное egg_put_down: яйцо со дна вагонетки поднимается в руку за dur
    кадров, в кадр frame его сменяет яйцо у кости chest (как held_egg, loc).
    Вызывать после a.finish(). → (egg, light)."""
    from mathutils import Vector
    egg, li = held_egg(a, frame, loc=loc, light=light_c is not None, power=power)
    sc = bpy.context.scene
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    target = cart.matrix_world.inverted() @ egg.matrix_world.translation
    base = Vector(egg_c.location)
    egg_c.keyframe_insert("location", frame=frame - dur)
    egg_c.location = target
    egg_c.keyframe_insert("location", frame=frame)
    egg_c.location = base
    S5.key_visible(egg_c, frame, False)
    S5.key_visible(egg, frame, True)
    if light_c is not None:
        S5.key_visible(light_c, frame, False)
        S5.key_visible(li, frame, True)
    sfx.at(frame - dur, "dig/stone1", obj=cart, vol=0.3, pitch=1.5)
    return egg, li


def egg_in_cart(cart, frame=1, *, where=EGG_IN_CART, power=12.0):
    """Яйцо уже лежит в вагонетке (следующие шоты). → (egg, light)."""
    egg = props3d.dragon_egg(f"Egg_cart_{cart.name}", (0, 0, 0), scale=S6.EGG_SCALE)
    egg.parent = cart
    egg.matrix_parent_inverse.identity()
    egg.location = (where[0], where[1], minecart.FLOOR_Z)
    li = look.point(f"EggLight_{cart.name}", (0, 0, 0), color=(0.62, 0.22, 1.0), power=power,
                    radius=0.15)
    li.parent = egg
    li.matrix_parent_inverse.identity()
    li.location = (0.0, 0.0, 1.5)
    return egg, li


def gravel_collapse(info, f_start, *, y_from=CHOP_Y, speed=11.0, g=16.0, seed=0,
                    camera=None, frames=(1, 400), dust=True):
    """Гравий над тоннелем падает рядами (как падающие блоки в игре): от
    подрубленной балки y_from волна идёт в обе стороны со скоростью speed
    (м/с); каждый ряд — столб из трёх слоёв, слой z ложится на z − TOP (горка
    до z = 3). → {y: кадр, когда нижний слой ряда лёг на пол}."""
    rnd = random.Random(seed)
    rows = {}
    for x, y, z in info["gravel"]:
        rows.setdefault((y, z), []).append(x)
    landed = {}
    t_fall = math.sqrt(2 * TOP / g)                 # с высоты TOP до пола
    n_fall = max(4, round(t_fall * 24))
    for (y, z), xs in sorted(rows.items()):
        f0 = f_start + round(abs(y_from - y) / speed * 24) + rnd.choice((0, 0, 1))
        cells = [((x, 0, 0), "gravel", None) for x in sorted(xs)]
        ob = S5.prop_world(f"Gravel_{y}_{z}", cells, (0.0, float(y), float(z)), frames=frames)
        z_land = z - TOP
        ob.keyframe_insert("location", index=2, frame=f0)
        for k in range(1, n_fall + 1):
            t = k / 24.0
            ob.location.z = max(z_land, z - 0.5 * g * t * t)
            ob.keyframe_insert("location", index=2, frame=f0 + k)
        from mcfilm import tex
        for fc in tex._fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        if z == TOP:
            landed[y] = f0 + n_fall
    for y, f in sorted(landed.items()):
        if (y - y_from) % 2 == 0:
            sfx.at(f, f"step/gravel{1 + (y % 4)}", pos=(0.5, y + 0.5, 0.5), vol=0.9,
                   pitch=0.8 + 0.1 * (y % 3))
        if y % 3 == 0:
            sfx.at(f - 2, f"dig/gravel{1 + (y % 4)}", pos=(0.5, y + 0.5, 1.5), vol=0.7)
        if dust and camera is not None:
            particles.burst(f"GravelDust_{y}", (0.5, y + 0.5, 0.3), f, kind="smoke",
                            count=5, speed=(0.4, 1.4), life=(26, 48), size=(0.7, 1.3),
                            gravity=-0.25, camera=camera, seed=seed + y, radius=1.4)
    return landed


def beam_break(info, frame, *, seed=0, camera=None, push=(0.0, -2.0, -1.0)):
    """Подрубленная балка: доски (полублоки) падают с кувырком, щепки."""
    rnd = random.Random(seed)
    obs = []
    for i, (x, y, z) in enumerate(info.get("beam", [])):
        ob = S5.prop_world(f"BeamPiece_{i}", [((0, 0, 0), "oak_planks", None)],
                           (x + 0.5, y + 0.5, z + 0.5), frames=(frame - 400, frame + 400))
        # кубик с центром в своём начале координат
        for v in ob.data.vertices:
            v.co.x -= 0.5
            v.co.y -= 0.5
            v.co.z -= 0.5
        sc0 = 1.0
        ob.keyframe_insert("location", frame=frame)
        ob.keyframe_insert("rotation_euler", frame=frame)
        vx = push[0] + rnd.uniform(-1.0, 1.0)
        vy = push[1] + rnd.uniform(-0.8, 0.8)
        vz = push[2] + rnd.uniform(-0.5, 0.8)
        p0 = Vector((x + 0.5, y + 0.5, z + 0.5))
        spin = Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-4, 4)))
        n = 18
        for k in range(1, n + 1):
            t = k / 24.0
            zz = max(0.5 * sc0, p0.z + vz * t - 0.5 * 16.0 * t * t)
            ob.location = (p0.x + vx * t, p0.y + vy * t, zz)
            ob.rotation_euler = tuple(spin * t if zz > 0.5 * sc0 else spin * (k - 1) / 24.0)
            ob.keyframe_insert("location", frame=frame + k)
            ob.keyframe_insert("rotation_euler", frame=frame + k)
        obs.append(ob)
    if camera is not None and obs:
        y = info["beam"][0][1]
        particles.burst("BeamChips", (0.5, y + 0.5, 3.4), frame, kind="chip", count=22,
                        speed=(1.0, 3.5), life=(10, 22), size=(0.12, 0.06), gravity=-9.0,
                        camera=camera, seed=seed + 1, radius=0.6)
    sfx.at(frame, "dig/wood", pos=(0.5, CHOP_Y + 0.5, 3.4), vol=1.0, pitch=0.8)
    sfx.at(frame + 1, "random/break", pos=(0.5, CHOP_Y + 0.5, 3.4), vol=0.8, pitch=0.7)
    return obs


# ------------------------------------------------------------------ трещины
def _crack_material(strength=14.0, color=(0.85, 0.5, 1.0)):
    m = bpy.data.materials.get("EggCrackMat")
    if m is not None:
        return m
    m = bpy.data.materials.new("EggCrackMat")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def egg_cracks(egg, frames, *, name="EggCrack", seed=0, width_px=0.55):
    """Светящиеся трещины на яйце (дочерние к яйцу, в его осях). Каждая —
    зигзаг снизу вверх по боковой грани (две ступени яйца); frames — кадры
    появления трещин по очереди (их число = число трещин, до 4: грани +y, −x,
    −y, +x). Звук треска на каждой. → список объектов."""
    import random
    rnd = random.Random(seed)
    m = _crack_material()
    P = 1.0 / 16.0
    out = []
    faces = ["+y", "-x", "-y", "+x"]
    for i, f_on in enumerate(frames[:4]):
        face = faces[i]
        verts, polys = [], []
        u = rnd.uniform(6.0, 10.0)
        for (z0, z1, inset) in ((3.3, 8.0, 1.0), (8.0, 10.9, 2.0)):
            pts = [(u, z0)]
            n = 3 if inset == 1.0 else 2
            for j in range(1, n):
                pts.append((u + rnd.uniform(-1.6, 1.6), z0 + (z1 - z0) * j / n))
            u = pts[-1][0] + rnd.uniform(-0.8, 0.8)
            pts.append((u, z1))
            plane = 16.0 - inset + 0.12 if face[0] == "+" else inset - 0.12
            for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
                du, dv = u1 - u0, v1 - v0
                ln = math.hypot(du, dv) or 1.0
                nu, nv = -dv / ln * width_px / 2, du / ln * width_px / 2
                quad = [(u0 + nu, v0 + nv), (u1 + nu, v1 + nv), (u1 - nu, v1 - nv),
                        (u0 - nu, v0 - nv)]
                base = len(verts)
                for (qu, qv) in quad:
                    if face[1] == "x":
                        x, y = plane, qu
                    else:
                        x, y = qu, plane
                    verts.append(((x - 8.0) * P, (y - 8.0) * P, qv * P))
                polys.append((base, base + 1, base + 2, base + 3))
        me = bpy.data.meshes.new(f"{name}{i}")
        me.from_pydata(verts, [], polys)
        me.materials.append(m)
        ob = bpy.data.objects.new(f"{name}{i}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = egg
        ob.matrix_parent_inverse.identity()
        ob.visible_shadow = False
        S5.key_visible(ob, f_on, True)
        sfx.at(f_on, "random/glass1", obj=egg, vol=0.5, pitch=0.55 + 0.08 * i)
        sfx.at(f_on, "dig/stone1", obj=egg, vol=0.4, pitch=0.7)
        out.append(ob)
    return out


def egg_glow(egg, light, keys):
    """Свечение яйца по ключам [(кадр, сила крапинок, сила света)]."""
    mat = egg.active_material
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    sock = bsdf.inputs["Emission Strength"]
    for f, s, li in keys:
        sock.default_value = s
        sock.keyframe_insert("default_value", frame=f)
        if light is not None:
            light.data.energy = li
            light.data.keyframe_insert("energy", frame=f)
