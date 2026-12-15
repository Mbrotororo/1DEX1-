"""Общие «декорации с актёрами», которые повторяются в нескольких шотах:
рыцари на тренировочном дворе, Сэр Грей, Командор.

    from mcfilm import sets
    cast = sets.training_yard(Z, mode="spar", frames=(1, 192))
    cast["grey"].walk(...)          # anim.Anim — дальше шот ведёт их сам
"""

import os
import random

from . import anim, character, cloth, items, paths, sfx

IRON = {"helmet": "iron", "chest": "iron", "legs": "iron", "boots": "iron"}
NETHERITE = {"chest": "netherite", "legs": "netherite", "boots": "netherite"}
# скины рыцарей Ордена (skins/knights, скачаны — см. SOURCES.md): броня уже
# нарисована на скине, железные доспехи поверх не надеваются. Порядок — чтобы
# рядом не стояли похожие (открытые лица вперемешку с закрытыми шлемами)
KNIGHT_SKINS = ["knight_01", "knight_04", "knight_02", "knight_10", "knight_03", "knight_06",
                "knight_07", "knight_12", "knight_08", "knight_11", "knight_09", "knight_05"]
COMMANDER_SKIN = "commander"

# пары для фехтования (x, y) и место в строю (x, y) — на тренировочном дворе
PAIRS = [((-13.0, -13.0), (-10.8, -13.0)), ((-5.5, -20.0), (-5.5, -17.8)),
         ((7.0, -15.5), (9.2, -15.5)), ((14.0, -21.0), (14.0, -18.8))]
LINE_Y = -14.0
LINE_X = [-9.0 + 1.6 * i for i in range(8)]          # строй лицом на юг, к Грею
GREY_SPOT = (-2.0, LINE_Y - 3.4)                     # Грей перед строем (лицом на север)
DEX_SPOT = (LINE_X[-1] + 1.6, LINE_Y)                # место 1DEX1 — восточный край строя
STAND = (-9.0, 7.6)                                  # трибуна Командора
# Солнце над южной стеной: стоит достаточно высоко (elev 36), чтобы тень стены
# (15 блоков) не доставала до строя. Строй стоит лицом к солнцу — лица освещены.
YARD_SUN = dict(elev=36, azim=130)


def skin_path(skin):
    """Имя скина → PNG: сначала рыцари Ордена (skins/knights), потом скины игры."""
    own = os.path.join(paths.FILM, "skins", "knights", f"{skin}.png")
    if os.path.exists(own):
        return own
    return os.path.join(paths.DEFAULT_SKINS, "wide", f"{skin}.png")


def knight(name, skin, armor=IRON, weapon="iron_sword"):
    path = skin_path(skin)
    if "knights" in path and armor is IRON:
        armor = None                    # доспехи нарисованы на самом скине
    ch = character.build(name, path, armor=armor)
    if weapon:
        items.hold(ch, items.build(weapon, obj_name=f"{name}_w"), "R")
    return ch


def spar(a, b, f0, f1, seed):
    """Пара фехтует: по очереди удар — блок, мелкие шаги."""
    rnd = random.Random(seed)
    f = f0 + rnd.randint(0, 10)
    a.pose(f0, "guard")
    b.pose(f0, "guard")
    turn = 0
    while f < f1 - 16:
        atk, dfn = (a, b) if turn % 2 == 0 else (b, a)
        kind = rnd.choice(["slash", "slash", "chop", "thrust"])
        end = atk.swing(f, kind, base="guard", speed=rnd.uniform(0.9, 1.2))
        sfx.clash(f + round((end - f) * 0.55), obj=dfn.rig, vol=0.8)
        dfn.pose(f + 3, "guard", extra={"chest": (-8, 0, 0), "arm_up.R": (-30, 0, 0),
                                          "arm_lo.R": (-25, 0, 0)})
        dfn.pose(end + 2, "guard")
        atk.pose(end + 4, "guard")
        f = end + rnd.randint(6, 12)
        turn += 1


