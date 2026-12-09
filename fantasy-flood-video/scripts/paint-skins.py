# Рисует скины друзей 64x64 (раскладка Minecraft 1.8+, обычные руки 4px).
# Скины срисованы с превью их роликов. Запуск: python3 scripts/paint-skins.py
# Готовые PNG лежат в public/dance/friends/ — их можно заменить настоящими.
import os
import random
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'dance', 'friends')


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


class Skin:
    def __init__(self, seed):
        self.im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        self.rnd = random.Random(seed)

    def px(self, x, y, c, noise=0.05):
        if c is None:
            return
        k = 1 + (self.rnd.random() * 2 - 1) * noise
        self.im.putpixel((x, y), shade(c, k))

    # Развёртка коробки w*h*d с левым верхним углом (u, v).
    # paint(face, x, y, fw, fh) -> цвет; x, y — локальные координаты грани.
    # Грани: top, bottom, right (правая сторона персонажа), front, left, back.
    def box(self, u, v, w, h, d, paint, noise=0.05):
        faces = {
            'top': (u + d, v, w, d),
            'bottom': (u + d + w, v, w, d),
            'right': (u, v + d, d, h),
            'front': (u + d, v + d, w, h),
            'left': (u + d + w, v + d, d, h),
            'back': (u + d + w + d, v + d, w, h),
        }
        for name, (fx, fy, fw, fh) in faces.items():
            for y in range(fh):
                for x in range(fw):
                    self.px(fx + x, fy + y, paint(name, x, y, fw, fh), noise)

    # части тела (базовый слой)
    def head(self, p, n=0.05):
        self.box(0, 0, 8, 8, 8, p, n)

    def hat(self, p, n=0.05):
        self.box(32, 0, 8, 8, 8, p, n)

    def body(self, p, n=0.05):
        self.box(16, 16, 8, 12, 4, p, n)

    def arm_r(self, p, n=0.05):
        self.box(40, 16, 4, 12, 4, p, n)

    def arm_l(self, p, n=0.05):
        # левая рука — зеркало правой: меняем местами боковые грани
        self.box(32, 48, 4, 12, 4, mirror(p), n)

    def leg_r(self, p, n=0.05):
        self.box(0, 16, 4, 12, 4, p, n)

    def leg_l(self, p, n=0.05):
        self.box(16, 48, 4, 12, 4, mirror(p), n)

    def arms(self, p, n=0.05):
        self.arm_r(p, n)
        self.arm_l(p, n)

    def legs(self, p, n=0.05):
        self.leg_r(p, n)
        self.leg_l(p, n)

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        self.im.save(os.path.join(OUT, name + '.png'))


def mirror(p):
    swap = {'left': 'right', 'right': 'left'}

    def q(face, x, y, fw, fh):
        f = swap.get(face, face)
        if face in ('front', 'back', 'top', 'bottom'):
            x = fw - 1 - x
        return p(f, x, y, fw, fh)
    return q


def solid(c):
    return lambda face, x, y, fw, fh: c


def grid(rows, palette):
    # лицо 8x8 из строк: символ -> цвет, '.' -> None (оставить фон)
    def get(x, y):
        ch = rows[y][x]
        return None if ch == '.' else palette[ch]
    return get


def with_face(base, face_rows, palette):
    face = grid(face_rows, palette)

    def p(f, x, y, fw, fh):
        if f == 'front':
            c = face(x, y)
            if c is not None:
                return c
        return base(f, x, y, fw, fh)
    return p


# ---------------------------------------------------------------- _3AKO_ (Zako)
def zako():
    s = Skin(1)
    skin = hexc('#eba393')
    skin_d = hexc('#d98b7b')
    beard = hexc('#1c1414')
    teeth = hexc('#f4f1ec')
    brow = hexc('#5a3324')
    eye = hexc('#20140f')

    def head_base(f, x, y, fw, fh):
        if f in ('right', 'left'):
            near = x <= 2 if f == 'left' else x >= 5
            if y >= 4 and near:
                return beard
            if y >= 5 and (x <= 4 if f == 'left' else x >= 3):
                return beard
            return skin_d if y >= 6 else skin
        if f == 'bottom':
            return beard
        return skin
    s.head(with_face(head_base, [
        '........',
        '........',
        '.bb..bb.',
        '.ke..ek.',
        '...nn...',
        'BBBBBBBB',
        'BBTTTTBB',
        'BBBBBBBB',
    ], {'b': brow, 'k': skin, 'e': eye, 'n': skin_d, 'B': beard, 'T': teeth}), 0.03)

    red = hexc('#d4546a')
    red_d = hexc('#a83a50')
    white = hexc('#f1f1f1')
    orange = hexc('#f28a1a')
    leaf = hexc('#3fa83a')

    def plaid(x, y):
        return red_d if (x % 4 == 1 or y % 4 == 2) else red

    def body(f, x, y, fw, fh):
        if f == 'front':
            if x in (2, 3, 4, 5) and y < 11:
                if (x, y) in ((4, 3),):
                    return leaf
                if x in (3, 4) and y in (4, 5):
                    return orange
                return white
            return plaid(x, y)
        if f == 'top':
            return white if 2 <= x <= 5 and y >= 1 else plaid(x, y)
        return plaid(x + 1, y)
    s.body(body)

    def arm(f, x, y, fw, fh):
        if y >= 10:
            return skin
        return plaid(x, y)
    s.arms(arm)

    pants = hexc('#e4e2de')
    boot = hexc('#8a8a8a')

    def leg(f, x, y, fw, fh):
        if f == 'bottom' or y >= 10:
            return boot
        return pants
    s.legs(leg)
    s.save('zako')


