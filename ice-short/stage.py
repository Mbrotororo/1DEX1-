"""Сборка кадра: свет мест, бойцы, камера. Шоты — в film.py."""
import numpy as np
import fx
import move
from gear import weapons

B, T0 = 0.490265, 1.923                                             # 122,38 BPM; бит 0 — вход баса
FPS, DUR = 60, 30.2
bt = lambda b: T0 + b * B                                           # noqa: E731
ACTS = []                                                           # бойцы собираемого шота (film.make)
SKIN = {}                                                           # имя → слой (заполняет рендер)
CAST = dict(dex=("dex", "axe", None, 0.), hero=("hero", "sword", None, 7.), ten=("ten", "katana", "ten", 6.), reap=("reap", "scythe", "reap", 5.), red=("red", "lance", "red", 5.))
TRC = {k: tuple(1.5 * c for c in v[4]) for k, v in weapons().items()}

HALL = dict(name="hall", sky="hall", sun=(1.15, 1.6, 2.2), skyc=(.030, .044, .075), gnd=(.030, .020, .020), fogc=(.030, .016, .016), haze=.011, fog=.010, fogp=0., blk=1.9,
            shafts=2.6, stars=0., ssr=1.0, yaw=0., crack=(.45, .85, 1.1))
HALL_L = (-.10, -.24, .96)
LAVA = [((-4.6, 8.2, 3.6), 17., (7.5, 2.5, .50), .25), ((4.6, 8.2, 3.6), 17., (7.5, 2.5, .50), .25), ((0., 8.0, .5), 13., (4., 1.2, .22), .25), ((-9., 7.6, 5.), 13., (4., 1.3, .25), .2), ((7., 7.6, 5.), 13., (4., 1.3, .25), .2)]
RUINS = dict(name="ruins", sky="green", sun=(1.15, 1.45, 1.95), skyc=(.085, .125, .175), gnd=(.045, .040, .065), fogc=(.03, .05, .06), haze=.0032, fog=.0016, fogp=1., blk=1.1,
             shafts=1.5, stars=1.3, ssr=1.0, yaw=0., hills=True, skyg=1.5)


def noise(t, f, s=0.):
    return np.array([np.sin(t * f * 6.3 + s) + .6 * np.sin(t * f * 11.1 + 1.3 + s), .7 * np.sin(t * f * 7.1 + 2 + s) + .4 * np.sin(t * f * 13.7 + s), np.sin(t * f * 8.3 + 4 + s) + .6 * np.sin(t * f * 12.7 + s)])


def lerp(a, b, u):
    return np.array(a, float) * (1 - u) + np.array(b, float) * u


def kick(t, t0, a, tau=.09, f=9.):
    """Тряска камеры от удара."""
    d = t - t0
    return noise(t, f, t0) * a * np.exp(-max(d, 0) / tau) * (d >= 0)


def cam(eye, tgt, fov=40., roll=0., focus=None, ap=0., mx=16.):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    return dict(eye=eye, tgt=tgt, fov=float(fov), roll=float(roll), focus=float(np.linalg.norm(tgt - eye) if focus is None else focus), ap=ap, mx=mx)


class Act:
    """Боец в шоте: кто, дорожка движения, лицо(t), растворение(t)."""

    def __init__(self, who, tr, face="calm", *, diss=None, aura=1.0, weapon=True, eyes=None, trail=1.0):
        self.who, self.tr, self.face, self.diss, self.aura, self.trail = who, tr, face, diss, aura, trail
        self.skin, self.wpn, self.akind, self.e = CAST[who]
        if weapon is not True:
            self.wpn = weapon
        self.eyes = eyes
        ACTS.append(self)

    def layer(self, t, ts):
        if self.skin == "dex":
            b = (ts * 1.0 + .3) % 2.9 < .10
            f = self.face(t) if callable(self.face) else self.face
            return SKIN["dex_blink" if b or f == "shut" else "dex"]
        return SKIN[f"{self.skin}_{self.face(t) if callable(self.face) else self.face}"]