def training_yard(Z, mode="spar", frames=(1, 240), seed=0):
    """Рыцари на дворе. mode="spar" — фехтуют парами, "line" — стоят в строю
    (лицом на юг, к Грею). Возвращает {"knights": [Anim], "grey": Anim,
    "commander": Anim}; ключи шот добавляет сам, life() уже наложен."""
    f0, f1 = frames
    knights = []
    if mode == "spar":
        for i, (p, q) in enumerate(PAIRS):
            sa, sb = KNIGHT_SKINS[2 * i], KNIGHT_SKINS[2 * i + 1]
            a = anim.Anim(knight(f"K{i}a", sa))
            b = anim.Anim(knight(f"K{i}b", sb))
            a.place(f0, (*p, Z), turn=anim.Anim.heading(q[0] - p[0], q[1] - p[1]))
            b.place(f0, (*q, Z), turn=anim.Anim.heading(p[0] - q[0], p[1] - q[1]))
            spar(a, b, f0, f1, seed=60 + i + seed)
            knights += [a, b]
    else:
        for i, x in enumerate(LINE_X):
            k = anim.Anim(knight(f"K{i}", KNIGHT_SKINS[i]))
            k.place(f0, (x, LINE_Y, Z), turn=0)
            k.pose(f0, "hold")
            knights.append(k)
    for i, k in enumerate(knights):
        k.life(f0, f1, seed=600 + i + seed, amount=0.5, blinks=False)

    grey = character.build("SirGrey", "skins/12_ser_grey.png")
    items.hold(grey, items.build("grey_spear", px=0.05, obj_name="Grey_spear"),
               "R", tilt=80)
    items.hold_shield(grey, items.shield("Grey_shield"))
    g = anim.Anim(grey)

    cmd = knight("Commander", COMMANDER_SKIN, armor=None, weapon=None)
    cloth.cape(cmd, wind=0.8, seed=5)
    c = anim.Anim(cmd)
    c.place(f0, (*STAND, Z + 2.0), turn=-8)
    c.pose(f0, "hands_on_hips")
    c.face(f0, brows="angry")
    return {"knights": knights, "grey": g, "commander": c}


# Грей носит копьё вертикально, щит на левой руке
GREY_CARRY = {"arm_up.R": (-14, 0, -4), "arm_lo.R": (-40, 0, 0),
              "arm_up.L": (-10, 0, 6), "arm_lo.L": (-30, 0, 0)}

# Поединок (s1_090): правая рука свободна — Грею хватает одного щита
GREY_DUEL = {"chest": (4, -6, 0), "head": (-2, 6, 0),
             "arm_up.R": (4, 0, -6), "arm_lo.R": (-10, 0, 0),
             "arm_up.L": (-45, 0, -12), "arm_lo.L": (-105, 0, 0),
             "leg_up.R": (-10, 0, -4), "leg_lo.R": (14, 0, 0),
             "leg_up.L": (8, 0, 4), "leg_lo.L": (10, 0, 0), "drop": 0.6}
GREY_BLOCK = {"arm_up.L": (-78, 0, -14), "arm_lo.L": (-98, 0, 0), "head": (6, 6, 0)}
GREY_BASH = dict(GREY_DUEL, **{"chest": (16, -22, 0), "head": (-10, 20, 0),
                               "arm_up.L": (-72, 0, -16), "arm_lo.L": (-92, 0, 0),
                               "leg_up.R": (18, 0, 0), "leg_lo.R": (8, 0, 0),
                               "leg_up.L": (-34, 0, 0), "leg_lo.L": (30, 0, 0), "drop": 1.4})
GREY_LIMBO = dict(GREY_DUEL, **{"chest": (-38, 0, 0), "head": (-20, 0, 0),
                                "leg_up.R": (-20, 0, 0), "leg_lo.R": (50, 0, 0),
                                "leg_up.L": (-20, 0, 0), "leg_lo.L": (50, 0, 0), "drop": 0.3})
# drop поз — насколько реально короче ноги (бедро −20° и колено 50° почти не
# укорачивают: угол подошвы опускается). Больше на 2+ px — ground_contact
# считает позу «задуманно ниже» и прижимает стопы не до конца: стопы в земле.


# стойка мечей оруженосцев (castle.py): столбы x 9 и 11, перекладина x 9..11,
# y -29 (северная грань y = -28), верх перекладины — Z + 1.5; мечи — на северной
RACK_X = (9.6, 10.5, 11.4)
RACK_Y = -27.92


def rack_sword_matrix(sword, Z, x):
    """Где висит деревянный меч на стойке: рукоять над перекладиной, клинок вниз."""
    from mathutils import Matrix, Vector
    vs = [v.co for v in sword.data.vertices]
    tip = max(vs, key=lambda v: v.x * v.x + v.y * v.y)
    b = Vector((tip.x, tip.y, 0)).normalized()          # к острию, в осях спрайта
    n = Vector((0, 0, 1))
    src = Matrix((b, n.cross(b), n)).transposed()
    d = Vector((0.0, 0.1, -1.0)).normalized()           # клинок вниз, чуть от стойки
    N = Vector((0, 1, 0))
    N = (N - d * N.dot(d)).normalized()                 # плашмя к северу
    dst = Matrix((d, N.cross(d), N)).transposed()
    return Matrix.Translation(Vector((x, RACK_Y, Z + 1.64))) @ (dst @ src.transposed()).to_4x4()


