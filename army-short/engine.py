"""Рендер ролика: OpenGL без видеокарты (Mesa llvmpipe), 1080p.

Кадр = среднее нескольких подкадров со сдвигом времени и луча на доли пикселя:
сглаживание, смаз движения и мягкие тени получаются настоящими.
"""
import os
import numpy as np
import moderngl
from PIL import Image
import assets
import shaders as G
from assets import PX, MC

CACHE = os.environ.get("ARMY_CACHE", "/tmp/army_cache")
os.makedirs(CACHE, exist_ok=True)
F4 = "f4"


def look_at(eye, tgt, roll=0.0):
    e, c = np.array(eye, float), np.array(tgt, float)
    f = c - e
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    a = np.radians(roll)
    r, u = r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, -f
    m[:3, 3] = -m[:3, :3] @ e
    return m


def persp(vfov, asp, n=.06, f=1600.):
    k = 1 / np.tan(np.radians(vfov) / 2)
    m = np.zeros((4, 4))
    m[0, 0], m[1, 1] = k / asp, k
    m[2, 2], m[2, 3], m[3, 2] = -(f + n) / (f - n), -2 * f * n / (f - n), -1
    return m


def _noise3(n=96, seed=3):
    """Бесшовный 3D-шум (Перлин + Ворли), 0..1, выровнен по гистограмме."""
    p = os.path.join(CACHE, f"n3_{n}.npy")
    if os.path.exists(p):
        return np.load(p)
    rng = np.random.default_rng(seed)
    g = np.stack(np.meshgrid(*[np.arange(n) / n] * 3, indexing="ij"), -1).astype("f4")

    def perlin(per):
        gr = rng.normal(size=(per, per, per, 3)).astype("f4")
        gr /= np.linalg.norm(gr, axis=-1, keepdims=True)
        q = g * per
        i = np.floor(q).astype(int)
        f = q - i
        w = f * f * f * (f * (f * 6 - 15) + 10)
        o = 0
        for c in np.ndindex(2, 2, 2):
            k = [(i[..., a] + c[a]) % per for a in range(3)]
            d = (gr[k[0], k[1], k[2]] * (f - np.array(c, "f4"))).sum(-1)
            o = o + d * np.prod([w[..., a] if c[a] else 1 - w[..., a] for a in range(3)], axis=0)
        return o

    def worley(per):
        pt = rng.random((per, per, per, 3)).astype("f4")
        q = g * per
        i = np.floor(q).astype(int)
        best = np.full(g.shape[:3], 9., "f4")
        for c in np.ndindex(3, 3, 3):
            j = i + np.array(c) - 1
            d = pt[j[..., 0] % per, j[..., 1] % per, j[..., 2] % per] + j - q
            best = np.minimum(best, (d * d).sum(-1))
        return 1 - np.sqrt(best)
    v = perlin(4) + .5 * perlin(8) + .25 * perlin(16)
    v = v / v.std() + .8 * (worley(6) - .5) / .2 + .4 * (worley(12) - .5) / .2
    r = v.ravel().argsort().argsort().reshape(v.shape) / v.size
    r = (.5 + .5 * np.sign(r - .5) * np.abs(2 * r - 1) ** 1.25).astype("f4")
    np.save(p, r)
    return r


