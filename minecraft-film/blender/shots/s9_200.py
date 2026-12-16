"""s9_200 · Дым (9 с = 216 кадров). Фаза 4, мост перед воротами — конец боя.

A (1–60): широко, сверху от ворот: в настиле моста дыра с рваными краями,
   из неё валит дым, тлеют угли. В дыму дрожит слабая воронка-портал — и с
   хлопком схлопывается: фиолетовая вспышка, искры. В конце моста 1DEX1 на
   звук останавливается, оглядывается и поворачивает назад.
B (61–138): сбоку, низко над досками: он возвращается к своему топору,
   ставит носок под рукоять — и подбрасывает его: топор кувыркается и
   ложится рукоятью в ладонь.
C (139–216): спереди, ближе: смотрит на алмазное лезвие (по нему бежит
   блик), убирает топор за спину, ещё раз смотрит на дым — и уходит.

Дыра — те же клетки, что вынесло в s9_190 (S9.BLAST_CELLS). Топор лежит, где
упал в s9_183 (s9_183.AXE_DECK_MW); полёт — по «киношной» гравитации S9.G_F,
в кадре поимки предмет ровно там, где его держит кулак (без скачка).
"""

import math
import random

from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, character, fight, look, particles, sfx
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_160 as P
from shots import s9_183 as P183
from shots import s9_190 as P190
from shots import s9_common as S9

F0, F1 = 1, 216
CUT_B, CUT_C = 61, 139
T_SHAKE = 18            # воронка начинает дрожать
T_COLLAPSE = 32         # схлопывается (за 10 кадров)
T_HEAR = 36             # 1DEX1 слышит хлопок — останавливается
T_TURN = 46             # оборачивается
T_BACK = 56             # идёт назад, к топору
T_FLICK = 112           # носок подбрасывает топор
N_FLY = 16              # кадров в полёте
T_CATCH = T_FLICK + N_FLY
T_LOOK = 146            # смотрит на лезвие
T_SHEATHE = 176         # убирает за спину
T_LEAVE = 194           # уходит
CAM_SEED = 200050
UP = Vector((0.0, 0.0, 1.0))

# конец s9_190 (печать «S9_190 конец: 1DEX1 в (-1.625, -48.947), кадр 262»):
# идёт на юг по мосту
END190 = (-1.625, -48.947)
STAND_GAP = 0.55        # носок под рукоятью: корень на столько позади рукояти


