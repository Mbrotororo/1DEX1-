"""s0_060 · Сто лет (10 с = 240 кадров). «Rynos Theme».

Башня, постамент, яйцо. Ускоренная съёмка, камера стоит: за юго-западным
окном мелькают дни и ночи; часовые у яйца сменяют друг друга, броня у них
меняется со старой (кольчуга, золото) на новую (железо); в углах под
потолком растёт паутина; свечи у постамента сгорают, и зажигаются новые.
Яйцо не меняется. А далеко за окном, в чаще леса, каждую ночь на одном и
том же месте загораются две белые точки.
"""

import math
import random

import bpy
from mathutils import Matrix, Vector

from mcfilm import anim, blocks, look, sets, sfx, tex, world

from shots import s0_common as S0

F0, F1 = 1, 240
DAY = 30                             # кадров на сутки
SHIFT = 60                           # смена часовых
PX = 1.0 / 16.0

CHAIN = {"helmet": "chainmail", "chest": "chainmail", "legs": "chainmail", "boots": "chainmail"}
IRON = sets.IRON
SHIFTS = [  # (скин, броня) × 2 — от старой брони к новой
    (("steve", CHAIN), ("ari", {**CHAIN, "chest": "gold"})),
    (("kai", {**CHAIN, "helmet": "iron"}), ("efe", {**CHAIN, "helmet": "gold", "boots": "gold"})),
    (("noor", {**IRON, "chest": "chainmail"}), ("zuri", {**IRON, "legs": "chainmail"})),
    (("makena", IRON), ("sunny", IRON)),
]


def night(f):
    """Ночь ли в кадре f (сутки: полдня — день, полдня — ночь)."""
    return ((f - F0) % DAY) >= DAY // 2


