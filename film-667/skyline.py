"""Подробный дальний город: дома с настоящими окнами, карнизами, баками, антеннами и вывесками."""
import numpy as np
import city as C
from sets import rot

BAY, FL = 4.0, 3.6                                                  # ширина окна и этаж в метрах: плитка 16×16
ST = (((142, 78, 60), "brick", ((2, 3, 6, 12), (9, 3, 13, 12))),    # цвет стены, рисунок, окна (x0, y0, x1, y1)
      ((186, 172, 148), "stone", ((4, 2, 12, 13),)),
      ((136, 140, 146), "plain", ((1, 4, 15, 12),)),
      ((74, 104, 132), "glass", ((0, 1, 8, 13), (9, 1, 16, 13))),
      ((96, 82, 66), "glass", ((0, 1, 8, 13), (9, 1, 16, 13))),
      ((214, 214, 212), "ribbon", ((0, 4, 16, 11),)),
      ((192, 152, 96), "brick", ((2, 3, 7, 12), (10, 3, 14, 12))),
      ((92, 90, 100), "deco", ((3, 2, 7, 14), (10, 2, 14, 14))),
      ((168, 104, 78), "brick", ((3, 2, 13, 12),)),
      ((156, 158, 150), "stone", ((2, 3, 6, 13), (10, 3, 14, 13))))
LIT = ((255, 200, 124), (255, 178, 96), (246, 232, 206), (196, 214, 250))