def rack_swords(Z, n=3):
    """Деревянные мечи на стойке; возвращает объекты слева направо (с запада)."""
    out = []
    for i, x in enumerate(RACK_X[:n]):
        sw = items.build("wooden_sword", obj_name=f"Rack_sword_{i}")
        sw.matrix_world = rack_sword_matrix(sw, Z, x)
        out.append(sw)
    return out


# --- кухня (castle.kitchen_interior): x 24..38, y 8..20, пол = Z ---
KITCHEN_WINDOW = (33, 36)          # проём окна раздачи по x (южная стена y = 8)
KITCHEN_SILL_Z = 1.0               # верх подоконника над Z
KITCHEN_HOOKS = ((26, 15), (27, 16), (36, 12))   # крюки с окороками (цепь z0+5)


def _lay(ob, x, y, z, yaw=0.0, px=None):
    """Предмет лежит плашмя (спрайт в плоскости XY), центр в (x, y), низ на z."""
    import math
    t = 0.75 * (px or items.ITEM_PX)
    ob.location = (x, y, z + t)
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    return ob


def _settle(obs, table_z, cell=0.01, gap=0.0005):
    """Плоские предметы на столе по порядку: если картинка предмета ложится на уже
    лежащий, он ложится сверху. Иначе их пиксели в одной плоскости мерцают
    (z-fighting), а сами предметы проходят друг сквозь друга."""
    import math
    from mathutils import Matrix, Vector
    top = {}
    for ob in obs:
        me = ob.data
        zs = [v.co.z * ob.scale.z for v in me.vertices]
        z_lo, z_hi = min(zs), max(zs)
        M = Matrix.LocRotScale(Vector((ob.location.x, ob.location.y, 0.0)),
                               ob.rotation_euler, ob.scale)
        cells = set()
        for p in me.polygons:
            if p.normal.z < 0.9 or len(p.vertices) != 4:
                continue
            a, b, c, d = (M @ me.vertices[i].co for i in p.vertices)
            n = max(2, math.ceil(max((b - a).length, (d - a).length) / (cell / 2)))
            for i in range(n):
                for j in range(n):
                    s, t = (i + 0.5) / n, (j + 0.5) / n
                    q = a.lerp(b, s).lerp(d.lerp(c, s), t)
                    cells.add((math.floor(q.x / cell), math.floor(q.y / cell)))
        base = max([table_z] + [top[k] for k in cells if k in top])
        ob.location.z = base - z_lo
        for k in cells:
            top[k] = base + (z_hi - z_lo) + gap
    return obs


def kitchen_props(Z, seed=5):
    """Еда на столах и окорока на крюках. Возвращает {"hams": [...], "food": [...]}."""
    import math
    from . import blocks
    rng = random.Random(seed)
    food = []
    table_z = Z + 1.0                                   # стол — верхние полублоки
    # морковь не заходит под торт: её край ложился бы в его бок
    for name, (x, y), yaw in (("bread", (29.4, 14.55), 20), ("apple", (29.85, 14.3), -10),
                              ("apple", (30.05, 14.65), 35), ("cooked_chicken", (30.6, 14.45), 75),
                              ("carrot", (30.6, 14.02), -40)):
        food.append(_lay(items.build(name, grip=(8, 8), obj_name=f"K_{name}"), x, y, table_z, yaw))
    _settle(food, table_z)
    # торт — на восточном краю стола: в крупном плане Шефа (из окна) он не «сидит» на плече
    cake = blocks.prop("K_cake", "cake", (1, 1, 0), (15, 15, 8))
    cake.location = (31.55, 14.55, table_z + 0.25)
    cake.rotation_euler = (0, 0, math.radians(8))
    food.append(cake)
    for name, (x, y), yaw in (("cooked_beef", (33.45, 19.5), 15), ("potato", (34.2, 19.35), 60),
                              ("potato", (34.45, 19.6), -20), ("carrot", (35.3, 19.45), 100),
                              ("bowl", (35.7, 19.6), 0)):
        food.append(_lay(items.build(name, grip=(8, 8), obj_name=f"K_{name}"), x, y, table_z, yaw))
    _settle(food[-5:], table_z)
    hams = []
    for i, (x, y) in enumerate(KITCHEN_HOOKS):
        h = items.build("cooked_porkchop", grip=(8, 3), px=items.ITEM_PX * 1.25,
                        obj_name=f"K_ham_{i}")
        h.location = (x + 0.5, y + 0.5, Z + 5.02)
        h.rotation_euler = (math.radians(90), 0, math.radians(rng.uniform(0, 180)))
        hams.append(h)
    return {"hams": hams, "food": food}


