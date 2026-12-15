"""Ноги на ступенях без проникновений: подбор высоты таза и углов ног.

Плоская модель в плоскости шага (вперёд-вверх) для каждой ноги: бедро и
голень — коробки шириной 4 px, пол — профиль высот вдоль «вперёд» под
этой ногой (ступени — поле высот). Опорная нога — двухзвенная IK к стопе на
ступени; переносимая — любые углы из сетки (бедро −40…115°, колено 0…155°).

Сначала динамическим программированием по кадрам выбирается высота таза
(штрафы: проникновение ≫ недотянутая опора > отход от намеченного пути
стопы > отход таза от нормы > рывки таза), потом — углы каждой
переносимой ноги (те же штрафы + рывки суставов). Только numpy: модуль
проверяется без Blender (tests/test_climbsolve.py)."""

import math

import numpy as np

PX = 0.0586
L = 6 * PX                 # бедро и голень по 6 px
HALF = 2.25 * PX           # полуширина ноги со вторым слоем скина (штаны)
SOLE = 0.25 * PX           # насколько слой ниже конца кости (подошва)
SINK = 0.25 * PX           # подошва внешнего слоя на столько в опоре (как у стоящего)

PEN_W = 2.0e4              # 1 см проникновения — 200
REACH_W = 2.0e4            # 1 см недотянутой опоры — 200
TRACK_W = 40.0             # отход стопы от намеченного пути, на м²
HIP_W = 30.0               # отход таза от нормы, на м²
HIP_DZ_W = 400.0           # рывок таза между кадрами, на м²
JOINT_W = 0.6              # рывок сустава между кадрами, на рад²

A_GRID = np.radians(np.arange(-40.0, 116.0, 5.0))
B_GRID = np.radians(np.arange(0.0, 156.0, 5.0))
AA, BB = (g.ravel() for g in np.meshgrid(A_GRID, B_GRID, indexing="ij"))

_T = np.linspace(0.0, 1.0, 7)


GEO = {"half": HALF, "sole": SOLE}     # solve() подменяет на размеры своей ноги


def leg_points(hz, a, b):
    """Точки коробок ноги (s вперёд от бедра, z) для углов a (бедро от
    вертикали вперёд), b (сгиб колена); hz, a, b — массивы одной формы.
    Голень — до подошвы (на GEO["sole"] ниже конца кости).
    Возвращает (s, z) формы (..., P)."""
    hz, a, b = np.broadcast_arrays(np.asarray(hz, float), np.asarray(a, float),
                                   np.asarray(b, float))
    half, sole = GEO["half"], GEO["sole"]
    c = a - b
    ks, kz = L * np.sin(a), hz - L * np.cos(a)
    fs, fz = ks + (L + sole) * np.sin(c), kz - (L + sole) * np.cos(c)
    pts_s, pts_z = [], []
    for (s0, z0, s1, z1, ang) in ((0.0, hz, ks, kz, a), (ks, kz, fs, fz, c)):
        ns, nz = np.cos(ang), np.sin(ang)          # поперёк коробки
        for t in _T:
            for w in (-half, 0.0, half):
                pts_s.append(s0 + (s1 - s0) * t + w * ns)
                pts_z.append(z0 + (z1 - z0) * t + w * nz)
    return np.stack(pts_s, -1), np.stack(pts_z, -1)


def penetration(ps, pz, prof, s0, ds):
    """Наибольшая глубина точек под полом (м, ≥ 0) по последней оси;
    SINK (подошва внешнего слоя в опоре, как у стоящего) — не в счёт."""
    i = np.clip(np.floor((ps - s0) / ds).astype(int), 0, len(prof) - 2)
    floor = np.maximum(prof[i], prof[i + 1])
    return np.maximum(floor - pz - SINK - 0.002, 0.0).max(-1)


def stance_ik(hz, fs, fz):
    """IK опорной ноги: стопа (fs вперёд от бедра, fz — верх ступени),
    нижний угол подошвы — на SINK ниже верха ступени. Возвращает a, b,
    недотяг (м)."""
    hz = np.asarray(hz, float)
    half, sole = GEO["half"], GEO["sole"]
    shin = np.zeros_like(hz)
    for _ in range(4):
        down = hz - (fz + sole * np.cos(shin) + half * np.abs(np.sin(shin)) - SINK + 0.004)
        d = np.hypot(fs, down)
        dd = np.clip(d, 0.12, 2 * L * 0.999)
        phi = np.arctan2(fs, down)
        alpha = np.arccos(dd / (2 * L))
        shin = phi - alpha
    a = np.minimum(phi + alpha, math.radians(125))
    return a, 2 * alpha, np.maximum(d - 2 * L * 0.999, 0.0)


