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
# где встаёт Херобрин (dx, dy): к западу от пня (блок dx 3,5..4,5), как Агент
# в s3_020; трезубца касается ЛЕВОЙ рукой — она ровно над ним
HB_STAND = (3.15, -1.36)


def _near(prev, new):
    return prev + ((new - prev + 180) % 360 - 180)


def _agent_steps_aside(M):
    """Агент стоит у пня (как в толпе: смотрит на карту), а когда Херобрин
    встаёт — отходит на шаг к северу и уступает ему место у карты (иначе
    Херобрин встаёт прямо в него)."""
    adx, ady = S3.SPOTS["agent"]
    apos = S3.at(adx, ady)
    face0 = S3.face_fire(adx, ady)
    ag = V.build("agent", loc=apos, turn=face0, frame=F0)
    base = "hold" if ag.weapon is not None and ag.weapon.parent_bone else "idle"
    ag.pose(F0, base)
    # как у толпы: на кадре 20 все смотрят на карту
    ang = math.degrees(math.atan2(M.x - apos[0], -(M.y - apos[1])))
    rel = max(-70, min(70, ((ang - face0 + 180) % 360) - 180))
    ag.bone_rot("head", 20, (0, 0, 0))
    ag.bone_rot("head", 30, (-4, -rel * 0.8, 0), easing="EASE_IN_OUT")
    ag.bone_rot("chest", 23, (0, 0, 0))
    ag.bone_rot("chest", 34, (0, -rel * 0.25, 0), easing="EASE_IN_OUT")
    # Херобрин встал — шаг в сторону
    t_go = T_HB_UP + 14
    # сначала шаг на северо-запад, прочь от пня: при развороте на месте
    # рука с арбалетом входила в пень
    path = S3.climb_path([(adx, ady), (2.75, -1.2), S3.EXTRA_FLAT[1]])
    to = V.anim.Anim.heading(path[3][0] - apos[0], path[3][1] - apos[1])   # по первому отрезку
    ag.bone_rot("head", t_go - 6, (-4, -rel * 0.8, 0))
    ag.bone_rot("head", t_go + 2, (0, 0, 0), easing="EASE_IN_OUT")
    ag.bone_rot("chest", t_go - 6, (0, -rel * 0.25, 0))
    ag.bone_rot("chest", t_go + 2, (0, 0, 0), easing="EASE_IN_OUT")
    ag.place(t_go - 4, turn=face0)
    ag.place(t_go + 4, turn=_near(face0, to))
    t_in = ag.walk(t_go + 4, path, speed=1.0, hold_item=base == "hold")
    # повернулся к карте и смотрит, как Херобрин к ней подходит
    to_map = V.anim.Anim.heading(M.x - path[-1][0], M.y - path[-1][1])
    ag.place(t_in + 4, turn=ag._turn)
    ag.place(t_in + 16, turn=_near(ag._turn, to_map))
    ag.pose(t_in + 16, base, extra={"head": (10, 0, 0)}, easing="EASE_IN_OUT")
    ag.life(F0, F1, seed=110 + 10, amount=0.6, blinks=True, gaze=False)
    V.alive(ag, F0, 16, seed=110 + 20)
    ag.finish()
    return ag


