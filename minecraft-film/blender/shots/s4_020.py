"""s4_020 · Дозор (8 с = 192 кадра).

Внизу во дворе рыцари в полной броне обходят посты, один несёт фонарь; над
ними на донжоне колышется знамя Ордена. 1DEX1 жуёт и смотрит на них сверху.

Камеры: A — со стены из-за спин двоих: двор, рыцари, знамя на донжоне;
B — спереди на 1DEX1: жуёт, глаза следят за рыцарями.
"""

from mcfilm import anim, cloth, look, props3d, sets, sfx

from shots import s4_common as S4

F0, F1 = 1, 192
T_CUT = 108
PATROL = [(-2.0, -21.5), (19.0, -21.5)]       # вдоль двора с запада на восток


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK

    # знамя Ордена на южной стороне донжона
    cloth.banner("Banner_keep", (0.5, 13.85, Z + 24.0), (0, -1), scale=3.0, seed=41)

    # --- рыцари: дозор по двору ---
    knights = []
    for i in range(4):
        ch = sets.knight(f"Knight_{i}", sets.KNIGHT_SKINS[i], weapon="iron_sword")
        a = anim.Anim(ch)
        x0 = PATROL[0][0] - i * 2.1
        y = PATROL[0][1] + (0.7 if i % 2 else 0.0)
        a.place(F0, (x0, y, Z), turn=90.0)
        a.pose(F0, "hold")
        if i == 0:
            lan = props3d.lantern("Patrol_lantern", power=70.0)
            props3d.hold_lantern(ch, lan, "L")
            props3d.lantern_sway(lan, F0, F1, seed=3)
        a.walk(F0 + 2 * i, [(x0, y, Z), (PATROL[1][0] - i * 2.1, y, Z)], speed=1.05,
               ease=0.4, hold_item=True)
        a.life(F0, F1, seed=420 + i, amount=0.3, blinks=False)
        a.finish()
        knights.append(a)
    sfx.at(F0 + 10, "item/armor/equip_iron", pos=(8.0, -21.5, Z), vol=0.35, pitch=0.8)
    sfx.at(F0 + 70, "item/armor/equip_iron", pos=(12.0, -21.5, Z), vol=0.3, pitch=0.9)

    # --- Белый и 1DEX1 сидят; 1DEX1 жуёт и смотрит вниз ---
    w = S4.white(Z)
    S4.seat(w, F0, S4.WHITE_X, Z, extra={"head": (18, -10, 0)})
    w.pose(F1, S4.SIT, extra={"head": (20, -16, 0)}, easing="EASE_IN_OUT")
    w.life(F0, F1, seed=421, amount=0.35, blinks=True, gaze=False)
    w.finish()
    d = S4.dex(Z, pie=False)
    S4.seat(d, F0, S4.DEX_X, Z, extra={"head": (30, -28, 0)})
    # глазами и головой следит за дозором (с запада на восток — справа налево
    # для него: он смотрит на север, запад — слева)
    d.pose(T_CUT, S4.SIT, extra={"head": (30, -4, 0)}, easing="EASE_IN_OUT")
    d.pose(F1, S4.SIT, extra={"head": (28, 10, 0)}, easing="EASE_IN_OUT")
    for k, fr in enumerate(range(F0 + 4, F1 - 10, 7)):
        d.face(fr, mouth=0.28 if k % 2 == 0 else 0.04)
    for fr in (20, 62, 118, 160):
        sfx.at(fr, "random/eat", obj=d.rig, vol=0.3)
    d.face(T_CUT + 20, brows="up")
    d.life(F0, F1, seed=422, amount=0.3, blinks=True, gaze=False)
    d.finish()

    # --- камеры ---
    camA = S4.camera("CamA", 28)
    look.camera_move(camA, [
        (F0, (31.3, -35.2, top + 1.9), (21.0, -21.5, Z + 5.0), 24),
        (T_CUT, (31.2, -35.15, top + 1.95), (22.5, -21.0, Z + 5.4), 24),
    ], ease="EASE_IN_OUT", shake=0.01, seed=420)
    camB = S4.camera("CamB", 50)
    look.camera_move(camB, [
        (T_CUT, (30.0, -30.7, top + 0.35), (S4.DEX_X + 0.1, -33.25, top + 0.95), 38),
        (F1, (30.1, -30.85, top + 0.38), (S4.DEX_X + 0.1, -33.25, top + 0.97), 40),
    ], ease="EASE_IN_OUT", shake=0.006, seed=421)
    S4.cuts([(F0, camA), (T_CUT, camB)])
    return dict(frames=(F0, F1))
