"""s0_100 · Название (15 с = 360 кадров). «Strength of the Titans» (начало).

Ночное поле в тумане. Буквы ВОИН из каменного кирпича (блок 1 м) падают одна за
другой и бьют в землю: пыль, блоки земли вокруг чуть подпрыгивают, камера
вздрагивает. Яйцо дракона падает в букву «О», и надпись загорается
фиолетовым.

Физика падения считается здесь же по шагам (тяготение, отскок с потерей
энергии, затухающее покачивание): буквы ведут себя одинаково при любом
порядке рендера кадров (кэш Rigid Body не нужен).
"""

import math
import random

import bpy
from mathutils import Vector

from mcfilm import blocks, look, particles, props3d, sfx

F0, F1 = 1, 360
B = 1.0                              # блок букв: как блок мира (буква 5 × 7 м)
G = 9.81
FPS = 24
T0, DT = 26, 24                      # первая буква падает на T0, следующие — через DT
H_DROP = 14.0                        # с какой высоты
REST = 0.22                          # отскок: доля скорости

GLYPHS = {
    "В": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "И": ["#...#", "#...#", "#..##", "#.#.#", "##..#", "#...#", "#...#"],
    "Я": [".####", "#...#", "#...#", ".####", "..#.#", ".#..#", "#...#"],
    "Й": [".###.", "#...#", "#...#", "#..##", "#.#.#", "##..#", "#...#", "#...#"],
    "Ц": ["#..#.", "#..#.", "#..#.", "#..#.", "#..#.", "#####", "....#"],
    "О": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "Д": ["..##.", ".#.#.", ".#.#.", ".#.#.", ".#.#.", "#####", "#...#"],
    "Р": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "А": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "К": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "Н": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
}
TITLE = "ВОИН"
EGG_IN = 1                           # «О» в слове ВОИН


def _fall(h, f0):
    """Падение с высоты h с кадра f0: список (кадр, z, наклон°) до покоя.
    Возвращает также кадры ударов о землю и их силу (скорость, м/с)."""
    z, v, t = h, 0.0, 0.0
    dt = 1.0 / FPS / 4
    keys, hits = [], []
    tilt_a, tilt_t0 = 0.0, None
    f = f0
    sub = 0
    while True:
        v -= G * dt
        z += v * dt
        if z <= 0.0:
            z = 0.0
            hits.append((f, -v))
            if -v < 0.6:
                v = 0.0
            else:
                v = -v * REST
            if tilt_t0 is None:
                tilt_t0, tilt_a = f, 5.0
        sub += 1
        if sub == 4:
            sub = 0
            tl = 0.0
            if tilt_t0 is not None:
                tt = (f - tilt_t0) / FPS
                tl = tilt_a * math.exp(-3.2 * tt) * math.sin(2 * math.pi * 2.2 * tt)
            keys.append((f, z, tl))
            f += 1
            if tilt_t0 is not None and v == 0.0 and f - tilt_t0 > 40:
                break
    return keys, hits


def _letter(ch, k, mat_name="stone_bricks"):
    rows = GLYPHS[ch]
    w = blocks.World()
    n = len(rows)
    for r, row in enumerate(rows):
        for c, px in enumerate(row):
            if px == "#":
                w.set((c, 0, n - 1 - r), mat_name)
    ob = w.build(f"L{k}_{ch}", sway=False, lights=False)
    ob.scale = (B, B, B)
    return ob


def _pop_block(name, cell, frame, rnd, mats):
    """Блок земли подпрыгивает от удара и падает на место."""
    w = blocks.World()
    w.set((0, 0, 0), "grass_block")
    ob = w.build(name, sway=False, lights=False)
    ob.location = (cell[0], cell[1], cell[2])
    up = rnd.uniform(1.4, 2.4)
    t_air = 2 * up / G
    n = max(3, round(t_air * FPS))
    for i in range(n + 1):
        t = i / FPS
        ob.location.z = cell[2] + max(0.0, up * t - G * t * t / 2)
        ob.keyframe_insert("location", index=2, frame=frame + i)
    ob.location.z = cell[2]
    ob.keyframe_insert("location", index=2, frame=frame - 1)
    return ob