def solve(hz_nom, legs, s0, ds, *, dz_lo=-0.25, dz_hi=0.15, dz_step=0.01,
          half=HALF, sole=SOLE):
    """hz_nom — (n,) нормальная высота бедренного сустава по кадрам.
    legs — {"R"/"L": dict(kind=(n,) 0 нет/1 опора/2 перенос/3 углы заданы,
                          tgt=(n, 2) стопа (s, z), prof=(n, m) пол,
                          fixed=(n, 2) углы a, b для kind 3)}.
    kind 3 — нога ходьбы (её не меняем), но таз выбирается и с её учётом.
    Возвращает hz (n,) и {сторона: (a, b) массивы (n,), NaN где kind 0/3}."""
    GEO["half"], GEO["sole"] = half, sole
    hz_nom = np.asarray(hz_nom, float)
    n = len(hz_nom)
    offs = np.arange(dz_lo, dz_hi + 1e-9, dz_step)
    H = hz_nom[:, None] + offs[None, :]                     # (n, k)
    cost = HIP_W * offs[None, :] ** 2 + np.zeros((n, len(offs)))
    for sd, lg in legs.items():
        kind, tgt, prof = lg["kind"], lg["tgt"], lg["prof"]
        for i in range(n):
            if kind[i] == 1:
                a, b, viol = stance_ik(H[i], tgt[i, 0], tgt[i, 1])
                ps, pz = leg_points(H[i], a, b)
                pen = penetration(ps, pz, prof[i], s0, ds)
                cost[i] += PEN_W * pen + REACH_W * viol
            elif kind[i] == 2:
                cost[i] += _swing_cost(H[i][:, None], AA[None, :], BB[None, :],
                                       tgt[i], prof[i], s0, ds).min(-1)
            elif kind[i] == 3:
                fa, fb = lg["fixed"][i]
                ps, pz = leg_points(H[i], np.full(len(offs), fa), np.full(len(offs), fb))
                cost[i] += PEN_W * penetration(ps, pz, prof[i], s0, ds)
    # высота таза: DP с плавностью
    k = len(offs)
    acc = cost[0].copy()
    back = np.zeros((n, k), int)
    trans = HIP_DZ_W * (offs[:, None] - offs[None, :]) ** 2   # [пред, тек]
    for i in range(1, n):
        tot = acc[:, None] + trans
        back[i] = tot.argmin(0)
        acc = tot.min(0) + cost[i]
    j = int(acc.argmin())
    sel = [j]
    for i in range(n - 1, 0, -1):
        j = back[i, j]
        sel.append(j)
    sel = sel[::-1]
    hz = np.array([H[i, sel[i]] for i in range(n)])
    # углы ног: DP по сетке у переносимой, одна точка у опорной
    out = {}
    for sd, lg in legs.items():
        kind, tgt, prof = lg["kind"], lg["tgt"], lg["prof"]
        A = np.full(n, np.nan)
        B = np.full(n, np.nan)
        i = 0
        while i < n:
            if kind[i] in (0, 3):
                i += 1
                continue
            j0 = i
            while i < n and kind[i] in (1, 2):
                i += 1
            states, costs = [], []
            for f in range(j0, i):
                if kind[f] == 1:
                    a, b, _ = stance_ik(np.array([hz[f]]), tgt[f, 0], tgt[f, 1])
                    states.append((a, b))
                    costs.append(np.zeros(1))
                else:
                    states.append((AA, BB))
                    costs.append(_swing_cost(np.full(AA.shape, hz[f]), AA, BB, tgt[f],
                                             prof[f], s0, ds))
            acc = costs[0]
            backs = []
            for f in range(1, len(states)):
                pa, pb = states[f - 1]
                ca, cb = states[f]
                tr = JOINT_W * ((pa[:, None] - ca[None, :]) ** 2 + (pb[:, None] - cb[None, :]) ** 2)
                tot = acc[:, None] + tr
                backs.append(tot.argmin(0))
                acc = tot.min(0) + costs[f]
            jj = int(acc.argmin())
            for f in range(len(states) - 1, -1, -1):
                A[j0 + f] = states[f][0][jj]
                B[j0 + f] = states[f][1][jj]
                if f > 0:
                    jj = backs[f - 1][jj]
        out[sd] = (A, B)
    return hz, out


def _swing_cost(hz, a, b, tgt, prof, s0, ds):
    ps, pz = leg_points(hz, a, b)
    pen = penetration(ps, pz, prof, s0, ds)
    c = a - b               # tgt — конец кости (как у опорной), не подошва
    fs = L * np.sin(a) + L * np.sin(c)
    fz = hz - L * np.cos(a) - L * np.cos(c)
    return PEN_W * pen + TRACK_W * ((fs - tgt[0]) ** 2 + (fz - tgt[1]) ** 2)


def evaluate(hz, ang, legs, s0, ds):
    """Проверка решения: {сторона: (n,) проникновение, м}."""
    res = {}
    for sd, lg in legs.items():
        A, B = ang[sd]
        pen = np.zeros(len(hz))
        for i in range(len(hz)):
            if np.isnan(A[i]):
                continue
            ps, pz = leg_points(np.array(hz[i]), np.array(A[i]), np.array(B[i]))
            pen[i] = penetration(ps, pz, lg["prof"][i], s0, ds)
        res[sd] = pen
    return res
