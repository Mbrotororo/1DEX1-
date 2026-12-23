"""Превью для YouTube: thumb.py куда.png вариант [--size 1920x1080] [--ns 1] — отдельный кадр, которого нет в фильме."""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
import eng
import figure as F
import fx
import guns
import play as P
import scenes_places as SP
import scenes_still as SS
import sc6d
import blood
import sets
from stills import cam, fog


def T4S(p, s):
    """Перенос и рост."""
    M = np.diag([s, s, s, 1.])
    M[:3, 3] = p
    return M


def tan(E, k="folder", c=(.80, .60, .36)):
    """Папка из картона, а не белая: при ярком свете превью её картинка темнее и теплее."""
    t = E.items[k][4]
    a = np.frombuffer(t.read(), "u1").reshape(t.height, t.width, 4).copy()
    m = a[..., :3].max(-1) - a[..., :3].min(-1) < 90                 # красную полосу не трогаем
    a[m, :3] = (a[m, :3] * np.array(c)).astype("u1")
    t.write(a.tobytes())


def card(so, side, off, tilt=(0., 0.), s=1., face=(0, -1., 0)):
    """Папка 667 в кулаке, номером к камере."""
    p = P.fistm(so, side)[:3, 3]
    u = np.array([tilt[0], tilt[1], 1.])
    return ("folder", SP.lay("folder", p + np.array(off, float), u, np.array(face, float), s))


ROOFS = {}                                                          # крыши башен: (x, y) → высота


def skyline(B):
    """Крыша, а за ней ночной город: по краям высокие башни, в середине низкие, чтобы была видна луна."""
    import city as C
    s = C.City((-79, -20, -30), (79, 63, 34), B, 7)
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    r = np.maximum(np.abs(X), np.abs(Y))
    s.g[(r < 14) & (Z < 0)] = s.block("polished_deepslate")
    s.mix((r < 13) & (Z < 0) & (Z > -1), (s.block("polished_deepslate", refl=1.15), 3), (s.block("gray_concrete#8a8f98", refl=.8), 2), (s.block("polished_andesite#7e848c", refl=1.3), 2), seed=4, sc=2.6, grain=.5)
    s.g[(r > 13) & (r < 14) & (Z > 0) & (Z < 1)] = s.block("polished_deepslate", "polished_andesite#8a9098")
    sets.city(s, 21, lambda x, y: y > 20 and abs(x) > .30 * y + 5, tops=(4, 13), lit=.8)
    sets.city(s, 22, lambda x, y: y > 20 and abs(x) <= .30 * y + 5, tops=(-14, -3), lit=.8)
    f = s.g > 0
    h = np.where(f.any(2), f.shape[2] - f[:, :, ::-1].argmax(2) + s.lo[2], s.lo[2])
    for x, y in ((-18, 38), (19, 38), (-27, 50), (31, 50), (-13, 44), (24, 44)):      # где пожары: самая высокая крыша рядом
        a = h[x - 5 - s.lo[0]:x + 6 - s.lo[0], y - 5 - s.lo[1]:y + 6 - s.lo[1]]
        i, j = np.argwhere(a == a.max()).mean(0)
        ROOFS[x, y] = (x - 5 + i, y - 5 + j, float(a.max()))
    return s


sets.SETS["skyline"] = skyline


def moon(E, c, R, n=17, k=5.):
    """Красная луна из пикселей: круг из светящихся кубиков, с пятнами."""
    g, o, px = np.random.default_rng(6), [], 2 * R / n
    lay = [E.B(q) for q in ("red_concrete#ff3a18", "red_concrete#ea2a12", "red_concrete#a81a0e")]
    spots = [(-3, 2, 2.6), (3, -2, 2.2), (4, 4, 1.7), (-4, -4, 1.6), (0, 6, 1.5)]
    for i in range(n):
        for j in range(n):
            x, z = i - (n - 1) / 2, j - (n - 1) / 2
            if np.hypot(x, z) > n / 2 - .1:
                continue
            d = any(np.hypot(x - a, z - b) < r_ for a, b, r_ in spots)
            M = np.diag([px, px, px, 1.])
            M[:3, 3] = np.array(c) + (x * px, 0, z * px)
            o.append(blood.box(M, lay[2 if d else int(g.random() < .4)], -k * (.45 if d else 1.), .25))
    return o


