"""Рендер «Папки 667»: движок «Побега из льда» + прожекторы с тенями и лучами, модели на 32 кости, мигание ламп."""
import sys
import numpy as np
import moderngl
import models                                                       # noqa: F401  (пути)
import blood
import gear
import glsl as G
import rend
import sets
import world
from rend import look_at, persp, mat, sset, _noise3, F4, MAXL
from engine import CACHE                                            # noqa: F401

NB = models.NB
COL = NB * 3 + 2                                                    # ширина строки костей: 32×3, сгибы, слой
MAXI = 160


def _sub(s, *ab):
    for a, b in ab:
        assert s.count(a) >= 1, a
        s = s.replace(a, b)
    return s


CHAR_FS = _sub(G.CHAR_FS, ("vec3(.62,.35,1.)", "vec3(1.,.36,.08)"), ("e=max(e,g*5.)", "e=max(e,g*2.6)"))      # тени и демоны рассыпаются углями, не фиолетовым
CHAR_VS = _sub(G.CHAR_VS, ("uniform mat4 VP;", "uniform mat4 VP; uniform int base;"), ("int i=gl_InstanceID;", "int i=gl_InstanceID+base;"), ("ivec2(21,i)", f"ivec2({NB * 3},i)"), ("ivec2(22,i)", f"ivec2({NB * 3 + 1},i)"))
SET_FS = _sub(G.SET_FS, ("uniform vec3 eye;", """uniform vec3 eye; uniform float emk, t, offl; uniform vec4 off;
// волна темноты от точки off.xy радиусом off.z: off.w 1 — гаснет, −1 — загорается; ±2 — целыми домами
float wave(vec2 p){ if(off.w==0.) return 1.; if(abs(off.w)>1.5) p=floor(p/20.)*20.+10.; return smoothstep(-1.5,1.5,sign(off.w)*(distance(p,off.xy)-off.z)); }"""),
              # лампы: emk; город (вид 1.25): волна; мигалки: 1.42 красная, 1.47 синяя
              ("o1=vec4(n,ve.x);", "float em=ve.x; if(ve.y>1.2&&ve.y<1.4) em*=wave(vw.xy)*(ve.y>1.28?emk:1.); else if(ve.y>1.4&&ve.y<1.5) em*=step(.5,fract(t*1.9+(ve.y>1.45?.5:0.)))*step(.22,fract(t*7.6)); else if(ve.y>.5&&ve.y<1.1) em*=emk; o1=vec4(n,em);"),
              ("sqrt(clamp(vl.rgb,0.,1.))", "sqrt(clamp(vl.rgb*mix(1.,wave(vw.xy),offl),0.,1.))"))
