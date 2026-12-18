"""s2_020 · Винтовая лестница (7,5 с = 180 кадров). Музыка «Impending Boom».

Внутри башни темно, только фонари на ступенях у стены светят пятнами по
спирали вверх, в колодце посередине висят фонари на цепи. 1DEX1 с фонарём
входит в дверь и начинает подниматься.

Склейка: уже высоко. Камера на ступенях выше него смотрит вниз по винту:
он поднимается тяжелее, дышит ртом, останавливается, опирается правой рукой
о стену и заглядывает в колодец (там далеко внизу огоньки на цепи), потом
идёт дальше, прямо на камеру.

Лестница: ступень i — блок Z+i (верх Z+i+1), угол середины −90 + (i+0,5)·22,5°
(0 — восток), против часовой; середина башни (0,5; 22,5); путь по r = 5.
Он идёт против часовой: слева у него колодец (фонарь в левой руке над
пустотой), справа стена. Дверь на юге: x 0..1, y 14..15.

Камеры: A — со дна башни на дверь: он входит силуэтом на фоне вечернего
неба, поворачивает на ступени; панорама вверх по винту. B — на ступени 36,5, смотрит вниз по
винту: подъём 30 → 32, отдых, 32 → 35,5 на камеру.
"""

import math

import bpy

from mcfilm import anim, castle, character, items, look, props3d, sets, world

F0, F1 = 1, 180
T_CUT = 80

CLIMB = {"chest": (10, 0, 0), "head": (-6, 0, 0)}
TIRED = {"chest": (16, 0, 0), "head": (-2, 0, 0)}


