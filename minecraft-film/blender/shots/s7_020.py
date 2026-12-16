"""s7_020 · Маска (9 с = 216 кадров). Музыка «Movement Proposition».

Вагонетки несутся по тоннелю (8 м/с). Из темноты сзади — Маска: бежит по
рельсам, с разбега встаёт на правую стену и бежит по ней боком, потом
взбегает на потолок и бежит вниз головой прямо над ними.
A (1–49): камера впереди на вагонетке смотрит назад: 1DEX1 и Хранительница,
   за ними тоннель; 1DEX1 слышит шаги и оглядывается — Маска догоняет.
B (50–111): сбоку из задней вагонетки: Маска на стене рядом; Хранительница
   тычет в неё посохом — фиолетовые искры по камню, Маска уходит вверх.
C (112–160): снизу из передней вагонетки: Маска вниз головой на потолке;
   1DEX1 выхватывает топор, следит за ней.
D (161–177): Маска срывается с потолка с мечом вниз — 1DEX1 бьёт топором
   снизу вверх: удар, кровь, Маску отбрасывает.
E (178–216): из задней вагонетки назад: Маска кувыркается по рельсам,
   остаётся в темноте, поднимается на колено.
"""

import math

import bpy

from mcfilm import blood, look, minecart, particles, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7

F0, F1 = 1, 216
V = 8.0                       # вагонетки, м/с
Y0 = 22.0                     # y передней вагонетки в F0
CUT_B, CUT_C, CUT_D, CUT_E = 50, 112, 161, 178
VM = 10.0                     # бег Маски, м/с
T_STAFF = 104                 # Хранительница тычет посохом
T_DRAW = 126                  # 1DEX1 выхватывает топор
T_DROP, T_HIT = 168, 171      # Маска срывается — удар топором
FZ = minecart.FLOOR_Z

# путь Маски: (кадров, сдвиг по lx) — в осях S7.surface_frames
#   пол lx = −5,2 (x = 1,8) → угол пол/стена lx = −4 → стена на высоте 1,4
#   (lx = −2,6) → угол стена/потолок lx = 0 → потолок над рельсами lx = 2,5
SEGS = [(49, 0.0), (8, 1.2), (8, 1.4), (38, 0.0), (10, 2.6), (8, 2.5), (46, 0.0)]
LX0 = -5.2


def y1(f):
    """y передней вагонетки (по x = 0,5) в кадре f."""
    return Y0 + V * (f - F0) / 24.0


def mask_path():
    """Ломаная пути Маски и кадры углов. Скорость постоянна (VM), начало
    подобрано так, чтобы в T_DROP она была над 1DEX1."""
    step = VM / 24.0
    dys, f, frames = [], F0, [F0]
    for n, dx in SEGS:
        arc = n * step
        dys.append(math.sqrt(max(arc * arc - dx * dx, 0.0)))
        f += n
        frames.append(f)
    assert frames[-1] == T_DROP, frames
    y = y1(T_DROP) + 0.45 - sum(dys)
    lx = LX0
    pts = [(lx, y, 0.0)]
    for (n, dx), dy in zip(SEGS, dys):
        lx += dx
        y += dy
        pts.append((lx, y, 0.0))
    return pts, frames


