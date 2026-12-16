"""Быстрая проверка ракурсов: шот целиком, рендер Workbench (текстуры, без света,
без дождя и частиц) — видно, кто в кадре и как стоят.

Запуск (из папки blender):
    blender -b --factory-startup -P devtools/camcheck.py -- SHOT f1,f2,...
Кадры — в ../renders/check/SHOT/cc_XXXX.png (MCFILM_CHECK — другая папка),
ширина — CCW (по умолчанию 480). В лог — где камера и где на экране персонажи."""
import importlib, os, sys, time
BL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BL)
import bpy
OUT = os.environ.get("MCFILM_CHECK", os.path.join(os.path.dirname(BL), "renders", "check"))
args = sys.argv[sys.argv.index("--") + 1:]
name = args[0]
frames = [int(v) for v in args[1].split(",")]
bpy.ops.wm.read_factory_settings(use_empty=True)
t = time.time()
mod = importlib.import_module(f"shots.{name}")
info = mod.build() or {}
sc = bpy.context.scene
from mcfilm import grip, particles  # noqa: E402
particles.wire_auto_view(sc)
grip.settle(info.get("frames", (sc.frame_start, sc.frame_end)))
print(f"BUILD {name}: {round(time.time() - t, 1)} s")
sc.render.engine = "BLENDER_WORKBENCH"
for ob in bpy.data.objects:  # оболочки ауры в Workbench — сплошные белые коробки
    if ob.get("aura"):
        ob.hide_render = True
# частицы (клубы, искры) Workbench рисует белыми квадратами — их смотрю в EEVEE
for coll in bpy.data.collections:
    if coll.name.startswith("FX_"):
        coll.hide_render = True
# туман-объём Workbench рисует сплошной коробкой (над ~55 м — серый потолок)
for ob in [o for o in bpy.data.objects if o.name.startswith("MC_Fog")]:
    ob.hide_render = True
# белые вспышки — лист перед камерой (прозрачен вне вспышки, но Workbench рисует серым)
for ob in [o for o in bpy.data.objects if "Flash" in o.name and o.type == "MESH"]:
    ob.hide_render = True
# дождь Workbench рисует сплошными синими полосами (альфа не работает) — убрать
for ob in [o for o in bpy.data.objects if o.name.startswith("Rain")]:
    bpy.data.objects.remove(ob)
sh = sc.display.shading
sh.light = "FLAT"
sh.color_type = "TEXTURE"
sh.show_shadows = False
RW = int(os.environ.get("CCW", "480"))
sc.render.resolution_x, sc.render.resolution_y = RW, RW * 9 // 16
sc.render.resolution_percentage = 100
sc.render.use_compositing = False
sc.render.film_transparent = False
sc.world.color = (0.25, 0.3, 0.4) if sc.world else None
os.makedirs(os.path.join(OUT, name), exist_ok=True)
files = []
for fr in frames:
    sc.frame_set(fr)
    cam = sc.camera
    if cam is not None:
        mw = cam.matrix_world
        fwd = mw.to_3x3() @ __import__("mathutils").Vector((0, 0, -1))
        print(f"CAM {fr}: {cam.name} loc=({mw.translation.x:.2f},{mw.translation.y:.2f},"
              f"{mw.translation.z:.2f}) fwd=({fwd.x:.2f},{fwd.y:.2f},{fwd.z:.2f}) lens={cam.data.lens:.0f}")
        from bpy_extras.object_utils import world_to_camera_view
        for ob in sc.objects:
            if ob.type != "ARMATURE" or ob.hide_render or "chest" not in ob.pose.bones:
                continue
            p = ob.matrix_world @ ob.pose.bones["chest"].head
            v = world_to_camera_view(sc, cam, p)
            if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0:
                print(f"  RIG {fr}: {ob.name} scr=({v.x:.2f},{1 - v.y:.2f}) d={v.z:.1f} "
                      f"chest=({p.x:.2f},{p.y:.2f},{p.z:.2f}) root_z={ob.matrix_world.translation.z:.2f}")
    fp = os.path.join(OUT, name, f"cc_{fr:04d}.png")
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    files.append(fp)
print("FILES", *files)
print("CC DONE", name)
