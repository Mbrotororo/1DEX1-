"""s11_010 · После титров (19 с = 456 кадров). «Power Restored».

Чёрная пустота, вокруг медленно кружатся синие воронки. Херобрин лежит без
правого предплечья (обрубок — как в сцене 9). Белые глаза открываются. Над
ним наклоняется Двойник с посохом и ухмыляется. Агент показывает страницу:
карта замка со стрелкой к башне, перечёркнутая крестом. Поднимает бровь,
отпускает верхний лист — он повисает на пальцах, под ним новое яйцо дракона
на стене замка. Херобрин долго
смотрит. Глаза разгораются ярче. Кивает. Агент захлопывает блокнот. Темно.

A (1–120): сверху: пустота, воронки, Херобрин лежит; глаза открываются.
B (121–216): низко у головы: Двойник наклоняется, ухмылка.
C (217–352): глазами Херобрина: Агент, лист над лицом, бровь, отпустил верхний лист.
D (353–420): лицо Херобрина: глаза ярче, кивок.
E (421–456): Агент захлопывает лист — и темнота.

Лист — свободный предмет в мире; его держит правая кисть Агента (кисть
тянется к кромке листа, а не лист прилеплен к руке).
"""

import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, fight, gore, grip, items, look, paths, sfx
from mcfilm import villains as V

from shots import s5_common as S5
from shots import s10_common as S10

F0, F1 = 1, 456
CUTS = [(F0, "A"), (121, "B"), (217, "C"), (353, "D"), (421, "E")]
T_EYES = 78                       # глаза открываются
T_LEAN = 140                      # Двойник наклоняется
T_SHOW = 238                      # лист над лицом
T_BROW = 266
T_FLIP = 280                      # отпустил верхний лист (8 кадров)
T_BRIGHT = 362                    # глаза разгораются
T_NOD = 396
T_CLOSE = 430                     # захлопнул (лист назад, 4 кадра)
T_DARK = 444                      # темнота

PAGE_PX = 0.0032                  # лист 100×72 px → 32×23 см
VORTICES = [((-7.0, 9.0, 1.5), 40.0, 0.0, 3.2), ((8.0, 6.0, -2.5), -60.0, 10.0, 2.6),
            ((-3.0, -8.0, -4.0), 170.0, 60.0, 3.6), ((5.0, -5.0, 6.0), 210.0, 120.0, 2.2),
            ((0.0, 14.0, -6.0), 0.0, 75.0, 4.5)]


def _blue(name):
    """Воронка синяя: оттенок текстуры портала и свет — в синий."""
    ob = bpy.data.objects[name]
    m = ob.material_slots[0].material.copy()
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = m
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "TEX_IMAGE":
            continue
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Hue"].default_value = 0.34
        hs.inputs["Saturation"].default_value = 1.1
        for l in list(n.outputs["Color"].links):
            to = l.to_socket
            nt.links.remove(l)
            nt.links.new(hs.outputs["Color"], to)
        nt.links.new(n.outputs["Color"], hs.inputs["Color"])
    lo = bpy.data.objects.get(f"{name}_light")
    if lo:
        lo.data.color = (0.25, 0.45, 1.0)


def _page(png, name):
    ob = items.build(os.path.join(paths.FILM, "props", png), px=PAGE_PX, grip=(100, 36),
                     thick=0.8, obj_name=name)
    ob.rotation_mode = "QUATERNION"
    ob["grip_free"] = 0
    return ob