# ---------------------------------------------------------------- Нефор
def nefor():
    s = Skin(2)
    w = hexc('#f6f6f6')
    w2 = hexc('#e2e2e6')
    k = hexc('#101010')
    r = hexc('#e0403a')

    def base(f, x, y, fw, fh):
        if f == 'bottom':
            return w2
        return w2 if (f in ('left', 'right') and y == fh - 1) else w
    s.head(with_face(base, [
        '........',
        '........',
        '..k..k..',
        '..k..k..',
        '..k..k..',
        '.kkkkkk.',
        '..krrk..',
        '...rr...',
    ], {'k': k, 'r': r}), 0.02)
    s.body(base, 0.02)
    s.arms(base, 0.02)
    s.legs(base, 0.02)
    s.save('nefor')


# ---------------------------------------------------------------- BAIN
def bain():
    s = Skin(3)
    face = hexc('#131313')
    eye = hexc('#ffffff')
    h1 = hexc('#c9c9c9')
    h2 = hexc('#8d8d8d')
    h3 = hexc('#2a2a2a')

    def hair(x, y):
        v = (x * 7 + y * 3) % 5
        return [h1, h2, h3, h1, h2][v]

    def head(f, x, y, fw, fh):
        if f == 'top':
            return hair(x, y)
        if f == 'back':
            return hair(x, y) if y < 5 else face
        if f in ('left', 'right'):
            return hair(x, y) if y < 3 else face
        if f == 'front':
            if y < 2 or (y == 2 and x in (0, 1, 6, 7)):
                return hair(x, y)
        return face
    s.head(with_face(head, [
        '........',
        '........',
        '........',
        '........',
        '.ee..ee.',
        '........',
        '........',
        '........',
    ], {'e': eye}), 0.03)

    red = hexc('#c62a2e')
    red_d = hexc('#93191d')
    white = hexc('#efefef')
    teal = hexc('#3fd0cf')
    teal_d = hexc('#1e8d8f')

    def body(f, x, y, fw, fh):
        if f == 'front':
            if x in (3, 4):
                return white
            if (x, y) in ((1, 3), (6, 8)):
                return teal
            if y == 11:
                return red_d
            return red
        if f == 'back' and (x, y) in ((2, 4), (5, 7)):
            return teal
        return red_d if y == fh - 1 else red
    s.body(body)

    def arm(f, x, y, fw, fh):
        if y >= 10:
            return face
        if f in ('front', 'right', 'left', 'back') and y in (2, 3, 6, 7):
            if x in (1, 2):
                return teal if y in (2, 6) else teal_d
        return red
    s.arms(arm)

    pants = hexc('#1b1b1f')
    shoe = hexc('#2c2c2c')

    def leg(f, x, y, fw, fh):
        if y >= 10 or f == 'bottom':
            return shoe
        return pants
    s.legs(leg)
    s.save('bain')


