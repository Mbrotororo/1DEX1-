"""Просмотр анимации: view.py папка ШхВ подкадры [шот…] [n=кадров на шот] [t=1.2,3.4] — лист кадров + что сквозь что проходит."""
import os
import sys
import time
import numpy as np
from PIL import Image, ImageDraw
import eng
import figure as F
import film667 as film
import play
import scenes_places
import scenes_still

out, size, NS = sys.argv[1], sys.argv[2], int(sys.argv[3])
W, H = map(int, size.split("x"))
A = [a for a in sys.argv[4:] if "=" not in a]
O = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
n = int(O.get("n", 4))
mods = sorted({"sc" + a[1:].split("_")[0] for a in A}) or None
SH, _, _ = film.load(mods)
E = eng.Engine(W, H)
scenes_still.E = E
os.makedirs(out, exist_ok=True)
for name, a, b, s0, mk in SH:
    if A and not any(name == q or (q.endswith("_") and name.startswith(q)) or q == name.split("_")[0] for q in A):
        continue
    t0 = time.time()
    f = mk()
    t1 = time.time()
    T = [float(x) for x in O["t"].split(",")] if "t" in O else [a - s0 + (b - a) * (i + .5) / n for i in range(n)]
    ims, bad = [], {}
    for t in T:
        play.CHECK.clear()
        if getattr(f, "flat", False):
            ims.append((t, f(t, W, H)))
            continue
        im = E.frame(f, [t + (i + .5) / NS * .5 / 60 for i in range(NS)])
        ims.append((t, f.over(t, im) if hasattr(f, "over") else im))
        L, seen = [], set()
        for ac, so, w in play.CHECK:
            if id(ac) not in seen:
                seen.add(id(ac))
                L.append((ac.name + "#" + str(len(L)), so, w))
        S = f(t)["set"]["name"]
        for q in F.clash([(k, so, 0) for k, so, w in L], [(w, so["W"][0], k) for k, so, w in L if w], E.solid[S]):
            key = tuple(str(z) for z in q[:4])
            if key not in bad or bad[key][0] < q[-1]:
                bad[key] = (q[-1], t)
    c = int(np.ceil(np.sqrt(len(ims)))) if len(ims) != 4 else 2
    r = int(np.ceil(len(ims) / c))
    sh = Image.new("RGB", (c * W, r * H))
    for i, (t, im) in enumerate(ims):
        q = Image.fromarray(im)
        ImageDraw.Draw(q).text((4, 2), f"{name} {t:.2f}", fill=(255, 255, 0))
        sh.paste(q, (i % c * W, i // c * H))
    sh.save(os.path.join(out, name + ".jpg"), quality=88)
    print(f"{name}  сборка {t1 - t0:.1f}  кадр {(time.time() - t1) / len(ims):.2f} с", flush=True)
    for k, (d, t) in sorted(bad.items(), key=lambda q: -q[1][0])[:10]:
        print(f"     задевает {d} см  t={t:.2f}", *k)
