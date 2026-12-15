"""s3_130 · ГЛАЗА (10 с = 240 кадров). Конец сцены 3.

У всех злодеев волной загораются глаза. Херобрин поворачивается к просвету
между деревьями и наводит горящий меч на замок на горе под красной луной.
Общий план со спины: силуэты злодеев, светящиеся глаза, замок и луна.
"""

import math

from mathutils import Vector

from mcfilm import anim, sfx, villains as V

from shots import s3_common as S3

F0, F1 = 1, 240
T_LOOK = 100             # все поворачивают головы к замку
T_CUT = 104
T_TURN = 110
T_POINT = 142

# у кого загораются глаза (разметка глаз в лице — свечение ровно в глазницах)
GLOW = {"agent": (1.0, 0.15, 0.1), "infected": (0.35, 1.0, 0.3),
        "shadow": (1.0, 1.0, 1.0), "ghost": (0.85, 0.9, 1.0), "double": (1.0, 0.25, 0.2)}
# волна по кругу (против часовой, как идёт панорама из центра костра): кадр
WAVE = {"agent": 14, "grey": 24, "infected": 36, "ghost": 46, "smile": 62, "shadow": 78,
        "double": 92}


def build():
    out = S3.camp((F0, F1))
    S3.bench()
    fx, fy = S3.FIRE
    gz = S3.GZ
    d = Vector((math.cos(math.radians(S3.TO_CASTLE)), math.sin(math.radians(S3.TO_CASTLE)), 0))
    castle_pt = (fx + d.x * 150, fy + d.y * 150, gz + 30)
    cast = S3.crowd((F0, F1), list(S3.ORDER), seed=130, herobrine=False, double=True,
                    look_at=(T_LOOK, castle_pt), glow=GLOW, finish=False,
                    alive_until=T_LOOK - 6)

    # Грей без шлема (снял в s3_100), Улыбка между деревьями
    face = V.unmasked_skin("skins/12_ser_grey.png", "grey_unmasked")
    gdx, gdy = S3.SPOTS["grey"]
    g = V.build("grey", name="Grey", loc=S3.at(gdx, gdy), turn=S3.face_fire(gdx, gdy),
                skin=face, frame=F0)
    g.pose(F0, "hold")
    g.life(F0, F1, seed=139, amount=0.5, blinks=False, gaze=False)
    cast["grey"] = g
    sdx, sdy = S3.SPOTS["smile"]
    sm = V.build("smile", loc=S3.at(sdx, sdy), turn=S3.face_fire(sdx, sdy), frame=F0)
    sm.pose(F0, "idle", extra={"head": (-4, 0, 0)})
    sm.pose(T_LOOK, "idle", extra={"head": (-4, 0, 0)})
    sm.pose(T_LOOK + 16, "idle", extra={"head": (-6, -30, 8)}, easing="EASE_IN_OUT")
    cast["smile"] = sm

    # волна: глаза загораются один за другим
    for i, (k, t) in enumerate(WAVE.items()):
        a = cast.get(k)
        if a is None:
            continue
        V.eyes_glow(a.ch, F0, strength=0.0, start=0.0, dur=1)
        V.eyes_glow(a.ch, t, strength=12.0, start=0.0, dur=5)
        sfx.at(t, "random/click", pos=tuple(a.rig.location), vol=0.25, pitch=0.5 + 0.06 * i)
    for a in cast.values():
        a.finish()

    # Херобрин с горящим мечом (как в конце s3_120): поворот к замку, меч на замок
    sw = S3.SWORD
    hpos = S3.at(sw[0] - 0.8, sw[1] + 0.2)
    hb = V.build("herobrine", loc=hpos, turn=180.0, frame=F0)
    m = hb.weapon.data.materials[0].copy()
    m.name = "HB_sword_burning_130"
    hb.weapon.data.materials[0] = m
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    img = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    if bsdf is not None:
        if img is not None:
            nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.6
    to_castle = anim.Anim.heading(d.x, d.y)
    to_castle = 180.0 + (((to_castle - 180.0) + 180) % 360 - 180)
    hb.pose(F0, "hold", extra={"arm_up.L": (-20, 0, 4), "arm_lo.L": (-30, 0, 0),
                               "head": (4, 0, 0)})
    hb.pose(T_TURN - 2, "hold", extra={"head": (2, -20, 0)}, easing="EASE_IN_OUT")
    hb.place(T_TURN, turn=180.0)
    hb.place(T_TURN + 22, turn=to_castle)
    hb.pose(T_TURN + 22, "hold", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    point = {"chest": (-4, 10, 0), "head": (-8, -8, 0), "arm_up.R": (-92, 0, 6),
             "arm_lo.R": (-4, 0, 0), "arm_up.L": (-14, 0, 10)}
    hb.pose(T_POINT, "hold", extra={"head": (-4, 0, 0)})
    hb.pose(T_POINT + 12, "hold", extra=point, easing="EASE_OUT")
    hb.pose(F1, "hold", extra=dict(point, **{"arm_up.R": (-95, 0, 6), "head": (-10, -8, 0)}))
    hb.life(F0, T_TURN - 4, seed=131, amount=0.3, blinks=False, gaze=False)
    hb.finish()
    sfx.at(T_POINT + 6, "synth/whoosh", obj=hb.rig, vol=0.8, pitch=0.65)
    sfx.at(T_POINT + 12, "ambient/weather/thunder1", vol=0.7, pitch=0.8, flat=True)

    # камера 1: над костром, панорама по кругу — глаза загораются, когда
    # камера проходит мимо (ведёт на 10° вперёд следующего)
    cam1 = S3.camera("Cam1", 22)
    ang = {k: math.degrees(math.atan2(S3.SPOTS[k][1], S3.SPOTS[k][0])) for k in WAVE}
    keys = []
    prev = None
    for k, t in [("agent", F0)] + list(WAVE.items()) + [("double", T_CUT)]:
        a = ang[k] + (-14 if t == F0 else 4)
        if prev is not None:
            a = prev + ((a - prev) % 360)
        prev = a
        tgt = (fx + 4.0 * math.cos(math.radians(a)), fy + 4.0 * math.sin(math.radians(a)),
               gz + 1.6)
        if not keys or keys[-1][0] < t:
            keys.append((t, (fx, fy, gz + 1.6), tgt, 22))
    S3.camera_move(cam1, keys, ease="EASE_IN_OUT", shake=0.006, seed=130)
    # камера 2: со спины Херобрина, низко — злодеи, меч, просвет, замок, луна
    # (с юго-востока от него: с северо-запада между камерой и ним стоит Тень)
    hp = Vector(hpos)
    side = Vector((-d.y, d.x, 0))
    cam2 = S3.camera("Cam2", 24)
    look_far = hp + d * 60 + Vector((0, 0, 9))
    S3.camera_move(cam2, [
        (T_CUT, tuple(hp - d * 5.0 - side * 1.3 + Vector((0, 0, 1.3))), tuple(look_far), 22),
        (T_POINT + 12, tuple(hp - d * 3.9 - side * 1.0 + Vector((0, 0, 1.2))),
         tuple(look_far), 22),
        (F1, tuple(hp - d * 3.4 - side * 0.8 + Vector((0, 0, 1.1))),
         tuple(look_far + Vector((0, 0, 2))), 24),
    ], ease="EASE_IN_OUT", shake=0.008, seed=131)
    S3.cuts([(F0, cam1), (T_CUT, cam2)])
    _ = out
    return dict(frames=(F0, F1))
