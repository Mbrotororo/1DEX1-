"""Взрывы и обломки: кубики-блоки с физикой (падают на настоящие блоки и
землю, отскакивают, кувыркаются и ложатся), вспышка, огненные спрайты
explosion_* из игры, дым, звук.

    from mcfilm import debris
    debris.explosion("GateBoom", (0.5, -36.5, Z + 2), 300, power=1.6,
                     textures=["spruce_planks", "stone_bricks"], camera=view)
"""

import math
import random

import bpy
import numpy as np

from . import blocks, blood, look, particles, sfx

FPS = 24


def _cube(texname):
    """Кубик 1×1×1 м с текстурой блока на всех гранях (середина — в нуле)."""
    key = f"debris_{texname}"
    me = bpy.data.meshes.get(key)
    if me is not None:
        return me
    m = blocks.block_material(texname)
    mesh = blocks._Mesh()
    full = {f: (0, 0, 16, 16) for f in ("+x", "-x", "+y", "-y", "+z", "-z")}
    blocks._box_px(mesh, (-0.5, -0.5, -0.5), (0, 0, 0), (16, 16, 16), full, m)
    ob = mesh.build(key + "_proto")
    me = ob.data
    me.name = key
    bpy.data.objects.remove(ob)
    return me


def blast(name, origin, frame, *, textures=("stone_bricks",), count=24, speed=(4.0, 11.0),
          up=0.55, direction=None, spread=70.0, size=(0.12, 0.32), life=4.0, seed=0,
          floor=None, collection=None):
    """Обломки разлетаются из origin. direction — главный вектор (или во все
    стороны с подъёмом up), spread — разброс (°). Кубики кувыркаются в полёте
    и лежат после остановки. Возвращает объекты."""
    rnd = random.Random(seed)
    coll = collection or blood._coll(f"Debris_{name}")
    w = blood._World(floor)
    f_max = frame + int(life * FPS)
    d0 = None if direction is None else np.array(direction, float) / np.linalg.norm(direction)
    out = []
    for k in range(count):
        if d0 is None:
            th = rnd.uniform(0, 2 * math.pi)
            dz = rnd.uniform(up * 0.4, 1.0)
            dirk = np.array((math.cos(th) * math.sqrt(1 - dz * dz),
                             math.sin(th) * math.sqrt(1 - dz * dz), dz))
        else:
            t1 = np.cross(d0, (0, 0, 1)) if abs(d0[2]) < 0.95 else np.cross(d0, (1, 0, 0))
            t1 /= np.linalg.norm(t1)
            t2 = np.cross(d0, t1)
            a = math.radians(spread) * math.sqrt(rnd.random())
            ph = rnd.uniform(0, 2 * math.pi)
            dirk = d0 * math.cos(a) + (t1 * math.cos(ph) + t2 * math.sin(ph)) * math.sin(a)
            dirk[2] += up * rnd.uniform(0.3, 1.0)
            dirk /= np.linalg.norm(dirk)
        s = rnd.uniform(*size)
        v = dirk * rnd.uniform(*speed)
        p0 = np.array(origin, float) + dirk * rnd.uniform(0.05, 0.4)
        fb = frame + rnd.randint(0, 1)
        frames, pos, land, _n, _c = blood._simulate(w, p0, v, s / 2, fb, f_max, rnd,
                                                    bounce=0.3)
        me = _cube(textures[k % len(textures)])
        ob = bpy.data.objects.new(f"{name}_{k:03d}", me)
        coll.objects.link(ob)
        fr = np.array(frames, float)
        for i in range(3):
            blood._key_array(ob, "location", i, fr, pos[:, i])
        # кувыркается, пока летит; после остановки — лежит как лёг
        spin = [rnd.uniform(-1, 1) * rnd.uniform(6, 18) for _ in range(3)]
        rest = len(frames)
        for i in range(1, len(pos)):
            if np.allclose(pos[i], pos[i - 1], atol=1e-5) and i > 2:
                rest = i
                break
        ang = np.zeros((len(frames), 3))
        for i in range(len(frames)):
            t = min(i, rest) / FPS
            ang[i] = [spin[j] * t for j in range(3)]
        if rest < len(frames):
            # лечь на грань: ближайший угол, кратный 90°
            snap = np.round(ang[rest] / (math.pi / 2)) * (math.pi / 2)
            for i in range(rest, len(frames)):
                ang[i] = snap
        for i in range(3):
            blood._key_array(ob, "rotation_euler", i, fr, ang[:, i])
        for i in range(3):
            blood._key_array(ob, "scale", i, np.array([fb - 1, fb], float),
                             np.array([0.0, s]), interp="CONSTANT")
        out.append(ob)
    return out


def explosion(name, origin, frame, *, power=1.0, textures=("stone_bricks",), count=None,
              direction=None, camera=None, seed=0, light=True, smoke=True):
    """Взрыв TNT: белая вспышка (свет), огненные спрайты, дым, обломки, звук."""
    rnd = random.Random(seed)
    cam = camera or particles.auto_view()
    out = {}
    if light:
        L = look.point(f"{name}_flash", origin, color=(1.0, 0.85, 0.6), power=0.0,
                       radius=0.6)
        for fr, e in ((frame - 1, 0.0), (frame, 60000.0 * power), (frame + 3, 18000.0 * power),
                      (frame + 12, 2500.0 * power), (frame + 30, 0.0)):
            L.data.energy = e
            L.data.keyframe_insert("energy", frame=fr)
        out["light"] = L
    out["fire"] = particles.burst(f"{name}_fire", origin, frame, kind="explosion",
                                  count=int(10 * power) + 4, speed=(1.0, 3.5 * power),
                                  life=(10, 18), size=(1.1 * power, 1.9 * power),
                                  gravity=0.8, camera=cam, seed=seed, radius=0.4 * power)
    if smoke:
        out["smoke"] = particles.burst(f"{name}_smoke", origin, frame + 4, kind="dark_smoke",
                                       count=int(12 * power) + 4, speed=(0.6, 2.2 * power),
                                       life=(40, 70), size=(0.8 * power, 2.6 * power),
                                       gravity=0.6, camera=cam, seed=seed + 1,
                                       radius=0.6 * power)
    out["debris"] = blast(name, origin, frame, textures=textures,
                          count=count or int(22 * power), speed=(4.0, 10.0 * power),
                          direction=direction, seed=seed + 2)
    sfx.at(frame, f"random/explode{rnd.randint(1, 4)}", pos=origin, vol=1.0)
    return out