def build():
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    look.world("night", elev=24, azim=200)
    look.sun("night", power=2.2, elev=24, azim=200)
    look.compositor(grade="neutral", bloom=0.9, vignette=0.45)
    fog = bpy.data.objects.get("MC_Fog")

    # раскладка букв по x; низ букв — на земле (z = 0)
    xs = []
    x = 0.0
    for ch in TITLE:
        if ch == " ":
            x += 3 * B
            continue
        xs.append((ch, x))
        x += 6 * B
    width = x - B
    x0 = -width / 2

    # поле: трава блоками, в местах ударов — отдельные блоки (подпрыгнут)
    rnd = random.Random(100)
    pops = {}
    for i, (ch, lx) in enumerate(xs):
        for _ in range(4):
            cx = math.floor(x0 + lx + rnd.uniform(-1.0, 3.5))
            cy = rnd.choice([-2, -1, 1])
            pops.setdefault(i, []).append((cx, cy, -1))
    pop_cells = {c for v in pops.values() for c in v}
    ground = blocks.World()
    for gx in range(-48, 49):
        for gy in range(-34, 70):
            if (gx, gy, -1) not in pop_cells:
                ground.set((gx, gy, -1), "grass_block")
            if rnd.random() < 0.10 and abs(gy) > 2:
                ground.set((gx, gy, 0), rnd.choice(["short_grass", "short_grass", "fern"]))
    ground.build("Field", frames=(F0, F1))

    cam = look.camera("Cam", lens=24)
    view = look.view_proxy([(F0, cam)])
    impacts = []
    letters = []
    for i, (ch, lx) in enumerate(xs):
        ob = _letter(ch, i)
        ob.location = (x0 + lx, -B / 2, H_DROP)
        f0 = T0 + DT * i
        keys, hits = _fall(H_DROP, f0)
        ob.keyframe_insert("location", frame=F0)
        for f, z, tl in keys:
            ob.location.z = z
            ob.rotation_euler = (math.radians(tl), 0, 0)
            ob.keyframe_insert("location", index=2, frame=f)
            ob.keyframe_insert("rotation_euler", index=0, frame=f)
        letters.append(ob)
        hf, hv = hits[0]
        impacts.append((hf, hv))
        base = (x0 + lx + 2.5 * B, 0.0, 0.05)
        particles.burst(f"Dust{i}", base, hf, kind="poof", count=26, speed=(1.2, 3.6),
                        life=(18, 34), size=(0.5, 0.25), gravity=-0.6, camera=view,
                        seed=200 + i, radius=1.2)
        for j, cell in enumerate(pops.get(i, [])):
            _pop_block(f"Pop{i}_{j}", cell, hf + 1 + j % 2, rnd, None)
        sfx.at(hf, f"dig/stone{1 + i % 4}", pos=base, vol=1.0, pitch=0.6, var=0.05)
        sfx.at(hf, "random/explode1", pos=base, vol=0.25, pitch=0.5)
        sfx.at(f0 + 4, "mob/enderdragon/wings1", pos=(base[0], 0, 8), vol=0.12, pitch=1.6)

    # яйцо падает в «О» последним
    o_ch, o_x = xs[EGG_IN]
    egg_pos = (x0 + o_x + 2.5 * B, 0.0, B)          # на нижней перекладине «О»
    egg = props3d.dragon_egg("TitleEgg", egg_pos, scale=2.0)
    t_egg = impacts[-1][0] + 26
    keys, hits = _fall(H_DROP, t_egg)
    for f, z, _tl in keys:
        egg.location.z = egg_pos[2] + z
        egg.keyframe_insert("location", index=2, frame=f)
    egg.location.z = egg_pos[2] + H_DROP
    egg.keyframe_insert("location", index=2, frame=F0)
    t_land = hits[0][0]
    light = look.point("TitleGlow", (egg_pos[0], -1.2, 1.6), color=(0.62, 0.25, 1.0),
                       power=0.0, radius=0.6)
    props3d.egg_heartbeat(egg, light, [t_land + 6], base=2.2, peak=9.0,
                          light_base=0.0, light_peak=1200.0)
    props3d.egg_aura(egg, (t_land, F1), camera=view, rate=8.0, seed=7, at=(egg_pos[0], 0.0, B))
    particles.burst("EggPop", (egg_pos[0], 0.0, B + 0.3), t_land, kind="portal", count=40,
                    speed=(1.0, 4.0), life=(16, 34), size=(0.14, 0.06), gravity=0.3,
                    camera=view, seed=9, radius=0.6)
    sfx.at(t_land, "block/end_portal/endportal", pos=egg_pos, vol=0.9)

    # надпись загорается фиолетовым: свечение камня и свет за буквами
    t_glow = t_land + 8
    mat = bpy.data.materials.get("stone_bricks") or letters[0].active_material
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Color"].default_value = (0.55, 0.18, 1.0, 1.0)
    es = bsdf.inputs["Emission Strength"]
    for f, e in ((F0, 0.0), (t_glow, 0.0), (t_glow + 30, 0.75), (F1, 0.6)):
        es.default_value = e
        es.keyframe_insert("default_value", frame=f)
    back = look.area("TitleBack", (0.0, 4.0, 3.0), (0.0, 0.0, 1.5), size=width,
                     power=0.0, color=(0.6, 0.25, 1.0), shadow=False)
    for f, e in ((F0, 0.0), (t_glow, 0.0), (t_glow + 30, 2500.0)):
        back.data.energy = e
        back.data.keyframe_insert("energy", frame=f)

    # камера: низко спереди, медленно отъезжает; на ударах — толчок
    look.camera_move(cam, [
        (F0, (0.0, -21.0, 2.2), (0.0, 0.0, 3.4), 24),
        (F1, (0.0, -25.0, 2.6), (0.0, 0.0, 3.0), 24),
    ], ease="EASE_IN_OUT")
    for hf, hv in impacts + [(t_land, 4.0)]:
        amp = min(0.06, 0.006 * hv)
        for d, s in ((0, 0.0), (1, amp), (2, -amp * 0.6), (4, amp * 0.3), (6, 0.0)):
            cam.delta_location = (0.0, 0.0, s)
            cam.keyframe_insert("delta_location", index=2, frame=hf + d)
    if fog is not None:
        fog.location = (0, 0, 10)
    _ = sc
    return dict(frames=(F0, F1))
