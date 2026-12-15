"""s0_070 · Глаза (13 с = 312 кадров). Музыка сменяется на «Dangerous».

Ускоренная съёмка останавливается. Ночь. Фактура бумаги и тёплый свет
пропадают: картинка становится холодной и настоящей. Камера медленно
выплывает в юго-западное окно башни (стекло в нём выбито), над ночным лесом,
далеко-далеко, в чащу. Между елями открываются два белых светящихся глаза.
"""

import math
import random

import bpy

from mcfilm import anim, character, look, sets, sfx, terrain, world

from shots import s0_common as S0

F0, F1 = 1, 312
T_STILL = 40                         # картинка ещё стоит, бумага уходит
T_OPEN = 272                         # глаза открываются
E = (-121.0, -99.0)                  # где стоит он — в еловой чаще на склоне


def _grove(w, gz):
    """Чаща вокруг E: ели кольцом, к северо-востоку (откуда летит камера) — просвет."""
    rng = random.Random(70)
    placed = []
    for _ in range(400):
        if len(placed) >= 26:
            break
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(3.2, 16.0)
        if abs(((math.degrees(a) - 45 + 180) % 360) - 180) < 34:
            continue                              # коридор для камеры
        x, y = round(E[0] + r * math.cos(a)), round(E[1] + r * math.sin(a))
        if any(math.dist((x, y), p) < 3.2 for p in placed):
            continue
        z = world.ground(x, y) + 1
        terrain.spruce(w, x, y, z, rng)
        placed.append((x, y))


def build():
    gz = world.ground(round(E[0]), round(E[1])) + 1.0

    def extra(w):
        # выбитое стекло юго-западного окна комнаты яйца
        Z = world.CASTLE_Z
        for (x, y, z), (bn, _m) in list(w.blocks.items()):
            if bn == "glass_pane" and Z + 41 <= z <= Z + 46 and x < -1 and y < 21 \
                    and math.dist((x, y), (-3.9, 18.1)) < 4.0:
                w.set((x, y, z), None)
        # просвет в лесу вдоль пути камеры (от окна к нему): без елей
        ax, ay, bx, by = E[0] + 1.5, E[1] + 1.5, -60.0, -38.0
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        for (x, y, z), (bn, _m) in list(w.blocks.items()):
            if not bn.startswith("spruce_"):
                continue
            t = max(0.0, min(1.0, ((x + 0.5 - ax) * (bx - ax) + (y + 0.5 - ay) * (by - ay)) / L2))
            if math.dist((x + 0.5, y + 0.5), (ax + t * (bx - ax), ay + t * (by - ay))) < 4.5:
                w.set((x, y, z), None)
        _grove(w, gz)

    info = world.build(seed=7, frames=(F0, F1), castle_on=True, extra=extra,
                       fog_density=0.012, clouds=False, banners=False)
    Z = info["castle_z"]
    c = sets.ROOM_C
    cam = look.camera("Cam", lens=26)
    view = look.view_proxy([(F0, cam)])
    sets.egg_room(Z, (F0, F1), camera=view, moon=False, aura_rate=3.0)

    # он: стоит между елями лицом к камере, глаза закрыты — открываются
    hb = character.build("Herobrine", "skins/01_herobrine.png", face="01_herobrine")
    a = anim.Anim(hb)
    eye = (E[0], E[1], gz)
    a.place(F0, eye, turn=anim.Anim.heading(1.0, 1.0))
    a.pose(F0, "idle", extra={"head": (6, 0, 0)})
    a.lids(F0, 1.0)
    a.lids(T_OPEN - 1, 1.0)
    a.lids(T_OPEN + 5, 0.0)
    a.pose(T_OPEN + 20, "idle", extra={"head": (2, 0, 0)})
    a.finish()
    sfx.at(T_OPEN, "mob/endermen/stare", obj=hb.rig, vol=0.5, pitch=0.6)

    head = (E[0], E[1], gz + 1.75)
    look.camera_move(cam, [
        # тот же кадр, что в конце s0_060: яйцо, за ним окно
        (F0, (c[0] + 2.5, c[1] + 2.5, Z + 45.0), (c[0] - 1.6, c[1] - 1.6, Z + 42.9), 26),
        (T_STILL, (c[0] + 2.5, c[1] + 2.5, Z + 45.0), (c[0] - 1.6, c[1] - 1.6, Z + 42.9), 26),
        # к окну (над яйцом), под висячим фонарём — в проём
        (100, (-1.2, 20.8, Z + 43.45), (-20.0, 2.0, Z + 37.0), 26),
        (124, (-4.6, 17.4, Z + 43.3), (-30.0, -8.0, Z + 30.0), 26),
        (140, (-8.0, 14.0, Z + 42.8), (-48.0, -26.0, Z + 18.0), 26),
        # над ночным лесом — далеко, вниз к чаще
        (200, (-68.0, -46.0, 74.0), (-118.0, -96.0, gz + 6.0), 28),
        (252, (-104.0, -82.0, gz + 9.0), head, 30),
        (F1, (-112.2, -90.4, gz + 3.2), head, 34),
    ], ease="EASE_IN_OUT", shake=0.015, seed=70)

    sc, knobs = S0.book_look(F0, F1, preset="night", sun=sets.MOON_DIR, power=1.6)
    # бумага, сепия и чернила уходят — картинка становится настоящей
    for name, v0 in (("sepia", 0.72), ("paper", 1.0), ("ink", 0.85)):
        look.key_knob(knobs, name, F0, v0)
        look.key_knob(knobs, name, T_STILL - 10, v0)
        look.key_knob(knobs, name, T_STILL + 40, 0.0)
    # куб дымки (±120 м) не доходит до чащи — растянуть, иначе у него виден край
    fog = bpy.data.objects.get("MC_Fog")
    if fog is not None:
        fog.scale = (3.0, 3.0, 1.0)
    for n in ("Sun", "Sun_Rim"):
        ob = bpy.data.objects.get(n)
        if ob is not None:
            ob.data.volume_factor = 0.12
    return dict(frames=(F0, F1))
