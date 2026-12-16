"""Сцена 7, снаружи (s7_060–s7_100): скала-пик над долиной севернее замка.

Из горы выходит старый тоннель шахты; рельсы идут по площадке на вершине
скалы и обрываются над пропастью (мост давно рухнул). Через долину — замок,
над башней яйца — красная луна: с площадки луна стоит ровно за вершиной
башни (луна az 160°, высота 14°).

    O = s7_out.outside(F0, F1)           # мир замка + скала + свет
    c1, c2, s_of, leave = s7_out.carts(F0, F1, y0=157.0, speed=8.0)

Координаты: рельсы по x = 39.5 с севера (тоннель, y ≈ 158) на юг к обрыву
(y = 127.0), то есть вагонетки едут к замку, на −Y. Пол площадки — z 126.
"""

import math
import random

import numpy as np

from mcfilm import blocks, look, minecart, particles, sfx, terrain, world
from shots import s5_common as S5
from shots import s7_common as S7

TOP = 125                      # верхний блок площадки
FLOOR = TOP + 1                # пол (z)
RAIL_X = 39                    # клетка рельсов
AXIS_X = RAIL_X + 0.5
EDGE_Y = 127                   # последний блок рельсов: обрыв — грань y = 127.0
MOUTH_Y = 147                  # первый ряд тоннеля в скале (грань скалы y = 147.0)
TUN_X = (37, 42)               # воздух тоннеля по x (включительно)
TUN_TOP = 129                  # верхний ряд воздуха (потолок — блок 130)
TUN_END = 158                  # задняя стенка тоннеля
PLAT = (33, EDGE_Y, 47, MOUTH_Y - 1)   # площадка: x0, y0, x1, y1 (блоки)
MOON_EL, MOON_AZ = 14.0, 160.0
KEY_EL = 30.0          # высота лампы «луны» (выше диска, чтобы донжон не затенял уступ)
TOWER_TOP = (0.0, 22.0, 146.0)  # вершина башни яйца (за ней луна)
G = 16.0                       # тяготение вагонеток (как в игре), м/с²


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _mountain(X, Y):
    """Гора за площадкой (из неё выходит тоннель): отвесная грань у y = MOUTH_Y."""
    n = terrain.fbm(X, Y, 741, 9.0, 3)
    dy = Y - MOUTH_Y
    half = 8.0 + np.maximum(dy, 0) * 0.75
    dm = np.maximum(np.abs(X - 40.0) - half, 0)
    hm = np.minimum(TOP + 13 + np.maximum(dy, 0) * 1.35, 182) - 3.2 * dm ** 1.2 + 5 * (n - 0.5)
    return np.where(dy >= 0, hm, -1e9)


def _peak(X, Y):
    n = terrain.fbm(X, Y, 731, 5.0, 3)
    n2 = terrain.fbm(X, Y, 737, 13.0, 3)
    x0, y0, x1, y1 = PLAT
    near_rails = np.abs(X - AXIS_X) <= 4.5
    jag = np.where(near_rails, 0.0, 3.0 * (n2 - 0.5))
    dx = np.maximum(np.maximum(x0 - X, X - x1) + jag, 0)
    dy = np.maximum(y0 - Y + np.where(near_rails, 0.0, jag), 0)
    d = np.hypot(dx, dy)
    hp = TOP - 4.2 * d ** 1.25 - 9 * n * _smooth(1.0, 6.0, d)
    hp = np.where(d <= 0, TOP, hp)
    return np.maximum(hp, _mountain(X, Y))


# горная тропа (по ней рыцари Легенды несли яйцо): с восточного края площадки
# по узкому гребню вниз, на восток-северо-восток, в горы и туман
PATH_P0 = (47.0, 136.0)
PATH_DIR = (0.9218, 0.3872)          # нормированный (1, 0.42)
PATH_LEN = 110.0


def _path_frame(X, Y):
    rx, ry = X - PATH_P0[0], Y - PATH_P0[1]
    s = rx * PATH_DIR[0] + ry * PATH_DIR[1]
    q = -rx * PATH_DIR[1] + ry * PATH_DIR[0]
    sc = np.clip(s, 0.0, 400.0)
    wob = 3.0 * np.sin(sc / 14.0)
    return s, sc, np.abs(q - wob)