def tile(k, st):
    """Одно окно этажа: k — вид дома, st — 0 тёмное, 1 с занавесками, 2 с жалюзи, 3 небо в стекле, 4… горит."""
    c, kind, win = ST[k]
    g = np.random.default_rng(100 * k + st)
    a = np.zeros((16, 16, 3)) + np.array(c, float)
    a *= g.uniform(.95, 1.05, (16, 16, 1))
    if kind == "brick":
        a[::3] *= .86
        for i in range(0, 16, 3):
            a[i + 1:i + 3, (i // 3 % 2) * 2::4] *= .90
    elif kind == "stone":
        a[:, :2] *= 1.14
        a[:, 2] *= .80
        a[15] *= .72
        a[14] *= 1.1
    elif kind == "plain":
        a[:, 0] *= .72
        a[15] *= .70
        a[:2] *= 1.08
    elif kind == "ribbon":
        a[2:4] *= .90
        a[12] *= .78
    elif kind == "deco":
        a[:, :2] *= 1.35
        a[:, 8] *= 1.35
        a[14:] *= .80
    for x0, y0, x1, y1 in win:
        h, w = y1 - y0, x1 - x0
        if kind in ("brick", "stone", "deco"):                      # рама, перемычка, подоконник
            a[y0 - 1, max(x0 - 1, 0):x1 + 1] = np.array((206, 198, 184)) * (.95 if kind == "brick" else .8)
            a[min(y1, 15), max(x0 - 1, 0):x1 + 1] = np.array((214, 208, 196)) * .92
        t = np.linspace(1.25, .65, h)[:, None, None]
        gl = np.array((58, 74, 96) if kind != "glass" else np.array(c) * .72) * t * g.uniform(.9, 1.1, (h, w, 1))
        if st == 3:
            gl = np.array((196, 168, 156)) * np.linspace(1.05, .62, h)[:, None, None] * g.uniform(.94, 1.06, (h, w, 1))
        if st >= 4:
            gl = np.array(LIT[st - 4]) * np.linspace(1., .78, h)[:, None, None] * g.uniform(.9, 1., (h, w, 1))
            gl[h * 2 // 3:, :max(1, w // 3)] *= .45                 # мебель, люди
        if st in (1, 5):
            gl[:, :max(1, w // 4)] = gl[:, -max(1, w // 4):] = np.array((186, 176, 160)) * (.8 if st == 1 else 1.)
        if st in (2, 6):
            gl[:h // 2:2] = np.array((176, 176, 172)) * (.75 if st == 2 else 1.)
        a[y0:y1, x0:x1] = gl
        if kind != "glass" and w > 3:
            for m in range(4, w, 5) if w > 6 else (w // 2,):
                a[y0:y1, x0 + m] = np.array(c) * (.55 if kind != "brick" else 1.25)
            a[y0 + h // 2, x0:x1] = a[y0 + h // 2, x0:x1] * .55 + np.array((190, 186, 176)) * .25
        if kind == "glass":
            a[y0, x0:x1] *= .7
    if kind == "glass":
        a[:, 8] = np.array(c) * .45
        a[13:] = np.array(c) * .55
        a[14] = np.array(c) * .85
    return a


class Town:
    def __init__(self, s, eye=(0, 0), seed=1, em=1.6):
        self.s, self.g, self.eye, self.em = s, np.random.default_rng(seed), np.array(eye, float), em
        B = s.B
        self.t = np.array([[C.put(B, f"sky:{k}:{i}", tile(k, i)) for i in range(8)] for k in range(len(ST))])
        n = np.random.default_rng(9)
        self.roof = C.put(B, "sky:roof", np.array((74, 72, 74)) * n.uniform(.85, 1.15, (16, 16, 1)))
        self.trim = C.put(B, "sky:trim", np.array((196, 188, 174)) * n.uniform(.94, 1.04, (16, 16, 1)))
        self.dark = C.put(B, "sky:dark", np.array((66, 68, 74)) * n.uniform(.9, 1.1, (16, 16, 1)))
        self.wood = C.put(B, "sky:wood", np.array((116, 78, 52)) * np.where(np.arange(16) % 3 == 0, .7, 1.)[None, :, None] * n.uniform(.94, 1.06, (16, 16, 1)))
        self.P, self.N, self.U, self.L, self.E = [], [], [], [], []

    def add(self, P, n, U, lay, e=(0., 0.)):
        P = np.asarray(P, float).reshape(-1, 4, 3)
        m = len(P)
        self.P.append(P), self.N.append(np.broadcast_to(np.asarray(n, float), (m, 3))), self.U.append(np.broadcast_to(np.asarray(U, float), (m, 4, 2)))
        self.L.append(np.broadcast_to(np.asarray(lay, float), (m,))), self.E.append(np.broadcast_to(np.asarray(e, float), (m, 2)))

    def slab(self, x0, y0, x1, y1, z0, z1, lay, top=None, e=(0., 0.)):
        """Простая коробка, только видимые из точки eye стороны."""
        for (a, b), n in ((((x0, y0), (x1, y0)), (0, -1)), (((x1, y0), (x1, y1)), (1, 0)), (((x1, y1), (x0, y1)), (0, 1)), (((x0, y1), (x0, y0)), (-1, 0))):
            if np.dot(self.eye - a, n) <= 0:
                continue
            w = np.hypot(b[0] - a[0], b[1] - a[1])
            self.add([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (*n, 0), [(0, (z1 - z0) / 4), (w / 4, (z1 - z0) / 4), (w / 4, 0), (0, 0)], lay, e)
        self.add([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], lay if top is None else top, e)

    def body(self, x0, y0, x1, y1, z0, z1, k, lit=.22, low=-1e9, corn=True):
        """Корпус: на каждом этаже и в каждом пролёте своя плитка окна; горящее стекло светится отдельно."""
        g = self.g
        n_f = max(1, round((z1 - z0) / FL))
        z = np.linspace(z0, z1, n_f + 1)
        for (a, b), n in ((((x0, y0), (x1, y0)), (0, -1)), (((x1, y0), (x1, y1)), (1, 0)), (((x1, y1), (x0, y1)), (0, 1)), (((x0, y1), (x0, y0)), (-1, 0))):
            a, b, n = np.array(a, float), np.array(b, float), np.array(n, float)
            if (self.eye - a) @ n <= 0:
                continue
            m = max(1, round(np.hypot(*(b - a)) / BAY))
            t = np.linspace(0, 1, m + 1)[:, None]
            p = a + (b - a) * t
            i, j = (q.ravel() for q in np.meshgrid(np.arange(m), np.arange(n_f), indexing="ij"))
            on = z[j + 1] > low
            i, j = i[on], j[on]
            if not len(i):
                continue
            st = g.choice([0, 1, 2, 3], len(i), p=[.44, .22, .16, .18])
            if ST[k][1] == "glass":
                st = np.where(st == 3, 3, 0)
            lt = g.random(len(i)) < lit * (.5 + np.repeat(g.random(n_f), 1)[j])
            st = np.where(lt, g.choice([4, 5, 6, 7], len(i), p=[.42, .30, .18, .10]), st)
            P = np.stack([np.c_[p[i], z[j]], np.c_[p[i + 1], z[j]], np.c_[p[i + 1], z[j + 1]], np.c_[p[i], z[j + 1]]], 1)
            self.add(P, (*n, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], self.t[k, st])
            if lt.any():
                q, off = P[lt], np.array([*n, 0]) * (.10 + .0012 * np.hypot(*(a - self.eye)))
                for u0, v0, u1, v1 in ST[k][2]:
                    f = lambda u, v: q[:, 0] + (q[:, 1] - q[:, 0]) * u / 16 + (q[:, 3] - q[:, 0]) * (1 - v / 16) + off      # noqa: E731,B023
                    self.add(np.stack([f(u0, v1), f(u1, v1), f(u1, v0), f(u0, v0)], 1), (*n, 0), [(u0 / 16, v1 / 16), (u1 / 16, v1 / 16), (u1 / 16, v0 / 16), (u0 / 16, v0 / 16)], self.t[k, st[lt]], (self.em, 1.))
        self.add([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), [(0, 0), (4, 0), (4, 4), (0, 4)], self.roof)
        if corn:                                                    # карниз и парапет
            c = self.trim if ST[k][1] in ("brick", "stone") else self.dark
            for d, u, v in ((.55, -.9, -.2), (.25, -.2, .9)):
                self.slab(x0 - d, y0 - d, x1 + d, y1 + d, z1 + u, z1 + v, c, self.roof)

    def kit(self, x0, y0, x1, y1, z, big=False):
        """Что стоит на крыше: будка лифта, кондиционеры, бак, антенна."""
        g = self.g
        q = lambda w: (g.uniform(x0 + .8, max(x0 + .9, x1 - w - .8)), g.uniform(y0 + .8, max(y0 + .9, y1 - w - .8)))      # noqa: E731
        x, y = q(4)
        self.slab(x, y, x + g.uniform(3, 4.5), y + g.uniform(3, 4.5), z, z + g.uniform(2.6, 4.2), self.dark, self.roof)
        for _ in range(int(g.integers(1, 4))):
            x, y = q(1.8)
            self.slab(x, y, x + 1.8, y + 1.5, z, z + 1.9, self.trim, self.dark)
        k = g.random()
        if k < .42:                                                 # водонапорный бак на ножках
            x, y = q(3)
            for a in (0, 2.2):
                for b in (0, 2.2):
                    self.slab(x + a, y + b, x + a + .25, y + b + .25, z, z + 3.2, self.dark)
            for d, u, v in ((-.1, 3.0, 3.3), (.0, 3.3, 6.4), (.45, 6.4, 7.1), (.95, 7.1, 7.7)):
                self.slab(x + d, y + d + .3 * (d >= 0), x + 2.5 - d, y + 2.5 - d - .3 * (d >= 0), z + u, z + v, self.wood, self.dark)
                self.slab(x + d + .3 * (d >= 0), y + d, x + 2.5 - d - .3 * (d >= 0), y + 2.5 - d, z + u, z + v, self.wood, self.dark)
        elif big or k < .66 and not (y0 < 124 and abs(x0 / max(y0, 1) - .16) < .13):      # не загораживать вывеску отеля
            x, y = q(1)
            h = g.uniform(7, 13) * (1.8 if big else 1)
            self.slab(x, y, x + .35, y + .35, z, z + h, self.dark)
            for e in (.5, .75):
                self.slab(x - 1.1, y + .08, x + 1.45, y + .26, z + h * e, z + h * e + .2, self.dark)
            self.lamp(x + .17, y + .17, z + h + .3)

    def lamp(self, x, y, z, r=.42):
        t = self.s.B("red_concrete")
        self.slab(x - r, y - r, x + r, y + r, z - r, z + r, t, t, (9., 1.))

    def sign(self, t, x0, y0, z, n, px, col, e=5.):
        """Вывеска на крыше лицом по нормали n: буквы на фермах."""
        m = C.text(t, 1, 0)
        r, c = np.nonzero(m)
        n = np.array(n, float)
        u = np.array([-n[1], n[0]])                                 # вправо, если смотреть снаружи
        lay = C.put(self.s.B, f"sky:sign{col}", np.zeros((16, 16, 3)) + col)
        H, W_ = m.shape
        a = np.array([x0, y0]) + u * (c[:, None] - W_ / 2) * px
        b = a + u * px * .94
        z0 = z + (H - 1 - r) * px
        self.add(np.stack([np.c_[a, z0], np.c_[b, z0], np.c_[b, z0 + px * .94], np.c_[a, z0 + px * .94]], 1), (*n, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], lay, (e, 1.))
        for k in np.linspace(-.5, .5, 5):
            p = np.array([x0, y0]) + u * k * W_ * px - n * .6
            self.slab(p[0] - .15, p[1] - .15, p[0] + .15, p[1] + .15, z - 4, z + H * px, self.dark)

    def house(self, x0, y0, w, d, z, h, k=None, lit=.22, low=-1e9):
        """Дом: низкий — один корпус, повыше — с уступами, небоскрёб — со шпилем."""
        g = self.g
        k = int(g.integers(len(ST))) if k is None else k
        x1, y1 = x0 + w, y0 + d
        if h > 62:
            q = z + h * g.uniform(.50, .62), z + h * g.uniform(.78, .88)
            self.body(x0, y0, x1, y1, z, q[0], k, lit, low)
            i = min(w, d) * .13
            self.body(x0 + i, y0 + i, x1 - i, y1 - i, q[0], q[1], k, lit, low)
            self.body(x0 + 2 * i, y0 + 2 * i, x1 - 2 * i, y1 - 2 * i, q[1], z + h, k, lit * 1.6, low)
            self.kit(x0 + 2 * i, y0 + 2 * i, x1 - 2 * i, y1 - 2 * i, z + h, True)
        elif h > 38 and g.random() < .6:
            q, i = z + h * g.uniform(.62, .80), min(w, d) * .16
            self.body(x0, y0, x1, y1, z, q, k, lit, low)
            self.body(x0 + i, y0 + i, x1 - i, y1 - i, q, z + h, k, lit, low)
            self.kit(x0 + i, y0 + i, x1 - i, y1 - i, z + h)
        else:
            self.body(x0, y0, x1, y1, z, z + h, k, lit, low)
            self.kit(x0, y0, x1, y1, z + h)

    def empire(self, x, y, z, h, w=26, k=1):
        """Башня с уступами, светлым верхом и шпилем."""
        for f, a, b in ((1., 0, .30), (.80, .30, .62), (.62, .62, .80), (.44, .80, .90), (.28, .90, .96)):
            r = w * f / 2
            self.body(x - r, y - r, x + r, y + r, z + h * a, z + h * b, k, .30 if a < .8 else .75, corn=a < .8)
        t = z + h * .96
        for r, u, v in ((2.6, 0, 4), (1.6, 4, 9), (.8, 9, 17), (.3, 17, 30)):
            self.slab(x - r, y - r, x + r, y + r, t + u, t + v, self.trim if r > 1 else self.dark)
        self.lamp(x, y, t + 30.5, .55)

    def crane(self, x, y, z, h):
        """Башенный кран над стройкой."""
        c = self.s.B("yellow_concrete")
        for i in range(int(h / 3)):
            self.slab(x - .8, y - .8, x + .8, y + .8, z + 3 * i, z + 3 * i + .35, c)
        for a in (-.8, .6):
            for b in (-.8, .6):
                self.slab(x + a, y + b, x + a + .2, y + b + .2, z, z + h, c)
        self.slab(x - 1.1, y - 1.1, x + 1.1, y + 1.1, z + h, z + h + 2.2, c)
        for u in (0, 1.6):
            self.slab(x - 11, y - .2, x + 34, y + .2, z + h + 2.2 + u, z + h + 2.45 + u, c)
        for i in range(-3, 11):
            self.slab(x + i * 3.2, y - .12, x + i * 3.2 + .2, y + .12, z + h + 2.2, z + h + 4, c)
        self.slab(x - 11, y - .9, x - 7.5, y + .9, z + h - .6, z + h + 2.4, self.dark)
        self.slab(x + 24, y - .06, x + 24.12, y + .06, z + h - 15, z + h + 2.2, self.dark)
        self.lamp(x, y, z + h + 5, .4)

    def done(self):
        if self.P:
            self.s.faces(np.concatenate(self.P), np.concatenate(self.N), np.concatenate(self.U), np.concatenate(self.L), np.concatenate(self.E))


def town(s, z=-44., shift=(0, 30), box=(-79, -40, 79, 98), r1=400., seed=4):
    """Город вокруг холма: улицы уже есть (city.outer), здесь дома. Высокие стоят группами, как настоящий центр."""
    t = Town(s, (0, -1), seed, 1.5)
    g = t.g
    core = [(np.array([78, 214.]), 62, 74), (np.array([-120, 236.]), 54, 48), (np.array([206, -56.]), 66, 72), (np.array([186, 92.]), 60, 40), (np.array([-210, 20.]), 70, 44), (np.array([30, -220.]), 80, 40)]
    used = [(60, 196, 100, 236), (190, -84, 232, -44), (-60, 150, -30, 176)]
    for bx in range(-480, 520, 40):
        for by in range(-476, 524, 40):
            for i in (0, 1):
                for j in (0, 1):
                    x0, y0 = bx + 7 + 13 * i + shift[0], by + 7 + 13 * j + shift[1]
                    q = np.hypot(x0 + 6, y0 + 7)
                    if q > r1 or box[0] - 6 < x0 + 6 < box[2] + 6 and box[1] - 6 < y0 + 6 < box[3] + 6 or any(a < x0 + 6 < c and b < y0 + 6 < d for a, b, c, d in used):
                        continue
                    w, d = g.uniform(10, 12.9, 2)
                    up = sum(k * np.exp(-(np.hypot(*(np.array([x0, y0]) - c)) / r) ** 2) for c, r, k in core)
                    h = g.uniform(26, 50) + up * g.uniform(.35, 1.15) + (g.random() < .06) * 24
                    t.house(x0, y0, w, d, z, h, low=-.16 * q)
    t.empire(80, 216, z, 142, 30, 1)
    t.empire(210, -64, z, 128, 28, 7)
    t.body(-54, 154, -38, 170, z, z + 52, 2, .1), t.crane(-46, 162, z + 50, 26)
    t.sign("ОТЕЛЬ", 22, 124.5, 13.5, (0, -1), .52, (255, 60, 50), 14.)
    t.body(12, 125, 34, 137, z, 9.4, 0, .4)
    t.done()
    return t
