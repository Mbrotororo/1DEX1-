"""Проверка «физики касаний»: не уходят ли ноги, руки, голова в блоки и землю.

Запуск (из папки blender):
    blender -b --factory-startup -P check_contacts.py -- s2_060 [s2_070 ...] [--step 1]

Мир фильма — блоки (blocks.World) и рельеф (terrain), поэтому проверка точная:
каждая вершина персонажа на каждом кадре проверяется по сетке блоков — не
внутри ли она твёрдого блока (куб, полублок, ступенька, стекло) или земли.
Глубина = кратчайший путь наружу по осям. Трава, цветы, факелы, фонари,
вода, двери и отдельные предметы (меч, фонарь в руке, частицы) не мешают.
Печатает итог по каждой части тела: глубину, блок и кадры.

Вторая проверка — оружие и предметы (всё из items: меч, топор, лук, щит) против
тел ВСЕХ персонажей, своего и чужих: части тела — коробки, как хитбоксы в игре
(голова, туловище, руки, ноги по костям), точка предмета внутри коробки глубже
ITEM_TOL — пересечение. Не считается только кулак, который держит предмет.
Строки «ITEM shot: предмет → риг часть до N см (кадр f) кадры …».

Третья — «в кулаке»: у предмета в руке (items.hold) рукоять на каждом кадре
должна быть там, куда её вложили (центр кисти), а не висеть рядом с рукой.
Строки «GRIP shot: предмет не в кулаке до N см (кадр f) кадры …».
"""

import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TOL = 0.03          # м: 1,5 см второго слоя скина + запас
MAXD = 0.6          # дальше не ищем выход из блока
ITEM_TOL = 0.035    # м: второй слой скина (0,5 px) + полсантиметра
GRIP_TOL = 0.03     # м: рукоять дальше от своего места в кулаке — «левитирует»
PARTS = ("leg_lo.R", "leg_lo.L", "leg_up.R", "leg_up.L", "arm_lo.R", "arm_lo.L",
         "arm_up.R", "arm_up.L", "head", "chest", "hips")


ITEMS_ONLY = False


def _args():
    global ITEMS_ONLY
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    step, shots = 1, []
    i = 0
    while i < len(argv):
        if argv[i] == "--items":
            ITEMS_ONLY = True
            i += 1
            continue
        if argv[i] == "--step":
            step = int(argv[i + 1])
            i += 2
            continue
        shots.append(argv[i])
        i += 1
    return shots, step


def _rig_of(ob):
    p = ob.parent
    while p is not None:
        if p.type == "ARMATURE":
            return p
        p = p.parent
    return None


def _groups(me_ob):
    """Индексы вершин каждой части (по наибольшему весу)."""
    idx = {}
    names = {g.index: g.name for g in me_ob.vertex_groups}
    for v in me_ob.data.vertices:
        if not v.groups:
            continue
        g = max(v.groups, key=lambda g: g.weight)
        n = names.get(g.group)
        if n in PARTS:
            idx.setdefault(n, []).append(v.index)
    return {k: np.array(v) for k, v in idx.items()}


from mcfilm.solid import Solid  # noqa: E402  (перенесён в mcfilm)


def _is_item(ob):
    return ob.type == "MESH" and any(
        m is not None and m.name.startswith("item_") for m in ob.data.materials)


