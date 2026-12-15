"""s1_100 · Рыцари смеются, Белый на стене качает головой (6 с = 144 кадра).

A (1–84): через плечо 1DEX1 (не в фокусе) — строй хохочет: плечи
трясутся, кто-то показывает пальцем, кто-то согнулся пополам, кто-то
хлопает себя по колену. 1DEX1 сникает и чешет затылок.
B (85–144): Белый с луком на южной стене. Смотрит вниз, медленно качает
головой, но улыбается.
"""

import bpy

from mcfilm import anim, character, fidget, items, look, sets, world

F0, F1 = 1, 144
CUT = 85
DEX = (1.5, -17.4)
BELIY = (16.5, -34.6)            # восточнее башен ворот: их не видно в кадре


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    top = Z + 15
    cast = sets.training_yard(Z, mode="line", frames=(F0, F1))
    knights = cast["knights"]
    camA = look.camera("CamA", lens=40, loc=(4.4, -19.6, Z + 1.8), fstop=2.8, focus=6.8)
    # над внутренним краем стены, спереди-слева от Белого: 3/4 лица, за ним зубцы и небо
    camB = look.camera("CamB", lens=45, loc=(13.4, -31.5, Z + 17.0))

    # --- строй хохочет (ближние к камере — самые разные) ---
    styles = {7: "point", 6: "belly", 5: "bend", 4: "slap", 3: "belly", 2: "bend",
              1: "belly", 0: "slap"}
    for i, k in enumerate(knights):
        f0 = 2 + (i * 5) % 11
        k.pose(1, "hold")
        k.laugh(f0, F1, style=styles[i], seed=100 + i, strength=1.0 if i >= 4 else 0.7)

    # --- 1DEX1 спиной к камере, сникает ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    a = anim.Anim(dex)
    a.place(1, (*DEX, Z), turn=180)
    a.pose(1, "idle", extra={"head": (-4, 0, 0)})
    a.pose(26, "sad")
    a.pose(48, "scratch_head")
    a.pose(58, "scratch_head", extra={"arm_lo.R": (12, 0, 0), "head": (6, 0, -6)})
    a.pose(68, "scratch_head", extra={"arm_lo.R": (-8, 0, 0)})
    a.pose(80, "sad")
    a.life(1, F1, seed=101, amount=0.4)

    # --- Грей и Командор (в глубине) ---
    g = cast["grey"]
    bpy.data.objects["Grey_spear"].hide_render = True
    g.place(1, (-1.6, -17.4, Z), turn=90)
    g.pose(1, sets.GREY_DUEL)
    g.life(1, F1, seed=102, amount=0.3, blinks=False)
    c = cast["commander"]
    c.pose(1, "hands_on_hips", extra={"head": (12, 30, 0)})
    c.life(1, F1, seed=103, amount=0.6)

    # --- Белый на стене ---
    beliy = character.build("Beliy", "skins/11_beliy.png")
    items.hold(beliy, items.build("bow", obj_name="Beliy_bow"), "L", tilt=-10, twist=90)
    b = anim.Anim(beliy)
    b.place(1, (*BELIY, top), turn=222)                            # смотрит на площадку
    b.pose(1, "idle", extra={"head": (12, -10, 0), "arm_lo.L": (-20, 0, 0)})
    b.face(1, brows=0, mouth=0.0)
    b.pose(CUT + 6, "idle", extra={"head": (12, -12, 0), "arm_lo.L": (-20, 0, 0)})
    b.face(CUT + 14, brows="sad", mouth=0.12)                      # усмешка
    base = {"head": (10, -8, 0), "arm_up.L": (0, 0, 3), "arm_lo.L": (-20, 0, 0)}
    b.shake_head(CUT + 18, times=2, amp=14, period=18, base=base)
    b.face(CUT + 40, brows=0, mouth=0.2)
    b.blink(CUT + 50)
    b.life(1, F1, seed=104, amount=0.5, blinks=False)

    # оружие «живое»: в свободные моменты рыцари осматривают и крутят мечи
    fidget.crowd(knights, F0, F1, seed=100)
    fidget.weapon_idle(b, fidget.held(b, "L"), F0, F1, side="L", seed=101)
    for x in knights + [a, g, c, b]:
        x.finish()

    # --- свет ---
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    # Белый стоит спиной к солнцу — подсветка лица со стороны двора
    look.point("Beliy_fill", (BELIY[0] - 1.0, BELIY[1] + 3.0, top + 2.6),
               color=(1.0, 0.88, 0.72), power=420, radius=1.2)

    # --- камеры ---
    camA.data.clip_end = 2200
    tA = look.camera_move(camA, [
        (F0, (4.4, -19.6, Z + 1.8), (0.0, -14.2, Z + 1.4), 40),
        (CUT, (4.1, -19.2, Z + 1.78), (-0.4, -14.2, Z + 1.4), 44),
    ], ease="EASE_IN_OUT", shake=0.025, seed=13)
    camB.data.clip_end = 2200
    look.camera_move(camB, [
        (CUT, (13.4, -31.5, top + 2.0), (BELIY[0], BELIY[1], top + 1.35), 45),
        (F1, (13.7, -31.7, top + 1.95), (BELIY[0], BELIY[1], top + 1.4), 50),
    ], ease="EASE_IN_OUT", shake=0.015, seed=14)
    for fr, cam in ((F0, camA), (CUT, camB)):
        sc.timeline_markers.new(f"cut_{fr}", frame=fr).camera = cam
    sc.camera = camA
    return dict(frames=(F0, F1))