def _day_night(sun):
    """Небо и солнце: день ↔ ночь каждые DAY кадров, быстрые переходы."""
    w = bpy.context.scene.world
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    s_day = bg.inputs["Strength"].default_value
    e_day = sun.data.energy
    for k in range(F0 - DAY, F1 + DAY, DAY):
        for f, nt in ((k + 2, False), (k + DAY // 2 - 2, False), (k + DAY // 2 + 2, True),
                      (k + DAY - 2, True)):
            if f < F0 - 2 or f > F1 + 2:
                continue
            bg.inputs["Strength"].default_value = s_day * (0.04 if nt else 1.0)
            bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
            sun.data.energy = e_day * (0.0 if nt else 1.0)
            sun.data.keyframe_insert("energy", frame=f)


def _cobweb(i, cell, f_grow, dur):
    """Паутина-блок в ячейке cell: растёт из точки за dur кадров."""
    w = blocks.World()
    w.set((0, 0, 0), "cobweb")
    ob = w.build(f"Web{i}", sway=False, lights=False)
    ob.data.transform(Matrix.Translation((-0.5, -0.5, -0.5)))
    ob.location = (cell[0] + 0.5, cell[1] + 0.5, cell[2] + 0.5)
    for f, sc in ((F0, 0.0), (f_grow, 0.0), (f_grow + dur, 1.0)):
        ob.scale = (sc, sc, sc)
        ob.keyframe_insert("scale", frame=f)
    return ob


def _candle(i, base, cycles):
    """Свеча (2×2×6 px) с огоньком: за каждый цикл (f0, f1) сгорает до огарка,
    в начале следующего стоит новая."""
    wax = tex.flat("candle_wax", (0.86, 0.80, 0.62), roughness=0.7)
    fire = tex.flat("candle_flame", (1.0, 0.72, 0.30), emission=14.0)
    me = bpy.data.meshes.new(f"Candle{i}")
    h = 6 * PX
    r = 1 * PX
    vs = [(x, y, z) for z in (0.0, h) for y in (-r, r) for x in (-r, r)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(vs, [], fs)
    me.materials.append(wax)
    c = bpy.data.objects.new(f"Candle{i}", me)
    bpy.context.scene.collection.objects.link(c)
    c.location = base
    fm = bpy.data.meshes.new(f"Flame{i}")
    fr = 0.5 * PX
    fvs = [(x, y, z) for z in (0.0, 2 * PX) for y in (-fr, fr) for x in (-fr, fr)]
    fm.from_pydata(fvs, [], fs)
    fm.materials.append(fire)
    fl = bpy.data.objects.new(f"Flame{i}", fm)
    bpy.context.scene.collection.objects.link(fl)
    lt = look.point(f"FlameLight{i}", (0, 0, 0), color=(1.0, 0.62, 0.3), power=14.0, radius=0.05)
    lt.parent = fl
    lt.location = (0, 0, 1.5 * PX)
    for (f0, f1) in cycles:
        for f, k in ((f0, 1.0), (f1 - 1, 0.18)):
            c.scale = (1, 1, k)
            c.keyframe_insert("scale", frame=f)
            fl.location = (base[0], base[1], base[2] + h * k + 0.2 * PX)
            fl.keyframe_insert("location", frame=f)
    for ob in (c, fl):            # сгорает ровно; новая свеча — через кадр
        for fc in tex.fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return c, fl


def _eyes_far(cam_loc, window, Z):
    """Две белые точки в лесу далеко за окном: на земле там, где луч из камеры
    через нижнюю часть окна упирается в склон."""
    o = Vector(cam_loc)
    d = (Vector(window) - o).normalized()
    p = None
    for k in range(40, 2000):
        q = o + d * (k * 1.0)
        g = world.ground(round(q.x), round(q.y)) + 1.0
        if q.z <= g + 1.4:
            p = Vector((q.x, q.y, g + 1.4))
            break
    if p is None:
        return []
    dist = (p - o).length
    size = dist * 0.0028                       # ~3 px в кадре
    side = Vector((-d.y, d.x, 0.0)).normalized()
    mat = tex.flat("far_eyes", (1.0, 1.0, 1.0), emission=0.0)
    em = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    out = []
    for s in (-1, 1):
        me = bpy.data.meshes.new(f"FarEye{s}")
        h = size / 2
        me.from_pydata([(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)], [], [(0, 1, 2, 3)])
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"FarEye{s}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = p + side * (s * size * 1.1)
        ob.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
        out.append(ob)
    # горят только ночью
    sock = em.inputs["Emission Strength"]
    for k in range(F0 - DAY, F1 + DAY, DAY):
        for f, on in ((k + DAY // 2 + 4, 0.0), (k + DAY // 2 + 6, 40.0),
                      (k + DAY - 4, 40.0), (k + DAY - 2, 0.0)):
            if F0 - 2 <= f <= F1 + 2:
                sock.default_value = on
                sock.keyframe_insert("default_value", frame=f)
    return out


def build():
    info = world.build(seed=7, frames=(F0, F1), castle_on=True, fog_density=0.014,
                       clouds=False, banners=False)
    Z = info["castle_z"]
    c = sets.ROOM_C
    floor = Z + sets.ROOM_FLOOR
    cam = look.camera("Cam", lens=26)
    view = look.view_proxy([(F0, cam)])
    room = sets.egg_room(Z, (F0, F1), camera=view, moon=False, aura_rate=3.0)

    # камера на северо-востоке, за постаментом: яйцо, за ним окно на юго-запад
    win = (-3.9, 18.1, Z + 42.9)
    cam_loc = (c[0] + 2.5, c[1] + 2.5, Z + 45.0)
    look.camera_move(cam, [(F0, cam_loc, (c[0] - 1.6, c[1] - 1.6, Z + 42.9), 26)])
    eyes = _eyes_far(cam_loc, win, Z)

    # часовые: пара на смену; стоят у постамента лицом к лестнице (северо-восток)
    spots = [(c[0] + 1.75, c[1] - 1.75), (c[0] - 1.75, c[1] + 1.75)]
    rnd = random.Random(60)
    for k, pair in enumerate(SHIFTS):
        f0, f1 = F0 + SHIFT * k, F0 + SHIFT * (k + 1) - 1
        for j, (skin, armor) in enumerate(pair):
            ch = sets.knight(f"Gd{k}{j}", skin, armor=armor, weapon="iron_sword")
            a = anim.Anim(ch)
            x, y = spots[j]
            a.place(F0, (x, y, floor), turn=135.0)
            a.pose(F0, "idle")
            # ускоренная съёмка: позы меняются рывками (переминается, оглядывается)
            f = f0
            while f < f1:
                a.pose(f, rnd.choice(["idle", "idle", "hold", "guard"]),
                       extra={"head": (rnd.uniform(-6, 12), rnd.uniform(-35, 35), 0),
                              "chest": (0, rnd.uniform(-10, 10), 0)}, interp="CONSTANT")
                f += rnd.randint(4, 8)
            a.finish()
            S0.show(ch.rig, f0, f1)

    # свечи на полублоках кольца по углам постамента: сгорают и сменяются
    ring = Z + 41.5
    cyc = [(F0 + SHIFT * k, F0 + SHIFT * (k + 1)) for k in range(4)]
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        _candle(i, (c[0] + dx * 1.0, c[1] + dy * 1.0, ring), cyc)

    # паутина в углах под потолком: растёт весь шот
    for i, (cell, g) in enumerate((((-5, 26, Z + 46), 30), ((-5, 19, Z + 46), 70),
                                   ((0, 27, Z + 46), 110), ((5, 19, Z + 46), 150),
                                   ((-5, 25, Z + 45), 180))):
        _cobweb(i, cell, g, 50)

    sc, knobs = S0.book_look(F0, F1)
    look.key_knob(knobs, "sepia", F0, 0.72)
    _day_night(bpy.data.objects["Sun"])
    sfx.at(F0, "item/book/open_flip1", vol=0.5)
    _ = (room, eyes)
    return dict(frames=(F0, F1))
