"""Лента кадров: still.py ШхВ подкадры выход.jpg колонок шот[:доля,доля…] | время…  (all — все шоты, n кадров: шот*n)"""
import sys
import time
import numpy as np
from PIL import Image, ImageDraw
import rend
import film
import stage
import poses

W, H = map(int, sys.argv[1].split("x"))
NS, out, col = int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
I = {s[0]: i for i, s in enumerate(film.SHOTS)}
L = []
for a in sys.argv[5:]:
    n, _, k = a.partition("*")
    if n in I:
        s = film.SHOTS[I[n]]
        n, _, u = n.partition(":")
        k = int(k or 3)
        L += [(I[n], s[1] + (s[2] - s[1]) * (j + .5) / k) for j in range(k)]
    elif ":" in a:
        n, u = a.split(":")
        s = film.SHOTS[I[n]]
        L += [(I[n], s[1] + (s[2] - s[1]) * float(q)) for q in u.split(",")]
    else:
        L.append((film.shot_at(float(a)), float(a)))
E = rend.Engine(W, H)
stage.SKIN.update(E.skin)
film.ruinscene.DEB["layer"] = E.deb_layer.astype(float)
t0 = time.time()
ims = []
for i, t in L:
    im = Image.fromarray(E.frame(film.make(i), [t + (j + .5) / NS * .5 / 60 for j in range(NS)]))
    if col > 1 or len(L) > 1:
        ImageDraw.Draw(im).text((6, 4), f"{film.SHOTS[i][0]} {t:.2f}", fill=(255, 255, 90))
    ims.append(im)
print(len(L), "кадров", round((time.time() - t0) / len(L), 2), "с/кадр", "| не достали:", poses.BAD)
if len(ims) == 1:
    ims[0].save(out, quality=94)
else:
    r = -(-len(ims) // col)
    S = Image.new("RGB", (W * col, H * r))
    for k, im in enumerate(ims):
        S.paste(im, (k % col * W, k // col * H))
    S.save(out, quality=90)