def shot(t, ts, S, L, c, acts=(), *, lights=(), smoke=(), glow=(), debris=(), ice=None, post=None, motes=1.0, ribbons=(), fill=1.0, fillc=None, side=.5):
    """Собирает кадр для rend.Engine. ts — мировое время, t — экранное."""
    fr = dict(t=float(t), ts=float(ts), set=S, L=L, cam=c, post=post or {}, ice=ice or {}, sol=None, weapons=[], tex=None)
    sm, gl, rb, lt = [np.asarray(q) for q in smoke if len(q)], [np.asarray(q) for q in glow if len(q) and np.shape(q)[1] == 12], [np.asarray(q) for q in [*ribbons, *glow] if len(q) and np.shape(q)[1] == 9], list(lights)
    if acts:
        p = move.join([a.tr.at(ts) for a in acts])
        fr["sol"] = sol = move.solve(p)
        tex = np.zeros((len(acts), 4))
        for i, a in enumerate(acts):
            d = float(a.diss(t)) if a.diss else 0.
            e = a.e * (a.eyes(t) if a.eyes else 1.0)
            tex[i] = (a.layer(t, ts), 0, e, d)
            if a.wpn and d < .5:
                fr["weapons"].append((a.wpn, sol["W"][i]))
                if a.trail:
                    rb.append(fx.trail(a.tr, a.wpn, ts, TRC[a.wpn], gain=a.trail))
            if a.akind and a.aura and d < .8:
                sm.append(fx.aura(ts, a.tr, a.akind, a.aura * (1 - d), seed=i))
                if a.akind != "ten":
                    q = (sol["M"][i, 1] @ np.array([0, 3, 18, 1.]))[:3]
                    lt.append((q + (0, 0, .2), 4., tuple(np.array(dict(reap=(.75, .25, 1.5), red=(1.4, .16, .08))[a.akind]) * a.aura), .5))
            if a.wpn == "axe" and d < .5:                           # топор 1DEX1 чуть подсвечивает его самого
                q = (sol["W"][i] @ np.array([0, .8, .1, 1.]))[:3]
                lt.append((q, 2.6, (.12, .42, .62), .3))
            if a.wpn == "sword":
                q = (sol["W"][i] @ np.array([0, .8, .0, 1.]))[:3]
                lt.append((q, 3.0, (.75, .10, .06), .3))
        fr["tex"] = tex
        fr["gz"] = p["gz"]
        fr["who"] = [a.who for a in acts]
        fr["held"] = [(i, a.wpn) for i, a in enumerate(acts) if a.wpn and tex[i, 3] < .5]
    f = c["tgt"] - c["eye"]
    if fill:                                                        # мягкий заполняющий свет от камеры: лица не чёрные
        q = min(np.linalg.norm(f), 7.)
        r = np.cross(f, (0, 0, 1.)) / max(np.hypot(f[0], f[1]), 1e-3)
        p = c["tgt"] - f / np.linalg.norm(f) * q * .85 + r * q * side + np.array([0, 0, .45 * q])
        w = np.sum((p - c["tgt"]) ** 2)
        k = (.62, .74, .95) if S["name"] != "hall" else (.50, .60, .85)
        lt.append((p, 2.6 * w ** .5, tuple(np.array(fillc or k) * fill * w * 1.25), .35))
    if motes:
        col = (.95, .55, .25) if S["name"] == "hall" else (.55, .85, .95)
        gl.append(fx.motes(ts, c["eye"], f / np.linalg.norm(f), col=col, k=motes))
    fr["smoke"] = np.vstack(sm) if sm else np.zeros((0, 12))
    fr["glow"] = np.vstack(gl) if gl else np.zeros((0, 12))
    fr["ribbon"] = np.vstack(rb) if rb else np.zeros((0, 9))
    db = [np.asarray(q) for q in debris if len(q)]
    fr["debris"] = np.vstack(db) if db else np.zeros((0, 16))
    fr["lights"] = lt
    return fr
