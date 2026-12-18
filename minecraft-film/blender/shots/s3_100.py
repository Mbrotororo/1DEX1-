"""s3_100 · СЭР ГРЕЙ (14 с = 336 кадров). Музыка: «Evil March».

Шаги по листьям. По тропе с юга из тумана в лагерь входит рыцарь в железной
броне с копьём. Все злодеи поворачивают головы. Он подходит к пню с картой,
останавливается напротив Херобрина и снимает шлем: лицо в шрамах, красный
глаз. Стоп-кадр в красный.
"""

import math

from mathutils import Vector

from mcfilm import sfx, villains as V

from shots import s3_common as S3

F0, F1 = 1, 336
T_WALK = 8
# время снятия шлема считается от остановки (t_stop): см. build()

# уступы рельефа (клетки по x, y = n + 0,5): с +3 на +2 при y = -7,5, на +1 при
# -4,5, на 0 при -1,5 (к востоку от пня). Путь идёт по серединам клеток и
# пересекает уступы поперёк: вдоль края блока (x = 5,5) одна нога была бы в нём
# конец — чуть северо-восточнее SPOTS["grey"]: разворот к Херобрину и рука к
# бедру не задевают угол пня (4,5; -0,5)
PATH = [(3.0, -8.0), (3.0, -6.3), (5.0, -5.1), (5.0, -0.4), (4.64, 0.34)]


def build():
    S3.camp((F0, F1))
    S3.bench()
    gdx, gdy = S3.SPOTS["grey"]
    spot = S3.at(gdx, gdy)
    present = list(S3.ORDER)
    cast = S3.crowd((F0, F1), present, seed=100, look_at=(40, spot))
    hb = cast["herobrine"]

    face = V.unmasked_skin("skins/12_ser_grey.png", "grey_unmasked")
    pts = S3.climb_path(PATH)          # ступеньки в блок — заскакивает, не сквозь край
    g = V.build("grey", name="Grey", loc=pts[0], skin=face, frame=F0,
                turn=V.anim.Anim.heading(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]))
    helm = V.helmet(g.ch, "skins/12_ser_grey.png")
    g.pose(F0, "hold")
    t_stop = g.walk(T_WALK, pts, speed=1.5, hold_item=True)
    T_OFF0 = t_stop + 26              # рука к шлему
    T_OFF = T_OFF0 + 18               # шлем поднят
    T_FREEZE = min(T_OFF + 82, F1 - 20)
    for k in range((t_stop - T_WALK) // 16):
        sfx.at(T_WALK + 6 + k * 16, "step/grass", obj=g.rig, vol=0.45)
    # поворот к Херобрину
    hx, hy, hz = S3.at(*S3.SPOTS["herobrine"])
    to_hb = V.anim.Anim.heading(hx - spot[0], hy - spot[1])
    g.place(t_stop + 4, turn=g._turn)
    g.place(t_stop + 20, turn=g._turn + ((to_hb - g._turn + 180) % 360 - 180))
    g.pose(t_stop + 20, "hold")
    # снимает шлем левой рукой: рука к голове, поднять, опустить к бедру
    g.pose(T_OFF0, "hold", extra={"head": (6, 0, 0)})
    g.pose(T_OFF, "hold", extra={"arm_up.L": (-168, 0, -8), "arm_lo.L": (-24, 0, 0),
                                 "head": (8, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_OFF + 10, "hold", extra={"arm_up.L": (-178, 0, -6), "arm_lo.L": (-14, 0, 0),
                                      "head": (14, 0, 0)}, easing="EASE_OUT")
    g.pose(T_OFF + 30, "hold", extra={"arm_up.L": (-18, 0, 14), "arm_lo.L": (-40, 0, 0),
                                      "head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_FREEZE - 4, "hold", extra={"arm_up.L": (-16, 0, 14), "arm_lo.L": (-38, 0, 0),
                                        "head": (-8, 4, 0)})
    g.life(t_stop + 22, T_OFF0 - 2, seed=101, amount=0.3, blinks=False, gaze=False)
    S3.hold_still(g, T_FREEZE, 14)
    g.finish()
    sfx.at(T_OFF + 6, "item/armor/equip_iron", obj=g.rig, vol=0.7)
    V.take_off(g.ch, helm, T_OFF + 8)
    V.eyes_glow(g.ch, T_OFF + 14, strength=6.0, start=0.0, dur=16)
    # Херобрин чуть поворачивает голову к нему
    hb.bone_rot("head", t_stop, (10, 0, 0))
    hb.bone_rot("head", t_stop + 24, (4, 30, 0), easing="EASE_IN_OUT")

    # камера 1: от костра на юг вдоль тропы — Грей выходит из тумана на нас
    fx, fy = S3.FIRE
    gz = S3.GZ
    cam1 = S3.camera("Cam1", 30)
    p0 = Vector(pts[0])
    S3.camera_move(cam1, [
        (F0, (fx + 3.4, fy - 1.0, gz + 1.5), (p0.x, p0.y, p0.z + 1.4), 40),
        (90, (fx + 3.8, fy - 1.2, gz + 1.5), (fx + 5.4, fy - 4.4, gz + 1.5), 34),
        (t_stop, (fx + 2.6, fy + 0.6, gz + 1.55), (spot[0], spot[1], spot[2] + 1.5), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=100)
    # камера 2: со стороны Херобрина — лицо Грея, шлем снимается
    to_g = (Vector(spot[:2]) - Vector((hx, hy))).normalized()
    c2 = Vector(spot[:2]) - to_g * 2.6 + Vector((-to_g.y, to_g.x)) * 0.7
    c3 = Vector(spot[:2]) - to_g * 1.5 + Vector((-to_g.y, to_g.x)) * 0.35
    cam2 = S3.camera("Cam2", 32)
    head = (spot[0], spot[1], spot[2] + 1.62)
    S3.camera_move(cam2, [
        (t_stop + 6, (c2.x, c2.y, spot[2] + 1.45), (spot[0], spot[1], spot[2] + 1.3), 32),
        (T_OFF, (c2.x, c2.y, spot[2] + 1.5), head, 36),
        (T_FREEZE, (c3.x, c3.y, spot[2] + 1.6), head, 46),
        (F1, (c3.x, c3.y, spot[2] + 1.6), head, 46),
    ], ease="EASE_IN_OUT", shake=0.008, seed=101)
    S3.cuts([(F0, cam1), (t_stop + 6, cam2)])
    S3.freeze_tint(T_FREEZE, V.COLOR["grey"])
    _ = cast
    return dict(frames=(F0, F1))
