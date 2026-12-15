"""s0_040 · Клятва (13 с = 312 кадров). «Rynos Theme».

A (1–123): двор руин, выжженное кольцо, яйцо. Четыре рыцаря в старой броне
   (кольчуга, золото) стоят вокруг. Один опускается на колено и тянется к
   яйцу — хлопок, яйцо стоит на шаг в стороне. Рыцари переглядываются.
B (124–205): яйцо несут на щите вверх по горной дороге к замку на скале.
   Камера низко сбоку дороги: край дороги закрывает ступени и ноги, над
   рыцарями — замок.
C (206–312): башня. Яйцо на обсидиановом постаменте; рыцари опускаются
   вокруг на одно колено и скрещивают мечи над яйцом.
"""

import math

import bpy

from mcfilm import anim, items, look, props3d, sets, sfx, world

from shots import s0_common as S0
from shots import s2_common as S2

F0, F1 = 1, 312
T_B = 124
T_C = 206
T_POP = 60                           # яйцо прыгает от руки
RX, RY, RZ = S0.RUINS[0], S0.RUINS[1], S0.RUINS_Z
EGG = (S0.EGG_RING[0], S0.EGG_RING[1], float(RZ))
EGG2 = (EGG[0] + 0.9, EGG[1] - 0.75, float(RZ))

CHAIN = {"helmet": "chainmail", "chest": "chainmail", "legs": "chainmail", "boots": "chainmail"}
KNIGHTS = [  # имя, скин, броня, место во дворе (от яйца)
    ("Kn0", "kai", CHAIN, (-1.12, 0.12)),
    ("Kn1", "efe", {**CHAIN, "helmet": "gold", "boots": "gold"}, (2.5, -0.15)),
    ("Kn2", "noor", {**CHAIN, "helmet": "iron", "chest": "gold"}, (1.5, 1.85)),
    ("Kn3", "zuri", {"chest": "chainmail", "legs": "chainmail", "boots": "chainmail"},
     (-1.5, 1.8)),
]


def road_z(y):
    """Средняя высота верха ступеней горной дороги (ступень — 1 блок на 2)."""
    return world.CASTLE_Z - 1 - (world.ROAD_Y0 - y) * world.ROAD_SLOPE + 0.75


def _kneel(arms=None, head=(16, 0, 0)):
    p = {**S2.KNEEL, "head": head, "chest": (8, 0, 0),
         "arm_up.R": (-12, 0, 4), "arm_lo.R": (-20, 0, 0),
         "arm_up.L": (-10, 0, -4), "arm_lo.L": (-24, 0, 0)}
    if arms:
        p.update(arms)
    return p


