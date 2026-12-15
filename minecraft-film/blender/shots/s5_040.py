"""s5_040 · TNT у ворот (8 с = 192 кадра).

A (1–62): сбоку: Крипер, ещё запыхавшийся, снимает со спины TNT и ставит
блок к створкам — щёлк; второй — сверху.
B (63–112): от створок, низко: отходит на шаг, любуется, отдаёт честь
воротам. Достаёт огниво — чирк! TNT шипит и мигает белым. До него доходит.
C (113–192): с моста: Крипер удирает прямо на нас; на крутом повороте
последняя связка соскальзывает со спины и шлёпается у перил моста — он не
замечает. Камера наезжает на брошенный TNT. У ворот мигает TNT.
"""

from mcfilm import items, particles, sfx

from shots import s5_common as S5
from shots.s5_010 import tnt_pack

F0, F1 = 1, 192
T_CUT_B, T_CUT_C = 63, 113
T_LIGHT = 100                 # чирк огнивом
FUSE = 96                     # 4 с, как в игре: взрыв — в s5_050
STAND = (0.5, -42.35)


def build():
    env = S5.siege(F0, F1, moon_el=19.0)
    Z, w = env["Z"], env["world"]
    S5.gate_doors(Z)

    c = S5.villain("creeper", loc=(STAND[0], STAND[1], Z), turn=180.0, frame=F0)
    pack = tnt_pack(c)
    # всё, что крепится к костям, — пока он в позе покоя
    minis = []
    for n in range(2):
        mini = S5.V.tnt(f"TNT_hand{n}", size=0.33)
        items.attach(mini, c.rig, "chest", (0.0, -0.36, 0.93))       # перед грудью, в руках
        S5.key_visible(mini, F0, False)
        minis.append(mini)
    fs = items.build("flint_and_steel", obj_name="FlintSteel")
    items.hold(c.ch, fs, "R", tilt=30)
    S5.key_visible(fs, F0, False)
    reach = {"arm_up.R": (-170, 0, -30), "arm_lo.R": (-60, 0, 0), "head": (0, -20, 0),
             "chest": (4, -14, 0)}
    hold_front = {"arm_up.R": (-64, 0, -6), "arm_lo.R": (-30, 0, 0),
                  "arm_up.L": (-64, 0, 6), "arm_lo.L": (-30, 0, 0), "head": (14, 0, 0)}
    put_low = {"chest": (40, 0, 0), "head": (20, 0, 0),
               "arm_up.R": (-60, 0, -6), "arm_lo.R": (-10, 0, 0),
               "arm_up.L": (-60, 0, 6), "arm_lo.L": (-10, 0, 0)}
    put_high = {"chest": (10, 0, 0), "head": (-6, 0, 0),
                "arm_up.R": (-110, 0, -6), "arm_lo.R": (-12, 0, 0),
                "arm_up.L": (-110, 0, 6), "arm_lo.L": (-12, 0, 0)}

    # дышит (запыхался)
    for k, f in enumerate(range(F0, 14, 4)):
        c.pose(f, "idle", extra={"chest": (8 if k % 2 else 3, 0, 0), "head": (6, 0, 0)})
    c.face(F0, mouth=0.4)
    c.face(14, mouth=0.0)

    placed = []
    for n, (t0, put, cell) in enumerate(((14, put_low, S5.TNT_CELLS[0]),
                                         (38, put_high, S5.TNT_CELLS[1]))):
        c.pose(t0 + 6, "idle", extra=reach, easing="EASE_OUT")        # за спину
        S5.key_visible(pack[n], t0 + 8, False)
        mini = minis[n]
        S5.key_visible(mini, t0 + 8, True)
        c.pose(t0 + 13, "idle", extra=hold_front, easing="EASE_IN_OUT")
        c.pose(t0 + 19, "crouch" if n == 0 else "idle", extra=put, easing="EASE_IN_OUT")
        S5.key_visible(mini, t0 + 20, False)
        b = S5.tnt_block(f"TNT_gate{n}", cell, Z)
        S5.key_visible(b, t0 + 20, True)
        sfx.at(t0 + 20, "dig/grass1" if n == 0 else "dig/grass2", obj=b, vol=0.7)
        c.pose(t0 + 24, "idle", extra={"head": (10, 0, 0)}, easing="EASE_OUT")
        placed.append(b)

    # отходит, любуется, отдаёт честь
    c.place(66, (STAND[0], STAND[1], Z), turn=180.0)
    f = c.walk(66, [(STAND[0], STAND[1], Z), (STAND[0] + 0.1, STAND[1] - 0.8, Z)], speed=0.9,
               ease=0.4)
    c.place(f + 1, turn=180.0)
    c.pose(f + 2, "idle", extra={"head": (-8, 0, 0), "chest": (-4, 0, 0)})
    c.pose(f + 8, "salute", easing="EASE_OUT")
    c.face(f + 8, brows="up", mouth=0.2)
    c.pose(T_LIGHT - 8, "salute")
    # огниво — чирк по нижнему блоку
    S5.key_visible(fs, T_LIGHT - 6, True)
    c.place(T_LIGHT - 6, turn=180.0)
    c.swing(T_LIGHT - 4, "mc", base="idle", speed=0.8)
    sfx.at(T_LIGHT, "fire/ignite", obj=placed[0], vol=0.9)
    p0 = placed[0].location
    particles.burst("Ignite", (p0.x, p0.y - 0.52, p0.z - 0.1), T_LIGHT, kind="spark",
                    count=8, speed=(0.6, 1.6), life=(5, 10), size=(0.06, 0.02))
    for b in placed:
        S5.tnt_flash(b, T_LIGHT + 1, T_LIGHT + FUSE)
    S5.key_visible(fs, T_LIGHT + 12, False)
    # до него доходит
    c.pose(T_LIGHT + 8, "idle", extra={"head": (6, 0, 0)})
    c.face(T_LIGHT + 10, brows="up", mouth=0.0)
    c.pose(T_LIGHT + 12, "idle", extra={"head": (2, 0, 0), "chest": (-6, 0, 0),
                                        "arm_up.R": (-20, 0, -40), "arm_up.L": (-20, 0, 40)},
           easing="EASE_OUT")
    c.face(T_LIGHT + 13, brows="up", mouth=0.6)
    # удирает: резкий поворот, связка слетает
    x0, y0 = STAND[0] + 0.1, STAND[1] - 0.8
    t_run = T_LIGHT + 18
    path = [(x0, y0), (-1.25, y0 - 1.2), (0.1, y0 - 3.6), (0.7, y0 - 7.5), (0.9, -54.0)]
    c.walk(t_run, S5.ground_path(path, w, Z), speed=5.2, ease=0.1)
    t_drop = t_run + 10
    S5.key_visible(pack[2], t_drop, False)
    sc = S5.bpy.context.scene
    sc.frame_set(t_drop)
    start = pack[2].matrix_world.translation.copy()
    drop = S5.V.tnt("TNT_dropped", size=0.33)
    S5.key_visible(drop, t_drop, True)
    land = (S5.DROP_AT[0], S5.DROP_AT[1], Z + 0.165)
    n = 10
    for k in range(n + 1):
        t = k / n
        drop.location = (start.x + (land[0] - start.x) * t, start.y + (land[1] - start.y) * t,
                         start.z + (land[2] - start.z) * t + 0.6 * 4 * t * (1 - t))
        drop.rotation_euler = (0.0, 0.0, 1.2 * t)
        drop.keyframe_insert("location", frame=t_drop + k)
        drop.keyframe_insert("rotation_euler", frame=t_drop + k)
    drop.location = (land[0] + 0.12, land[1] - 0.05, land[2] + 0.12)
    drop.keyframe_insert("location", frame=t_drop + n + 3)
    drop.location = (land[0] + 0.18, land[1] - 0.08, land[2])
    drop.rotation_euler = (0.0, 0.0, 1.45)
    drop.keyframe_insert("location", frame=t_drop + n + 6)
    drop.keyframe_insert("rotation_euler", frame=t_drop + n + 6)
    sfx.at(t_drop + n, "step/grass1", obj=drop, vol=0.6)
    c.life(F0, F1, seed=541, amount=0.2, blinks=True, gaze=False)
    c.finish()

    # ================= камеры =================
    camA = S5.camera("CamA", 30)
    S5.look.camera_move(camA, [
        (F0, (3.1, -44.3, Z + 1.35), (0.4, -41.3, Z + 1.0), 30),
        (T_CUT_B - 1, (2.9, -43.9, Z + 1.4), (0.4, -41.2, Z + 1.2), 33),
    ], shake=0.008, seed=540)
    camB = S5.camera("CamB", 32)
    S5.look.camera_move(camB, [
        (T_CUT_B, (1.95, -40.95, Z + 0.9), (0.45, -43.4, Z + 1.45), 32),
        (T_CUT_C - 1, (1.9, -41.05, Z + 0.95), (0.5, -43.3, Z + 1.4), 36),
    ], shake=0.008, seed=541)
    camC = S5.camera("CamC", 28)
    S5.look.camera_move(camC, [
        (T_CUT_C, (-1.9, -48.6, Z + 0.7), (-0.7, -41.6, Z + 1.3), 28),
        (t_drop + n + 8, (-1.95, -48.4, Z + 0.7), (-1.2, -42.8, Z + 0.9), 28),
        (F1, (-2.35, -46.7, Z + 0.5), (-2.45, -44.2, Z + 0.2), 42),
    ], shake=0.008, seed=542)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    return dict(frames=(F0, F1))
