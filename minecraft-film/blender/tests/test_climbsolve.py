"""Проверка climbsolve: бег по ступеням Minecraft (0,5 м вверх и вперёд)
без проникновения ног в ступени. Без Blender:

python3 blender/tests/test_climbsolve.py

Лестница — поле высот: ступень k (центр s = 0,5·k) с верхом 0,5·k. Корень
бежит со скоростью 5,2 м/с (как в s1_170), опоры чередуются. Код выхода 1,
если где-то нога входит в ступень глубже 1 см или опорная стопа не
достаёт до своей ступени больше чем на 1 см."""

import importlib.util
import os
import sys

import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location(
    "climbsolve", os.path.join(HERE, "mcfilm", "climbsolve.py"))
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)


def floor_at(x):
    k = np.floor((np.asarray(x) + 0.25) / 0.5)
    return np.maximum(k, 0) * 0.5


def main():
    bad = 0
    # бег (5,2 м/с, как 1DEX1 в s1_170) — без брони; шаг (1,4 м/с, как
    # стражник в s1_020) — и без брони, и в железных сапогах (+1 px вширь и вниз)
    boots = (3.0 * cs.PX, 1.0 * cs.PX)
    bad += case("бег, скин", 0.215, 34, 0.30, 0.0, (cs.HALF, cs.SOLE))
    bad += case("шаг, скин", 1.4 / 24, 44, 0.40, 0.10, (cs.HALF, cs.SOLE))
    bad += case("шаг, сапоги", 1.4 / 24, 44, 0.40, 0.10, boots)
    print("OK" if not bad else f"ОШИБОК: {bad}")
    return 1 if bad else 0


def case(name, v, n, ahead, behind, geo):
    S = np.arange(n) * v - 0.1
    s0, ds = -0.9, 0.02
    sg = np.arange(s0, 0.9 + 1e-9, ds)
    back, lift = 0.05, 0.06
    treads = [(0.5 * k - back, 0.5 * k) for k in range(0, 20)]

    def first(cond, d):
        return next((i for i in range(n) if cond(i)), d)

    lift0 = first(lambda i: S[i] >= 0.02, 0)
    cont = {"R": [(treads[0], 0, lift0)], "L": [(treads[0], 0, lift0 + 1)]}
    for j, t in enumerate(treads[1:]):
        st = 0.5 * (j + 1)
        fl = first(lambda i: S[i] >= st - ahead, n)
        fo = first(lambda i: S[i] >= st + behind, n + 1)
        cont["R" if j % 2 == 0 else "L"].append((t, fl, max(fo, fl + 1)))

    def target(sd, i):
        c = cont[sd]
        for q, (t, fl, fo) in enumerate(c):
            if fl <= i < fo:
                return 1, t
            nx = c[q + 1] if q + 1 < len(c) else None
            if nx and fo <= i < nx[1]:
                u = (i - fo) / max(nx[1] - fo, 1)
                ux = min(1, max(0, (u - 0.2) / 0.8))
                ux = ux * ux * (3 - 2 * ux)
                uz = min(1, u / 0.6)
                uz = uz * uz * (3 - 2 * uz)
                x = t[0] + (nx[0][0] - t[0]) * ux
                z = t[1] + (nx[0][1] - t[1]) * uz
                fl_ = floor_at(np.array([x - 0.13, x, x + 0.13, x + 0.22])).max()
                return 2, (x, max(z, fl_) + lift * min(1, (1 - u) / 0.25))
        return 0, (0.0, 0.0)

    legs = {}
    for sd in "RL":
        kind = np.zeros(n, int)
        tgt = np.zeros((n, 2))
        prof = np.zeros((n, len(sg)))
        for i in range(n):
            k, t = target(sd, i)
            kind[i] = k
            tgt[i] = (t[0] - S[i], t[1])
            prof[i] = floor_at(S[i] + sg)
        legs[sd] = dict(kind=kind, tgt=tgt, prof=prof, fixed=np.zeros((n, 2)))
    hz_nom = np.clip(S, 0, None) + 0.67 + (geo[1] - cs.SINK)   # сапог длиннее ноги
    return run(name, geo[0], geo[1], hz_nom, legs, s0, ds, n)


def run(name, half, sole, hz_nom, legs, s0, ds, n):
    hz, ang = cs.solve(hz_nom, legs, s0, ds, half=half, sole=sole)
    pen = cs.evaluate(hz, ang, legs, s0, ds)
    bad = 0
    for sd in "RL":
        worst = float(pen[sd].max())
        print(f"{name} {sd}: наибольшее проникновение {worst * 100:.1f} см")
        if worst > 0.01:            # угол сапога ≤ 1 см (проверка шотов — 3 см)
            bad += 1
        # опорная стопа на ступени
        for i in range(n):
            if legs[sd]["kind"][i] != 1:
                continue
            _, _, viol = cs.stance_ik(np.array([hz[i]]), *legs[sd]["tgt"][i])
            if viol[0] > 0.01:          # стопа над ступенью меньше 1 см — не видно
                print(f"{name} {sd} кадр {i}: опора не достаёт на {viol[0] * 100:.1f} см")
                bad += 1
    return bad


if __name__ == "__main__":
    sys.exit(main())