def pyre(q, e, x, y, z, s, seed=0):
    """Большой огонь на крыше дома вдали: языки, свет, столб дыма."""
    g = np.random.default_rng(seed)
    n = np.array(e, float) - (x, y, 0)
    n[2] = 0
    n /= np.linalg.norm(n)
    r = np.array([-n[1], n[0], 0])
    for i in range(6):
        m = np.eye(4)
        h = s * g.uniform(.6, 1.15)
        m[:3, 0], m[:3, 1], m[:3, 2] = n, np.array([g.uniform(-.1, .1), 0, 1.]) * h, r * (1 if i % 2 else -1) * h
        m[:3, 3] = np.array([x, y, z]) + r * (i - 2.5) * .26 * s + n * .05 * i
        q.W.append((f"flame{(i * 3 + seed) % guns.FN}", m))
    a = np.arange(16)
    p = np.stack([x + a * .16 * s + g.normal(0, .25, 16) * s, np.full(16, y) + g.normal(0, .3, 16), z + (.7 + a * .42) * s], 1)
    c = np.exp(-a / 3.)[:, None] * np.array([.75, .24, .05]) + np.array([.020, .016, .018])
    q.sm.append(np.hstack([p, ((.42 + a * .07) * s)[:, None], c, np.linspace(.55, .20, 16)[:, None], g.uniform(0, 9, (16, 1)), g.uniform(0, 6, (16, 1)), np.zeros((16, 1)), np.full((16, 1), 1.3)]))
    q.gl.append(np.array([[x, y, z + .5 * s, 1.5 * s, 0, 0, 0, 0, .55, .19, .04, 0]]))


def dex(pose, w=None, skin="dex", eyes=1., **k):
    d = dict(x=0., y=0., yaw=0., foot=0.)
    d.update(pose)
    return P.Act("std", [(0., d), (1., dict())], 0., 1., w=w, skin=skin, vest=True, blink=False, idle=0., eyes=eyes, **k)


def team():
    """1DEX1 с папкой, рядом одержимый Джони, сзади четыре крестоносца, над всеми Хозяин."""
    A = dex(dict(x=-.76, y=.0, yaw=8, hp=2, hy=4, hr=-4, cp=2, alp=24, alo=18, alt=-52, alb=72, hold=((.37, .10, .78), (.10, .42, -.90), (0, -.9, -.4)), sf=.2), "pistol")
    B = dex(dict(x=.84, y=.10, yaw=-14, hp=6, hy=4, hr=14, cp=3, hold=((.36, .26, 1.14), (.06, .20, .97), (0, 1., -.1)), alp=-6, alo=14, alb=20), "jonypistol", "jony_evil", 2.4)
    kn = lambda k, **d: P.Act(k, [(0., P.gun(k, foot=0., **d)), (1., dict())], 0., 1., w="sg_" + k, idle=0., eyes=2.2)      # noqa: E731
    K = [P.Act("mute", [(0., dict(x=-1.74, y=1.05, yaw=14, hy=-2, foot=0., hold=((.34, .30, 1.06), (-.03, .03, .99), (1, 0, 0), dict(ew=1.)), Ll=(-.30, .36, 1.16))), (1., dict())], 0., 1., w="godsword", shield=True, idle=0., eyes=2.2),
         kn("cook", x=-2.96, y=2.05, yaw=22), kn("master", x=1.80, y=1.05, yaw=-14), kn("teach", x=3.24, y=2.05, yaw=-22)]
    e = (.0, -3.0, 1.15)
    c = cam(e, (.05, 3.4, 1.84), 43, 0, 3., 3.1)

    SS.E.need("skyline")

    def f(t):
        q = P.Frame(.5, dict(SS.ROOM, name="skyline", sky="storm", emk=1., blk=1., sun=(1.5, .42, .24), skyc=(.050, .056, .086), gnd=(.030, .018, .014), fogc=(.040, .014, .016), haze=.012, fog=.006, svol=1., skyg=.55), c)
        q.add(A, B, *K)
        q.W.append(card(A.sol(.5)[0], "L", (.055, .0, .385), (.055, -.035), .92, (.05, 1., 0)))
        q.D = P.moved(F.demon(0, 0, 0, 0, dict(chest=(8, 0, 0), head=(6, 0, 6), armR=(-20, 116, 0), foreR=(-46, 0, 0), armL=(-20, -116, 0), foreL=(-46, 0, 0)), eyes=9., grip=.0), T4S((.04, 4.5, 0.), 1.2))
        q.C += q.D
        gl, li = guns.aura(K[0].sol(.5)[0]["W"][0], 1., .30)
        sc6d.blaze(q, .5, e, 1.2, [(-1.0, 3.4, 1.4), (-2.9, 3.6, 1.8), (2.9, 3.6, 1.8), (1.1, 3.3, 1.4), (-1.6, 5.4, 1.9), (1.8, 5.4, 1.9), (.1, 5.8, 1.7)])
        q.L = li[:2] + [((-1.2, 2.4, 1.0), 3.6, (4.4, 1.6, .36), .3), ((1.3, 2.4, 1.0), 3.6, (4.4, 1.6, .36), .3), ((0., 5.0, 2.2), 4.5, (5., 1.8, .40), .3), ((1.55, -.9, 1.6), 1.6, (1.1, .25, 1.7), .4), ((-.05, -1.35, 1.25), 1.7, (.75, .72, .70), .4), ((-2.3, -.9, 1.9), 2.9, (3.0, 2.7, 2.3), .5), ((2.5, -.9, 1.9), 2.9, (3.0, 2.7, 2.3), .5), ((-.7, 1.0, 2.7), 1.9, (1.0, 1.3, 2.6), .3), ((.8, 1.1, 2.7), 1.9, (1.8, .8, 2.6), .3)]
        q.sp = [dict(p=(-.2, -4.4, 2.3), d=(.02, 4.4, -.85), a=58, r=12, c=(13, 12.4, 11.8), soft=.9), dict(p=(6., 13, 11.), d=(-.45, -1, -.80), a=52, r=38, c=(60, 80, 150), soft=.8)]
        q.sm = [fog(40, (-4.5, 5.6, .4), (4.5, 8.5, 3.6), (.9, 1.9), (.42, .130, .030), .30, 8)]
        q.gl += [gl, SS.rain(1., np.array(e), 1100, k=.45), np.array([[0., 74., 24., 24., 0, 0, 0, 0, .42, .040, .012, 0]]), fx.bolt((-30., 70., 60.), (-23., 60., 12.), 1., amp=2.4, w=.13, col=(12, 15, 26), n=16, seed=4), fx.bolt((37., 70., 46.), (30., 60., 12.), 1., amp=1.7, w=.12, col=(12, 15, 26), n=16, seed=9)]
        q.db += moon(SS.E, (.6, 78., 25.), 17., k=3.2)
        for i, (x, y, z) in enumerate(ROOFS.values()):
            pyre(q, e, x, y, z, 4.2 + .05 * y, i)
        return q.out(dict(expo=1.2, con=.26, shad=(.001, .001, .004)), L=(.2, .8, .55))
    return f


