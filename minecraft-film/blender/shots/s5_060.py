"""s5_060 · Стена щитов (10 с = 240 кадров).

A (1–80): из двора на проём ворот: из дыма лезут зомби; рыцари бегом
встают в ряд, щиты вперёд. Командор за ними поднимает трезубец: держать!
B (81–168): сбоку вдоль строя: орда врезается в щиты; рыцари толкают щитами
и колют мечами поверх; зомби валятся и рассыпаются дымом. Тёмная кровь.
C (169–240): в проходе: двое рыцарей у рычага — щёлк! Решётка с грохотом
падает и отсекает орду; снаружи зомби давят на прутья.
"""

import random

from mcfilm import blood, sfx

from shots import s5_common as S5

F0, F1 = 1, 240
T_CUT_B, T_CUT_C = 81, 169
T_HIT = 96                    # первая волна врезается в щиты
T_LEVER = 186
T_DROP = 194
WALL_Y = -27.6                # линия щитов (рыцари лицом на юг)
WALL_X = [-3.0, -1.8, -0.6, 0.6, 1.8, 3.0, 4.2]
SKINS = ["knight_01", "knight_02", "knight_03", "knight_04", "knight_05", "knight_06",
         "knight_07"]


def build():
    env = S5.siege(F0, F1, moon_el=21.0)
    Z, w = env["Z"], env["world"]
    rnd = random.Random(560)
    S5.smoke_columns(Z, [(0.5, -40.5, Z + 1.0)], (F0, F1), seed=561)
    from mcfilm import arrows
    arrows.fire_patch("GateFire", [(-2, -41, Z), (2, -41, Z), (1, -44, Z), (-1, -43, Z)],
                      F0 - 40, spread=1, seed=562)
    portc = S5.portcullis(Z)
    S5.portcullis_move(portc, T_DROP, T_DROP + 7, up=False)
    # поднята до T_DROP
    portc.location.z = 5.0
    portc.keyframe_insert("location", index=2, frame=F0)
    lev = S5.lever(Z)
    S5.lever_pull(lev, T_LEVER, down=True)

    # ================= рыцари: бегом в строй =================
    wall = []
    for i, x in enumerate(WALL_X):
        start = (x + rnd.uniform(-1.5, 1.5), WALL_Y + rnd.uniform(3.5, 6.5), Z)
        k = S5.knight(f"Shield{i}", SKINS[i], shield=True, loc=start, turn=0.0)
        k.pose(F0, "hold")
        t0 = 6 + i * 3
        f = k.walk(t0, [start, (x, WALL_Y, Z)], speed=4.0, ease=0.3, hold_item=True)
        k.place(f + 1, turn=0.0)
        k.pose(f + 2, "guard", easing="EASE_OUT")
        sfx.at(f + 2, "item/shield/block1" if i % 2 else "item/shield/block2", obj=k.rig,
               vol=0.35, pitch=0.9 + i * 0.03)
        wall.append(k)

    # командор за строем
    cmd = S5.commander(loc=(0.6, WALL_Y + 3.2, Z), turn=0.0)
    cmd.pose(F0 + 1, "hold")
    cmd.pose(40, "hold", extra={"arm_up.R": (-160, 0, -8), "arm_lo.R": (-10, 0, 0),
                                "head": (-10, 0, 0)}, easing="EASE_OUT")
    cmd.face(40, brows="angry", mouth=0.6)
    cmd.pose(70, "hold", extra={"arm_up.R": (-150, 0, -8), "arm_lo.R": (-14, 0, 0)})
    cmd.pose(84, "hold", easing="EASE_IN_OUT")
    cmd.face(90, brows="angry", mouth=0.1)
    cmd.life(F0, F1, seed=563, amount=0.3, blinks=True)
    cmd.finish()

    # ================= орда =================
    def to_wall(s, r):
        x = max(-3.4, min(4.6, s[0]))
        return [(s[0] * 0.5, -38.0), (x * 0.9, -33.0), (x, WALL_Y - 0.85)]

    # рывок с моста (y -45..-41): все проходят линию решётки (y -37.5) к ~140 кадру,
    # поэтому падающие прутья никого не протыкают
    horde = S5.horde("ZY", 14, (0.5, -43.0), 18, to_wall, spread=(2.2, 2.0),
                     speed=(3.0, 3.6), seed=564, w=w, Z=Z)
    # снаружи у решётки — давят на прутья (после падения)
    outside = S5.horde("ZO", 6, (0.5, -42.5), T_DROP - 40,
                       lambda s, r: [(s[0], -39.1)], spread=(2.0, 1.2), speed=(1.0, 1.4),
                       seed=565, w=w, Z=Z)
    for a in outside:
        a.pose(T_DROP + 10, S5.V.ZOMBIE_ARMS, extra={"chest": (14, 0, 0)})
        a.pose(F1, S5.V.ZOMBIE_ARMS, extra={"chest": (8, 0, 0), "head": (rnd.uniform(-20, 20), 0, 0)})
        a.finish()

    # ================= стычка у щитов =================
    dead = set()
    for n, k in enumerate(wall):
        tb = T_HIT + n * 5 + rnd.randint(0, 4)
        k.pose(tb, "shield_bash", easing="EASE_OUT")
        k.pose(tb + 8, "guard", easing="EASE_IN_OUT")
        if n % 2 == 0:
            k.swing(tb + 14, "thrust", base="guard", speed=1.2)
        k.pose(tb + 34, "guard")
        k.swing(tb + 40, "thrust", base="guard", speed=1.1)
        k.pose(F1, "guard")
        k.life(F0, F1, seed=566 + n, amount=0.2, blinks=False)
        # ближайший зомби получает и падает
        best = None
        for j, z in enumerate(horde):
            if j in dead:
                continue
            S5.bpy.context.scene.frame_set(tb)
            p = z.rig.matrix_world.translation
            d = abs(p.x - WALL_X[n]) + abs(p.y - WALL_Y)
            if best is None or d < best[0]:
                best = (d, j)
        if best and best[0] < 4.0:
            j = best[1]
            dead.add(j)
            z = horde[j]
            blood.hurt(z, tb + 2, dur=10, strength=0.5)
            wp = blood.wound_point(z, "chest", (0.0, 0.1, -0.13))(tb + 16)
            blood.spurt(f"ZYb{j}", wp, tb + 16, direction=(0.0, -0.7, 0.5), count=10,
                        palette=blood.DARK, seed=567 + j, floor=Z)
            S5.mob_die(z, tb + 42, side=rnd.choice((-1, 1)))
    for k in wall:
        k.finish()
    for z in horde:
        z.finish()

    # двое у рычага
    pull = []
    for i, (x, y) in enumerate(((-3.0, -31.1), (-1.9, -31.4))):
        k = S5.knight(f"Lever{i}", ("knight_08", "knight_09")[i], loc=(x, y, Z), turn=180.0)
        k.pose(F0, "hold")
        k.pose(T_LEVER - 10, "hold", extra={"head": (10, 0, 0)})
        if i == 0:
            k.place(T_LEVER - 8, (x, y, Z), turn=0.0)
            k.pose(T_LEVER - 2, "idle", extra={"arm_up.L": (-80, 0, 10), "arm_lo.L": (-20, 0, 0),
                                               "chest": (10, 0, 0)}, easing="EASE_OUT")
            k.pose(T_LEVER + 6, "idle", extra={"arm_up.L": (-40, 0, 10), "arm_lo.L": (-30, 0, 0),
                                               "chest": (20, 0, 0)}, easing="EASE_OUT")
        k.pose(T_DROP + 8, "hold", extra={"head": (-6, -20 if i else 20, 0)}, easing="EASE_OUT")
        k.life(F0, F1, seed=570 + i, amount=0.25, blinks=False)
        k.finish()
        pull.append(k)

    # ================= камеры =================
    camA = S5.camera("CamA", 26)
    S5.look.camera_move(camA, [
        (F0, (3.6, -19.5, Z + 2.6), (0.2, -38.5, Z + 1.6), 26),
        (T_CUT_B - 1, (3.2, -20.6, Z + 2.4), (0.4, -34.0, Z + 1.4), 28),
    ], shake=0.012, seed=560)
    camB = S5.camera("CamB", 30)
    S5.look.camera_move(camB, [
        # с западного края строя, чуть сверху: щиты в профиль, орда — справа
        (T_CUT_B, (-5.4, -27.0, Z + 2.2), (1.0, -28.6, Z + 1.1), 28),
        (T_CUT_C - 1, (-5.3, -27.1, Z + 2.15), (1.2, -28.9, Z + 1.0), 30),
    ], shake=0.015, seed=561)
    camC = S5.camera("CamC", 24)
    S5.look.camera_move(camC, [
        (T_CUT_C, (1.6, -30.6, Z + 1.5), (-1.0, -36.5, Z + 1.6), 24),
        (F1, (1.4, -31.2, Z + 1.45), (0.2, -38.5, Z + 1.4), 26),
    ], shake=0.01, seed=562)
    S5.jolt(camC, T_DROP + 7, amp=0.06, dur=10, seed=2)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    return dict(frames=(F0, F1))