class ItemCheck:
    """Предметы против коробок частей тела всех персонажей (в осях кости)."""

    def __init__(self, bodies):
        self.items = []
        for ob in bpy.data.objects:
            if not _is_item(ob):
                continue
            n = len(ob.data.vertices)
            co = np.empty(n * 3, dtype=np.float64)
            ob.data.vertices.foreach_get("co", co)
            co = np.unique(np.round(co.reshape(n, 3), 4), axis=0)
            co = np.hstack([co, np.ones((len(co), 1))])
            skip = set()
            pb = ob.parent_bone if ob.parent_type == "BONE" else ""
            if pb.startswith("hand."):
                skip.add((ob.parent.name, "arm_lo." + pb.split(".")[1]))
            elif pb and pb not in ("chest", "hips"):
                skip.add((ob.parent.name, pb))
            for t in ob.get("grip_skip", []):         # рука, что бросает/ловит
                skip.add(tuple(str(t).split(":")))
            self.items.append((ob, co, skip))
        # предметы в кулаке: (предмет, риг, кость, где рукоять в осях кисти)
        self.grips = []
        for ob, _co, _skip in self.items:
            if ob.parent_type == "BONE" and ob.parent_bone.startswith("hand.") \
                    and ob.parent is not None and ob.parent.type == "ARMATURE":
                ref = np.array(list(ob.get("grip_off", (0.0, 0.0, 0.0))) + [1.0])
                self.grips.append((ob, ob.parent, ob.parent_bone, ref))
        self.boxes = []       # (риг, меш, {часть: (min, max) в осях кости покоя})
        for me_ob, rig, groups in bodies:
            vco = np.empty(len(me_ob.data.vertices) * 3)
            me_ob.data.vertices.foreach_get("co", vco)
            vco = vco.reshape(-1, 3)
            # меш в осях арматуры: matrix_parent_inverse @ matrix_basis
            m = np.array(me_ob.matrix_parent_inverse) @ np.array(me_ob.matrix_basis)
            va = vco @ m[:3, :3].T + m[:3, 3]
            parts = {}
            for part, ids in groups.items():
                bl = np.linalg.inv(np.array(rig.data.bones[part].matrix_local))
                q = va[ids] @ bl[:3, :3].T + bl[:3, 3]
                parts[part] = (q.min(axis=0), q.max(axis=0))
            self.boxes.append((rig, me_ob, parts))

    def grip_frame(self, f, worst):
        """Рукоять на своём месте в кулаке (мир, м)."""
        for ob, rig, bone, ref in self.grips:
            if ob.hide_render or ob.hide_get() or rig.hide_render:
                continue
            want = np.array(rig.matrix_world) @ np.array(rig.pose.bones[bone].matrix) @ ref
            d = float(np.linalg.norm(np.array(ob.matrix_world)[:3, 3] - want[:3]))
            if d <= GRIP_TOL:
                continue
            rec = worst.setdefault(ob.name, [0.0, f, []])
            rec[2].append(f)
            if d > rec[0]:
                rec[0], rec[1] = d, f

    def frame(self, f, worst):
        for ob, co, skip in self.items:
            if ob.hide_render or ob.hide_get():
                continue
            mw = np.array(ob.matrix_world)
            pw = co @ mw.T                                       # (N, 4) мир
            cen = pw[:, :3].mean(axis=0)
            rad = np.linalg.norm(pw[:, :3] - cen, axis=1).max()
            for rig, me_ob, parts in self.boxes:
                if rig.hide_render or me_ob.hide_render:
                    continue
                rw = np.array(rig.matrix_world)
                if np.linalg.norm(rw[:3, 3] + rw[:3, 2] * 1.0 - cen) > rad + 1.6:
                    continue
                pa = pw @ np.linalg.inv(rw).T                     # в осях арматуры
                for part, (lo, hi) in parts.items():
                    if (rig.name, part) in skip:
                        continue
                    pbm = np.array(rig.pose.bones[part].matrix)
                    q = (pa @ np.linalg.inv(pbm).T)[:, :3]
                    inside = np.all((q > lo) & (q < hi), axis=1)
                    if not inside.any():
                        continue
                    qi = q[inside]
                    d = np.minimum(qi - lo, hi - qi).min(axis=1).max()
                    if d <= ITEM_TOL:
                        continue
                    key = (ob.name, rig.name, part)
                    rec = worst.setdefault(key, [0.0, f, []])
                    rec[2].append(f)
                    if d > rec[0]:
                        rec[0], rec[1] = d, f