def _hills(seed=5):
    """Далёкие холмы из блоков с рощами (в тумане у горизонта)."""
    rng = np.random.default_rng(seed)
    C, N = 5, 260
    xs = (np.arange(N) - N / 2) * C

    def vn(sc, sd):
        r = np.random.default_rng(sd).random((64, 64))
        a, b = np.meshgrid(xs / sc % 64, xs / sc % 64, indexing="ij")
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        f, h = a - i, b - j
        f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
        i, j = i % 64, j % 64
        return (r[i, j] * (1 - f) * (1 - h) + r[(i + 1) % 64, j] * f * (1 - h)
                + r[i, (j + 1) % 64] * (1 - f) * h + r[(i + 1) % 64, (j + 1) % 64] * f * h)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    R = np.hypot(X, Y)
    k = np.clip((R - 235) / 190, 0, 1)
    H = np.round(k * k * (3 - 2 * k) * (6 + 62 * (vn(150, 1) * .65 + vn(60, 2) * .35) ** 1.6)).astype(float) - 1
    wood = (vn(70, 3) * .7 + vn(26, 4) * .3 > .54) & (H > 1)
    tree = wood & (rng.random(H.shape) < .55)
    out = []

    def quads(P, n, c):
        """P: M×4×3, n: 3, c: M×3."""
        t = P[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
        cc = np.repeat(c, 6, 0)
        out.append(np.hstack([t, np.broadcast_to(np.array(n, float), t.shape), cc]))
    v = .86 + .22 * rng.random(H.shape)
    top = np.stack([.36 * v, .43 * v, .21 * v], -1)
    top[wood] *= .72
    m = R < 640
    i, j = np.nonzero(m)
    x, y, h = xs[i], xs[j], H[i, j]
    z = np.stack([np.stack([x + a * C, y + b * C, h], -1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1)
    quads(z, (0, 0, 1), top[i, j])
    for di, dj, e in ((1, 0, ((1, 0), (1, 1))), (-1, 0, ((0, 1), (0, 0))), (0, 1, ((1, 1), (0, 1))), (0, -1, ((0, 0), (1, 0)))):
        nb = H[(i + di) % N, (j + dj) % N]
        s = h > nb
        a, b = e
        P = np.stack([np.stack([x + p[0] * C, y + p[1] * C, zz], -1) for p, zz in ((a, nb), (b, nb), (b, h), (a, h))], 1)[s]
        quads(P, (di, dj, 0), top[i, j][s] * .8 + .05)
    ti, tj = np.nonzero(tree & m)
    for (w, z0, z1, sh) in ((3.6, 1.5, 7.5, .8), (2.4, 7.5, 9.5, 1.0)):
        cx, cy = xs[ti] + C / 2 + rng.uniform(-1, 1, len(ti)), xs[tj] + C / 2 + rng.uniform(-1, 1, len(ti))
        hh = H[ti, tj]
        q = .8 + .4 * rng.random(len(ti))
        col = np.stack([.17 * q, .235 * q, .13 * q], -1) * sh
        for n, cs in (((0, 0, 1), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))),
                      ((1, 0, 0), ((1, -1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1))), ((-1, 0, 0), ((-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (-1, 1, 1))),
                      ((0, 1, 0), ((1, 1, 0), (-1, 1, 0), (-1, 1, 1), (1, 1, 1))), ((0, -1, 0), ((-1, -1, 0), (1, -1, 0), (1, -1, 1), (-1, -1, 1)))):
            P = np.stack([np.stack([cx + c[0] * w, cy + c[1] * w, hh + (z1 if c[2] else z0)], -1) for c in cs], 1)
            quads(P, n, col)
    v = np.vstack(out).astype(F4)
    # секторы по азимуту — для отсечения
    c = v.reshape(-1, 6, 9)
    az = ((np.arctan2(c[:, 0, 0], c[:, 0, 1]) / (2 * np.pi) + .5) * 24).astype(int) % 24
    o = np.argsort(az, kind="stable")
    st = np.searchsorted(az[o], np.arange(25))
    return c[o].reshape(-1, 9), st


class Engine:
    def __init__(self, W=1920, H=1080):
        self.W, self.H = W, H
        self.ctx = c = moderngl.create_standalone_context(backend="egl", require=450)
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)      # noqa: E731
        self.pchar, self.pchar_s = P(G.CHAR_VS, G.CHAR_FS), P(G.CHAR_VS, G.DEPTH_FS)
        self.pitem, self.pitem_s = P(G.ITEM_VS, G.ITEM_FS), P(G.ITEM_VS, G.ITEM_SH_FS)
        self.pflag, self.pflag_s = P(G.FLAG_VS, G.FLAG_FS), P(G.FLAG_VS, G.DEPTH_FS)
        self.pwheat, self.pwheat_s = P(G.WHEAT_VS, G.WHEAT_FS), P(G.WHEAT_VS, G.WHEAT_SH_FS)
        self.pgr, self.phill = P(G.GROUND_VS, G.GROUND_FS), P(G.HILL_VS, G.HILL_FS)
        self.ppart, self.psplat = P(G.PART_VS, G.PART_FS), P(G.SPLAT_VS, G.SPLAT_FS)
        self.plight, self.pdown, self.pup = P(G.FULL, G.LIGHT), P(G.FULL, G.DOWN), P(G.FULL, G.UP)
        self.pdof, self.ppost, self.psky = P(G.FULL, G.DOF), P(G.FULL, G.POST), P(G.FULL, G.SKY)
        self.full = {p: c.vertex_array(p, []) for p in (self.plight, self.pdown, self.pup, self.pdof, self.ppost, self.psky)}
        self._textures()
        self._meshes()
        self._targets()

    # ---------------------------------------------------------------- ресурсы
    def _arr(self, a, comp=4, mip=True):
        n, h, w = a.shape[:3]
        t = self.ctx.texture_array((w, h, n), comp, a.tobytes())
        if mip:
            t.build_mipmaps(max_level=3)
        t.filter = (moderngl.NEAREST_MIPMAP_LINEAR if mip else moderngl.NEAREST, moderngl.NEAREST)
        t.repeat_x = t.repeat_y = False
        return t

    def _tex(self, a, mip=True, lin=False, lv=4):
        t = self.ctx.texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes())
        if mip:
            t.build_mipmaps(max_level=lv)
        t.filter = ((moderngl.LINEAR_MIPMAP_LINEAR if lin else moderngl.NEAREST_MIPMAP_LINEAR) if mip else moderngl.NEAREST,
                    moderngl.LINEAR if lin else moderngl.NEAREST)
        return t

    def _textures(self):
        sk, self.skin_id = assets.skins()
        self.SK = self._arr(sk)
        ar, mk = assets.armors()
        self.AR, self.MK = self._arr(ar), self._arr(mk[..., None], 1)
        w7, w6 = (assets.bleed(assets.load("11_blocks", f"wheat_stage{k}.png")) for k in (7, 6))
        self.T7, self.T6 = self._tex(w7), self._tex(w6)
        for t in (self.T7, self.T6):
            t.repeat_x = t.repeat_y = False
        self.TF = self._tex(assets.load("11_blocks", "farmland_moist.png"))
        self.TD = self._tex(assets.load("11_blocks", "dirt.png"))
        self.GL = self._tex(assets.load("07_enchant_glint", "enchanted_glint_item.png"), lin=True)
        self.WT = {}
        n = _noise3()
        self.N3 = self.ctx.texture3d(n.shape, 1, n.astype("f2").tobytes(), dtype="f2")
        self.N3.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.FL = self._arr(assets.banners(), mip=True)

    def _meshes(self):
        c = self.ctx
        v, self.rng = assets.body_mesh()
        # атрибуты: pos nrm uv | A B w | bi bw | kind
        vb = c.buffer(v.tobytes())
        lay = (vb, "3f 3f 2f 3f 2f 1f", "p", "n", "uv", "sk", "bd", "kind")
        self.vchar = c.vertex_array(self.pchar, [lay])
        self.vchar_s = c.vertex_array(self.pchar_s, [(vb, "3f 12x 8x 3f 2f 4x", "p", "sk", "bd")])
        self.inst = c.texture((23, 1024), 4, dtype="f4")
        self.inst.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.items = {}
        for k in assets.WEAPONS:
            v, im = assets.weapon_mesh(k)
            b, ib = c.buffer(v.tobytes()), c.buffer(reserve=600 * 52)
            self.WT[k] = self._tex(im, mip=False)
            self.items[k] = (c.vertex_array(self.pitem, [(b, "3f 3f 2f", "p", "n", "uv"), (ib, "4f 4f 4f 1f/i", "r0", "r1", "r2", "gl")]),
                             c.vertex_array(self.pitem_s, [(b, "3f 12x 2f", "p", "uv"), (ib, "4f 4f 4f 4x/i", "r0", "r1", "r2")]), ib, len(v))
        v = assets.flag_mesh()
        b, self.fib = c.buffer(v.tobytes()), c.buffer(reserve=128 * 48)
        self.nflag = len(v)
        self.vflag = c.vertex_array(self.pflag, [(b, "3f 3f 2f 1f", "p", "n", "uv", "cl"), (self.fib, "4f 4f 4f/i", "a", "b", "c")])
        self.vflag_s = c.vertex_array(self.pflag_s, [(b, "3f 12x 8x 1f", "p", "cl"), (self.fib, "4f 4f 4f/i", "a", "b", "c")])
        # пшеница: 4 плоскости «решёткой», как в игре; вблизи — 4 ряда вершин для изгиба
        self.vwheat = {}
        self.wib = c.buffer(reserve=8 * 200000)
        for lod, nz in (("hi", 4), ("lo", 1)):
            q = []
            zs = np.linspace(0, 1, nz + 1)
            for o in (.25, .75):
                for ax in (0, 1):
                    for z0, z1 in zip(zs[:-1], zs[1:]):
                        for (s, z) in ((0, z0), (1, z0), (1, z1), (0, z0), (1, z1), (0, z1)):
                            q.append((*((o, s) if ax else (s, o)), z, s, 1 - z))
            q = np.array(q, F4)
            b = c.buffer(q.tobytes())
            self.vwheat[lod] = (c.vertex_array(self.pwheat, [(b, "3f 2f", "p", "uv"), (self.wib, "2f/i", "o")]),
                                c.vertex_array(self.pwheat_s, [(b, "3f 2f", "p", "uv"), (self.wib, "2f/i", "o")]), len(q))
        self.CH = 8
        gx, gy = np.meshgrid(np.arange(-26, 26), np.arange(-26, 26), indexing="ij")
        self.chunks = np.stack([gx.ravel(), gy.ravel()], -1) * self.CH
        a, b = np.meshgrid(np.arange(self.CH), np.arange(self.CH), indexing="ij")
        self.cell = np.stack([a.ravel(), b.ravel()], -1).astype(F4)
        g = 2600.
        q = np.array([(-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, -g, 0), (g, g, 0), (-g, g, 0)], F4)
        self.gb, self.gb2 = c.buffer((q + np.array([0, 0, -.004], F4)).astype(F4).tobytes()), None
        self.vgr = c.vertex_array(self.pgr, [(self.gb, "3f", "p")])
        # дальняя «шуба» поля — кольца, чтобы хватало точности
        R = np.array([60, 120, 200, 300, 420])
        an = np.linspace(0, 2 * np.pi, 49)
        q = []
        for r0, r1 in zip(R[:-1], R[1:]):
            for a0, a1 in zip(an[:-1], an[1:]):
                P = [(r * np.sin(t), r * np.cos(t), .80) for r, t in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
                q += [P[i] for i in (0, 1, 2, 0, 2, 3)]
        self.vfar = c.vertex_array(self.pgr, [(c.buffer(np.array(q, F4).tobytes()), "3f", "p")])
        h, self.hs = _hills()
        self.vhill = c.vertex_array(self.phill, [(c.buffer(h.tobytes()), "3f 3f 3f", "p", "n", "c")])
        q = np.array([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, -.5), (.5, .5), (-.5, .5)], F4)
        qb = c.buffer(q.tobytes())
        self.pib, self.sib = c.buffer(reserve=32 * 60000), c.buffer(reserve=32 * 40000)
        self.vpart = c.vertex_array(self.ppart, [(qb, "2f", "q"), (self.pib, "4f 4f/i", "a", "b")])
        self.vsplat = c.vertex_array(self.psplat, [(qb, "2f", "q"), (self.sib, "4f 4f/i", "a", "b")])

    def _targets(self):
        c, W, H = self.ctx, self.W, self.H
        self.g0, self.g1 = c.texture((W, H), 4), c.texture((W, H), 4, dtype="f2")
        self.gd = c.depth_texture((W, H))
        self.gd.compare_func = ""
        self.gfb = c.framebuffer([self.g0, self.g1], self.gd)
        self.acc = c.texture((W, H), 4, dtype="f4")
        for q in (self.g0, self.g1, self.gd, self.acc):
            q.repeat_x = q.repeat_y = False
        self.afb = c.framebuffer([self.acc])
        self.dof = c.texture((W, H), 4, dtype="f4")
        self.dof.repeat_x = self.dof.repeat_y = False
        self.dfb = c.framebuffer([self.dof])
        self.SH = 2048
        self.sd = [c.depth_texture((self.SH, self.SH)) for _ in range(2)]
        for s in self.sd:
            s.compare_func = "<="
            s.repeat_x = s.repeat_y = False
        self.sfb = [c.framebuffer([], s) for s in self.sd]
        self.TR = c.texture((1024, 1024), 4, dtype="f2")
        self.TR.repeat_x = self.TR.repeat_y = False
        self.tfb = c.framebuffer([self.TR])
        self.mips = []
        w, h = W, H
        for _ in range(7):
            w, h = max(w // 2, 2), max(h // 2, 2)
            t = c.texture((w, h), 4, dtype="f2")
            t.repeat_x = t.repeat_y = False
            self.mips.append((t, c.framebuffer([t])))
        self.out = c.texture((W, H), 3)
        self.ofb = c.framebuffer([self.out])

    # ------------------------------------------------------------------- небо
    def sky(self, elev, seed=.0, size=(4096, 1024)):
        p = os.path.join(CACHE, f"sky_{elev:.1f}_{seed:.2f}_{hash_src(G.SKY)}.npy")
        if not os.path.exists(p):
            c = self.ctx
            c.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
            t = c.texture(size, 4, dtype="f4")
            fb = c.framebuffer([t])
            fb.use()
            pr = self.psky
            self.N3.use(0)
            sset(pr, N3=0, elev=np.radians(elev), seed=seed)
            n = 16
            for i in range(n):
                fb.viewport = (i * size[0] // n, 0, size[0] // n, size[1])
                sset(pr, uvo=(i / n, 0), uvs=(1 / n, 1))
                self.full[pr].render(vertices=3)
                c.finish()
            np.save(p, np.frombuffer(t.read(), F4).reshape(size[1], size[0], 4)[..., :3].astype("f2"))
            t.release()
        a = np.load(p)
        t = self.ctx.texture((a.shape[1], a.shape[0]), 3, a.tobytes(), dtype="f2")
        t.build_mipmaps(max_level=7)
        t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        t.repeat_y = False
        self.pano = t
        return a

    # -------------------------------------------------------------- рисование
    def _bind(self, *ts):
        for i, t in enumerate(ts):
            t.use(i)

    def upload(self, fr):
        """fr: dict персонажей и частиц подкадра (см. film.py)."""
        sol = fr["sol"]
        n = len(sol["M"])
        d = np.zeros((n, 23, 4), F4)
        d[:, :21] = sol["M"][:, :, :3, :].reshape(n, 21, 4)
        d[:, 21] = sol["bend"]
        d[:, 22] = fr["tex"]
        self.inst.write(d.tobytes(), viewport=(0, 0, 23, n))
        self.n = n
        self.nh = fr["nh"]                          # первые nh — герои (без брони), дальше армия
        self.wcount = {}
        W = sol["W"][:, :3, :].reshape(n, 12)
        for k, idx in fr["weapons"].items():
            if len(idx) == 0:
                continue
            q = np.hstack([W[idx], fr["glint"][idx][:, None]]).astype(F4)
            self.items[k][2].write(q.tobytes())
            self.wcount[k] = len(idx)
        self.nf = len(fr["flags"])
        if self.nf:
            self.fib.write(fr["flags"].astype(F4).tobytes())
        self.np = len(fr["parts"])
        if self.np:
            self.pib.write(fr["parts"].astype(F4).tobytes())

    def draw_chars(self, prog_v, shadow=False):
        r = self.rng
        P = self.pchar_s if shadow else self.pchar
        v = self.vchar_s if shadow else self.vchar
        P["base"] = 0
        b0, bn = r["base"]
        v.render(vertices=bn, first=b0, instances=self.n)
        if not shadow:
            if self.nh:
                v.render(vertices=r["over"][1], first=r["over"][0], instances=self.nh)
            if self.n > self.nh:
                P["base"] = self.nh
                v.render(vertices=r["armor"][1], first=r["armor"][0], instances=self.n - self.nh)

    def shadow_cam(self, center, rad, L, depth=260):
        c = np.array(center, float)
        L = np.array(L, float)
        r = np.cross((0, 0, 1.0), L)
        r /= np.linalg.norm(r)
        u = np.cross(L, r)
        t = 2 * rad / self.SH                       # привязка к текселю — тени не «ползут»
        a, b = np.round(np.dot(c, r) / t) * t, np.round(np.dot(c, u) / t) * t
        m = np.eye(4)
        m[0, :3], m[1, :3], m[2, :3] = r / rad, u / rad, -L / depth
        m[0, 3], m[1, 3], m[2, 3] = -a / rad, -b / rad, np.dot(c, L) / depth
        return m, 2 * rad / self.SH * self.SH       # матрица, размах в метрах

    def wheat_visible(self, VP, eye, far=150., near=26.):
        c = self.chunks + self.CH / 2
        p = np.hstack([c, np.full((len(c), 1), .4), np.ones((len(c), 1))])
        q = p @ VP.T
        w = q[:, 3]
        r = 7.5
        k = np.abs(VP[0, :3]).max() + .001
        s = np.linalg.norm(VP[0, :3]), np.linalg.norm(VP[1, :3])
        d = np.hypot(*(c - np.array(eye[:2])).T)
        ok = (w > -r) & (np.abs(q[:, 0]) < np.maximum(w, 0) + r * s[0] + r) & (np.abs(q[:, 1]) < np.maximum(w, 0) + r * s[1] + r) & (d < far + r)
        del k
        o = np.nonzero(ok)[0]
        o = o[np.argsort(d[o])]
        hi = self.chunks[o[d[o] < near]]
        lo = self.chunks[o[d[o] >= near]]
        f = lambda a: (a[:, None, :] + self.cell[None]).reshape(-1, 2).astype(F4)     # noqa: E731
        return f(hi), f(lo)

    def frame(self, shot, times, out=True):
        """Один кадр: times — времена подкадров. shot(t) → dict состояния."""
        c = self.ctx
        N = len(times)
        mid = shot(times[N // 2])
        S = mid["set"]
        L = mid["L"]
        cam = mid["cam"]
        eye = np.array(cam["eye"], float)
        fwd = np.array(cam["tgt"], float) - eye
        fwd /= np.linalg.norm(fwd)
        asp = self.W / self.H
        VPm = persp(cam["fov"], asp) @ look_at(eye, cam["tgt"], cam.get("roll", 0))
        # --- примятость и пыль: раз в кадр
        TRr = tuple(map(float, S["area"]))           # x0, y0, ширина, высота
        sp = (mid["splats"]() if callable(mid["splats"]) else mid["splats"]).astype(F4)
        self.tfb.use()
        self.tfb.clear()
        c.disable(moderngl.DEPTH_TEST)
        c.enable(moderngl.BLEND)
        c.blend_func = moderngl.ONE, moderngl.ONE
        if len(sp):
            self.sib.write(sp.tobytes())
            self.psplat["trR"] = TRr
            self.vsplat.render(vertices=6, instances=len(sp))
        c.disable(moderngl.BLEND)
        self.TR.build_mipmaps(max_level=2)
        self.TR.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        # --- тени: раз в кадр (на середину выдержки)
        self.upload(mid)
        c.enable(moderngl.DEPTH_TEST)
        g2 = np.array([fwd[0], fwd[1], 0])
        g2 /= np.linalg.norm(g2) + 1e-9
        focus = cam.get("focus", 10.)
        r0 = S.get("sh0", 16.)
        c0 = eye * np.array([1, 1, 0]) + g2 * min(focus, r0 * .8) + (0, 0, 1.)
        c1 = np.array(S.get("shc", eye * np.array([1, 1, 0]) + g2 * 55), float)
        r1 = S.get("sh1", 85.)
        SV = [self.shadow_cam(c0, r0, L)[0], self.shadow_cam(c1, r1, L)[0]]
        hi, lo = self.wheat_visible(VPm, eye)
        near = np.stack(np.meshgrid(np.arange(np.floor(c0[0] - r0 - 1), c0[0] + r0 + 1),
                                    np.arange(np.floor(c0[1] - r0 - 6), c0[1] + r0 + 6), indexing="ij"), -1).reshape(-1, 2).astype(F4)
        w_set = dict(trR=TRr, wind=S.get("wind", 1.0))
        for i in (0, 1):
            self.sfb[i].use()
            self.sfb[i].clear(depth=1.0)
            VP = mat(SV[i])
            self.inst.use(0)
            sset(self.pchar_s, INST=0, VP=VP)
            self.draw_chars(None, shadow=True)
            for k, n in self.wcount.items():
                self.WT[k].use(0)
                sset(self.pitem_s, T=0, VP=VP)
                self.items[k][1].render(vertices=self.items[k][3], instances=n)
            if self.nf:
                sset(self.pflag_s, VP=VP, t=mid["t"], wd=S["wd"])
                self.vflag_s.render(vertices=self.nflag, instances=self.nf)
            if i == 0 and S.get("shwheat", True):
                self.wib.write(near.tobytes())
                self._bind(self.T7, self.TR)
                sset(self.pwheat_s, T=0, TR=1, VP=VP, t=mid["t"], **w_set)
                self.vwheat["lo"][1].render(vertices=self.vwheat["lo"][2], instances=len(near))
        both = np.vstack([hi, lo])
        self.wib.write(both.tobytes())
        lo_off = len(hi)
        # --- подкадры
        self.afb.use()
        self.afb.clear()
        rng = np.random.default_rng(int(times[0] * 1e4) % (2 ** 31))
        th = rng.random()
        for s, t in enumerate(times):
            fr = shot(t) if N > 1 else mid
            cam = fr["cam"]
            eye = np.array(cam["eye"], float)
            jx, jy = ((s + .5) / N - .5, ((s * .61803399 + th) % 1) - .5)
            V = look_at(eye, cam["tgt"], cam.get("roll", 0))
            Pm = persp(cam["fov"], asp)
            Pm[0, 2] += 2 * jx * 1.15 / self.W
            Pm[1, 2] += 2 * jy * 1.15 / self.H
            VPn = Pm @ V
            VP = mat(VPn)
            self.upload(fr)
            self.gfb.use()
            self.gfb.clear(0, 0, 0, 0, depth=1.0)
            c.enable(moderngl.DEPTH_TEST)
            e = tuple(eye)
            self._bind(self.inst, self.SK, self.AR, self.MK)
            sset(self.pchar, INST=0, SK=1, AR=2, MK=3, VP=VP, eye=e)
            self.draw_chars(None)
            for k, n in self.wcount.items():
                self._bind(self.WT[k], self.GL)
                sset(self.pitem, T=0, G=1, VP=VP, eye=e, t=fr["t"])
                self.items[k][0].render(vertices=self.items[k][3], instances=n)
            if self.nf:
                self.FL.use(0)
                sset(self.pflag, T=0, VP=VP, t=fr["t"], wd=S["wd"], eye=e)
                self.vflag.render(vertices=self.nflag, instances=self.nf)
            if self.np:
                R, U = V[0, :3], V[1, :3]
                self._bind(self.T7, self.TD)
                sset(self.ppart, T=0, D=1, VP=VP, R=tuple(R), U=tuple(U))
                self.vpart.render(vertices=6, instances=self.np)
            if fr["set"].get("wheat", True):
                self._bind(self.T7, self.T6, self.TR)
                sset(self.pwheat, T=0, T2=1, TR=2, VP=VP, t=fr["t"], **w_set)
                a, _, nv = self.vwheat["hi"]
                if len(hi):
                    a.render(vertices=nv, instances=len(hi))
                a, _, nv = self.vwheat["lo"]
                if len(lo):
                    c_draw_offset(c, a, nv, len(lo), lo_off)
            self.TF.use(0)
            sset(self.pgr, T=0, VP=VP, far=0, eye=e, t=fr["t"])
            self.vgr.render()
            self.pgr["far"] = 1
            self.vfar.render()
            sset(self.phill, VP=VP)
            fz = np.arctan2(cam["tgt"][0] - eye[0], cam["tgt"][1] - eye[1])
            half = np.arctan(np.tan(np.radians(cam["fov"]) / 2) * asp) + .25
            for i in range(24):
                a0 = ((i + .5) / 24 - .5) * 2 * np.pi
                if abs((a0 - fz + np.pi) % (2 * np.pi) - np.pi) < half + np.pi / 24 or abs(fwd[2]) > .6:
                    k0, k1 = self.hs[i] * 6, self.hs[i + 1] * 6
                    if k1 > k0:
                        self.vhill.render(vertices=int(k1 - k0), first=int(k0))
            # свет
            self.afb.use()
            c.disable(moderngl.DEPTH_TEST)
            c.enable(moderngl.BLEND)
            c.blend_func = moderngl.ONE, moderngl.ONE
            self._bind(self.g0, self.g1, self.gd, self.pano, self.TR, self.sd[0], self.sd[1], self.N3)
            q = 1.0
            sset(self.plight, A=0, B=1, D=2, PANO=3, TR=4, S0=5, S1=6, N3=7, IVP=mat(np.linalg.inv(VPn)), SV0=mat(SV[0]), SV1=mat(SV[1]),
                 eye=e, L=tuple(L), sunC=tuple(np.array(S["sun"]) * q), skyC=S["sky"], gndC=S["gnd"], dustC=S["dust"], trR=TRr,
                 res=(self.W, self.H), k=float(s + int(times[0] * 60) * 7 % 97), t=fr["t"], haze=S["haze"], sunYaw=S["sunyaw"],
                 dustK=S["dustk"], skyG=S.get("skyg", 1.0), fogD=S["fog"], texel0=2 * r0, texel1=2 * r1, steps=S.get("steps", 7))
            self.full[self.plight].render(vertices=3)
            c.disable(moderngl.BLEND)
        # --- нормировка + пост
        return self.post(mid, N, VPm)

    def post(self, fr, N, VP):
        c, S = self.ctx, fr["set"]
        c.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        # среднее (делим в шейдере DOF: focus/ap = 0 — просто копия)
        a = np.frombuffer(self.acc.read(), F4) / N
        self.acc.write(a.astype(F4).tobytes())
        src = self.acc
        cam = fr["cam"]
        if cam.get("ap", 0) > 0:
            self.dfb.use()
            self.acc.use(0)
            sset(self.pdof, T=0, res=(self.W, self.H), focus=float(cam["focus"]), ap=float(cam["ap"] * self.H / 1080), mx=float(cam.get("mx", 14) * self.H / 1080))
            self.full[self.pdof].render(vertices=3)
            src = self.dof
        src.filter = (moderngl.LINEAR, moderngl.LINEAR)
        prev = src
        for i, (t, fb) in enumerate(self.mips):
            fb.use()
            prev.use(0)
            sset(self.pdown, T=0, px=(1 / prev.width, 1 / prev.height), pre=1.0 if i == 0 else 0.0)
            self.full[self.pdown].render(vertices=3)
            prev = t
        c.enable(moderngl.BLEND)
        c.blend_func = moderngl.ONE, moderngl.ONE
        for i in range(len(self.mips) - 1, 0, -1):
            self.mips[i - 1][1].use()
            self.mips[i][0].use(0)
            sset(self.pup, T=0, px=(1 / self.mips[i][0].width, 1 / self.mips[i][0].height))
            self.full[self.pup].render(vertices=3)
        c.disable(moderngl.BLEND)
        self.ofb.use()
        src.use(0)
        self.mips[0][0].use(1)
        L = np.array(fr["L"])
        q = VP @ np.append(np.array(cam["eye"]) + L * 1000, 1)
        sun, fl = (0, 0), 0.0
        if q[3] > 0:
            sun = tuple(q[:2] / q[3] * .5 + .5)
            m = max(abs(sun[0] - .5), abs(sun[1] - .5))
            fl = S.get("flare", 0) * float(np.clip((.75 - m) / .3, 0, 1))
        p = dict(expo=1., bloom=.05, vig=.5, ca=.0016, white=0., black=0., sat=1., tint=(1, 1, 1))
        p.update(fr.get("post", {}))
        sset(self.ppost, T=0, BL=1, res=(self.W, self.H), sun=sun, flare=fl, seed=float(fr["t"] % 7), **p)
        self.full[self.ppost].render(vertices=3)
        return np.frombuffer(self.out.read(alignment=1), "u1").reshape(self.H, self.W, 3)[::-1]


def mat(m):
    return np.asarray(m, F4).T.tobytes()


def sset(p, **kw):
    for k, v in kw.items():
        if k in p:
            if isinstance(v, bytes):
                p[k].write(v)
            else:
                p[k].value = v


def hash_src(s):
    import hashlib
    return hashlib.md5(s.encode()).hexdigest()[:8]


def c_draw_offset(ctx, vao, nv, n, first):
    """Инстансы начиная с first (у moderngl нет baseInstance) — косвенная отрисовка."""
    b = ctx.buffer(np.array([nv, n, 0, first], "u4").tobytes())
    vao.render_indirect(b, count=1)
    b.release()


def save(img, path):
    Image.fromarray(img).save(path)