def build():
    def extra(w):
        S0.ruins(w)
    info = world.build(seed=7, frames=(F0, F1), castle_on=True, extra=extra,
                       fog_density=0.014, clouds=False, banners=False)
    Z = info["castle_z"]

    camA = look.camera("CamA", lens=30)
    camB = look.camera("CamB", lens=24)
    camC = look.camera("CamC", lens=26)
    cams = [(F0, camA), (T_B, camB), (T_C, camC)]
    view = look.view_proxy(cams)

    # ---- рыцари ----------------------------------------------------------
    kn = []
    for i, (nm, skin, armor, off) in enumerate(KNIGHTS):
        ch = sets.knight(nm, skin, armor=armor, weapon="iron_sword")
        kn.append((anim.Anim(ch), ch, off))
    a0, ch0, _ = kn[0]
    sword0 = bpy.data.objects["Kn0_w"]
    S0.show(sword0, T_C, F1)             # в A и B руки заняты (тянется, несёт щит)

    # щит-поднос и маленькое яйцо на нём (B): у груди Kn0, до ключей анимации
    shield = items.shield("TrayShield")
    shield["grip_free"] = 0           # поднос держат обе руки — автохват его не крутит
    items.attach(shield, ch0.rig, "chest", (0.0, -0.62, 1.17), (-90.0, 0.0, 0.0))
    small = props3d.dragon_egg("EggCarried", (0, 0, 0), scale=0.5)
    items.attach(small, ch0.rig, "chest", (0.0, -0.62, 1.17 + 0.167), (0.0, 0.0, 0.0))
    S0.show(shield, T_B, T_C - 1)
    S0.show(small, T_B, T_C - 1)

    # ---- A: двор руин -------------------------------------------------------
    egg = props3d.dragon_egg("EggRuins", EGG)
    S0.show(egg, F0, T_B - 1)
    props3d.egg_aura(egg, (F0, T_B), camera=view, rate=4.0, seed=6)
    glow = look.point("EggGlowA", (EGG[0], EGG[1], EGG[2] + 0.8), color=(0.7, 0.3, 1.0),
                      power=50.0, radius=0.3)
    props3d.egg_light_follow(egg, glow)
    S0.show(glow, F0, T_B - 1)
    S0.ash_ring(F0, spread=0, grow=1)
    props3d.egg_teleport(egg, T_POP, EGG2, camera=view, seed=21)

    pos = {}
    for i, (a, ch, off) in enumerate(kn):
        p = (EGG[0] + off[0], EGG[1] + off[1], float(RZ))
        t = anim.Anim.heading(EGG[0] - p[0], EGG[1] - p[1])
        pos[i] = (p, t)
        a.place(F0, p, turn=t)
        a.pose(F0, "idle", extra={"head": (12, 0, 0)})
        a.pose(S0.F_LIVE, "idle", extra={"head": (12, 0, 0)})
    # Kn0: на колено — тянется — яйцо прыгает — отдёрнул руку
    (p0, t0) = pos[0]
    a0.pose(22, "idle", extra={"head": (14, 0, 0)})
    a0.pose(36, _kneel(), easing="EASE_IN_OUT")
    a0.pose(42, _kneel())
    a0.pose(T_POP - 1, _kneel({"arm_up.R": (-64, 0, 6), "arm_lo.R": (-8, 0, 0),
                               "chest": (14, 0, 0)}, head=(18, 0, 0)), easing="EASE_IN_OUT")
    y2 = S0.yaw_to(p0, t0, EGG2)
    a0.pose(T_POP + 5, _kneel({"arm_up.R": (-26, 0, 12), "arm_lo.R": (-46, 0, 0),
                               "chest": (-6, 0, 0)}, head=(12, y2, 0)), easing="EASE_OUT")
    a0.pose(T_POP + 20, _kneel(head=(10, y2, 0)))
    up1 = S0.yaw_to(p0, t0, pos[1][0])
    a0.pose(T_POP + 30, _kneel(head=(-14, up1, 0)), easing="EASE_IN_OUT")
    a0.pose(T_B - 1, _kneel(head=(-12, up1 * 0.9, 0)))
    # остальные: вздрогнули — переглядываются
    looks = {1: [(T_POP + 14, 2), (T_POP + 40, 0)], 2: [(T_POP + 18, 3), (T_POP + 44, 1)],
             3: [(T_POP + 16, 2), (T_POP + 42, 0)]}
    for i in (1, 2, 3):
        a, ch, off = kn[i]
        p, t = pos[i]
        a.pose(T_POP, "idle", extra={"head": (12, 0, 0)})
        a.pose(T_POP + 4, "idle", extra={"head": (2, S0.yaw_to(p, t, EGG2) * 0.6, 0),
                                         "chest": (-5, 0, 0)}, easing="EASE_OUT")
        for f, j in looks[i]:
            a.pose(f, "idle", extra={"head": (2, S0.yaw_to(p, t, pos[j][0]), 0)},
                   easing="EASE_IN_OUT")
        a.pose(T_B - 1, "idle", extra={"head": (2, S0.yaw_to(p, t, pos[looks[i][-1][1]][0]), 0)})
    look.camera_move(camA, [
        # с юга, перед южной стеной: Kn0 тянется слева направо, яйцо в середине
        (F0, (EGG[0] + 0.3, RY - 5.85, RZ + 2.3), (EGG[0] + 0.4, EGG[1] + 0.9, RZ + 0.9), 24),
        (T_B - 1, (EGG[0] + 0.4, RY - 5.6, RZ + 2.2), (EGG[0] + 0.5, EGG[1] + 0.7, RZ + 0.8), 26),
    ], ease="EASE_IN_OUT")

    # ---- B: вверх по дороге к замку ------------------------------------------
    walkers = [(0, 0.6, -85.0), (1, -0.5, -86.7), (2, 1.7, -86.7), (3, 0.6, -88.4)]
    tray = {"arm_up.R": (-58, 0, -12), "arm_lo.R": (-34, 0, 0),
            "arm_up.L": (-58, 0, 12), "arm_lo.L": (-34, 0, 0)}
    ends = {}
    for i, x, y in walkers:
        a = kn[i][0]
        a.place(T_B - 1, pos[i][0], turn=pos[i][1])
        anim.hard_cut(a, T_B)
        p = (x, y, road_z(y))
        q = (x, y + 3.4, road_z(y + 3.4))
        ends[i] = q
        a.place(T_B, p, turn=180.0)
        a.walk(T_B, [p, q], speed=1.15, override=tray if i == 0 else None,
               hold_item=(i != 0))
    look.camera_move(camB, [
        # глаз чуть ниже верха ступеней: край дороги закрывает ступени и ноги
        (T_B, (6.6, -91.5, road_z(-85.5) - 0.2), (0.2, -80.0, road_z(-80.0) + 2.0), 20),
        (T_C - 1, (6.4, -90.5, road_z(-84.5) - 0.2), (0.2, -78.0, road_z(-78.0) + 2.4), 20),
    ], ease="EASE_IN_OUT")

    # ---- C: башня, постамент, клятва -----------------------------------------
    room = sets.egg_room(Z, (T_C, F1), camera=view, moon=False, aura_rate=4.0)
    ring = Z + S2.RING
    c = S2.C
    # Kn3 (без шлема) — на северо-востоке, лицом к камере; ближние — Kn0, Kn1
    spots = [(c[0], c[1] - 1.03, 180.0), (c[0] - 1.03, c[1], 90.0),
             (c[0] + 1.03, c[1], 90.0 + 180.0), (c[0], c[1] + 1.03, 0.0)]
    cross = {"arm_up.R": (-118, 0, 0), "arm_lo.R": (-14, 0, 0)}
    for i, (a, ch, off) in enumerate(kn):
        x, y, t = spots[i]
        a.pose(T_C - 1, {**anim.POSES["idle"], **tray} if i == 0 else "idle")
        a.place(T_C - 1, ends[i], turn=180.0)
        anim.hard_cut(a, T_C)
        a.place(T_C, (x, y, ring), turn=t)
        a.pose(T_C, "idle", extra={"head": (10, 0, 0)})
        k = T_C + 12 + 4 * i
        a.pose(k, "idle", extra={"head": (14, 0, 0)})
        a.pose(k + 16, _kneel(head=(10, 0, 0)), easing="EASE_IN_OUT")
        a.pose(T_C + 50 + 2 * i, _kneel(head=(6, 0, 0)))
        a.pose(T_C + 66 + 2 * i, _kneel(cross, head=(-16, 0, 0)), easing="EASE_IN_OUT")
        a.pose(F1, _kneel(cross, head=(-18, 0, 0)))
    sfx.clash(T_C + 72, obj=kn[0][1].rig, vol=0.7)
    look.camera_move(camC, [
        # сверху из угла: яйцо в середине, вокруг спины рыцарей, мечи сходятся над ним
        (T_C, (c[0] - 2.4, c[1] - 2.3, Z + 47.0), (c[0], c[1] + 0.1, Z + 42.8), 24),
        (F1, (c[0] - 2.1, c[1] - 2.0, Z + 46.9), (c[0], c[1] + 0.1, Z + 43.1), 26),
    ], ease="EASE_IN_OUT")

    for a, ch, off in kn:
        a.life(S0.F_LIVE, F1, seed=hash(ch.rig.name) % 97, amount=0.6)
        a.finish()
    S0.cuts(cams)

    sc, knobs = S0.book_look(F0, F1)
    look.key_knob(knobs, "sepia", F0, 0.7)
    sfx.at(T_B, "item/book/open_flip1", vol=0.5)
    sfx.at(T_C, "item/book/open_flip2", vol=0.5)
    return dict(frames=(F0, F1))