def _ridge(X, Y):
    s, sc, q2 = _path_frame(X, Y)
    crest = TOP - 1 - 0.2 * sc
    h = crest - 1.6 * np.maximum(q2 - 1.6, 0) ** 1.35
    return np.where(s >= -1.0, h, -1e9)


def on_path(x, y):
    s, _sc, q2 = _path_frame(np.array([float(x)]), np.array([float(y)]))
    return bool(s[0] >= -2 and q2[0] <= 3.5)


def hmod(X, Y, H):
    out = np.maximum(H, np.maximum(_peak(X, Y), _ridge(X, Y)))
    tun = (X >= TUN_X[0]) & (X <= TUN_X[1]) & (Y >= MOUTH_Y) & (Y <= TUN_END)
    return np.where(tun, TOP, out)


def _extra(w):
    """Свод тоннеля, крепь устья, рельсы, фонарь."""
    rng = random.Random(7066)
    xs = np.arange(TUN_X[0], TUN_X[1] + 1, dtype=float)
    for y in range(MOUTH_Y, TUN_END + 1):
        hm = _peak(xs, np.full_like(xs, float(y)))
        for x, h in zip(range(TUN_X[0], TUN_X[1] + 1), hm):
            z_top = int(math.floor(h))
            for z in range(TUN_TOP + 1, z_top + 1):
                r = rng.random()
                if z == z_top and z >= 132:
                    nm = "snow_block"
                elif z == z_top:
                    nm = "grass_block"
                else:
                    nm = "andesite" if r < 0.18 else ("cobblestone" if r < 0.26 else "stone")
                w.set((x, y, z), nm)
    for x in range(TUN_X[0], TUN_X[1] + 1):              # задняя стенка
        for z in range(FLOOR, TUN_TOP + 1):
            w.set((x, TUN_END, z), "stone")
    # крепь устья: два столба и балка (как в шахте), проём x 38..41, z 126..128
    for x in (TUN_X[0], TUN_X[1]):
        for z in range(FLOOR, TUN_TOP):
            w.set((x, MOUTH_Y, z), "oak_log")
        for y in (MOUTH_Y + 5, MOUTH_Y + 9):
            for z in range(FLOOR, TUN_TOP):
                w.set((x, y, z), "oak_fence")
    for x in range(TUN_X[0], TUN_X[1] + 1):
        w.set((x, MOUTH_Y, TUN_TOP), "oak_planks")
        for y in (MOUTH_Y + 5, MOUTH_Y + 9):
            w.set((x, y, TUN_TOP), "oak_planks")
    w.set((TUN_X[0] + 1, MOUTH_Y, TUN_TOP - 1), "lantern", "hang")
    for y in range(EDGE_Y, TUN_END):
        w.set((RAIL_X, y, FLOOR), "rail", "y")
    # трава и пара камней на площадке (в стороне от рельсов и героев)
    for x, y, nm in ((34, 131, "short_grass"), (35, 139, "fern"), (46, 136, "short_grass"),
                     (45, 142, "fern"), (34, 144, "short_grass"), (46, 129, "short_grass"),
                     (36, 128, "short_grass"), (44, 145, "dandelion")):
        w.set((x, y, FLOOR), nm)
    for (x, y) in ((33, 141), (47, 133), (46, 144)):
        w.set((x, y, FLOOR), "mossy_cobblestone")
    # тропа: утоптанная земля по гребню
    seen = set()
    k = 0.0
    while k < PATH_LEN:
        wob = 3.0 * math.sin(k / 14.0)
        cx = PATH_P0[0] + PATH_DIR[0] * k - PATH_DIR[1] * wob
        cy = PATH_P0[1] + PATH_DIR[1] * k + PATH_DIR[0] * wob
        for ox in (-0.6, 0.0, 0.6):
            for oy in (-0.6, 0.0, 0.6):
                c = (math.floor(cx + ox), math.floor(cy + oy))
                if c in seen:
                    continue
                seen.add(c)
                h = world.ground(c[0], c[1])
                w.set((c[0], c[1], h), "dirt_path" if rng.random() < 0.8 else "coarse_dirt")
        k += 0.5
    terrain.spruce(w, 34, 145, FLOOR, rng, height=9)
    terrain.spruce(w, 47, 140, FLOOR, rng, height=7)


