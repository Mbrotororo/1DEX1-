"""Проверочные кадры: still.py ШхВ подкадры папка имя:доля | имя@время …"""
import sys
import time
import rend
import film
import stage

W, H = map(int, sys.argv[1].split("x"))
NS, out = int(sys.argv[2]), sys.argv[3]
E = rend.Engine(W, H)
stage.SKIN.update(E.skin)
S = {s[0]: s for s in film.SHOTS}
C = {}
for a in sys.argv[4:]:
    if ":" in a:
        n, u = a.split(":")
        t = film.bt(S[n][1]) + (S[n][2] - S[n][1]) * film.B * float(u)
    else:
        n, t = a.split("@")
        t = float(t)
    if n not in C:
        C[n] = S[n][3]()
    t0 = time.time()
    im = E.frame(C[n], [t + i / NS * .5 / 60 for i in range(NS)])
    rend.save(im, f"{out}/{n}_{t:06.3f}.png")
    print(n, round(t, 3), round(time.time() - t0, 2), "с", flush=True)
