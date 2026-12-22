"""Проверка физики: оружие и тела не проходят друг через друга, оружие не уходит в пол, стопы на земле.

check.py [шаг в 1/60 с] [шот …]"""
import sys
import numpy as np
import film
import gear
import rig
import stage

WP = {}
for k, (im, grip, px, gl, tr) in gear.weapons().items():
    v = gear.item_mesh(im, grip, px)[0][12:, :3]
    q = np.unique(np.round(v / .04).astype(int), axis=0) * .04
    WP[k] = q[np.hypot(q[:, 1], q[:, 2]) > .16]
OWN_OK = {"armR_lo", "armR_up"}


def run(fr):
    sol = fr["sol"]
    out = {}
    if sol is None:
        return out
    bx = rig.boxes(sol)
    n = len(sol["M"])
    who = fr["who"]
    skip = fr.get("ghost", ())

    def dep(pts, k, i):
        c, a, h = bx[k][0][i], bx[k][1][i], bx[k][2]
        l = np.abs((pts - c) @ a)
        return float((h - l).min(1).max())

    def rep(kind, a, b, part, d, eps):
        if d > eps:
            q = (kind, a, b, part)
            out[q] = max(out.get(q, 0), d)
    for i, k in fr["held"]:
        W = sol["W"][i]
        P = WP[k] @ W[:3, :3].T + W[:3, 3]
        rep("в пол", who[i], "", k, fr["gz"][i] - float(P[:, 2].min()), .05)
        for j in range(n):
            if (i, j) in skip:
                continue
            for part in bx:
                if i == j and part in OWN_OK or i == j and part == "armL_lo":
                    continue
                rep("оружие", who[i], who[j], part, dep(P, part, j), .025)
    g = np.array([(a, b, c) for a in (-.95, 0, .95) for b in (-.95, 0, .95) for c in (-.95, -.33, .33, .95)])
    for i in range(n):
        for j in range(n):
            if i == j or np.hypot(*(sol["M"][i, 0, :2, 3] - sol["M"][j, 0, :2, 3])) > 2.4 or (i, j) in skip:
                continue
            for a in bx:
                P = bx[a][0][i] + (g * bx[a][2]) @ bx[a][1][i].T
                for b in bx:
                    rep("тело", who[i], who[j], a + "/" + b, dep(P, b, j), .03)
    for i in range(n):                                              # своя левая рука не в своей голове
        P = bx["armL_lo"][0][i] + (g * bx["armL_lo"][2]) @ bx["armL_lo"][1][i].T
        rep("рука в лице", who[i], who[i], "armL_lo/head", dep(P, "head", i), .03)
    for i in range(n):                                              # стопы: не в полу
        for s in ("legR_lo", "legL_lo"):
            P = bx[s][0][i] + (g * bx[s][2]) @ bx[s][1][i].T
            rep("нога в полу", who[i], "", s, fr["gz"][i] - float(P[:, 2].min()), .07)
    return out


if __name__ == "__main__":
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 2
    only = sys.argv[2:]
    stage.SKIN.update({k: 0 for w in ("hero", "ten", "reap", "red") for k in (f"{w}_calm", f"{w}_mad", f"{w}_slit", f"{w}_wide", f"{w}_shut")}, dex=0, dex_blink=0)
    tot = {}
    for i, s in enumerate(film.SHOTS):
        if only and s[0] not in only:
            continue
        f = film.make(i)
        for t in np.arange(s[1], s[2], step / 60):
            for k, d in run(f(t)).items():
                q = tot.setdefault((s[0], *k), [0, []])
                if d > q[0]:
                    q[0] = d
                q[1].append(t)
        for a in getattr(f, "tracks", ()):
            pass
    for k in sorted(tot, key=lambda k: (k[0], -tot[k][0])):
        d, ts = tot[k]
        print(f"{k[0]:4s} {k[1]:11s} {k[2]}→{k[3]:5s} {k[4]:16s} {d*100:5.1f} см  {ts[0]:.2f}–{ts[-1]:.2f} ({len(ts)})")
    import poses
    print("всего", len(tot), "| не достали:", poses.BAD)