# ---------------------------------------------------------------------------
# Комната яйца на вершине донжона (сцена 2, 4, 6)
# ---------------------------------------------------------------------------
# Донжон: блоки (kx+dx, ky+dy), центр круга — угол блока (0, 22), поэтому
# настоящая середина комнаты — (0,5; 22,5). Пол комнаты — верх Z+41,
# постамент — верх Z+42, яйцо стоит на нём (низ Z+42, верх Z+43).
# Росписи (известняк Z+42..Z+45): восток x=6, запад x=-5, север y=28, юг y=17
# (грани стен).
# Окна по диагоналям (подоконник Z+42): СВ, СЗ, ЮЗ, ЮВ.
# Проём лестницы в полу — восточная и северо-восточная часть кольца 4,2..6.

ROOM_C = (0.5, 22.5)
# левая рука несёт фонарь: локоть согнут, фонарь у бедра, не задевает ногу
LANTERN_ARM = {"arm_up.L": (-20, 0, 10), "arm_lo.L": (-62, 0, 0)}
ROOM_FLOOR = 41.0                    # над Z
EGG_TOP_OF_PEDESTAL = 42.0           # над Z
# луна видна в юго-западное окно; тот же угол у лунного света (пресет night)
MOON_DIR = dict(elev=7, azim=142)
# стены с росписью. Перед восточной стеной и восточной половиной северной — проём
# лестницы, поэтому важные для сцены 2 картинки — на западе (луна, рядом
# юго-западное окно с луной) и на юге (избранный); север — первое, что видит
# поднявшийся по лестнице (клятва), восток — через проём (драконы).
MURALS = {"moon": "w", "chosen": "s", "dragons": "e", "oath": "n"}


