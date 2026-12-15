"""Замок Ордена на вершине горы: стены, башни, ворота, зал, башня яйца.

Всё из настоящих блоков Minecraft. Каждая деталь — отдельная функция, её
можно вызвать и для других построек.

    w = blocks.World()
    castle.build_castle(w, z0=70, rng=random.Random(7))
"""

import math

# ---------------------------------------------------------------------------
# Смеси блоков (чтобы стены не были «плоскими»)
# ---------------------------------------------------------------------------


def stone_mix(rng):
    r = rng.random()
    if r < 0.66:
        return "stone_bricks"
    if r < 0.78:
        return "cracked_stone_bricks"
    if r < 0.90:
        return "mossy_stone_bricks"
    if r < 0.95:
        return "cobblestone"
    return "andesite"


def base_mix(rng):
    r = rng.random()
    return "mossy_cobblestone" if r < 0.35 else ("cobblestone" if r < 0.75 else "andesite")


def roof_mix(rng):
    return "deepslate_tiles"


def _towards(dx, dy):
    """Сторона ступеньки, где высокая часть: к центру (dx, dy — от центра наружу)."""
    if abs(dx) >= abs(dy):
        return "w" if dx > 0 else "e"
    return "s" if dy > 0 else "n"


# ---------------------------------------------------------------------------
# Стены
# ---------------------------------------------------------------------------

def wall(w, a, b, z0, h, rng, *, thick=3, outward=(0, -1), slits=True, buttress=True):
    """Прямая стена между a=(x0, y0) и b=(x1, y1) (по X или по Y).

    outward — куда смотрит наружная сторона (для зубцов, контрфорсов, бойниц).
    """
    (x0, y0), (x1, y1) = a, b
    ox, oy = outward
    horiz = y0 == y1
    if horiz:
        xs, xe = sorted((x0, x1))
        yo = y0                       # наружный ряд
        yi = y0 - oy * (thick - 1)    # внутренний ряд
        ya, yb = sorted((yo, yi))
        w.fill((xs, ya, z0), (xe, yb, z0 + h - 1), lambda *_: stone_mix(rng))
        w.fill((xs, yo + oy, z0), (xe, yo + oy, z0 + 1), lambda *_: base_mix(rng))  # цоколь
        for x in range(xs, xe + 1):
            if (x - xs) % 2 == 0:
                w.set((x, yo, z0 + h), stone_mix(rng))                   # зубцы
                w.set((x, yo, z0 + h + 1), "stone_brick_slab")
            if (x - xs) % 9 == 4 and buttress and xs + 2 < x < xe - 2:
                for z in range(z0, z0 + h - 3):
                    w.set((x, yo + oy, z), "polished_andesite" if z < z0 + 2 else "stone_bricks")
                w.set((x, yo + oy, z0 + h - 3), "stone_brick_stairs", "n" if oy < 0 else "s")
            if slits and (x - xs) % 6 == 3 and xs + 1 < x < xe - 1:
                w.set((x, yo, z0 + h - 4), None)
                w.set((x, yo, z0 + h - 5), None)
            if (x - xs) % 8 == 0:
                w.set((x, yi, z0 + h), "lantern")
    else:
        ys, ye = sorted((y0, y1))
        xo = x0
        xi = x0 - ox * (thick - 1)
        xa, xb = sorted((xo, xi))
        w.fill((xa, ys, z0), (xb, ye, z0 + h - 1), lambda *_: stone_mix(rng))
        w.fill((xo + ox, ys, z0), (xo + ox, ye, z0 + 1), lambda *_: base_mix(rng))
        for y in range(ys, ye + 1):
            if (y - ys) % 2 == 0:
                w.set((xo, y, z0 + h), stone_mix(rng))
                w.set((xo, y, z0 + h + 1), "stone_brick_slab")
            if (y - ys) % 9 == 4 and buttress and ys + 2 < y < ye - 2:
                for z in range(z0, z0 + h - 3):
                    w.set((xo + ox, y, z), "polished_andesite" if z < z0 + 2 else "stone_bricks")
                w.set((xo + ox, y, z0 + h - 3), "stone_brick_stairs", "e" if ox < 0 else "w")
            if slits and (y - ys) % 6 == 3 and ys + 1 < y < ye - 1:
                w.set((xo, y, z0 + h - 4), None)
                w.set((xo, y, z0 + h - 5), None)
            if (y - ys) % 8 == 0:
                w.set((xi, y, z0 + h), "lantern")


# ---------------------------------------------------------------------------
# Башни
# ---------------------------------------------------------------------------

def cone_roof(w, cx, cy, r, z, rng, *, mat="deepslate_tile", spire=True, flag="red_wool"):
    """Конусная крыша из ступенек со свесом и шпилем."""
    k = 0
    rad = r + 1.5
    while rad > 0.6:
        zz = z + k
        R = int(math.ceil(rad))
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                d = math.hypot(dx, dy)
                if d <= rad:
                    if d > rad - 1.2:
                        w.set((cx + dx, cy + dy, zz), mat + "_stairs", _towards(dx, dy))
                    elif d > rad - 2.4:
                        w.set((cx + dx, cy + dy, zz), "deepslate_tiles")
        rad -= 0.62 if r > 4 else 0.75
        k += 1
    if spire:
        for j in range(4):
            w.set((cx, cy, z + k + j), "polished_blackstone_bricks" if j < 2 else "iron_chain")
        w.set((cx, cy, z + k + 4), "lantern")
        if flag:
            for j in range(3):
                for i in range(1, 4):
                    w.set((cx + i, cy, z + k + 1 + j), flag if j != 1 else "yellow_wool")
    return z + k


