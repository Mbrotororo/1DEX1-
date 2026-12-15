"""s0_020 · Драконы (14 с = 336 кадров). «Rynos Theme».

Рисунок оживает. A: общий план — стая драконов летит над горами, над
пустым плато (замка ещё нет). B: деревня в долине — по домам и людям
бегут тени крыльев; люди поднимают головы и машут драконам вслед,
драконы проходят над кадром и уходят за горы.
"""

import math

from mcfilm import look, sfx

from shots import s0_common as S0

F0, F1 = 1, 336
T_B = 176                                   # склейка на деревню
SW_NE = (-0.3, 0.954)                       # курс стаи B: с юга к горе замка


def _flock_a():
    """Стая над горами: слева направо по кадру A, клином."""
    base = [(-105.0, -112.0, 112.0), (-5.0, -160.0, 119.0)]
    offs = [(0, 0, 0, 1.15), (-16, -12, -6, 0.95), (-14, 15, 5, 1.0), (-33, -22, -10, 0.85),
            (-30, 30, 8, 0.9)]
    out = []
    for i, (ox, oy, oz, sc) in enumerate(offs):
        p0 = (base[0][0] + ox, base[0][1] + oy, base[0][2] + oz)
        p1 = (base[1][0] + ox * 1.1, base[1][1] + oy, base[1][2] + oz + 3 * (i % 2))
        out.append(S0.picture_dragon(f"DragonA{i}", [(S0.F_LIVE, p0), (T_B + 4, p1)],
                                     S0.F_LIVE, T_B + 4, scale=sc, period=2.0 + 0.17 * i,
                                     phase=0.21 * i))
    return out


def _flock_b(vx, vy, gz):
    """Над деревней с юго-запада на северо-восток: тени бегут по домам раньше,
    чем драконы появляются в кадре."""
    out = []
    lanes = [(-5, 15, 1.1, 0), (9, 19, 0.95, 12), (-16, 17, 0.9, 24), (14, 23, 1.0, 36),
             (0, 26, 0.85, 52)]
    for i, (side, h, sc, delay) in enumerate(lanes):
        nx, ny = -SW_NE[1], SW_NE[0]            # поперёк курса
        cx, cy = vx + nx * side, vy + ny * side
        a = (cx - SW_NE[0] * 150, cy - SW_NE[1] * 150, gz + h - 6)
        b = (cx + SW_NE[0] * 60, cy + SW_NE[1] * 60, gz + h + 22)
        f_a = T_B - 80 + delay
        out.append(S0.picture_dragon(f"DragonB{i}", [(f_a, a), (f_a + 200, b)], f_a,
                                     F1 + 2, scale=sc, period=2.1 + 0.13 * i,
                                     phase=0.3 * i))
    return out


def build():
    S0.build_world(F0, F1, village_on=True, clouds=False, fog_density=0.016)
    vx, vy = S0.VILLAGE
    gz = S0._top(vx, vy) + 1

    _flock_a()
    dragons_b = _flock_b(vx, vy, gz)

    # жители к югу от колодца, лицом к камере B (на юг), смотрят в небо
    turn = math.degrees(math.atan2(-SW_NE[0], SW_NE[1]))       # лицом против курса (на юг)
    folk = [("Vil0", "steve", (0.6, -4.6)), ("Vil1", "alex", (2.6, -5.4)),
            ("Vil2", "noor", (1.6, -3.0)), ("Vil3", "kai", (4.4, -3.6)),
            ("Vil4", "sunny", (-0.4, -2.7)), ("Vil5", "makena", (3.4, -6.6))]
    people = []
    for i, (nm, skin, (dx, dy)) in enumerate(folk):
        x, y = vx + dx, vy + dy
        a = S0.villager(nm, skin, (x, y, S0._top(round(x), round(y)) + 1), turn + (i * 13 % 40) - 20)
        people.append(a)
    # до тени — работают / стоят; когда бежит тень — поднимают головы; потом машут
    for i, a in enumerate(people):
        a.pose(F0, "idle")
        a.pose(T_B + 6 + 3 * i, "idle", extra={"head": (-8, 0, 0)})
        a.pose(T_B + 22 + 4 * i, "idle", extra={"head": (-34, (i % 3 - 1) * 12, 0)},
               easing="EASE_OUT")
        if i % 3 == 2:
            S0.cheer(a, T_B + 40 + 3 * i, F1, period=16, seed=i)
        else:
            S0.wave(a, T_B + 38 + 5 * i, F1, arm="R" if i % 2 == 0 else "L", period=12,
                    seed=i, head=(-38, 0, 0))
        a.life(F0, F1, seed=200 + i, amount=0.5, gaze=False)
        a.finish()

    # A: общий план с юга, сверху: пустое плато горы, долина, стая перед горой
    camA = look.camera("CamA", lens=30)
    look.camera_move(camA, [
        (F0, (-122.0, -176.0, 132.0), (0.0, -10.0, 96.0), 30),
        (T_B, (-116.0, -168.0, 131.0), (0.0, -10.0, 98.0), 31),
    ], ease="EASE_IN_OUT")
    # B: к югу от деревни, снизу вверх: люди лицом к нам, за ними гора
    camB = look.camera("CamB", lens=24)
    gb = S0._top(-55, -104) + 1
    look.camera_move(camB, [
        (T_B, (-55.3, -104.6, gb + 0.55), (-55.8, -97.5, gb + 3.6), 20),
        (T_B + 60, (-55.35, -104.5, gb + 0.55), (-55.8, -97.5, gb + 3.9), 20),
        (F1, (-55.5, -104.0, gb + 0.5), (-56.4, -97.5, gb + 9.5), 20),
    ], ease="EASE_IN_OUT")
    S0.cuts([(F0, camA), (T_B, camB)])

    S0.book_look(F0, F1)
    # рёв над деревней и шорох крыльев
    sfx.at(T_B + 30, "mob/enderdragon/growl2", obj=dragons_b[0].rig, vol=0.5, reach=6.0)
    for i, d in enumerate(dragons_b[:3]):
        sfx.at(T_B + 50 + 18 * i, "mob/enderdragon/wings3", obj=d.rig, vol=0.45, reach=5.0)
    return dict(frames=(F0, F1))