def check(shot, step=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from mcfilm import blocks, terrain
    blocks.BUILT.clear()
    terrain.BUILT.clear()
    mod = importlib.import_module(f"shots.{shot}")
    info = mod.build() or {}
    sc = bpy.context.scene
    f0, f1 = info.get("frames", (sc.frame_start, sc.frame_end))
    from mcfilm import grip
    grip.settle((f0, f1))
    solid = Solid()

    bodies = []
    for ob in bpy.data.objects:
        if ob.type == "MESH" and _rig_of(ob) is not None and ob.vertex_groups:
            g = _groups(ob)
            if g:
                bodies.append((ob, _rig_of(ob), g))

    items = ItemCheck(bodies)
    gworst = {}   # предмет -> [насколько рукоять вне кулака, кадр, кадры]
    iworst = {}   # (предмет, риг, часть) -> [глубина, кадр, кадры]
    worst = {}    # (персонаж, часть) -> [глубина, кадр, список кадров, что]
    if ITEMS_ONLY:
        # только кости и предметы: ткань и частицы на время проверки выключены
        with grip.light_eval():
            for f in range(f0, f1 + 1, step):
                sc.frame_set(f)
                items.frame(f, iworst)
                items.grip_frame(f, gworst)
        return worst, iworst, gworst
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        items.frame(f, iworst)
        items.grip_frame(f, gworst)
        dg = bpy.context.evaluated_depsgraph_get()
        for ob, rig, groups in bodies:
            if ob.hide_render or rig.hide_render:
                continue
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            n = len(me.vertices)
            co = np.empty(n * 3, dtype=np.float32)
            me.vertices.foreach_get("co", co)
            ev.to_mesh_clear()
            co = co.reshape(n, 3)
            mw = np.array(ev.matrix_world)
            w = co @ mw[:3, :3].T + mw[:3, 3]
            for part, ids in groups.items():
                ids = ids[ids < n]
                pen, what = 0.0, None
                for j in ids:
                    x, y, z = (float(c) for c in w[j])
                    hit = solid.at(x, y, z)
                    if hit is None:
                        continue
                    dd = solid.depth(x, y, z)
                    if dd > pen:
                        pen, what = dd, hit
                if pen > TOL:
                    key = (rig.name, part)
                    rec = worst.setdefault(key, [0.0, f, [], None])
                    rec[2].append(f)
                    if pen > rec[0]:
                        rec[0], rec[1], rec[3] = pen, f, what
    return worst, iworst, gworst


def _ranges(fr):
    out, a, b = [], fr[0], fr[0]
    for f in fr[1:]:
        if f <= b + 2:
            b = f
            continue
        out.append(f"{a}-{b}" if a != b else f"{a}")
        a = b = f
    out.append(f"{a}-{b}" if a != b else f"{a}")
    return ",".join(out)


def main():
    shots, step = _args()
    for shot in shots:
        worst, iworst, gworst = check(shot, step)
        if not gworst:
            print(f"GRIP {shot}: OK", flush=True)
        for it, (d, fw, frames) in sorted(gworst.items(), key=lambda kv: -kv[1][0]):
            print(f"GRIP {shot}: {it:16s} не в кулаке до {d * 100:5.1f} см "
                  f"(кадр {fw}) кадры {_ranges(frames)}", flush=True)
        if not iworst:
            print(f"ITEM {shot}: OK", flush=True)
        for (it, rig, part), (pen, fw, frames) in sorted(iworst.items(),
                                                         key=lambda kv: -kv[1][0]):
            print(f"ITEM {shot}: {it:16s} → {rig:16s} {part:9s} до {pen * 100:5.1f} см "
                  f"(кадр {fw}) кадры {_ranges(frames)}", flush=True)
        if ITEMS_ONLY:
            continue
        if not worst:
            print(f"CONTACT {shot}: OK", flush=True)
            continue
        for (rig, part), (pen, fw, frames, what) in sorted(worst.items(),
                                                           key=lambda kv: -kv[1][0]):
            print(f"CONTACT {shot}: {rig:16s} {part:9s} до {pen * 100:5.1f} см "
                  f"(кадр {fw}, в «{what}») кадры {_ranges(frames)}", flush=True)


if __name__ == "__main__":
    main()
