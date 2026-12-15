"""s1_030 · Двор утром: куры клюют у кухни, из трубы идёт дым. Из окна кухни
выскакивает курица с морковкой в клюве и удирает через двор; Шеф высовывается
из окна и трясёт окороком ей вслед. Другие куры шарахаются. 6 с (144 кадра).

Кухня: x 24..38, y 8..20, пол z = 92; окно раздачи x 33..35 на южной стене
(y = 8), проём z 93..95; труба x 26, y 10, верх z = 108.
"""

import bpy

from mcfilm import anim, character, items, look, mobs, particles, sfx, world

F0, F1 = 1, 144


def peck(mob, frames):
    """Курица клюёт землю: голова вниз-вверх."""
    a = anim.Anim(mob)
    for f in frames:
        a.bone_rot("head", f, (0, 0, 0))
        a.bone_rot("head", f + 3, (55, 0, 0))
        a.bone_rot("head", f + 6, (0, 0, 0))
    a.finish()


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    cam = look.camera(lens=24, loc=(22.5, -9.5, Z + 1.6))

    # --- дым из труб кухни и зала ---
    particles.smoke("KitchenSmoke", (26.5, 10.5, Z + 16.1), frames=(F0, F1), camera=cam,
                    rate=6, size=(0.6, 1.6), rise=1.3, drift=(0.9, 0.3), seed=1)

    # --- Шеф в окне ---
    chef = character.build("Chef", "skins/04_shef.png")
    items.hold(chef, items.build("cooked_porkchop", obj_name="Ham"), "R", tilt=60)
    c = anim.Anim(chef)
    c.place(1, (34.5, 9.75, Z), turn=0)
    c.pose(1, "idle")
    c.place(38, (34.5, 9.75, Z))
    c.place(46, (34.5, 9.35, Z))                    # подходит к окну
    # левая рука — локтем на подоконнике (доски, верх z = Z + 1), не в нём:
    # плечо при наклоне всего на 0,3 м выше подоконника, рука вперёд почти
    # горизонтально (подобрано перебором, низ руки на 3 см выше досок)
    lean = {"chest": (24, 0, 0), "head": (-26, 0, 0),
            "arm_up.L": (-95, 0, 10), "arm_lo.L": (-32, 0, 0)}
    shake_up = dict(lean, **{"arm_up.R": (-160, 0, 18), "arm_lo.R": (-30, 0, 0)})
    shake_dn = dict(lean, **{"arm_up.R": (-138, 0, 12), "arm_lo.R": (-65, 0, 0)})
    # окорок поднят к груди уже у окна: махать снизу — сквозь подоконник
    # руки поднимаются согнутыми (кисти выше подоконника), а не маятником через него
    c.pose(42, {"arm_up.L": (-40, 0, 10), "arm_lo.L": (-95, 0, 0),
                "arm_up.R": (-40, 0, -10), "arm_lo.R": (-95, 0, 0)}, reset=False)
    c.pose(46, dict(lean, **{"arm_up.R": (-75, 0, 12), "arm_lo.R": (-70, 0, 0)}))
    c.face(40, brows="angry", mouth=0.2)
    f = 52
    while f < F1:                                    # трясёт окороком
        c.pose(f, shake_up if (f // 5) % 2 else shake_dn, interp="BEZIER")
        f += 5
    c.face(54, brows="angry", mouth=0.9)
    c.face(70, mouth=0.4)
    c.face(76, mouth=0.95)
    c.face(100, mouth=0.5)
    c.face(108, mouth=1.0)
    c.life(1, F1, seed=31, amount=0.6)
    c.finish()

    # --- курица-воришка с морковкой ---
    thief = mobs.chicken("Thief", "temperate", location=(34.4, 8.5, Z + 1), facing=0)
    carrot = items.build("carrot", px=0.022, grip=(8, 8), obj_name="Carrot")
    items.attach(carrot, thief.rig, "head", (0.02, -0.5, 0.74), (90, 45, 0))
    at = anim.Anim(thief)
    at.place(1, (34.4, 8.5, Z + 1), turn=0)
    at.place(28, (34.4, 8.5, Z + 1))
    at.place(31, (34.35, 7.9, Z + 1.35))            # прыжок с подоконника
    at.place(35, (34.3, 7.2, Z + 0.6))
    at.place(40, (34.2, 6.6, Z))
    at.finish()
    mobs.walk(thief, 40, [(34.2, 6.6, Z), (31.0, 3.5, Z), (27.0, 0.5, Z), (19.0, -3.5, Z)],
              speed=4.2, flap=True)

    # --- куры во дворе: клюют, шарахаются ---
    hens = [("Hen1", "warm", (29.2, 2.8), 40), ("Hen2", "temperate", (31.8, -0.6), -70),
            ("Hen3", "cold", (26.6, 4.6), 150), ("Hen4", "temperate", (24.0, -1.8), 200)]
    for i, (n, v, (x, y), fc) in enumerate(hens):
        h = mobs.chicken(n, v, location=(x, y, Z), facing=fc)
        peck(h, range(6 + 11 * i, 60 + 7 * i, 17 + 3 * i))
        if n in ("Hen1", "Hen2"):                    # воришка пробегает рядом
            # Hen2 — вдоль кузницы (её угловой столб x 32, y -2), а не в него
            dx, dy = (-1.6, 2.0) if n == "Hen1" else (2.2, 0.6)
            mobs.walk(h, 70 + 4 * i, [(x, y, Z), (x + dx, y + dy, Z)], speed=3.0, flap=True)
        elif n == "Hen4":
            mobs.walk(h, 95, [(x, y, Z), (x - 1.0, y + 1.6, Z)], speed=2.4, flap=True)

    # --- звуки: куры кудахчут, воришка спрыгивает, двор шарахается ---
    sfx.at(14, "mob/chicken/say", obj="Hen3", vol=0.6)
    sfx.at(29, "mob/chicken/say", obj="Thief", vol=0.9, pitch=1.15)
    sfx.mark(thief.rig, 40, "land", amp=0.4)
    sfx.at(56, "mob/chicken/say", obj="Thief", vol=0.8, pitch=1.25)
    sfx.at(72, "mob/chicken/hurt", obj="Hen1", vol=0.8)
    sfx.at(77, "mob/chicken/hurt", obj="Hen2", vol=0.7)
    sfx.at(96, "mob/chicken/hurt", obj="Hen4", vol=0.6)
    sfx.at(120, "mob/chicken/say", obj="Hen3", vol=0.5)

    # --- свет: утро; в кухне тёплый свет очага ---
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", elev=20, azim=130, fog_density=0)
    look.sun("golden", elev=20, azim=130, power=4.0)
    look.compositor(grade="warm", bloom=0.55, vignette=0.32)
    look.point("Hearth", (34.5, 11.5, Z + 1.5), color=(1.0, 0.6, 0.3), power=180, radius=0.6)

    cam.data.clip_end = 2200
    # дым над крышей → наезд на окно (курица прыгает) → панорама за курицей
    look.camera_move(cam, [
        (F0, (22.5, -9.5, Z + 1.6), (28.5, 8.0, Z + 9.5), 24),
        (34, (25.5, -4.2, Z + 1.5), (33.8, 8.0, Z + 2.0), 30),
        (70, (25.2, -4.4, Z + 1.5), (30.5, 3.0, Z + 0.8), 28),
        (F1, (24.6, -4.6, Z + 1.4), (20.5, -2.0, Z + 0.5), 26),
    ], ease="EASE_IN_OUT", shake=0.03, seed=3)
    cam.data.dof.use_dof = False
    bpy.context.scene.camera = cam
    return dict(frames=(F0, F1))
