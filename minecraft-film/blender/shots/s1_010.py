"""s1_010 · Рассвет: замок на скале над морем тумана. Дрон летит к замку.
7 с (168 кадров). Музыка: «Heroic Age» (начало сцены 1)."""

from mcfilm import look, sfx, world

F0, F1 = 1, 168


def build():
    info = world.build(seed=7, frames=(F0, F1))
    # дрон над туманом: ветер сильнее; далеко внизу — куры и колокол
    sfx.at(F0, "synth/wind", vol=0.16, flat=True, var=0.0, dur=(F1 - F0 + 1) / 24 + 0.5)
    sfx.at(F1 - 60, "mob/chicken/say", vol=0.06, flat=True)
    Z = info["castle_z"]
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", elev=7, azim=130, fog_density=0)
    look.sun("golden", elev=7, azim=130, power=4.2)
    look.compositor(grade="warm", bloom=0.6)
    cam = look.camera(lens=30, loc=(-250, -330, 220))
    cam.data.clip_end = 2200
    look.camera_move(cam, [
        (F0, (-250, -330, 220), (-10, 0, Z + 4), 30),
        (F1, (-120, -178, 150), (0, 4, Z + 14), 34),
    ], ease="EASE_OUT", shake=0.25, seed=1)
    return dict(frames=(F0, F1))
