"""s1_110 · Командор (14 с = 336 кадров).

A1 (1–25): Командор на трибуне поднимает руку (снизу, крупнее).
A2 (26–60): смех обрывается, строй разворачивается к нему и замирает.
B (61–139): Командор подходит к бочке и выдёргивает меч. 1DEX1 плетётся
следом.
C (140–270): вкладывает меч ему в руки. 1DEX1 хватает его двумя руками,
как полено. Командор молча разжимает ему пальцы и ставит правильный хват:
одна рука, остриё вверх. Смотрит на строй, на 1DEX1, качает головой.
D (270–336): уходит; плащ развевается.
"""

import bpy
from mathutils import Vector

from mcfilm import anim, character, cloth, fidget, items, look, particles, sets, sfx, world
from shots.s1_090 import HIT, sword_in_barrel

F0, F1 = 1, 336
CUT_A2, CUT_B, CUT_C = 26, 61, 140
CMD_AT = (-5.85, -17.1)        # Командор у бочки
DEX_AT = (-4.45, -17.1)        # 1DEX1 напротив него (ось восток–запад)


def _vis(ob, a, b):
    """Видим только в кадрах [a, b)."""
    for f, hide in ((F0, a > F0), (a, False), (b, True)):
        ob.hide_render = hide
        ob.hide_viewport = hide
        ob.keyframe_insert("hide_render", frame=f)
        ob.keyframe_insert("hide_viewport", frame=f)


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    knights = cast["knights"]
    camA = look.camera("CamA", lens=35, loc=(-8.2, 3.0, Z + 1.6))
    camA2 = look.camera("CamA2", lens=32, loc=(-5.5, -20.5, Z + 1.7))
    camB = look.camera("CamB", lens=30, loc=(-3.6, -21.2, Z + 1.6))
    camC = look.camera("CamC", lens=32, loc=(-3.4, -21.8, Z + 1.7))

    # ================= A: рука вверх — двор замирает =================
    c = cast["commander"]
    c.pose(1, "hands_on_hips", extra={"head": (10, 25, 0)})
    raise_r = {"arm_up.R": (-172, 0, -8), "arm_lo.R": (-8, 0, 0),
               "arm_up.L": (15.5, 39, 47.9), "arm_lo.L": (-95, 0, 0), "head": (-4, 10, 0)}
    c.pose(8, "hands_on_hips", extra={"head": (6, 20, 0)})
    c.pose(15, raise_r, easing="EASE_OUT")
    c.pose(44, raise_r)
    c.pose(54, "hands_on_hips", extra={"head": (6, 15, 0)})
    c.face(1, brows="angry")

    for i, k in enumerate(knights):
        tf = 30 + (i * 3) % 7                           # смех обрывается вразнобой
        k.laugh(1, tf, style=("belly", "point", "bend", "slap")[i % 4], seed=110 + i,
                strength=0.8)
        k.pose(tf + 2, "hold", extra={"chest": (-4, 0, 0)})
        k.face(tf + 2, mouth=0.0, brows=0, lids=0.0)
        # кругом — лицом к Командору, по стойке смирно
        k.place(tf + 6, turn=0)
        k.place(tf + 12, turn=180)
        k.pose(tf + 12, "hold", extra={"chest": (-3, 0, 0), "head": (-4, 0, 0)})
        sfx.rustle(tf + 6, k.rig, vol=1.3)                # кругом: броня, каблуки
        sfx.mark(k.rig, tf + 12, "step", amp=0.7)

    g = cast["grey"]
    bpy.data.objects["Grey_spear"].hide_render = True
    gpos = (-2.2, -16.9, Z)
    g.place(1, gpos, turn=90)
    g.pose(1, sets.GREY_DUEL)
    g.place(34, turn=90)
    g.place(42, turn=160)
    g.pose(42, dict(sets.GREY_DUEL, head=(-6, 10, 0)))
    g.place(CUT_B - 1, gpos, turn=160)                  # после склейки Грей у восточного края
    g.place(CUT_B, (1.2, -16.0, Z), turn=200)

    # --- 1DEX1 ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    held = items.hold(dex, items.build("wooden_sword", obj_name="WoodSword_held"), "R")
    a = anim.Anim(dex)
    a.place(1, (1.5, -17.4, Z), turn=180)
    a.pose(1, "sad")
    a.pose(30, "idle", extra={"head": (-10, 0, 0), "chest": (-4, 0, 0)})      # вытянулся
    a.face(30, brows="up", mouth=0.0)
    a.place(CUT_B - 1, (1.5, -17.4, Z), turn=180)                         # до склейки стоит

    # ================= B: меч из бочки =================
    c.place(CUT_B - 1, (*sets.STAND, Z + 2.0), turn=-8)                  # до склейки на трибуне
    c.place(CUT_B, (-6.0, -14.8, Z), turn=0)
    c.pose(CUT_B, "idle")
    fc = c.walk(CUT_B + 2, [(-6.0, -14.8, Z), (*CMD_AT, Z)], speed=1.4)
    c.place(fc + 4, turn=-90)                           # к бочке (на запад)
    t_reach = fc + 10
    reach = {"arm_up.R": (-82, 0, 4), "arm_lo.R": (-8, 0, 0), "chest": (10, 0, 0),
             "head": (4, 0, 0)}
    c.pose(t_reach, reach, easing="EASE_OUT")
    t_pull = t_reach + 8
    c.pose(t_pull - 2, reach, extra={"chest": (4, 0, 0)})
    c.pose(t_pull + 3, {"arm_up.R": (-40, 0, -6), "arm_lo.R": (-50, 0, 0), "chest": (-12, 0, 0),
                        "head": (-4, 0, 0), "leg_up.L": (12, 0, 0)}, easing="EASE_OUT")
    c.pose(t_pull + 12, "hold")
    sfx.at(t_pull, "item/axe/strip", obj=c.rig, vol=0.8, pitch=0.9)     # меч из бочки
    sfx.at(t_pull, "dig/wood", obj=c.rig, vol=0.5, pitch=1.1)
    sfx.rustle(15, c.rig, metal="netherite", vol=1.6)                 # поднял руку

    # 1DEX1 плетётся к бочке
    a.place(CUT_B, (-0.6, -18.0, Z), turn=-90)
    a.pose(CUT_B, "sad")
    fa = a.walk(CUT_B + 2, [(-0.6, -18.0, Z), (*DEX_AT, Z)], speed=1.3,
                extra={"head": (12, 0, 0), "chest": (6, 0, 0)})
    face_c = anim.Anim.heading(CMD_AT[0] - DEX_AT[0], CMD_AT[1] - DEX_AT[1])
    a.place(fa + 4, turn=face_c)
    a.pose(fa + 4, "idle", extra={"head": (6, 0, 0)})
    a.face(fa, brows="sad", mouth=0.0)

    # ================= C: правильный хват =================
    t_give = max(CUT_C + 4, fa + 6)
    c.place(t_pull + 16, turn=-90)
    c.place(t_pull + 24, turn=anim.Anim.heading(DEX_AT[0] - CMD_AT[0], DEX_AT[1] - CMD_AT[1]))
    give = {"arm_up.R": (-70, 0, 10), "arm_lo.R": (-20, 0, 0), "head": (6, 0, 0)}
    c.pose(t_give, give, easing="EASE_OUT")
    t_take = t_give + 10
    a.pose(t_take - 4, "idle", extra={"arm_up.R": (-50, 0, 10), "arm_up.L": (-50, 0, -14)})
    a.pose(t_take, "two_hand", easing="EASE_OUT")       # схватил, как полено
    sfx.at(t_take, "dig/wood", obj=a.rig, vol=0.3, pitch=1.4)
    a.face(t_take, brows="up", mouth=0.2)
    c.pose(t_take + 4, "idle", extra={"head": (8, 0, 0)})
    # Командор разжимает ему пальцы: обе руки к его рукам
    fix = {"arm_up.R": (-62, 0, 14), "arm_lo.R": (-30, 0, 0),
           "arm_up.L": (-62, 0, -14), "arm_lo.L": (-30, 0, 0), "chest": (12, 0, 0),
           "head": (14, 0, 0)}
    c.pose(t_take + 14, fix, easing="EASE_OUT")
    c.pose(t_take + 26, fix, extra={"arm_up.L": (20, 0, 0), "arm_lo.L": (10, 0, 0)})
    # левую руку 1DEX1 убрали вниз, правая держит меч остриём вверх
    right = {"arm_up.R": (-36, 0, -4), "arm_lo.R": (-66, 0, 0),
             "arm_up.L": (0, 0, 4), "arm_lo.L": (-6, 0, 0)}
    a.pose(t_take + 24, "two_hand")
    a.pose(t_take + 32, right, easing="EASE_IN_OUT")
    a.pose(t_take + 44, right, extra={"head": (16, 14, 0)})           # смотрит на меч
    a.face(t_take + 40, brows="one_up", mouth=0.05)
    c.pose(t_take + 40, "hands_on_hips", extra={"head": (2, 0, 0)})
    # смотрит на строй, на 1DEX1, качает головой
    c.pose(t_take + 50, "hands_on_hips", extra={"head": (0, -50, 0), "chest": (0, -14, 0)})
    c.pose(t_take + 62, "hands_on_hips", extra={"head": (0, -50, 0), "chest": (0, -14, 0)})
    c.pose(t_take + 70, "hands_on_hips", extra={"head": (4, 0, 0)})
    a.pose(t_take + 56, right, extra={"head": (-2, 0, 0)})
    a.face(t_take + 58, brows="sad", mouth=0.0)
    sh = c.shake_head(t_take + 74, times=2, amp=14, period=18,
                      base=dict(anim.POSES["hands_on_hips"], head=(4, 0, 0)))

    # ================= D: уходит =================
    t_go = sh + 4
    c.place(t_go, turn=c._turn)
    c.place(t_go + 8, turn=180)
    fgo = c.walk(t_go + 8, [(*CMD_AT, Z), (-6.6, -15.0, Z), (-6.6, -6.0, Z)], speed=1.5)
    cape = bpy.data.objects.get("Commander_cape")
    if cape:
        cloth.cape_swing(cape, t_go + 6, 0)
        cloth.cape_swing(cape, t_go + 18, 18)
        cloth.cape_swing(cape, F1, 16)
    # строй расступается: Командор уходит на север между K1 и K2, а места на него
    # с руками там нет (руки и меч K1 прошли бы сквозь его руку) — когда он
    # подходит, оба делают шаг в сторону и снова встают лицом к трибуне
    sc = bpy.context.scene
    keep = sc.frame_current
    t_near = fgo
    for fr in range(t_go + 8, fgo + 1):
        sc.frame_set(fr)
        if c.rig.matrix_world.translation.y > sets.LINE_Y - 1.7:
            t_near = fr
            break
    sc.frame_set(keep)
    sword_arm = {"arm_up.R": (-18, 0, -3), "arm_lo.R": (-14, 0, 0)}
    for i, dx in ((1, -0.4), (2, 0.4)):
        k = knights[i]
        x0 = sets.LINE_X[i]
        e = k.walk(t_near - 16, [(x0, sets.LINE_Y, Z), (x0 + dx, sets.LINE_Y, Z)], speed=0.9,
                   hold_item=True, override=sword_arm)
        back = k._turn + ((180.0 - k._turn + 180.0) % 360.0 - 180.0)   # к трибуне коротким путём
        k.place(e + 7, turn=back)
        k.pose(e + 2, "hold", extra={"chest": (-3, 0, 0), "head": (-4, 0, 0)})
    a.pose(t_go + 10, right, extra={"head": (-2, 30, 0)})           # провожает взглядом
    a.pose(F1, right, extra={"head": (6, 34, 0)})

    a.life(1, F1, seed=111, amount=0.4)
    c.life(1, F1, seed=112, amount=0.4, blinks=True)
    g.life(1, F1, seed=113, amount=0.3, blinks=False)
    # оружие «живое»: в свободные моменты рыцари осматривают и крутят мечи
    fidget.crowd(knights, F0, F1, seed=110)
    # 1DEX1 с деревянным мечом (виден с t_take): в паузах меняет положение меча
    fidget.weapon_idle(a, held, t_take + 34, F1, seed=113)
    for x in knights + [a, g, c]:
        x.finish()

    # --- меч: в бочке → у Командора → у 1DEX1 ---
    stuck = items.build("wooden_sword", obj_name="WoodSword_stuck")
    m_stuck, hit_pt, _, _ = sword_in_barrel(stuck, Z)
    stuck.matrix_world = m_stuck
    cmd_sword = items.hold(c.ch, items.build("wooden_sword", obj_name="Cmd_sword"), "R")
    _vis(stuck, F0, t_pull)
    _vis(cmd_sword, t_pull, t_take)
    _vis(held, t_take, F1 + 1)
    particles.burst("PullChips", tuple(hit_pt + Vector((0.08, 0, 0))), t_pull, kind="poof",
                    count=8, speed=(0.5, 1.4), size=(0.12, 0.06), camera=camB, seed=111,
                    radius=0.05)

    # --- свет ---
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)

    # --- камеры ---
    for cam in (camA, camA2, camB, camC):
        cam.data.clip_end = 2200
    # A1: снизу на Командора, A2: строй с юга — смех, разворот «кругом»
    look.camera_move(camA, [
        (F0, (-8.2, 3.0, Z + 1.6), (-9.0, 7.6, Z + 3.6), 35),
        (CUT_A2, (-8.3, 3.4, Z + 1.6), (-9.0, 7.6, Z + 3.8), 40),
    ], ease="EASE_IN_OUT", shake=0.02, seed=15)
    look.camera_move(camA2, [
        (CUT_A2, (-5.5, -20.5, Z + 1.7), (-5.0, -14.0, Z + 1.4), 32),
        (CUT_B, (-5.6, -20.1, Z + 1.7), (-5.0, -14.0, Z + 1.5), 34),
    ], ease="EASE_IN_OUT", shake=0.02, seed=18)
    look.camera_move(camB, [
        (CUT_B, (-3.6, -21.2, Z + 1.6), (-6.2, -16.4, Z + 1.3), 30),
        (CUT_C, (-3.8, -21.0, Z + 1.6), (-6.0, -17.0, Z + 1.35), 32),
    ], ease="EASE_IN_OUT", shake=0.025, seed=16)
    look.camera_move(camC, [
        # с юго-востока: Командор в три четверти лицом, 1DEX1 в профиль/со спины
        (CUT_C, (-3.4, -21.8, Z + 1.7), (-5.15, -17.1, Z + 1.35), 32),
        (t_go, (-3.5, -21.4, Z + 1.7), (-5.15, -17.1, Z + 1.4), 36),
        (F1, (-3.5, -21.6, Z + 1.75), (-6.0, -15.0, Z + 1.5), 32),
    ], ease="EASE_IN_OUT", shake=0.025, seed=17)
    for fr, cam in ((F0, camA), (CUT_A2, camA2), (CUT_B, camB), (CUT_C, camC)):
        sc.timeline_markers.new(f"cut_{fr}", frame=fr).camera = cam
    sc.camera = camA
    print(f"s1_110: arrive={fc} pull={t_pull} dex_arrive={fa} give={t_give} take={t_take} "
          f"shake_end={sh} go={t_go} gone={fgo}")
    return dict(frames=(F0, F1))
