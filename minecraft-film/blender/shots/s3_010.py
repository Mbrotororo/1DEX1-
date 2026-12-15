"""s3_010 · Лагерь в тёмном лесу. Херобрин у костра (12 с = 288 кадров).
Музыка: «Black Vortex».

Ночь, туман, тёмный дуб. Костёр горит синим огнём душ. Вдали, в просвете
между деревьями, — замок на горе, над ним красная луна. Херобрин сидит на
бревне спиной к нам. Камера медленно подплывает. Он медленно поворачивает
голову через плечо: белые глаза разгораются. Позади него в темноте стоит
Двойник и повторяет движение с опозданием на полсекунды.
"""

import math

from mcfilm import anim, items, look, sfx, villains as V

from shots import s3_common as S3

F0, F1 = 1, 288
T_TURN = 168                 # начинает поворачивать голову
T_EYES = 214                 # глаза разгораются


def planted_sword(name="HB_sword_planted"):
    """Меч Херобрина воткнут в землю у бревна: остриём вниз, рукоять на уровне пояса."""
    sw = items.build("herobrine_greatsword", obj_name=name)
    sw.rotation_mode = "ZYX"
    sw.rotation_euler = (0.0, math.radians(90), math.radians(-45))
    x, y, z = S3.at(*S3.SWORD)
    sw.location = (x, y, z + 0.86)
    sw["grip_free"] = 0
    return sw


def herobrine_seated(frame=F0):
    hb = V.build("herobrine", loc=S3.at(*S3.SPOTS["herobrine"]), turn=180, weapon=False,
                 frame=frame)
    # локти на коленях, голова чуть опущена: смотрит в огонь
    seated = {"chest": (14, 0, 0), "head": (10, 0, 0),
              "arm_up.R": (-52, 0, -8), "arm_lo.R": (-58, 0, 0),
              "arm_up.L": (-52, 0, 8), "arm_lo.L": (-58, 0, 0)}
    hb.pose(frame, "sit", extra=seated)
    return hb, seated


def build():
    out = S3.camp((F0, F1))
    S3.bench()
    planted_sword()
    hb, seated = herobrine_seated()
    hb.pose(T_TURN, "sit", extra=seated)
    # поворот головы через левое плечо — медленно, корпус чуть следом
    turn = dict(seated, **{"head": (2, 0, 0), "chest": (8, 0, 0)})
    hb.pose(T_TURN + 40, "sit", extra=dict(turn, head=(0, 62, 0), chest=(8, 14, 0)),
            easing="EASE_IN_OUT")
    hb.pose(F1, "sit", extra=dict(turn, head=(-2, 66, 0), chest=(8, 15, 0)))
    V.eyes_glow(hb.ch, T_EYES, strength=14.0, start=4.0, dur=10)
    hb.life(F0, F1, seed=31, amount=0.35, blinks=False, gaze=False)
    hb.finish()
    sfx.at(T_TURN + 10, "mob/endermen/stare", obj=hb.rig, vol=0.35, pitch=0.55)

    # Двойник за спиной: стоит, повторяет голову и корпус с опозданием 12 кадров
    dbl = V.build("double", loc=S3.at(*S3.SPOTS["double"]), turn=180, frame=F0)
    dbl.pose(F0, "idle", extra={"head": (10, 0, 0), "chest": (6, 0, 0)})
    V.mirror_delay(hb, dbl, 12, F0, F1, bones=("head", "chest"))
    dbl.finish()

    # камера: из-за деревьев на юго-западе — к спине Херобрина; в конце —
    # его профиль, белый глаз, за ним костёр
    gz = S3.GZ
    fx, fy = S3.FIRE
    hx, hy, hz = S3.at(*S3.SPOTS["herobrine"])
    cam = look.camera("Cam", lens=24)
    cam.data.clip_end = 1500
    S3.camera_move(cam, [
        # край поляны за спиной Херобрина: через костёр — просвет к замку и луне
        (F0, (fx - 6.4, fy - 6.6, gz + 2.5), (fx + 14.0, fy + 11.0, gz + 6.0), 24),
        (90, (fx - 4.6, fy - 5.6, gz + 1.9), (fx + 4.0, fy + 3.2, gz + 2.6), 26),
        (T_TURN, (hx - 2.6, hy - 3.6, hz + 1.45), (hx + 0.4, hy + 1.5, hz + 1.0), 30),
        (T_EYES, (hx - 2.0, hy - 2.0, hz + 1.3), (hx - 0.1, hy + 0.1, hz + 1.15), 38),
        (F1, (hx - 1.75, hy - 1.55, hz + 1.25), (hx - 0.05, hy + 0.05, hz + 1.17), 42),
    ], ease="EASE_IN_OUT", shake=0.01, seed=31)
    return dict(frames=(F0, F1))