DEB_VS = _sub(G.DEB_VS, ("ve=vec2(mi.z,", "ve=vec2(abs(mi.z),"))         # свечение < 0 — мокрый блеск (кровь)
LIGHT = _sub(
    G.LIGHT,
    ("uniform vec4 LP[14]; uniform vec4 LC[14];", "uniform vec4 LP[14]; uniform vec4 LC[14];\nuniform int nS; uniform mat4 SPM[2]; uniform vec4 SPP[2], SPD[2], SPC[2]; uniform sampler2DShadow SS0, SS1; uniform float svol;"),
    ("float hg(float c,float g)", """float cone(int i,vec3 p,out float l){ vec3 w=p-SPP[i].xyz; l=length(w); float c=dot(w/l,SPD[i].xyz); float q=min(l/SPP[i].w,1.); q=1.-q*q*q*q; return smoothstep(SPD[i].w,SPC[i].w,c)*q*q/(l*l+.25); }
float ssh(int i,vec3 p,float rnd,float rad,int n){ vec4 a=SPM[i]*vec4(p,1); if(a.w<=0.) return 0.; vec3 c=a.xyz/a.w*.5+.5; float s=0.;
  for(int j=0;j<n;j++){ float an=2.*PI*(rnd+float(j)*.61803), r=sqrt((float(j)+fract(rnd*7.13))/float(n))*rad; vec3 q=vec3(c.xy+vec2(cos(an),sin(an))*r,c.z-.00006); s+=i==0?texture(SS0,q):texture(SS1,q); } return s/float(n); }
float hg(float c,float g)"""),
    ("      col=al*(dl+amb)", """      for(int i=0;i<nS;i++){ float l, c=cone(i,p,l); if(c<=0.) continue; vec3 w=(SPP[i].xyz-p)/l; float nn=max(dot(n,w),0.); if(nn<=0.) continue; float q=ssh(i,p+n*.025,r,.0022,5); dl+=SPC[i].rgb*c*nn*q; vec3 H=normalize(w-V); sp+=SPC[i].rgb*c*q*pow(max(dot(n,H),0.),40.)*gl*1.2; }
      float mt=id==6?mix(.25,1.,smoothstep(.004,.05,dot(al,vec3(.333)))):1.; sp*=mt;
      col=al*(dl+amb)"""),
    ("*pano(R,5.)*(.20+.5*f)*ao;", "*pano(R,5.)*(.20+.5*f)*ao*mt;"),
    ("add+=T*w*(sunC*vis*ph*shafts+skyC*.12+gndC*.10);", "vec3 sv=vec3(0); for(int j=0;j<nS;j++){ float l, c=cone(j,q,l); if(c>0.) sv+=SPC[j].rgb*c*ssh(j,q,r2,.001,1)*(hg(dot(V,(SPP[j].xyz-q)/l),.45)*.8+.05); } add+=T*w*(sunC*vis*ph*shafts+skyC*.12+gndC*.10+sv*svol);"),
)


