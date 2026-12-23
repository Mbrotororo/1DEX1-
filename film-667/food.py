"""Объёмная еда из мелких кубиков: пицца четырьмя кусками, шары теста, помидоры, листья. Метры, верх — +z предмета."""
import numpy as np

PX = .0175                                                          # пиксель пиццы
R = 23.5                                                            # радиус в пикселях


def mesh(h, top, layers, px, base=None, piv=(0, 0)):
    """Поле высот h (м) → предмет. top — цвет верха, layers: [(доля высоты, цвет)] — слои на срезе снизу вверх.
    base — низ (м), piv — где начало координат в пикселях."""
    n, m = h.shape
    base = np.zeros_like(h) if base is None else base
    im = np.zeros((n + len(layers), max(m, 2), 4), np.uint8)
    im[..., 3] = 255
    im[:n, :m, :3] = np.clip(top, 0, 255)
    for i, (_, c) in enumerate(layers):
        im[n + i, :, :3] = np.clip(np.array(c) + np.random.default_rng(i).integers(-9, 10, (im.shape[1], 1)), 0, 255)
    H, W = im.shape[:2]
    out = []
    uv = lambda r, c: ((c + .5) / W, (r + .5) / H)                   # noqa: E731

    def quad(p, nr, t):
        for k in (0, 1, 2, 0, 2, 3):
            out.append((*p[k], *nr, *t))
    g = lambda a, b: h[a, b] if 0 <= a < n and 0 <= b < m else 0.     # noqa: E731
    lo = lambda a, b: base[a, b] if 0 <= a < n and 0 <= b < m and h[a, b] > 0 else None      # noqa: E731
    for i in range(n):
        for j in range(m):
            z = h[i, j]
            if z <= 0:
                continue
            x0, y1 = (j - piv[1]) * px, (piv[0] - i) * px
            x1, y0 = x0 + px, y1 - px
            z0 = base[i, j]
            quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), uv(i, j))
            if z0 > 0:
                quad([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], (0, 0, -1), uv(n, j))
            for di, dj, a, b, nr in ((0, 1, (x1, y0), (x1, y1), (1, 0, 0)), (0, -1, (x0, y1), (x0, y0), (-1, 0, 0)), (1, 0, (x0, y0), (x1, y0), (0, -1, 0)), (-1, 0, (x1, y1), (x0, y1), (0, 1, 0))):
                q, l = g(i + di, j + dj), lo(i + di, j + dj)
                for s0, s1 in (((z0, z),) if l is None else ((max(q, z0), z), (z0, min(l, z)))):
                    if s1 - s0 < 1e-5:
                        continue
                    if l is not None:                               # ступенька внутри — цвет верха
                        quad([(*a, s0), (*b, s0), (*b, s1), (*a, s1)], nr, uv(i, j))
                        continue
                    k0 = 0.
                    for t, (k1, _) in enumerate(layers):            # срез: слои
                        u0, u1 = s0 + (s1 - s0) * k0, s0 + (s1 - s0) * k1
                        quad([(*a, u0), (*b, u0), (*b, u1), (*a, u1)], nr, uv(n + t, (i + j) % W))
                        k0 = k1
    return np.array(out, np.float32), im


