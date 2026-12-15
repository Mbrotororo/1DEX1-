"""s3_110 · ПЛАН (16 с = 384 кадра). Музыка: «Evil March» (продолжение).

Без слов, только жесты над картой Агента на пне:
1) Грей ставит палец на нарисованные внутренние ворота и делает рукой
   движение, будто тянет рычаг вниз (щелчок).
2) Показывает на красную луну и ведёт рукой вверх, в зенит.
   (В полночь, когда луна встанет над головой, внутренние ворота откроют.)
3) Херобрин встаёт, подходит к карте и касается пальцем ледяного трезубца
   в зале Ордена (это Командор).
4) Грей, не отводя глаз от Херобрина, вонзает копьё в карту — прямо в
   трезубец. (Командор мой.)
"""

import math

from mathutils import Vector

from mcfilm import items, sfx, villains as V

from shots import s3_common as S3
from shots.s3_010 import planted_sword

F0, F1 = 1, 384
T_POINT = 24
T_LEVER = 74
T_MOON = 118
T_BACK = 196
T_HB_UP = 200
T_RAISE = 318            # Грей заносит копьё (от остановки Херобрина — см. build)

# карта 100×72 px на плоскости 1,25×0,9 м (север карты — +Y)
def map_xy(px, py):
    return (-0.625 + 1.25 * px / 100.0, -0.45 + 0.9 * (1.0 - py / 72.0))


GATE = map_xy(49.5, 50.0)         # внутренние ворота
TRIDENT = map_xy(35.0, 37.0)      # ледяной трезубец в зале Ордена


def _near(prev, new):
    return prev + ((new - prev + 180) % 360 - 180)


