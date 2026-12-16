"""s5_040 · TNT у ворот (8 с = 192 кадра).

A (1–62): сбоку: Крипер, ещё запыхавшийся, снимает со спины TNT и ставит
блок к створкам — щёлк; второй — сверху.
B (63–112): от створок, низко: отходит на шаг, любуется, отдаёт честь
воротам. Достаёт огниво — чирк! TNT шипит и мигает белым. До него доходит.
C (113–192): с моста: Крипер удирает прямо на нас; на бегу, махнув рукой,
нечаянно «ставит» последний блок из связки — щёлк, у края моста стоит
полный TNT-блок (как в игре). Он не замечает. Камера наезжает на TNT, у
ворот за ним мигает второй.
"""

from mcfilm import items, particles, sfx

from shots import s5_common as S5
from shots.s5_010 import PACK_SIZE, tnt_pack

F0, F1 = 1, 192
T_CUT_B, T_CUT_C = 63, 113
T_LIGHT = 100                 # чирк огнивом
FUSE = 96                     # 4 с, как в игре: взрыв — в s5_050
STAND = (0.5, -42.35)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def slide(ob, c, f0):
    """Верхний блок связки, оставшись без опоры справа, съезжает вбок и
    падает в пустой слот (−0,25; та же глубина; −0,5) — в осях арматуры."""
    from mathutils import Vector
    bone = c.rig.data.bones[ob.parent_bone]
    # сдвиг задан в осях арматуры (как слоты связки), не мира: Крипер повёрнут
    to_local = (bone.matrix_local.to_3x3() @ ob.matrix_parent_inverse.to_3x3()).inverted()
    base = ob.location.copy()
    path = ((0, (0.0, 0.0, 0.0)), (2, (-0.25, 0.0, -0.02)), (4, (-0.25, 0.0, -0.3)),
            (5, (-0.25, 0.0, -0.5)), (6, (-0.25, 0.0, -0.46)), (7, (-0.25, 0.0, -0.5)))
    for df, d in path:
        ob.location = base + to_local @ Vector(d)
        ob.keyframe_insert("location", frame=f0 + df)
    ob.location = base
    sfx.at(f0 + 5, "dig/grass2", obj=ob, vol=0.45, pitch=1.2)


def carry(c, pack, minis, fist, front, grab, starts=(14, 38)):
    """Блок из связки — в правый кулак (кадр, где кулак ближе всего к блоку),
    оттуда плавно в обе руки перед грудью, дальше — вместе с кулаком до
    кадра, когда он ставит блок (полный блок у створок — как в игре)."""
    sc = S5.bpy.context.scene
    for n, t0 in enumerate(starts):
        src, ob = pack[grab[n]], minis[n]
        best = None
        for f in range(t0 + 4, t0 + 11):
            sc.frame_set(f)
            d = (fist.matrix_world.translation - src.matrix_world.translation).length
            if best is None or d < best[0]:
                best = (d, f)
        g, h, p = best[1], t0 + 13, t0 + 19
        print(f"S5_040 GRAB {n}: кадр {g}, кулак от блока {best[0]:.2f} м")
        sc.frame_set(g)
        off0 = src.matrix_world.translation - fist.matrix_world.translation
        q0 = src.matrix_world.to_quaternion()
        sc.frame_set(h)
        off1 = front.matrix_world.translation - fist.matrix_world.translation
        qf_h = fist.matrix_world.to_quaternion()
        for f in range(g, p + 1):
            sc.frame_set(f)
            fp = fist.matrix_world.translation
            qf = front.matrix_world.to_quaternion()
            if f <= h:
                u = smooth((f - g) / max(1, h - g))
                ob.location = fp + off0.lerp(off1, u)
                ob.rotation_quaternion = q0.slerp(qf, u)
            else:
                rel = fist.matrix_world.to_quaternion() @ qf_h.inverted()
                ob.location = fp + rel @ off1
                ob.rotation_quaternion = qf
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        S5.key_visible(src, g, False)
        S5.key_visible(ob, g, True)
        S5.key_visible(ob, p + 1, False)
        if n == 0:
            slide(pack[2], c, g + 1)


def build():
    env = S5.siege(F0, F1, moon_el=19.0)
    Z, w = env["Z"], env["world"]
    S5.gate_doors(Z)

    c = S5.villain("creeper", loc=(STAND[0], STAND[1], Z), turn=180.0, frame=F0)
    pack = tnt_pack(c)
    # всё, что крепится к костям, — пока он в позе покоя
    fist = S5.bpy.data.objects.new("CarryFist", None)      # кончик правого кулака
    front = S5.bpy.data.objects.new("CarryFront", None)    # блок перед грудью, в руках
    for e in (fist, front):
        S5.bpy.context.scene.collection.objects.link(e)
    items.attach(fist, c.rig, "hand.R", (-0.352, 0.0, 0.70))
    items.attach(front, c.rig, "chest", (0.0, -0.52, 1.12))
    minis = []
    for n in range(2):
        mini = S5.V.tnt(f"TNT_hand{n}", size=PACK_SIZE)
        mini.rotation_mode = "QUATERNION"
        S5.key_visible(mini, F0, False)
        minis.append(mini)
    fs = items.build("flint_and_steel", obj_name="FlintSteel")
    items.hold(c.ch, fs, "R", tilt=30)
    S5.key_visible(fs, F0, False)
    # рука за спину, к полке связки: верхний блок, потом правый нижний
    # (верхний выше досягаемости: сначала правый нижний, верхний съезжает на
    # его место — оттуда и второй)
    reaches = ({"arm_up.R": (-185, 0, 0), "arm_lo.R": (-80, 0, 0), "head": (0, -20, 0),
                "chest": (4, -14, 0)},) * 2
    GRAB = (0, 2)                 # какой блок связки берёт; последний (1) — на мост
    # блок в руках: ладони на боковых гранях (руки параллельно)
    hold_front = {"arm_up.R": (-50, 0, 0), "arm_lo.R": (-40, 0, 0),
                  "arm_up.L": (-50, 0, 0), "arm_lo.L": (-40, 0, 0), "head": (14, 0, 0)}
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
        c.pose(t0 + 6, "idle", extra=reaches[n], easing="EASE_OUT")   # за спину
        c.pose(t0 + 13, "idle", extra=hold_front, easing="EASE_IN_OUT")
        c.pose(t0 + 19, "crouch" if n == 0 else "idle", extra=put, easing="EASE_IN_OUT")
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
    # махнул рукой на бегу — и нечаянно «поставил» последний блок связки
    S5.key_visible(pack[1], t_drop, False)
    drop = S5.tnt_block("TNT_dropped", S5.DROP_CELL, Z)
    S5.key_visible(drop, t_drop, True)
    sfx.at(t_drop, "dig/grass3", obj=drop, vol=0.75)
    particles.dust("DropDust", (S5.DROP_AT[0], S5.DROP_AT[1], Z + 0.02), t_drop, count=10,
                   radius=0.55, speed=(0.6, 1.4), seed=543)
    c.life(F0, F1, seed=541, amount=0.2, blinks=True, gaze=False)
    c.finish()
    carry(c, pack, minis, fist, front, GRAB)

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
        (t_drop + 18, (-1.95, -48.4, Z + 0.8), (-1.7, -43.4, Z + 0.9), 28),
        (F1, (-2.1, -47.9, Z + 0.95), (-2.45, -44.5, Z + 0.55), 32),
    ], shake=0.008, seed=542)
    S5.cuts([(F0, camA), (T_CUT_B, camB), (T_CUT_C, camC)])
    return dict(frames=(F0, F1))