def words(im, fonts, parts=(("НЕ ", (255, 46, 26)), ("ОТКРЫВАЙ!", (255, 255, 255))), at=(.030, .950), width=.80, tilt=1.6):
    """Надпись снизу слева: справа внизу YouTube ставит длительность ролика, там пусто. fonts — кириллица и знаки одного шрифта."""
    W, H = im.size
    ru = lambda ch: ch == " " or ord(ch) > 0x400                     # noqa: E731
    k = 260
    while True:                                                     # самый крупный размер, который влезает
        F_ = [ImageFont.truetype(f, k) for f in fonts]
        run = [(ch, c, F_[0 if ru(ch) else 1]) for a, c in parts for ch in a]
        if sum(f.getlength(ch) for ch, _, f in run) <= W * width:
            break
        k -= 2
    st = round(k * .085)
    x0, y = W * at[0], H * at[1]
    big = lambda m: Image.new(m, (W, H))                             # noqa: E731
    out, fill, sh = big("L"), big("RGBA"), big("L")
    x = x0
    for ch, c, f in run:
        ImageDraw.Draw(sh).text((x + k * .05, y + k * .06), ch, 255, f, "ls", stroke_width=round(st * 1.5), stroke_fill=255)
        ImageDraw.Draw(out).text((x, y), ch, 255, f, "ls", stroke_width=st, stroke_fill=255)
        ImageDraw.Draw(fill).text((x, y), ch, (*c, 255), f, "ls")
        x += f.getlength(ch)
    turn = lambda q: q.rotate(tilt, Image.BICUBIC, center=(x0, y))   # noqa: E731
    g = np.asarray(turn(sh).filter(ImageFilter.GaussianBlur(k * .20)), float)[..., None] / 255
    A_ = np.asarray(im.convert("RGB"), float)
    A_ = A_ * (1 - .60 * g) + np.array([190., 12., 8.]) * g * .36      # красное свечение за буквами
    m = np.asarray(turn(out), float)[..., None] / 255
    A_ = A_ * (1 - m) + np.array([12., 6., 8.]) * m
    B_ = np.asarray(turn(fill), float)
    m = B_[..., 3:] / 255
    return Image.fromarray(np.clip(A_ * (1 - m) + B_[..., :3] * m, 0, 255).astype("u1"))


def punch(im):
    """Чуть сочнее и резче: превью смотрят размером со спичечный коробок."""
    im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.16)).enhance(1.07)
    return im.filter(ImageFilter.UnsharpMask(1.6, 60, 2))


VAR = dict(team=team)

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out"), a.add_argument("var", nargs="+"), a.add_argument("--size", default="1920x1080"), a.add_argument("--ns", type=int, default=1), a.add_argument("--font", nargs=2)
    o = a.parse_args()
    W, H = map(int, o.size.split("x"))
    E = eng.Engine(W, H)
    SS.E = E
    tan(E)
    for v in o.var:
        f = VAR[v]()
        Image.fromarray(np.asarray(E.frame(f, [.5] * o.ns))[..., :3]).save(f"{o.out}/{v}.png")
        im = punch(Image.open(f"{o.out}/{v}.png"))
        im.save(f"{o.out}/{v}.jpg", quality=94, subsampling=0)
        if o.font:
            words(im, o.font).save(f"{o.out}/{v}_text.png")