def build():
    out = S3.camp((F0, F1))
    S3.bench()
    planted_sword()
    mp = S3.map_prop("Map", "map_castle_plan.png")
    M = Vector(mp.location)
    gate = M + Vector((*GATE, 0))
    trident = M + Vector((*TRIDENT, 0))
    present = list(S3.ORDER)
    cast = S3.crowd((F0, F1), present, seed=110, herobrine=False, look_at=(20, tuple(M)))

    # --- Грей у пня, с северной стороны, лицом к карте (на юг) ---
    face = V.unmasked_skin("skins/12_ser_grey.png", "grey_unmasked")
    gpos = S3.at(S3.STUMP[0] + 0.1, S3.STUMP[1] + 0.68)
    g = V.build("grey", name="Grey", loc=gpos, turn=0.0, skin=face, frame=F0)
    helm = V.helmet(g.ch, "skins/12_ser_grey.png")
    # шлем лежит на земле у пня (меш шлема — в осях персонажа, на высоте
    # головы: низ шлема на 24 px над ногами)
    from mcfilm.character import PX
    helm.parent = None
    helm.location = (M.x + 0.78, M.y + 0.42, (M.z - 1.006) - 24 * PX + 0.75 * PX)
    helm.rotation_euler = (0, 0, math.radians(25))
    g.pose(F0, "hold")
    point_gate = {"chest": (30, 0, 0), "head": (18, 0, 0),
                  "arm_up.L": (-64, 0, -12), "arm_lo.L": (-8, 0, 0)}
    g.pose(T_POINT, "hold")
    g.pose(T_POINT + 14, "hold", extra=point_gate, easing="EASE_IN_OUT")
    g.pose(T_LEVER - 4, "hold", extra=point_gate)
    # рычаг: кулак поднят — и резко вниз
    g.pose(T_LEVER + 6, "hold", extra={"chest": (8, 0, 0), "arm_up.L": (-118, 0, -6),
                                       "arm_lo.L": (-42, 0, 0), "head": (4, 0, 0)},
           easing="EASE_IN_OUT")
    g.pose(T_LEVER + 14, "hold", extra={"chest": (8, 0, 0), "arm_up.L": (-118, 0, -6),
                                        "arm_lo.L": (-42, 0, 0), "head": (4, 0, 0)})
    g.pose(T_LEVER + 19, "hold", extra={"chest": (14, 0, 0), "arm_up.L": (-30, 0, -6),
                                        "arm_lo.L": (-68, 0, 0), "head": (8, 0, 0)},
           easing="EASE_IN")
    sfx.at(T_LEVER + 19, "random/wood_click", obj=g.rig, vol=0.9, pitch=0.7)
    # луна: поворот на северо-восток, рука на луну — и вверх, в зенит
    moon = out.get("moon")
    mdir = (Vector(moon.location) - Vector(gpos)) if moon else Vector((1, 1, 0.3))
    t_moon = _near(0.0, V.anim.Anim.heading(mdir.x, mdir.y))
    g.place(T_MOON, turn=0.0)
    g.pose(T_MOON, "hold")
    g.place(T_MOON + 16, turn=t_moon)
    elev = math.degrees(math.atan2(mdir.z, math.hypot(mdir.x, mdir.y)))
    g.pose(T_MOON + 18, "hold", extra={"arm_up.L": (-(90 + elev), 0, -4), "arm_lo.L": (0, 0, 0),
                                       "head": (-elev * 0.8, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_MOON + 36, "hold", extra={"arm_up.L": (-(90 + elev), 0, -4), "arm_lo.L": (0, 0, 0),
                                       "head": (-elev * 0.8, 0, 0)})
    g.pose(T_MOON + 62, "hold", extra={"arm_up.L": (-176, 0, -2), "arm_lo.L": (0, 0, 0),
                                       "head": (-42, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_BACK - 2, "hold", extra={"arm_up.L": (-176, 0, -2), "head": (-40, 0, 0)})
    g.place(T_BACK, turn=t_moon)
    g.place(T_BACK + 16, turn=0.0)
    g.pose(T_BACK + 16, "hold", easing="EASE_IN_OUT")

    # --- Херобрин: сидит, встаёт, подходит к карте с запада, касается трезубца ---
    hb = S3.seated_herobrine(F0, F1)
    hb.pose(T_HB_UP, "sit", extra=hb.seated)
    hb.pose(T_HB_UP + 16, "idle", easing="EASE_IN_OUT")
    hpos = S3.at(*S3.SPOTS["herobrine"])
    stand = S3.at(S3.STUMP[0] - 0.86, S3.STUMP[1] - 0.05)
    hb.place(T_HB_UP + 18, hpos, turn=180.0)
    hb.place(T_HB_UP + 30, turn=_near(180.0, V.anim.Anim.heading(stand[0] - hpos[0],
                                                                    stand[1] - hpos[1])))
    t_stop = hb.walk(T_HB_UP + 30, [hpos, stand], speed=1.15)
    hb.place(t_stop + 8, turn=_near(hb._turn, 90.0))
    touch = {"chest": (26, 0, 0), "head": (24, 0, 0), "arm_up.R": (-66, 0, 10),
             "arm_lo.R": (-6, 0, 0)}
    t_touch = t_stop + 14
    hb.pose(t_stop + 8, "idle")
    hb.pose(t_touch + 14, "idle", extra=touch, easing="EASE_IN_OUT")
    t_raise = max(T_RAISE, t_touch + 26)
    t_hit = t_raise + 10
    hb.pose(t_hit - 3, "idle", extra=touch)
    hb.pose(t_hit + 3, "idle", extra={"chest": (10, 0, 0), "head": (14, 0, 0),
                                      "arm_up.R": (-30, 0, 16), "arm_lo.R": (-30, 0, 0)},
            easing="EASE_OUT")
    hb.pose(F1, "idle", extra={"chest": (8, 0, 0), "head": (10, -30, 0)})
    hb.life(F0, T_HB_UP - 2, seed=111, amount=0.35, blinks=False, gaze=False)
    hb.finish()

    # --- Грей вонзает копьё в трезубец, глядя на Херобрина ---
    look_hb = {"head": (8, 50, 0)}
    g.pose(t_raise - 12, "hold", extra=look_hb)
    g.pose(t_raise, "hold", extra=dict(look_hb, **{"chest": (-6, -10, 0),
                                                   "arm_up.R": (-168, 0, 12),
                                                   "arm_lo.R": (-10, 0, 0)}),
           easing="EASE_IN_OUT")
    g.pose(t_hit, "hold", extra=dict(look_hb, **{"chest": (30, -14, 0),
                                                 "arm_up.R": (-52, 0, 18),
                                                 "arm_lo.R": (-6, 0, 0)}), easing="EASE_IN")
    g.pose(F1, "hold", extra=dict(look_hb, **{"chest": (24, -12, 0),
                                              "arm_up.R": (-40, 0, 16),
                                              "arm_lo.R": (-20, 0, 0)}))
    g.life(F0, T_POINT - 2, seed=112, amount=0.3, blinks=False, gaze=False)
    g.finish()
    V.eyes_glow(g.ch, F0, strength=6.0, start=6.0, dur=1)
    # копьё в руке до удара, дальше — воткнутое в карту (рукоять наверх)
    spear = g.weapon
    stuck = items.build("grey_spear", obj_name="GreySpear_stuck")
    stuck.rotation_mode = "ZYX"
    stuck.rotation_euler = (0.0, math.radians(90), math.radians(-45 + 12))
    stuck.location = (trident.x, trident.y, M.z + 1.12)
    stuck["grip_free"] = 0
    for ob, shown in ((spear, (1, t_hit - 1)), (stuck, (t_hit, F1 + 1))):
        for fr, hid in ((shown[0] - 1, True), (shown[0], False), (shown[1], False),
                        (shown[1] + 1, True)):
            if fr < 0:
                continue
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
    sfx.at(t_hit, "item/spear/hit", obj=g.rig, vol=1.0, pitch=0.8)
    sfx.at(t_hit, "synth/thud", vol=0.9, pitch=0.6, flat=True)

    # --- камеры ---
    gz = S3.GZ
    # A: над плечом Грея — карта, палец на воротах, «рычаг»
    camA = S3.camera("CamA", 30)
    S3.camera_move(camA, [
        (F0, (gpos[0] - 0.9, gpos[1] + 1.4, M.z + 1.25), (gate.x, gate.y, M.z), 32),
        (T_LEVER, (gpos[0] - 1.1, gpos[1] + 1.2, M.z + 1.35), (gate.x, gate.y, M.z + 0.35), 30),
        (T_MOON, (gpos[0] - 1.2, gpos[1] + 1.1, M.z + 1.4), (gpos[0], gpos[1] - 0.3, M.z + 0.6), 28),
    ], ease="EASE_IN_OUT", shake=0.008, seed=110)
    # B: снизу за спиной Грея — рука на луну, луна и замок в кадре
    md = Vector((mdir.x, mdir.y, 0)).normalized()
    cb = Vector(gpos) - md * 2.6 + Vector((-md.y, md.x, 0)) * 1.0
    camB = S3.camera("CamB", 24)
    S3.camera_move(camB, [
        (T_MOON, (cb.x, cb.y, gpos[2] + 0.9), (gpos[0] + md.x * 6, gpos[1] + md.y * 6,
                                               gpos[2] + 3.2), 26),
        (T_MOON + 70, (cb.x, cb.y, gpos[2] + 0.8), (gpos[0] + md.x * 4, gpos[1] + md.y * 4,
                                                    gpos[2] + 4.6), 24),
        (T_BACK + 4, (cb.x, cb.y, gpos[2] + 0.8), (gpos[0], gpos[1], gpos[2] + 1.9), 26),
    ], ease="EASE_IN_OUT", shake=0.008, seed=111)
    # C: средний план — Херобрин встаёт и идёт к карте, Грей ждёт
    camC = S3.camera("CamC", 28)
    mid = (Vector(hpos) + M) / 2
    S3.camera_move(camC, [
        (T_BACK + 4, (mid.x + 0.6, mid.y - 4.6, gz + 1.7), (hpos[0] + 0.6, hpos[1], gz + 1.1), 28),
        (t_stop, (mid.x + 1.4, mid.y - 4.0, gz + 1.7), (M.x - 0.5, M.y, M.z + 0.5), 30),
    ], ease="EASE_IN_OUT", shake=0.008, seed=112)
    # D: карта сверху вблизи — палец на трезубце, копьё входит рядом
    camD = S3.camera("CamD", 35)
    S3.camera_move(camD, [
        (t_stop + 6, (trident.x + 0.25, trident.y - 1.25, M.z + 1.35),
         (trident.x, trident.y, M.z + 0.05), 34),
        (t_hit, (trident.x + 0.2, trident.y - 1.1, M.z + 1.25),
         (trident.x, trident.y, M.z + 0.12), 36),
        (F1, (trident.x + 0.45, trident.y - 1.55, M.z + 1.55),
         (trident.x, trident.y, M.z + 0.6), 30),
    ], ease="EASE_IN_OUT", shake=0.006, seed=113)
    S3.cuts([(F0, camA), (T_MOON, camB), (T_BACK + 4, camC), (t_stop + 6, camD)])
    _ = cast
    return dict(frames=(F0, F1))
