"""Проверка физики по всем шотам: оружие и древки не проходят сквозь тела, тела — друг через друга.

check.py [шаг в кадрах] [шот …]"""
import sys
import numpy as np
from scipy.spatial import cKDTree
import assets
import army
import film
import rig

WP = {}
for k in assets.WEAPONS:
    v = assets.weapon_mesh(k)[0][:, :3]
    q = np.unique(np.round(v / .045).astype(int), axis=0) * .045        # редкая сетка точек предмета
    WP[k] = q[np.hypot(q[:, 1], q[:, 2]) > .17]                         # без хвата в кулаке
OWN_OK = {"armR_lo", "armR_up"}


def run(shot, fr):
    sol = fr["sol"]
    bx = rig.boxes(sol)
    names = list(bx)
    n = len(sol["M"])
    C = np.concatenate([bx[k][0] for k in names])
    A = np.concatenate([bx[k][1] for k in names])
    H = np.concatenate([np.broadcast_to(bx[k][2], (n, 3)) for k in names])
    who = np.tile(np.arange(n), len(names))
    part = np.repeat(np.arange(len(names)), n)
    tree = cKDTree(C)

    def inside(pts, eps=.02):
        """→ (номер точки, номер коробки, глубина)."""
        d, j = tree.query(pts, k=12, distance_upper_bound=.5)
        i, m = np.nonzero(np.isfinite(d))
        j = j[i, m]
        l = np.abs(np.einsum("nk,nkj->nj", pts[i] - C[j], A[j]))
        dep = (H[j] - l).min(1)
        o = dep > eps
        return i[o], j[o], dep[o]
    out = {}

    def rep(kind, a, b, pa, dep):
        k = (kind, int(a), int(b), pa)
        out[k] = max(out.get(k, 0), float(dep))
    P, O = [], []
    for k, idx in fr["weapons"].items():
        w = sol["W"][idx]
        P.append(np.einsum("nij,mj->nmi", w[:, :3, :3], WP[k]) + w[:, None, :3, 3])
        O.append(np.repeat(idx, len(WP[k])))
    P, O = np.concatenate([p.reshape(-1, 3) for p in P]), np.concatenate(O)
    for i, j, d in zip(*inside(P)):
        if who[j] == O[i] and names[part[j]] in OWN_OK:
            continue
        rep("оружие", O[i], who[j], names[part[j]], d)
    # древки
    F = fr["flags"]
    s = np.linspace(0, 4.35, 60)
    q = F[:, None, :3] + s[None, :, None] * F[:, None, 4:7]
    fo = np.nonzero(army.BEAR)[0] + 2
    for i, j, d in zip(*inside(q.reshape(-1, 3), .01)):
        o = fo[i // 60]
        if who[j] == o and names[part[j]].startswith("armL"):
            continue
        rep("древко", o, who[j], names[part[j]], d)
    # тело в тело: точки коробок
    g = np.array([(a, b, c) for a in (-.95, 0, .95) for b in (-.95, 0, .95) for c in (-.95, -.33, .33, .95)])
    q = C[:, None] + np.einsum("nij,nmj->nmi", A, g[None] * H[:, None])
    for i, j, d in zip(*inside(q.reshape(-1, 3), .02)):
        a = who[i // len(g)]
        if a != who[j]:
            rep("тело", a, who[j], names[part[i // len(g)]] + "/" + names[part[j]], d)
    return out


if __name__ == "__main__":
    step = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    only = sys.argv[2:]
    film.ID.update({k: i for i, k in enumerate(assets.skins()[1])})
    tot = {}
    for f in range(0, 850, step):
        t = f / 60
        k = film.shot_at(t)
        nm = film.SHOTS[k][0]
        if only and nm not in only:
            continue
        fr = film.make(k)(t)
        for key, d in run(nm, fr).items():
            q = tot.setdefault((nm, *key), [0, 0, []])
            q[0] = max(q[0], d)
            q[1] += 1
            q[2].append(f)
    g = {}
    for k, (d, c, fs) in tot.items():
        hero = "" if min(k[2], k[3]) > 1 else " ГЕРОЙ"
        a = (k[0], k[1], ("сам" if k[2] == k[3] else "чужой") + hero, k[4])
        q = g.setdefault(a, [0, 0, "", ""])
        q[1] += 1
        if d > q[0]:
            q[0], q[2], q[3] = d, f"{k[2]}→{k[3]}", f"{fs[0]}–{fs[-1]}"
    for a in sorted(g, key=lambda a: -g[a][0]):
        d, c, w, fs = g[a]
        print(f"{a[0]:4s} {a[1]:7s} {a[2]:12s} {a[3]:18s} до {d*100:4.1f} см, пар {c}, худшая {w} кадры {fs}")
    print("всего", len(tot))
