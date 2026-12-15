"""s1_050 · Сарай: проспал! Глаза круглые, хлопает себя по лбу, вскакивает
«доской» (как в игре — прямой, вокруг пяток), кувырком скатывается с сена и
бежит к тренировочному двору. 5 с (120 кадров). Продолжение s1_040.
"""

from mcfilm import anim, character, items, look, sfx, world

F0, F1 = 1, 120


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    bed = Z + 1.0

    dex = character.build("1DEX1", "skins/10_1dex1.png")
    items.hold(dex, items.build("diamond_axe"), "R", tilt=20)
    a = anim.Anim(dex)
    feet = (32.15, -28.0, bed + 0.12)
    a.place(1, feet, turn=-90)
    # как в конце s1_040: плашмя, грудь приподнята (голова-куб не в сене)
    a.tilt(1, x=-90)
    lying = {"head": (12, 0, 0), "chest": (24, 0, 0),
             "arm_up.R": (-28, 0, 14), "arm_lo.R": (-78, 0, 0),
             "arm_up.L": (-22, 0, 7), "arm_lo.L": (-14, 0, 0)}
    a.pose(1, lying)
    # глаза круглые: брови вверх, рот «о»
    a.face(1, brows=0, mouth=0.1, lids=0.0)
    a.face(5, brows="up", mouth=0.55)
    a.look(5, 0)
    a.look(12, -1)
    a.look(18, 1)
    a.look(24, 0)
    # шлёп по лбу левой рукой
    slap = dict(lying, **{"arm_up.L": (-118, 0, -20), "arm_lo.L": (-120, 0, 0),
                         "head": (8, 0, 0)})
    a.pose(22, lying)
    a.pose(27, slap, easing="EASE_IN")
    a.face(27, lids=1.0, brows="sad", mouth=0.2)
    a.pose(31, slap, extra={"head": (6, 0, 0)})
    sfx.at(31, "synth/clap", obj="1DEX1", vol=0.7, pitch=0.9)   # шлёп по лбу
    a.face(33, lids=0.0, brows="up", mouth=0.6)
    a.pose(36, lying)
    # вскакивает «доской»: вокруг пяток, с подпрыгиванием
    a.tilt(37, x=-90)
    a.place(37, feet)
    a.tilt(43, x=8)
    a.place(43, (feet[0], feet[1], bed + 0.45))
    a.tilt(47, x=0)
    a.place(47, (feet[0], feet[1], bed))
    sfx.mark(a.rig, 37, "jump", amp=0.6)
    sfx.mark(a.rig, 47, "land", amp=0.7)
    a.pose(37, lying)
    a.pose(43, "arms_wide")
    a.pose(48, "crouch")
    a.pose(52, "hold")
    a.face(46, brows="angry", mouth=0.1)
    # кувырком с сена на пол (на запад, к выходу)
    f = a.roll(54, dist=2.2, dur=14, dz=-1.0)
    # бежит к тренировочному двору
    x, y, z = a._loc
    f = a.walk(f - 2, [(x, y, z), (27.5, -28.6, z), (21.0, -27.5, z), (14.0, -24.0, z)],
               speed=5.0, hold_item=True)
    a.life(1, F1, seed=50, amount=0.4, blinks=False)
    a.finish()

    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 400
    look.world("golden", elev=9, azim=130, fog_density=0)
    look.sun("golden", elev=9, azim=130, power=4.0)
    look.compositor(grade="warm", bloom=0.6, vignette=0.38)
    look.dust("ShedDust", (26.5, -30.5, Z), (36, -22.5, Z + 5), density=0.012)
    look.point("Shed_fill", (31.0, -26.0, Z + 3.5), color=(1.0, 0.85, 0.7), power=160,
               radius=1.0)
    look.spot("Sunbeam", (34.2, -30.2, Z + 6.6), (33.65, -28.0, bed + 0.64),
              power=1500, angle=7, blend=0.5, shadow=False)

    # камера внутри сарая (к северу от чурбана): сено → прыжок → кувырок →
    # панорама за ним на запад, во двор через открытую сторону навеса
    cam = look.camera(lens=28, loc=(29.0, -25.6, Z + 1.9))
    cam.data.clip_end = 1500
    look.camera_move(cam, [
        (F0, (29.0, -25.6, Z + 1.9), (33.0, -28.0, bed + 0.5), 28),
        (36, (29.0, -25.6, Z + 1.9), (32.6, -28.0, bed + 0.6), 28),
        (46, (29.0, -25.6, Z + 2.0), (32.2, -28.0, bed + 1.1), 26),
        (64, (28.9, -25.7, Z + 1.9), (30.6, -28.0, Z + 0.8), 26),
        (F1, (28.6, -25.8, Z + 1.8), (21.5, -27.6, Z + 1.0), 24),
    ], ease="EASE_IN_OUT", shake=0.05, seed=5)
    return dict(frames=(F0, F1))
