"""Физика твёрдых предметов: выбитый или брошенный меч, топор, щит, копьё.

Предмет — твёрдое тело: масса, тензор инерции по его вершинам, точки опоры —
крайние точки меша (кончик клинка, навершие, концы гарды, обе плоскости).
Шаг за шагом (8 подшагов на кадр): тяжесть, сопротивление воздуха, удары о
настоящие блоки мира и рельеф (solid.Solid) — импульс в точке касания с
упругостью и трением. От этого предмет кувыркается, бьётся кончиком,
отскакивает, катится и ложится плашмя сам. Результат — ключи на каждый кадр
(место + кватернион), рендеру ничего считать не надо.

    from mcfilm import physics
    physics.release(sword, frame, vel=(2, 0, 3), spin=(0, 9, 2))   # из руки
"""

import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

from . import sfx
from .solid import Solid

FPS = 24
G = 9.81 * 1.3            # чуть тяжелее настоящей: в кадре 24 к/с так читается вес
SUB = 8                   # подшагов на кадр


# ------------------------------------------------------------------ форма тела
def _shape(ob):
    """→ (центр масс в осях объекта (м, с масштабом), точки опоры относительно
    центра масс, диагональ инерции (на единицу массы), поворот главных осей)."""
    sc = ob.matrix_world.to_scale()
    if ob.type == "MESH" and len(ob.data.vertices) >= 4:
        pts = [Vector((v.co.x * sc.x, v.co.y * sc.y, v.co.z * sc.z)) for v in ob.data.vertices]
    else:
        pts = [Vector((c[0] * sc.x, c[1] * sc.y, c[2] * sc.z)) for c in ob.bound_box]
    com = sum(pts, Vector()) / len(pts)
    rel = [p - com for p in pts]
    # тензор инерции облака вершин (масса 1, вершины ~ равномерно по предмету)
    I = Matrix(((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
    for r in rel:
        rr = r.dot(r)
        for i in range(3):
            for j in range(3):
                I[i][j] += (rr if i == j else 0.0) - r[i] * r[j]
    n = len(rel)
    for i in range(3):
        for j in range(3):
            I[i][j] /= n
    # опоры: крайние точки по 26 направлениям (кончик, навершие, гарда, плоскости)
    dirs = []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                if (x, y, z) != (0, 0, 0):
                    dirs.append(Vector((x, y, z)).normalized())
    sup = []
    for d in dirs:
        best = max(rel, key=lambda r: r.dot(d))
        if all((best - s).length > 0.01 for s in sup):
            sup.append(best.copy())
    # ещё точки вдоль самой длинной оси — чтобы клинок не «проваливался» серединой
    ext = max(rel, key=lambda r: r.length)
    axis = ext.normalized()
    proj = sorted(rel, key=lambda r: r.dot(axis))
    for k in range(1, 6):
        r = proj[int(k / 6 * (len(proj) - 1))]
        if all((r - s).length > 0.03 for s in sup):
            sup.append(r.copy())
    # маленький минимум инерции: у плоского спрайта одна ось почти нулевая
    for i in range(3):
        I[i][i] = max(I[i][i], 1e-4)
    return com, sup, I


def _inv(I):
    try:
        return I.inverted()
    except ValueError:
        return Matrix.Identity(3)


# ------------------------------------------------------------------ симуляция
class _Ground:
    """Твёрдое ли место + нормаль поверхности по пересечённой грани блока."""

    def __init__(self, floor=None):
        self.s = Solid()
        self.floor = floor

    def hit(self, p):
        if self.floor is not None and p.z < self.floor:
            return True
        return self.s.at(p.x, p.y, p.z) is not None

    def normal(self, p_in, p_prev):
        """Нормаль и глубина: по какой оси точка вошла в твёрдое (сверху — пол)."""
        cand = []
        for ax, sgn in ((2, 1), (0, 1), (0, -1), (1, 1), (1, -1), (2, -1)):
            d = Vector((0.0, 0.0, 0.0))
            d[ax] = sgn
            # выход наружу по этой оси (до 0,5 м)
            t = 0.0
            while t < 0.5 and self.hit(p_in + d * t):
                t += 0.02
            if t < 0.5:
                # точнее
                lo, hi = max(0.0, t - 0.02), t
                for _ in range(6):
                    mid = (lo + hi) / 2
                    if self.hit(p_in + d * mid):
                        lo = mid
                    else:
                        hi = mid
                # откуда пришли: грань со стороны прошлого положения — дешевле
                came = (p_prev - p_in).dot(d) > 0
                cand.append((hi - (0.08 if came else 0.0) - (0.04 if ax == 2 and sgn > 0 else 0),
                             d, hi))
        if not cand:
            return Vector((0.0, 0.0, 1.0)), 0.0
        cand.sort(key=lambda c: c[0])
        _, d, depth = cand[0]
        return d, depth


def simulate(ob, frame, p0, q0, v0, w0, *, shape=None, f_max=None, bounce=0.32,
             friction=0.4, floor=None, sound=None, vol=0.7, seed=0):
    """Полёт и падение тела. p0 — центр масс (мир), q0 — поворот (Quaternion),
    v0, w0 — скорость (м/с) и угловая скорость (рад/с, мир). Ставит ключи на
    объект ob (место начала координат + кватернион) с кадра frame.
    → кадр, когда тело успокоилось (или f_max)."""
    rnd = random.Random(seed)
    com, sup, Ib = shape or _shape(ob)
    Ib_inv = _inv(Ib)
    f_max = f_max or frame + 5 * FPS
    ground = _Ground(floor)
    p, q = Vector(p0), Quaternion(q0).normalized()
    v, w = Vector(v0), Vector(w0)
    dt = 1.0 / FPS / SUB
    keys = []
    still = 0
    rest_f = None
    last_snd = -99
    q_prev = q.copy()

    def put(f):
        nonlocal q_prev
        qq = q.copy()
        if qq.dot(q_prev) < 0:
            qq.negate()
        q_prev = qq
        R = qq.to_matrix()
        keys.append((f, p - R @ com, qq))

    put(frame)
    f = frame
    while f < f_max:
        f += 1
        if rest_f is None:
            for _s in range(SUB):
                R = q.to_matrix()
                Iinv = R @ Ib_inv @ R.transposed()
                v.z -= G * dt
                v *= (1.0 - 0.08 * dt)
                w *= (1.0 - 0.25 * dt)
                p_old = p.copy()
                R_old = R
                # шаг
                p = p + v * dt
                wl = w.length
                if wl > 1e-6:
                    q = (Quaternion(w / wl, wl * dt) @ q).normalized()
                R = q.to_matrix()
                Iinv = R @ Ib_inv @ R.transposed()
                # касания: самая глубокая точка решается первой, 2 прохода
                hits = []
                for r_b in sup:
                    x = p + R @ r_b
                    if ground.hit(x):
                        x_old = p_old + R_old @ r_b
                        n, depth = ground.normal(x, x_old)
                        hits.append((depth, r_b, n))
                if not hits:
                    continue
                hits.sort(key=lambda h: -h[0])
                # вытолкнуть из стены/пола
                depth, _, n = hits[0]
                p = p + n * depth * 0.85
                for _it in range(2):
                    for depth, r_b, n in hits:
                        r = R @ r_b
                        vp = v + w.cross(r)
                        vn = vp.dot(n)
                        if vn >= 0:
                            continue
                        e = bounce if vn < -1.2 else bounce * max(0.0, (-vn - 0.4) / 0.8)
                        k = 1.0 + n.dot((Iinv @ r.cross(n)).cross(r))
                        j = -(1.0 + e) * vn / k
                        v = v + n * j
                        w = w + Iinv @ r.cross(n * j)
                        # трение
                        vp = v + w.cross(r)
                        vt = vp - n * vp.dot(n)
                        sp = vt.length
                        if sp > 1e-5:
                            t = vt / sp
                            kt = 1.0 + t.dot((Iinv @ r.cross(t)).cross(r))
                            jt = min(sp / kt, friction * j)
                            v = v - t * jt
                            w = w - Iinv @ r.cross(t * jt)
                        if sound and -vn > 1.6 and f - last_snd > 3:
                            sfx.at(f, sound, pos=tuple(p), vol=vol * min(1.0, -vn / 5.0),
                                   pitch=rnd.uniform(0.9, 1.15))
                            last_snd = f
                # покой: тело лежит и почти не движется
            if v.length < 0.06 and w.length < 0.3:
                still += 1
            else:
                still = 0
            if still >= 10:
                rest_f = f - 9
        put(f)
        if rest_f is not None and f >= rest_f:
            break

    # ключи
    ob.rotation_mode = "QUATERNION"
    for fr, loc, qq in keys:
        ob.location = loc
        ob.rotation_quaternion = qq
        ob.keyframe_insert("location", frame=fr)
        ob.keyframe_insert("rotation_quaternion", frame=fr)
    from . import tex
    for fc in tex.fcurves(ob):
        if fc.data_path in ("location", "rotation_quaternion"):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return rest_f or f_max


# ------------------------------------------------------------------ из руки
def _free_copy(ob, frame, suffix="_free"):
    """Копия предмета в мире на месте ob в кадре frame (ob прячется)."""
    from shots import s5_common as S5     # key_visible
    sc = bpy.context.scene
    sc.frame_set(frame)
    mw = ob.matrix_world.copy()
    free = ob.copy()
    free.animation_data_clear()
    free.name = ob.name + suffix
    for c in ob.users_collection:
        c.objects.link(free)
    free.parent = None
    free.constraints.clear()
    free.matrix_world = mw
    S5.key_visible(ob, frame, False)
    S5.key_visible(free, frame, True)
    return free, mw


def hand_velocity(ob, frame, back=2):
    """Скорость предмета в руке перед кадром frame (м/с, мир) — чтобы брошенный
    летел с той скоростью, с какой его вела рука."""
    sc = bpy.context.scene
    sc.frame_set(frame - back)
    a = ob.matrix_world.translation.copy()
    sc.frame_set(frame)
    b = ob.matrix_world.translation.copy()
    return (b - a) * (FPS / back)


def release(ob, frame, *, vel=None, add=(0.0, 0.0, 0.0), spin=None, sound="auto",
            vol=0.7, f_max=None, seed=0, inherit=1.0):
    """Предмет вылетает из руки (выбит, выброшен, выпал) в кадре frame и дальше
    живёт по физике. vel — начальная скорость центра (м/с); без неё — скорость
    руки (inherit — доля) + add. spin — угловая скорость (рад/с, мир); без
    неё — случайный кувырок. → (копия в мире, кадр покоя)."""
    rnd = random.Random(seed)
    v0 = Vector(vel) if vel is not None else hand_velocity(ob, frame) * inherit + Vector(add)
    free, mw = _free_copy(ob, frame)
    shape = _shape(free)
    com = shape[0]
    q0 = mw.to_quaternion()
    # масштаб со знаком: у предмета в левой руке матрица зеркальная (to_scale < 0)
    sc = mw.to_scale()

    def _div(c, s):
        return c / (s if abs(s) > 1e-6 else math.copysign(1e-6, s))
    p0 = mw @ Vector((_div(com.x, sc.x), _div(com.y, sc.y), _div(com.z, sc.z)))
    if spin is None:
        spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        spin = spin.normalized() * rnd.uniform(4.0, 9.0)
    if sound == "auto":
        sound = metal_sound(ob)
    free.scale = mw.to_scale()
    rest = simulate(free, frame, p0, q0, v0, Vector(spin), shape=shape, f_max=f_max,
                    sound=sound, vol=vol, seed=seed)
    return free, rest


def aim(p0, land, frames):
    """Начальная скорость, чтобы центр попал из p0 в land за frames кадров."""
    T = max(frames, 1) / FPS
    d = Vector(land) - Vector(p0)
    return Vector((d.x / T, d.y / T, d.z / T + 0.5 * G * T))


def metal_sound(ob):
    """Чем звенит предмет о камень."""
    n = ob.name.lower()
    if "shield" in n:
        return "item/shield/block"
    if any(k in n for k in ("bow", "book", "stick", "staff", "lance", "spear", "trident")):
        return "dig/wood"
    return "random/anvil_land"
