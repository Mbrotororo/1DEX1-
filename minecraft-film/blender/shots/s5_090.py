"""s5_090 · Кухня держит оборону (12 с = 288 кадров).

A (1–72): снаружи: зомби ковыляет к окну раздачи, кладёт руки на подоконник
и лезет внутрь.
B (73–150): изнутри: Шеф оборачивается — в окне полузомби. Снимает окорок
с крюка, замах — ШМЯК! Зомби крутится волчком и вылетает обратно в окно.
C (151–216): Шеф поправляет очки и вешает окорок обратно на крюк.
D (217–288): в окно за его спиной заглядывает второй зомби. Шеф, не
оборачиваясь, тянется к крюку — и зомби сам исчезает за подоконником.
"""

import math

from mcfilm import blocks, blood, character, items, particles, sets, sfx
from mcfilm.character import PX

from shots import s5_common as S5

F0, F1 = 1, 288
T_B, T_C, T_D = 73, 151, 217
T_TURN = 84
T_GRAB = 100
T_WHAM = 132
T_GLASS = 152
T_HANG = 200
T_PEEK = 238
T_REACH = 256
WIN = (34.5, 8.0)                       # середина окна раздачи (южная стена)
SILL = 1.0
HOOK = (36.55, 10.2, 2.45)              # низкий крюк у окна (z над Z)
CHEF_AT = (33.0, 12.6)                  # у стола, спиной к окну
STAND = (35.6, 11.3, 0.0)               # у крюка (z — над Z, дописывается)
WHACK = (34.6, 9.95, 0.0)               # у окна
TO_HOOK = 41.0                          # лицом к крюку


