"""Остальные места фильма: комната Магистра, пиццерия, спортзал, вход в ФБР, кабинет Директора, кладбище. Метры, пол z = 0."""
import os
import numpy as np
from PIL import Image
import city as C
import skyline
from sets import Set, panel, rot, SETS

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ рисунки
def board(s, a, p, right, up=(0, 0, 1), px=1 / 16, ex=(0., 0.), key=None):
    """Рисунок любого размера на плоскости: p — левый нижний угол, px — метров в пикселе."""
    a = np.asarray(a)
    H, L = a.shape[:2]
    r, u, p = np.array(right, float), np.array(up, float), np.array(p, float)
    n = np.cross(r, u)
    key = key or f"{abs(hash(a.tobytes()))}"
    for i in range(0, H, 16):
        for j in range(0, L, 16):
            t = a[i:i + 16, j:j + 16]
            h, w = t.shape[:2]
            t = np.pad(t, ((0, 16 - h), (0, 16 - w), (0, 0)), "edge")
            k = C.put(s.B, f"pic:{key}:{i}:{j}", t)
            q = p + r * j * px + u * (H - i - h) * px
            s.quad([q, q + r * w * px, q + r * w * px + u * h * px, q + u * h * px], n, [(0, h / 16), (w / 16, h / 16), (w / 16, 0), (0, 0)], k, ex)
    return L * px, H * px


def words(t, col, bg, scale=1, pad=4):
    m = C.text(t, scale, pad)
    return np.where(m[..., None], np.array(col), np.array(bg)).astype(np.uint8)


def paint(a, m, c, g=None, j=4):
    a[m] = np.clip(np.array(c) + (0 if g is None else g.integers(-j, j + 1, (int(m.sum()), 1))), 0, 255)


def tv_picture():
    """Новости: студия погасла, ведущая ещё говорит, за спиной четыре пары белых глаз."""
    g = np.random.default_rng(6)
    a = np.zeros((54, 96, 3), int)
    a[:] = (10, 14, 30)
    a[:, ::12] = (16, 24, 48)
    a += g.integers(-2, 3, (54, 96, 1))
    for x, y, d in ((7, 9, 5), (24, 17, 4), (68, 8, 5), (84, 15, 4)):      # глаза в темноте
        a[y - 5:y + 14, x - 4:x + d + 7] = a[y - 5:y + 14, x - 4:x + d + 7] * .35
        a[y:y + 2, x:x + 3] = a[y:y + 2, x + d:x + d + 3] = 255
    w = np.array(Image.open(os.path.join(HERE, "skins", "web", "anchor.png")).convert("RGBA"))

    def over(y, x, yo, xo, h, c):
        f = w[y:y + h, x:x + c, :3].copy()
        o = w[yo:yo + h, xo:xo + c]
        f[o[..., 3] > 127] = o[..., :3][o[..., 3] > 127]
        return f.repeat(3, 0).repeat(3, 1)
    b = over(20, 20, 36, 20, 4, 8)
    a[33:43, 36:60] = b[:10]
    a[34:43, 27:36], a[34:43, 60:69] = b[4, 1], b[4, -2]
    a[9:33, 36:60] = over(8, 8, 8, 40, 8, 8)
    a[41:43] = (120, 130, 150)
    a[43:54] = (168, 20, 26)
    a[43] = (230, 70, 70)
    m = C.text("СРОЧНО", 1, 0)[4:13, :]
    a[44:53, 4:4 + m.shape[1]][m] = (255, 244, 230)
    a[45:53, 73:93] = (220, 220, 226)
    m = C.text("667", 1, 0)[4:12]
    m = m[:, np.nonzero(m.any(0))[0].min():np.nonzero(m.any(0))[0].max() + 1]
    a[45:53, 74:74 + m.shape[1]][m] = (120, 10, 16)
    return a.astype(np.uint8)


def photo_five():
    """Старое фото: пятеро крестоносцев, лицо пятого зачёркнуто."""
    g = np.random.default_rng(2)
    a = np.zeros((26, 48, 3), int)
    a[:] = (150, 128, 96)
    a[17:] = (112, 92, 66)
    a += g.integers(-6, 7, (26, 48, 1))
    for i, (st, cp) in enumerate((((92, 84, 72), 1), ((84, 76, 64), 0), ((128, 118, 100), 1), ((76, 66, 54), 1), ((96, 88, 74), 1))):
        x = 4 + i * 9 - (i == 4)
        if cp:
            a[11:22, x - 1:x + 7] = (70, 44, 32)
        a[5:11, x:x + 6] = st                                       # шлем
        a[7, x + 1:x + 5], a[5:11, x + 2:x + 4] = (38, 30, 22), (166, 132, 66)
        a[11:18, x:x + 6] = (196, 182, 150)                         # накидка с крестом
        a[12:18, x + 2:x + 4], a[13:15, x:x + 6] = (108, 42, 32), (108, 42, 32)
        a[18:23, x:x + 2], a[18:23, x + 4:x + 6] = st, st
    for k in range(-4, 5):                                          # зачёркнуто
        for d in (0, 1):
            a[8 + k, 42 + k + d - 1] = a[8 + k, 42 - k + d] = (150, 16, 18)
    a[:1] = a[-1:] = a[:, :1] = a[:, -1:] = (226, 216, 192)
    return a.astype(np.uint8)


def seal(n=48):
    """Печать ФБР: синий круг, золотой обод, щит, звёзды, буквы."""
    g = np.random.default_rng(3)
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    r = np.hypot(x, y) / (n / 2)
    a = np.zeros((n, n, 4), int)
    a[r < 1] = (*(20, 34, 84), 255)
    q = lambda m, c: a.__setitem__(m, (*c, 255))                     # noqa: E731
    q((r > .90) & (r < 1), (206, 158, 52)), q((r > .62) & (r < .68), (206, 158, 52))
    an = np.degrees(np.arctan2(y, x)) % 24
    q((r > .75) & (r < .84) & (an < 8), (236, 206, 110))
    k = n / 48
    sh = (np.abs(x) < 9 * k) & (y > -10 * k) & (y < 11 * k) & (np.abs(x) < 9 * k - np.clip(y - 3 * k, 0, 99) * .85)
    q(sh, (222, 220, 214))
    q(sh & (np.floor((x + 9 * k) / (2 * k)) % 2 == 0) & (y > -4 * k), (168, 28, 34))
    q(sh & (y < -4 * k), (30, 52, 120))
    a[..., :3] = np.clip(a[..., :3] + g.integers(-5, 6, (n, n, 1)), 0, 255)
    return a.astype(np.uint8)


