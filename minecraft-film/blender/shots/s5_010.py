"""s5_010 · Армия выходит из леса (10 с = 240 кадров). Музыка «Five Armies».

A (1–120): со стены у ворот, через бойницу, за плечом рыцаря-лучника: внизу
лес под красной луной. Из-за деревьев загораются зелёные глаза — орда зомби
и скелеты выходят на дорогу, впереди — команда Херобрина (белые глаза).
B (121–240): камера на площадке перед воротами, у самой земли. Из-за гребня
дороги поднимаются головы: Херобрин, за ним его команда. Встают в ряд.
"""

import math
import random

import bpy
from mathutils import Vector

from mcfilm import anim, blocks, items, look, sfx, villains as V

from shots import s5_common as S5

F0, F1 = 1, 240
T_CUT = 121
TEAM = ["herobrine", "agent", "reaper", "crimson", "double", "shadow", "infected",
        "creeper", "smile", "mask", "ghost"]
# строй на гребне в конце (x, y): Херобрин впереди, остальные клином
LINE = {"herobrine": (0.5, -49.6), "agent": (-1.6, -50.6), "reaper": (2.7, -50.8),
        "crimson": (4.6, -51.6), "double": (-3.6, -51.4), "shadow": (-5.4, -52.4),
        "infected": (6.3, -52.6), "creeper": (-1.0, -52.8), "smile": (2.0, -53.1),
        "mask": (-7.0, -53.4), "ghost": (7.9, -53.6)}


PACK_SIZE = 0.5     # блоки связки в 1,5 раза крупнее прежних; у ворот и на мосту — полные
# слоты в осях арматуры (лицом к −Y, спина +Y): полка выше плеч, за затылком
PACK_SLOTS = ((-0.25, 0.55, 1.67), (0.25, 0.55, 1.67), (0.0, 0.55, 2.17))


def tnt_pack(a, name="TNT_pack"):
    """Связка TNT на спине Крипера: рама из еловых реек на ремне, на полке
    над плечами два блока, третий сверху. Выше плеч — руки при ходьбе их не
    задевают; от затылка зазор — голова не входит в блоки."""
    out = []
    for i, loc in enumerate(PACK_SLOTS):
        ob = V.tnt(f"{name}{i}", size=PACK_SIZE)
        items.attach(ob, a.rig, "chest", loc)
        out.append(ob)
    parts = [(blocks.prop(f"{name}_shelf", "spruce_planks", (0, 0, 0), (16, 9, 1)),
              (0.0, 0.56, 1.389), (0.0, 0.0, 0.0))]
    for s in (-1, 1):            # рейки от лопаток к полке
        parts.append((blocks.prop(f"{name}_brace{'RL'[s > 0]}", "spruce_planks",
                                  (0, 0, 0), (1, 1, 5)),
                      (0.12 * s, 0.2325, 1.23), (-30.8, 0.0, 0.0)))
    for s, nm in ((-1, "front"), (1, "back")):    # ремень на груди и спине
        parts.append((blocks.prop(f"{name}_belt_{nm}", "brown_wool", (0, 0, 0), (7, 0.3, 1)),
                      (0.0, 0.137 * s, 1.15), (0.0, 0.0, 0.0)))
    for ob, loc, rot in parts:
        items.attach(ob, a.rig, "chest", loc, rot)
    return out


