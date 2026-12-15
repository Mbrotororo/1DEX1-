"""Твёрдость мира фильма: блоки всех построенных миров (blocks.BUILT) и рельеф
(terrain.BUILT). Нужна проверке касаний (check_contacts.py) и физике частиц
(кровь, обломки): куда упадёт, где лежит, где поверхность.
"""

import math

MAXD = 0.6          # дальше не ищем выход из блока


class Solid:
    """Твёрдое ли место (x, y, z): блоки всех построенных миров и рельеф."""

    def __init__(self):
        from . import blocks, terrain
        self.B = blocks
        self.worlds = []
        for w, ob in blocks.BUILT:
            mw = ob.matrix_world
            moved = (mw.translation.length > 1e-6 or
                     abs(mw.to_3x3().determinant() - 1.0) > 1e-6 or
                     any(abs(mw[i][j] - (1.0 if i == j else 0.0)) > 1e-6
                         for i in range(3) for j in range(3)))
            self.worlds.append((w.blocks, mw.inverted() if moved else None, ob.name))
        self.terr = [(H, x0, y0, cell, hole, ob.name)
                     for H, x0, y0, cell, ob, hole in terrain.BUILT]

    def at(self, x, y, z):
        """Имя твёрдого тела в точке или None."""
        import math
        B = self.B
        for blocks_, inv, nm in self.worlds:
            if inv is not None:
                from mathutils import Vector
                q = inv @ Vector((x, y, z))
                qx, qy, qz = q
            else:
                qx, qy, qz = x, y, z
            bx, by, bz = math.floor(qx), math.floor(qy), math.floor(qz)
            b = blocks_.get((bx, by, bz))
            if b is None:
                continue
            name, meta = b
            d = B.DEFS[name]
            k = d["kind"]
            fx, fy, fz = qx - bx, qy - by, qz - bz
            if k == "cube":
                if name.endswith("_leaves") or name.endswith("_door"):
                    continue
                return f"{nm}:{name}"
            if k == "slab":
                if (fz >= 0.5) if meta == "top" else (fz < 0.5):
                    return f"{nm}:{name}"
                continue
            if k == "stairs":
                meta = meta or "s"
                top = meta.endswith("_top")
                if (fz >= 0.5) if top else (fz < 0.5):
                    return f"{nm}:{name}"
                dx, dy = B.STAIR_DIR[meta[0]]
                okx = (fx >= 0.5) if dx > 0 else (fx < 0.5) if dx < 0 else True
                oky = (fy >= 0.5) if dy > 0 else (fy < 0.5) if dy < 0 else True
                if okx and oky:
                    return f"{nm}:{name}"
                continue
            if k == "pane":
                c = fy if (meta or "x") == "x" else fx
                if 7.5 / 16 <= c <= 8.5 / 16:
                    return f"{nm}:{name}"
                continue
        for H, x0, y0, cell, hole, nm in self.terr:
            i = math.floor((x - x0) / cell)
            j = math.floor((y - y0) / cell)
            if not (0 <= j < H.shape[0] and 0 <= i < H.shape[1]):
                continue
            if hole is not None and hole[j, i]:
                continue
            if z < H[j, i] + 1:
                return f"{nm}"
        return None

    def depth(self, x, y, z):
        """Кратчайший путь наружу по шести осям (м)."""
        best = MAXD
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            t = 0.01
            while t < best:
                if self.at(x + dx * t, y + dy * t, z + dz * t) is None:
                    best = t
                    break
                t += 0.01
        return best

    def surface_below(self, x, y, z, max_drop=60.0, step=0.05):
        """Высота поверхности под точкой (или None): первая твёрдая сверху вниз."""
        zz = z
        while zz > z - max_drop:
            if self.at(x, y, zz) is not None:
                # уточнить верх
                lo, hi = zz, zz + step
                for _ in range(8):
                    mid = (lo + hi) / 2
                    if self.at(x, y, mid) is not None:
                        lo = mid
                    else:
                        hi = mid
                return hi
            zz -= step
        return None