def build():
    env = S5.siege(F0, F1, moon_el=24.0, alarm=0.8)
    Z = env["Z"]
    global STAND, WHACK
    STAND = (STAND[0], STAND[1], Z)
    WHACK = (WHACK[0], WHACK[1], Z)
    sets.kitchen_props(Z)
    # низкий крюк с цепочкой у окна
    ch = blocks.prop("LowHook_chain", "iron_chain", a=(7, 7, 0), b=(9, 9, 16))
    ch.location = (HOOK[0], HOOK[1], Z + HOOK[2] + 0.62)
    ham = items.build("cooked_porkchop", grip=(8, 3), px=items.ITEM_PX * 1.25,
                      obj_name="Ham_hook")
    ham.location = (HOOK[0], HOOK[1], Z + HOOK[2])
    ham.rotation_euler = (math.radians(90), 0, math.radians(70))

    # ================= Шеф =================
    chef = character.build("Chef", "skins/04_shef.png")
    held = items.hold(chef, items.build("cooked_porkchop", obj_name="Ham_hand"), "R", tilt=60)
    c = S5.anim.Anim(chef)
    c.place(F0, (CHEF_AT[0], CHEF_AT[1], Z), turn=180.0)
    c.pose(F0, "idle", extra={"chest": (16, 0, 0), "head": (20, 0, 0),
                              "arm_up.R": (-40, 0, 0), "arm_lo.R": (-60, 0, 0)})
    # режет что-то на столе (ритмично) до поворота
    for k, f in enumerate(range(6, T_TURN - 4, 8)):
        c.pose(f, "idle", extra={"chest": (16, 0, 0), "head": (22, 0, 0),
                                 "arm_up.R": (-50 if k % 2 else -34, 0, 0),
                                 "arm_lo.R": (-70 if k % 2 else -50, 0, 0)})
        if k % 2:
            sfx.at(f, "dig/wood1", obj=chef.rig, vol=0.25, pitch=1.4)
    # окорок в руке появляется только когда снял с крюка
    S5.key_visible(held, F0, False)
    # оборачивается на шум
    c.place(T_TURN - 2, turn=180.0)
    c.place(T_TURN + 8, turn=0.0)
    c.pose(T_TURN + 8, "idle", extra={"head": (-4, 0, 0)}, easing="EASE_OUT")
    c.face(T_TURN + 10, brows="up", mouth=0.3)
    # к крюку: два шага, снимает окорок
    f = c.walk(T_TURN + 12, [(CHEF_AT[0], CHEF_AT[1], Z), STAND], speed=2.4, ease=0.3)
    c.place(f + 1, turn=TO_HOOK)
    grab = {"arm_up.R": (-120, 0, -10), "arm_lo.R": (-20, 0, 0), "head": (-12, -20, 0)}
    c.pose(T_GRAB, "idle", extra=grab, easing="EASE_OUT")
    S5.key_visible(ham, T_GRAB, False)
    S5.key_visible(held, T_GRAB, True)
    sfx.at(T_GRAB, "random/wood_click", obj=chef.rig, vol=0.4)
    f = c.walk(T_GRAB + 4, [STAND, WHACK], speed=3.4, ease=0.2, hold_item=True)
    c.place(f + 1, turn=0.0)
    # замах и удар
    wind = {"arm_up.R": (-170, 0, 30), "arm_lo.R": (-30, 0, 0), "chest": (-6, 24, 0),
            "head": (-4, -10, 0)}
    smack = {"arm_up.R": (-70, 0, -40), "arm_lo.R": (-6, 0, 0), "chest": (16, -30, 0),
             "head": (8, 10, 0)}
    c.pose(T_WHAM - 10, "idle", extra=wind, easing="EASE_OUT")
    c.pose(T_WHAM - 1, "idle", extra=wind)
    c.pose(T_WHAM + 2, "idle", extra=smack, easing="EASE_OUT")
    c.face(T_WHAM, brows="angry", mouth=0.7)
    c.pose(T_WHAM + 16, "idle", extra={"arm_up.R": (-30, 0, -10), "arm_lo.R": (-40, 0, 0)},
           easing="EASE_IN_OUT")
    c.face(T_WHAM + 18, brows="angry", mouth=0.0)
    # поправляет очки
    glass = {"arm_up.L": (-150, 0, 30), "arm_lo.L": (-110, 0, 0), "head": (-6, 0, 0)}
    c.pose(T_GLASS, "idle", extra=glass, easing="EASE_OUT")
    c.pose(T_GLASS + 10, "idle", extra=dict(glass, head=(-10, 0, 0)))
    c.pose(T_GLASS + 18, "idle", easing="EASE_IN_OUT")
    gb = chef.rig.pose.bones["glasses"]
    for fr, dy in ((F0, 0.0), (T_WHAM + 2, 0.0), (T_WHAM + 5, -0.9), (T_GLASS + 2, -0.9),
                   (T_GLASS + 8, 0.0)):
        gb.location = (0, dy * PX, (-0.15 if dy else 0.0) * PX)
        gb.keyframe_insert("location", frame=fr)
    # вешает окорок обратно
    f = c.walk(T_GLASS + 20, [WHACK, STAND], speed=2.4, ease=0.3, hold_item=True)
    c.place(f + 1, turn=TO_HOOK)
    c.pose(T_HANG, "idle", extra=grab, easing="EASE_OUT")
    S5.key_visible(held, T_HANG + 1, False)
    S5.key_visible(ham, T_HANG + 1, True)
    sfx.at(T_HANG + 1, "random/wood_click", obj=chef.rig, vol=0.4)
    # ham на крюке качается после того, как повесили
    for k, fr in enumerate(range(T_HANG + 1, T_HANG + 40, 5)):
        a = math.radians(70 + 14 * (0.75 ** k) * (1 if k % 2 else -1))
        ham.rotation_euler = (math.radians(90), 0, a)
        ham.keyframe_insert("rotation_euler", frame=fr)
    c.pose(T_HANG + 12, "idle", extra={"head": (0, 30, 0)}, easing="EASE_IN_OUT")
    c.place(T_HANG + 14, STAND, turn=TO_HOOK)
    c.place(T_HANG + 30, STAND, turn=180.0)          # спиной к окну (лицом на север)
    c.pose(T_HANG + 30, "hands_on_hips", easing="EASE_IN_OUT")
    c.face(T_HANG + 30, brows="angry", mouth=0.1)
    # не оборачиваясь, тянется к крюку
    c.pose(T_REACH - 6, "hands_on_hips")
    back = {"arm_up.R": (50, 0, 26), "arm_lo.R": (-10, 0, 0), "head": (0, 6, 0)}
    c.pose(T_REACH, "idle", extra=back, easing="EASE_OUT")       # назад, к крюку, не глядя
    c.pose(T_REACH + 18, "idle", extra=dict(back, **{"arm_up.R": (46, 0, 26)}))
    c.pose(F1, "hands_on_hips", easing="EASE_IN_OUT")
    c.face(T_REACH + 20, brows="up", mouth=0.0)
    c.life(F0, F1, seed=590, amount=0.3, blinks=False)
    c.finish()

    # ================= зомби 1: лезет в окно, вылетает =================
    z1 = S5.V.zombie("ZK1", (36.2, 3.6, Z), 180.0 - 20, frame=F0, eyes_glow=4.0)
    S5.V.shamble(z1, F0 + 2, [(36.2, 3.6, Z), (34.6, 7.3, Z)], speed=0.8)
    T_SILL = 44
    z1.place(T_SILL, (34.6, 7.3, Z), turn=180.0)
    z1.pose(T_SILL, S5.V.ZOMBIE_ARMS, extra={"arm_up.R": (-100, 0, 4), "arm_up.L": (-100, 0, -4)})
    # подтягивается на подоконник и вползает по пояс
    z1.place(T_SILL + 14, (34.6, 7.55, Z + 0.55), turn=180.0)
    z1.tilt(T_SILL + 14, 30, 0)
    z1.pose(T_SILL + 14, "crouch", extra={"arm_up.R": (-60, 0, 10), "arm_up.L": (-60, 0, -10),
                                         "arm_lo.R": (-30, 0, 0), "arm_lo.L": (-30, 0, 0),
                                         "head": (-30, 0, 0)}, easing="EASE_OUT")
    z1.place(T_SILL + 34, (34.55, 8.25, Z + 0.95), turn=180.0)
    z1.tilt(T_SILL + 34, 62, 0)
    z1.pose(T_SILL + 34, "idle", extra={"arm_up.R": (-120, 0, 10), "arm_up.L": (-120, 0, -10),
                                       "head": (-50, 0, 0), "leg_up.R": (30, 0, 0),
                                       "leg_up.L": (40, 0, 0)}, easing="EASE_IN_OUT")
    z1.place(T_WHAM, (34.6, 8.55, Z + 1.0), turn=180.0)
    z1.tilt(T_WHAM, 66, 0)
    z1._free.append((T_SILL + 1, F1))
    sfx.at(T_SILL + 6, "mob/zombie/say2", obj=z1.rig, vol=0.7)
    sfx.at(T_SILL + 20, "mob/zombie/wood2", obj=z1.rig, vol=0.5)
    # ШМЯК: крутится волчком и вылетает обратно
    blood.hurt(z1, T_WHAM + 1, dur=10, strength=0.55)
    sfx.at(T_WHAM + 1, "mob/zombie/hurt1", obj=z1.rig, vol=0.9)
    sfx.at(T_WHAM + 1, "mob/zombie/wood1", obj=z1.rig, vol=1.0, pitch=0.8)
    particles.burst("Wham", (34.6, 8.5, Z + 1.6), T_WHAM + 1, kind="spark", count=6,
                    speed=(0.8, 2.0), life=(5, 9), size=(0.07, 0.03))
    n = 16
    for k in range(1, n + 1):
        t = k / n
        z1.place(T_WHAM + k, (34.6 - 0.8 * t, 8.55 - 7.5 * t, Z + 1.0 + 1.6 * 4 * t * (1 - t) * 0.6
                              - 0.9 * t * t), turn=180.0 + 720.0 * t, interp="LINEAR")
        z1.tilt(T_WHAM + k, 66 * (1 - t) + 20 * t, 0, interp="LINEAR")
    z1.pose(T_WHAM + 3, "knocked", easing="EASE_OUT")
    S5.hide_from(z1, T_WHAM + n + 1)
    z1.finish(ground=False)

    # ================= зомби 2: заглядывает =================
    z2 = S5.V.zombie("ZK2", (34.3, 7.25, Z - 1.1), 180.0, frame=F0, eyes_glow=4.0)
    z2.pose(F0, S5.V.ZOMBIE_ARMS)
    S5.hide_from(z2, F0 + 1)
    S5.show_from(z2, T_PEEK - 6)
    z2.place(T_PEEK - 6, (34.3, 7.25, Z - 1.1), turn=180.0)
    z2.place(T_PEEK + 6, (34.3, 7.25, Z - 0.35), turn=180.0)        # голова над подоконником
    z2.pose(T_PEEK + 6, "idle", extra={"head": (10, 0, 0), "arm_up.R": (-90, 0, 4),
                                       "arm_up.L": (-90, 0, -4)}, easing="EASE_OUT")
    z2.pose(T_PEEK + 16, "idle", extra={"head": (6, 20, 0), "arm_up.R": (-90, 0, 4),
                                        "arm_up.L": (-90, 0, -4)}, easing="EASE_IN_OUT")
    sfx.at(T_PEEK + 8, "mob/zombie/say3", obj=z2.rig, vol=0.5, pitch=1.2)
    # шеф тянется к крюку — зомби ныряет вниз
    z2.place(T_REACH + 2, (34.3, 7.25, Z - 0.35), turn=180.0)
    z2.place(T_REACH + 7, (34.3, 7.15, Z - 1.6), turn=180.0, interp="BEZIER")
    z2._free.append((F0, F1))
    z2.finish(ground=False)

    # ================= камеры =================
    camA = S5.camera("CamA", 26)
    S5.look.camera_move(camA, [
        (F0, (38.6, 4.2, Z + 1.5), (35.4, 6.4, Z + 1.2), 26),
        (T_B - 1, (38.3, 4.5, Z + 1.5), (34.6, 7.9, Z + 1.35), 30),
    ], shake=0.015, seed=590)
    camB = S5.camera("CamB", 26)
    S5.look.camera_move(camB, [
        (T_B, (31.2, 13.6, Z + 1.8), (34.3, 9.6, Z + 1.4), 22),
        (T_WHAM - 4, (31.4, 13.4, Z + 1.8), (34.6, 9.0, Z + 1.5), 24),
        (T_C - 1, (31.5, 13.3, Z + 1.8), (34.6, 7.8, Z + 1.2), 24),
    ], shake=0.012, seed=591)
    S5.jolt(camB, T_WHAM + 1, amp=0.05, dur=8, seed=4)
    camC = S5.camera("CamC", 34)
    S5.look.camera_move(camC, [
        (T_C, (34.9, 9.2, Z + 1.6), (35.2, 10.7, Z + 1.65), 26),
        (T_HANG, (34.85, 9.15, Z + 1.6), (35.9, 10.8, Z + 1.9), 24),
        (T_D - 1, (34.85, 9.15, Z + 1.6), (35.7, 11.0, Z + 1.7), 26),
    ], shake=0.01, seed=592)
    camD = S5.camera("CamD", 28)
    S5.look.camera_move(camD, [
        (T_D, (37.2, 14.6, Z + 1.7), (35.2, 8.4, Z + 1.3), 28),
        (F1, (37.0, 14.2, Z + 1.7), (35.3, 8.6, Z + 1.35), 30),
    ], shake=0.01, seed=593)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD)])
    _ = (PX,)
    return dict(frames=(F0, F1))