def round_tower(w, cx, cy, r, z0, h, rng, *, roof=True, windows=True, thick=2,
                crenel=True, machicolation=True, floors=True):
    """Круглая башня со стеной в 2 блока, окнами, навесным поясом и крышей.
    floors=False — без перекрытий (внутри своя лестница, см. keep_interior)."""
    R = r + 1
    for dx in range(-R, R + 1):
        for dy in range(-R, R + 1):
            d = math.hypot(dx, dy)
            if r - thick < d <= r:
                for z in range(z0, z0 + h):
                    w.set((cx + dx, cy + dy, z),
                          base_mix(rng) if z < z0 + 3 else stone_mix(rng))
            if d <= r - thick and floors:
                for zf in range(z0, z0 + h, 8):          # перекрытия этажей
                    w.set((cx + dx, cy + dy, zf), "spruce_planks")
    # навесной пояс (машикули): кольцо наружу на перевёрнутых ступеньках
    top = z0 + h
    if machicolation:
        for dx in range(-R - 1, R + 2):
            for dy in range(-R - 1, R + 2):
                d = math.hypot(dx, dy)
                if r < d <= r + 1.2:
                    w.set((cx + dx, cy + dy, top - 1), "stone_brick_stairs",
                          _towards(dx, dy) + "_top")
                    w.set((cx + dx, cy + dy, top), stone_mix(rng))
                    if crenel and (int(math.degrees(math.atan2(dy, dx)) // 15)) % 2 == 0:
                        w.set((cx + dx, cy + dy, top + 1), stone_mix(rng))
                elif d <= r:
                    w.set((cx + dx, cy + dy, top), "stone_bricks")
    # окна-бойницы по кругу
    if windows:
        for zz in range(z0 + 5, z0 + h - 3, 7):
            for ang in range(0, 360, 45):
                a = math.radians(ang + (zz % 2) * 22.5)
                x, y = cx + round(math.cos(a) * r), cy + round(math.sin(a) * r)
                for j in range(3):
                    w.set((x, y, zz + j), "glass_pane", "x" if abs(math.cos(a)) < 0.7 else "y")
    if roof:
        return cone_roof(w, cx, cy, r + (1 if machicolation else 0), top + 2, rng)
    return top


def square_tower(w, x0, y0, size, z0, h, rng, *, roof="pyramid"):
    """Квадратная башня: углы из полированного андезита, пояс, зубцы, крыша."""
    x1, y1 = x0 + size - 1, y0 + size - 1
    w.box((x0, y0, z0), (x1, y1, z0 + h - 1), lambda *_: stone_mix(rng), hollow=True)
    for (x, y) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        for z in range(z0, z0 + h):
            w.set((x, y, z), "polished_andesite" if z % 4 else "chiseled_stone_bricks")
    for zz in range(z0 + 4, z0 + h - 3, 6):     # окна
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        for j in range(2):
            w.set((mx, y0, zz + j), "glass_pane", "x")
            w.set((mx, y1, zz + j), "glass_pane", "x")
            w.set((x0, my, zz + j), "glass_pane", "y")
            w.set((x1, my, zz + j), "glass_pane", "y")
    top = z0 + h
    # навесной пояс
    for x in range(x0 - 1, x1 + 2):
        for y in range(y0 - 1, y1 + 2):
            edge = x in (x0 - 1, x1 + 1) or y in (y0 - 1, y1 + 1)
            if edge:
                dx = -1 if x == x0 - 1 else (1 if x == x1 + 1 else 0)
                dy = -1 if y == y0 - 1 else (1 if y == y1 + 1 else 0)
                w.set((x, y, top - 1), "stone_brick_stairs", _towards(dx, dy) + "_top")
                w.set((x, y, top), stone_mix(rng))
                if (x + y) % 2 == 0:
                    w.set((x, y, top + 1), stone_mix(rng))
            else:
                w.set((x, y, top), "stone_bricks")
    if roof == "pyramid":
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        half = size / 2 + 0.5
        k = 0
        while half > 0.3:
            for x in range(x0 - 1, x1 + 2):
                for y in range(y0 - 1, y1 + 2):
                    dx, dy = x - cx, y - cy
                    m = max(abs(dx), abs(dy))
                    if m <= half:
                        if m > half - 1:
                            w.set((x, y, top + 2 + k), "deepslate_tile_stairs", _towards(dx, dy))
                        else:
                            w.set((x, y, top + 2 + k), "deepslate_tiles")
            half -= 1
            k += 1
        w.set((int(cx), int(cy), top + 2 + k), "polished_blackstone_bricks")
        w.set((int(cx), int(cy), top + 3 + k), "lantern")
    return top


# ---------------------------------------------------------------------------
# Здания
# ---------------------------------------------------------------------------

def gable_roof(w, x0, y0, x1, y1, z, *, along="x", mat="deepslate_tile", fill="spruce_planks",
               rng=None):
    """Двускатная крыша со свесом 1 блок; конёк вдоль оси along."""
    if along == "x":
        span = y1 - y0 + 1
        k = 0
        while True:
            ya, yb = y0 - 1 + k, y1 + 1 - k
            if ya > yb:
                break
            for x in range(x0 - 1, x1 + 2):
                if ya == yb:
                    w.set((x, ya, z + k), mat + "_slab")
                else:
                    w.set((x, ya, z + k), mat + "_stairs", "n")
                    w.set((x, yb, z + k), mat + "_stairs", "s")
                    for y in range(ya + 1, yb):
                        if x in (x0 - 1, x1 + 1):
                            continue
                        if x in (x0, x1):
                            w.set((x, y, z + k), fill)       # фронтоны
            k += 1
        return z + k
    else:
        k = 0
        while True:
            xa, xb = x0 - 1 + k, x1 + 1 - k
            if xa > xb:
                break
            for y in range(y0 - 1, y1 + 2):
                if xa == xb:
                    w.set((xa, y, z + k), mat + "_slab")
                else:
                    w.set((xa, y, z + k), mat + "_stairs", "e")
                    w.set((xb, y, z + k), mat + "_stairs", "w")
                    for x in range(xa + 1, xb):
                        if y in (y0 - 1, y1 + 1):
                            continue
                        if y in (y0, y1):
                            w.set((x, y, z + k), fill)
            k += 1
        return z + k


def hall(w, x0, y0, x1, y1, z0, h, rng, *, along="x", walls=None, pillars="spruce_log",
         roof_mat="deepslate_tile", windows=True):
    """Каменное здание с деревянными колоннами, окнами и двускатной крышей."""
    wm = walls or (lambda *_: stone_mix(rng))
    w.box((x0, y0, z0), (x1, y1, z0 + h - 1), wm, hollow=True)
    step = 4
    for x in range(x0, x1 + 1, step):
        for y in (y0, y1):
            for z in range(z0, z0 + h):
                w.set((x, y, z), pillars)
    for y in range(y0, y1 + 1, step):
        for x in (x0, x1):
            for z in range(z0, z0 + h):
                w.set((x, y, z), pillars)
    for x in (x0, x1):
        for y in (y0, y1):
            for z in range(z0, z0 + h):
                w.set((x, y, z), "stone_bricks" if pillars == "spruce_log" else pillars)
    for z in (z0 + h - 1,):  # пояс из брёвен
        for x in range(x0, x1 + 1):
            w.set((x, y0, z), "spruce_log", "x")
            w.set((x, y1, z), "spruce_log", "x")
        for y in range(y0, y1 + 1):
            w.set((x0, y, z), "spruce_log", "y")
            w.set((x1, y, z), "spruce_log", "y")
    if windows:
        for x in range(x0 + 2, x1 - 1, step):
            for y in (y0, y1):
                for z in range(z0 + 2, z0 + h - 2):
                    w.set((x, y, z), "glass_pane", "x")
        for y in range(y0 + 2, y1 - 1, step):
            for x in (x0, x1):
                for z in range(z0 + 2, z0 + h - 2):
                    w.set((x, y, z), "glass_pane", "y")
    return gable_roof(w, x0, y0, x1, y1, z0 + h, along=along, mat=roof_mat, rng=rng)


def kitchen_interior(w, kx0, ky0, kx1, ky1, z0):
    """Кухня изнутри: пол на уровне двора, очаг под трубой, печи, стол, запасы.
    Окно раздачи x kx1-5..kx1-3 на южной стене: проём z0+1..z0+2 (низ на уровне
    пояса), подоконник — z0. Дверь x kx0+6 на южной стене. Окорока на крюках и еда
    на столах — предметы, их ставит sets.kitchen_props."""
    # пол: снимаем нижний ряд коробки, кладём доски на уровень земли двора
    w.fill((kx0 + 1, ky0 + 1, z0), (kx1 - 1, ky1 - 1, z0), None)
    for x in range(kx0 + 1, kx1):
        for y in range(ky0 + 1, ky1):
            w.set((x, y, z0 - 1), "spruce_planks")
    # окно раздачи: проём 3×2 без стекла, из него высовывается Шеф (s1_030, s1_150)
    w.clear((kx1 - 5, ky0, z0 + 1), (kx1 - 3, ky0, z0 + 2))
    for x in range(kx1 - 5, kx1 - 2):
        w.set((x, ky0, z0), "spruce_planks")                             # подоконник
    # дверь во двор
    dx = kx0 + 6
    w.clear((dx, ky0, z0), (dx, ky0, z0 + 1))
    # очаг у западной стены, дымоход к трубе
    hx, hy = kx0 + 1, ky0 + 2
    for dy in (-1, 1):
        for z in range(z0, z0 + 3):
            w.set((hx, hy + dy, z), "bricks")
    w.set((hx, hy, z0), "furnace_on", "e")
    w.set((hx, hy, z0 + 1), "smoker_on", "e")
    w.set((hx, hy, z0 + 2), "bricks")
    for z in range(z0 + 3, z0 + 6):
        w.set((hx, hy, z), "bricks")
        w.set((hx + 1, hy, z), "bricks")
    # северная стена: бочки, верстак, коптильня, печь, разделочный прилавок
    yn = ky1 - 1
    w.set((kx0 + 3, yn, z0), "barrel")
    w.set((kx0 + 4, yn, z0), "barrel")
    w.set((kx0 + 3, yn, z0 + 1), "barrel")
    w.set((kx0 + 6, yn, z0), "crafting_table")
    w.set((kx0 + 7, yn, z0), "smoker_on", "s")
    w.set((kx0 + 8, yn, z0), "furnace_on", "s")
    for x in range(kx0 + 9, kx0 + 12):
        w.set((x, yn, z0), "spruce_planks")
    w.set((kx1 - 1, yn, z0), "barrel")
    w.set((kx1 - 1, yn - 1, z0), "barrel")
    w.set((kx1 - 1, yn, z0 + 1), "barrel")
    # стол посередине (на нём еда — sets.kitchen_props)
    for x in range(kx0 + 5, kx0 + 8):
        w.set((x, ky0 + 6, z0), "spruce_slab", "top")
    # запасы в юго-восточном углу, рядом с окном раздачи
    w.set((kx1 - 1, ky0 + 1, z0), "pumpkin")
    w.set((kx1 - 1, ky0 + 2, z0), "melon")
    w.set((kx1 - 1, ky0 + 1, z0 + 1), "pumpkin")
    w.set((kx1 - 2, ky0 + 1, z0), "hay_block")
    # крюки для окороков (сами окорока — sets.kitchen_props, KITCHEN_HOOKS)
    for (x, y) in ((kx0 + 2, ky0 + 7), (kx0 + 3, ky0 + 8), (kx1 - 2, ky0 + 4)):
        w.set((x, y, z0 + 5), "iron_chain")
    # фонари на цепях с балки
    for (x, y) in ((kx0 + 6, ky0 + 4), (kx1 - 4, ky0 + 7)):
        w.set((x, y, z0 + 5), "iron_chain")
        w.set((x, y, z0 + 4), "lantern")


def chimney(w, x, y, z0, z1):
    for z in range(z0, z1):
        w.set((x, y, z), "bricks")
    w.set((x, y, z1), "bricks")


def oak_tree(w, x, y, z, rng):
    h = rng.randint(4, 6)
    for k in range(h):
        w.set((x, y, z + k), "oak_log")
    for dz in range(-2, 2):
        rad = 2 if dz < 0 else 1
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                if abs(dx) == rad and abs(dy) == rad and rng.random() < 0.6:
                    continue
                p = (x + dx, y + dy, z + h + dz)
                if w.get(p) is None:
                    w.set(p, "oak_leaves")


# ---------------------------------------------------------------------------
# Весь замок
# ---------------------------------------------------------------------------

# Габариты (в блоках) — пригодятся сценам: где ворота, где двор, где башня яйца
LAYOUT = dict(
    x0=-46, x1=46, y0=-36, y1=40,      # внешняя стена (наружные ряды)
    wall_h=15,
    gate=(0, -36),                      # центр ворот (южная стена)
    keep=(0, 22, 8),                    # башня яйца: центр и радиус
    keep_h=54,
    hall=(-36, 26, -12, 36),            # зал Ордена
    yard=(-20, -24, 20, 4),             # тренировочный двор
    woodshed=(26, -30, 36, -22),        # дровяной сарай
    kitchen=(24, 8, 38, 20),
    stables=(-40, -30, -28, -20),
)


# --- башня яйца изнутри -------------------------------------------------------
# Комната яйца: пол z0+40 (верх Z+41), потолок z0+48, внутренний радиус 6.
# Постамент в центре (обсидиан, верх Z+42), яйцо на нём. Четыре больших окна по
# диагоналям (подоконник — верх Z+42), четыре росписи по сторонам света на
# плоских участках стены (центр ± 5,5, ширина 7 блоков, известняк z Z+42..Z+45).
# Винтовая лестница: от двери на юге вверх против часовой стрелки, 16 ступеней
# на оборот, ступень i — блок z0+i (верх Z+i+1), полоса радиуса 4,2..6.
KEEP_ROOM_DZ = 41                   # верх пола комнаты над Z
KEEP_STEPS = 40                     # ступеней до пола комнаты
KEEP_STEP_DEG = 22.5                # угол на ступень (16 на оборот)
KEEP_STAIR_A0 = -90.0               # первая ступень — у двери (юг)
KEEP_WINDOWS = (45, 135, 225, 315)  # углы больших окон комнаты (0 — восток, 90 — север)


def keep_step_angle(i):
    """Угол (градусы, 0 — восток) середины ступени i винтовой лестницы."""
    return KEEP_STAIR_A0 + (i + 0.5) * KEEP_STEP_DEG


def _keep_u(dx, dy):
    """Номер ступени (дробный, 0..16) по углу точки от центра башни."""
    ang = math.degrees(math.atan2(dy, dx))
    return ((ang - KEEP_STAIR_A0) % 360.0) / KEEP_STEP_DEG


def keep_interior(w, kx, ky, kr, z0, top, rng):
    ri = kr - 2                                            # внутренний радиус стены
    zf = z0 + KEEP_ROOM_DZ - 1                             # блок пола комнаты
    # пол первого этажа на уровне двора, внутри пусто до крыши; дверь на юг
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            if math.hypot(dx, dy) <= ri:
                w.set((kx + dx, ky + dy, z0 - 1), "polished_andesite")
                for z in range(z0, top):
                    w.set((kx + dx, ky + dy, z), None)
    for dy in range(-kr, -ri):
        for z in range(z0, z0 + 3):
            w.set((kx, ky + dy, z), None)
    w.set((kx, ky - kr, z0 + 3), "stone_brick_stairs", "s_top")
    # у двери два столбика; на левом фонарь, правый фонарь — отдельный предмет
    # (его берёт 1DEX1 в s2_010: sets.KEEP_DOOR_LANTERN)
    w.set((kx - 1, ky - kr - 1, z0), "chiseled_stone_bricks")
    w.set((kx + 1, ky - kr - 1, z0), "chiseled_stone_bricks")
    w.set((kx - 1, ky - kr - 1, z0 + 1), "lantern")

    # винтовая лестница вдоль стены (в центре открытый колодец)
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            d = math.hypot(dx, dy)
            if not (4.2 < d <= ri):
                continue
            u = _keep_u(dx, dy)
            for turn in range(3):
                i = int(u) + 16 * turn
                if i >= KEEP_STEPS:
                    break
                a = math.radians(keep_step_angle(i))
                tx, ty = -math.sin(a), math.cos(a)             # вверх — против часовой
                face = ("e" if tx > 0 else "w") if abs(tx) >= abs(ty) else ("n" if ty > 0 else "s")
                w.set((kx + dx, ky + dy, z0 + i), "stone_brick_stairs", face)
    # фонари на ступенях у стены (справа от идущего вверх): светлые пятна по винту
    for i in range(3, KEEP_STEPS - 4, 6):
        a = math.radians(keep_step_angle(i))
        dx, dy = round(5.6 * math.cos(a)), round(5.6 * math.sin(a))
        if (w.get((kx + dx, ky + dy, z0 + i)) == "stone_brick_stairs"
                and not w.get((kx + dx, ky + dy, z0 + i + 1))):
            w.set((kx + dx, ky + dy, z0 + i + 1), "lantern")
    # фонари на цепи в колодце
    for z in range(z0 + 6, zf):
        w.set((kx, ky, z), "iron_chain")
    for zl in (z0 + 6, z0 + 18, z0 + 30):
        w.set((kx, ky, zl), "lantern")

    # пол комнаты (проём над последними ступенями) и потолок
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            d = math.hypot(dx, dy)
            if d > ri:
                continue
            u = _keep_u(dx, dy) + 32
            hole = d > 4.2 and 35.0 <= u < KEEP_STEPS
            ring = int((d + 0.5) // 1.5)
            w.set((kx + dx, ky + dy, zf),
                  None if hole else ("polished_deepslate" if d <= 1.5 or ring % 2
                                     else "deepslate_tiles"))
            w.set((kx + dx, ky + dy, z0 + 48), "dark_oak_planks")
    # подвесные фонари на цепях по диагоналям: тёплые пятна света в комнате
    for (sx, sy) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        w.set((kx + sx, ky + sy, zf + 4), "lantern", "hang")
        for z in (zf + 5, zf + 6, zf + 7):
            w.set((kx + sx, ky + sy, z), "iron_chain")
    # перила у проёма (полублоки) со стороны колодца
    for dx in range(-ri, ri + 1):
        for dy in range(-ri, ri + 1):
            d = math.hypot(dx, dy)
            if 3.2 < d <= 4.2 and 35.0 <= _keep_u(dx, dy) + 32 < KEEP_STEPS:
                w.set((kx + dx, ky + dy, zf + 1), "polished_blackstone_brick_slab")

    # постамент: обсидиан, вокруг кольцо полублоков из блэкстоуна
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                w.set((kx + dx, ky + dy, zf + 1), "polished_blackstone_brick_slab")
    w.set((kx, ky, zf + 1), "obsidian")

    # росписи: плоский участок стены на севере/юге/востоке/западе
    for (sx, sy) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for t in range(-3, 4):
            x, y = (kx + t, ky + sy * ri) if sx == 0 else (kx + sx * ri, ky + t)
            for z in range(zf + 1, zf + 8):
                w.set((x, y, z), "calcite" if zf + 2 <= z <= zf + 4 else stone_mix(rng))

    # большие окна по диагоналям: ниша на всю толщину стены, стекло снаружи
    for a_deg in KEEP_WINDOWS:
        a = math.radians(a_deg)
        ux, uy = math.cos(a), math.sin(a)
        for dx in range(-kr - 1, kr + 2):
            for dy in range(-kr - 1, kr + 2):
                d = math.hypot(dx, dy)
                if not (ri < d <= kr + 0.2):
                    continue
                along = dx * ux + dy * uy
                across = abs(-dx * uy + dy * ux)
                if along <= 0 or across > 1.3:
                    continue
                outer = d > kr - 1.2
                for z in range(zf + 2, zf + 6):
                    if outer:
                        w.set((kx + dx, ky + dy, z), "glass_pane", "x" if abs(ux) < 0.7 else "y")
                    else:
                        w.set((kx + dx, ky + dy, z), None)


def build_castle(w, z0, rng):
    L = LAYOUT
    X0, X1, Y0, Y1, H = L["x0"], L["x1"], L["y0"], L["y1"], L["wall_h"]

    # двор: камень и тропинки
    for x in range(X0 + 1, X1):
        for y in range(Y0 + 1, Y1):
            r = rng.random()
            if abs(x) <= 2 and y < 14:
                w.set((x, y, z0 - 1), "cobblestone" if r < 0.5 else "stone_bricks")
            elif r < 0.05:
                w.set((x, y, z0), rng.choice(["short_grass", "short_grass", "poppy", "dandelion"]))

    # внешние стены
    wall(w, (X0 + 4, Y0), (-4, Y0), z0, H, rng, outward=(0, -1))
    wall(w, (4, Y0), (X1 - 4, Y0), z0, H, rng, outward=(0, -1))
    wall(w, (X0 + 4, Y1), (X1 - 4, Y1), z0, H, rng, outward=(0, 1))
    wall(w, (X0, Y0 + 4), (X0, Y1 - 4), z0, H, rng, outward=(-1, 0))
    wall(w, (X1, Y0 + 4), (X1, Y1 - 4), z0, H, rng, outward=(1, 0))

    # угловые башни
    for cx, cy in ((X0 + 1, Y0 + 1), (X1 - 1, Y0 + 1), (X0 + 1, Y1 - 1), (X1 - 1, Y1 - 1)):
        round_tower(w, cx, cy, 6, z0 - 2, H + 10, rng)
    # башни в середине длинных стен
    for cx, cy in ((X0, 2), (X1, 2)):
        round_tower(w, cx, cy, 4, z0, H + 6, rng)

    # ворота: две квадратные башни, арка, решётка, подъёмный мост
    gx, gy = L["gate"]
    square_tower(w, gx - 10, gy - 4, 8, z0 - 1, H + 9, rng)
    square_tower(w, gx + 3, gy - 4, 8, z0 - 1, H + 9, rng)
    w.fill((gx - 3, gy - 3, z0), (gx + 3, gy + 2, z0 + H + 2), lambda *_: stone_mix(rng))
    w.clear((gx - 2, gy - 4, z0), (gx + 2, gy + 3, z0 + 6))          # проход
    for x in (gx - 2, gx + 2):
        w.set((x, gy - 3, z0 + 6), "stone_brick_stairs", ("e" if x < gx else "w") + "_top")
    for x in range(gx - 2, gx + 3):                                  # решётка поднята
        w.set((x, gy - 2, z0 + 6), "iron_bars", "x")
        w.set((x, gy - 2, z0 + 5), "iron_bars", "x")
    for x in range(gx - 3, gx + 4):                                  # над аркой
        w.set((x, gy - 4, z0 + 7), "chiseled_stone_bricks")
    for x in range(gx - 3, gx + 4, 2):
        w.set((x, gy - 4, z0 + H + 3), stone_mix(rng))
    # мост
    for y in range(gy - 14, gy - 3):
        for x in range(gx - 2, gx + 3):
            w.set((x, y, z0 - 1), "spruce_planks")
        w.set((gx - 3, y, z0 - 1), "spruce_log", "y")
        w.set((gx + 3, y, z0 - 1), "spruce_log", "y")
    for z in range(z0, z0 + 7):                                      # цепи моста
        w.set((gx - 3, gy - 5 - (z - z0), z), "iron_chain")
        w.set((gx + 3, gy - 5 - (z - z0), z), "iron_chain")
    # знамёна на воротах — из ткани, см. cloth.castle_banners
    w.set((gx - 2, gy - 5, z0 + 4), "lantern")
    w.set((gx + 2, gy - 5, z0 + 4), "lantern")

    # башня яйца: внутри винтовая лестница и комната яйца (keep_interior)
    kx, ky, kr = L["keep"]
    top = round_tower(w, kx, ky, kr, z0, L["keep_h"], rng, roof=False, floors=False)
    keep_interior(w, kx, ky, kr, z0, top, rng)
    cone_roof(w, kx, ky, kr + 1, top + 2, rng, flag="red_wool")

    # зал Ордена
    hx0, hy0, hx1, hy1 = L["hall"]
    hall(w, hx0, hy0, hx1, hy1, z0, 10, rng, along="x")
    for x in range(hx0 + 2, hx1 - 1, 6):
        chimney(w, x, hy1 - 1, z0 + 10, z0 + 17)

    # кухня
    kx0, ky0, kx1, ky1 = L["kitchen"]
    hall(w, kx0, ky0, kx1, ky1, z0, 6, rng, along="y",
         walls=lambda *_: rng.choice(["cobblestone", "cobblestone", "mossy_cobblestone"]),
         pillars="spruce_log", roof_mat="spruce")
    chimney(w, kx0 + 2, ky0 + 2, z0 + 6, z0 + 15)
    kitchen_interior(w, kx0, ky0, kx1, ky1, z0)

    # дровяной сарай: открытый навес на столбах, поленница, чурбан
    sx0, sy0, sx1, sy1 = L["woodshed"]
    for x in (sx0, sx1):
        for y in (sy0, sy1):
            for z in range(z0, z0 + 5):
                w.set((x, y, z), "spruce_log")
    w.fill((sx0, sy1, z0), (sx1, sy1, z0 + 4), "spruce_planks")
    gable_roof(w, sx0, sy0, sx1, sy1, z0 + 5, along="x", mat="spruce", fill="spruce_planks")
    for x in range(sx0 + 1, sx1):
        for z in range(z0, z0 + 3):
            w.set((x, sy1 - 1, z), "oak_log", "x")                  # поленница
    w.set((sx0 + 3, sy0 + 3, z0), "oak_log")                         # чурбан
    w.set((sx0 - 7, sy0 + 3, z0), "oak_log")       # дальний пень: мишень для топора (s1_130)
    # сено: лежанка 1DEX1 (4×2) и стопка в углу
    w.fill((sx1 - 4, sy0 + 1, z0), (sx1 - 1, sy0 + 2, z0), "hay_block")
    w.fill((sx1 - 1, sy0 + 3, z0), (sx1 - 1, sy0 + 4, z0 + 1), "hay_block")
    w.set((sx1 - 2, sy0 + 4, z0), "hay_block")

    # конюшня
    tx0, ty0, tx1, ty1 = L["stables"]
    for x in range(tx0, tx1 + 1, 4):
        for y in (ty0, ty1):
            for z in range(z0, z0 + 5):
                w.set((x, y, z), "spruce_log")
    w.fill((tx0, ty1, z0), (tx1, ty1, z0 + 4), "spruce_planks")
    gable_roof(w, tx0, ty0, tx1, ty1, z0 + 5, along="x", mat="spruce", fill="spruce_planks")
    for x in range(tx0 + 1, tx1, 2):
        w.set((x, ty1 - 1, z0), "hay_block")

    # тренировочный двор: гравий, мишени из сена, стойки
    yx0, yy0, yx1, yy1 = L["yard"]
    for x in range(yx0, yx1 + 1):
        for y in range(yy0, yy1 + 1):
            if not (abs(x) <= 2):
                w.set((x, y, z0 - 1), "gravel" if rng.random() < 0.7 else "coarse_dirt")
    for i, x in enumerate(range(yx0 + 2, yx1, 6)):
        w.set((x, yy1 + 1, z0), "spruce_log")
        w.set((x, yy1 + 1, z0 + 1), "hay_block")
        w.set((x, yy1 + 1, z0 + 2), "hay_block")
    for x in range(yx0, yx1 + 1, 2):                                  # бочки по краю
        if rng.random() < 0.4 and abs(x) > 3:
            w.set((x, yy0 - 1, z0), "barrel")
    # стойка для деревянных мечей оруженосцев у подножия лестницы на южную стену
    # (s1_140): два столба и перекладина; мечи висят на ней — их ставят шоты
    for x in (10, 12):
        w.set((x, -29, z0), "spruce_log")
    for x in (10, 11, 12):
        w.set((x, -29, z0 + 1), "spruce_slab")
    # бочки у западного края площадки: в верхнюю втыкается меч (s1_090)
    for (x, y, dz) in ((-8, -18, 0), (-8, -18, 1), (-8, -17, 0), (-9, -18, 0)):
        w.set((x, y, z0 + dz), "barrel")

    # колодец
    wx, wy = 12, 10
    w.box((wx - 1, wy - 1, z0), (wx + 1, wy + 1, z0), "cobblestone", hollow=True, floor=False)
    w.set((wx, wy, z0), "water")
    for (x, y) in ((wx - 1, wy - 1), (wx + 1, wy + 1)):
        for z in range(z0 + 1, z0 + 3):
            w.set((x, y, z), "spruce_log")
    gable_roof(w, wx - 1, wy - 1, wx + 1, wy + 1, z0 + 3, along="x", mat="spruce")

    # деревья во дворе
    for (x, y) in ((-28, -6), (-30, 10), (30, -8), (14, -14), (-16, 12)):
        oak_tree(w, x, y, z0, rng)
    # фонари вдоль дороги (на тренировочном дворе их нет: там строй и бой,
    # столбы закрывали бы актёров)
    yx0, yy0, yx1, yy1 = L["yard"]
    for y in range(-30, 14, 7):
        if yy0 < y < yy1:
            continue
        for x in (-4, 4):
            w.set((x, y, z0), "cobblestone_slab")
            w.set((x, y, z0 + 1), "spruce_log")
            w.set((x, y, z0 + 2), "lantern")

    details(w, z0, rng)
    return dict(z0=z0)


def barracks(w, x0, y0, x1, y1, z0, rng):
    """Казарма в два этажа: каменный низ, верх из досок в каркасе из брёвен."""
    w.box((x0, y0, z0), (x1, y1, z0 + 3), lambda *_: rng.choice(
        ["cobblestone", "cobblestone", "stone_bricks", "mossy_cobblestone"]), hollow=True,
        floor=False)
    w.box((x0, y0, z0 + 4), (x1, y1, z0 + 7), "spruce_planks", hollow=True, floor=False)
    for x in (x0, x1):
        for y in range(y0, y1 + 1, 4):
            for z in range(z0, z0 + 8):
                w.set((x, y, z), "spruce_log")
        for y in range(y0 + 2, y1 - 1, 4):
            w.set((x, y, z0 + 2), "glass_pane", "y")
            w.set((x, y, z0 + 5), "glass_pane", "y")
            w.set((x, y, z0 + 6), "glass_pane", "y")
    for y in (y0, y1):
        for x in range(x0, x1 + 1):
            w.set((x, y, z0 + 4), "spruce_log", "x")
    w.clear((x1, (y0 + y1) // 2, z0), (x1, (y0 + y1) // 2, z0 + 1))      # дверь во двор
    w.set((x1 + 1, (y0 + y1) // 2 - 1, z0 + 2), "lantern")
    gable_roof(w, x0, y0, x1, y1, z0 + 8, along="y", mat="dark_oak", fill="dark_oak_planks")


def smithy(w, x0, y0, x1, y1, z0, rng):
    """Кузница: открытый навес, горн, наковальня, бочки с водой."""
    for x in (x0, x1):
        for y in (y0, y1):
            for z in range(z0, z0 + 5):
                w.set((x, y, z), "spruce_log")
    w.fill((x1, y0, z0), (x1, y1, z0 + 4), lambda *_: rng.choice(["cobblestone", "bricks"]))
    gable_roof(w, x0, y0, x1, y1, z0 + 5, along="y", mat="spruce", fill="spruce_planks")
    w.fill((x1 - 2, y0 + 1, z0), (x1 - 1, y0 + 2, z0 + 1), "bricks")      # горн
    w.set((x1 - 2, y0 + 1, z0 + 1), "lava")
    w.set((x1 - 1, y0 + 3, z0), "furnace_on", "w")
    w.set((x1 - 1, y0 + 4, z0), "furnace", "w")
    w.set((x0 + 3, (y0 + y1) // 2, z0), "polished_blackstone_bricks")    # наковальня
    w.set((x0 + 3, (y0 + y1) // 2, z0 + 1), "polished_blackstone_brick_slab")
    for y in range(y1 - 2, y1):
        w.set((x0 + 1, y, z0), "barrel")
    w.set((x0 + 1, y1 - 1, z0 + 1), "barrel")
    w.set((x0 - 1, y0, z0 + 3), "lantern")


def wall_stairs(w, x_low, x_high, y0, z0, h):
    """Лестница со двора на стену вдоль x (2 блока шириной), снизу каменная опора."""
    step = 1 if x_high >= x_low else -1
    for i, x in enumerate(range(x_low, x_high + step, step)):
        z = z0 + i
        if z > z0 + h - 1:
            break
        for y in (y0, y0 + 1):
            for zz in range(z0, z):
                w.set((x, y, zz), "stone_bricks")
            w.set((x, y, z), "stone_brick_stairs", "e" if x_high > x_low else "w")


def cart(w, x, y, z0, along="x"):
    """Телега: кузов из плит, борта, колёса-брёвна."""
    dx, dy = (1, 0) if along == "x" else (0, 1)
    px, py = dy, dx
    for i in range(4):
        for j in range(2):
            w.set((x + dx * i + px * j, y + dy * i + py * j, z0 + 1), "spruce_slab")
    for i in (0, 3):
        for j in (-1, 2):
            w.set((x + dx * i + px * j, y + dy * i + py * j, z0), "dark_oak_log",
                  "y" if along == "x" else "x")
    w.set((x + dx * 4, y + dy * 4, z0 + 1), "spruce_slab")             # оглобля
    w.set((x + dx * 1, y + dy * 1, z0 + 2), "hay_block")
    w.set((x + dx * 2 + px, y + dy * 2 + py, z0 + 2), "barrel")


def details(w, z0, rng):
    """Жизнь во дворе: казарма, кузница, лестницы, телеги, ящики, тропинки."""
    barracks(w, -42, -14, -33, 14, z0, rng)
    smithy(w, 32, -12, 41, -2, z0, rng)
    wall_stairs(w, 12, 26, -33, z0, LAYOUT["wall_h"])                 # к южной стене
    wall_stairs(w, 12, 26, 36, z0, LAYOUT["wall_h"])                  # к северной стене
    cart(w, 8, -10, z0, along="y")
    # трибуна Командора у тренировочного двора: 5×3, два блока, ступени с юга
    for x in range(-11, -6):
        for y in range(7, 9):
            w.set((x, y, z0), "stone_bricks")
            w.set((x, y, z0 + 1), "polished_andesite")
        w.set((x, 6, z0), "stone_bricks")
        w.set((x, 6, z0 + 1), "stone_brick_stairs", "n")
        w.set((x, 5, z0), "stone_brick_stairs", "n")
    for x in (-11, -7):
        w.set((x, 8, z0 + 2), "lantern")
    cart(w, 22, 2, z0, along="x")
    # тропинки от главной дороги к постройкам
    for (xa, ya, xb, yb) in ((3, -26, 25, -26), (3, 6, 23, 6), (-3, 0, -32, 0),
                             (24, -12, 31, -12), (-3, 18, -12, 18)):
        for x in range(min(xa, xb), max(xa, xb) + 1):
            for y in range(min(ya, yb), max(ya, yb) + 1):
                if w.get((x, y, z0)) is None and rng.random() < 0.85:
                    w.set((x, y, z0 - 1), "dirt_path" if rng.random() < 0.8 else "coarse_dirt")
    # ящики, бочки, сено у построек
    for (x, y) in ((-31, -12), (-31, -11), (-31, 12), (31, -14), (30, -14), (23, 8),
                   (-11, 25), (-10, 25), (25, -20), (37, 6), (38, 6), (-24, -31)):
        if w.get((x, y, z0)) is None:
            w.set((x, y, z0), rng.choice(["barrel", "barrel", "hay_block", "crafting_table"]))
    # клумбы у стен зала
    for x in range(-35, -12, 2):
        if w.get((x, 24, z0)) is None:
            w.set((x, 24, z0), rng.choice(["poppy", "dandelion", "cornflower", "azure_bluet",
                                           "oxeye_daisy"]))
    # трава и цветы на газонах
    for _ in range(260):
        x, y = rng.randint(-44, 44), rng.randint(-32, 38)
        if w.get((x, y, z0)) is None and w.get((x, y, z0 - 1)) is None:
            w.set((x, y, z0), rng.choice(["short_grass"] * 6 + ["fern", "poppy", "dandelion"]))
