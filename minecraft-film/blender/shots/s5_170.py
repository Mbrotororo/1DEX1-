"""s5_170 · Командор против Грея (25 с = 600 кадров). Музыка снова боевая.

A (1–70): общий план: Грей подбирает с земли щит павшего рыцаря и встаёт в
стойку. Командор идёт на него, трезубец к бою.
B (71–200): сбоку: три быстрых укола трезубцем — Грей принимает на щит
(искры, лязг). Ответный выпад копьём — Командор отводит его древком, крутится
на месте и бьёт по щиту с разворота: Грея отбрасывает назад.
C (201–330): из-за плеча Грея: Грей бросается вперёд с копьём — Командор
уходит вбок, цепляет щит зубцами и вырывает его: щит, крутясь, улетает.
D (331–450): низко сбоку: Грей рубит копьём наотмашь — Командор ныряет под
древко и снизу бьёт трезубцем в левое плечо. Кровь. Копьё падает.
E (451–600): снизу, из-за спины Грея: Грей падает на колено, держится за
плечо. Командор подходит и заносит трезубец — над ним красная луна.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, blood, items, particles, sets, sfx

from shots import s5_common as S5

F0, F1 = 1, 600
T_B, T_C, T_D, T_E = 71, 201, 331, 451
T_PICK = 36
T_POKE = (80, 98, 114)              # уколы трезубцем в щит
T_COUNTER = 132                     # выпад Грея
T_SPIN = 150                        # разворот Командора
T_BASH = 160                        # удар с разворота в щит
T_CHARGE = 214                      # Грей бросается
T_DODGE = 220                       # Командор уходит вбок
T_HOOK = 246                        # цепляет щит
T_SWEEP = 345                       # Грей рубит наотмашь
T_DUCK = 347
T_STAB = 362                        # снизу в плечо
T_KNEE = 470
T_RAISE = 540

U = (0.393, 0.919)                  # ось боя: от Грея к Командору
P = (U[1], -U[0])                   # поперёк (на восток-юго-восток)
LEFT_G = (-U[1], U[0])              # левая сторона Грея (он лицом по U)
M = (-0.9, -27.6)
GS = (-2.32, -30.74)                # Грей в конце s5_160 (на гербе)
CS = (0.69, -23.7)                  # Командор в конце s5_160
TURN_G = math.degrees(math.atan2(U[0], -U[1]))          # 156.9
TURN_C = TURN_G + 180.0                                  # 336.9 — лицом к Грею


def _p(base, k, d=(0.0, 0.0)):
    return (base[0] + U[0] * k + P[0] * d[0] + LEFT_G[0] * d[1],
            base[1] + U[1] * k + P[1] * d[0] + LEFT_G[1] * d[1])


G_PICK = _p(GS, 1.0)
SHIELD_GROUND = (G_PICK[0] + LEFT_G[0] * 0.38 + U[0] * 0.28,
                 G_PICK[1] + LEFT_G[1] * 0.38 + U[1] * 0.28)
G_D = _p(M, -1.15)
C_D = _p(M, 1.15)
G_D2 = _p(G_D, -0.9)                # отброшен ударом с разворота
C_D2 = _p(C_D, -0.9)                # Командор шагнул следом
G_CH = _p(G_D2, 1.0)                # Грей после рывка
C_SIDE = (C_D2[0] - P[0] * 0.7, C_D2[1] - P[1] * 0.7)    # ушёл вбок (на запад)
G4 = _p(G_CH, -0.6)                 # Грей шатнулся назад после раны
C5 = _p(G4, 1.4)                    # Командор над ним
BLOCK = dict(anim.POSES["guard"], **sets.GREY_BLOCK)
ARMS = lambda d: {k: v for k, v in d.items() if not k.startswith("leg") and k != "drop"}  # noqa
SPEAR_UP = {"arm_up.R": (-34, 0, -8), "arm_lo.R": (-58, 0, 0)}


SHIELD_LAND = (C_SIDE[0] - 2.4, C_SIDE[1] + 0.9)
SPEAR_LAND = (G4[0] + LEFT_G[0] * -0.6 + U[0] * 0.5, G4[1] + LEFT_G[1] * -0.6 + U[1] * 0.5)


def _heading(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def lying_props(Z, g, frame):
    """Для следующих шотов: на земле уже лежат сорванный плащ, выбитый щит и
    копьё Грея (как легли в s5_160/s5_170). g — Грей (S5.grey с shield=True)."""
    from mcfilm import cloth
    sc = S5.bpy.context.scene
    cape_img = cloth.banner_image("red_rhombus-yellow_circle-black_border-yellow", *cloth.ORDER)
    cape_mat = cloth._material(cape_img.name, cape_img)
    if cape_mat is not None:
        me = S5.bpy.data.meshes.new("GreyCapeLying_mesh")
        L, W = 17 * S5.PX, 10 * S5.PX
        me.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, L, 0), (-W / 2, L, 0)], [],
                       [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [1, 1, 0, 1, 0, 0, 1, 0])
        me.materials.append(cape_mat)
        ob = S5.bpy.data.objects.new("GreyCapeLying", me)
        sc.collection.objects.link(ob)
        top = (-2.6 + U[0] * 0.42, -31.4 + U[1] * 0.42)
        ob.location = (top[0], top[1], Z + 0.02)
        ob.rotation_euler = (0.0, 0.0, math.radians(TURN_G - 180.0))
    if g.shield is not None:
        fr = S5.drop_item(g.shield, frame - 10, (SHIELD_LAND[0], SHIELD_LAND[1], Z + 0.05),
                          rot=(-90.0, 0.0, 210.0), fall=2)
        fr["grip_free"] = 0
    spear = S5.bpy.data.objects.get("Grey_spear")
    if spear is not None:
        fr = S5.drop_item(spear, frame - 10, (SPEAR_LAND[0], SPEAR_LAND[1], Z + 0.05),
                          rot=(0.0, 0.0, TURN_G - 70.0), fall=2)
        fr["grip_free"] = 0


def _near(turn_from, turn_to):
    return turn_from + ((turn_to - turn_from + 180.0) % 360.0 - 180.0)


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = S5.bpy.context.scene
    rnd = random.Random(5170)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0)], (F0, F1), seed=5171)
    portc = S5.portcullis(Z)
    portc.location.z = 5.0
    portc.keyframe_insert("location", index=2, frame=F0)
    S5.lever(Z, down=False)

    # сорванный плащ лежит, где его бросили в s5_160
    from mcfilm import cloth
    cape_img = cloth.banner_image("red_rhombus-yellow_circle-black_border-yellow", *cloth.ORDER)
    cape_mat = cloth._material(cape_img.name, cape_img)
    if cape_mat is not None:
        me = S5.bpy.data.meshes.new("GreyCapeLying_mesh")
        L, W = 17 * S5.PX, 10 * S5.PX
        me.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, L, 0), (-W / 2, L, 0)], [],
                       [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [1, 1, 0, 1, 0, 0, 1, 0])
        me.materials.append(cape_mat)
        ob = S5.bpy.data.objects.new("GreyCapeLying", me)
        sc.collection.objects.link(ob)
        top = (-2.6 + U[0] * 0.42, -31.4 + U[1] * 0.42)        # как лёг в s5_160
        ob.location = (top[0], top[1], Z + 0.02)
        ob.rotation_euler = (0.0, 0.0, math.radians(TURN_G - 180.0))

    # ================= орда течёт восточнее, во двор =================
    for i in range(9):
        x = 0.6 + (i % 4) * 0.55 + rnd.uniform(-0.1, 0.1)
        y0 = -38.2 - (i // 4) * 1.4 - rnd.uniform(0, 0.5)
        f0 = F0 + i * 26 + rnd.randint(0, 8)
        pts = [(x, y0, Z), (x + 0.5, -31.0, Z), (x + 4.5 + rnd.uniform(0, 1), -26.0, Z),
               (x + 9.0 + rnd.uniform(0, 2), -20.0, Z)]
        z = S5.V.zombie(f"ZS{i:02d}", pts[0], 180.0, frame=F0, eyes_glow=4.0)
        z.pose(F0, S5.V.ZOMBIE_ARMS)
        z.place(f0 - 1, pts[0], turn=180.0)
        S5.V.shamble(z, f0, pts, speed=rnd.uniform(1.2, 1.5))
        z.finish()
    for i, (skin, x, y) in enumerate((("knight_05", 8.6, -20.0), ("knight_02", 7.0, -18.6),
                                      ("knight_07", 10.2, -19.0))):
        k = S5.knight(f"YardK{i}", skin, shield=(i != 1), loc=(x, y, Z), turn=-22.0 - 8 * i)
        k.pose(F0, "guard")
        for n in range(10):
            fb = 20 + i * 13 + n * 56 + rnd.randint(0, 10)
            if fb > F1 - 20:
                break
            k.swing(fb, "mc" if n % 2 else "thrust", base="guard", speed=1.1)
            k.pose(fb + 16, "guard")
        k.life(F0, F1, seed=5172 + i, amount=0.25, blinks=False)
        k.finish()

    # ================= Сэр Грей =================
    g = S5.grey(loc=(GS[0], GS[1], Z), frame=F0, turn=TURN_G, helmet=False, cape=False,
                shield=True)
    g.pose(F0, "hold", extra={"head": (-6, 0, 0)})
    g.face(F0, brows="angry", lids=0.3)
    t = g.walk(8, [(GS[0], GS[1], Z), (G_PICK[0], G_PICK[1], Z)], speed=1.3, hold_item=True)
    g.place(t + 1, turn=TURN_G)
    # присел, левой рукой — щит с земли
    g.pose(T_PICK - 7, "crouch", extra={"arm_up.L": (-28, 0, 22), "arm_lo.L": (-10, 0, 0),
                                        "head": (10, 0, 0)}, easing="EASE_IN_OUT")
    g.pose(T_PICK, "crouch", extra={"arm_up.L": (-34, 0, 18), "arm_lo.L": (-16, 0, 0),
                                    "head": (6, 0, 0)})
    g.pose(T_PICK + 9, BLOCK, extra=SPEAR_UP, easing="EASE_OUT")
    sfx.at(T_PICK, "item/armor/equip_iron", obj=g.rig, vol=0.5)
    t = g.walk(T_PICK + 12, [(G_PICK[0], G_PICK[1], Z), (G_D[0], G_D[1], Z)], speed=1.0,
               hold_item=True, override=ARMS(dict(BLOCK, **SPEAR_UP)))
    g.place(t + 1, turn=TURN_G)
    g.pose(t + 2, BLOCK, extra=SPEAR_UP)
    # три укола в щит: щит дёргается, Грей чуть оседает
    for k, f in enumerate(T_POKE):
        g.pose(f + 5, BLOCK, extra=SPEAR_UP)
        g.pose(f + 7, BLOCK, extra=dict(SPEAR_UP, chest=(-6, -14, 0), head=(2, 10, 0)),
               easing="EASE_OUT")
        g.pose(f + 13, BLOCK, extra=SPEAR_UP, easing="EASE_IN_OUT")
    # ответный выпад копьём
    g.swing(T_COUNTER, "thrust", base=BLOCK, speed=1.15)
    g.pose(T_COUNTER + 18, BLOCK, extra=SPEAR_UP, easing="EASE_IN_OUT")
    # удар с разворота в щит: отбросило назад
    g.place(T_BASH + 5, turn=TURN_G)
    sh = S5.side_hop(g, T_BASH + 5, (G_D2[0], G_D2[1], Z), height=0.25, n_air=7,
                     extra=sets.GREY_BLOCK)
    g.place(sh, turn=TURN_G)
    g.pose(sh + 2, BLOCK, extra=SPEAR_UP, easing="EASE_OUT")
    g.face(T_BASH + 6, brows="angry", lids=0.5, mouth=0.4)
    g.face(T_BASH + 20, brows="angry", lids=0.3, mouth=0.0)
    # рывок вперёд с копьём
    g.pose(T_CHARGE - 6, BLOCK, extra={"arm_up.R": (-20, 0, -10), "arm_lo.R": (-80, 0, 0),
                                       "chest": (10, 8, 0)}, easing="EASE_IN")
    t = g.walk(T_CHARGE, [(G_D2[0], G_D2[1], Z), (G_CH[0], G_CH[1], Z)], speed=3.2,
               hold_item=True, override=ARMS(BLOCK))
    g.place(t + 1, turn=TURN_G)
    g.swing(T_CHARGE + 6, "thrust", base=BLOCK, speed=1.3)
    # Командор ушёл влево от него — разворот к нему
    to_c = _near(TURN_G, _heading(G_CH, C_SIDE))
    g.place(T_DODGE + 14, turn=TURN_G)
    g.place(T_DODGE + 22, turn=to_c)
    g.pose(T_DODGE + 22, BLOCK, extra=SPEAR_UP, easing="EASE_IN_OUT")
    # щит вырван: рука дёрнулась вперёд, пустая
    g.pose(T_HOOK, BLOCK, extra=SPEAR_UP)
    g.pose(T_HOOK + 4, "guard", extra={"arm_up.L": (-70, 0, -36), "arm_lo.L": (-6, 0, 0),
                                       "chest": (12, 18, 0), "head": (6, -10, 0)},
           easing="EASE_OUT")
    g.pose(T_HOOK + 18, "guard", extra={"head": (-6, 8, 0)}, easing="EASE_IN_OUT")
    g.face(T_HOOK + 2, brows="up", lids=0.0, mouth=0.3)
    g.face(T_HOOK + 16, brows="angry", lids=0.35, mouth=0.0)
    # двумя руками копьё — рубит наотмашь
    two = {"arm_up.L": (-46, 0, -30), "arm_lo.L": (-64, 0, 0)}
    g.pose(T_SWEEP - 14, "guard", extra=dict(two, chest=(-6, -34, 0)), easing="EASE_IN_OUT")
    g.swing(T_SWEEP, "slash", base=dict(anim.POSES["guard"], **two), speed=1.0)
    # ранен: левое плечо, отшатнулся, копьё выпало
    blood.hurt(g, T_STAB + 4, dur=12, strength=0.6)
    g.pose(T_STAB + 5, "guard", extra={"chest": (-16, 14, 0), "head": (-20, 10, 0),
                                       "arm_up.L": (-30, 0, 40), "arm_lo.L": (-10, 0, 0)},
           easing="EASE_OUT")
    g.face(T_STAB + 4, brows="sad", lids=0.6, mouth=0.8)
    g.walk(T_STAB + 8, [(G_CH[0], G_CH[1], Z), (G4[0], G4[1], Z)], speed=1.4,
           override={"chest": (-10, 14, 0), "head": (-12, 6, 0)})
    clutch = {"arm_up.R": (-62, 0, 52), "arm_lo.R": (-84, 0, 0), "chest": (6, 10, 0),
              "head": (8, 4, 0), "arm_up.L": (-6, 0, 10), "arm_lo.L": (-8, 0, 0)}
    g.pose(T_STAB + 30, "hold", extra=clutch, easing="EASE_IN_OUT")
    g.place(T_STAB + 30, turn=to_c)
    g.place(T_STAB + 44, turn=_near(to_c, _heading(G4, C5)))
    g.face(T_STAB + 30, brows="angry", lids=0.45, mouth=0.15)
    # на колено
    g.pose(T_KNEE - 6, "hold", extra=clutch)
    g.pose(T_KNEE + 8, "kneel", extra=dict(clutch, head=(14, 0, 0), chest=(14, 8, 0)),
           easing="EASE_IN")
    sfx.at(T_KNEE + 8, "step/gravel1", obj=g.rig, vol=0.6)
    sfx.at(T_KNEE + 8, "item/armor/equip_iron", obj=g.rig, vol=0.5)
    g.pose(T_RAISE - 10, "kneel", extra=dict(clutch, head=(4, 0, 0), chest=(10, 8, 0)),
           easing="EASE_IN_OUT")
    g.pose(T_RAISE + 14, "kneel", extra=dict(clutch, head=(-26, 0, 0), chest=(2, 8, 0)),
           easing="EASE_IN_OUT")
    g.face(T_RAISE + 14, brows="angry", lids=0.2, mouth=0.0)
    g.life(F0, F1, seed=5173, amount=0.15, blinks=False, gaze=False)
    g.finish()

    # ================= Командор =================
    cmd = S5.commander(loc=(CS[0], CS[1], Z), turn=TURN_C)
    cmd.pose(F0, "guard")
    cmd.face(F0, brows="angry", lids=0.3)
    t = cmd.walk(20, [(CS[0], CS[1], Z), (C_D[0], C_D[1], Z)], speed=1.35, hold_item=True,
                 override=ARMS(anim.POSES["guard"]))
    cmd.place(t + 1, turn=TURN_C)
    cmd.pose(t + 2, "guard")
    for f in T_POKE:
        cmd.swing(f, "thrust", base="guard", speed=1.45)
        cmd.pose(f + 14, "guard")
    # отводит выпад древком
    parry = {"arm_up.R": (-60, 0, 30), "arm_lo.R": (-50, 0, 0), "chest": (6, 24, 0),
             "head": (-4, -14, 0)}
    cmd.pose(T_COUNTER + 3, "guard", extra=parry, easing="EASE_OUT")
    cmd.pose(T_COUNTER + 14, "guard", easing="EASE_IN_OUT")
    # разворот на 360 и удар в щит
    cmd.place(T_SPIN, turn=TURN_C)
    cmd.place(T_SPIN + 10, turn=TURN_C + 360.0)
    cmd.swing(T_BASH - 4, "slash", base="guard", speed=1.3)
    cmd.pose(T_BASH + 14, "guard")
    t = cmd.walk(T_BASH + 18, [(C_D[0], C_D[1], Z), (C_D2[0], C_D2[1], Z)], speed=1.2,
                 hold_item=True, override=ARMS(anim.POSES["guard"]))
    cmd.place(t + 1, turn=TURN_C + 360.0)
    cmd.pose(t + 2, "guard")
    # уходит вбок от рывка
    f_side = S5.side_hop(cmd, T_DODGE, (C_SIDE[0], C_SIDE[1], Z), height=0.22, n_air=6)
    to_g = _near(TURN_C + 360.0, _heading(C_SIDE, G_CH))
    cmd.place(f_side, turn=TURN_C + 360.0)
    cmd.place(f_side + 6, turn=to_g)
    cmd.pose(f_side + 2, "guard", easing="EASE_OUT")
    # зацепить щит зубцами и рвануть на себя-вправо
    reach = {"arm_up.R": (-62, 0, 10), "arm_lo.R": (-10, 0, 0), "chest": (16, 10, 0),
             "head": (-6, -6, 0)}
    yank = {"arm_up.R": (-40, 0, -70), "arm_lo.R": (-30, 0, 0), "chest": (2, -30, 0),
            "head": (-4, 20, 0)}
    cmd.pose(T_HOOK - 8, "guard", extra=reach, easing="EASE_IN_OUT")
    cmd.pose(T_HOOK - 1, "guard", extra=reach)
    cmd.pose(T_HOOK + 5, "guard", extra=yank, easing="EASE_OUT")
    cmd.pose(T_HOOK + 22, "guard", easing="EASE_IN_OUT")
    cmd.face(T_HOOK, brows="angry", lids=0.4, mouth=0.2)
    # нырок под древко — и снизу в плечо
    cmd.pose(T_DUCK, "crouch", extra={"chest": (40, 0, 0), "head": (-30, 0, 0),
                                      "arm_up.R": (-50, 0, -6), "arm_lo.R": (-60, 0, 0),
                                      "drop": 5.0}, easing="EASE_OUT")
    cmd.pose(T_DUCK + 9, "crouch", extra={"chest": (34, 0, 0), "head": (-26, 0, 0),
                                          "arm_up.R": (-60, 0, -6), "arm_lo.R": (-64, 0, 0),
                                          "drop": 5.0})
    cmd.swing(T_STAB - 4, "thrust", base="guard", speed=1.5)
    cmd.pose(T_STAB + 14, "guard", easing="EASE_IN_OUT")
    cmd.face(T_STAB, brows="angry", lids=0.3, mouth=0.4)
    cmd.face(T_STAB + 20, brows="angry", lids=0.3, mouth=0.0)
    # подходит и заносит трезубец
    t = cmd.walk(T_KNEE + 20, [(C_SIDE[0], C_SIDE[1], Z), (C5[0], C5[1], Z)], speed=1.0,
                 hold_item=True)
    to_g4 = _near(to_g, _heading(C5, G4))
    cmd.place(t + 1, turn=to_g)
    cmd.place(t + 10, turn=to_g4)
    cmd.pose(t + 10, "hold", extra={"head": (16, 0, 0)}, easing="EASE_IN_OUT")
    lift = {"arm_up.R": (-176, 0, -4), "arm_lo.R": (-12, 0, 0), "chest": (-10, 0, 0),
            "head": (12, 0, 0), "arm_up.L": (-20, 0, 18)}
    cmd.pose(T_RAISE, "hold", extra={"head": (16, 0, 0)})
    cmd.pose(T_RAISE + 18, "hold", extra=lift, easing="EASE_OUT")
    cmd.pose(F1, "hold", extra=dict(lift, **{"arm_up.R": (-178, 0, -4), "chest": (-12, 0, 0)}))
    cmd.face(T_RAISE + 10, brows="angry", lids=0.25, mouth=0.0)
    sfx.at(T_RAISE + 14, "item/trident/riptide2", obj=cmd.rig, vol=0.5, pitch=0.8)
    cmd.life(F0, F1, seed=5174, amount=0.15, blinks=True, gaze=False)
    cmd.finish()

    # ================= щит, удары, кровь (по готовой анимации) =================
    shield = g.shield
    S5.pick_item(shield, T_PICK, (SHIELD_GROUND[0], SHIELD_GROUND[1], Z + 0.04),
                 rot=(-90.0, 0.0, TURN_G + 30.0), lift=7)

    def shield_pt(f):
        sc.frame_set(f)
        return shield.matrix_world.translation.copy()

    for k, f in enumerate(T_POKE):
        p = shield_pt(f + 6)
        sfx.shield(f + 6, obj=g.rig, vol=1.0)
        particles.burst(f"PokeSpark{k}", tuple(p), f + 6, kind="spark", count=9,
                        speed=(1.5, 3.5), life=(6, 12), size=(0.05, 0.02), gravity=-6.0,
                        seed=5180 + k)
    sfx.clash(T_COUNTER + 4, obj=cmd.rig, vol=0.9)
    pc = S5.bone_at(cmd, T_COUNTER + 4, "hand.R")
    particles.burst("ParrySpark", tuple(pc), T_COUNTER + 4, kind="spark", count=10,
                    speed=(1.5, 4.0), life=(6, 12), size=(0.05, 0.02), gravity=-6.0, seed=5185)
    p = shield_pt(T_BASH + 4)
    sfx.shield(T_BASH + 4, obj=g.rig, vol=1.3)
    sfx.at(T_BASH + 4, "entity/player/attack/knockback1", obj=g.rig, vol=0.8)
    particles.burst("BashSpark", tuple(p), T_BASH + 4, kind="spark", count=14,
                    speed=(2.0, 4.5), life=(8, 14), size=(0.06, 0.02), gravity=-6.0, seed=5186)
    # щит вырван и улетает на запад-северо-запад
    p0 = shield_pt(T_HOOK + 2)
    land = (C_SIDE[0] - 2.4, C_SIDE[1] + 0.9, Z + 0.05)
    via = ((p0.x + land[0]) / 2, (p0.y + land[1]) / 2, p0.z + 1.4)
    sfx.at(T_HOOK, "item/shield/block1", obj=g.rig, vol=0.8, pitch=0.85)
    sfx.at(T_HOOK + 2, "entity/player/attack/sweep1", obj=cmd.rig, vol=0.6)
    S5.drop_item(shield, T_HOOK + 2, land, rot=(-90.0, 0.0, 210.0), fall=20, via=via,
                 spin=(0.0, 0.0, 540.0), sound="item/shield/block2", vol=0.7)
    sfx.at(T_HOOK + 22, "random/anvil_land", pos=land, vol=0.15, pitch=1.8)
    # копьё рассекает воздух над головой
    sfx.at(T_SWEEP + 3, "entity/player/attack/sweep2", obj=g.rig, vol=0.8)
    # укол в плечо
    sfx.at(T_STAB + 4, "item/trident/pierce2", obj=g.rig, vol=1.0)
    sfx.at(T_STAB + 4, "damage/hit2", obj=g.rig, vol=0.8)
    sfx.at(T_STAB + 4, "entity/player/attack/crit1", obj=g.rig, vol=0.6)
    wp = blood.wound_point(g, "arm_up.L", (0.0, 0.0, 0.05))
    blood.spurt("GreyShoulder", tuple(wp(T_STAB + 4)), T_STAB + 4,
                direction=(U[0] * -0.6 + LEFT_G[0] * 0.5, U[1] * -0.6 + LEFT_G[1] * 0.5, 0.6),
                count=26, seed=5187, floor=Z)
    blood.drip("GreyDrip", wp, T_STAB + 10, F1, every=(6, 12), seed=5188, floor=Z)
    # копьё падает
    spear = S5.bpy.data.objects.get("Grey_spear")
    if spear is not None:
        sp_land = (G4[0] + LEFT_G[0] * -0.6 + U[0] * 0.5, G4[1] + LEFT_G[1] * -0.6 + U[1] * 0.5,
                   Z + 0.05)
        S5.drop_item(spear, T_STAB + 16, sp_land, rot=(0.0, 0.0, TURN_G - 70.0), fall=10,
                     sound="dig/wood1", vol=0.5)

    # ================= камеры =================
    camA = S5.camera("CamA", 26)
    S5.look.camera_move(camA, [
        (F0, (3.6, -24.2, Z + 1.9), (-1.2, -28.6, Z + 1.0), 26),
        (T_B - 1, (3.2, -24.0, Z + 1.85), (-0.9, -27.6, Z + 1.1), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=5170)
    cb = (M[0] - P[0] * 4.2, M[1] - P[1] * 4.2)
    camB = S5.camera("CamB", 30)
    S5.look.camera_move(camB, [
        (T_B, (cb[0], cb[1], Z + 1.6), (M[0], M[1], Z + 1.2), 30),
        (T_BASH, (cb[0] + 0.3, cb[1] - 0.2, Z + 1.55), (M[0] - U[0] * 0.4, M[1] - U[1] * 0.4,
                                                       Z + 1.2), 32),
        (T_C - 1, (cb[0] + 0.2, cb[1] - 0.6, Z + 1.5), (M[0] - U[0] * 0.8, M[1] - U[1] * 0.8,
                                                       Z + 1.2), 30),
    ], ease="EASE_IN_OUT", shake=0.014, seed=5171)
    for f in T_POKE:
        S5.jolt(camB, f + 6, amp=0.03, dur=8, seed=f)
    S5.jolt(camB, T_BASH + 4, amp=0.07, dur=12, seed=9)
    # из-за левого плеча Грея, чуть сверху: Грей справа, Командор слева,
    # щит улетает влево в кадре (камера на той же стороне оси, что B и D)
    cc = (-3.24, -30.77)
    camC = S5.camera("CamC", 26)
    S5.look.camera_move(camC, [
        (T_C, (cc[0], cc[1], Z + 1.95), (-1.25, -28.4, Z + 1.25), 26),
        (T_DODGE + 10, (cc[0] + 0.06, cc[1] + 0.07, Z + 1.9), (-1.38, -27.8, Z + 1.25), 28),
        (T_HOOK + 8, (cc[0] + 0.09, cc[1] + 0.12, Z + 1.9),
         (C_SIDE[0] - 1.0, C_SIDE[1] + 0.2, Z + 1.1), 24),
        (T_D - 1, (cc[0] + 0.12, cc[1] + 0.17, Z + 1.85), (-1.5, -27.9, Z + 1.2), 28),
    ], ease="EASE_IN_OUT", shake=0.014, seed=5172)
    S5.jolt(camC, T_HOOK + 2, amp=0.05, dur=10, seed=3)
    mid = ((G_CH[0] + C_SIDE[0]) / 2, (G_CH[1] + C_SIDE[1]) / 2)
    camD = S5.camera("CamD", 28)
    S5.look.camera_move(camD, [
        (T_D, (-5.0, -28.2, Z + 0.7), (mid[0], mid[1], Z + 1.3), 28),
        (T_STAB, (-4.8, -28.3, Z + 0.65), (mid[0], mid[1] - 0.2, Z + 1.2), 32),
        (T_E - 1, (-4.7, -28.5, Z + 0.7), (G4[0], G4[1], Z + 1.0), 30),
    ], ease="EASE_IN_OUT", shake=0.012, seed=5173)
    S5.jolt(camD, T_STAB + 4, amp=0.06, dur=12, seed=5)
    # снизу из-за правого плеча Грея: Грей у левого края, Командор в центре,
    # трезубец над ним (конец — ровно там, где начинается s5_180)
    camE = S5.camera("CamE", 24)
    S5.look.camera_move(camE, [
        (T_E, (-0.55, -31.0, Z + 1.0), (-1.2, -27.9, Z + 1.1), 26),
        (T_KNEE + 20, (-0.52, -31.1, Z + 0.88), (C5[0] + 0.1, C5[1], Z + 1.5), 24),
        (F1, (-0.5, -31.15, Z + 0.8), (C5[0] + 0.1, C5[1] + 0.4, Z + 1.85), 22),
    ], ease="EASE_IN_OUT", shake=0.008, seed=5174)
    S5.cuts([(F0, camA), (T_B, camB), (T_C, camC), (T_D, camD), (T_E, camE)])
    _ = Vector
    return dict(frames=(F0, F1))