def _mural_plane(name, img_path, wall, Z):
    """Плоскость 7×3 блока на известняке; картинка читается слева направо,
    если стоять лицом к стене."""
    import bpy
    from . import tex
    z0, z1 = Z + 42.0, Z + 45.0
    e = 0.006
    if wall == "n":      # смотрим на +y: лево — -x
        pts = [(-3, 28 - e, z0), (4, 28 - e, z0), (4, 28 - e, z1), (-3, 28 - e, z1)]
    elif wall == "s":    # смотрим на -y: лево — +x
        pts = [(4, 17 + e, z0), (-3, 17 + e, z0), (-3, 17 + e, z1), (4, 17 + e, z1)]
    elif wall == "e":    # смотрим на +x: лево — +y
        pts = [(6 - e, 26, z0), (6 - e, 19, z0), (6 - e, 19, z1), (6 - e, 26, z1)]
    else:                # запад, смотрим на -x: лево — -y
        pts = [(-5 + e, 19, z0), (-5 + e, 26, z0), (-5 + e, 26, z1), (-5 + e, 19, z1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(tex.material(name, tex.image(img_path), roughness=0.95,
                                     specular=0.05))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def egg_room(Z, frames, *, camera=None, egg=True, aura_rate=5.0, beats=(), moon=True,
             moon_dist=260.0, moon_size=90.0, fill=1.0):
    """Росписи, яйцо с фиолетовым светом и искрами, луна за юго-западным окном,
    слабый тёплый «отражённый» свет под потолком.
    Возвращает dict(egg, egg_light, moon, murals, fill)."""
    from . import look, props3d
    out = {"murals": {}}
    props = os.path.join(paths.FILM, "props")
    for nm, wall in MURALS.items():
        out["murals"][nm] = _mural_plane(f"Mural_{nm}", os.path.join(props, f"mural_{nm}.png"),
                                         wall, Z)
    if egg:
        e = props3d.dragon_egg("DragonEgg", (*ROOM_C, Z + EGG_TOP_OF_PEDESTAL))
        out["egg"] = e
        out["egg_light"] = look.point("EggLight", (ROOM_C[0], ROOM_C[1], Z + 42.9),
                                      color=(0.62, 0.25, 1.0), power=90.0, radius=0.35)
        if beats:
            props3d.egg_heartbeat(e, out["egg_light"], list(beats))
        # яйцо тихо гудит (портал Края тоном ниже), волны внахлёст
        for fr in range(frames[0], frames[1], 110):
            sfx.at(fr, "portal/portal", obj=e, vol=0.12, pitch=0.7, var=0.03, reach=1.5)
        if aura_rate:
            props3d.egg_aura(e, frames, camera=camera, rate=aura_rate, beats=beats)
    if moon:
        d = look.sun_vector(MOON_DIR["elev"], MOON_DIR["azim"])
        c = (ROOM_C[0], ROOM_C[1], Z + 43.5)
        loc = tuple(c[i] + d[i] * moon_dist for i in range(3))
        out["moon"] = props3d.moon("Moon", loc, size=moon_size, face=c)
    if fill:
        out["fill"] = look.area("RoomFill", (ROOM_C[0], ROOM_C[1], Z + 47.6),
                                (ROOM_C[0], ROOM_C[1], Z + 41.0), size=9.0,
                                power=260.0 * fill, color=(1.0, 0.78, 0.55), shadow=False)
    return out


def keep_stair_points(u0, u1, Z, *, r=5.0, step=0.25):
    """Точки пути по винтовой лестнице донжона: u — номер ступени (дробный),
    угол — середина ступени, высота ног — между низом и верхом ступеньки
    (Z + u + 0,75), радиус r от середины башни (полоса ступеней 4,2..6)."""
    import math
    from . import castle
    pts = []
    n = max(1, int(round(abs(u1 - u0) / step)))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        a = math.radians(castle.KEEP_STAIR_A0 + (u + 0.5) * castle.KEEP_STEP_DEG)
        pts.append((ROOM_C[0] + r * math.cos(a), ROOM_C[1] + r * math.sin(a), Z + u + 0.75))
    return pts


_KEEP_PLAN = {}


def _keep_blocks(Z):
    """Блоки мира, где стоит донжон (ступень 0 — сразу за дверью, блок (0, 16, Z))."""
    from . import blocks
    for w, ob in reversed(blocks.BUILT):
        if w.get((0, 16, int(round(Z)))) == "stone_bricks":
            return w.blocks
    return None


def _solid(bl, x, y, z):
    import math
    from . import blocks
    bx, by, bz = math.floor(x), math.floor(y), math.floor(z)
    b = bl.get((bx, by, bz))
    if b is None:
        return False
    name, meta = b
    k = blocks.DEFS[name]["kind"]
    if k == "cube":
        return not (name.endswith("_leaves") or name.endswith("_door"))
    if k == "slab":
        fz = z - bz
        return fz >= 0.5 if meta == "top" else fz < 0.5
    return k == "stairs"


# тело при ногах на высоте 0, по слоям: (высота, полуширина вбок, полудлина вперёд-назад);
# 1 px модели = 5,86 см: плечи с руками 16 px = 0,94 м, голова 8 px, шаг ~0,22 м
_BODY = [(0.06, 0.24, 0.24), (0.40, 0.24, 0.22), (0.75, 0.26, 0.16), (1.00, 0.48, 0.18),
         (1.35, 0.48, 0.18), (1.62, 0.26, 0.26), (1.86, 0.26, 0.26)]


def _keep_free(bl, x, y, h, tx=0.0, ty=1.0, lantern=True):
    """Стоит ли он свободно в (x, y) с ногами на высоте h, лицом по (tx, ty):
    под серединой — блок, ноги, торс с руками и голова не задевают блоки.
    lantern — фонарь в левой руке (вперёд-влево, на высоте пояса)."""
    lx, ly = -ty, tx                                         # влево
    if not _solid(bl, x, y, h - 0.3):
        return False
    pts = []
    for dz, hl, hf in _BODY:
        for sl in (-hl, 0.0, hl):
            for sf in (-hf, 0.0, hf):
                pts.append((sl, sf, dz))
    if lantern:
        pts += [(0.36, 0.42, 0.80), (0.36, 0.42, 1.05), (0.5, 0.42, 0.9)]
    for sl, sf, dz in pts:
        if _solid(bl, x + lx * sl + tx * sf, y + ly * sl + ty * sf, h + dz):
            return False
    return True


def keep_step_span(i, Z):
    """Где на ступени i можно стоять: (угол от, угол до (градусы), радиус).
    Считается по настоящим блокам — ступени-кубы дают «ломаную» дугу, и середина
    по формуле угла может оказаться в соседнем блоке (а ноги — в полу)."""
    import math
    from . import castle
    key = (i, round(Z, 3))
    if key in _KEEP_PLAN:
        return _KEEP_PLAN[key]
    a_mid = castle.KEEP_STAIR_A0 + (i + 0.5) * castle.KEEP_STEP_DEG
    bl = _keep_blocks(Z)
    if bl is None:                                          # мира нет — по формуле
        res = (a_mid - 7.0, a_mid + 7.0, 5.0)
        _KEEP_PLAN[key] = res
        return res
    h = Z + i + 1
    best = None
    for r in (5.0, 5.05, 4.95, 5.1, 4.9, 5.15, 4.85, 5.2, 4.8, 5.25, 4.75, 5.3, 4.7):
        ok = []
        for k in range(-80, 81):
            a = a_mid + k * 0.25
            ar = math.radians(a)
            ok.append(_keep_free(bl, ROOM_C[0] + r * math.cos(ar),
                                 ROOM_C[1] + r * math.sin(ar), h,
                                 -math.sin(ar), math.cos(ar)))
        # самый длинный сплошной отрезок
        run, cur0 = None, None
        for k, v in enumerate(ok + [False]):
            if v and cur0 is None:
                cur0 = k
            if not v and cur0 is not None:
                if run is None or k - cur0 > run[1] - run[0]:
                    run = (cur0, k - 1)
                cur0 = None
        if run is None:
            continue
        span = (run[1] - run[0]) * 0.25 * math.radians(1) * r        # метры
        if best is None or span > best[0] + 0.12:
            best = (span, a_mid + (run[0] - 80) * 0.25, a_mid + (run[1] - 80) * 0.25, r)
    if best is None:
        raise RuntimeError(f"ступень {i}: негде стоять")
    res = (best[1] + 1.0, best[2] - 1.0, best[3])           # градус запаса
    _KEEP_PLAN[key] = res
    return res


def keep_point(u, Z, *, r=None, i=None):
    """Точка на ступени u, ноги — на верху ступени (Z + i + 1). u = i — середина
    ступени i; u = i − 0,5 — её начало, u = i + 0,5 — край перед следующей
    (крайние точки места, где можно стоять — по настоящим блокам). Ровно на
    границе u = i + 0,5 точка — начало ступени i + 1, если i не задан."""
    import math
    if i is None:
        i = math.floor(u + 0.5 + 1e-6)
    f = min(1.0, max(0.0, u - i + 0.5))
    a0, a1, rr = keep_step_span(i, Z)
    ang = math.radians(a0 + (a1 - a0) * f)
    rr = rr if r is None else r
    return (ROOM_C[0] + rr * math.cos(ang), ROOM_C[1] + rr * math.sin(ang), Z + i + 1)


def keep_climb(a, frame, u0, u1, Z, *, speed=1.8, extra=None, override=None,
               turn_rate=360.0, hop=0.30, hop_air=7, hop_crouch=2):
    """Подъём по винтовой лестнице донжона, как в игре: ступени — целые блоки
    (подъём 1 м), поэтому по ступени он идёт, у края останавливается и
    запрыгивает на следующую (anim.hop_to — ноги проходят над ребром).

    u0, u1 — дробные номера ступеней (u = i — середина ступени i, её дуга
    u ∈ [i − 0,5; i + 0,5], см. keep_point). Начинает с того места, где стоит.
    Возвращает кадр конца."""
    import math
    f = frame
    i = math.floor(u0 + 0.5 + 1e-6)
    cur = u0
    while True:
        end = min(u1, i + 0.5)
        if end > cur + 1e-3:
            n = max(2, int(math.ceil((end - cur) / 0.12)))
            pts = [keep_point(cur + (end - cur) * k / n, Z, i=i) for k in range(n + 1)]
            if math.dist(a._loc, pts[0]) > 0.05:
                pts = [tuple(a._loc)] + pts
            f = a.walk(f, pts, speed=speed, ease=0.3, turn_rate=turn_rate, extra=extra,
                       override=override)
        if u1 <= i + 0.5 + 1e-6:
            break
        i += 1
        cur = i - 0.5
        f = a.hop_to(f, keep_point(cur, Z, i=i), height=hop, n_air=hop_air, crouch=hop_crouch,
                     extra=extra, override=override)
    return f