def _look_keys(cam, keys):
    """Камера без «трекинга»: (кадр, где, куда, верх, фокусное). Смотрит почти
    вертикально — привычный «верх = небо» тут не годится."""
    cam.rotation_mode = "QUATERNION"
    for f, loc, tgt, up, lens in keys:
        fw = (Vector(tgt) - Vector(loc)).normalized()
        rt = fw.cross(Vector(up)).normalized()
        u = rt.cross(fw)
        m = Matrix((rt, u, -fw)).transposed().to_4x4()
        m.translation = Vector(loc)
        cam.matrix_world = m
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def build():
    sc = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    wd = bpy.data.worlds.new("Void")
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.003, 0.004, 0.012, 1.0)
    sc.world = wd
    look.compositor(grade="neutral", bloom=0.8, vignette=0.5, threshold=0.8)
    names = [n for _, n in CUTS]
    cams = {n: look.camera(f"Cam{n}", lens=35, loc=(0, 0, 0)) for n in names}
    for f, n in CUTS:
        sc.timeline_markers.new(f"cut_{f}", frame=f).camera = cams[n]
    sc.camera = cams["A"]
    view = look.view_proxy([(f, cams[n]) for f, n in CUTS])

    # --- синие воронки вокруг ---
    for i, (c, facing, pitch, r) in enumerate(VORTICES):
        nm = f"VoidVortex{i}"
        S5.portal(nm, c, facing, F0 - 30, radius=r, depth=r * 1.1, spin=0.12 + 0.04 * (i % 2),
                  light=300.0, sound=(i == 0), seed=1100 + i, f_end=F1 + 30, pitch=pitch)
        _blue(nm)
    # холодный свет сверху: силуэты читаются в пустоте
    look.area("VoidKey", (1.5, 0.5, 6.0), (0.0, 1.0, 0.0), size=4.0, power=260.0,
              color=(0.55, 0.65, 1.0), shadow=True)
    sfx.at(F0, "synth/wind", vol=0.14, flat=True, var=0.0, dur=(F1 - F0) / 24.0 + 0.5)

    # --- Херобрин: лежит на спине, головой на +Y, без правого предплечья ---
    hb = V.build("herobrine", "Herobrine", loc=(0.0, 0.0, 0.0), turn=0.0, frame=F0,
                 weapon=False)
    hb.place(F0, (0.0, 0.0, 0.12), turn=0.0)
    hb.tilt(F0, anim.LIE)
    hb.pose(F0, "sprawl", extra={"head": (-6, 0, 0)})
    keep = sfx.at
    sfx.at = lambda *a, **k: None
    try:
        cut = gore.sever(hb.ch, "arm_lo.R", F0 - 2, push=(0.0, 0.0, 0.0), spin=0.0, seed=1,
                         life=0.3, spray=False)
    finally:
        sfx.at = keep
    bpy.data.objects.remove(cut["piece"], do_unlink=True)
    sc.frame_set(F0)
    H = hb.rig.matrix_world @ hb.rig.pose.bones["head"].matrix.translation  # низ головы
    Hc = H + Vector((0.0, 0.14, 0.0))           # середина головы (лежит: голова по +Y)
    hb.lids(F0, 1.0)
    hb.lids(T_EYES - 3, 1.0)
    hb.lids(T_EYES, 0.0)
    hb.face(F0, brows="angry", mouth=0.0)
    V.eyes_glow(hb.ch, T_EYES, strength=5.0, start=0.0, dur=4)
    V.eyes_glow(hb.ch, T_BRIGHT, strength=16.0, start=5.0, dur=40)
    sfx.at(T_EYES, "synth/thud", obj=hb.rig, vol=0.4, pitch=0.5)
    # смотрит на лист, потом — кивок (лёжа: подбородок к груди)
    hb.pose(T_SHOW - 10, "sprawl", extra={"head": (-6, 0, 0)})
    hb.pose(T_SHOW + 4, "sprawl", extra={"head": (-2, 6, 0)}, easing="EASE_IN_OUT")
    hb.face(T_FLIP + 20, brows="down", mouth=0.0)
    hb.pose(T_NOD - 6, "sprawl", extra={"head": (-2, 2, 0)})
    hb.pose(T_NOD + 4, "sprawl", extra={"head": (16, 2, 0)}, easing="EASE_IN_OUT")
    hb.pose(T_NOD + 14, "sprawl", extra={"head": (-2, 2, 0)}, easing="EASE_IN_OUT")
    hb.face(T_NOD + 8, brows="angry", mouth=0.12)
    hb.pose(F1, "sprawl", extra={"head": (-2, 2, 0)})
    hb.life(F0, F1, seed=11010, amount=0.12, blinks=False, gaze=False)
    hb.finish()

    # --- Двойник: справа у головы, с посохом; наклоняется, ухмыляется ---
    db_at = (Hc.x + 0.72, Hc.y + 0.45)
    db = V.build("double", "Double", loc=(*db_at, 0.0), turn=S10.heading(db_at, Hc.xy),
                 frame=F0)
    db.pose(F0, "idle")
    db.face(F0, brows=0, mouth=0.0)
    db.pose(T_LEAN - 12, "idle")
    db.pose(T_LEAN + 10, "idle", extra={"chest": (24, 0, 0), "head": (26, 0, 0)},
            easing="EASE_IN_OUT")
    db.face(T_LEAN + 14, brows="angry", mouth=0.5)
    db.pose(T_SHOW + 20, "idle", extra={"chest": (22, 0, 0), "head": (20, -10, 0)})
    db.pose(F1, "idle", extra={"chest": (20, 0, 0), "head": (22, -6, 0)})
    db.life(F0, F1, seed=11011, amount=0.25, blinks=True, gaze=False)
    db.finish()

    # --- Агент: слева у головы, наклонился; правой держит лист ---
    ag_at = (Hc.x - 0.66, Hc.y + 0.30)
    ag_turn = S10.heading(ag_at, Hc.xy)
    ag = V.build("agent", "Agent", loc=(*ag_at, 0.0), turn=ag_turn, frame=F0, weapon=False)
    xbow = items.build("crossbow_standby", obj_name="Agent_xbow_back")
    items.on_back(ag.ch, xbow, "bow")
    LEAN = {"chest": (27, 0, 0), "head": (22, 0, 0)}           # головы с Двойником не сходятся
    ag.pose(F0, "idle", extra={"head": (14, 0, 0)})
    ag.face(F0, brows=0, mouth=0.0, lids=0.3)
    ag.pose(200, "idle", extra={"head": (14, 0, 0)})
    ag.pose(T_SHOW - 6, "idle", extra=LEAN, easing="EASE_IN_OUT")
    ag.face(T_BROW, brows="one_up", mouth=0.0, lids=0.2)
    ag.face(T_FLIP + 12, brows=0, mouth=0.06, lids=0.3)
    ag.pose(T_CLOSE + 8, "idle", extra=LEAN)
    ag.pose(F1, "idle", extra={"chest": (10, 0, 0), "head": (12, 0, 0)}, easing="EASE_IN_OUT")
    ag.life(F0, F1, seed=11012, amount=0.2, blinks=True, gaze=False)
    ag.finish()

    # --- листы: над лицом, лицом вниз (видно снизу, глазами Херобрина) ---
    p1 = _page("page_map_crossed.png", "AgentPage1")
    p2 = _page("page_egg_wall.png", "AgentPage2")
    # оси листа: X картинки → −X мира (снизу читается без зеркала), Y → +Y, нормаль вниз
    R_show = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, -1))).transposed()
    c_show = Hc + Vector((-0.06, -0.06, 0.62))
    o_show = c_show + Vector((-0.16, 0.0, 0.0))          # кромка у Агента (за неё держат)
    o_start = Vector((ag_at[0] + 0.30, ag_at[1] - 0.32, 1.02))
    R_start = Quaternion((0, 1, 0), math.radians(-35)).to_matrix() @ R_show
    flip_axis = Vector((0.0, 1.0, 0.0))

    def page_m(f, flip=0.0, lift=0.0):
        """flip — нижний лист опускается вокруг кромки в руке (дальний край
        вниз): повисает на пальцах и открывает второй. Не через руку Агента
        (переворот на 180° клал лист ему на предплечье) и не к Двойнику."""
        u = min(max((f - 217) / (T_SHOW - 217), 0.0), 1.0)
        u = u * u * (3 - 2 * u)
        o = o_start.lerp(o_show, u)
        q = R_start.to_quaternion().slerp(R_show.to_quaternion(), u)
        q = Quaternion(flip_axis, math.radians(flip)) @ q
        return Matrix.Translation(o + Vector((0, 0, lift))) @ q.to_matrix().to_4x4()

    # висит под кромкой, чуть к Агенту (за 90°): не над лицом — Херобрин
    # кивает, и голова поднимается к листу
    FLIP = 100.0

    def flip_deg(f):
        if f < T_FLIP:
            return 0.0
        if f < T_FLIP + 8:
            t = (f - T_FLIP) / 8
            return FLIP * t * t * (3 - 2 * t)
        if f < T_CLOSE:
            return FLIP
        if f < T_CLOSE + 4:
            return FLIP * (1 - (f - T_CLOSE) / 4)
        return 0.0

    for f in range(217, F1 + 1):
        m1 = page_m(f, flip_deg(f))
        m2 = page_m(f, 0.0, 0.004)                       # второй лист — над первым
        for ob, m in ((p1, m1), (p2, m2)):
            ob.matrix_world = m
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
    for ob in (p1, p2):
        S5.key_visible(ob, F0, False)
        S5.key_visible(ob, 217, True)
        S5.key_visible(ob, T_CLOSE + 10, False)          # убрал под плащ (за кадром E)
    # белые глаза светят снизу: на лицо Двойника (B) и на лист (C) — без этого
    # изнанка листа и наклонённое лицо (сверху только холодный свет) чёрные
    pl = look.point("PageFromEyes", tuple(Hc + Vector((0.0, -0.04, 0.42))), color=(0.85, 0.9, 1.0),
                    power=0.0, radius=0.12)
    # в B (121–216) ярче: из темноты читается ухмылка Двойника; на склейке в C — как было
    for f, e in ((T_EYES - 1, 0.0), (T_EYES + 4, 6.0), (120, 6.0), (121, 24.0), (216, 24.0),
                 (217, 6.0), (T_SHOW - 8, 6.0), (T_SHOW + 2, 9.0),
                 (T_BRIGHT, 9.0),
                 (T_BRIGHT + 20, 14.0), (T_CLOSE + 8, 14.0), (T_CLOSE + 12, 0.0)):
        pl.data.energy = e
        pl.data.keyframe_insert("energy", frame=f)
    sfx.at(T_SHOW - 8, "item/book/open_flip2", obj=ag.rig, vol=0.4)
    sfx.at(T_FLIP + 2, "item/book/open_flip3", obj=ag.rig, vol=0.5)
    sfx.at(T_CLOSE, "item/book/close_put1", obj=ag.rig, vol=0.7, pitch=0.9)

    quiet = grip.light_eval().__enter__()        # ткань и частицы — потом
    # кисть Агента — у ближней кромки листа, снаружи: коробка предплечья
    # (полширины ~11 см) не входит в бумагу
    def hold_pt(f):
        bpy.context.scene.frame_set(f)
        m = page_m(f)
        return m @ Vector((0.14, 0.0, 0.0))
    h0 = fight.hand_point(ag, "R", 200)
    keys = [(200, lambda f: h0), (217, hold_pt), (T_CLOSE + 6, hold_pt),
            (F1, lambda f: fight.hand_point(ag, "R", F1))]

    def ag_path(f):
        for (fa, pa), (fb, pb) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                if pa is pb or fb == T_CLOSE + 6:
                    return pa(f)
                u = (f - fa) / max(fb - fa, 1)
                u = u * u * (3 - 2 * u)
                return pa(f).lerp(pb(f), u)
        return keys[-1][1](f)
    miss = fight.reach(ag, "R", list(range(200, F1 + 1)), ag_path)
    quiet.__exit__(None, None, None)

    # --- темнота в конце ---
    vs = sc.view_settings
    ex = vs.exposure
    vs.keyframe_insert("exposure", frame=T_DARK - 2)
    vs.exposure = ex - 12.0
    vs.keyframe_insert("exposure", frame=T_DARK + 8)

    # --- камеры ---
    look.camera_move(cams["A"], [
        (F0, tuple(Hc + Vector((2.6, -2.4, 3.6))), tuple(Hc + Vector((0, -0.7, 0.0))), 30),
        (120, tuple(Hc + Vector((1.5, -1.3, 2.2))), tuple(Hc + Vector((0, -0.3, 0.1))), 34),
    ], ease="EASE_IN_OUT", shake=0.003, seed=11013)
    look.camera_move(cams["B"], [
        (121, tuple(Hc + Vector((-0.75, -1.1, 0.4))), tuple(Hc + Vector((0.3, 0.25, 0.72))), 24),
        (216, tuple(Hc + Vector((-0.7, -1.0, 0.38))), tuple(Hc + Vector((0.32, 0.28, 0.8))), 26),
    ], ease="EASE_IN_OUT", shake=0.003, seed=11014)
    eye = Hc + Vector((0.0, -0.04, 0.30))
    _look_keys(cams["C"], [
        (217, tuple(eye), tuple(c_show + Vector((0, 0.08, 0))), (0, 1, 0), 20),
        (352, tuple(eye + Vector((0, 0, 0.02))), tuple(c_show + Vector((0, 0.06, 0))), (0, 1, 0),
         22),
    ])
    _look_keys(cams["D"], [
        (353, tuple(Hc + Vector((0.55, -0.5, 1.0))), tuple(Hc + Vector((0, 0.02, 0.2))), (0, 1, 0),
         38),
        (420, tuple(Hc + Vector((0.48, -0.44, 0.9))), tuple(Hc + Vector((0, 0.02, 0.2))), (0, 1, 0),
         42),
    ])
    look.camera_move(cams["E"], [
        (421, tuple(Hc + Vector((1.9, -1.3, 1.25))), tuple(Hc + Vector((-0.4, 0.2, 0.7))), 32),
        (F1, tuple(Hc + Vector((2.0, -1.4, 1.3))), tuple(Hc + Vector((-0.4, 0.2, 0.7))), 32),
    ], ease="EASE_IN_OUT", shake=0.002, seed=11015)
    print(f"S11_010 кисть Агента на листе {miss:.3f} м; голова {tuple(round(v, 2) for v in Hc)}")
    return dict(frames=(F0, F1))
