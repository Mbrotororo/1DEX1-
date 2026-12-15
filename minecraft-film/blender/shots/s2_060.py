"""s2_060 · Яйцо не даётся (12 с = 288 кадров). «Impending Boom».

Хранительница смотрит в окно. 1DEX1 косится на неё, потом на яйцо — и
хитро щурится. Ставит фонарь на пол, потирает ладони и на цыпочках крадётся
на полублок у постамента. Медленно тянет руку…

ХЛОП — фиолетовые искры, яйца нет. Рука хватает воздух. Он моргает, смотрит
на ладонь, по сторонам. За спиной — «тук-тук»: яйцо стоит на полу позади
него. Он разворачивается, приседает и прыгает «рыбкой» —
ХЛОП — плюхается животом на пустой пол. Поднимает голову, вскакивает,
оглядывается… «тук-тук» из угла: яйцо на подоконнике юго-западного окна, за
ним луна. Руки в боки, брови сердито вниз.

Хранительница оборачивается на первый хлопок и спокойно смотрит.

Камеры: A общий с востока; B профиль с запада — рука и яйцо; C его лицо;
D прыжок сбоку (с запада, низко); E с пола у его лица (встаёт);
F через плечо — яйцо на подоконнике и луна; G его сердитое лицо.
"""

from mcfilm import anim, look, particles, props3d, sets

from shots import s2_common as S2

F0, F1 = 1, 288
LANTERN_DOWN = (1.15, 25.5)        # фонарь 1DEX1 на полу (слева от него, восток)
ON_SLAB = (0.5, 23.6)              # на северном полублоке у постамента
LAND = (0.5, 24.45)                # ноги после прыжка (лежит ничком, голова на север)
UP_AT = (0.5, 25.4)                # где встал


def _near(cur, ang):
    return cur + ((ang - cur + 180) % 360 - 180)


def _lerp(p, q, t):
    return tuple(p[i] + (q[i] - p[i]) * t for i in range(len(p)))