def build():
    out = S3.camp((F0, F1))
    S3.bench()
    planted_sword()
    mp = S3.map_prop("Map", "map_castle_plan.png")
    M = Vector(mp.location)
    gate = M + Vector((*GATE, 0))
    trident = M + Vector((*TRIDENT, 0))
    present = list(S3.ORDER)
    cast = S3.crowd((F0, F1), present, seed=110, herobrine=False, look_at=(20, tuple(M)),
                    skip=("agent",))
    ag = _agent_steps_aside(M)

    # --- Грей у пня, с северной стороны, лицом к карте (на юг) ---
    face = V.unmasked_skin("skins/12_ser_grey.png", "grey_unmasked")
    gpos = S3.at(*S3.EXTRA_FLAT[0])          # к северу от блока пня, не в нём
    g = V.build("grey", name="Grey", loc=gpos, turn=0.0, skin=face, frame=F0)
    helm = V.helmet(g.ch, "skins/12_ser_grey.png")
    # шлем лежит на земле у пня (меш шлема — в осях персонажа, на высоте
    # головы: низ шлема на 24 px над ногами)
    from mcfilm.character import PX
    helm.parent = None
    helm.location = (M.x + 0.78, M.y + 0.42, (M.z - 1.006) - 24 * PX + 0.75 * PX)
    helm.rotation_euler = (0, 0, math.radians(25))
    g.pose(F0, "hold")
    # наклон к карте, кулак над воротами (не в карте: верх пня — Z+1);
    # подобрано перебором поз (кулак 0,67 м вперёд, 1,15 м над землёй)
    point_gate = {"chest": (40, 0, 0), "head": (20, 0, 0),
                  "arm_up.L": (-118, 0, 6), "arm_lo.L": (-6, 0, 0)}
    g.pose(T_POINT, "hold")
    # рука идёт вверх согнутой у груди, потом вытягивается над картой: прямая
    # снизу прошла бы через край пня
    g.pose(T_POINT + 6, "hold", extra={"chest": (8, 0, 0), "arm_up.L": (-40, 0, 0),
                                       "arm_lo.L": (-120, 0, 0)})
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
    # на развороте кулак с копьём прижат к груди: вытянутый задел бы пень
    CLOSE_R = {"arm_up.R": (30, 0, 3), "arm_lo.R": (-10, 0, 0)}     # кулак чуть за бедром
    g.pose(T_MOON, "hold", extra=CLOSE_R)
    g.place(T_MOON + 16, turn=t_moon)
    elev = math.degrees(math.atan2(mdir.z, math.hypot(mdir.x, mdir.y)))
    g.pose(T_MOON + 18, "hold", extra={**CLOSE_R, "arm_up.L": (-(90 + elev), 0, -4),
                                       "arm_lo.L": (0, 0, 0), "head": (-elev * 0.8, 0, 0)},
           easing="EASE_IN_OUT")
    g.pose(T_MOON + 36, "hold", extra={**CLOSE_R, "arm_up.L": (-(90 + elev), 0, -4),
                                       "arm_lo.L": (0, 0, 0), "head": (-elev * 0.8, 0, 0)})
    g.pose(T_MOON + 62, "hold", extra={**CLOSE_R, "arm_up.L": (-176, 0, -2), "arm_lo.L": (0, 0, 0),
                                       "head": (-42, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_BACK - 2, "hold", extra={**CLOSE_R, "arm_up.L": (-176, 0, -2), "head": (-40, 0, 0)})
    g.place(T_BACK, turn=t_moon)
    g.place(T_BACK + 16, turn=0.0)
    g.pose(T_BACK + 16, "hold", extra=CLOSE_R, easing="EASE_IN_OUT")
    g.pose(T_BACK + 24, "hold", easing="EASE_IN_OUT")

    # --- Херобрин: сидит, встаёт, подходит к карте с запада, касается трезубца ---
    hb = S3.seated_herobrine(F0, F1)
    hb.pose(T_HB_UP, "sit", extra=hb.seated)
    hb.pose(T_HB_UP + 16, "idle", easing="EASE_IN_OUT")
    hpos = S3.at(*S3.SPOTS["herobrine"])
    stand = S3.at(*HB_STAND)                                  # там, где стоял Агент
    hb.place(T_HB_UP + 18, hpos, turn=180.0)
    hb.place(T_HB_UP + 30, turn=_near(180.0, V.anim.Anim.heading(stand[0] - hpos[0],
                                                                    stand[1] - hpos[1])))
    # по земле со ступеньками: заскакивает, а не идёт сквозь край блока
    t_stop = hb.walk(T_HB_UP + 30, S3.climb_path([S3.SPOTS["herobrine"], HB_STAND]),
                     speed=1.15)
    hb.place(t_stop + 8, turn=_near(hb._turn, 90.0))
    # наклон, кулак над трезубцем (0,67 м вперёд, 1,15 м над землёй — выше
    # верха пня); подобрано перебором поз
    touch = {"chest": (40, 0, 0), "head": (20, 0, 0), "arm_up.L": (-118, 0, 0),
             "arm_lo.L": (-6, 0, 0)}
    t_touch = t_stop + 14
    hb.pose(t_stop + 8, "idle")
    # край пня в 0,35 м: рука вверх согнутой у груди, потом над картой
    fold_l = {"chest": (6, 0, 0), "arm_up.L": (-30, 0, 0), "arm_lo.L": (-125, 0, 0)}
    hb.pose(t_touch, "idle", extra=fold_l, easing="EASE_IN_OUT")
    hb.pose(t_touch + 7, "idle", extra={"chest": (16, 0, 0), "head": (14, 0, 0),
                                        "arm_up.L": (-150, 0, 0), "arm_lo.L": (-30, 0, 0)})
    hb.pose(t_touch + 14, "idle", extra=touch, easing="EASE_IN_OUT")
    t_raise = max(T_RAISE, t_touch + 26)
    t_hit = t_raise + 10
    print(f"s3_110: stop={t_stop} touch={t_touch} raise={t_raise} hit={t_hit}")
    # Грей заносит копьё — Херобрин убирает руку: вверх-назад и согнутой вниз
    hb.pose(t_raise - 2, "idle", extra=touch)
    hb.pose(t_raise + 4, "idle", extra={"chest": (16, 0, 0), "head": (16, 0, 0),
                                        "arm_up.L": (-150, 0, -6), "arm_lo.L": (-30, 0, 0)},
            easing="EASE_OUT")
    hb.pose(t_hit + 2, "idle", extra=dict(fold_l, head=(14, 0, 0)), easing="EASE_IN_OUT")
    hb.pose(t_hit + 14, "idle", extra={"chest": (8, 0, 0), "head": (12, 0, 0)},
            easing="EASE_IN_OUT")
    hb.pose(F1, "idle", extra={"chest": (8, 0, 0), "head": (10, -30, 0)})
    hb.life(F0, T_HB_UP - 2, seed=111, amount=0.35, blinks=False, gaze=False)
    hb.finish()

    # --- Грей вонзает копьё в трезубец, глядя на Херобрина ---
    # трезубец в метре (ближе к пню не встать): рука вверх, копьё над головой
    # остриём вверх — и удар сверху наискосок, остриё уходит в трезубец на
    # 10–15 см (в пень), копьё остаётся в кулаке. Поза и поворот копья в
    # кулаке (pre) — перебором: остриё в 6 см от трезубца, кулак на 1,8 м
    from mcfilm import anim
    from mcfilm.fidget import _key_item
    look_hb = {"head": (10, 32, 0)}
    up_r = {"arm_up.R": (-163, 0, 8), "arm_lo.R": (-6, 0, 0), "chest": (0, 0, 0)}
    g.pose(t_raise - 12, "hold", extra=look_hb)
    g.pose(t_raise, dict(anim.POSES["hold"], **look_hb, **up_r), easing="EASE_IN_OUT")
    g.pose(t_hit, dict(anim.POSES["hold"], **look_hb, **up_r))
    g.pose(F1, dict(anim.POSES["hold"], **dict(look_hb, head=(8, 28, 0)), **up_r))
    g.life(F0, T_POINT - 2, seed=112, amount=0.3, blinks=False, gaze=False)
    g.finish()
    V.eyes_glow(g.ch, F0, strength=6.0, start=6.0, dur=1)
    spear = g.weapon
    _key_item(spear, t_raise - 12, 0.0)
    _key_item(spear, t_raise, 0.0, pre=160.0)         # над головой, остриё вверх
    _key_item(spear, t_hit - 4, 0.0, pre=190.0)
    _key_item(spear, t_hit, 0.0, pre=293.0)           # удар: остриё в трезубце
    _key_item(spear, F1, 0.0, pre=293.0)
    sfx.at(t_hit, "item/spear/hit", obj=g.rig, vol=1.0, pitch=0.8)
    sfx.at(t_hit, "synth/thud", vol=0.9, pitch=0.6, flat=True)

    # --- камеры ---
    gz = S3.GZ
    # A: через карту, лицом к Грею — палец на воротах, «рычаг». Из-за его
    # плеча (хоть слева, хоть справа) палец закрывала склонённая голова
    camA = S3.camera("CamA", 30)
    S3.camera_move(camA, [
        (F0, (gate.x + 0.75, gate.y - 1.15, M.z + 1.15),
         (gate.x + 0.05, gate.y + 0.25, M.z + 0.25), 30),
        (T_LEVER, (gate.x + 0.85, gate.y - 1.30, M.z + 1.20),
         (gate.x + 0.05, gate.y + 0.40, M.z + 0.45), 30),
        (T_MOON, (gate.x + 0.95, gate.y - 1.45, M.z + 1.25),
         (gpos[0], gpos[1] - 0.40, M.z + 0.65), 28),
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
    # E: с востока через карту — рука Херобрина на трезубце и его лицо.
    # С юга (камера D) склонённая голова закрывала и руку, и трезубец
    camE = S3.camera("CamE", 32)
    S3.camera_move(camE, [
        (t_stop + 6, (trident.x + 1.45, trident.y - 0.10, M.z + 1.00),
         (trident.x - 0.15, trident.y - 0.10, M.z + 0.30), 30),
        (t_raise + 2, (trident.x + 1.25, trident.y - 0.05, M.z + 0.92),
         (trident.x - 0.10, trident.y - 0.08, M.z + 0.22), 32),
    ], ease="EASE_IN_OUT", shake=0.006, seed=114)
    # D: карта сверху вблизи — копьё бьёт в трезубец
    camD = S3.camera("CamD", 35)
    S3.camera_move(camD, [
        (t_raise + 2, (trident.x + 0.22, trident.y - 1.17, M.z + 1.30),
         (trident.x, trident.y, M.z + 0.09), 35),
        (t_hit, (trident.x + 0.2, trident.y - 1.1, M.z + 1.25),
         (trident.x, trident.y, M.z + 0.12), 36),
        (F1, (trident.x + 0.45, trident.y - 1.55, M.z + 1.55),
         (trident.x, trident.y, M.z + 0.6), 30),
    ], ease="EASE_IN_OUT", shake=0.006, seed=113)
    S3.cuts([(F0, camA), (T_MOON, camB), (T_BACK + 4, camC), (t_stop + 6, camE),
             (t_raise + 2, camD)])
    _ = cast
    return dict(frames=(F0, F1))