def ground(x, y):
    """Пол под точкой (площадка — FLOOR)."""
    return float(world.ground(math.floor(x), math.floor(y)) + 1)


def _light_stage(F0, F1):
    """Быстрая проверка поз (MCF_LIGHT=1): без мира — плоский пол на уровне скалы."""
    import bpy
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    if sc.world is None:
        sc.world = bpy.data.worlds.new("LightWorld")
    bpy.ops.mesh.primitive_plane_add(size=80.0, location=(AXIS_X, 120.0, FLOOR))
    sun = look.sun("blood", elev=KEY_EL, azim=MOON_AZ, power=1.3)
    tr = minecart.Track([(AXIS_X, TUN_END - 0.5, FLOOR), (AXIS_X, float(EDGE_Y), FLOOR)])
    return dict(Z=92, world=None, moon=None, sun=sun, scene=sc, track=tr)


def outside(F0, F1, *, exposure=1.7, fog=0.001, moon_power=1.3):
    import os
    if os.environ.get("MCF_LIGHT"):
        return _light_stage(F0, F1)
    world.HMOD = hmod
    world.NO_TREES = [(28, 118, 54, 175), on_path]
    O = S5.siege(F0, F1, moon_el=MOON_EL, moon_az=MOON_AZ, extra=_extra, fog=fog,
                 exposure=exposure)
    # на скале своих огней нет: луна ярче (красный ключ) + холодный свет неба
    O["sun"].data.energy = moon_power
    # диск луны стоит за донжоном, и при её 14° донжон бросает тень на уступ —
    # лица в темноте. Лампу «луны» поднимаем выше диска: тени нет, свет тот же.
    d = look.sun_vector(KEY_EL, MOON_AZ + 8.0)
    O["sun"].rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    look.area("LedgeSky", (40.0, 150.0, FLOOR + 40.0), (40.0, 132.0, FLOOR), size=50.0,
              power=2600.0, color=(0.45, 0.52, 0.95), shadow=False)
    tr = minecart.Track([(AXIS_X, TUN_END - 0.5, FLOOR), (AXIS_X, float(EDGE_Y), FLOOR)])
    O["track"] = tr
    return O


def _s_at(s_of, s, f0, f1):
    """Дробный кадр, когда путь s_of достигает s (или None)."""
    prev = s_of(f0)
    for f in range(f0 + 1, f1 + 1):
        cur = s_of(f)
        if cur >= s > prev - 1e-9:
            return f - 1 + (s - prev) / max(cur - prev, 1e-9)
        prev = cur
    return None


def flight(cart, f_edge, f1, v, *, x=AXIS_X, seed=0, spin=1.0):
    """Вагонетка сорвалась с края (f_edge — дробный кадр) и падает в пропасть:
    летит вперёд на −Y со скоростью v, клюёт носом, кувыркается."""
    rng = random.Random(seed)
    rl = rng.uniform(-0.6, 0.6)
    f = int(math.floor(f_edge)) + 1
    while f <= f1:
        t = (f - f_edge) / 24.0
        y = EDGE_Y - v * t
        z = FLOOR - 0.5 * G * t * t
        pitch = -spin * (1.6 * t + 2.2 * t * t)        # нос вниз
        cart.location = (x + rl * 0.6 * t, y, z)
        cart.rotation_euler = (pitch, rl * t * 1.2, math.pi)
        cart.keyframe_insert("location", frame=f)
        cart.keyframe_insert("rotation_euler", frame=f)
        f += 1
    from mcfilm import tex
    for fc in tex.fcurves(cart):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def carts(F0, F1, track, *, y0, speeds, lantern=False, seed=7060):
    """Вагонетки снаружи: c1 впереди (ближе к обрыву). y0 — y Cart1 в F0.
    → (c1, c2, s_of, edges) — edges[cart] = дробный кадр срыва с края."""
    s0 = (TUN_END - 0.5) - y0
    s_of = minecart.integrate(speeds, F0, F1, s0)
    c1 = minecart.build("Cart1")
    c2 = minecart.build("Cart2")
    L = track.length
    edges = {}
    for cart, ds, sd in ((c1, 0.0, seed), (c2, -S7.CART_GAP, seed + 1)):
        sf = (lambda f, ds=ds: s_of(f) + ds)
        fe = _s_at(sf, L, F0, F1)
        f_end = F1 if fe is None else int(math.floor(fe))
        minecart.ride(cart, track, F0, f_end, s_of=sf, seed=sd)
        if fe is not None:
            v = s_of.v(fe)
            flight(cart, fe, F1, v, seed=sd)
        edges[cart.name] = fe
    if lantern:
        S7.cart_lantern(c1)
    return c1, c2, s_of, edges


