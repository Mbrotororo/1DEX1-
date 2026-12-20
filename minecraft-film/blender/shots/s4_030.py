"""s4_030 · Сам себя посвятил (12 с = 288 кадров).

1DEX1 берёт лежащий рядом деревянный меч оруженосца и, дурачась, касается
им сначала одного своего плеча, потом другого: сам себя посвящает.
Раскланивается сидя. Потом смотрит на Белого: брови вверх, показывает на
себя, потом мечом на знамя Ордена на донжоне. Когда-нибудь?

Камеры: A — спереди со двора (в воздухе): 1DEX1 и меч; B — двое, знамя
в глубине (из-за плеча 1DEX1, на донжон); C — Белый: спокойное лицо.
"""

from mcfilm import cloth, items, look, sfx

from shots import s4_common as S4

F0, F1 = 1, 288
T_REACH = 24
T_GRAB = 40
T_TAP1 = 82
T_TAP2 = 108
T_BOW = 134
T_LOOK = 166
T_SELF = 184
T_BANNER = 210
T_ASK = 246
T_CUT_B = 180
T_CUT_C = 252


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK
    cloth.banner("Banner_keep", (0.5, 13.85, Z + 24.0), (0, -1), scale=3.0, seed=41)

    # пирог лежит между ними (с s4_010)
    import os
    from mcfilm import paths
    pie = items.build(os.path.join(paths.FILM, "props", "pumpkin_pie_bitten2.png"),
                      px=0.032, grip=(8, 14), obj_name="Pie_on_wall")
    S4.lie(pie, (*S4.PIE_AT, top), yaw=10)

    # --- 1DEX1 ---
    d = S4.dex(Z, pie=False)
    lying = items.build("wooden_sword", obj_name="Squire_sword_lying")
    S4.lie(lying, (*S4.SWORD_AT, top), yaw=S4.SWORD_YAW)
    held = items.build("wooden_sword", obj_name="Squire_sword")
    items.hold(d.ch, held, "L", tilt=20)
    S4.seat(d, F0, S4.DEX_X, Z, extra={"head": (10, 6, 0)})
    d.pose(T_REACH - 8, S4.SIT, extra={"head": (24, -30, 0)}, easing="EASE_IN_OUT")
    # меч лежит позади-слева на дорожке: наклон вбок, рука назад — кулак на
    # рукояти (перебором; прежний кулак висел в полуметре над ней)
    reach = {"chest": (0, 0, -15), "head": (30, -26, 0),
             "arm_up.L": (35, 0, 35), "arm_lo.L": (0, 0, 0)}
    d.pose(T_GRAB, S4.SIT, extra=reach, easing="EASE_IN_OUT")
    # поднял и осмотрел
    look_at = {"head": (16, -10, 0), "arm_up.L": (-58, 0, -6), "arm_lo.L": (-70, 0, 0)}
    d.pose(T_GRAB + 14, S4.SIT, extra=look_at, easing="EASE_OUT")
    d.face(T_GRAB + 14, brows="one_up", mouth=0.15)
    d.pose(T_TAP1 - 12, S4.SIT, extra=dict(look_at, head=(10, -16, 0)))
    # меч — на правое плечо (левая рука через грудь), потом на левое
    tap_r = {"arm_up.L": (-96, 0, -36), "arm_lo.L": (-64, 0, 0), "head": (-6, 18, -6),
             "chest": (-4, 0, 0)}
    d.pose(T_TAP1, S4.SIT, extra=tap_r, easing="EASE_IN_OUT")
    d.pose(T_TAP1 + 5, S4.SIT, extra=dict(tap_r, **{"arm_lo.L": (-72, 0, 0)}))
    d.face(T_TAP1, brows="down", mouth=0.0)
    d.lids(T_TAP1 + 2, 0.5)                          # торжественно прикрыл глаза
    # левое плечо — той же левой рукой: рука вперёд-вверх, меч перехвачен
    # кромкой назад, ложится на верх руки у плеча (поза и хват — перебором;
    # рука над головой вела меч сквозь голову, до 20 см)
    tap_l = {"arm_up.L": (-105, 0, -20), "arm_lo.L": (0, 0, 0), "head": (-6, 0, 14),
             "chest": (-4, 0, 0)}
    # с правого плеча — сначала вперёд, от лица, потом вверх
    d.pose(T_TAP1 + 13, S4.SIT, extra={"arm_up.L": (-80, 0, -10), "arm_lo.L": (-40, 0, 0),
                                        "head": (-6, 10, 0)}, easing="EASE_IN_OUT")
    d.pose(T_TAP2 - 8, S4.SIT, extra={"arm_up.L": (-108, 0, -8), "arm_lo.L": (-12, 0, 0),
                                       "head": (-8, 0, 18)}, easing="EASE_IN_OUT")
    d.pose(T_TAP2, S4.SIT, extra=tap_l, easing="EASE_IN")
    d.pose(T_TAP2 + 5, S4.SIT, extra=dict(tap_l, **{"arm_up.L": (-102, 0, -20)}))
    items.regrip(held, T_TAP2 - 8, 0)
    items.regrip(held, T_TAP2 - 2, -30)
    items.regrip(held, T_TAP2 + 7, -30)
    for fr in (T_TAP1, T_TAP2):
        sfx.at(fr, "dig/wood1", obj=d.rig, vol=0.35, pitch=1.4)
    d.lids(T_TAP2 + 10, 0.0)
    # поклон сидя: правая рука к груди, меч в сторону
    bow = {"chest": (34, 0, 0), "head": (16, 0, 0), "arm_up.R": (-46, 0, 34),
           "arm_lo.R": (-96, 0, 0), "arm_up.L": (-30, 0, 46), "arm_lo.L": (-14, 0, 0)}
    d.pose(T_BOW, S4.SIT, extra=bow, easing="EASE_IN_OUT")
    items.regrip(held, T_BOW - 6, 0)
    d.pose(T_BOW + 12, S4.SIT, extra=dict(bow, chest=(38, 0, 0)))
    d.face(T_BOW, brows="up", mouth=0.3)
    sfx.at(T_BOW, "synth/whoosh", obj=d.rig, vol=0.1, pitch=0.8)
    # к Белому: «а?»
    d.pose(T_LOOK, S4.SIT, extra={"head": (4, 36, 0), "arm_up.L": (-20, 0, 14),
                                   "arm_lo.L": (-40, 0, 0)}, easing="EASE_IN_OUT")
    d.face(T_LOOK + 2, brows="up", mouth=0.1)
    # на себя (большой палец правой к груди)
    me = {"head": (6, 30, 0), "arm_up.R": (-36, 0, 28), "arm_lo.R": (-112, 0, 0),
          "arm_up.L": (-20, 0, 14), "arm_lo.L": (-40, 0, 0)}
    d.pose(T_SELF, S4.SIT, extra=me, easing="EASE_OUT")
    d.pose(T_SELF + 10, S4.SIT, extra=dict(me, **{"arm_lo.R": (-118, 0, 0)}))
    # мечом — на знамя (донжон: впереди-слева и вверх)
    # рука и меч — одной линией на знамя и чуть выше: «туда, наверх»
    # (перебором: прежняя поза вела меч сквозь голову до 20 см)
    to_banner = {"head": (-18, -26, 0), "chest": (-4, -10, 0),
                 "arm_up.L": (-120, 0, -40), "arm_lo.L": (-30, 0, 0),
                 "arm_up.R": (-6, 0, -4), "arm_lo.R": (-20, 0, 0)}
    d.pose(T_BANNER, S4.SIT, extra=to_banner, easing="EASE_OUT")
    d.pose(T_BANNER + 18, S4.SIT, extra=dict(to_banner, **{"arm_up.L": (-123, 0, -40)}))
    d.face(T_BANNER, brows="up", mouth=0.2)
    # снова на Белого: брови домиком, плечи вверх
    ask = {"head": (2, 38, 4), "arm_up.L": (-24, 0, 16), "arm_lo.L": (-46, 0, 0),
           "arm_up.R": (-10, 0, -10), "arm_lo.R": (-50, 0, 0)}
    d.pose(T_ASK, S4.SIT, extra=ask, easing="EASE_IN_OUT")
    d.face(T_ASK, brows="up", mouth=0.05)
    d.pose(F1, S4.SIT, extra=dict(ask, head=(4, 38, 0)))
    d.life(F0, F1, seed=430, amount=0.3, blinks=True, gaze=False)
    d.finish()
    for ob, vis in ((lying, (F0, T_GRAB)), (held, (T_GRAB + 1, F1 + 1))):
        for fr, hid in ((vis[0] - 1, True), (vis[0], False), (vis[1], False), (vis[1] + 1, True)):
            if fr < 1:
                continue
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
    sfx.at(T_GRAB, "dig/wood2", obj=d.rig, vol=0.25, pitch=1.4)

    # --- Белый: жуёт, смотрит во двор, краем глаза — на «посвящение» ---
    w = S4.white(Z)
    S4.seat(w, F0, S4.WHITE_X, Z, extra={"head": (16, -6, 0)})
    w.pose(T_TAP1, S4.SIT, extra={"head": (14, -26, 0)}, easing="EASE_IN_OUT")
    w.pose(T_BOW + 10, S4.SIT, extra={"head": (12, -18, 0)}, easing="EASE_IN_OUT")
    w.pose(T_BANNER + 6, S4.SIT, extra={"head": (-10, -24, 0)}, easing="EASE_IN_OUT")
    w.pose(F1, S4.SIT, extra={"head": (2, -42, 0)}, easing="EASE_IN_OUT")
    for k, fr in enumerate(range(F0 + 6, T_TAP1, 8)):
        w.face(fr, mouth=0.18 if k % 2 == 0 else 0.03)
    w.face(T_TAP1 + 4, mouth=0.0, brows=0)
    w.life(F0, F1, seed=431, amount=0.3, blinks=True, gaze=False)
    w.finish()

    # --- камеры ---
    camA = S4.camera("CamA", 40)
    look.camera_move(camA, [
        (F0, (30.0, -30.2, top + 1.0), (S4.DEX_X - 0.2, -33.3, top + 0.7), 40),
        (T_CUT_B, (29.8, -30.4, top + 1.05), (S4.DEX_X - 0.1, -33.3, top + 0.85), 40),
    ], ease="EASE_IN_OUT", shake=0.008, seed=430)
    camB = S4.camera("CamB", 32)
    look.camera_move(camB, [
        # за плечом 1DEX1, на линии «плечо → знамя»: рука с мечом ведёт взгляд
        (T_CUT_B, (31.62, -35.05, top + 1.45), (0.5, 13.85, Z + 18.5), 30),
        (T_CUT_C, (31.5, -34.95, top + 1.4), (0.5, 13.85, Z + 19.5), 32),
    ], ease="EASE_IN_OUT", shake=0.008, seed=431)
    camC = S4.camera("CamC", 55)
    look.camera_move(camC, [
        (T_CUT_C, (32.6, -31.0, top + 1.05), (S4.WHITE_X, -33.3, top + 0.95), 55),
        (F1, (32.55, -31.1, top + 1.05), (S4.WHITE_X, -33.3, top + 0.95), 58),
    ], ease="EASE_IN_OUT", shake=0.005, seed=432)
    S4.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    return dict(frames=(F0, F1))