# ---------------------------------------------------------------- Древчик
def drevchik():
    s = Skin(4)
    skin = hexc('#f4b98f')
    skin_d = hexc('#e09f74')
    hair = hexc('#d28b57')
    hair_l = hexc('#e7a86c')
    w = hexc('#ffffff')
    k = hexc('#111111')
    r = hexc('#d8323a')

    def hairc(x, y):
        return hair_l if (x + y) % 3 == 0 else hair

    def head(f, x, y, fw, fh):
        if f == 'top':
            return hairc(x, y)
        if f == 'back':
            return hairc(x, y) if y < 4 else skin_d
        if f in ('left', 'right'):
            return hairc(x, y) if y < 2 else skin
        if f == 'front' and y < 2:
            return hairc(x, y)
        return skin
    s.head(with_face(head, [
        '........',
        '........',
        '........',
        '.ww..ww.',
        '.wk..kw.',
        '..kkkk..',
        '..krrk..',
        '...kk...',
    ], {'w': w, 'k': k, 'r': r}), 0.03)

    a = hexc('#b8222c')
    b = hexc('#241416')

    def check(x, y):
        return a if ((x // 2) + (y // 2)) % 2 == 0 else b

    def body(f, x, y, fw, fh):
        return check(x, y)
    s.body(body)

    def arm(f, x, y, fw, fh):
        if y >= 10:
            return skin
        return check(x, y)
    s.arms(arm)

    pants = hexc('#1c1c22')
    sw = hexc('#f2f2f2')
    sr = hexc('#d8323a')

    def leg(f, x, y, fw, fh):
        if y == 11 or f == 'bottom':
            return sr
        if y == 10:
            return sw
        return pants
    s.legs(leg)
    s.save('drevchik')


# ---------------------------------------------------------------- Васаби
def vasabi():
    s = Skin(5)
    k = hexc('#141416')
    k2 = hexc('#1f1f24')
    w = hexc('#ffffff')
    p = hexc('#e2559c')
    p2 = hexc('#c23d80')
    e = hexc('#0b0b0b')

    def base(f, x, y, fw, fh):
        return k2 if (f == 'top' or y == 0) else k
    s.head(with_face(base, [
        '........',
        '.ww..ww.',
        '.we..ew.',
        '........',
        '.wwwwww.',
        '.pppppp.',
        '..pPPp..',
        '........',
    ], {'w': w, 'e': e, 'p': p, 'P': p2}), 0.02)
    s.body(base, 0.03)
    s.arms(base, 0.03)
    s.legs(base, 0.03)
    s.save('vasabi')


# ---------------------------------------------------------------- Дедлонели (крипер)
def deadlonely():
    s = Skin(6)
    greens = [hexc(c) for c in ('#5cb85a', '#4aa448', '#78d06f', '#3b8d38', '#9ae491', '#c4f0bc', '#64c45e')]
    k = hexc('#0d0d0d')
    rnd = random.Random(66)

    def g(*_):
        r = rnd.random()
        if r < 0.38:
            return greens[0]
        if r < 0.58:
            return greens[1]
        if r < 0.74:
            return greens[2]
        if r < 0.84:
            return greens[3]
        if r < 0.93:
            return greens[4]
        if r < 0.97:
            return greens[5]
        return greens[6]

    def base(f, x, y, fw, fh):
        return g()
    s.head(with_face(base, [
        '........',
        '........',
        '.kk..kk.',
        '.kk..kk.',
        '...kk...',
        '..kkkk..',
        '..kkkk..',
        '..k..k..',
    ], {'k': k}), 0.0)
    s.body(base, 0.0)
    s.arms(base, 0.0)
    s.legs(base, 0.0)
    s.save('deadlonely')


# ---------------------------------------------------------------- Bloodu455
def bloodu():
    s = Skin(7)
    b = hexc('#2f8fe2')
    b_d = hexc('#1f62b2')
    b_l = hexc('#86cdf4')
    navy = hexc('#0d1a3c')
    hi = hexc('#cfe8ff')
    nose = hexc('#16336e')

    def head(f, x, y, fw, fh):
        if f == 'front' and 2 <= x <= 5 and y <= 1:
            return b_l
        if f == 'bottom':
            return b_d
        return b
    s.head(with_face(head, [
        '........',
        '........',
        '........',
        '.nn..nn.',
        '.hn..nh.',
        '...NN...',
        '..llll..',
        '..dddd..',
    ], {'n': navy, 'h': hi, 'N': nose, 'l': b_l, 'd': b_d}), 0.03)

    def body(f, x, y, fw, fh):
        if f == 'front' and 2 <= x <= 5 and 1 <= y <= 9:
            return b_l
        return b
    s.body(body)

    def arm(f, x, y, fw, fh):
        return b_d if y >= 10 else b
    s.arms(arm)

    def leg(f, x, y, fw, fh):
        return b_d if y >= 10 or f == 'bottom' else b
    s.legs(leg)
    s.save('bloodu455')


# ---------------------------------------------------------------- SMYRF
def smyrf():
    s = Skin(8)
    b = hexc('#3d9fe6')
    b_d = hexc('#2b7cc0')
    w = hexc('#f4f4f4')
    w_d = hexc('#d6d6dc')
    k = hexc('#101018')

    def head(f, x, y, fw, fh):
        if f == 'top':
            return w if (x + y) % 4 else w_d
        if f == 'back':
            return w if y < 5 else b
        if f in ('left', 'right'):
            return w if y < 3 else b
        if f == 'front' and y < 2:
            return w if (x % 3) else w_d
        return b
    s.head(with_face(head, [
        '........',
        '........',
        '........',
        '..k..k..',
        '..k..k..',
        '...dd...',
        '........',
        '...dd...',
    ], {'k': k, 'd': b_d}), 0.03)

    # белая шапка — внешний слой: объёмная «шапочка» сверху
    def hat(f, x, y, fw, fh):
        if f == 'top':
            return w if (x * 3 + y) % 5 else w_d
        if f in ('front',):
            return w if y < 2 else None
        if f in ('left', 'right'):
            return w if y < 3 else None
        if f == 'back':
            return w if y < 4 else None
        return None
    s.hat(hat, 0.04)

    def body(f, x, y, fw, fh):
        return b
    s.body(body)

    def arm(f, x, y, fw, fh):
        return b_d if y >= 11 else b
    s.arms(arm)

    def leg(f, x, y, fw, fh):
        if f == 'bottom' or y >= 11:
            return w_d
        return w
    s.legs(leg, 0.03)
    s.save('smyrf')


for fn in (zako, nefor, bain, drevchik, vasabi, deadlonely, bloodu, smyrf):
    fn()
print('ok', sorted(os.listdir(OUT)))