class Engine(rend.Engine):
    def __init__(self, W=1920, H=1080):
        self.W, self.H = W, H
        self.ctx = c = moderngl.create_standalone_context(require=450, **({} if sys.platform == "win32" else dict(backend="egl")))
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)      # noqa: E731
        self.pchar, self.pchar_s = P(CHAR_VS, CHAR_FS), P(CHAR_VS, G.CHAR_SH_FS)
        self.pitem, self.pitem_s = P(G.ITEM_VS, G.ITEM_FS), P(G.ITEM_VS, G.ITEM_SH_FS)
        self.pset, self.pset_s = P(G.SET_VS, SET_FS), P(G.SET_VS, G.SET_SH_FS)
        self.pdeb, self.pdeb_s = P(DEB_VS, SET_FS), P(DEB_VS, G.SET_SH_FS)
        self.psmoke, self.pglow, self.prib = P(G.SMOKE_VS, G.SMOKE_FS), P(G.GLOW_VS, G.GLOW_FS), P(G.RIB_VS, _sub(G.RIB_FS, ("pow(vu.y,2.2)", "pow(max(vu.y,0.),2.2)")))
        F = lambda f: P(G.FULL, f)                                  # noqa: E731
        self.plight, self.pcopy, self.pacc = F(LIGHT), F(G.COPY), F(G.ACC)
        self.pdown, self.pup, self.pdof, self.pwhip, self.ppost = F(G.DOWN), F(G.UP), F(G.DOF), F(G.WHIP), F(G.POST)
        self.full = {p: c.vertex_array(p, []) for p in (self.plight, self.pcopy, self.pdown, self.pup, self.pdof, self.pwhip, self.ppost, self.pacc)}
        self._res()
        self._targets()
        self.sps = [c.depth_texture((1536, 1536)) for _ in range(2)]
        for s in self.sps:
            s.compare_func = "<="
            s.repeat_x = s.repeat_y = False
        self.spf = [c.framebuffer([], s) for s in self.sps]

    # ------------------------------------------------------------- ресурсы
    def _res(self):
        c = self.ctx
        self.models = {}
        fs = models.film_skins()
        std = models.std(fs)
        self.skin = std.pop("idx")
        M = dict(std=std, boss=models.boss(), vest=models.vest(), **{f"boss{k}": models.boss(k) for k in (1, 2, 3)})
        for k in ("master", "cook", "teach", "mute"):
            M[k], M[k + "_face"] = models.crusader(k), models.crusader(k + "_face")
        for k, m in M.items():
            b = c.buffer(np.asarray(m["v"], F4)[:, :14].tobytes())
            sk, em = self._arr(m["im"], 4, 4), self._arr(np.ascontiguousarray(m["em"][..., None]), 1, 4)
            for t in (sk, em):
                t.repeat_x = t.repeat_y = False
            va = lambda b: (c.vertex_array(self.pchar, [(b, "3f 3f 2f 3f 2f 4x", "p", "n", "uv", "sk", "bd")]), c.vertex_array(self.pchar_s, [(b, "3f 12x 8x 3f 2f 4x", "p", "sk", "bd")]))      # noqa: E731
            self.models[k] = (*va(b), len(m["v"]), sk, em)
            if k == "std":                                          # тонкие руки — те же картинки
                self.models["slim"] = (*va(c.buffer(np.asarray(models.slim(m["v"]), F4)[:, :14].tobytes())), len(m["v"]), sk, em)
        self.inst = c.texture((COL, MAXI), 4, dtype="f4")
        self.inst.filter = (moderngl.NEAREST, moderngl.NEAREST)
        import assets
        g = assets.load("07_enchant_glint", "enchanted_glint_item.png")
        self.GL = c.texture((g.shape[1], g.shape[0]), 4, g.tobytes())
        self.GL.build_mipmaps(max_level=4)
        self.GL.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        n = _noise3()
        self.N3 = c.texture3d(n.shape, 1, n.astype("f2").tobytes(), dtype="f2")
        self.N3.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.items = {}
        W = {k: (v, im, gl) for k, (v, im, gl, _) in models.items().items()}
        d = gear.weapons()["axe"]
        v, im = gear.item_mesh(*d[:3])
        W["axe"] = (v, im, d[3])
        for k, (v, im, gl) in W.items():
            b, ib = c.buffer(np.asarray(v, F4).tobytes()), c.buffer(reserve=64 * 64)
            t = c.texture((im.shape[1], im.shape[0]), 4, np.ascontiguousarray(im).tobytes())
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
            self.items[k] = (c.vertex_array(self.pitem, [(b, "3f 3f 2f", "p", "n", "uv"), (ib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "gl")]),
                             c.vertex_array(self.pitem_s, [(b, "3f 12x 2f", "p", "uv"), (ib, "4f 4f 4f 16x/i", "r0", "r1", "r2")]), ib, len(v), t, gl)
        self.B = gear.Blocks()
        blood.tiles(self.B)
        self.sets, self.lamps, self.solid = {}, {}, {}
        q = []
        for d, a, b in world.DIRS:
            d, a, b = (np.array(z, float) for z in (d, a, b))
            P = [((d + a * u + b * w) * .5, ((u + 1) / 2, 1 - (w + 1) / 2)) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            q += [(*P[i][0], *d, *P[i][1]) for i in (0, 1, 2, 0, 2, 3)]
        b, self.dib = c.buffer(np.array(q, F4).tobytes()), c.buffer(reserve=64 * 24000)
        self.vdeb = c.vertex_array(self.pdeb, [(b, "3f 3f 2f", "p", "n", "uv"), (self.dib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "mi")])
        self.vdeb_s = c.vertex_array(self.pdeb_s, [(b, "3f 3f 2f", "p", "n", "uv"), (self.dib, "4f 4f 4f 4f/i", "r0", "r1", "r2", "mi")])
        q = np.array([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, -.5), (.5, .5), (-.5, .5)], F4)
        qb = c.buffer(q.tobytes())
        self.smb, self.glb, self.rbb = c.buffer(reserve=48 * 3000), c.buffer(reserve=48 * 12000), c.buffer(reserve=36 * 12000)
        self.vsmoke = c.vertex_array(self.psmoke, [(qb, "2f", "q"), (self.smb, "4f 4f 4f/i", "a", "b", "c")])
        self.vglow = c.vertex_array(self.pglow, [(qb, "2f", "q"), (self.glb, "4f 4f 4f/i", "a", "b", "c")])
        self.vrib = c.vertex_array(self.prib, [(self.rbb, "3f 4f 2f", "p", "c", "uv")])
        self.panos = {}

    def need(self, name):
        """Декорация собирается при первом кадре."""
        if name not in self.sets:
            c = self.ctx
            s = sets.SETS[name](self.B)
            v = s.build()
            b = c.buffer(v.tobytes())
            self.sets[name] = (c.vertex_array(self.pset, [(b, "3f 3f 3f 4f 2f", "p", "n", "uv", "li", "ex")]), c.vertex_array(self.pset_s, [(b, "3f 12x 3f 24x", "p", "uv")]), len(v))
            self.lamps[name], self.solid[name] = s.lamps, s.solid
            self.BT, self.nB = self._arr(self.B.stack(), 4, 3), len(self.B.img)
        return self.sets[name]

    def pano(self, kind):
        if kind not in self.panos:
            a = sets.sky(kind).astype("f2")
            t = self.ctx.texture((a.shape[1], a.shape[0]), 3, np.ascontiguousarray(a).tobytes(), dtype="f2")
            t.build_mipmaps(max_level=6)
            t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            t.repeat_y = False
            self.panos[kind] = t
        return self.panos[kind]

    # ------------------------------------------------------------ рисование
    def upload(self, fr):
        ch = sorted(fr["chars"], key=lambda q: q["model"])
        self.groups = []
        if ch:
            d = np.zeros((len(ch), COL, 4), F4)
            for i, q in enumerate(ch):
                M = np.asarray(q["M"])
                d[i, :len(M) * 3] = M[:, :3, :].reshape(-1, 4)
                d[i, NB * 3] = q.get("bend", (0, 0, 0, 0))
                d[i, NB * 3 + 1] = q["tex"]                         # слой, –, сила глаз, растворение
                if self.groups and self.groups[-1][0] == q["model"]:
                    self.groups[-1][2] += 1
                else:
                    self.groups.append([q["model"], i, 1])
            self.inst.write(d.tobytes(), viewport=(0, 0, COL, len(ch)))
        self.wc = {}
        for k, m in fr["weapons"]:
            self.wc.setdefault(k, []).append(m)
        for k, ms in self.wc.items():
            q = np.stack([np.concatenate([np.asarray(m)[:3].ravel(), np.zeros(4)]) for m in ms])
            q[:, 12:15] = self.items[k][5]
            self.items[k][2].write(q.astype(F4).tobytes())
        w = lambda b, a, k: b.write(np.asarray(a, F4)[:b.size // k].tobytes()) if len(a) else None      # noqa: E731
        self.nd, self.ns, self.ng, self.nr = (len(fr.get(k, ())) for k in ("debris", "smoke", "glow", "ribbon"))
        w(self.dib, fr.get("debris", ()), 64)
        if self.ns:
            a = np.asarray(fr["smoke"], F4)
            o = np.argsort(-((a[:, :3] - np.array(fr["cam"]["eye"])) ** 2).sum(1))
            w(self.smb, a[o], 48)
        w(self.glb, fr.get("glow", ()), 48)
        w(self.rbb, fr.get("ribbon", ()), 36)

    def _solid(self, VP, shadow, e=None, ts=0., emk=1., off=(0., 0., 0., 0.), offl=0.):
        """Всё непрозрачное: персонажи, оружие, обломки, декорация."""
        S = "_s" if shadow else ""
        pc, pi, pd, ps = (getattr(self, k + S) for k in ("pchar", "pitem", "pdeb", "pset"))
        k = 1 if shadow else 0
        for m, i, n in self.groups:
            q = self.models[m]
            self.inst.use(0)
            q[3].use(1), q[4].use(2)
            sset(pc, INST=0, SK=1, EM=2, VP=VP, eye=e, base=i)
            q[k].render(vertices=q[2], instances=n)
        for w, ms in self.wc.items():
            q = self.items[w]
            self._bind(q[4], self.GL)
            sset(pi, T=0, G=1, VP=VP, eye=e, t=ts)
            q[k].render(vertices=q[3], instances=len(ms))
        if len(self.B.img) != self.nB:                              # появился новый материал — дозагрузить текстуры
            self.BT, self.nB = self._arr(self.B.stack(), 4, 3), len(self.B.img)
        self.BT.use(0)
        if self.nd:
            sset(pd, BT=0, VP=VP, eye=e, emk=1., off=(0., 0., 0., 0.))
            (self.vdeb_s if shadow else self.vdeb).render(vertices=36, instances=self.nd)
        sset(ps, BT=0, VP=VP, eye=e, t=ts, emk=emk, off=tuple(map(float, off)), offl=offl)
        self.vs[k].render(vertices=self.vs[2])

    def lights(self, fr):
        own, L = list(fr.get("lights", ())), []
        f = np.array(fr["cam"]["tgt"], float)
        bk = fr["set"].get("blk", 1.)
        off = fr["set"].get("off", (0, 0, 0, 0)) if fr["set"].get("offl") else (0, 0, 0, 0)
        for p, c, k in self.lamps[fr["set"]["name"]]:
            if off[3]:                                              # фонарь за волной темноты погас
                q = np.array(p[:2]) if abs(off[3]) < 1.5 else np.floor(np.array(p[:2]) / 20) * 20 + 10
                k = k * float(np.clip((np.sign(off[3]) * (np.hypot(*(q - off[:2])) - off[2]) + 1.5) / 3, 0, 1))
            L.append((p, 8., np.array(c) * 1.5 * k * bk, .2))
        L = [q for q in L if np.max(q[2]) > 1e-3]
        L.sort(key=lambda q: -np.max(q[2]) * q[1] / (2. + np.sum((np.array(q[0]) - f) ** 2)))
        L = (own + L)[:MAXL]                                        # свет кадра важнее фонарей города
        lp, lc = np.zeros((MAXL, 4), F4), np.zeros((MAXL, 4), F4)
        for i, (p, r, col, s) in enumerate(L):
            lp[i], lc[i] = (*p, r), (*col, s)
        return len(L), lp.tobytes(), lc.tobytes()

    def spots(self, fr):
        """Прожекторы: dict(p, d — куда светит, a — полный угол°, r — дальность, c — цвет, soft)."""
        S = fr.get("spots", ())[:2]
        z = lambda: np.zeros((2, 4), F4)                             # noqa: E731
        P, D, C, M, out = z(), z(), z(), np.zeros((2, 4, 4), F4), []
        for i, s in enumerate(S):
            d = np.array(s["d"], float)
            d /= np.linalg.norm(d)
            h = np.radians(s["a"] / 2)
            P[i], D[i] = (*s["p"], s.get("r", 25.)), (*d, np.cos(h))
            C[i] = (*s["c"], np.cos(h * (1 - s.get("soft", .35))))
            u = d if abs(d[2]) < .999 else d + np.array([.01, 0, 0])
            m = persp(min(s["a"] + 2, 170), 1., .15, s.get("r", 25.) + 2) @ look_at(s["p"], np.array(s["p"], float) + u)
            M[i] = m.T
            out.append(m)
        return out, dict(nS=len(S), SPP=P.tobytes(), SPD=D.tobytes(), SPC=C.tobytes(), SPM=M.tobytes())

    def frame(self, shot, times):
        c, N = self.ctx, len(times)
        mid = shot(times[N // 2])
        S, cam = mid["set"], mid["cam"]
        L = np.array(mid["L"], float)
        L = L / np.linalg.norm(L)
        eye = np.array(cam["eye"], float)
        fwd = np.array(cam["tgt"], float) - eye
        fd = np.linalg.norm(fwd)
        fwd /= fd
        asp = self.W / self.H
        self.vs = self.need(S["name"])
        pano = self.pano(S["sky"])
        sun = max(S["sun"]) > 1e-3
        self.upload(mid)
        c.enable(moderngl.DEPTH_TEST)
        c.disable(moderngl.BLEND)
        r0, r1 = S.get("sh0", 7.), S.get("sh1", 34.)
        c0 = np.array(S["shc"], float) if "shc" in S else eye + fwd * min(fd, 14.)
        SV = [self.shadow_cam(c0, r0, L), self.shadow_cam(S.get("shc1", (0, 2, 2)), r1, L)]
        if sun:
            for i in (0, 1):
                self.sfb[i].use()
                self.sfb[i].clear(depth=1.0)
                self._solid(mat(SV[i]), True)
        for i, m in enumerate(self.spots(mid)[0]):
            self.spf[i].use()
            self.spf[i].clear(depth=1.0)
            self._solid(mat(m), True)
        self.afb.use()
        self.afb.clear()
        th = np.random.default_rng(int(times[0] * 1e4) % (2 ** 31)).random()
        ssr = S.get("ssr", 1.0)
        near = getattr(self, "_last", (None, 0))
        near = near[0] is shot and 0 < times[0] - near[1] < .03
        self._last = (shot, times[-1])
        seq = [(0, times[0], True)] * (ssr > 0 and not near) + [(s, t, False) for s, t in enumerate(times)]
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
            ts, s2 = fr["ts"], fr["set"]
            self.gfb.use()
            self.gfb.clear(0, 0, 0, 0, depth=1.0)
            c.enable(moderngl.DEPTH_TEST)
            c.disable(moderngl.BLEND)
            self._solid(VP, False, e, ts, float(s2.get("emk", 1.)), s2.get("off", (0., 0., 0., 0.)), float(s2.get("offl", 0.)))
            self.hfb.use()
            c.disable(moderngl.DEPTH_TEST)
            nl, lp, lc = self.lights(fr)
            _, sp = self.spots(fr)
            com = dict(eye=e, L=tuple(L), sunC=tuple(s2["sun"]) if sun else (0., 0., 0.), skyC=tuple(s2["skyc"]), gndC=tuple(s2["gnd"]), res=(self.W, self.H), k=float(s + int(times[0] * 60) * 7 % 97),
                       t=float(ts), sunYaw=float(s2.get("yaw", 0.)), skyG=float(s2.get("skyg", 1.0)), nL=nl, LP=lp, LC=lc)
            self._bind(self.g0, self.g1, self.g2, self.gd, pano, self.cp, self.sd[0], self.sd[1], self.N3, self.sps[0], self.sps[1])
            sset(self.plight, A=0, B=1, C=2, D=3, PANO=4, PREV=5, S0=6, S1=7, N3=8, SS0=9, SS1=10, IVP=mat(np.linalg.inv(VPn)), VP=VP, SV0=mat(SV[0]), SV1=mat(SV[1]), fogC=tuple(s2["fogc"]),
                 haze=s2["haze"], fogD=s2["fog"], fogP=s2.get("fogp", 0.), texel0=2 * r0, texel1=2 * r1, stars=s2.get("stars", 0.), blk=float(s2.get("blk", 1.)), ssr=0. if pre else ssr,
                 shafts=float(s2.get("shafts", 1.)) if sun else 0., steps=S.get("steps", 6), svol=float(s2.get("svol", 1.)), **com, **sp)
            self.full[self.plight].render(vertices=3)
            self.cfb.use()
            self.hdr.use(0)
            sset(self.pcopy, T=0)
            self.full[self.pcopy].render(vertices=3)
            self.ffb.use()
            c.enable(moderngl.DEPTH_TEST)
            R, U = tuple(V[0, :3]), tuple(V[1, :3])
            self.ffb.depth_mask = False
            c.enable(moderngl.BLEND)
            if self.ns:
                c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE
                self._bind(self.cp, self.N3)
                sset(self.psmoke, CP=0, N3=1, VP=VP, R=R, U=U, eye=e, res=(self.W, self.H))
                self.vsmoke.render(vertices=6, instances=min(self.ns, self.smb.size // 48))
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
            if self.ng or self.ns:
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