def flick_frames(G, fwd, right, Z):
    """Где стоит, откуда летит топор и где его ловит (мир)."""
    stand = Vector((G.x, G.y, Z)) - fwd * STAND_GAP - right * 0.11
    catch = Vector((stand.x, stand.y, Z)) + fwd * 0.42 + right * 0.24 + UP * 1.02
    return stand, catch


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=200000, rain=0.5,
                               extra=S9.blast_hole)
    Z = env["Z"]
    rnd = random.Random(200)
    K, _D0 = P183.spots(Z)
    KA = P190.knee_at(Z)
    t_h = S9.heading(K, _D0)
    tnt_c = Vector((S5.DROP_CELL[0] + 0.5, S5.DROP_CELL[1] + 0.5, Z + 0.5))
    hole_c = Vector((-2.2, -45.1, Z - 0.2))

    # ================= топор на досках =================
    axe = P183.deck_axe()
    axe.rotation_mode = "QUATERNION"
    m0 = axe.matrix_world.copy()
    G = m0.translation.copy()
    q0 = m0.to_quaternion()

    # ================= 1DEX1 =================
    d_end = Vector((END190[0], END190[1], Z))
    t_s = S9.heading(d_end, Vector((d_end.x + 0.25, d_end.y - 2.0, Z)))   # шёл на юг
    a = S7.dex(frame=F0, loc=tuple(d_end), turn=t_s)
    S5.key_visible(a.axe_hand, F0, False)
    S5.key_visible(a.axe_back, F0, False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    a.place(F0, tuple(d_end), turn=t_s)
    TIRED = fight._add(anim.POSES["stand"], {**S9.WIDE, "chest": (12, 0, 0), "head": (6, 0, 0),
                                             "arm_up.R": (-10, 0, -8), "arm_lo.R": (-24, 0, 0),
                                             "arm_up.L": (-10, 0, 8), "arm_lo.L": (-24, 0, 0)})
    a.pose(F0, TIRED)
    # ещё идёт пару шагов — хлопок за спиной — встал, оглянулся через плечо
    p_stop = d_end + Vector((0.12, -0.55, 0.0))
    f_st = a.walk(F0, [tuple(d_end), tuple(p_stop)], speed=0.9, ease=0.6)
    a.place(max(f_st, T_HEAR), tuple(p_stop), turn=t_s)
    back_yaw = P190.look_yaw(p_stop, hole_c, t_s, lim=75.0)
    a.pose(T_HEAR, fight._add(TIRED, {"head": (-2, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_HEAR + 7, fight._add(TIRED, {"chest": (2, back_yaw * 0.35, 0),
                                          "head": (-6, back_yaw * 0.65, 0)}), easing="EASE_OUT")
    a.face(F0, brows="angry", mouth=0.0, lids=0.45)
    a.face(T_HEAR + 4, brows="up", mouth=0.0, lids=0.1)
    # разворот и назад — к топору
    # встаёт за рукоятью лицом вдоль топора (лезвие — от него): носок под
    # рукоять, и на взлёте лезвие впереди, а не поперёк ног (топор 0,74 м
    # лежит наискось — подход «в лоб» вёл лезвие сквозь бедро)
    tip = max((Vector(c) for c in axe.bound_box), key=lambda c: c.length)
    hd = q0 @ tip
    fwd = Vector((hd.x, hd.y, 0.0)).normalized()
    right = fwd.cross(UP).normalized()          # вправо от взгляда (fwd × UP)
    stand, catch = flick_frames(G, fwd, right, Z)
    t_w = S9.near(S9.heading(p_stop, stand), t_s)       # идёт к месту
    t_g = S9.near(S9.heading(stand, stand + fwd), t_w)  # встал лицом вдоль топора
    a.place(T_TURN, tuple(p_stop), turn=t_s)
    a.place(T_BACK, tuple(p_stop), turn=t_w)
    sfx.mark(a.rig, T_TURN + 4, "step")
    a.pose(T_BACK, fight._add(TIRED, {"head": (4, 0, 0)}), easing="EASE_IN_OUT")
    a.face(T_BACK, brows="angry", mouth=0.0, lids=0.3)
    # ~3 м до топора: прийти и встать не позже T_FLICK − 8 (носок — с места)
    f_arr = a.walk(T_BACK, [tuple(p_stop), tuple(stand)], speed=2.4, ease=0.5)
    assert f_arr <= T_FLICK - 8, (f_arr, T_FLICK)
    a.place(f_arr, tuple(stand), turn=t_w)
    a.place(min(f_arr + 5, T_FLICK - 6), tuple(stand), turn=t_g)
    sfx.mark(a.rig, f_arr + 2, "step")
    LOOKDN = fight._add(TIRED, {"head": (26, 0, 0), "chest": (6, 0, 0)})
    a.pose(f_arr, LOOKDN, easing="EASE_IN_OUT")
    # носок — под рукоять, и рывок ногой вверх
    TOE = fight._add(LOOKDN, {"leg_up.R": (-22, 0, 0), "leg_lo.R": (6, 0, 0),
                              "arm_up.L": (-14, 0, 14), "arm_up.R": (-16, 0, -10)})
    a.pose(T_FLICK - 6, TOE, easing="EASE_IN_OUT")
    a.pose(T_FLICK - 2, fight._add(TOE, {"leg_up.R": (4, 0, 0), "leg_lo.R": (14, 0, 0)}),
           easing="EASE_IN_OUT")
    KICKUP = fight._add(LOOKDN, {"leg_up.R": (-58, 0, 0), "leg_lo.R": (2, 0, 0),
                                 "head": (-26, 0, 0), "chest": (-8, 0, 0),
                                 "arm_up.L": (-20, 0, 20)})
    a.pose(T_FLICK + 2, KICKUP, easing="EASE_OUT")
    READY = fight._add(TIRED, {"head": (-10, 0, 0), "chest": (2, 0, 0)})
    a.pose(T_FLICK + 9, READY, easing="EASE_IN_OUT")
    a.pose(T_CATCH + 2, fight._add(READY, {"head": (6, 0, 0), "drop": 0.6}), easing="EASE_OUT")
    a.pose(T_CATCH + 9, fight._add(READY, {"head": (10, 0, 0)}), easing="EASE_IN_OUT")
    a.face(T_FLICK, brows="angry", mouth=0.0, lids=0.1)
    # смотрит на лезвие: кисть с топором к лицу, поворот
    # корпус выпрямлен, голова почти ровно: лезвие на высоте лица, справа
    LOOK_AXE = fight._add(READY, {"head": (0, -10, 0), "chest": (-8, -4, 0),
                                  "arm_up.R": (-80, 0, 22), "arm_lo.R": (14, 0, 0)})
    a.pose(T_LOOK, LOOK_AXE, easing="EASE_IN_OUT")
    a.pose(T_LOOK + 14, fight._add(LOOK_AXE, {"arm_up.R": (-6, 0, -10), "head": (2, 6, 0)}),
           easing="EASE_IN_OUT")
    a.face(T_LOOK, brows="angry", mouth=0.0, lids=0.35)
    a.face(T_LOOK + 12, brows="up", mouth=0.0, lids=0.2)
    S5.sheathe_axe(a, T_SHEATHE, base="idle", extra=fight._add(S9.WIDE, {"chest": (6, 0, 0)}))
    # на спину — на кадр раньше: кисть уже у плеча, а лезвие на последнем
    # кадре замаха проходило через затылок
    S5.key_visible(a.axe_hand, T_SHEATHE + 4, False)
    S5.key_visible(a.axe_back, T_SHEATHE + 4, True)
    # последний взгляд на дым — и уходит на юг
    t_out = S9.heading(stand, Vector((stand.x - 0.3, -51.5, Z)))
    smoke_yaw = P190.look_yaw(stand, hole_c, t_g, lim=60.0)
    a.pose(T_SHEATHE + 14, fight._add(TIRED, {"head": (-4, smoke_yaw, 0)}), easing="EASE_IN_OUT")
    a.face(T_SHEATHE + 12, brows="angry", mouth=0.0, lids=0.4)
    a.place(T_LEAVE, tuple(stand), turn=t_g)
    f_gone = a.walk(T_LEAVE, [tuple(stand), (stand.x - 0.3, -51.5, Z)], speed=1.15, ease=0.4)
    a.life(F0, F1, seed=200010, amount=0.2, blinks=True, gaze=False)
    a.rig["grip_pref_R"] = [float(F0), 0.0]
    a.finish()

    # ================= кисть ловит: точка поимки =================
    frames = list(range(T_CATCH - 5, T_CATCH + 1))
    miss = fight.reach(a, "R", frames, lambda f: catch, ease_in=4)
    sc.frame_set(T_CATCH)
    mh = P.held_matrix(a.axe_hand, 0.0)
    q_h = mh.to_quaternion()
    p_h = mh.translation.copy()
    S5.key_visible(a.axe_hand, T_CATCH, True)

    # ================= топор в полёте: носок → ладонь =================
    sc.frame_set(T_FLICK)
    p0 = G + UP * 0.03
    g = S9.G_F
    v = (p_h - p0 + UP * (0.5 * g * N_FLY * N_FLY)) / N_FLY

    def flight(k, bulge, sgn):
        """Мир топора на k-м кадре полёта: парабола + дуга вперёд от тела
        (bulge, м, в середине полёта), кувырок вокруг оси «вправо» (sgn −1 —
        на себя, +1 — от себя), в конце — ровно как в кулаке."""
        u = k / N_FLY
        p = p0 + v * k - UP * (0.5 * g * k * k) + fwd * (bulge * math.sin(math.pi * u))
        rot = Quaternion(right, sgn * 2.0 * math.pi * (1.0 - u)) @ q0.slerp(q_h, u)
        return Matrix.Translation(p) @ rot.to_matrix().to_4x4()

    # топор не должен лететь сквозь него самого: вершины предмета против коробок
    # тела (как ITEM в check_contacts); носок в момент подброса и кисть в момент
    # поимки касаются — это задумано
    from mcfilm import hitbox
    import numpy as np
    pts = hitbox.item_points(axe) * np.array(axe.scale)
    pts4 = np.hstack([pts, np.ones((len(pts), 1))])
    blist = [b for b in hitbox.boxes(hitbox.bodies()) if b[0] == a.rig]

    def worst(bulge, sgn):
        w = 0.0
        for k in range(1, N_FLY):
            sc.frame_set(T_FLICK + k)
            pw = (pts4 @ np.array(flight(k, bulge, sgn)).T)[:, :3]
            skip = set()
            if k <= 2:
                skip.add((a.rig.name, "leg_lo.R"))
            if k >= N_FLY - 2:
                skip.add((a.rig.name, "arm_lo.R"))
            d, _who = hitbox.depth(pw, hitbox.frame_parts(blist), skip)
            w = max(w, float(d))
        return w

    tries = [(worst(b, s), b, s) for s in (-1.0, 1.0) for b in (0.0, 0.12, 0.25, 0.4, 0.55)]
    clean = [t for t in tries if t[0] <= 0.02]
    # чище всего — тот, что ближе к задуманному: кувырок на себя, дуга поменьше
    fly_in, bulge, sgn = min(clean, key=lambda t: (t[2] > 0, t[1])) if clean else min(tries)
    P.key_mw(axe, F0, m0)
    P.key_mw(axe, T_FLICK, m0)
    apex = 0.0
    for k in range(1, N_FLY + 1):
        m = flight(k, bulge, sgn)
        apex = max(apex, m.translation.z - Z)
        P.key_mw(axe, T_FLICK + k, m)
    print(f"S9_200 полёт топора: дуга вперёд {bulge:.2f} м, кувырок "
          f"{'на себя' if sgn < 0 else 'от себя'}, вход в тело {fly_in * 100:.1f} см")
    S5.key_visible(axe, T_CATCH, False)
    axe["grip_free"] = 0
    sfx.at(T_FLICK, "item/axe/scrape", pos=tuple(G), vol=0.35, pitch=1.4)
    sfx.at(T_FLICK + 1, "entity/player/attack/sweep", pos=tuple(G), vol=0.35, pitch=1.5)
    sfx.at(T_CATCH, "item/armor/equip_diamond1", obj=a.rig, vol=0.7, pitch=0.9)
    S9.glint(a.axe_hand, T_LOOK + 4, dur=10, strength=55.0, name="Glint200")

    # ================= дыра: дым, угли =================
    particles.smoke("HoleSmoke", tuple(hole_c), (F0, F1), kind="dark_smoke", rate=6.0,
                    life=(40, 70), rise=1.2, drift=(0.5, 0.25), size=(0.5, 1.6), spread=0.5,
                    camera=view, seed=200020)
    particles.smoke("HoleSmoke2", tuple(hole_c + Vector((0.8, -0.4, 0.1))), (F0, F1),
                    kind="smoke", rate=2.5, life=(36, 60), rise=0.9, drift=(0.5, 0.25),
                    size=(0.4, 1.2), spread=0.4, camera=view, seed=200021)
    for k, f in enumerate(range(F0, F1, 9)):
        p = hole_c + Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.25))
        particles.burst(f"Ember{k}", tuple(p), f, kind="spark", count=3, speed=(0.2, 0.7),
                        life=(12, 26), size=(0.035, 0.01), gravity=-0.6, camera=view,
                        seed=200100 + k, radius=0.15)
    ember = look.point("HoleGlow", tuple(hole_c + UP * 0.1), color=(1.0, 0.4, 0.12),
                       power=0.0, radius=0.6)
    for f in range(F0, F1 + 1, 3):
        ember.data.energy = 90.0 + 70.0 * rnd.random()
        ember.data.keyframe_insert("energy", frame=f)
    sfx.at(F0, "fire/fire", pos=tuple(hole_c), vol=0.35, dur=(F1 - F0) / 24.0)

    # ================= воронка: дрожит и схлопывается =================
    fw_h = Vector((math.sin(math.radians(t_h)), -math.cos(math.radians(t_h)), 0.0))
    vc = KA - fw_h * 1.1 + UP * 1.55
    por = S5.portal("WeakP", tuple(vc), t_h, F0 - 60, f_close=T_COLLAPSE, radius=0.5,
                    depth=0.5, spin=0.25, seed=200015, light=0.0, sound=False)
    piv = por.parent
    for f in range(T_SHAKE, T_COLLAPSE + 1, 2):
        j = 0.04 + 0.08 * (f - T_SHAKE) / (T_COLLAPSE - T_SHAKE)
        piv.location = vc + Vector((rnd.uniform(-j, j), rnd.uniform(-j, j), rnd.uniform(-j, j)))
        piv.keyframe_insert("location", frame=f)
    piv.location = vc
    piv.keyframe_insert("location", frame=T_COLLAPSE + 2)
    fl = look.point("WeakP_flicker", tuple(vc + fw_h * 0.3), color=(0.6, 0.25, 1.0),
                    power=0.0, radius=0.3)
    for f in range(F0, T_COLLAPSE + 12, 2):
        e = 50.0 + 110.0 * rnd.random()
        if f >= T_COLLAPSE + 2:
            e = 900.0 * max(0.0, 1.0 - (f - T_COLLAPSE - 2) / 8.0)
        fl.data.energy = e
        fl.data.keyframe_insert("energy", frame=f)
    particles.burst("WeakP_pop", tuple(vc), T_COLLAPSE + 8, kind="portal", count=36,
                    speed=(1.5, 4.5), life=(14, 28), size=(0.12, 0.05), gravity=0.0,
                    camera=view, seed=200016, radius=0.2)
    sfx.at(T_SHAKE, "portal/portal", pos=tuple(vc), vol=0.4, pitch=1.6, dur=0.6)
    sfx.at(T_COLLAPSE + 7, "portal/trigger", pos=tuple(vc), vol=0.55, pitch=1.7)
    sfx.at(T_COLLAPSE + 8, "random/explode1", pos=tuple(vc), vol=0.25, pitch=1.8)

    # ================= камеры =================
    # A: сверху от ворот: дыра и дым на первом плане, воронка, вдали — он
    pA = Vector((1.6, -42.3, Z + 3.4))
    look.camera_move(cams["A"], [
        (F0, tuple(pA), tuple(hole_c.lerp(d_end, 0.35) + UP * 0.6), 30),
        (CUT_B - 1, tuple(pA + Vector((0.3, -0.5, -0.4))), tuple(hole_c.lerp(d_end, 0.6) + UP * 0.8),
         32),
    ], shake=0.005, seed=CAM_SEED, ease="AUTO")
    # B: сбоку от его пути, невысоко над досками — подходит, носок, топор
    # кувыркается вверх (весь рост и полёт до 1,3 м — в кадре)
    walk_d = (stand - p_stop).xy.to_3d().normalized()
    side_b = -right - walk_d * (-right).dot(walk_d)
    side_b = side_b.normalized() if side_b.length > 0.2 else -right
    mid_w = p_stop.lerp(stand, 0.55)
    pB0 = mid_w + side_b * 5.2 - walk_d * 0.6 + UP * 0.85
    pB1 = stand + side_b * 4.4 - fwd * 0.3 + UP * 0.85
    look.camera_move(cams["B"], [
        (CUT_B, tuple(pB0), tuple(p_stop.lerp(stand, 0.35) + UP * 1.0), 30),
        (f_arr, tuple(pB1), tuple(stand + fwd * 0.3 + UP * 1.0), 30),
        (CUT_C - 1, tuple(pB1 - side_b * 0.4 + UP * 0.1), tuple(stand + fwd * 0.25 + UP * 1.1), 30),
    ], shake=0.004, seed=CAM_SEED + 1, ease="AUTO")
    # C: спереди-справа, чуть снизу (топор в правой — лезвие у лица видно,
    # лицо открыто): лезвие, за спину, взгляд на дым, уходит
    pC0 = stand + fwd * 2.3 - right * 1.3 + UP * 1.1
    aimC = stand + fwd * 0.4 + UP * 1.35
    pE = S9.root(a, F1)
    look.camera_move(cams["C"], [
        (CUT_C, tuple(pC0), tuple(aimC), 36),
        (T_LOOK + 14, tuple(pC0 - fwd * 0.3), tuple(aimC + UP * 0.05), 36),
        (T_LEAVE, tuple(pC0 + Vector((0.0, 0.0, -0.05))), tuple(stand + UP * 1.28), 32),
        (F1, tuple(pC0 - right * 0.3), tuple(pE + UP * 1.2), 30),
    ], shake=0.004, seed=CAM_SEED + 2, ease="AUTO")

    print(f"S9_200 1DEX1 встал {f_st}, к топору {f_arr} (носок {T_FLICK}), поймал {T_CATCH} "
          f"(промах кисти {miss:.3f} м), топор взлетел на {apex:.2f} м, ушёл к {f_gone}")
    _ = (tnt_c, K)
    return dict(frames=(F0, F1))