def build():
    env = S5.siege(F0, F1, moon_el=16.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(510)

    # ================= A: лес, глаза, выход на дорогу =================
    def up_road(p, r):
        x, y = p
        return [(x + r.uniform(-0.6, 0.6), y + 4.0), (x + r.uniform(-0.8, 0.8), y + 7.0)]

    zs = S5.horde("ZA", 26, (2.0, -104.0), F0 - 20, up_road, spread=(9.0, 4.0),
                  speed=(0.55, 0.85), seed=511, skeleton_every=4)
    for a in zs:
        a.finish()
    # команда впереди орды (далеко, внизу — ног не разглядеть)
    far = []
    for i, k in enumerate(TEAM):
        x = -6.0 + i * 1.25 + rnd.uniform(-0.3, 0.3)
        y = -97.0 + rnd.uniform(-1.0, 1.0)
        p0 = (x, y, S5.ground_z(x, y))
        p1 = (x, y + 5.5, S5.ground_z(x, y + 5.5))
        a = V.build(k, f"{k}_far", loc=p0, turn=180.0, frame=F0,
                    aura=False)
        a.place(F0, p0, turn=180.0)
        a.walk(F0 + 10 + i * 2, [p0, p1], speed=0.9)
        if k == "ghost":
            V.ghost(a.ch)
        a.finish()
        far.append(a)
        S5.hide_from(a, T_CUT)
    for a in zs:
        S5.hide_from(a, T_CUT)

    # рыцарь-лучник на стене (силуэт справа в кадре)
    kn = S5.knight("WallArcher", "knight_05", bow=True, loc=(12.6, -34.85, Z + 15.0),
                   turn=-4.0)
    kn.pose(F0, "idle", extra={"head": (12, 6, 0), "arm_up.L": (-20, 0, 6),
                               "arm_lo.L": (-30, 0, 0)})
    kn.pose(70, "idle", extra={"head": (16, 0, 0), "arm_up.L": (-24, 0, 8),
                               "arm_lo.L": (-34, 0, 0)}, easing="EASE_IN_OUT")
    kn.life(F0, T_CUT, seed=512, amount=0.3, blinks=False)
    kn.finish()
    S5.hide_from(kn, T_CUT)

    camA = S5.camera("CamA", 34)
    cA = Vector((13.55, -35.45, Z + 16.95))
    forest = Vector((3.0, -100.0, Z - 25.0))
    mv = Vector(look.sun_vector(16.0, S5.MOON_AZ))
    aim0 = cA + ((forest - cA).normalized() * 0.72 + mv * 0.28).normalized() * 60
    aim1 = cA + ((forest - cA).normalized() * 0.86 + mv * 0.14).normalized() * 60
    look.camera_move(camA, [
        (F0, tuple(cA), tuple(aim0), 34),
        (T_CUT - 1, tuple(cA + Vector((0.0, -0.15, -0.05))), tuple(aim1), 42),
    ], ease="EASE_IN_OUT", shake=0.006, seed=510)
    for i in range(6):
        sfx.at(20 + i * 14, f"mob/zombie/say{1 + i % 3}", pos=(2.0, -100.0, Z - 25),
               vol=0.35, pitch=rnd.uniform(0.8, 1.0))

    # ================= B: головы над гребнем =================
    near = {}
    for i, k in enumerate(TEAM):
        ex, ey = LINE[k]
        sx, sy = ex + rnd.uniform(-0.4, 0.4), ey - 7.5 - (0.4 if k == "herobrine" else 0)
        pts = []
        y = sy
        while y < ey - 0.01:
            pts.append((ex + (sx - ex) * (ey - y) / (ey - sy), y, S5.ground_z(ex, y)))
            y = min(ey, y + 1.0)
        pts.append((ex, ey, S5.ground_z(ex, ey, w, Z)))
        # идут на север, к воротам (turn 180 — лицом к +Y)
        a = V.build(k, f"{k}_near", loc=pts[0], turn=180.0, frame=T_CUT - 2)
        a.place(T_CUT - 2, pts[0], turn=180.0)
        delay = 0 if k == "herobrine" else 14 + i * 4
        t = a.walk(T_CUT + delay, pts, speed=1.05 if k != "herobrine" else 1.0)
        a.place(t, turn=180.0)
        a.pose(t + 4, "idle", extra={"head": (-4, rnd.uniform(-6, 6), 0)})
        if k == "ghost":
            V.ghost(a.ch)
        if k == "creeper":
            tnt_pack(a)
        a.life(t, F1, seed=520 + i, amount=0.4, blinks=k not in ("herobrine",))
        a.finish()
        S5.show_from(a, T_CUT)
        near[k] = a
    hb = near["herobrine"]
    # Херобрин встал — медленно поднимает голову к стене
    hb.pose(F1 - 50, "idle", extra={"head": (-16, 0, 0)}, easing="EASE_IN_OUT")
    hb.face(F1 - 40, brows="angry")

    camB = S5.camera("CamB", 26)
    look.camera_move(camB, [
        (T_CUT, (1.15, -46.2, Z + 0.32), (0.5, -60.0, Z - 1.6), 26),
        (F1, (1.2, -45.4, Z + 0.45), (0.5, -55.0, Z + 1.2), 28),
    ], ease="EASE_IN_OUT", shake=0.01, seed=511)
    sfx.at(T_CUT + 4, "ambient/weather/thunder2", vol=0.35, flat=True)
    S5.cuts([(F0, camA), (T_CUT, camB)])
    _ = (math, anim, bpy)
    return dict(frames=(F0, F1))
