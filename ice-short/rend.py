"""Рендер ролика «Побег из льда»: OpenGL без видеокарты, подкадры, лёд с преломлением, отражения."""
import os
import sys
import numpy as np
import moderngl
import gear                                                         # noqa: F401  (добавляет путь к army-short)
import assets
import glsl as G
import world
from engine import look_at, persp, mat, sset, _noise3, hash_src, CACHE, save      # noqa: F401

F4 = "f4"
MAXL = 14


class Engine:
    def __init__(self, W=1920, H=1080):
        self.W, self.H = W, H
        self.ctx = c = moderngl.create_standalone_context(backend="egl", require=450)
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)      # noqa: E731
        self.pchar, self.pchar_s = P(G.CHAR_VS, G.CHAR_FS), P(G.CHAR_VS, G.CHAR_SH_FS)
        self.pitem, self.pitem_s = P(G.ITEM_VS, G.ITEM_FS), P(G.ITEM_VS, G.ITEM_SH_FS)
        self.pset, self.pset_s = P(G.SET_VS, G.SET_FS), P(G.SET_VS, G.SET_SH_FS)
        self.pdeb, self.pdeb_s = P(G.DEB_VS, G.SET_FS), P(G.DEB_VS, G.SET_SH_FS)
        self.phill, self.pice = P(G.HILL_VS, G.HILL_FS), P(G.ICE_VS, G.ICE_FS)
        self.psmoke, self.pglow, self.prib = P(G.SMOKE_VS, G.SMOKE_FS), P(G.GLOW_VS, G.GLOW_FS), P(G.RIB_VS, G.RIB_FS)
        F = lambda f: P(G.FULL, f)                                  # noqa: E731
        self.plight, self.pcopy, self.psky, self.pacc = F(G.LIGHT), F(G.COPY), F(G.AURORA), F(G.ACC)
        self.pdown, self.pup, self.pdof, self.pwhip, self.ppost = F(G.DOWN), F(G.UP), F(G.DOF), F(G.WHIP), F(G.POST)
        self.full = {p: c.vertex_array(p, []) for p in (self.plight, self.pcopy, self.psky, self.pdown, self.pup, self.pdof, self.pwhip, self.ppost, self.pacc)}
        self._res()
        self._targets()

    # ------------------------------------------------------------- ресурсы
    def _arr(self, a, comp=4, lv=3):
        n, h, w = a.shape[:3]
        t = self.ctx.texture_array((w, h, n), comp, a.tobytes())
        t.build_mipmaps(max_level=lv)
        t.filter = (moderngl.NEAREST_MIPMAP_LINEAR, moderngl.NEAREST)
        return t

    def _res(self):
        c = self.ctx
        sk, em, self.skin = gear.skins()
        self.SK, self.EM = self._arr(sk, 4, 6), self._arr(em[..., None], 1, 6)
        for t in (self.SK, self.EM):
            t.repeat_x = t.repeat_y = False
        g = assets.load("07_enchant_glint", "enchanted_glint_item.png")
        self.GL = c.texture((g.shape[1], g.shape[0]), 4, g.tobytes())
        self.GL.build_mipmaps(max_level=4)
        self.GL.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        n = _noise3()
        self.N3 = c.texture3d(n.shape, 1, n.astype("f2").tobytes(), dtype="f2")
        self.N3.filter = (moderngl.LINEAR, moderngl.LINEAR)
        v, r = assets.body_mesh()
        k = r["over"][0] + r["over"][1]                             # тело и второй слой; брони тут нет
        b = c.buffer(v[:k].tobytes())
        self.nchar = k
        self.vchar = c.vertex_array(self.pchar, [(b, "3f 3f 2f 3f 2f 4x", "p", "n", "uv", "sk", "bd")])
        self.vchar_s = c.vertex_array(self.pchar_s, [(b, "3f 12x 8x 3f 2f 4x", "p", "sk", "bd")])
        self.inst = c.texture((23, 32), 4, dtype="f4")
        self.inst.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.items = {}
        for k, (im, grip, px, gl, trail) in gear.weapons().items():
            v, im = gear.item_mesh(im, grip, px)
            b, ib = c.buffer(v.tobytes()), c.buffer(reserve=64 * 16)
            t = c.texture((im.shape[1], im.shape[0]), 4, im.tobytes())
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
            self.items[k] = (c.vertex_array(self.pitem, [(b, "3f 3f 2f", "p", "n", "uv"), (ib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "gl")]),
                             c.vertex_array(self.pitem_s, [(b, "3f 12x 2f", "p", "uv"), (ib, "4f 4f 4f 16x/i", "r0", "r1", "r2")]), ib, len(v), t, gl)
        # декорации
        B = gear.Blocks()
        self.sets, self.lamps = {}, {}
        for k, f in dict(hall=world.hall, ruins=world.ruins, crater=lambda b: world.ruins(b, True)).items():
            s = f(B)
            v = s.build()
            b = c.buffer(v.tobytes())
            lay = "3f 3f 3f 4f 2f"
            self.sets[k] = (c.vertex_array(self.pset, [(b, lay, "p", "n", "uv", "li", "ex")]), c.vertex_array(self.pset_s, [(b, "3f 12x 3f 16x 2f", "p", "uv", "ex")]) if "ex" in self.pset_s
                            else c.vertex_array(self.pset_s, [(b, "3f 12x 3f 24x", "p", "uv")]), len(v))
            self.lamps[k] = s.lamps
        self.B = B
        DEBN = ["stone_bricks", "cracked_stone_bricks", "smooth_stone", "polished_andesite", "tuff_bricks", "purple_wool#9a8fb0", "deepslate_tiles", "polished_deepslate", "deepslate_bricks", "packed_ice"]
        self.deb_layer = np.array([B(k) for k in DEBN])
        self.BT = self._arr(B.stack(), 4, 3)
        # куб для летящих блоков
        q = []
        for d, a, b in world.DIRS:
            d, a, b = (np.array(z, float) for z in (d, a, b))
            P = [((d + a * u + b * w) * .5, ((u + 1) / 2, 1 - (w + 1) / 2)) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            q += [(*P[i][0], *d, *P[i][1]) for i in (0, 1, 2, 0, 2, 3)]
        b, self.dib = c.buffer(np.array(q, F4).tobytes()), c.buffer(reserve=64 * 2000)
        self.vdeb = c.vertex_array(self.pdeb, [(b, "3f 3f 2f", "p", "n", "uv"), (self.dib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "mi")])
        self.vdeb_s = c.vertex_array(self.pdeb_s, [(b, "3f 3f 2f", "p", "n", "uv"), (self.dib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "mi")])
        h, self.hs = world.hills()
        self.vhill = c.vertex_array(self.phill, [(c.buffer(h.tobytes()), "3f 3f 3f", "p", "n", "c")])
        # лёд: осколки (12 форм) и глыбы (4 формы)
        import fx
        self.ice = []
        for v in fx.ice_shapes():
            b, ib = c.buffer(v.astype(F4).tobytes()), c.buffer(reserve=64 * 800)
            self.ice.append((c.vertex_array(self.pice, [(b, "3f 3f 3f", "p", "n", "b"), (ib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "mi")]), ib, len(v)))
        q = np.array([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, -.5), (.5, .5), (-.5, .5)], F4)
        qb = c.buffer(q.tobytes())
        self.smb, self.glb, self.rbb = c.buffer(reserve=48 * 3000), c.buffer(reserve=48 * 12000), c.buffer(reserve=36 * 12000)
        self.vsmoke = c.vertex_array(self.psmoke, [(qb, "2f", "q"), (self.smb, "4f 4f 4f/i", "a", "b", "c")])
        self.vglow = c.vertex_array(self.pglow, [(qb, "2f", "q"), (self.glb, "4f 4f 4f/i", "a", "b", "c")])
        self.vrib = c.vertex_array(self.prib, [(self.rbb, "3f 4f 2f", "p", "c", "uv")])
        self.panos = {}

    def _targets(self):
        c, W, H = self.ctx, self.W, self.H

        def tx(dt, comp=4, w=W, h=H):
            t = c.texture((w, h), comp, dtype=dt)
            t.repeat_x = t.repeat_y = False
            return t
        self.g0, self.g1, self.g2 = tx("f1"), tx("f2"), tx("f1")
        for t in (self.g0, self.g1, self.g2):
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.gd = c.depth_texture((W, H))
        self.gd.compare_func = ""
        self.gd.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.gfb = c.framebuffer([self.g0, self.g1, self.g2], self.gd)
        self.hdr, self.cp, self.acc = tx("f4"), tx("f4"), tx("f4")
        self.hfb, self.ffb = c.framebuffer([self.hdr]), c.framebuffer([self.hdr], self.gd)
        self.cfb, self.afb = c.framebuffer([self.cp]), c.framebuffer([self.acc])
        self.t1, self.t2 = tx("f4"), tx("f4")
        self.f1, self.f2 = c.framebuffer([self.t1]), c.framebuffer([self.t2])
        self.SH = 2048
        self.sd = [c.depth_texture((self.SH, self.SH)) for _ in range(2)]
        for s in self.sd:
            s.compare_func = "<="
            s.repeat_x = s.repeat_y = False
        self.sfb = [c.framebuffer([], s) for s in self.sd]
        self.mips = []
        w, h = W, H
        for _ in range(7):
            w, h = max(w // 2, 2), max(h // 2, 2)
            t = tx("f2", 4, w, h)
            self.mips.append((t, c.framebuffer([t])))
        self.out = c.texture((W, H), 3)
        self.ofb = c.framebuffer([self.out])

    # ----------------------------------------------------------------- небо
    def pano(self, kind):
        if kind in self.panos:
            return self.panos[kind]
        c = self.ctx
        if kind == "hall":                                          # для отражений: лава спереди, холод сверху
            v, u = np.mgrid[0:128, 0:512]
            az, el = (u / 512 - .5) * 2 * np.pi, (v / 128) ** 2 * np.pi / 2
            f = np.exp(-(az / .95) ** 2) * np.exp(-(el / .55) ** 2)
            a = f[..., None] * np.array([2.6, .85, .16]) + np.exp(-((el - 1.35) / .35) ** 2)[..., None] * np.array([.45, .68, .95]) + np.array([.028, .034, .052])
            a = a.astype("f2")
        else:
            seed, pink = dict(green=(.31, .6), pink=(.77, 1.7), teal=(.52, -1.2))[kind]
            p = os.path.join(CACHE, f"aur_{kind}_{hash_src(G.AURORA + str((seed, pink)))}.npy")
            if not os.path.exists(p):
                S = (4096, 1024)
                t = c.texture(S, 4, dtype="f4")
                fb = c.framebuffer([t])
                fb.use()
                c.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
                self.N3.use(0)
                for i in range(16):
                    fb.viewport = (i * S[0] // 16, 0, S[0] // 16, S[1])
                    sset(self.psky, N3=0, seed=seed, pink=pink, uvo=(i / 16, 0), uvs=(1 / 16, 1))
                    self.full[self.psky].render(vertices=3)
                    c.finish()
                np.save(p, np.frombuffer(t.read(), F4).reshape(S[1], S[0], 4)[..., :3].astype("f2"))
            a = np.load(p)
        t = c.texture((a.shape[1], a.shape[0]), 3, a.tobytes(), dtype="f2")
        t.build_mipmaps(max_level=7)
        t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        t.repeat_y = False
        self.panos[kind] = t
        return t

    # ------------------------------------------------------------ рисование
    def _bind(self, *ts):
        for i, t in enumerate(ts):
            t.use(i)

    def upload(self, fr):
        sol = fr["sol"]
        self.n = n = len(sol["M"]) if sol else 0
        self.wc = {}
        if n:
            d = np.zeros((n, 23, 4), F4)
            d[:, :21] = sol["M"][:, :, :3, :].reshape(n, 21, 4)
            d[:, 21] = sol["bend"]
            d[:, 22] = fr["tex"]                                    # слой скина, –, сила глаз, растворение
            self.inst.write(d.tobytes(), viewport=(0, 0, 23, n))
        for k, m in fr["weapons"]:                                  # [(вид, 4×4)]
            self.wc.setdefault(k, []).append(m)
        for k, ms in self.wc.items():
            q = np.stack([np.concatenate([np.asarray(m)[:3].ravel(), np.zeros(4)]) for m in ms])
            q[:, 12:15] = self.items[k][5]
            self.items[k][2].write(q.astype(F4).tobytes())
        w = lambda b, a, k: b.write(np.asarray(a, F4)[:b.size // k].tobytes()) if len(a) else None      # noqa: E731
        self.nd, self.ns, self.ng, self.nr = (len(fr.get(k, ())) for k in ("debris", "smoke", "glow", "ribbon"))
        w(self.dib, fr.get("debris", ()), 64)
        if self.ns:                                                 # дальние клубы — первыми
            a = np.asarray(fr["smoke"], F4)
            o = np.argsort(-((a[:, :3] - np.array(fr["cam"]["eye"])) ** 2).sum(1))
            w(self.smb, a[o], 48)
        w(self.glb, fr.get("glow", ()), 48)
        w(self.rbb, fr.get("ribbon", ()), 36)
        self.ni = []
        for k, a in fr.get("ice", {}).items():
            if len(a):
                self.ice[k][1].write(np.asarray(a, F4).tobytes())
                self.ni.append((k, len(a)))

    def shadow_cam(self, center, rad, L, depth=120):
        c, L = np.array(center, float), np.array(L, float)
        r = np.cross((0, 0, 1.0), L)
        r /= np.linalg.norm(r)
        u = np.cross(L, r)
        t = 2 * rad / self.SH
        a, b = np.round(np.dot(c, r) / t) * t, np.round(np.dot(c, u) / t) * t
        m = np.eye(4)
        m[0, :3], m[1, :3], m[2, :3] = r / rad, u / rad, -L / depth
        m[0, 3], m[1, 3], m[2, 3] = -a / rad, -b / rad, np.dot(c, L) / depth
        return m

    def lights(self, fr):
        """Ближайшие к точке внимания огни: (место, радиус), (цвет, мягкость)."""
        L = list(fr.get("lights", ()))
        f = np.array(fr["cam"]["tgt"], float)
        for p, c, k in self.lamps[fr["set"]["name"]]:
            L.append((p, 9., np.array(c) * 1.5 * k, .2))
        L.sort(key=lambda q: -np.max(q[2]) * q[1] / (2. + np.sum((np.array(q[0]) - f) ** 2)))
        L = L[:MAXL]
        lp, lc = np.zeros((MAXL, 4), F4), np.zeros((MAXL, 4), F4)
        for i, (p, r, col, s) in enumerate(L):
            lp[i], lc[i] = (*p, r), (*col, s)
        return len(L), lp.tobytes(), lc.tobytes()

    def frame(self, shot, times):
        c = self.ctx
        N = len(times)
        mid = shot(times[N // 2])
        S, L, cam = mid["set"], np.array(mid["L"], float), mid["cam"]
        L = L / np.linalg.norm(L)
        eye = np.array(cam["eye"], float)
        fwd = np.array(cam["tgt"], float) - eye
        fd = np.linalg.norm(fwd)
        fwd /= fd
        asp = self.W / self.H
        VPm = persp(cam["fov"], asp) @ look_at(eye, cam["tgt"], cam.get("roll", 0))
        vset, vset_s, nset = self.sets[S["name"]]
        pano = self.pano(S["sky"])
        # --- тени раз в кадр
        self.upload(mid)
        c.enable(moderngl.DEPTH_TEST)
        c.disable(moderngl.BLEND)
        r0 = S.get("sh0", 7.)
        c0 = np.array(S["shc"], float) if "shc" in S else eye + fwd * min(fd, 14.)
        r1 = 34.
        SV = [self.shadow_cam(c0, r0, L), self.shadow_cam((0, 2, 2), r1, L)]
        for i in (0, 1):
            self.sfb[i].use()
            self.sfb[i].clear(depth=1.0)
            VP = mat(SV[i])
            self.BT.use(0)
            sset(self.pset_s, BT=0, VP=VP)
            vset_s.render(vertices=nset)
            if self.nd:
                sset(self.pdeb_s, BT=0, VP=VP)
                self.vdeb_s.render(vertices=36, instances=self.nd)
            if self.n:
                self.inst.use(0)
                sset(self.pchar_s, INST=0, VP=VP)
                self.vchar_s.render(vertices=self.nchar, instances=self.n)
            for k, ms in self.wc.items():
                self.items[k][4].use(0)
                sset(self.pitem_s, T=0, VP=VP)
                self.items[k][1].render(vertices=self.items[k][3], instances=len(ms))
        # --- подкадры
        self.afb.use()
        self.afb.clear()
        th = np.random.default_rng(int(times[0] * 1e4) % (2 ** 31)).random()
        ssr = S.get("ssr", 1.0)
        near = getattr(self, "_last", (None, 0))
        near = near[0] is shot and 0 < times[0] - near[1] < .03
        self._last = (shot, times[-1])
        seq = [(0, times[0], True)] * (ssr > 0 and not near) + [(s, t, False) for s, t in enumerate(times)]        # пробный проход — для отражений
        for s, t, pre in seq:
            fr = shot(t) if N > 1 else mid
            cam = fr["cam"]
            eye = np.array(cam["eye"], float)
            e = tuple(eye)
            jx, jy = ((s + .5) / N - .5, ((s * .61803399 + th) % 1) - .5)
            V = look_at(eye, cam["tgt"], cam.get("roll", 0))
            Pm = persp(cam["fov"], asp)
            Pm[0, 2] += 2 * jx * 1.15 / self.W
            Pm[1, 2] += 2 * jy * 1.15 / self.H
            VPn = Pm @ V
            VP = mat(VPn)
            self.upload(fr)
            ts = fr["ts"]                                           # время мира (замедление)
            self.gfb.use()
            self.gfb.clear(0, 0, 0, 0, depth=1.0)
            c.enable(moderngl.DEPTH_TEST)
            c.disable(moderngl.BLEND)
            if self.n:
                self._bind(self.inst, self.SK, self.EM)
                sset(self.pchar, INST=0, SK=1, EM=2, VP=VP, eye=e)
                self.vchar.render(vertices=self.nchar, instances=self.n)
            for k, ms in self.wc.items():
                self._bind(self.items[k][4], self.GL)
                sset(self.pitem, T=0, G=1, VP=VP, eye=e, t=ts)
                self.items[k][0].render(vertices=self.items[k][3], instances=len(ms))
            self.BT.use(0)
            if self.nd:
                sset(self.pdeb, BT=0, VP=VP, eye=e)
                self.vdeb.render(vertices=36, instances=self.nd)
            sset(self.pset, BT=0, VP=VP, eye=e, t=ts)
            vset.render(vertices=nset)
            if S.get("hills", False):
                sset(self.phill, VP=VP, hz=(0, 0, 0))
                fz = np.arctan2(cam["tgt"][0] - eye[0], cam["tgt"][1] - eye[1])
                half = np.arctan(np.tan(np.radians(cam["fov"]) / 2) * asp) + .3
                for i in range(24):
                    a0 = ((i + .5) / 24 - .5) * 2 * np.pi
                    if abs((a0 - fz + np.pi) % (2 * np.pi) - np.pi) < half + np.pi / 24 or abs(fwd[2]) > .6:
                        k0, k1 = self.hs[i] * 6, self.hs[i + 1] * 6
                        if k1 > k0:
                            self.vhill.render(vertices=int(k1 - k0), first=int(k0))
            # свет
            self.hfb.use()
            c.disable(moderngl.DEPTH_TEST)
            nl, lp, lc = self.lights(fr)
            s2 = fr["set"]
            com = dict(eye=e, L=tuple(L), sunC=tuple(s2["sun"]), skyC=tuple(s2["skyc"]), gndC=tuple(s2["gnd"]), res=(self.W, self.H), k=float(s + int(times[0] * 60) * 7 % 97),
                       t=float(ts), sunYaw=float(s2.get("yaw", 0.)), skyG=s2.get("skyg", 1.0), nL=nl, LP=lp, LC=lc)
            self._bind(self.g0, self.g1, self.g2, self.gd, pano, self.cp, self.sd[0], self.sd[1], self.N3)
            sset(self.plight, A=0, B=1, C=2, D=3, PANO=4, PREV=5, S0=6, S1=7, N3=8, IVP=mat(np.linalg.inv(VPn)), VP=VP, SV0=mat(SV[0]), SV1=mat(SV[1]), fogC=tuple(s2["fogc"]),
                 haze=s2["haze"], fogD=s2["fog"], fogP=s2.get("fogp", 0.), texel0=2 * r0, texel1=2 * r1, stars=s2.get("stars", 0.), blk=s2.get("blk", 1.), ssr=0. if pre else ssr,
                 shafts=s2.get("shafts", 1.), steps=S.get("steps", 4), **com)
            self.full[self.plight].render(vertices=3)
            # копия под лёд, дым и отражения
            self.cfb.use()
            self.hdr.use(0)
            sset(self.pcopy, T=0)
            self.full[self.pcopy].render(vertices=3)
            self.ffb.use()
            c.enable(moderngl.DEPTH_TEST)
            if self.ni:
                self._bind(self.cp, pano, self.N3)
                sset(self.pice, CP=0, PANO=1, N3=2, VP=VP, V4=mat(V), crC=tuple(s2.get("crack", (.5, .85, 1.))), **com)
                for k, n in self.ni:
                    v, _, nv = self.ice[k]
                    v.render(vertices=nv, instances=n)
            R, U = tuple(V[0, :3]), tuple(V[1, :3])
            self.ffb.depth_mask = False
            c.enable(moderngl.BLEND)
            if self.ns:
                c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE
                self._bind(self.cp, self.N3)
                sset(self.psmoke, CP=0, N3=1, VP=VP, R=R, U=U, eye=e, res=(self.W, self.H))
                self.vsmoke.render(vertices=6, instances=self.ns)
            if self.nr:
                c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE
                sset(self.prib, VP=VP)
                self.vrib.render(vertices=self.nr)
            if self.ng:
                c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ONE, moderngl.ZERO
                sset(self.pglow, VP=VP, R=R, U=U, eye=e)
                self.vglow.render(vertices=6, instances=min(self.ng, self.glb.size // 48))
            self.ffb.depth_mask = True
            c.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
            if self.ni or self.ng or self.ns:                       # для отражений следующего подкадра
                self.cfb.use()
                self.hdr.use(0)
                self.full[self.pcopy].render(vertices=3)
            if pre:
                continue
            self.afb.use()
            c.enable(moderngl.BLEND)
            c.blend_func = moderngl.ONE, moderngl.ONE
            self.hdr.use(0)
            sset(self.pacc, T=0, w=1. / N)
            self.full[self.pacc].render(vertices=3)
            c.disable(moderngl.BLEND)
        return self.post(mid, N)

    def post(self, fr, N):
        c = self.ctx
        c.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        src, cam = self.acc, fr["cam"]
        lin = (moderngl.LINEAR, moderngl.LINEAR)
        if cam.get("ap", 0) > 0:
            self.f1.use()
            src.use(0)
            sset(self.pdof, T=0, res=(self.W, self.H), focus=float(cam["focus"]), ap=float(cam["ap"] * self.H / 1080), mx=float(cam.get("mx", 14) * self.H / 1080))
            self.full[self.pdof].render(vertices=3)
            src = self.t1
        p = dict(expo=1., bloom=.07, vig=.55, ca=.002, white=0., black=0., sat=1.06, tint=(1, 1, 1), con=.25, inv=0., shad=(.0, .003, .012), dir=(0., 0.), zoom=0., zc=(.5, .5))
        p.update(fr.get("post", {}))
        d, z, zc = p.pop("dir"), p.pop("zoom"), p.pop("zc")
        src.filter = lin
        if abs(d[0]) + abs(d[1]) + abs(z) > 1e-3:
            self.f2.use()
            src.use(0)
            sset(self.pwhip, T=0, dir=tuple(map(float, d)), zoom=float(z), zc=tuple(map(float, zc)))
            self.full[self.pwhip].render(vertices=3)
            src = self.t2
            src.filter = lin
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
        sset(self.ppost, T=0, BL=1, res=(self.W, self.H), seed=float(fr["t"] % 7), **p)
        self.full[self.ppost].render(vertices=3)
        return np.frombuffer(self.out.read(alignment=1), "u1").reshape(self.H, self.W, 3)[::-1]


if __name__ == "__main__":
    E = Engine(640, 360)
    print("ok", file=sys.stderr)
