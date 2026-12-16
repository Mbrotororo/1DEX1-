"""s8_040 · Взлёт (9 с = 216 кадров).

A (1–64): с уступа, из-за Хранительницы: дракон пригибается, прыгает с обрыва
   — крылья раскрываются хлопком — проваливается вниз и ловит воздух.
B (65–150): сзади-сверху за драконом: пике к горящему замку, луна над башней.
C (151–216): 1DEX1 на спине крупно: ветер, выхватывает топор, взгляд вперёд.
"""

import math

from mathutils import Vector

from mcfilm import dragon, look, particles, sfx
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8
from shots.s7_080 import keeper_on_ledge

F0, F1 = 1, 216
CUT_B, CUT_C = 65, 151
T_CROUCH = 14
T_LEAP = 27          # отрыв: с этого кадра — полёт
T_DRAW = 168         # выхватывает топор
CASTLE = (2.0, 0.0)  # куда летим (середина замка, xy)


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=35, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(O, F0, F1, view=view)
    L = S8.Ledge()
    FL = L.FL
    DO, D_TURN, dat = S8.young_spot(L)
    Y = S8.YOUNG_SCALE
    z_c = FL + S8.LEG_H["crouch"] * Y / 16.0
    z_l = FL + S8.LEG_H["lie"] * Y / 16.0

    # ================= дракон =================
    d = dragon.build("Dragon", location=(DO[0], DO[1], z_c), facing=D_TURN, scale=Y,
                     eye_glow=14.0)
    S8.key(d, F0, S8.dstate(**S8.YOUNG_END), loc=(DO[0], DO[1], z_c), turn=D_TURN)
    # пригибается: грудь к земле, хвост вверх, крылья приоткрыты
    S8.key(d, T_CROUCH, S8.dstate(neck_base=-6, neck=8, head=(-4, 0), wings="half",
                                  legs="lie", tail_curl=20, tail_lift=-30),
           loc=(DO[0], DO[1], z_l + 0.15), turn=D_TURN)
    S8.key(d, T_LEAP - 3, S8.dstate(neck_base=-8, neck=6, head=(-2, 0), wings="half",
                                    legs="lie", tail_curl=10, tail_lift=-34),
           loc=(DO[0], DO[1], z_l + 0.05), turn=D_TURN)
    # полёт: прыжок над обрывом, провал, пике к замку
    cx, cy = CASTLE[0] - DO[0], CASTLE[1] - DO[1]
    n = math.hypot(cx, cy)
    ux, uy = cx / n, cy / n

    def fw(dist, dz):
        return (DO[0] + ux * dist, DO[1] + uy * dist, z_c + dz)

    path = [(T_LEAP, fw(0.4, 0.4)), (T_LEAP + 9, fw(6.0, 2.2)), (T_LEAP + 25, fw(16.0, -5.0)),
            (T_LEAP + 45, fw(29.0, -9.0)), (110, fw(52.0, -11.0)), (150, fw(76.0, -15.0)),
            (F1, fw(114.0, -24.0))]
    pos = dragon.fly(d, T_LEAP, F1, path, period=1.0, glide=[(T_LEAP, T_LEAP + 12), (74, 112)],
                     roar=[(132, 146)])
    sfx.at(T_LEAP, "mob/enderdragon/wings3", obj=d.rig, vol=1.0, pitch=1.1)
    sfx.at(T_LEAP + 14, "mob/enderdragon/wings1", obj=d.rig, vol=0.8)
    sfx.at(132, "mob/enderdragon/growl1", obj=d.rig, vol=1.0, pitch=0.9)
    sfx.at(T_LEAP, "synth/whoosh", obj=d.rig, vol=0.7, pitch=0.7)
    # камешки с края обрыва при прыжке
    particles.burst("LeapDust", dat(2.4, 0.0, 0.1), T_LEAP, kind="poof", count=18,
                    speed=(1.0, 3.0), life=(14, 26), size=(0.3, 0.14), gravity=-1.0,
                    seed=8401, radius=1.4)

    # ================= 1DEX1 на спине =================
    seat0 = S8.seat_matrix(d, F0)
    a = S7.dex(frame=F0, loc=tuple(seat0.translation), turn=D_TURN)
    S7.axe_hidden_until(a, T_DRAW + 5)
    S8.ride(a, d, F0, F1, step=1)
    R = S8.RIDE
    a.pose(F0, "kneel", extra={**R, "head": (-4, 2, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.2)
    a.pose(T_CROUCH, "kneel", extra={**R, "chest": (30, 0, 0), "head": (-16, 0, 0)},
           easing="EASE_IN_OUT")
    # отрыв: вдавливает в спину, потом сносит назад
    a.pose(T_LEAP + 4, "kneel", extra={**R, "chest": (40, 0, 0), "head": (-24, 0, 0)},
           easing="EASE_OUT")
    a.face(T_LEAP + 2, brows="up", mouth=0.7, lids=0.0)
    a.pose(T_LEAP + 16, "kneel", extra={**R, "chest": (-6, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_LEAP + 18, brows="up", mouth=0.9, lids=0.0)        # «а-а-а!»
    a.pose(T_LEAP + 40, "kneel", extra={**R, "chest": (22, 0, 0), "head": (-12, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_LEAP + 44, brows=0, mouth=0.5, lids=0.0)          # улыбка: летим!
    a.pose(140, "kneel", extra={**R, "chest": (26, 0, 0), "head": (-14, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(146, brows="angry", mouth=0.0, lids=0.2)
    # левая на шипе, правая — за топором
    keep = {k: v for k, v in R.items() if not k.endswith(".R") or k.startswith("leg")}
    f_rdy = S7.draw_axe_at(a, T_DRAW, base="kneel", extra={**keep, "chest": (22, 0, 0)})
    a.pose(F1, "kneel", extra={**keep, "chest": (24, 0, 0), "head": (-12, 0, 0),
                               "arm_up.R": (-40, 0, -10), "arm_lo.R": (-46, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(f_rdy, brows="angry", mouth=0.1, lids=0.25)
    a.life(F0, F1, seed=8402, amount=0.1, gaze=False)
    a.finish()

    # ================= Хранительница на уступе =================
    SAFE_K = dat(1.5, -4.0)[:2]
    k = keeper_on_ledge(F0, SAFE_K, L.heading(SAFE_K, dat(2.0, 0.0)))
    Sx = S6.STAFF_ACROSS
    UP = {"arm_up.R": (-176, 0, 6), "arm_lo.R": (-6, 0, 0), "head": (-26, 0, 0),
          "chest": (-8, 0, 0)}
    k.pose(F0, "idle", extra=UP)
    k.face(F0, brows=0, mouth=0.3, lids=0.1)
    k.place(T_LEAP + 10, (SAFE_K[0], SAFE_K[1], FL), turn=L.heading(SAFE_K, dat(10.0, 0.0)))
    k.pose(T_LEAP + 6, "idle", extra={**UP, "arm_up.L": (-120, 0, -20), "arm_lo.L": (-50, 0, 0)},
           easing="EASE_OUT")                    # ветер от крыльев — заслоняется
    k.face(T_LEAP + 4, brows="up", mouth=0.4, lids=0.8)
    k.pose(T_LEAP + 30, "idle", extra={**Sx, "head": (12, 0, 0), "chest": (6, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(T_LEAP + 32, brows="up", mouth=0.2, lids=0.0)
    k.pose(CUT_B, "idle", extra={**Sx, "head": (8, 0, 0)})
    k.life(F0, CUT_B, seed=8403, amount=0.12, gaze=False)
    k.finish()
    sfx.at(F0, "synth/wind", vol=0.45, flat=True, var=0.0, dur=9.5)

    # ================= камеры =================
    # A: с уступа, из-за Хранительницы
    look.camera_move(cams["A"], [
        (F0, dat(4.0, -12.5, 2.2), dat(1.0, 0.0, 2.0), 24),
        (T_LEAP, dat(4.0, -12.5, 2.2), dat(3.0, 0.0, 2.2), 24),
        (CUT_B - 1, dat(4.5, -12.0, 1.6), dat(20.0, 0.0, -5.0), 24),
    ], shake=0.01, seed=8404)
    # B: сзади-сверху за драконом (ключ раз в 8 кадров)
    kb = []
    for f in list(range(CUT_B, CUT_C, 8)) + [CUT_C - 1]:
        p = pos(f)
        kb.append((f, (p.x - ux * 13.0, p.y - uy * 13.0, p.z + 4.5),
                   (p.x + ux * 22.0, p.y + uy * 22.0, p.z - 3.0), 30))
    look.camera_move(cams["B"], kb, ease="AUTO", shake=0.02, seed=8405)
    # C: из-за его плеча: топор — и горящий замок впереди
    kc = []
    for f in list(range(CUT_C, F1, 6)) + [F1]:
        m = S8.seat_matrix(d, f)
        s = m.translation
        fv = m.to_3x3() @ Vector((0.0, -1.0, 0.0))
        fv.z = 0.0
        fv.normalize()
        rv = Vector((fv.y, -fv.x, 0.0))
        kc.append((f, tuple(s - fv * 3.0 + rv * 1.15 + Vector((0, 0, 1.9))),
                   tuple(s + fv * 9.0 - rv * 0.6 + Vector((0, 0, -0.4))), 26))
    look.camera_move(cams["C"], kc, ease="AUTO", shake=0.012, seed=8406)
    SO.far_clip()
    return dict(frames=(F0, F1))