def rider_pos(cart_s, track, local=(0.0, 0.0)):
    """Мировые координаты седока (оси вагонетки local) при пути cart_s.
    Трасса прямая на −Y: локальная +Y вагонетки — мировая −Y."""
    p = track.pos(cart_s)
    return (p.x - local[0], p.y - local[1], p.z + minecart.FLOOR_Z)


def ride_rider(a, track, sf, f0, f1, *, local=(0.0, 0.0), turn=0.0):
    """Седок едет в вагонетке (без родителя — чтобы мог выпрыгнуть): ключ
    каждый кадр, линейно. turn 0 — смотрит на −Y (вперёд по ходу)."""
    for f in range(f0, f1 + 1):
        a.place(f, rider_pos(sf(f), track, local), turn=turn, interp="LINEAR")


def edge_sparks(name, x, frame, *, camera=None, seed=0):
    """Искры и щепа, когда колёса срываются с края."""
    particles.burst(f"{name}_sparks", (x, EDGE_Y + 0.1, FLOOR + 0.1), frame, kind="spark",
                    count=14, speed=(1.5, 4.0), life=(6, 14), size=(0.06, 0.02), gravity=-8.0,
                    camera=camera, seed=seed, radius=0.25)
    particles.burst(f"{name}_chips", (x, EDGE_Y + 0.2, FLOOR + 0.05), frame, kind="chip",
                    count=8, speed=(1.0, 2.5), life=(10, 20), size=(0.08, 0.05), gravity=-12.0,
                    camera=camera, seed=seed + 1, radius=0.3)
    sfx.at(frame, "random/anvil_land", pos=(x, EDGE_Y, FLOOR), vol=0.35, pitch=1.6)


# пожары в замке (видны со скалы): крыши конюшни, сарая, кухни, зала, ворота
FIRES = [(31, -26), (-34, -25), (-24, 31), (31, 14), (16, -12), (40, -6)]


def castle_fires(O, F0, F1, *, view=None, seed=7070, big=True, columns=True):
    """Огонь на крышах (уже горит к F0) + тёплый свет + столбы дыма."""
    from mcfilm import arrows
    w, Z = O["world"], O["Z"]
    if w is None:                         # быстрая проверка без мира
        return []
    cells, tops = [], []
    for i, (cx, cy) in enumerate(FIRES):
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (dx + dy + i) % 2:
                    continue
                t = S5.top_at(w, cx + dx, cy + dy, Z, z_max=40)
                if t is not None:
                    cells.append((cx + dx, cy + dy, t))
                    best = max(best or t, t)
        tops.append((cx + 0.5, cy + 0.5, (best or Z) + 1.0))
    arrows.fire_patch("CastleFire", cells, F0 - 60, spread=1, seed=seed)
    if big:
        for i, p in enumerate(tops):
            look.point(f"CastleFireGlow{i}", (p[0], p[1], p[2] + 1.5), color=(1.0, 0.42, 0.12),
                       power=9000.0, radius=2.5)
    out = []
    if columns:
        for i, (x, y, z) in enumerate(tops):
            out += particles.smoke(f"CastleSmoke{i}", (x, y, z), (F0, F1), kind="dark_smoke",
                                   rate=2.5, life=(110, 160), rise=3.0, drift=(1.4, 0.6),
                                   size=(2.5, 9.0), spread=1.2, camera=view, seed=seed + 11 * i)
    return out


def far_clip(dist=1300.0):
    """Луна стоит ~750 м от скалы: дальняя плоскость камер дальше (точность
    глубины задаёт ближняя плоскость 0,05 м, поэтому ничего не мерцает)."""
    import bpy
    for cd in bpy.data.cameras:
        cd.clip_end = dist


def moon_cam_target(cam_loc, *, k=1.0):
    """Точка на линии камера → вершина башни (луна за ней)."""
    c = cam_loc
    return tuple(c[i] + (TOWER_TOP[i] - c[i]) * k for i in range(3))


_ = look, blocks