def _stair_cam(u, Z, r=5.0, h=1.5):
    a = math.radians(castle.KEEP_STAIR_A0 + (u + 0.5) * castle.KEEP_STEP_DEG)
    return (sets.ROOM_C[0] + r * math.cos(a), sets.ROOM_C[1] + r * math.sin(a),
            Z + math.floor(u + 0.5) + 1 + h)            # над верхом ступени


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    camA = look.camera("CamA", lens=20, loc=(0.35, 20.4, Z + 0.75))
    camB = look.camera("CamB", lens=26, loc=_stair_cam(36.5, Z))

    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    lan = props3d.lantern("Lantern")
    props3d.hold_lantern(dex, lan, "L")
    props3d.lantern_sway(lan, F0, F1 + 10, amp=8.0, period=24, seed=5)
    ARM = sets.LANTERN_ARM
    a = anim.Anim(dex)

    # --- A: входит и поднимается по первым ступеням ---
    # ступени — целые блоки: сразу за дверью ступень 0 (её край на y = 16),
    # он доходит до неё, запрыгивает и дальше: по ступени идёт, на следующую прыгает
    start = (0.5, 14.0, Z)                          # в проёме двери (стена y 14..15)
    a.place(F0, start, turn=180)
    a.face(F0, brows=0, mouth=0.0)
    f = a.walk(F0, [start, (0.5, 15.45, Z)], speed=2.3, ease=0.2, turn_rate=360,
               extra=CLIMB, override=ARM)
    # прыжок повыше: голени проходят над кромкой ступени, а не сквозь неё
    f = a.hop_to(f, (0.5, 16.62, Z + 1.0), height=0.34, n_air=7, crouch=2, extra=CLIMB,
                 override=ARM)
    f = sets.keep_climb(a, f, -0.2, 1.0, Z, speed=2.3, extra=CLIMB, override=ARM)
    T_A_END = f
    assert T_A_END <= T_CUT, f"s2_020: часть A кончается на {T_A_END} > склейки {T_CUT}"
    # --- B: высоко, ступени 30..32, отдых, 32..35,5 ---
    p0, p1 = sets.keep_point(30.6, Z), sets.keep_point(30.9, Z)
    a.face(T_CUT, mouth=0.35, brows="sad")
    hb = anim.Anim.heading(p1[0] - p0[0], p1[1] - p0[1])
    a._turn = a._turn + ((hb - a._turn + 180.0) % 360.0 - 180.0)
    a.place(T_CUT, p0, turn=a._turn, interp="LINEAR")
    f = sets.keep_climb(a, T_CUT, 30.6, 32.0, Z, speed=1.8, extra=TIRED, override=ARM)
    T_REST = f
    # правая рука на стену, взгляд вниз, в колодец (колодец слева)
    lean = {**ARM, "chest": (14, 0, 8), "head": (26, 30, 0),
            "arm_up.R": (-84, 0, -37), "arm_lo.R": (-16, 0, 0)}   # ладонь на стене, не в ней
    a.pose(T_REST + 6, "idle", extra=lean, easing="EASE_OUT")
    a.face(T_REST + 6, mouth=0.45)
    a.face(T_REST + 14, mouth=0.2, brows="up")
    a.pose(T_REST + 22, "idle", extra={**lean, "head": (30, 36, 0)})
    a.face(T_REST + 24, mouth=0.4, brows=0)
    a.pose(T_REST + 30, "idle", extra={**ARM, **TIRED, "head": (-10, 0, 0)})
    T_ON = T_REST + 30
    f = sets.keep_climb(a, T_ON, 32.0, 35.5, Z, speed=2.0, extra=TIRED, override=ARM)
    a.life(F0, F1, seed=221, amount=0.6)
    a.finish()
    anim.hard_cut(a, T_CUT)

    # ================= свет =================
    C = sets.ROOM_C
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    # снаружи ещё вечер (как в s2_010): в проёме двери тёплое небо
    DUSK = dict(elev=3, azim=300)
    look.world("dusk", strength=0.2, **DUSK)
    look.sun("dusk", **DUSK)
    look.compositor(grade="neutral", bloom=0.75, vignette=0.45)
    sc2.view_settings.exposure = 0.7
    # отсвет фонарей со дна колодца: нижние ступени не тонут в черноте
    look.area("WellFill", (C[0], C[1], Z + 4.0), (C[0], C[1], Z + 0.0), size=5.0,
              power=220, color=(1.0, 0.7, 0.45), shadow=False)
    # дверь: последний вечерний свет снаружи падает внутрь
    look.area("DoorGlow", (0.5, 12.8, Z + 1.6), (0.5, 17.5, Z + 0.4), size=1.2, power=260,
              color=(1.0, 0.55, 0.35), shadow=True)
    # слабый холодный свет сверху (окна комнаты) — силуэт винта
    look.area("TopGlow", (C[0], C[1], Z + 39.5), (C[0], C[1], Z + 10.0), size=6.0,
              power=700, color=(0.55, 0.62, 1.0), shadow=False)

    # ================= камеры =================
    p2 = sets.keep_point(2.6, Z)
    look.camera_move(camA, [
        # по оси двери (иначе её закрывает толща стены): он входит прямо на нас
        (F0, (0.35, 20.4, Z + 0.75), (0.5, 14.5, Z + 1.5), 20),
        (30, (0.35, 20.4, Z + 0.75), (0.8, 16.2, Z + 1.4), 20),
        (T_CUT - 1, (0.2, 20.6, Z + 0.85), (p2[0], p2[1], Z + 7.5), 18),
    ], ease="EASE_IN_OUT", shake=0.01, seed=91)
    p30 = sets.keep_point(30.6, Z)
    p32 = sets.keep_point(32.0, Z)
    p34 = sets.keep_point(34.5, Z)
    cB = _stair_cam(36.5, Z, r=5.1, h=1.45)
    look.camera_move(camB, [
        (T_CUT, cB, (p30[0], p30[1], p30[2] + 1.3), 26),
        (T_REST + 4, cB, (p32[0], p32[1], p32[2] + 1.0), 28),
        (T_ON + 4, cB, (p32[0], p32[1], p32[2] + 1.2), 28),
        (F1, cB, (p34[0], p34[1], p34[2] + 1.5), 24),
    ], ease="EASE_IN_OUT", shake=0.012, seed=92)
    for fr, cam in ((F0, camA), (T_CUT, camB)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s2_020: A_end={T_A_END} cut={T_CUT} rest={T_REST} on={T_ON} end={f}")
    return dict(frames=(F0, F1))