def build():
    T = S7.tunnel(F0, F1, station=False)
    sc = bpy.context.scene
    s0 = Y0 - S7.ROUTE[0][1]
    c1, c2, s_of = S7.carts(F0, F1, speeds=[(F0, V), (F1, V)], s0=s0)
    S7.cart_sound(c1, F0, F1, s_of)
    S7.powered_switch(T, F0)          # вне кадра; рельсы станции горят

    # ================= 1DEX1 (передняя вагонетка) =================
    a = S7.dex(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(a, c1)
    a.place(F0, (0.0, 0.0, FZ), turn=180.0)
    LEFT = {**S7.EGG_LEFT, "arm_up.R": (-40, 0, -22), "arm_lo.R": (-50, 0, 0)}
    EGG = dict(S7.EGG_LEFT)
    a.pose(F0, "kneel", extra={**LEFT, "chest": (14, 0, 0), "head": (-10, 0, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.15)
    # шаги сзади: оглядывается через правое плечо
    a.pose(20, "kneel", extra={**LEFT, "chest": (10, 0, 0), "head": (-10, 0, 0)})
    a.pose(28, "kneel", extra={**LEFT, "chest": (-4, -30, 0), "head": (-6, -62, 0)},
           easing="EASE_OUT")
    a.face(30, brows="up", mouth=0.35, lids=0.0)
    a.pose(42, "kneel", extra={**LEFT, "chest": (-6, -26, 0), "head": (-10, -58, 0)})
    # к ней: «сзади!»
    a.pose(48, "kneel", extra={**LEFT, "chest": (-6, 24, 0), "head": (-4, 50, 0)},
           easing="EASE_IN_OUT")
    a.face(48, brows="angry", mouth=0.25)
    a.pose(70, "kneel", extra={**LEFT, "chest": (2, -20, 0), "head": (-14, -50, 0)},
           easing="EASE_IN_OUT")
    a.pose(104, "kneel", extra={**LEFT, "chest": (0, -26, 0), "head": (-20, -56, 0)},
           easing="EASE_IN_OUT")
    # Маска на потолке: голову вверх-назад, топор из-за спины
    a.pose(T_DRAW - 8, "kneel", extra={**LEFT, "chest": (-14, -10, 0), "head": (-50, -24, 0)},
           easing="EASE_IN_OUT")
    a.face(T_DRAW - 8, brows="angry", mouth=0.0, lids=0.0)
    S7.draw_axe_at(a, T_DRAW, base="kneel",
                   extra={**EGG, "chest": (-14, -6, 0), "head": (-46, -16, 0)})
    READY = {**EGG, "arm_up.R": (-60, 0, -14), "arm_lo.R": (-50, 0, 0)}
    a.pose(146, "kneel", extra={**READY, "chest": (-16, 0, 0), "head": (-56, 0, 0)},
           easing="EASE_IN_OUT")     # она над ним
    a.pose(T_DROP - 4, "kneel", extra={**READY, "chest": (-12, 0, 0), "head": (-60, 6, 0)},
           easing="EASE_IN_OUT")
    # удар снизу вверх
    a.pose(T_HIT - 4, "kneel", extra={**EGG, "chest": (8, 14, 0), "head": (-50, 0, 0),
                                      "arm_up.R": (30, 0, -16), "arm_lo.R": (-30, 0, 0)},
           easing="EASE_IN")
    a.face(T_HIT - 4, brows="angry", mouth=0.5, lids=0.0)
    a.pose(T_HIT, "kneel", extra={**EGG, "chest": (-4, -10, 0), "head": (-44, 0, 0),
                                  "arm_up.R": (-92, 0, -8), "arm_lo.R": (30, 0, 0)},
           easing="EASE_OUT")
    a.pose(T_HIT + 5, "kneel", extra={**EGG, "chest": (-14, -14, 0), "head": (-36, 0, 0),
                                      "arm_up.R": (-122, 0, 6), "arm_lo.R": (34, 0, 0)},
           easing="EASE_OUT")
    sfx.at(T_HIT - 3, "entity/player/attack/sweep", obj=a.rig, vol=0.8, pitch=0.9)
    a.pose(T_HIT + 18, "kneel", extra={**READY, "chest": (-4, -30, 0), "head": (-10, -60, 0)},
           easing="EASE_IN_OUT")
    a.face(T_HIT + 18, brows="angry", mouth=0.0, lids=0.1)
    a.pose(F1, "kneel", extra={**READY, "chest": (-2, -30, 0), "head": (-8, -62, 0)})
    a.life(F0, F1, seed=7021, amount=0.2, gaze=False)
    a.finish()
    egg, _ = S7.held_egg(a, F0, loc=S7.EGG_AT_LEFT)

    # ================= Хранительница (задняя) =================
    k = S6.keeper(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(k, c2)
    k.place(F0, (0.0, 0.0, FZ), turn=180.0)
    CR = {**S6.STAFF_ACROSS, "chest": (14, 0, 0), "head": (-16, 0, 0)}
    k.pose(F0, "crouch", extra=CR)
    k.pose(26, "crouch", extra=CR)
    k.pose(34, "crouch", extra={**S6.STAFF_ACROSS, "chest": (0, -30, 0), "head": (-6, -60, 0)},
           easing="EASE_OUT")
    k.face(34, brows="angry")
    k.pose(70, "crouch", extra={**S6.STAFF_ACROSS, "chest": (0, -40, 0), "head": (-8, -50, 0)},
           easing="EASE_IN_OUT")
    # к стене (вправо-назад): посох — тычок
    POKE0 = {"chest": (-6, -50, 0), "head": (-10, -30, 0),
             "arm_up.R": (-30, 0, 40), "arm_lo.R": (-70, 0, 0),
             "arm_up.L": (-50, 0, -30), "arm_lo.L": (-44, 0, 0)}
    POKE1 = {"chest": (6, -62, 0), "head": (-12, -20, 0),
             "arm_up.R": (-82, 0, 70), "arm_lo.R": (-4, 0, 0),
             "arm_up.L": (-40, 0, -10), "arm_lo.L": (-30, 0, 0)}
    k.pose(T_STAFF - 8, "crouch", extra=POKE0, easing="EASE_IN_OUT")
    k.pose(T_STAFF, "crouch", extra=POKE1, easing="EASE_OUT")
    sfx.at(T_STAFF - 3, "entity/player/attack/sweep", obj=k.rig, vol=0.7, pitch=1.2)
    k.pose(T_STAFF + 10, "crouch", extra={**POKE0, "head": (-40, -20, 0)}, easing="EASE_IN_OUT")
    # Маска проносится над головой: пригибается, смотрит вверх
    k.pose(132, "crouch", extra={**S6.STAFF_ACROSS, "chest": (20, 0, 0), "head": (-40, 0, 0)},
           easing="EASE_IN_OUT")
    k.pose(150, "crouch", extra={**S6.STAFF_UP, "chest": (6, 0, 0), "head": (-50, 0, 0)},
           easing="EASE_IN_OUT")
    k.pose(T_HIT + 10, "crouch", extra={**S6.STAFF_ACROSS, "chest": (0, -30, 0),
                                        "head": (-6, -60, 0)}, easing="EASE_IN_OUT")
    k.pose(F1, "crouch", extra={**S6.STAFF_ACROSS, "chest": (2, -34, 0), "head": (-6, -62, 0)})
    k.life(F0, F1, seed=7022, amount=0.2, gaze=False)
    k.finish()

    # ================= Маска (бег по полу, стене, потолку) =================
    fr1, fr2 = S7.surface_frames("MaskRun")
    pts, fr = mask_path()
    f_c1, f_c2 = fr[2], fr[5]               # ноги в углу: пол/стена, стена/потолок
    S7.surface_turn(fr1, f_c1, dur=4)
    S7.surface_turn(fr2, f_c2, dur=4)
    m = S5.villain("mask", frame=F0, loc=pts[0], turn=180.0, name="Mask")
    m.rig.parent = fr2
    m.rig.matrix_parent_inverse.identity()
    m.place(F0, pts[0], turn=180.0)
    end = m.walk(F0, pts, speed=VM, ease=0.04, hold_item=True)
    # срывается с потолка: толчок вниз (lz растёт — от потолка), меч к 1DEX1
    DIVE = {"chest": (30, 0, 0), "head": (20, 0, 0),
            "arm_up.R": (-150, 0, -10), "arm_lo.R": (-20, 0, 0),
            "arm_up.L": (-120, 0, 20), "arm_lo.L": (-30, 0, 0),
            "leg_up.R": (20, 0, 0), "leg_lo.R": (40, 0, 0),
            "leg_up.L": (30, 0, 0), "leg_lo.L": (20, 0, 0)}
    m.free(end, F1)
    lx_c, y_d = pts[-1][0], pts[-1][1]
    for f in range(end, T_HIT + 1):
        t = (f - end) / 24.0
        m.place(f, (lx_c, y_d + VM * t, 0.5 * t + 4.9 * t * t), interp="LINEAR")
    m.pose(end + 2, "idle", extra=DIVE, easing="EASE_OUT")
    sfx.at(end, "synth/whoosh", obj=m.rig, vol=0.7, pitch=1.2)
    # удар: отбрасывает назад (по ходу вагонеток — отстаёт) и крутит
    zh = 0.5 * (T_HIT - end) / 24 + 4.9 * ((T_HIT - end) / 24) ** 2
    yh = y_d + VM * (T_HIT - end) / 24
    for f in range(T_HIT + 1, CUT_E + 1):
        t = (f - T_HIT) / 24.0
        m.place(f, (lx_c, yh + 2.0 * t, max(0.05, zh - 2.2 * t + 7.0 * t * t)), interp="LINEAR")
    path = 'pose.bones["cog"].rotation_euler'
    m.key(path, 0, T_HIT, 0.0, "LINEAR", "cog")
    m.key(path, 0, CUT_E, math.radians(-100), "LINEAR", "cog")
    m.pose(T_HIT + 1, "knocked", extra={"arm_up.R": (-20, 0, -60), "arm_up.L": (-20, 0, 60)})
    m.pose(CUT_E, "tuck")
    m.finish()
    S5.hide_from(m, CUT_E)
    # точка удара (мир): голова Маски над 1DEX1
    hit_w = (S7.ROUTE[0][0], yh, 4.0 - zh - 1.75)
    blood.hurt(m, T_HIT, dur=10, strength=0.55)
    blood.spurt("MaskHit", hit_w, T_HIT + 1, direction=(0.0, -0.4, 1.0), count=22,
                speed=(2.0, 4.5), seed=7023, inherit=(0.0, V, 0.0), floor=0.0,
                stain_size=(0.1, 0.22))
    sfx.at(T_HIT, "entity/player/attack/crit1", pos=hit_w, vol=1.0)
    sfx.at(T_HIT, "random/glass1", pos=hit_w, vol=0.4, pitch=1.5)      # трещина маски
    sfx.at(T_HIT, "synth/thud", pos=hit_w, vol=0.8)

    # ================= Маска-2: кувырок по рельсам (после склейки) =========
    m2 = S5.villain("mask", frame=F0, loc=(0.5, yh, 0.0), turn=180.0, name="Mask2", aura=False)
    S5.show_from(m2, CUT_E)
    yb = y1(CUT_E) - 2.4
    zb = 1.5
    n_air = 8
    vy = 5.0
    for i in range(n_air + 1):
        t = i / 24.0
        z = max(0.0, zb - 0.5 * 9.8 * t * t - 1.0 * t)
        m2.place(CUT_E + i, (0.55, yb + vy * t, z), turn=180.0, interp="LINEAR")
    m2.pose(CUT_E, "tuck")
    m2.key(path, 0, CUT_E, math.radians(-160), "LINEAR", "cog")
    f_land = CUT_E + n_air
    m2.key(path, 0, f_land, math.radians(-360), "CONSTANT", "cog")
    m2.key(path, 0, f_land + 1, 0.0, "CONSTANT", "cog")
    m2.free(CUT_E, f_land)
    y_l = yb + vy * n_air / 24.0
    # скользит на спине и тормозит
    m2.tilt(CUT_E, x=0.0, interp="LINEAR")
    m2.tilt(f_land - 1, x=0.0, interp="LINEAR")
    m2.tilt(f_land, x=-90.0, interp="LINEAR")
    n_sl = 16
    T_s = n_sl / 24.0
    y_end = y_l
    for i in range(1, n_sl + 1):
        t = i / 24.0
        y_end = y_l + vy * (t - t * t / (2 * T_s))
        m2.place(f_land + i, (0.55, y_end, 0.12), turn=180.0, interp="LINEAR")
    m2.pose(f_land + 1, "sprawl")
    sfx.at(f_land, "synth/thud", obj=m2.rig, vol=0.7)
    sfx.at(f_land + 2, "step/gravel1", obj=m2.rig, vol=0.6)
    m2.pose(f_land + n_sl, "sprawl", extra={"head": (-20, 0, 0)})
    m2._loc = (0.55, y_end, 0.0)
    m2.get_up(f_land + n_sl + 4, dur=34, lying=True, end_pose="crouch")
    m2.finish(ground=False)

    # фиолетовые искры по камню от посоха (Маска ушла вверх)
    p_poke = (2.9, y1(T_STAFF) - S7.CART_GAP - 0.6, 1.2)
    sfx.at(T_STAFF + 1, "dig/stone1", pos=p_poke, vol=0.8)
    sfx.at(T_STAFF + 1, "block/amethyst/resonate", pos=p_poke, vol=0.5, pitch=1.3)

    # ================= камеры (на вагонетках) =================
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABCDE"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"]),
            (CUT_E, cams["E"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)

    def rig_cam(key, cart, keys, shake):
        tgt = look.camera_move(cams[key], keys, ease="EASE_IN_OUT", shake=shake,
                               seed=7030 + ord(key))
        S7.on_cart(cams[key], cart)
        S7.on_cart(tgt, cart)

    # A: впереди, смотрит назад поверх 1DEX1 в тоннель
    rig_cam("A", c1, [
        (F0, (0.95, 2.0, 2.05), (0.1, -6.0, 0.85), 24),
        (CUT_B - 1, (0.9, 1.8, 1.9), (0.2, -5.0, 1.05), 22),
    ], 0.012)
    # B: из задней вагонетки к правой стене
    rig_cam("B", c2, [
        (CUT_B, (-1.3, -0.6, 1.2), (2.8, -4.2, 1.3), 22),
        (T_STAFF, (-1.3, -0.5, 1.2), (2.6, -2.1, 1.5), 22),
        (CUT_C - 1, (-1.3, -0.5, 1.25), (2.4, -1.6, 2.6), 22),
    ], 0.012)
    # C: снизу из передней вагонетки, вверх-назад
    rig_cam("C", c1, [
        (CUT_C, (-0.3, 1.35, 1.3), (0.35, -2.4, 3.0), 18),
        (CUT_D - 1, (-0.3, 1.3, 1.25), (0.25, -0.9, 3.3), 18),
    ], 0.01)
    # D: сбоку на 1DEX1 — удар вверх
    rig_cam("D", c1, [
        (CUT_D, (1.5, 1.0, 0.85), (0.05, 0.1, 2.0), 22),
        (CUT_E - 1, (1.55, 0.9, 0.8), (0.05, 0.0, 2.3), 22),
    ], 0.02)
    # E: с задней вагонетки назад, Маска остаётся на рельсах
    rig_cam("E", c2, [
        (CUT_E, (0.55, -0.95, 1.05), (0.45, -6.0, 0.6), 26),
        (F1, (0.55, -0.95, 1.1), (0.45, -9.0, 0.35), 30),
    ], 0.015)
    particles.burst("StaffWall", p_poke, T_STAFF + 1, kind="portal", count=18,
                    speed=(1.0, 2.6), life=(8, 18), size=(0.1, 0.04), gravity=0.6, seed=7024,
                    radius=0.15, camera=view)
    return dict(frames=(F0, F1))