def build():
    names = "ABCDEFG"
    cams = {k: look.camera(f"Cam{k}", lens=35, loc=(0, 0, 0)) for k in names}
    room = S2.build_room(F0, F1, camera=None, beats=(), aura_rate=0)
    Z = room["Z"]
    G = Z + S2.FLOOR
    R = Z + S2.RING
    k, a = room["keeper"], room["dex"]
    egg, light = room["room"]["egg"], room["room"]["egg_light"]
    props3d.egg_light_follow(egg, light)
    dl, kl = room["dex_lantern"], room["keeper_lantern"]
    ARM = sets.LANTERN_ARM
    c = kl.constraints[0]                             # её фонарь — в руке с начала
    c.influence = 1.0
    c.keyframe_insert("influence", frame=1)
    ped = (S2.C[0], S2.C[1], Z + 42.0)
    floor_egg = (*S2.EGG_FLOOR, G)
    sill = (*S2.EGG_SILL, Z + 42.0)

    # ================= 1DEX1 =================
    a.place(F0, (*S2.DEX_STOP, G), turn=-45)
    a.pose(F0, "idle", extra={**ARM, "head": (-16, 16, 0), "chest": (-4, 0, 0)})
    a.face(F0, brows="up", lids=0.0, mouth=0.3)
    a.pose(10, "idle", extra={**ARM, "head": (0, 6, 0)}, easing="EASE_IN_OUT")
    a.face(10, brows=0, mouth=0.0)
    # косится на яйцо (налево от него, +y) — хитро
    a.pose(20, "idle", extra={**ARM, "head": (14, 42, 0)}, easing="EASE_IN_OUT")
    a.face(20, brows="down", mouth=0.12)
    a.look(20, 1)
    a.place(22, turn=-45)
    a.place(30, turn=0)
    a.pose(30, "idle", extra={**ARM, "head": (12, 0, 0)}, easing="EASE_IN_OUT")
    a.look(30, 0)
    # ставит фонарь на пол слева от себя
    T_PUT = 32
    a.pose(T_PUT - 1, "crouch", extra={"arm_up.L": (-24, 0, 24), "arm_lo.L": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(T_PUT + 6, "crouch", extra={"arm_up.L": (-14, 0, 14)})
    # встаёт, потирает ладони, быстрый взгляд на неё (направо, −y)
    HANDS = {"arm_up.R": (-52, 0, 26), "arm_lo.R": (-48, 0, 0),
             "arm_up.L": (-52, 0, -26), "arm_lo.L": (-48, 0, 0),
             "chest": (6, 0, 0), "head": (8, 0, 0)}
    a.pose(T_PUT + 14, HANDS, easing="EASE_OUT")
    for i, f in enumerate(range(T_PUT + 16, T_PUT + 27, 3)):
        s = 1 if i % 2 else -1
        a.pose(f, {**HANDS, "arm_up.R": (-52 + 5 * s, 0, 26), "arm_up.L": (-52 - 5 * s, 0, -26),
                   "head": (6, -30 if 2 <= i <= 3 else 0, 0)})
    a.face(T_PUT + 16, brows="down", mouth=0.18)
    # на цыпочках на полублок у постамента
    T_SNEAK = T_PUT + 28
    a.pose(T_SNEAK, anim.SNEAK)
    path = [(*S2.DEX_STOP, G), (0.5, 24.25, G), (*ON_SLAB, R)]
    f = a.walk(T_SNEAK, path, speed=1.4, ease=0.3, turn_rate=360, extra=anim.SNEAK)
    T_AT = f
    a.face(T_AT, brows="down", mouth=0.1)
    # медленно тянет руку
    REACH0 = {**anim.SNEAK, "arm_up.R": (-40, 0, 4), "arm_lo.R": (-30, 0, 0)}
    REACH = {**anim.SNEAK, "chest": (20, 0, 0), "head": (6, 0, 0),
             "arm_up.R": (-76, 0, 6), "arm_lo.R": (-6, 0, 0)}
    a.pose(T_AT + 2, REACH0, easing="EASE_IN_OUT")
    T_POP1 = T_AT + 18
    a.pose(T_POP1 - 1, REACH, easing="EASE_IN")
    # хватает воздух, качнулся вперёд
    GRAB = {**REACH, "chest": (26, 0, 0), "arm_up.R": (-82, 0, 2), "arm_lo.R": (-34, 0, 0)}
    a.pose(T_POP1 + 3, GRAB, easing="EASE_OUT")
    a.tilt(T_POP1, 0, 0)
    a.tilt(T_POP1 + 4, 5, 0)
    a.tilt(T_POP1 + 10, 0, 0)
    a.face(T_POP1 + 2, brows="up", lids=0.0, mouth=0.25)
    a.pose(T_POP1 + 12, {"arm_up.R": (-60, 0, 10), "arm_lo.R": (-50, 0, 0),
                         "head": (30, -8, 0), "chest": (8, 0, 0)}, easing="EASE_IN_OUT")
    a.blink(T_POP1 + 14)
    a.blink(T_POP1 + 19)
    a.pose(T_POP1 + 20, "idle", extra={"head": (12, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_POP1 + 20, mouth=0.05)
    a.pose(T_POP1 + 26, "idle", extra={"head": (4, 36, 0)}, easing="EASE_IN_OUT")
    a.pose(T_POP1 + 33, "idle", extra={"head": (4, -36, 0)}, easing="EASE_IN_OUT")
    # «тук-тук» за спиной: голова через правое плечо, разворот
    T_BEAT1 = T_POP1 + 34
    a.pose(T_POP1 + 41, "idle", extra={"head": (0, -70, 0), "chest": (0, -14, 0)},
           easing="EASE_IN_OUT")
    a.face(T_POP1 + 39, brows="up", lids=0.0)
    a.place(T_POP1 + 41, turn=0)
    T_TURN = T_POP1 + 49
    a.place(T_TURN, turn=-180)
    a.pose(T_TURN, "idle", extra={"head": (6, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_TURN + 2, brows="angry", mouth=0.0)
    # приседает и прыгает «рыбкой»
    a.pose(T_TURN + 8, "crouch", extra={"arm_up.R": (30, 0, -8), "arm_up.L": (30, 0, 8)},
           easing="EASE_IN")
    F_JUMP, N_AIR = T_TURN + 12, 14
    DIVE = {"arm_up.R": (-176, 0, 6), "arm_lo.R": (-4, 0, 0),
            "arm_up.L": (-176, 0, -6), "arm_lo.L": (-4, 0, 0),
            "leg_up.R": (12, 0, 0), "leg_up.L": (8, 0, 0), "head": (-34, 0, 0)}
    a.pose(F_JUMP + 4, DIVE, easing="EASE_OUT")
    p0, p1 = (*ON_SLAB, R), (*LAND, G + 0.14)
    for i in range(N_AIR + 1):
        t = i / N_AIR
        x, y, z = _lerp(p0, p1, t)
        z += 4 * 0.55 * t * (1 - t)
        a.place(F_JUMP + i, (x, y, z), interp="LINEAR")
        a.tilt(F_JUMP + i, x=90 * t ** 1.3, interp="LINEAR")
    T_LAND = F_JUMP + N_AIR
    T_POP2 = T_LAND - 3                                    # за миг до ладоней
    # плюх: отскок, пыль
    a.place(T_LAND + 2, (*LAND, G + 0.2))
    a.place(T_LAND + 5, (*LAND, G + 0.14))
    a.tilt(T_LAND + 2, 86, 0)
    a.tilt(T_LAND + 5, 90, 0)
    PRONE = {**DIVE, "head": (-46, 0, 0)}
    a.pose(T_LAND, {**DIVE, "head": (-10, 0, 0)})
    a.face(T_LAND, brows="up", lids=0.6, mouth=0.3)
    a.pose(T_LAND + 12, PRONE, easing="EASE_OUT")
    a.face(T_LAND + 12, brows="up", lids=0.0, mouth=0.1)
    a.pose(T_LAND + 20, {**PRONE, "arm_up.R": (-164, 0, 8), "arm_up.L": (-166, 0, -8)})
    a.face(T_LAND + 22, brows="angry", mouth=0.0)
    # вскакивает
    T_SPR = T_LAND + 22
    a.tilt(T_SPR, 90, 0)
    a.place(T_SPR, (*LAND, G + 0.14))
    a.pose(T_SPR, PRONE)
    a.tilt(T_SPR + 6, 50, 0)
    a.place(T_SPR + 6, (LAND[0], LAND[1] + 0.4, G + 0.32))
    a.pose(T_SPR + 6, "crouch", extra={"arm_up.R": (-60, 0, 0), "arm_up.L": (-60, 0, 0)})
    a.tilt(T_SPR + 12, 0, 0)
    a.place(T_SPR + 12, (*UP_AT, G))
    a.pose(T_SPR + 12, "crouch")
    a.pose(T_SPR + 18, "idle", extra={"head": (20, 0, 0)}, easing="EASE_OUT")
    a.place(T_SPR + 12, turn=-180)
    # смотрит на пустые ладони, по сторонам
    a.pose(T_SPR + 24, "idle", extra={"arm_up.R": (-50, 0, 10), "arm_lo.R": (-40, 0, 0),
                                       "arm_up.L": (-50, 0, -10), "arm_lo.L": (-40, 0, 0),
                                       "head": (28, 0, 0)}, easing="EASE_IN_OUT")
    a.pose(T_SPR + 30, "idle", extra={"head": (2, 34, 0)}, easing="EASE_IN_OUT")
    a.pose(T_SPR + 36, "idle", extra={"head": (2, -30, 0)}, easing="EASE_IN_OUT")
    T_BEAT2 = T_SPR + 37
    # «тук-тук» из угла: поворачивается к юго-западному окну
    to_sill = _near(-180, anim.Anim.heading(S2.EGG_SILL[0] - UP_AT[0],
                                            S2.EGG_SILL[1] - UP_AT[1]))
    a.place(T_BEAT2 + 2, turn=-180)
    a.place(T_BEAT2 + 12, turn=to_sill)
    a.pose(T_BEAT2 + 12, "idle", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_BEAT2 + 10, brows="up", lids=0.0, mouth=0.2)
    T_HIPS = T_BEAT2 + 20
    a.pose(T_HIPS, "hands_on_hips", extra={"chest": (-6, 0, 0), "head": (-4, 0, 8)},
           easing="EASE_OUT")
    a.face(T_HIPS, brows="angry", mouth=0.0)
    a.pose(T_HIPS + 8, "hands_on_hips", extra={"chest": (-2, 0, 0), "head": (-2, 0, 10)})
    a.pose(F1, "hands_on_hips", extra={"chest": (-2, 0, 0), "head": (-2, 0, 12)})

    # ================= Хранительница =================
    WIN = {"arm_up.L": (-118, 0, 18), "arm_lo.L": (-12, 0, 0), "head": (-14, 0, 0)}
    k.place(F0, (-2.6, 21.6, G), turn=340)
    k.pose(F0, WIN)
    k.face(F0, lids=0.15, brows=0, mouth=0.0)
    k.pose(30, {**ARM, "head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    to_dex = _near(340, anim.Anim.heading(ON_SLAB[0] + 2.6, ON_SLAB[1] - 21.6))
    k.place(T_POP1 + 4, turn=340)
    k.place(T_POP1 + 16, turn=to_dex)
    k.pose(T_POP1 + 16, {**ARM, "head": (6, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_POP1 + 6, brows="up", lids=0.0)
    k.face(T_POP1 + 30, brows=0, lids=0.15)
    to_land = _near(to_dex, anim.Anim.heading(UP_AT[0] + 2.6, UP_AT[1] - 21.6))
    k.place(T_LAND, turn=to_dex)
    k.place(T_LAND + 10, turn=to_land)
    k.pose(T_LAND + 10, {**ARM, "head": (10, 0, 6)})
    k.face(T_HIPS, brows=0, mouth=0.1, lids=0.2)

    k.life(F0, F1, seed=601, amount=0.35, blinks=True, gaze=False)
    a.life(F0, F1, seed=602, amount=0.4)
    k.finish()
    a.finish()
    # фонарь: качается в руке, потом стоит на полу
    props3d.lantern_sway(dl, F0, T_PUT - 6, amp=4.0, period=30, seed=9)
    props3d.lantern_put_down(dl, T_PUT, (*LANTERN_DOWN, G + 11 / 16 * props3d.LANTERN_SCALE))
    props3d.lantern_sway(kl, F0, F1 + 10, amp=3.0, period=34, seed=10)

    # ================= камеры =================
    head = lambda p, z: (p[0], p[1], z)              # noqa: E731
    cuts = [(F0, cams["A"]), (T_AT, cams["B"]), (T_POP1 + 20, cams["C"]),
            (F_JUMP - 6, cams["D"]), (T_LAND + 16, cams["E"]), (T_BEAT2 + 6, cams["F"]),
            (T_HIPS + 2, cams["G"])]
    view = look.view_proxy(cuts)
    props3d.egg_teleport(egg, T_POP1, floor_egg, frm=ped, camera=view, seed=61)
    props3d.egg_teleport(egg, T_POP2, sill, frm=floor_egg, camera=view, seed=62)
    particles.burst("DiveDust", (LAND[0], LAND[1] + 1.0, G + 0.08), T_LAND, kind="poof",
                    count=12, speed=(0.6, 1.6), life=(10, 18), size=(0.14, 0.22),
                    gravity=0.3, camera=view, seed=63, radius=0.6)
    # яйцо: сердце и искры — в трёх местах по очереди
    beats = sorted(set(list(range(8, T_POP1 - 8, 22)) + [T_BEAT1, T_LAND + 2, T_BEAT2,
                                                         T_BEAT2 + 22, T_BEAT2 + 44]))
    beats = [b for b in beats if b <= F1 - 4]
    props3d.egg_heartbeat(egg, light, beats)
    props3d.egg_aura(egg, (F0, T_POP1), camera=view, rate=6.0, seed=1,
                     beats=[b for b in beats if b < T_POP1], at=ped)
    props3d.egg_aura(egg, (T_POP1, T_POP2), camera=view, rate=6.0, seed=2,
                     beats=[b for b in beats if T_POP1 <= b < T_POP2], at=floor_egg)
    props3d.egg_aura(egg, (T_POP2, F1), camera=view, rate=6.0, seed=3,
                     beats=[b for b in beats if b >= T_POP2], at=sill)

    S2.night_look(F0, F1, Z)
    look.camera_move(cams["A"], [
        (F0, (4.3, 21.6, G + 1.75), (-0.3, 23.6, G + 1.0), 24),
        (T_AT - 1, (4.1, 21.75, G + 1.7), (-0.1, 23.6, G + 1.0), 26),
    ], ease="EASE_IN_OUT", shake=0.01, seed=161)
    look.camera_move(cams["B"], [
        (T_AT, (-1.3, 23.0, G + 1.4), (0.5, 23.0, G + 1.3), 35),
        (T_POP1 + 19, (-1.2, 23.05, G + 1.38), (0.5, 23.0, G + 1.3), 40),
    ], ease="EASE_IN_OUT", shake=0.008, seed=162)
    look.camera_move(cams["C"], [
        (T_POP1 + 20, (-0.9, 22.25, Z + 42.95), head(ON_SLAB, R + 1.6), 40),
        (F_JUMP - 7, (-0.95, 22.3, Z + 42.95), head(ON_SLAB, R + 1.5), 36),
    ], ease="EASE_IN_OUT", shake=0.008, seed=163)
    look.camera_move(cams["D"], [
        (F_JUMP - 6, (-2.4, 25.2, G + 0.75), (0.5, 25.0, G + 0.6), 22),
        (T_LAND + 15, (-2.35, 25.3, G + 0.7), (0.5, 25.4, G + 0.4), 24),
    ], ease="EASE_IN_OUT", shake=0.012, seed=164)
    look.camera_move(cams["E"], [
        (T_LAND + 16, (0.55, 27.6, G + 0.35), (0.5, 26.0, G + 0.3), 30),
        (T_SPR + 4, (0.55, 27.6, G + 0.35), (0.5, 26.0, G + 0.35), 30),
        (T_SPR + 16, (0.6, 27.5, G + 0.8), head(UP_AT, G + 1.3), 28),
        (T_BEAT2 + 5, (0.65, 27.45, G + 0.85), head(UP_AT, G + 1.4), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=165)
    look.camera_move(cams["F"], [
        (T_BEAT2 + 6, (1.6, 26.3, G + 1.8), (-4.5, 18.5, Z + 42.4), 30),
        (T_HIPS + 1, (1.5, 26.2, G + 1.78), (-4.5, 18.5, Z + 42.5), 34),
    ], ease="EASE_IN_OUT", shake=0.008, seed=166)
    look.camera_move(cams["G"], [
        (T_HIPS + 2, (-0.6, 24.3, G + 1.6), head(UP_AT, G + 1.55), 40),
        (F1, (-0.5, 24.4, G + 1.6), head(UP_AT, G + 1.58), 46),
    ], ease="EASE_IN_OUT", shake=0.008, seed=167)
    S2.cuts(cuts)
    print(f"s2_060: put={T_PUT} at={T_AT} pop1={T_POP1} turn={T_TURN} jump={F_JUMP} "
          f"pop2={T_POP2} land={T_LAND} spring={T_SPR} beat2={T_BEAT2} hips={T_HIPS} "
          f"beats={beats}")
    return dict(frames=(F0, F1))
