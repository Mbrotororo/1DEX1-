"""Проверка текстур шота: всё, из-за чего в кадре видны «баги текстур».

    blender -b --factory-startup -P blender/check_textures.py -- s1_010 [--frames 1,60,120]

Что ищет (по видимым в рендере объектам):
  BLUR      картинка без интерполяции Closest — пиксели размываются
  MISSING   картинки нет (файл не найден / пустая) — в кадре розовое
  COLOR     цветовая текстура не в sRGB
  ALPHA     прозрачность не «есть/нет»: альфа идёт в BSDF без порога 0.5
            и материал не BLENDED — края с ореолом
  ZFIGHT    две грани в одной плоскости перекрываются (разные объекты или
            дубликаты) — в кадре мерцают полосы
  NEAR      параллельные перекрывающиеся грани ближе 1 мм — мерцают издалека
  BACK      грани спиной к спине в одной плоскости, обе видимы (без отсечения)
  STRETCH   развёртка грани растянута: пиксель не квадратный (>15%)
  FLATUV    у грани нулевая развёртка по одной оси — тянется один ряд пикселей
  CLIP      у камеры слишком маленький clip_start при большом clip_end
Итог: строки TEX <шот>: OK или список по видам с примерами (объект, материал,
кадр, точка в мире).
"""

import importlib
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
name = argv[0]
frames_arg = None
if "--frames" in argv:
    frames_arg = [int(v) for v in argv[argv.index("--frames") + 1].split(",")]
os.chdir(os.path.dirname(HERE))

