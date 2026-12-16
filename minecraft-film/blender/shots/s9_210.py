"""s9_210 · Рука (≈4,2 с = 100 кадров). Фаза 4, поле — последний кадр боя.

A (1–100): ночь, поле у кратера. Низко над травой, медленный наезд: в траве
   лежит отрубленная рука Херобрина, пальцы ещё сжимают рукоять — от
   красного меча осталась половина. Из среза тянется тонкий чёрный дым и
   гаснет слабый белый свет. По руке и клинку бьют капли — всё реже: дождь
   стихает: к концу шота струй уже нет.

Рука и обломок — там, где легли в s9_160 (S9.lying_arm: FOREARM_REST,
HILT_REST). Херобрина в кадре нет (он у ворот и уже исчез во взрыве):
нужен только как владелец руки, спрятан с первого кадра.
"""

import math
import random

from mathutils import Vector

from mcfilm import look, particles, sfx
from shots import s5_common as S5
from shots import s9_common as S9

F0, F1 = 1, 100
T_FADE0 = 18            # дождь начинает стихать
T_FADE1 = 92            # почти перестал
CAM_SEED = 210050
UP = Vector((0.0, 0.0, 1.0))


def _bbox_world(ob):
    return [ob.matrix_world @ Vector(c) for c in ob.bound_box]


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "A", [F0], seed=210000, crater=True, rain=0.6,
                               rain_fade=(T_FADE0, T_FADE1, 0.04))
    rnd = random.Random(210)

    # Херобрин — только владелец руки: стоит, где кончился s9_160, и спрятан
    h0 = S9.ground(S9.H160)
    hb = S5.villain("herobrine", frame=F0, loc=tuple(h0), turn=S9.H160_TURN)
    hb.place(F0, tuple(h0), turn=S9.H160_TURN)
    gone = S9.lying_arm(hb, F0 - 2)
    hb.finish()
    S5.hide_from(hb, F0 - 1)
    arm, hilt = gone["arm"], gone["hilt"]

    sc.frame_set(F0)
    bpy.context.view_layer.update()
    cut = S9.FOREARM_REST.translation.copy()     # срез — у локтя (начало кости)
    ab = _bbox_world(arm)
    hbx = _bbox_world(hilt)
    pts = ab + hbx
    c = sum(pts, Vector()) / len(pts)
    top = max(p.z for p in pts)
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), 0.0))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), 0.0))

    # ================= срез: чёрный дым и гаснущий белый свет =================
    particles.smoke("ArmSmoke", tuple(cut + UP * 0.03), (F0, F1), kind="aura_black", rate=2.2,
                    life=(30, 50), rise=0.24, drift=(0.12, 0.04), size=(0.06, 0.34),
                    spread=0.03, camera=view, seed=210020)
    glow = look.point("ArmWound", tuple(cut + UP * 0.05), color=(0.92, 0.95, 1.0),
                         power=0.0, radius=0.05)
    for f in range(F0, F1 + 1, 3):
        k = max(0.0, 1.0 - (f - F0) / (F1 - F0 - 10))
        glow.data.energy = (26.0 + 14.0 * rnd.random()) * k * k
        glow.data.keyframe_insert("energy", frame=f)

    # ================= капли по руке и клинку — всё реже =================
    k = 0
    for f in range(F0, F1 - 4, 2):
        u = 0.0 if f < T_FADE0 else min(1.0, (f - T_FADE0) / (T_FADE1 - T_FADE0))
        if rnd.random() > 0.85 * (1.0 - u) ** 1.5 + 0.04:
            continue
        p = Vector((rnd.uniform(lo.x, hi.x), rnd.uniform(lo.y, hi.y), 0.0))
        # ближайшая точка на руке/рукояти — по высоте их верха
        near = min(pts, key=lambda q: (q.xy - p.xy).length)
        p = Vector((near.x * 0.7 + p.x * 0.3, near.y * 0.7 + p.y * 0.3, top + 0.005))
        particles.dust(f"ArmDrop{k:02d}", tuple(p), f, count=3, radius=0.03, speed=(0.4, 1.0),
                       up=(0.7, 1.4), life=(6, 11), size=(0.02, 0.04),
                       color=(0.7, 0.75, 0.85), camera=view, seed=210100 + k)
        if k % 3 == 0:
            sfx.at(f, "ambient/weather/rain1", pos=tuple(p), vol=0.05, pitch=1.6, var=0.2)
        k += 1

    # ================= камера: низко над травой, медленный наезд =================
    # сбоку-сверху: клинок лежит поперёк кадра, кулак на рукояти, срез с дымом
    # справа (выбрано облётом: с торца руки или вдоль клинка не читается)
    def orbit(az, dist, h):
        r = math.radians(az)
        return c + Vector((math.cos(r) * dist, math.sin(r) * dist, h))
    look.camera_move(cams["A"], [
        (F0, tuple(orbit(125.0, 2.7, 0.85)), tuple(c + UP * 0.1), 32),
        (F1, tuple(orbit(105.0, 1.25, 0.5)), tuple(c + UP * 0.05), 38),
    ], shake=0.002, seed=CAM_SEED, ease="EASE_IN_OUT")
    sfx.at(F0 + 30, "ambient/weather/thunder1", vol=0.12, flat=True, pitch=0.8)

    print(f"S9_210 рука у {tuple(round(v, 2) for v in c)}, срез {tuple(round(v, 2) for v in cut)}, "
          f"капель {k}, дождь стихает {T_FADE0}–{T_FADE1}")
    return dict(frames=(F0, F1))