def flag(k=8):
    """Флаг США: 13 полос по k пикселей, 50 пятиконечных звёзд в шахматном порядке, золотая бахрома по краю."""
    h, w = 13 * k, 13 * k * 19 // 10
    g = np.random.default_rng(1776)
    a = np.zeros((h + 5, w + 5, 4), int)
    b = a[:h, :w]
    b[..., 3] = 255
    b[..., :3] = np.where((np.arange(h) // k % 2 == 0)[:, None, None], (178, 24, 40), (238, 236, 230))
    H, W = 7 * k, w * 2 // 5
    b[:H, :W, :3] = (28, 40, 98)
    star = np.array([[0, 0, 1, 0, 0], [1, 1, 1, 1, 1], [0, 1, 1, 1, 0], [0, 1, 0, 1, 0]], bool)
    for r in range(9):
        for c in range(6 - r % 2):
            y, x = round((r + 1) * H / 10) - 2, round((2 * c + 1 + r % 2) * W / 12) - 2
            b[y:y + 4, x:x + 5, :3][star] = (246, 246, 248)
    b[..., :3] += g.integers(-4, 5, (h, w, 1))
    return fringe(a, h, w)


def fbi_flag(k=8):
    """Синее знамя ФБР с печатью."""
    h, w = 13 * k, 13 * k * 19 // 10
    a = np.zeros((h + 5, w + 5, 4), int)
    a[:h, :w] = (22, 34, 88, 255)
    a[:h, :w, :3] += np.random.default_rng(5).integers(-4, 5, (h, w, 1))
    q = seal(72)
    y, x = (h - 72) // 2, (w - 72) // 2
    a[y:y + 72, x:x + 72][q[..., 3] > 0] = q[q[..., 3] > 0]
    return fringe(a, h, w)


def fringe(a, h, w):
    """Золотая кайма и нитки бахромы снизу и по вольному краю."""
    gold = np.array((214, 164, 58, 255))
    a[h - 2:h, :w], a[:h, w - 2:w] = gold, gold
    i = np.arange(w + 3)
    a[h:h + 5, :w + 3][:, i % 2 == 0] = gold * (.92, .92, .92, 1)
    a[h:h + 5, :w + 3][:, i % 2 == 1] = gold * (.62, .62, .62, 1)
    a[h + 4, :w + 3][i % 3 == 0] = 0
    a[:h, w:w + 5][::2], a[:h, w:w + 5][1::2] = gold * (.92, .92, .92, 1), gold * (.62, .62, .62, 1)
    return np.clip(a, 0, 255).astype(np.uint8)


def cloth(s, a, p, d, n, px, key, seed=0, cell=4):
    """Полотно на древке: верхний угол у древка p, ткань уходит по d, лицо к n. Тяжёлый край провисает, складки идут вдоль провисания."""
    d, n = np.array(d, float), np.array(n, float)
    H, W = a.shape[:2]
    H, W = -(-H // 16) * 16, -(-W // 16) * 16
    q = np.zeros((H, W, 4), np.uint8)
    q[:a.shape[0], :a.shape[1]] = a
    lay = np.array([[C.put(s.B, f"cloth:{key}:{i}:{j}", q[i:i + 16, j:j + 16]) for j in range(0, W, 16)] for i in range(0, H, 16)])
    u, v = np.arange(0, W + 1, cell), np.arange(0, H + 1, cell)
    U = np.linspace(0, 1, 40 * len(u))
    sag = np.radians(27 + 38 * np.clip(U * 1.5, 0, 1) ** .7)         # угол провисания: у древка меньше, к краю больше
    om = 2 * np.pi * (3.1 * U ** .85) + seed
    th = np.radians(62) * np.clip(U * 5, .12, 1) * np.sin(om)        # поворот ткани в складке
    du = W * px / len(U)
    X, N, Z = np.cumsum(np.cos(sag) * np.cos(th)) * du, np.cumsum(np.cos(sag) * np.sin(th)) * du * 1.5, -np.cumsum(np.sin(sag)) * du
    k = np.minimum((np.arange(len(u)) * 40), len(U) - 1)
    X, N, Z = X[k] - X[0], N[k] - N[0], Z[k] - Z[0]
    vv = v * px
    G = np.zeros((len(v), len(u), 3))
    G += np.array(p, float)
    f = (vv / vv[-1])[:, None]                                      # книзу складки расходятся
    G += (X[None] * (1 + .10 * f))[..., None] * d + (N[None] * (.75 + .5 * f) + .010 * np.sin(f * 5 + seed + u[None] * .12))[..., None] * n
    G[..., 2] += Z[None] - vv[:, None]
    P = np.stack([G[1:, :-1], G[1:, 1:], G[:-1, 1:], G[:-1, :-1]], 2)
    nr = np.cross(P[:, :, 1] - P[:, :, 0], P[:, :, 3] - P[:, :, 0])
    nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-9
    nr *= np.sign(nr @ n)[..., None] + (nr @ n == 0)[..., None]
    i, j = np.meshgrid(np.arange(len(v) - 1), np.arange(len(u) - 1), indexing="ij")
    c, t = cell / 16, 16 // cell
    y, x = (i % t) * c, (j % t) * c
    T = np.stack([np.stack([x, y + c], -1), np.stack([x + c, y + c], -1), np.stack([x + c, y], -1), np.stack([x, y], -1)], 2)
    dp = (N - N.min()) / max(np.ptp(N), 1e-6)
    ao = (.50 + .50 * dp)[None, :-1] * np.ones((len(v) - 1, 1))      # в глубине складок темнее
    s.faces(P.reshape(-1, 4, 3), nr.reshape(-1, 3), T.reshape(-1, 4, 2), lay[i // t, j // t].ravel(), ao=ao.ravel())


def disk(s, c, r, h, top, ex=(0., 0.), R=np.eye(3)):
    """Круглая (восьмигранная) шайба: радиус r, полвысоты h."""
    for a in (0, 45, 90, 135):
        s.solid_off(c, (r, r * .4142, h), R @ rot("z", a), top=top, ex=ex)


def standard(s, a, x, y, d, key, seed=0, h=3.12):
    """Флаг на стойке: дубовое древко, золотой наконечник, шнур с кистями, круглая подставка."""
    g, wd = "gold_block", "dark_oak_planks#d0a888"
    for r, z0, z1, m in ((.23, 0, .05, wd), (.19, .05, .08, g), (.10, .08, .16, wd), (.05, .16, .24, g)):
        disk(s, (x, y, (z0 + z1) / 2), r, (z1 - z0) / 2, m)
    s.box((x, y, h / 2 + .1), (.019, .019, h / 2 - .1), top=wd), s.solid_off((x, y, h / 2 + .1), (.018, .018, h / 2 - .1), rot("z", 45), top=wd)
    for z, r in ((h, .042), (h + .05, .028), (h - 1.0, .024)):
        s.solid_off((x, y, z), (r, r, .022), top=g), s.solid_off((x, y, z), (r, r, .022), rot("z", 45), top=g)
    for i, w in enumerate((.012, .020, .034, .046, .052, .046, .036, .026, .017, .009)):      # золотое копьё
        s.solid_off((x, y, h + .075 + i * .022), (.010, w, .0112), top=g), s.solid_off((x, y, h + .075 + i * .022), (w * .45, .012, .0112), top=g)
    cloth(s, a, (x + .022, y + .012 * d, h - .06), (0, d, 0), (1, 0, 0), .0104, key, seed)
    for k, (w, l) in enumerate(((.09, .62), (.05, .78))):           # шнур с кистями
        t = np.linspace(0, 1, 15)
        c = np.stack([x + .045 + .03 * np.sin(np.pi * t), y - d * (.02 + w * np.sin(np.pi * t * .62)), h - .05 - l * t], 1)
        for p, q in zip(c[:-1], c[1:]):
            m = q - p
            s.solid_off((p + q) / 2, (.0065, .0065, np.linalg.norm(m) / 2 + .003), rot("x", np.degrees(np.arctan2(-m[1], m[2])) + 180), top=g)
        s.solid_off(c[-1] - (0, 0, .015), (.017, .017, .017), top=g), s.solid_off(c[-1] - (0, 0, .075), (.022, .022, .045), top="yellow_wool#d8b060")


def _off(self, c, half, R=None, **k):
    """Мелочь, которая не мешает персонажам."""
    n = len(self.solid)
    self.box(c, half, R, **k)
    del self.solid[n:]


Set.solid_off = _off


# ------------------------------------------------------------------ комната Магистра
DOOR = (2.15, 3.0)                                                  # входная дверь: середина проёма, стена y = 3
VIEW = (18, 24, -17)                                                # где начало города: из окна видно проспект
CASE = (-4.55, .15)                                                 # витрина с доспехом у стены x = −5


def armchair(s, x, y, a, c):
    """Современное кресло на тонких ножках: сиденье 0,24 м — по ногам персонажа."""
    R = rot("z", a)
    q = lambda v: np.array([x, y, 0]) + R @ np.array(v, float)       # noqa: E731
    s.box(q((0, .06, .175)), (.40, .44, .068), R, top=c)
    T = R @ rot("x", -8)
    s.box(q((0, .50, .60)), (.40, .075, .46), T, top=c)
    s.box(q((0, .44, 1.02)), (.27, .05, .10), T, top="white_wool#d8d8d4")
    for k in (-.47, .47):
        s.box(q((k, .06, .33)), (.05, .44, .21), R, top=c)
        s.box(q((k, .02, .55)), (.055, .40, .014), R, top="oak_planks#c8a878")
        for b in (-.30, .42):
            s.box(q((k, b, .06)), (.018, .018, .06), R, top="black_concrete")


def bush(s, x, y, h=.9, r=.32, seed=1, pot="white_concrete#d8d8d6"):
    """Домашнее дерево в белом кашпо."""
    g = np.random.default_rng(seed)
    s.box((x, y, .21), (.19, .19, .21), top="podzol_top", side=pot)
    s.box((x, y, .42 + h / 2), (.025, .025, h / 2), top="oak_log#908070")
    for i in range(9):
        c = np.array([x, y, .42 + h]) + g.normal(0, 1, 3) * (r * .5, r * .5, r * .55)
        w = g.uniform(.10, .19)
        s.solid_off(c, (w, w, w), rot("z", g.uniform(0, 90)) @ rot("x", g.uniform(-20, 20)), top="moss_block#8a9a70")


def led(s, c, h, e=5., col="white_concrete#fff0dc"):
    """Светодиодная линия."""
    s.solid_off(c, h, top=col, ex=(e, 1.))


def room(B):
    """Квартира Магистра: белые стены, окно от пола до потолка на ночной город, плоский экран, витрина с доспехом."""
    s = C.City((-56, -94, VIEW[2] - 1), (56, 15, VIEW[2] + 46), B, 3)
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    C.around(s, VIEW, lambda x, y: y + VIEW[1] < -13)
    box = (X > -7) & (X < 7) & (Y > -6) & (Y < 9) & (Z > -1) & (Z < 5)
    live = (X > -5) & (X < 4) & (Y > -5) & (Y < 3) & (Z > 0) & (Z < 3)
    hall = (X > -3) & (X < 6) & (Y > 4) & (Y < 7) & (Z > 0) & (Z < 3)
    s.g[box & (Z < 0)] = s.block("birch_planks#989494", refl=.10)
    s.g[box & (Z < 0) & (Y > 3)] = s.block("polished_andesite#9aa0a6", refl=1.0)
    s.g[box & (Z > 0)] = s.block("white_concrete#c4c4c0")
    s.g[box & (Z > 0) & (X < -5)] = s.block("gray_concrete#a8aeb8")      # тёмная стена за витриной
    s.g[box & (Z > 0) & (X > 4) & (Y < 3)] = s.block("smooth_stone#a4a6a8")      # бетон за телевизором
    s.g[box & (Z > 3)] = s.block("white_concrete#d0d0cc")
    s.g[live | hall] = 0
    s.g[(X > -5) & (X < 3) & (Y > -6) & (Y < -5) & (Z > 0) & (Z < 3)] = 0      # окно во всю стену
    for x in (-4.97, -3., -1., 1., 2.97):
        s.box((x, -5.12, 1.5), (.035, .06, 1.5), top="black_concrete#b0b0b8")
    for z in (.03, 2.97):
        s.box((-1, -5.12, z), (4., .07, .035), top="black_concrete#b0b0b8")
    for i in range(7):                                              # светлая штора собрана к углу
        s.solid_off((3.05 + .13 * i, -4.88 + .05 * (i % 2), 1.5), (.075, .05, 1.47), top="light_gray_wool#b8bcc4")
    # дверь: проём 1,1×2,25 м, полотно открыто внутрь, за ним холл с лифтом
    x, y = DOOR
    s.g[(X > 1) & (X < 4) & (Y > 3) & (Y < 4) & (Z > 0) & (Z < 3)] = 0
    for x0, x1 in ((1, x - .55), (x + .55, 4)):
        s.box(((x0 + x1) / 2, 3.5, 1.5), ((x1 - x0) / 2, .5, 1.5), top="white_concrete#c4c4c0")
    s.box((x, 3.5, 2.625), (.55, .5, .375), top="white_concrete#c4c4c0")
    for k in (-1, 1):
        s.box((x + k * .585, 2.98, 1.14), (.035, .03, 1.14), top="black_concrete#c0c0c8")
    s.box((x, 2.98, 2.285), (.62, .03, .035), top="black_concrete#c0c0c8")
    R = rot("z", -80)
    h = np.array([x + .53, 2.93, 1.12])
    s.box(h + R @ np.array([.52, 0, 0]), (.52, .028, 1.11), R, top="gray_concrete#a0a4ac")
    s.solid_off(h + R @ np.array([.94, -.05, -.05]), (.02, .02, .16), R, top="iron_block")
    s.box((1.2, 6.97, 1.15), (.72, .03, 1.15), top="iron_block#a8acb2")      # лифт
    s.solid_off((1.2, 6.93, 1.15), (.008, .01, 1.13), top="black_concrete")
    s.solid_off((2.12, 6.96, 1.15), (.05, .02, .09), top="black_concrete"), led(s, (2.12, 6.935, 1.18), (.018, .006, .018), 6., "orange_concrete")
    led(s, (1.5, 5.5, 2.985), (3.4, .05, .012), 4.5)
    s.lamps.append(((1.6, 5.4, 2.7), (.92, .96, 1.0), 1.0))
    # витрина: чёрный короб, свет по краям, створки раздвинуты
    cx, cy = CASE
    W, H, D = 1.02, 2.62, .45
    k_ = "black_concrete#b8b8c0"
    s.box((cx - D + .02, cy, H / 2), (.02, W, H / 2), top="gray_concrete#787c86")
    for k in (-1, 1):
        s.box((cx, cy + k * W, H / 2), (D, .03, H / 2), top=k_)
        led(s, (cx - D + .06, cy + k * (W - .07), H / 2 + .05), (.012, .012, H / 2 - .16), 6.)
        s.box((cx + D + .03, cy + k * (W + .50), H / 2), (.018, .52, H / 2), top="gray_concrete#8a90a0")      # створки
        s.solid_off((cx + D + .06, cy + k * (W + .08), H / 2), (.012, .012, .30), top="iron_block")
    s.box((cx, cy, .07), (D, W, .07), top=k_), s.box((cx, cy, H), (D, W + .03, .04), top=k_)
    led(s, (cx + .1, cy, H - .05), (.02, W - .1, .010), 6.)
    s.box((cx, cy + .52, .62), (D - .03, .012, .48), top=k_), s.box((cx, cy + .76, .66), (D - .04, .23, .015), top="gray_concrete#a0a4ac")
    s.lamps.append(((cx + .25, cy, 2.3), (1., .95, .86), .6))
    # фото пятерых в тонкой раме с подсветкой, крест
    P = photo_five()
    s.solid_off((-4.985, -2.98, 1.62), (.018, .62, .37), top="black_concrete")
    board(s, P, (-4.962, -2.98 - 24 * .0235, 1.62 - 13 * .0235), (0, 1, 0), px=.0235, key="five")
    led(s, (-4.93, -2.98, 2.05), (.03, .40, .012), 5.)
    s.lamps.append(((-4.6, -2.98, 1.95), (1., .86, .66), .12))
    # экран на бетонной стене: подсветка сзади, под ним подвесная тумба
    px = 2.16 / 96
    zc = 1.55
    s.box((3.94, -.9, zc), (.022, 1.10, .625), top="black_concrete#a0a0a8")
    led(s, (3.975, -.9, zc), (.008, 1.13, .655), 2.6, "light_blue_concrete#c0d8ff")
    board(s, tv_picture(), (3.915, -.9 + 48 * px, zc - 27 * px), (0, -1, 0), px=px, ex=(1.7, 1.), key="tv")
    s.box((3.76, -.9, .40), (.24, 1.45, .14), top="white_concrete#d0d0ce"), s.solid_off((3.51, -.9, .40), (.004, 1.45, .006), top="gray_concrete")
    s.solid_off((3.72, .1, .60), (.12, .05, .06), top="black_concrete"), s.solid_off((3.72, -1.9, .63), (.07, .16, .09), top="gray_concrete")
    # ковёр, кресло, столик с чашкой, дерево, торшер-линия
    s.solid_off((.2, -.9, .010), (1.75, 1.45, .010), top="light_gray_wool#c8c8c8"), s.solid_off((.2, -.9, .014), (1.68, 1.38, .010), top="light_gray_wool#a09c98")
    armchair(s, -.60, -.90, 90, "light_gray_wool#8c94a4")
    s.box((-.35, .02, .30), (.24, .24, .018), top="white_concrete#dcdcd8"), s.box((-.35, .02, .15), (.03, .03, .15), top="black_concrete"), s.box((-.35, .02, .020), (.17, .17, .020), top="black_concrete")
    s.solid_off((-.30, .06, .36), (.045, .045, .05), top="brown_concrete", side="white_concrete"), s.solid_off((-.42, -.08, .324), (.05, .10, .008), rot("z", 20), top="black_concrete")
    bush(s, -4.35, -4.3, .95, .36, 2), bush(s, 2.6, -4.45, .55, .28, 5)
    s.box((-2.2, 1.9, .02), (.16, .16, .02), top="black_concrete"), s.box((-2.2, 1.9, .95), (.02, .02, .95), top="black_concrete")
    led(s, (-2.175, 1.9, 1.12), (.012, .024, .74), 7., "white_concrete#ffe0b4")
    s.lamps.append(((-2.0, 1.9, 1.3), (1., .78, .5), .9))
    for a in ((-.5, 2.93, 2.985, 4.4, .02), (-.5, -4.7, 2.985, 4.4, .02)):      # линии по потолку
        led(s, a[:3], (a[3], a[4], .010), 3.6)
    s.lamps.append(((-.8, 2.2, 2.6), (1., .84, .62), .7))
    # полка с книгами
    s.box((-.4, 2.80, 1.55), (1.1, .14, .025), top="oak_planks#c8a878")
    for i in range(9):
        w = (.035, .05, .04)[i % 3]
        s.solid_off((-1.3 + i * .115, 2.82, 1.575 + (.15, .12, .17)[i % 3]), (w, .10, (.15, .12, .17)[i % 3]), top=("gray_concrete", "white_concrete", "cyan_terracotta", "light_gray_concrete")[i % 4])
    s.solid_off((.35, 2.82, 1.68), (.07, .07, .10), top="black_concrete"), s.solid_off((.35, 2.82, 1.84), (.10, .10, .07), rot("z", 30), top="moss_block#7a8a60")
    return s


# ------------------------------------------------------------------ пиццерия
PIE = np.array([-.62, .24, .974])                                   # середина пиццы на доске
BOX = np.array([.62, .22, .94])                                     # открытая коробка на столе: середина дна


def pizzabox(s, c, w=.46, h=.045, open_=None, R=None):
    """Коробка для пиццы; open_ — угол крышки (градусы) или None."""
    R = np.eye(3) if R is None else R
    c = np.array(c, float)
    card, inn = "white_concrete#e6dcc8", "white_terracotta#b89468"
    if open_ is None:
        s.solid_off(c + (0, 0, h), (w, w, h), R, top=card, side=card)
        s.solid_off(c + R @ np.array([0, -w - .002, h]), (w * .6, .003, h * .5), R, top="red_concrete")
        return
    s.solid_off(c + (0, 0, .008), (w, w, .008), R, top=inn, side=card)
    for a, b in (((w, 0), (.008, w)), ((-w, 0), (.008, w)), ((0, w), (w, .008)), ((0, -w), (w, .008))):
        s.solid_off(c + R @ np.array([a[0], a[1], h]), (b[0], b[1], h), R, top=inn, side=card)
    T = R @ rot("x", open_)
    hinge = c + R @ np.array([0, w, 2 * h])
    s.solid_off(hinge + T @ np.array([0, -w, 0.]), (w, w, .008), T, top=inn, side=card)
    m = C.text("ПИЦЦА", 1, 0)
    a = np.zeros((48, 48, 3), np.uint8) + np.array([230, 220, 200], np.uint8)
    a[6:42, 6:42][np.abs(np.hypot(*np.mgrid[-18:18, -18:18]) - 16) < 1.6] = (176, 30, 30)
    t = m[4:13, :]
    x0 = (48 - t.shape[1]) // 2
    a[20:29, x0:x0 + t.shape[1]][t] = (176, 30, 30)
    board(s, a, hinge + T @ np.array([-w, -2 * w, .0095]), T @ np.array([1., 0, 0]), T @ np.array([0, 1., 0]), px=2 * w / 48, key="lid")


def kitchen(B):
    """Кухня пиццерии 11×7 м: дровяная печь, стальной стол, коробки, кастрюли."""
    B("yellow_concrete#ffe8a0")                                     # сырные нити
    s = Set((-8, -6, -2), (8, 7, 6), B, 14)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    chk = (s.X + s.Y) % 2 == 0
    s.g[(Z < 0) & chk], s.g[(Z < 0) & ~chk] = s.block("polished_diorite#c8c0b4", refl=.9), s.block("red_terracotta#a07868", refl=.8)
    inn = (np.abs(X) < 5.5) & (Y > -4) & (Y < 4) & (Z > 0) & (Z < 4)
    s.g[(Z > 0) & ~inn] = s.block("white_concrete#c8c4b8")
    s.g[(Z > 0) & (Z < 2) & ~inn] = s.block("quartz_bricks#d8d8d0")
    s.g[(Z > 4)] = s.block("white_concrete#908c84")
    # печь: кирпичный куб со сводом, внутри огонь
    s.g[(X > -4) & (X < 0) & (Y > 4) & (Y < 6) & (Z > 0) & (Z < 4)] = 0
    br, dk = "bricks", "bricks#a09080"
    x0, x1, yf = -3.7, -.3, 3.25
    s.box(((x0 + x1) / 2, 4.6, .52), (1.7, 1.35, .52), top="smooth_stone#a8a098", side=br)
    for a, b in ((x0, -2.85), (-1.15, x1)):
        s.box(((a + b) / 2, 4.6, 1.75), ((b - a) / 2, 1.35, .72), top=br)
    s.box((-2., 4.6, 3.2), (1.7, 1.35, .82), top=br)
    for i, (dx, z) in enumerate(((.85, 1.12), (.85, 1.35), (.80, 1.58), (.66, 1.80), (.46, 1.96), (.22, 2.06), (0., 2.10))):      # свод
        for k in (-1, 1):
            s.box((-2 + k * dx, yf + .02, z + .06), (.13, .10, .13), rot("y", k * (0, 0, 14, 34, 52, 70, 90)[i]), top=dk)
    for dx, z in ((.72, 2.28), (.55, 2.34), (.78, 2.1)):
        for k in (-1, 1):
            s.box((-2 + k * dx, 4.6, z), (.20, 1.3, .16), top=br)
    s.box((-2., 5.7, 1.6), (.9, .06, .7), top="black_concrete#b09080"), s.box((-2., 4.6, 1.045), (.85, 1.3, .01), top="polished_blackstone")
    s.box((-2, yf - .10, 1.06), (1.0, .18, .05), top="smooth_stone#b0a8a0")
    g = np.random.default_rng(3)
    for i in range(7):                                              # поленья и угли
        s.solid_off((-2.45 + g.uniform(-.2, .3), 5.0 + g.uniform(-.2, .2), 1.12 + .05 * (i % 3)), (.06, .30, .06), rot("z", g.uniform(-60, 60)), top="oak_log#706050")
    for i in range(30):
        s.solid_off((-2.35 + g.uniform(-.40, .5), 4.9 + g.uniform(-.35, .35), 1.08), (.035, .035, .03), rot("z", g.uniform(0, 90)), top="orange_concrete", ex=(g.uniform(2, 7), 1.))
    s.lamps.append(((-2., 3.4, 1.7), (1., .5, .16), 1.2))
    # рабочий стол
    st = "iron_block#b8bcc0"
    s.box((0, .42, .90), (2.7, .62, .035), top=st), s.box((0, .42, .30), (2.6, .55, .02), top=st)
    for a in (-2.6, 2.6):
        for b in (-.12, .96):
            s.box((a, b, .44), (.035, .035, .44), top="iron_block#8a8e94")
    s.solid_off((*PIE[:2], .955), (.56, .47, .018), top="oak_planks#b89468")      # доска под пиццу
    for i in range(60):                                             # мука
        s.solid_off((-1.6 + g.normal(0, .35), .35 + g.normal(0, .22), .9365), (g.uniform(.01, .04), g.uniform(.01, .04), .0015), rot("z", g.uniform(0, 90)), top="white_concrete")
    for i in range(7):                                              # стопка закрытых коробок и та самая, открытая
        pizzabox(s, (1.72 + g.uniform(-.02, .02), .42 + g.uniform(-.02, .02), .935 + i * .092), R=rot("z", g.uniform(-4, 4)))
    pizzabox(s, BOX, open_=-104)
    # полки, кастрюли, тарелки, заказы на ленте
    for z in (1.7, 2.35):
        s.box((2.7, 3.72, z), (1.9, .28, .03), top="spruce_planks")
        for i in range(8):
            x = 1.05 + i * .47
            if z < 2:
                s.solid_off((x, 3.72, z + .03 + .16), (.13, .13, .16), top=("red_concrete#c06050", "white_concrete#d8d0c0", "green_concrete#708060")[i % 3], side=("red_concrete#c06050", "white_concrete#d8d0c0", "green_concrete#708060")[i % 3])
                s.solid_off((x, 3.72, z + .36), (.10, .10, .015), top="iron_block")
            else:
                s.solid_off((x, 3.70, z + .03 + .10), (.17, .17, .10), top="iron_block#9a9ea4")
    for i in range(6):
        pizzabox(s, (3.9, 3.35, .0 + i * .092), R=rot("z", (i * 37 % 9) - 4))
    s.box((.3, 1.3, 3.5), (2.6, .02, .02), top="iron_block#8a8e94")
    for i, x in enumerate((-1.6, -1.05, 1.5, 2.1)):                 # половники и сковороды висят над столом
        s.solid_off((x, 1.3, 3.30), (.012, .012, .18), top="iron_block#8a8e94")
        s.solid_off((x, 1.3, 3.02), (.13 if i % 2 else .07, .03, .13 if i % 2 else .08), top="iron_block#6a6e74")
    for x in (-2.6, .3, 3.0):                                       # лампы над столом
        s.solid_off((x, .4, 3.6), (.012, .012, .4), top="gray_concrete")
        s.box((x, .4, 3.16), (.24, .24, .06), top="red_concrete#a04038"), s.solid_off((x, .4, 3.09), (.13, .13, .03), top="white_concrete#ffe0b0", ex=(7., 1.))
        s.lamps.append(((x, .4, 2.9), (1., .78, .5), .8))
    a = words("ПИЦЦА", (255, 120, 70), (60, 20, 18))
    s.box((2.7, 3.94, 3.15), (a.shape[1] * .02, .05, .20), top="black_concrete")
    board(s, a, (2.7 - a.shape[1] * .0175, 3.885, 3.01), (1, 0, 0), px=.0175, ex=(3., 1.), key="kpizza")
    # холодильник и телефон на стене
    s.box((5.1, 1.6, 1.15), (.40, .62, 1.15), top="iron_block#c8ccd0"), s.solid_off((4.67, 1.2, 1.3), (.02, .03, .4), top="gray_concrete")
    return s


# ------------------------------------------------------------------ спортзал
PHONE = np.array([-6.86, 1.2, 1.42])                                # телефон на стене x = −7


MAT = (-.3, 3.1)                                                     # середина татами


def crest(n=56):
    """Герб школы: щит с красным крестом, за ним два деревянных меча."""
    g = np.random.default_rng(12)
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    a = np.zeros((n, n, 4), int)
    q = lambda m, c: a.__setitem__(m, (*c, 255))                     # noqa: E731
    for k in (-1, 1):
        u, v = (x * k + y) * .7071, (-x * k + y) * .7071
        q((np.abs(v) < 3.2) & (np.abs(u) < 34), (104, 66, 34)), q((np.abs(v) < 2.1) & (np.abs(u) < 33), (176, 122, 70)), q((np.abs(v) < .8) & (np.abs(u) < 33), (206, 154, 96))
        q((np.abs(u - 19) < 1.8) & (np.abs(v) < 8), (92, 58, 30)), q((np.abs(v) < 2.2) & (u > 20) & (u < 30), (74, 44, 26))
    w = np.where(y < 2, 17., 17. - np.clip(y - 2, 0, 99) ** 1.45 * .24)
    sh = lambda d: (np.abs(x) < w - d) & (y > -21 + d) & (y < 22 - d * 1.4)      # noqa: E731
    q(sh(0), (196, 148, 52)), q(sh(2), (236, 232, 222))
    q(sh(2) & ((np.abs(x) < 3) | (np.abs(y + 5) < 3)), (184, 26, 34))
    q(sh(2) & (((np.abs(np.abs(x) - 11.5) < 1.6) & (np.abs(y + 5) < 5.5)) | ((np.abs(np.abs(y + 5) - 12.5) < 1.6) & (np.abs(x) < 5.5))), (184, 26, 34))
    a[..., :3] += g.integers(-5, 6, (n, n, 1))
    return np.clip(a, 0, 255).astype(np.uint8)


def pennant(w=30, h=96):
    """Длинное знамя: белое полотно, красный крест, раздвоенный низ."""
    g = np.random.default_rng(14)
    y, x = np.mgrid[0:h, 0:w]
    c = np.abs(x - (w - 1) / 2)
    a = np.zeros((h, w, 4), int)
    on = y < h - 14 * (1 - c / (w / 2))
    a[on] = (176, 24, 32, 255)
    a[on & (c < w / 2 - 3) & (y > 3) & (y < h - 5 - 14 * (1 - c / (w / 2)))] = (232, 228, 216, 255)
    a[((c < 2.6) & (np.abs(y - 30) < 17)) | ((np.abs(y - 26) < 2.6) & (c < 10))] = (184, 26, 34, 255)
    a[(c < 5.5) & ((np.abs(y - 14) < 1.6) | (np.abs(y - 46) < 1.6)) | (np.abs(c - 9.5) < 1.6) & (np.abs(y - 26) < 5.5)] = (184, 26, 34, 255)
    a[..., :3] = a[..., :3] * (.90 + .10 * np.sin(x / w * 13))[..., None] + g.integers(-4, 5, (h, w, 1))
    return np.clip(a, 0, 255).astype(np.uint8)


def dummy(s, x, y, a):
    """Соломенное чучело на стойке: мишень на груди, руки-перекладина, шлем-ведро."""
    R = rot("z", a)
    q = lambda v: np.array([x, y, 0]) + R @ np.array(v, float)       # noqa: E731
    s.box(q((0, 0, .05)), (.34, .34, .05), R, top="spruce_planks#c0a080"), s.box(q((0, 0, .45)), (.05, .05, .40), R, top="stripped_oak_log#d8c0a0")
    s.box(q((0, 0, 1.08)), (.24, .16, .32), R, top="hay_block_top", side="hay_block_side"), s.box(q((0, 0, 1.24)), (.56, .045, .045), R, top="stripped_oak_log#d8c0a0")
    for k in (-1, 1):
        s.box(q((k * .44, 0, 1.24)), (.13, .085, .085), R, top="hay_block_side")
    s.box(q((0, 0, 1.60)), (.17, .17, .17), R, top="hay_block_top", side="hay_block_side")
    s.box(q((0, 0, 1.72)), (.19, .19, .09), R, top="iron_block#a8b0bc"), s.box(q((0, -.19, 1.60)), (.025, .012, .12), R, top="iron_block#a8b0bc")
    for r, c in ((.17, "white_wool"), (.12, "red_wool"), (.07, "white_wool"), (.03, "red_wool")):
        disk(s, q((0, -.165 - (.18 - r) * .07, 1.10)), r, .008, c, R=R @ rot("x", 90))


def gym(B):
    """Школа меча: светлый зал 16×16×7 м. Арочные окна на ночной город, герб и знамёна, татами, стойка мечей, чучела, шведская стенка, телефон у двери."""
    s = C.City((-10, -9, -2), (12, 14, 11), B, 21)
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    g = np.random.default_rng(31)
    box = (X > -9) & (X < 11) & (Y > -8) & (Y < 12) & (Z > -1) & (Z < 9)
    inn = (X > -7) & (X < 9) & (Y > -6) & (Y < 10) & (Z > 0) & (Z < 7)
    q = np.zeros((16, 16, 3)) + (30, 52, 104)                       # мягкие синие маты на стенах
    q *= g.uniform(.95, 1.05, (16, 16, 1))
    q[:, :1], q[:1] = q[:, :1] * 1.45, q[:1] * 1.45
    q[:, -1:], q[-1:] = q[:, -1:] * .45, q[-1:] * .45
    C.put(B, "gym:pad", q)
    for n, c in (("blue", (36, 78, 150)), ("red", (170, 34, 40))):  # татами: плитка метр на метр
        t = np.zeros((16, 16, 3)) + c
        t = t * g.uniform(.95, 1.05, (16, 16, 1)) * np.where((np.arange(16)[:, None] + np.arange(16)) % 4 == 0, .90, 1.)[..., None]
        t[[0, -1]] *= .62
        t[:, [0, -1]] *= .62
        C.put(B, "gym:" + n, t)
    s.g[box & (Z < 0)] = s.block("birch_planks#d0a878", refl=.85)
    s.g[box & (Z > 0)] = s.block("white_concrete#d2cec4")
    s.g[box & (Z > 0) & (Z < 2)] = s.block("gym:pad")
    s.g[box & (Z > 7)] = s.block("gray_concrete#5c6068")
    s.g[inn] = 0
    WIN = ((-5, -3), (3, 5), (6, 8))
    for a, b in ((-5.5, -2.5), (2.5, 5.5), (6.5, 8.5)):             # высокие окна с арочным верхом
        m = (X > a - .1) & (X < b + .1) & (Y > 10) & (Y < 12) & (Z > 2) & (Z < 6)
        s.g[m & (X > np.floor(a)) & (X < np.ceil(b))] = 0
    # рамы, откосы и переплёты
    fr_ = "dark_oak_planks#e0c0a0"
    for a, b in ((-6, -2), (2, 6), (6, 9)):
        c, w = (a + b) / 2, (b - a) / 2
        s.box((c, 9.95, 1.97), (w + .12, .16, .05), top=fr_)
        for k in (-1, 1):
            s.box((c + k * (w - .05), 10.06, 4.), (.07, .12, 2.), top=fr_)
        for u in np.arange(a + 1, b - .1, 1.):
            s.solid_off((u, 10.12, 4.), (.028, .05, 2.), top=fr_)
        for z in (3., 4., 5.):
            s.solid_off((c, 10.12, z), (w, .04, .024), top=fr_)
        x_ = np.arange(-w + .0625, w, .125)                         # арка из маленьких ступенек
        for u in x_:
            h = 1.0 * (1 - np.sqrt(max(0., 1 - (u / w) ** 2)))
            s.solid_off((c + u, 10.05, 6.02 - h / 2), (.0626, .16, h / 2 + .02), top="white_concrete#d2cec4")
            s.solid_off((c + u, 10.03, 5.96 - h), (.0626, .16, .05 + .06 * abs(u / w) ** 4), top=fr_)
    s.box((1, 9.97, 1.90), (8, .05, .04), top=fr_), s.box((-6.97, 2, 2.02), (.05, 8, .04), top=fr_)      # рейка над матами
    # потолок: фермы и круглые лампы
    for y in (-3., 1., 5., 9.):
        for z in (6.85, 6.25):
            s.solid_off((1, y, z), (8, .05, .05), top="iron_block#5c646e")
        for i in range(16):
            s.solid_off((-6.5 + i, y, 6.55), (.03, .03, .36), rot("y", 52 if i % 2 else -52), top="iron_block#5c646e")
    for x in (-4.6, -.6, 3.4, 7.):
        for y in (-1., 3., 7.):
            s.solid_off((x, y, 6.2), (.012, .012, .75), top="black_concrete")
            disk(s, (x, y, 5.42), .33, .07, "black_concrete#c0c0c8"), disk(s, (x, y, 5.52), .18, .05, "black_concrete#c0c0c8"), disk(s, (x, y, 5.34), .28, .012, "white_concrete#fff0d8", (6., 1.))
            s.lamps.append(((x, y, 5.1), (1., .90, .72), .85))
    # разметка на паркете и татами
    ln = lambda c, h, t: s.solid_off((*c, .004), (*h, .004), top=t)  # noqa: E731
    for x in (-6.2, 8.2):
        ln((x, 2), (.03, 7.4), "white_concrete")
    for y in (-5.4, 9.4):
        ln((1, y), (7.2, .03), "white_concrete")
    ln((1, 0.6), (7.2, .03), "orange_concrete")
    x0, y0 = MAT
    P_, N_, U_, L_ = [], [], [], []
    for i in range(-5, 5):
        for j in range(-3, 4):
            r = i in (-5, 4) or j in (-3, 3)
            a, b = x0 + i, y0 + j - .5
            P_.append([(a, b, .014), (a + 1, b, .014), (a + 1, b + 1, .014), (a, b + 1, .014)]), L_.append(B("gym:red" if r else "gym:blue"))
    s.faces(P_, (0, 0, 1), [(0, 1), (1, 1), (1, 0), (0, 0)], L_)
    for k in (-1, 1):
        s.solid_off((x0 + k * .9, y0, .017), (.035, .45, .003), top="white_concrete")      # стартовые линии
        s.solid_off((x0, y0 + k * 3.5, .008), (5.0, .012, .009), top="red_concrete#803030"), s.solid_off((x0 + k * 5.0, y0, .008), (.012, 3.5, .009), top="red_concrete#803030")
    # герб, название, знамёна
    a = crest()
    board(s, a, (-1.75, 9.955, 3.35), (1, 0, 0), px=3.0 / 56 * .92, key="crest")
    a = words("ШКОЛА МЕЧА", (250, 236, 200), (120, 20, 28))
    s.solid_off((-.38, 9.95, 2.78), (a.shape[1] * .0185 + .06, .03, .36), top="dark_oak_planks#e0c0a0")
    board(s, a, (-.38 - a.shape[1] * .0185, 9.915, 2.78 - .296), (1, 0, 0), px=.037, ex=(.5, 1.), key="school")
    a = pennant()
    for x in (-6.52, 1.52):
        s.solid_off((x, 9.86, 6.12), (.62, .025, .025), top="gold_block")
        board(s, a, (x - .5, 9.86, 6.1 - 3.2), (1, 0, 0), px=1 / 30, key="penn")
    for y in (4.2, 8.6):
        s.solid_off((-6.86, y, 6.12), (.025, .62, .025), top="gold_block")
        board(s, a, (-6.86, y + .5, 6.1 - 3.2), (0, -1, 0), px=1 / 30, key="penn")
    # стойка с мечами под гербом
    for z in (.52, 1.22):
        s.box((-.4, 9.82, z), (1.75, .10, .04), top=fr_)
    for x in (-2.1, 1.3):
        s.box((x, 9.82, .80), (.05, .13, .80), top=fr_)
    s.box((-.4, 9.80, .06), (1.75, .14, .06), top=fr_)
    dummy(s, -4.4, 9.1, 14), dummy(s, 3.0, 8.9, -16), dummy(s, 5.0, 8.3, -26)
    # шведская стенка вдоль левой стены
    for y0 in (5.3, 7.4):
        for k in (-.95, 0., .95):
            s.box((-6.86, y0 + k, 1.45), (.10, .04, 1.45), top="spruce_planks#d8c0a0")
        for i in range(11):
            s.solid_off((-6.80, y0, .25 + i * .25), (.025, .93, .025), top="oak_planks#e8d0a8")
    for i, c in enumerate(("blue_wool#90a0d0", "red_wool#c0a0a0", "blue_wool#90a0d0")):      # маты стопкой у стены
        s.box((7.4, 2.0, .11 + i * .22), (.95, 1.4, .105), rot("z", 3 * i - 3), top=c)
    # дверь и телефон на стене слева
    s.box((-6.985, 3.0, 1.15), (.03, .60, 1.15), top="spruce_planks#c8a888"), s.solid_off((-6.95, 3.0, 1.6), (.012, .22, .30), top="light_blue_concrete#284060", ex=(.5, 1.)), s.solid_off((-6.93, 2.52, 1.1), (.02, .03, .10), top="iron_block")
    for k in (-1, 1):
        s.solid_off((-6.95, 3.0 + k * .64, 1.17), (.05, .05, 1.2), top=fr_)
    s.solid_off((-6.95, 3.0, 2.36), (.05, .69, .05), top=fr_)
    s.box((-6.95, 3.0, 2.62), (.05, .34, .13), top="lime_concrete#308040", ex=(3.0, 1.))
    p = PHONE
    s.solid_off(p + (-.10, 0, 0), (.05, .22, .30), top="spruce_planks#d8c0a0")
    s.solid_off(p + (-.06, 0, 0), (.07, .13, .19), top="red_concrete")
    s.solid_off(p + (.02, -.07, .15), (.03, .03, .03), top="black_concrete"), s.solid_off(p + (.02, -.07, -.10), (.03, .03, .03), top="black_concrete")
    for i in range(12):
        s.solid_off(p + (.012, .02 + .035 * (i % 3), .06 - .045 * (i // 3)), (.006, .012, .012), top="light_gray_concrete")
    s.solid_off(p + (.012, .055, .13), (.004, .045, .025), top="lime_concrete#80c090", ex=(2., 1.))
    # ночной город за окнами
    t = skyline.Town(s, (0, 0), 8, 1.0)
    for y, h0, h1, w in ((44, 24, 33, 13), (66, 34, 50, 14), (96, 48, 76, 18), (140, 70, 120, 22)):
        for x in np.arange(-w * 5.4 - y * .3, w * 5 + y * .3, w + 2.6):
            t.house(x, y + g.uniform(0, 3), w, w, -16, g.uniform(h0, h1), lit=.42, low=-2)
    t.empire(-26, 128, -16, 122, 26, 1), t.empire(62, 118, -16, 104, 22, 7)
    t.done()
    return s


# ------------------------------------------------------------------ вход в ФБР
def gate(B):
    """Холл за входом ФБР: стеклянный фасад (y = 0), за ним тёмная площадь, турникеты (y ≈ 4,2), пост охраны, печать на полу."""
    s = Set((-14, -34, -2), (14, 14, 8), B, 31)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    s.g[(Z < 0) & (Y > 0)] = s.block("polished_andesite#c0c4c8", refl=1.1)
    s.mix((Z < 0) & (Y < 0), (s.block("polished_andesite#6a7078", refl=1.3), 3), (s.block("smooth_stone#6a7078", refl=1.0), 1), seed=3, sc=2.)
    inn = (np.abs(X) < 9) & (Y > 0) & (Y < 12) & (Z > 0) & (Z < 5)
    s.g[(Z > 0) & (Y > -1) & ~inn] = s.block("quartz_block_side#c8c0b0")
    s.g[(Z > 5) & (Y > -1)] = s.block("white_concrete#a8a8a4")
    s.g[(np.abs(X) < 8) & (Y > -1) & (Y < 0) & (Z > 0) & (Z < 4)] = 0      # стеклянный фасад
    fr_ = "black_concrete#c0c0c8"
    for x in (-8, -5.4, -2.8, -1.45, 1.45, 2.8, 5.4, 8):
        s.box((x, -.5, 2.), (.05, .08, 2.), top=fr_)
    for z in (.05, 2.6, 3.95):
        for k in (-1, 1):
            s.box((k * 4.72, -.5, z), (3.27, .07, .045), top=fr_)
        if z > 1:
            s.box((0, -.5, z), (1.45, .07, .045), top=fr_)
    for k in (-1, 1):                                               # двери разъехались
        s.box((k * 2.15, -.36, 1.3), (.66, .02, .05), top=fr_), s.box((k * 1.50, -.36, 1.3), (.04, .03, 1.27), top=fr_), s.box((k * 2.15, -.36, .06), (.66, .02, .05), top=fr_)
    for x in (-6.4, 6.4):
        for y in (3., 9.):
            s.box((x, y, 2.5), (.32, .32, 2.5), top="quartz_pillar_top", side="quartz_pillar_side#d8d0c4", uvs=(1, 1))
    # печать на полу
    S_ = seal(64)
    board(s, S_, (-1.55, 7.0 - 1.55, .006), (1, 0, 0), (0, 1, 0), px=3.1 / 64, key="seal")
    # турникеты
    st = "iron_block#a8aeb6"
    for i, x in enumerate((-3.3, -1.98, -.66, .66, 1.98, 3.3)):
        s.box((x, 4.2, .50), (.13, .62, .50), top="black_concrete#c0c0c8", side=st)
        s.box((x, 4.2, 1.01), (.15, .64, .015), top="gray_concrete#a0a8b4")
        s.solid_off((x, 4.90, .80), (.05, .012, .05), top="lime_concrete" if i in (2, 3) else "red_concrete", ex=(6., 1.))
        s.solid_off((x, 3.52, .80), (.05, .012, .05), top="lime_concrete" if i in (2, 3) else "red_concrete", ex=(6., 1.))
        if i < 5 and i != 2:                                        # створки закрыты везде, кроме среднего прохода
            for k in (.16, .82):
                s.box((x + k + .17, 4.2, .72), (.155, .012, .24), top="glass", uvs=(1, 1))
    for k in (-1, 1):                                               # перила до стен
        for z in (.55, 1.0):
            s.box((k * 6.2, 4.2, z), (2.75, .03, .03), top=st)
    # пост охраны слева
    s.box((-5.6, 6.7, .52), (.30, 1.25, .52), top="quartz_block_top", side="dark_oak_planks#c8a080")
    s.box((-5.6, 6.7, 1.07), (.42, 1.35, .035), top="polished_blackstone")
    for y, t in ((6.1, 80), (6.75, 92)):
        s.box((-5.62, y, 1.36), (.03, .26, .17), rot("z", t - 90), top="black_concrete"), s.solid_off((-5.62, y, 1.16), (.04, .04, .06), top="black_concrete")
        s.solid_off((-5.655, y, 1.36), (.004, .23, .145), rot("z", t - 90), top="light_blue_concrete#80b0d0", ex=(2.2, 1.))
    s.solid_off((-5.45, 7.5, 1.16), (.045, .045, .055), top="brown_concrete", side="white_concrete")
    board(s, words("ОХРАНА", (236, 240, 246), (24, 40, 96)), (-5.29, 5.95, .32), (0, 1, 0), px=.028, key="guard")
    for y in (2.4, 6., 9.6):                                        # свет
        for x in (-4, 0, 4):
            panel(s, x, y, 4.94, 2.2, .3, 5., c=(1., .95, .86), k=1.)
    return s


# ------------------------------------------------------------------ кабинет Директора
def office(B):
    """Кабинет Директора: стол, печать ФБР на стене, флаги, панорамное окно на ночной город."""
    s = C.City((-56, -94, VIEW[2] - 1), (56, 15, VIEW[2] + 46), B, 3)
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    C.around(s, VIEW, lambda x, y: y + VIEW[1] < -13)
    box = (np.abs(X) < 7) & (Y > -6) & (Y < 7) & (Z > -1) & (Z < 5)
    inn = (np.abs(X) < 5) & (Y > -5) & (Y < 5) & (Z > 0) & (Z < 4)
    s.g[box & (Z < 0)] = s.block("dark_oak_planks#d0c0b0", refl=.25)
    s.g[box & (Z > 0)] = s.block("white_concrete#b8b4a8")
    s.g[box & (Z > 0) & (X < -5)] = s.block("dark_oak_planks#c8a080")      # стена за столом — дерево
    s.g[box & (Z > 0) & (Z < 1) & (X > -5)] = s.block("spruce_planks#a08870")
    s.g[box & (Z > 4)] = s.block("white_concrete#b4b4b0")
    s.g[inn] = 0
    s.g[(X > -3) & (X < 4) & (Y > -6) & (Y < -5) & (Z > 1) & (Z < 4)] = 0      # окно
    for x in (-2.96, -1.25, .5, 2.25, 3.96):
        s.box((x, -5.15, 2.5), (.045, .06, 1.5), top="black_concrete#c0c0c8")
    for z in (1.04, 3.96):
        s.box((.5, -5.15, z), (3.5, .07, .045), top="black_concrete#c0c0c8")
    s.box((.5, -4.92, 1.0), (3.6, .14, .03), top="spruce_planks#a08870")
    for i in range(9):                                              # жалюзи подняты
        s.solid_off((.5, -4.93, 3.90 - i * .045), (3.45, .05, .008), rot("x", 18), top="light_gray_concrete")
    # печать и флаги
    S_ = seal(64)
    s.solid_off((-4.985, -.2, 2.45), (.012, .92, .92), rot("x", 0), top="dark_oak_planks#a08060")
    board(s, S_, (-4.965, -.2 - .86, 2.45 - .86), (0, 1, 0), px=1.72 / 64, key="sealw")
    s.lamps.append(((-4.4, -.2, 3.6), (1., .9, .74), .7)), s.solid_off((-4.72, -.2, 3.93), (.05, .7, .03), top="white_concrete#fff0dc", ex=(5., 1.))
    standard(s, flag(), -4.52, -2.62, 1, "us", .4), standard(s, fbi_flag(), -4.52, .98, 1, "fbi", 1.3)
    # стол, кресло, стулья, шкаф
    wd = "dark_oak_planks#d8b890"
    s.box((-2.2, -.2, .76), (.55, 1.25, .035), top=wd), s.box((-1.80, -.2, .37), (.03, 1.1, .36), top=wd)
    for k in (-1, 1):
        s.box((-2.25, -.2 + k * 1.02, .37), (.42, .18, .37), top=wd)
    s.solid_off((-2.10, -.2, .80), (.30, .42, .004), top="green_concrete#506850")      # сукно
    s.box((-2.45, .72, 1.06), (.03, .30, .19), rot("z", 24), top="black_concrete"), s.solid_off((-2.45, .72, .84), (.05, .05, .06), top="black_concrete")
    s.box((-2.15, -1.12, 1.02), (.10, .16, .05), top="green_concrete#58a070", ex=(1.6, 1.)), s.box((-2.15, -1.12, .88), (.015, .015, .10), top="gold_block"), s.box((-2.15, -1.12, .80), (.08, .08, .012), top="gold_block")      # зелёная лампа
    s.lamps.append(((-2.05, -1.12, 1.0), (1., .86, .56), .35))
    for i in range(5):
        s.solid_off((-1.95 + .012 * (i % 3), .42, .80 + .008 * i), (.12, .17, .004), rot("z", 6 * (i % 3) - 5), top="white_concrete")
    R = rot("z", 90)
    lt = "black_terracotta#b8a8a8"
    c = lambda v: np.array([-3.32, -.2, 0]) + R @ np.array(v, float)      # noqa: E731
    s.box(c((0, .02, .34)), (.34, .36, .07), R, top=lt), s.box(c((0, .42, .92)), (.34, .07, .56), R, top=lt), s.box(c((0, .02, .15)), (.04, .04, .14), R, top="iron_block"), s.box(c((0, .02, .03)), (.30, .30, .025), R, top="black_concrete")
    for k in (-.40, .40):
        s.box(c((k, .04, .60)), (.045, .28, .025), R, top="black_concrete"), s.box(c((k, .18, .47)), (.03, .03, .12), R, top="black_concrete")
    s.box((4.6, 1.4, 1.35), (.36, 1.6, 1.35), top="dark_oak_planks", side="bookshelf")
    bush(s, 4.2, -4.2, 1.0, .34, 4)
    s.solid_off((-.6, -.2, .008), (2.3, 1.9, .008), top="gray_wool#a0a8c8"), s.solid_off((-.6, -.2, .013), (2.1, 1.7, .008), top="light_gray_wool#70789c")
    for x in (-2, 2):
        for y in (-2.4, 2.4):
            panel(s, x, y, 3.96, 1.2, .5, 4.2, c=(1., .93, .82), k=.8)
    return s


# ------------------------------------------------------------------ кладбище
GRAVE = np.array([0., 1.0, 0.])                                     # могила Джони: передняя грань камня смотрит на −y


def ground(x, y):
    """Высота холма."""
    r = np.hypot(x, (y + 3) * 1.0)
    w = 1.5 * np.sin(x * .45 + 1) * np.cos(y * .38) * np.clip((r - 9) / 6, 0, 1)
    return -np.floor(np.clip((r - 11.5) * 1.05 + w, 0, 60))


def stone(s, x, y, z, a, kind, g):
    """Надгробие: плита со скруглённым верхом или крест."""
    R = rot("z", a) @ rot("x", g.uniform(-5, 5)) @ rot("y", g.uniform(-3, 3))
    q = lambda v: np.array([x, y, z]) + R @ np.array(v, float)       # noqa: E731
    t = ("stone#b8bcc0", "smooth_stone#b0b4b8", "polished_andesite#b0b4b8", "mossy_cobblestone#b8c0b8")[int(g.integers(4))]
    if kind == 0:
        s.box(q((0, 0, .42)), (.36, .09, .42), R, top=t), s.box(q((0, 0, .88)), (.26, .09, .06), R, top=t)
    elif kind == 1:
        s.box(q((0, 0, .55)), (.08, .08, .55), R, top=t), s.box(q((0, 0, .74)), (.30, .08, .08), R, top=t)
    else:
        s.box(q((0, 0, .30)), (.44, .13, .30), R, top=t)
    s.box(q((0, 0, .05)), (.46, .18, .05), R, top="smooth_stone#a0a4a8")


def grave(B):
    """Кладбище на холме, внизу утренний город."""
    s = C.City((-79, -40, -45), (79, 98, 9), B, 7)
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    C.around(s, (0, 30, -44), lambda x, y: np.hypot(x, y + 33) > 42, far_=False)
    skyline.town(s)
    h = ground(X, Y)
    r = np.hypot(X, Y + 3)
    m = (Z < h) & (r < 60) & (s.g == 0)
    gr = s.block("grass_block_side", "grass_block_top#84ac58", refl=0.)
    s.g[m & (Z > h - 1)] = gr
    s.g[m & (Z < h - 1)] = s.block("dirt")
    s.g[m & (Z < h - 3)] = s.block("stone")
    g = np.random.default_rng(6)
    path = lambda x, y: abs(x - .9 * np.sin(y * .35) - 2.7) < .7      # noqa: E731
    rows = [(x + g.uniform(-.2, .2), y) for y in (-9.5, -6.5, 4.2, 7.0) for x in (-8.4, -6., -3.6, 5.2, 7.6)] + [(-4.6, -3.4), (-7.4, -3.2), (6.4, -3.4), (-4.4, 1.0), (-7., 1.1), (5.6, 1.0), (8.2, .9), (-2.3, 4.3), (2.9, 7.1)]
    for x, y in rows:
        if np.hypot(x, y + 3) < 11:
            stone(s, x, y, 0., g.uniform(-7, 7), int(g.integers(3)), g)
    for i in range(1500):                                           # трава, цветы
        x, y = g.uniform(-14, 14, 2) - (0, 3)
        if np.hypot(x, y + 3) > 15 or path(x, y) or (abs(x) < .75 and -1.7 < y < 1.3):
            continue
        z = float(ground(np.floor(x) + .5, np.floor(y) + .5))
        k = g.random()
        if k < .93 and np.hypot(x, y) < 3.4 and g.random() < .72:
            continue
        n, hh = ("short_grass#8ab45c", g.uniform(.25, .55)) if k < .93 else ((("poppy", "oxeye_daisy", "cornflower", "dandelion")[int(g.integers(4))]), g.uniform(.4, .6))
        s.cross(x, y, z, n, hh, .7)
    for i in range(60):                                             # тропинка
        y = -12 + i * .33
        s.solid_off((.9 * np.sin(y * .35) + 2.7 + g.uniform(-.2, .2), y, .010), (g.uniform(.3, .55), g.uniform(.16, .26), .010), rot("z", g.uniform(-20, 20)), top="dirt_path_top")
    for x, y, h_ in ((-10, 5, 6), (9, 4, 5), (-10, -8, 5), (10, -9, 6)):      # деревья
        z = int(ground(x + .5, y + .5))
        lo = s.lo.copy()
        s.lo = lo - (0, 0, z)
        C.tree(s, x, y, h_, g)
        s.lo = lo
    # могила Джони
    x, y, _ = GRAVE
    st = "polished_andesite#d0d4d8"
    s.box((x, y + .02, .06), (.74, .24, .06), top="smooth_stone#c0c4c8")
    s.box((x, y + .02, .66), (.58, .12, .56), top=st), s.box((x, y + .02, 1.25), (.46, .12, .05), top=st), s.box((x, y + .02, 1.32), (.30, .12, .03), top=st)
    for t, z, px, c in (("Jony_XD", .635, .0165, (30, 32, 38)), ("АГЕНТ ФБР", .39, .0118, (44, 46, 52))):
        m_ = C.text(t, 1, 0)
        a = np.dstack([np.zeros((*m_.shape, 3), np.uint8) + np.array(c, np.uint8), np.where(m_, 255, 0).astype(np.uint8)])
        n = np.nonzero(m_.any(0))[0]
        off = (n[0] + n[-1] + 1) / 2
        board(s, a, (x - off * px, y - .1035, z), (1, 0, 0), px=px, key="gr" + t)
    s.box((x, y - .95, .035), (.62, .78, .035), top="podzol_top", side="dirt")      # свежая земля
    for i in range(16):
        a_ = g.uniform(-1, 1)
        s.cross(x + a_ * .56, y - .95 + g.uniform(-.7, .7), .06, ("poppy", "white_tulip", "cornflower", "oxeye_daisy")[i % 4], g.uniform(.30, .42), .45)
    s.lamps.clear()
    return s


SETS.update(room=room, kitchen=kitchen, gym=gym, gate=gate, office=office, grave=grave)


# ------------------------------------------------------------------ студия новостей
def night_wall(w=144, h=64):
    """Картинка за ведущей: ночной город и сетка."""
    g = np.random.default_rng(66)
    a = np.zeros((h, w, 3), int)
    a[:] = (14, 26, 66)
    a += (np.linspace(0, 26, h)[:, None, None] * np.array([.6, .8, 1.6])).astype(int)
    a[::16], a[:, ::16] = a[::16] + (10, 16, 34), a[:, ::16] + (10, 16, 34)
    x = 0
    while x < w:
        b, t = int(g.integers(7, 15)), int(g.integers(12, 40))
        a[h - t:, x:x + b] = (8, 13, 32)
        for i in range(x + 1, min(x + b - 1, w - 1), 2):
            for j in range(h - t + 2, h - 1, 3):
                if g.random() < .45:
                    a[j, i] = ((250, 206, 120), (190, 214, 250))[int(g.random() < .3)]
        x += b
    return np.clip(a, 0, 255).astype(np.uint8)


def air(B):
    """Студия новостей: экран во всю стену, красный стол, свет сверху."""
    s = Set((-7, -8, -1), (7, 5, 6), B, 9)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    s.g[Z < 0] = s.block("black_concrete#a0a4b8", refl=1.2)
    s.g[(Z > 0) & ((Y > 3) | (np.abs(X) > 6) | (Z > 5))] = s.block("black_concrete#8088a0")
    board(s, night_wall(), (-4.5, 2.94, .5), (1, 0, 0), px=1 / 16, ex=(1.15, 1.), key="nightwall")
    for z in (.46, 4.54):
        led(s, (0, 2.95, z), (4.55, .03, .03), 5., "light_blue_concrete#a8c8ff")
    for k in (-1, 1):                                               # световые столбы по бокам
        s.box((k * 5.1, 2.3, 2.5), (.30, .30, 2.5), top="gray_concrete#8890a8")
        led(s, (k * 5.1, 1.98, 2.5), (.10, .012, 2.3), 3., "red_concrete#ff6060")
    s.box((0, -.95, .50), (1.75, .30, .50), top="black_concrete#c0c0c8", side="red_concrete#d05050")      # стол
    s.box((0, -.95, 1.02), (1.90, .42, .025), top="white_concrete#d8dce8")
    led(s, (0, -1.262, .90), (1.70, .006, .022), 6., "white_concrete"), led(s, (0, -1.262, .10), (1.70, .006, .022), 6., "white_concrete")
    m = C.text("НОВОСТИ", 1, 0)
    s.solid_off((0, -1.26, .5), (.9, .004, .22), top="red_concrete#b02020")
    board(s, words("НОВОСТИ 24", (255, 244, 236), (150, 14, 20), 1, 3), (-.80, -1.27, .36), (1, 0, 0), px=.0205, ex=(1.4, 1.), key="nw24")
    s.solid_off((.52, -.92, 1.055), (.16, .11, .006), rot("z", 8), top="white_concrete"), s.solid_off((-.95, -.90, 1.10), (.045, .045, .055), top="white_concrete#d0d8e8")
    for x in (-3., 0., 3.):
        panel(s, x, -2.2, 4.9, 1.6, .7, 6., k=.8)
    return s


SETS["air"] = air
