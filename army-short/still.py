"""Проверочные кадры: still.py ШхВ подкадры папка время|шот:доля …"""
import sys
import time
import numpy as np
import engine
import film

W, H = map(int, sys.argv[1].split("x"))
NS, out = int(sys.argv[2]), sys.argv[3]
E = engine.Engine(W, H)
E.sky(15., .31)
film.ID.update(E.skin_id)
for a in sys.argv[4:]:
    if ":" in a:
        n, u = a.split(":")
        s = film.NAMES[n]
        b1 = min(s[2], 33.5)
        t = film.bt(s[1]) + (b1 - s[1]) * film.B * float(u)
        k = film.SHOTS.index(s)
    else:
        t = float(a)
        k = film.shot_at(t)
    t0 = time.time()
    im = E.frame(film.make(k), [t + i / NS * .5 / 60 for i in range(NS)])
    engine.save(im, f"{out}/{film.SHOTS[k][0]}_{t:06.3f}.png")
    print(film.SHOTS[k][0], round(t, 3), round(time.time() - t0, 2), flush=True)