def pizza():
    """Вся пицца полем высот: бортик, соус, сыр, колбаса, грибы, маслины, базилик."""
    g = np.random.default_rng(8)
    n = 48
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    r, an = np.hypot(x, y), np.arctan2(y, x)
    edge = R + .5 * np.sin(an * 5 + 1) + .35 * np.sin(an * 11)
    on = r < edge
    soft = g.normal(0, 1, (n, n))
    soft = (soft + np.roll(soft, 1, 0) + np.roll(soft, 1, 1) + np.roll(soft, (1, 1), (0, 1))) / 2
    h = np.full((n, n), .026) + .0018 * soft                         # сыр
    c = np.zeros((n, n, 3)) + (246, 196, 84)
    c += (soft * 9)[..., None] * (1, .9, .6)
    m = soft > .85
    c[m] = (252, 226, 150)                                          # белые островки моцареллы
    h[m] += .003
    m = (soft < -1.0) & (r < 18)
    c[m] = (214, 96, 40)                                            # соус проступает
    h[m] -= .003
    m = (g.random((n, n)) < .07) & (r < 18)
    c[m] = (196, 122, 44)                                           # подпечённые точки
    m = (r > 18.2 + .8 * np.sin(an * 7)) & (r <= 19.6)
    c[m] = (190, 58, 30)                                            # полоска соуса у бортика
    h[m] = .023
    cr = r > 19.4
    t = np.clip((r - 19.4) / (edge - 19.4), 0, 1)
    h[cr] = (.024 + .036 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2 * .82, 0, 1)) + .0022 * soft)[cr]      # пышный бортик
    k = np.clip((h - .030) / .032, 0, 1)[..., None]
    c = np.where(cr[..., None], (178, 104, 42) + k * np.array((62, 66, 48)) + (soft * 8)[..., None], c)
    for a in (.4, 1.5, 2.3, 3.6, 4.4, 5.5):                         # подгоревшие пузыри
        m = (np.hypot(x - 21.6 * np.cos(a), y - 21.6 * np.sin(a)) < 1.9) & cr
        c[m], h[m] = c[m] * .58, h[m] + .007
    q = []
    for cx, cy in ((-7.5, -8.5), (5.5, -11), (12.5, -3.8), (-13.2, .5), (-7, 11.5), (4.5, 5.8), (13.2, 8.2), (-3.4, -1.6), (3.2, 15.2), (-14.2, -10.2)):      # колбаса чашечками
        d = np.hypot(x - cx, y - cy)
        m = d < 3.7
        h[m] = np.maximum(h[m], (.036 + .0055 * (d > 2.5))[m])
        c[m] = np.where((d > 2.7)[..., None], (142, 26, 22), (196, 48, 36))[m] + (soft * 7)[m][:, None]
        c[m & (soft > .7) & (d < 2.4)] = (232, 122, 92)              # жирок
        c[m & (np.abs(x - cx + 1.2) < .6) & (np.abs(y - cy + 1.2) < .6)] = (250, 176, 140)
        q.append((cx, cy))
    for cx, cy in ((.5, -6.2), (-9.5, 5.2), (9., 2.6), (8.4, 12.8), (-2.6, 8.4), (-6., -15.2), (10.6, -10.8)):      # маслины колечками
        d = np.hypot(x - cx, y - cy)
        m = (d < 1.9) & (d > .7)
        h[m], c[m] = np.maximum(h[m], .036), (44, 36, 46)
    for cx, cy, a in ((-1.6, -11.8, .5), (7.2, -4.4, 1.6), (-12.2, 7.2, 2.4), (.4, 2.4, 0.)):      # грибы ломтиками
        u, v = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), -(x - cx) * np.sin(a) + (y - cy) * np.cos(a)
        m = ((np.hypot(u, v * 1.5) < 2.5) & (v < .6)) | ((np.abs(u) < .8) & (v >= .6) & (v < 2.8))
        h[m], c[m] = np.maximum(h[m], .035), (226, 208, 180)
        c[m & (np.hypot(u, v * 1.5) > 1.7) & (v < 0)] = (164, 128, 96)
    for cx, cy, a in ((-4.4, -5.4, .7), (8.8, 8.2, 2.2), (-9.6, -3.0, -.6), (2.4, -8.8, 1.2), (-.8, 12.0, .1), (15.2, 1.6, 1.4)):      # базилик
        u, v = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), -(x - cx) * np.sin(a) + (y - cy) * np.cos(a)
        w = 1.75 * np.sqrt(np.clip(1 - (u / 3.4) ** 2, 0, 1))
        m = (np.abs(v) < w) & (np.abs(u) < 3.4)
        h[m] = np.maximum(h[m], .0) + (.006 + .002 * np.abs(v))[m]
        c[m] = np.where((np.abs(v) < .55)[..., None], (112, 176, 78), (48, 122, 44))[m] + (soft * 6)[m][:, None]
    h[~on] = 0
    return h, c


DOUGH = [(.42, (232, 200, 146)), (.62, (244, 220, 172)), (.76, (198, 62, 34)), (1., (246, 200, 96))]


def ball(d, col, px, flat=1., seed=1, j=8):
    """Шар из кубиков, лежит на столе: d — поперечник в пикселях."""
    g = np.random.default_rng(seed)
    y, x = np.mgrid[0:d, 0:d] - (d - 1) / 2
    k = np.sqrt(np.clip((d / 2) ** 2 - x ** 2 - y ** 2, 0, None))
    on = np.hypot(x, y) < d / 2
    h = np.where(on, np.round(d / 2 * .84 + k) * px * flat, 0)
    b = np.where(on, np.clip(np.round(d / 2 * .84 - k), 0, None) * px * flat, 0)
    c = np.zeros((d, d, 3)) + col + g.integers(-j, j + 1, (d, d, 1)) + (h / h.max() * 26 - 18)[..., None]
    return h, c, b


def items():
    """→ {имя: (вершины, картинка)}."""
    h, c = pizza()
    out = {}
    for i, (a, b) in enumerate(((0, 24), (0, 0), (24, 0), (24, 24))):      # четверти: правая верхняя, левая верхняя, левая нижняя, правая нижняя
        out[f"slice{i}"] = mesh(h[a:a + 24, b:b + 24], c[a:a + 24, b:b + 24], DOUGH, PX, piv=(24 - a, 24 - b))
    for i in range(3):
        H, C, B = ball(16 - i, (238, 222, 188), .019, .80, i)
        out[f"dough{i}"] = mesh(H, C, [(1., (214, 194, 156))], .019, B, (8 - i / 2,) * 2)
    H, C, B = ball(9, (206, 40, 30), .0135, .92, 5, 6)
    for y, x in ((4, 4), (3, 4), (5, 4), (4, 3), (4, 5), (2, 4), (4, 6)):      # хвостик
        C[y, x] = (52, 118, 44)
        H[y, x] += .006
    H[4, 4] += .012
    out["tomato"] = mesh(H, C, [(1., (170, 26, 22))], .0135, B, (4.5, 4.5))
    y, x = np.mgrid[0:7, 0:11] - np.array([3, 5]).reshape(2, 1, 1)
    w = 3.2 * np.sqrt(np.clip(1 - (x / 5.6) ** 2, 0, 1))
    on = np.abs(y) < w
    H = np.where(on, .004 + .0022 * np.abs(y) + .0010 * np.abs(x), 0)
    C = np.where((np.abs(y) < .5)[..., None], (122, 184, 84), (52, 128, 46)) + np.random.default_rng(3).integers(-8, 9, (7, 11, 1))
    out["basil"] = mesh(H, C, [(1., (40, 100, 36))], .011, None, (3.5, 5.5))
    return out