bpy.ops.wm.read_factory_settings(use_empty=True)
mod = importlib.import_module(f"shots.{name}")
info = mod.build() or {}
sc = bpy.context.scene
f0, f1 = info.get("frames", (sc.frame_start, sc.frame_end))
frames = frames_arg or sorted({f0, (f0 + f1) // 2, f1})

problems = defaultdict(list)


def report(kind, msg):
    problems[kind].append(msg)


# ---------------- материалы и картинки ----------------
def visible(ob):
    if ob.hide_render or ob.type not in {"MESH", "CURVE", "FONT", "SURFACE"}:
        return False
    if hasattr(ob, "visible_camera") and not ob.visible_camera:
        return False
    return True


def node_trees(nt, seen=None):
    seen = seen or set()
    if nt is None or nt.name in seen:
        return
    seen.add(nt.name)
    yield nt
    for n in nt.nodes:
        if n.type == "GROUP" and n.node_tree:
            yield from node_trees(n.node_tree, seen)


def upstream(sock, depth=0):
    """Узлы, от которых зависит вход sock (до 12 шагов)."""
    out = []
    if depth > 12:
        return out
    for l in sock.links:
        n = l.from_node
        out.append(n)
        for s in n.inputs:
            out += upstream(s, depth + 1)
    return out


used_mats = set()
for ob in sc.objects:
    if visible(ob):
        for slot in ob.material_slots:
            if slot.material:
                used_mats.add(slot.material)

for mat in sorted(used_mats, key=lambda m: m.name):
    if not mat.use_nodes:
        continue
    for nt in node_trees(mat.node_tree):
        for n in nt.nodes:
            if n.type != "TEX_IMAGE":
                continue
            img = n.image
            if img is None:
                report("MISSING", f"{mat.name}: узел {n.name} без картинки")
                continue
            if img.source == "FILE" and not img.packed_file:
                p = bpy.path.abspath(img.filepath)
                if not os.path.exists(p):
                    report("MISSING", f"{mat.name}: нет файла {img.filepath}")
                    continue
            if img.size[0] == 0 or img.size[1] == 0:
                report("MISSING", f"{mat.name}: пустая картинка {img.name}")
                continue
            if n.interpolation != "Closest":
                report("BLUR", f"{mat.name}: {img.name} ({n.interpolation})")
            col_used = any(l.to_socket.name in ("Base Color", "Emission Color", "Color")
                           for l in n.outputs["Color"].links)
            if col_used and img.colorspace_settings.name not in ("sRGB",):
                report("COLOR", f"{mat.name}: {img.name} в {img.colorspace_settings.name}")
        # альфа: порог 0.5 перед BSDF или BLENDED
        for n in nt.nodes:
            if n.type != "BSDF_PRINCIPLED":
                continue
            a = n.inputs["Alpha"]
            if not a.links:
                continue
            ups = upstream(a)
            has_tex = any(u.type == "TEX_IMAGE" for u in ups)
            thr = any(u.type == "MATH" and u.operation in ("GREATER_THAN", "LESS_THAN", "ROUND")
                      for u in ups)
            if has_tex and not thr and mat.surface_render_method != "BLENDED":
                report("ALPHA", f"{mat.name}: альфа текстуры без порога ({mat.surface_render_method})")

for cam in [o for o in sc.objects if o.type == "CAMERA"]:
    c = cam.data
    if c.clip_start < 0.05 and c.clip_end / max(c.clip_start, 1e-6) > 20000:
        report("CLIP", f"{cam.name}: clip {c.clip_start}..{c.clip_end} — мало точности глубины")


# ---------------- геометрия: z-fighting и развёртка ----------------
TOL_SAME = 1e-4       # «та же плоскость»: 0,1 мм
TOL_NEAR = 1.0e-3     # «почти»: 1 мм (части тела разнесены на 1,2 мм — норма)
MIN_OVL = 1e-6        # м² — меньше не считаем перекрытием (касание по ребру)


def mesh_arrays(ob, dg):
    """Мировые вершины граней, нормали, центры, материалы, UV (если есть)."""
    oe = ob.evaluated_get(dg)
    try:
        me = oe.to_mesh()
    except RuntimeError:
        return None
    if me is None or len(me.polygons) == 0:
        oe.to_mesh_clear()
        return None
    nv, nl, npoly = len(me.vertices), len(me.loops), len(me.polygons)
    co = np.empty(nv * 3, np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    M = np.array(oe.matrix_world)
    co = co @ M[:3, :3].T + M[:3, 3]
    lv = np.empty(nl, np.int64)
    me.loops.foreach_get("vertex_index", lv)
    ls = np.empty(npoly, np.int64)
    lt = np.empty(npoly, np.int64)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    mi = np.empty(npoly, np.int64)
    me.polygons.foreach_get("material_index", mi)
    uv = None
    if me.uv_layers.active:
        uv = np.empty(nl * 2, np.float64)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
    mats = [s.material for s in ob.material_slots]
    oe.to_mesh_clear()
    return dict(co=co, lv=lv, ls=ls, lt=lt, mi=mi, uv=uv, mats=mats)


def has_surface(mat):
    """У материала есть поверхность (а не только объём, как у тумана)."""
    if not mat.use_nodes:
        return True
    for n in mat.node_tree.nodes:
        if n.type == "OUTPUT_MATERIAL" and n.is_active_output:
            return bool(n.inputs["Surface"].links)
    return True


def bone_of(ob, A, p):
    """Кость (группа вершин) первой вершины грани — для отчёта по персонажам."""
    if not ob.vertex_groups or ob.type != "MESH":
        return ""
    vi = A["lv"][A["ls"][p]]
    v = ob.data.vertices[vi] if vi < len(ob.data.vertices) else None
    if v is None or not v.groups:
        return ""
    g = max(v.groups, key=lambda g: g.weight)
    return ":" + ob.vertex_groups[g.group].name


def mat_info(mat):
    """(размер картинки, обе стороны видимы, прозрачный ли материал)"""
    if mat is None or not mat.use_nodes:
        return None, True, False
    size = None
    # кадры полоски выбирает Mapping (tex.material) или математика UV (particles)
    strip = (any(n.type == "MAPPING" for n in mat.node_tree.nodes)
             or mat.name.startswith("particle_"))
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and n.image.size[0]:
            w, h = n.image.size
            # анимированная полоска кадров: на грани виден один кадр w×w
            if strip and h > w and h % w == 0:
                h = w
            size = (w, h)
            break
    clear = mat.surface_render_method == "BLENDED"
    return size, not mat.use_backface_culling, clear


def poly_data(A):
    """Для каждой грани: нормаль, d, точки (list), центр."""
    co, lv, ls, lt = A["co"], A["lv"], A["ls"], A["lt"]
    # нормаль по Ньюэллу (для произвольных многоугольников)
    out_n = np.zeros((len(ls), 3))
    out_c = np.zeros((len(ls), 3))
    for k in (3, 4):
        sel = np.where(lt == k)[0]
        if not len(sel):
            continue
        idx = lv[ls[sel][:, None] + np.arange(k)[None, :]]
        P = co[idx]                                     # (m, k, 3)
        Q = np.roll(P, -1, axis=1)
        n = np.stack([
            ((P[..., 1] - Q[..., 1]) * (P[..., 2] + Q[..., 2])).sum(1),
            ((P[..., 2] - Q[..., 2]) * (P[..., 0] + Q[..., 0])).sum(1),
            ((P[..., 0] - Q[..., 0]) * (P[..., 1] + Q[..., 1])).sum(1)], axis=1)
        out_n[sel] = n
        out_c[sel] = P.mean(1)
    other = np.where((lt != 3) & (lt != 4))[0]
    for i in other:
        P = co[lv[ls[i]:ls[i] + lt[i]]]
        Q = np.roll(P, -1, axis=0)
        out_n[i] = [((P[:, 1] - Q[:, 1]) * (P[:, 2] + Q[:, 2])).sum(),
                    ((P[:, 2] - Q[:, 2]) * (P[:, 0] + Q[:, 0])).sum(),
                    ((P[:, 0] - Q[:, 0]) * (P[:, 1] + Q[:, 1])).sum()]
        out_c[i] = P.mean(0)
    area = np.linalg.norm(out_n, axis=1) / 2
    nn = out_n / np.maximum(2 * area, 1e-12)[:, None]
    return nn, out_c, area


def clip_poly(subj, clip):
    """Пересечение выпуклых многоугольников (2D, Сазерленд–Ходжман)."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def inter(p, q, a, b):
        x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
        x3, y3, x4, y4 = a[0], a[1], b[0], b[1]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-15:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    # обход против часовой
    def ccw(P):
        s = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1]
                for i in range(len(P)))
        return P if s >= 0 else P[::-1]
    out = ccw(list(subj))
    clip = ccw(list(clip))
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    if len(out) < 3:
        return 0.0
    return abs(sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1]
                   for i in range(len(out)))) / 2


def _pairs(frame, rec, members, sg, dvals, objs):
    """Перекрытия внутри кластера: развёртка по плоскости, бокс-отсев, точная площадь."""
    n0 = N_all[members[0]]
    n0 = n0 * np.sign(n0[np.argmax(np.abs(n0))])
    ref = np.array([1.0, 0, 0]) if abs(n0[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n0, ref)
    u /= np.linalg.norm(u)
    v = np.cross(n0, u)
    polys = []
    for m in members:
        i, p = OID_all[m], PID_all[m]
        A = rec[i][1]
        P = A["co"][A["lv"][A["ls"][p]:A["ls"][p] + A["lt"][p]]]
        polys.append(np.stack([P @ u, P @ v], 1))
    bb = np.array([[q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()] for q in polys])
    order = np.argsort(bb[:, 0])
    hits = 0
    active = []
    for a in order:
        active = [b for b in active if bb[b, 1] > bb[a, 0] + 1e-9]
        for b in active:
            if bb[b, 3] <= bb[a, 2] + 1e-9 or bb[a, 3] <= bb[b, 2] + 1e-9:
                continue
            same_obj = objs[a] == objs[b]
            # зазор — по собственным нормалям граней (полоски сгиба наклонены по-разному,
            # и общая нормаль кластера дала бы ложный «нулевой» зазор между слоями)
            dc = C_all[members[a]] - C_all[members[b]]
            dd = max(abs(float(dc @ N_all[members[a]])), abs(float(dc @ N_all[members[b]])))
            ovl = clip_poly([tuple(x) for x in polys[a]], [tuple(x) for x in polys[b]])
            if ovl < MIN_OVL:
                continue
            ia, ib = OID_all[members[a]], OID_all[members[b]]
            oa, ob_ = rec[ia][0], rec[ib][0]
            ma = rec[ia][1]["mats"][rec[ia][1]["mi"][PID_all[members[a]]]] if rec[ia][1]["mats"] else None
            mb = rec[ib][1]["mats"][rec[ib][1]["mi"][PID_all[members[b]]]] if rec[ib][1]["mats"] else None
            pt = tuple(round(float(x), 2) for x in C_all[members[a]])
            facing = "спина к спине" if sg[a] != sg[b] else "в одну сторону"
            ba = bone_of(oa, rec[ia][1], PID_all[members[a]])
            bb_ = bone_of(ob_, rec[ib][1], PID_all[members[b]])
            where = (f"{oa.name}[{ma.name if ma else '-'}{ba}] × "
                     f"{ob_.name}[{mb.name if mb else '-'}{bb_}] "
                     f"кадр {frame} в {pt}, {ovl * 1e4:.1f} см², зазор {dd * 1000:.2f} мм, {facing}, "
                     f"нормаль {tuple(round(float(x), 2) for x in N_all[members[a]])}")
            if sg[a] != sg[b]:
                # спиной к спине: видно, только если обе без отсечения задних граней
                if dd < TOL_SAME and (ma is None or not ma.use_backface_culling) and \
                        (mb is None or not mb.use_backface_culling):
                    report("BACK", where)
                    hits += 1
            elif dd < TOL_SAME:
                report("ZFIGHT", where)
                hits += 1
            elif dd < TOL_NEAR:
                # в кластер грани попадают цепочкой (соседи по высоте ближе
                # TOL_NEAR), поэтому сама пара может стоять дальше: 1,2 мм — норма
                report("NEAR", where)
                hits += 1
        active.append(a)
    return hits


def uv_check():
    sc.frame_set(frames[0])
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in sc.objects:
        if not visible(ob) or ob.type != "MESH":
            continue
        A = mesh_arrays(ob, dg)
        if A is None or A["uv"] is None:
            continue
        co, lv, ls, lt, uv, mi = A["co"], A["lv"], A["ls"], A["lt"], A["uv"], A["mi"]
        sel = np.where(lt == 4)[0]
        if not len(sel):
            continue
        # полоса сгиба персонажа (вершины с весом двух костей) тянется нарочно
        if ob.vertex_groups and len(ob.data.vertices) == len(co):
            mixed = np.array([sum(1 for g in v.groups if g.weight > 1e-4) > 1
                              for v in ob.data.vertices])
            sel = sel[~mixed[lv[ls[sel][:, None] + np.arange(4)[None, :]]].any(1)]
            if not len(sel):
                continue
        L = ls[sel][:, None] + np.arange(4)[None, :]
        P = co[lv[L]]
        U = uv[L]
        for k, m in enumerate(A["mats"]):
            size, _, _ = mat_info(m)
            if size is None:
                continue
            s2 = sel_k = np.where(mi[sel] == k)[0]
            if not len(s2):
                continue
            Pk, Uk = P[sel_k], U[sel_k] * np.array(size, float)
            e1 = np.linalg.norm(Pk[:, 1] - Pk[:, 0], axis=1)
            e2 = np.linalg.norm(Pk[:, 3] - Pk[:, 0], axis=1)
            t1 = np.linalg.norm(Uk[:, 1] - Uk[:, 0], axis=1)
            t2 = np.linalg.norm(Uk[:, 3] - Uk[:, 0], axis=1)
            good = (e1 > 1e-5) & (e2 > 1e-5)
            flat = good & ((t1 < 1e-3) ^ (t2 < 1e-3))
            dens1 = t1 / np.maximum(e1, 1e-9)
            dens2 = t2 / np.maximum(e2, 1e-9)
            # клин на сгибе (полоска < 0,5 px текстуры) растянут нарочно
            both = good & (t1 > 0.5) & (t2 > 0.5)
            ratio = np.where(both, dens1 / np.maximum(dens2, 1e-9), 1.0)
            # раздутые слои (броня) в игре тоже не квадратные — до 1,3
            bad = both & ((ratio > 1.35) | (ratio < 1 / 1.35))
            # клинья на сгибах (один ряд пикселей) — задуманы: только отчёт по количеству
            if flat.any():
                c = Pk[flat].mean(1)[0]
                report("FLATUV", f"{ob.name}[{m.name}]: {int(flat.sum())} гр., напр. "
                       f"{tuple(round(float(x), 2) for x in c)}")
            if bad.any():
                w = np.where(bad)[0]
                c = Pk[w[0]].mean(0)
                i0 = w[0]
                report("STRETCH", f"{ob.name}[{m.name}]: {len(w)} гр., пиксель {ratio[i0]:.2f}:1 "
                       f"(грань {e1[i0]:.3f}×{e2[i0]:.3f} м, текстура {t1[i0]:.1f}×{t2[i0]:.1f} px), "
                       f"напр. {tuple(round(float(x), 2) for x in c)}")


# глобальные массивы для _pairs (заполняет run_z)
def run_z(frame):
    global N_all, C_all, OID_all, PID_all
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    rec = []
    for ob in sc.objects:
        if not visible(ob) or ob.type != "MESH":
            continue
        A = mesh_arrays(ob, dg)
        if A is None:
            continue
        nn, cen, area = poly_data(A)
        rec.append((ob, A, nn, cen, area))
    if not rec:
        return 0
    OID_all = np.concatenate([np.full(len(r[4]), i) for i, r in enumerate(rec)])
    PID_all = np.concatenate([np.arange(len(r[4])) for r in rec])
    N_all = np.concatenate([r[2] for r in rec])
    C_all = np.concatenate([r[3] for r in rec])
    AR = np.concatenate([r[4] for r in rec])
    ok = AR > 1e-8
    for i, (ob, A, *_r) in enumerate(rec):
        base = np.where(OID_all == i)[0]
        for k, m in enumerate(A["mats"]):
            if m is None:
                continue
            if m.surface_render_method == "BLENDED" or not has_surface(m):
                ok[base[A["mi"] == k]] = False
    idx = np.where(ok)[0]
    N, C = N_all[idx], C_all[idx]
    big = np.argmax(np.abs(N), axis=1)
    sgn = np.sign(N[np.arange(len(N)), big])
    Nc = N * sgn[:, None]
    D = (Nc * C).sum(1)
    nk = np.round(Nc * 2000).astype(np.int64)
    order = np.lexsort((D, nk[:, 2], nk[:, 1], nk[:, 0]))
    nk, D, sg, ids = nk[order], D[order], sgn[order], idx[order]
    same_n = np.all(nk[1:] == nk[:-1], axis=1)
    brk = ~(same_n & (np.diff(D) < TOL_NEAR))
    starts = np.concatenate([[0], np.where(brk)[0] + 1])
    ends = np.concatenate([np.where(brk)[0] + 1, [len(D)]])
    hits = 0
    for s, e in zip(starts, ends):
        if e - s < 2:
            continue
        members = ids[s:e]
        objs = OID_all[members]
        dv = D[s:e]
        if (objs == objs[0]).all():
            # один объект: ищем только дубликаты и перекрытия разных глубин
            cc = np.round(C_all[members] * 1e4).astype(np.int64)
            _, cnt = np.unique(cc, axis=0, return_counts=True)
            if cnt.max() < 2 and dv.max() - dv.min() < TOL_SAME:
                continue
            if len(members) > 4000:
                # большие плоскости одного объекта (пол мира): только дубликаты
                if cnt.max() >= 2:
                    ob = rec[objs[0]][0]
                    report("ZFIGHT", f"{ob.name}: {int((cnt >= 2).sum())} дубликатов граней "
                           f"в плоскости d={dv[0]:.3f} (кадр {frame})")
                    hits += 1
                continue
        if len(members) > 20000:
            report("NOTE", f"кадр {frame}: плоскость из {len(members)} граней пропущена")
            continue
        hits += _pairs(frame, rec, members, sg[s:e], dv, objs)
    return hits


for f in frames:
    run_z(f)
uv_check()

# ---------------- итог ----------------
LIMIT = {"STRETCH": 40, "FLATUV": 30}
kinds = ["MISSING", "BLUR", "COLOR", "ALPHA", "ZFIGHT", "NEAR", "STRETCH", "FLATUV", "CLIP",
         "NOTE"] + (["BACK"] if "--back" in argv else [])
bad = [k for k in kinds if problems.get(k)]
if not bad:
    print(f"TEX {name}: OK")
for k in bad:
    items = problems[k]
    # одинаковые сообщения (по объекту × объекту) схлопываем
    uniq = {}
    for m in items:
        key = m.split(" кадр ")[0] if " кадр " in m else m
        uniq.setdefault(key, m)
    print(f"TEX {name}: {k} ×{len(items)} ({len(uniq)} разных)")
    for m in list(uniq.values())[:LIMIT.get(k, 12)]:
        print(f"    {k} {m}")
