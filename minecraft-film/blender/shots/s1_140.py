"""s1_140 · Белый и топор: разговор без слов (16,7 с = 400 кадров).

Продолжение s1_130: 1DEX1 стоит с топором у дальнего пня. На лестнице к южной
стене — Белый (лучник, лук за спиной). Он медленно хлопает: раз, два.
1DEX1 вздрагивает и прячет топор за спину, как пойманный.

Белый показывает на топор, потом изображает неуклюжий взмах мечом двумя
руками (как 1DEX1 на тренировке) и поднимает бровь: почему там не так?
1DEX1 пожимает плечами, кивает на стойку с деревянными мечами оруженосцев,
потом топором — на поленницу: меч — для тренировки, топор — для дров.
Разводит руками: так положено.

Белый спрыгивает с лестницы и подходит. Стучит пальцем по лезвию топора и
коротко кивает: вот это да. Снимает со стойки деревянный меч, смотрит на него
и равнодушно отбрасывает в траву. Потом два раза стучит пальцем 1DEX1 по
груди (рыцарем делает не меч, а ты сам). Уходит. 1DEX1 смотрит на топор,
потом на свою грудь.

Камеры: A — общий из-за спины 1DEX1 (Белый на лестнице), B — Белый из-за плеча
1DEX1, C — 1DEX1 с лестницы, D — пара сбоку (спрыгнул, подошёл, меч, грудь).
"""

import math

import bpy
from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, character, fidget, items, look, sets, sfx, world

F0, F1 = 1, 476
DEX = (14.0, -27.3)                  # где 1DEX1 остановился в s1_130
# лестница к южной стене: полуступень x 13,5..14 (верх Z+2); ноги в ширину
# 0,5 м — ровно ступень: чуть к западу, правая нога не в подступенке x = 14
BELIY0 = (13.70, -32.0)
# Белый подходит к 1DEX1 с запада — со стороны стойки с мечами (x 9..12, y -29):
# к ней и обратно — пара шагов, проход между стойкой и 1DEX1 — 1,5 м
BELIY1 = (12.95, -27.2)              # подошёл к 1DEX1
BELIY2 = (13.1, -27.25)              # шаг ближе — постучать по груди
T_B, T_C, T_D = 56, 132, 210         # монтаж

CLAP_OPEN = {"arm_up.R": (-58, 0, -18), "arm_lo.R": (-48, 0, 0),
             "arm_up.L": (-58, 0, 18), "arm_lo.L": (-48, 0, 0), "head": (6, 0, 0)}
CLAP = {"arm_up.R": (-58, 0, 14), "arm_lo.R": (-56, 0, 0),
        "arm_up.L": (-58, 0, -14), "arm_lo.L": (-56, 0, 0), "head": (6, 0, 0)}
# 1DEX1 прячет топор за спину; левая рука неловко у бедра
HIDE = {"arm_up.R": (34, 0, -6), "arm_lo.R": (-38, 0, 0),
        "arm_up.L": (-6, 0, 12), "arm_lo.L": (-24, 0, 0),
        "chest": (-4, 0, 0), "head": (-4, 0, 6)}
SHOW = {"arm_up.R": (-14, 0, -16), "arm_lo.R": (-92, 0, 0),
        "arm_up.L": (2, 0, 5), "arm_lo.L": (-10, 0, 0),
        "chest": (-4, 0, 0), "head": (-6, 6, 0)}
# топор вперёд, на ладони: «смотри»
PRESENT = {"arm_up.R": (-48, 0, 8), "arm_lo.R": (-36, 0, 0),
           "arm_up.L": (-36, 0, -18), "arm_lo.L": (-40, 0, 0), "head": (14, 0, 0)}
# Белый тычет пальцем (правая рука вперёд)
POKE = {"arm_up.R": (-74, 0, 6), "arm_lo.R": (-8, 0, 0), "head": (10, 0, 0)}
TAP_CHEST = {"arm_up.R": (-80, 0, 8), "arm_lo.R": (-4, 0, 0), "head": (8, 0, 0),
             "chest": (4, 0, 0)}


def _vis(ob, spans):
    """Видим (в рендере) только в кадрах из spans = [(a, b), ...], b не включая."""
    keys = {F0: True}
    for a, b in spans:
        keys[a] = False
        keys[b] = True
    for f in sorted(keys):
        ob.hide_render = keys[f]
        ob.keyframe_insert("hide_render", frame=f)


class _Keyer:
    def __init__(self, ob):
        self.ob, self.prev = ob, None
        ob.rotation_mode = "QUATERNION"

    def __call__(self, frame, m):
        loc, rot, _ = m.decompose()
        if self.prev is not None and rot.dot(self.prev) < 0:
            rot.negate()
        self.prev = rot
        self.ob.location = loc
        self.ob.rotation_quaternion = rot
        self.ob.keyframe_insert("location", frame=frame)
        self.ob.keyframe_insert("rotation_quaternion", frame=frame)


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    camA = look.camera("CamA", lens=28, loc=(11.6, -24.0, Z + 2.6))
    camB = look.camera("CamB", lens=42, loc=(14.7, -26.5, Z + 2.0), fstop=3.5, focus=5.6)
    camC = look.camera("CamC", lens=38, loc=(13.4, -30.7, Z + 2.5), fstop=3.5, focus=3.5)
    camD = look.camera("CamD", lens=30, loc=(13.2, -23.4, Z + 2.1))
    camE = look.camera("CamE", lens=38, loc=(15.7, -29.5, Z + 1.25))

    # --- Белый ---
    beliy = character.build("Beliy", "skins/11_beliy.png")
    bow = items.build("bow", obj_name="Beliy_bow")
    items.on_back(beliy, bow, "bow")
    sword_h = items.hold(beliy, items.build("wooden_sword", obj_name="Beliy_sword"), "R",
                         tilt=30)
    b = anim.Anim(beliy)
    zb = Z + 2.0
    b.place(F0, (*BELIY0, zb), turn=177)
    b.pose(F0, "idle", extra={"head": (12, 0, 0)})
    b.face(F0, brows=0, mouth=0.1)
    # два медленных хлопка
    b.pose(4, CLAP_OPEN)
    b.pose(12, CLAP, easing="EASE_IN")
    b.pose(18, CLAP_OPEN)
    b.pose(26, CLAP, easing="EASE_IN")
    b.pose(34, CLAP, extra={"head": (8, 0, 6)})
    for fr in (12, 26):
        sfx.at(fr, "synth/clap", obj=b.rig, vol=0.75, var=0.03)
    b.face(30, brows="one_up", mouth=0.16)
    b.pose(48, "idle", extra={"head": (10, 0, 8)})
    # тычет пальцем: «а это что?»
    b.pose(T_B + 2, "idle", extra={"head": (10, 0, 4)})
    b.pose(T_B + 10, dict(POKE, **{"arm_up.R": (-58, 0, 6)}), easing="EASE_OUT")
    b.pose(T_B + 16, dict(POKE, **{"arm_up.R": (-54, 0, 6)}))
    # неуклюжий взмах двумя руками, как на тренировке: замах, удар, качнуло
    b.pose(T_B + 22, "two_hand", extra={"head": (6, 0, 0)})
    b.pose(T_B + 30, "two_hand_up", easing="EASE_OUT")
    b.pose(T_B + 36, "two_hand_down", easing="EASE_IN")
    b.pose(T_B + 42, "two_hand_down", extra={"chest": (8, 10, 0), "head": (6, -12, 0)})
    b.pose(T_B + 48, "two_hand_down", extra={"chest": (2, -10, 0), "head": (2, 10, 0)})
    b.face(T_B + 36, brows="angry", mouth=0.4)
    # бровь вверх, ладони вверх: «почему там не так?»
    b.pose(T_B + 58, "shrug", extra={"head": (6, 0, -10)})
    b.face(T_B + 58, brows="one_up", mouth=0.05)
    b.pose(T_C - 4, "shrug", extra={"head": (8, 0, -12)})
    b.pose(T_C + 8, "idle", extra={"head": (10, 0, 0)})
    # слушает объяснение, медленно кивает
    b.pose(T_C + 36, "idle", extra={"head": (14, 0, 0)})
    b.pose(T_C + 46, "idle", extra={"head": (6, 0, 0)})
    b.pose(T_C + 56, "idle", extra={"head": (16, 0, 0)})
    b.face(T_C + 58, brows=0, mouth=0.12)
    # спрыгивает со ступени к 1DEX1
    b.pose(T_D + 2, "idle", extra={"head": (8, 0, 0)})
    f = b.hop_down(T_D + 4, dist=1.7, dz=-2.0)
    jx, jy, _ = b._loc
    f = b.walk(f + 2, [(jx, jy, Z), (12.95, -28.3, Z), BELIY1 + (Z,)], speed=2.0)
    turn_dex = anim.Anim.heading(DEX[0] - BELIY1[0], DEX[1] - BELIY1[1])
    b.place(f, turn=b._turn)
    b.place(f + 6, turn=turn_dex)
    b.pose(f + 6, "idle", extra={"head": (14, 0, 0)})
    # стучит пальцем по лезвию, короткий кивок
    T_TAP_AXE = f + 10
    # рука поднимается согнутой у своей груди и только потом вытягивается к
    # лезвию — не снизу сквозь левую руку 1DEX1, держащую топор
    b.pose(T_TAP_AXE - 6, {"arm_up.R": (-48, 0, -2), "arm_lo.R": (-84, 0, 0),
                           "head": (14, 0, 0)}, easing="EASE_OUT")
    b.pose(T_TAP_AXE - 3, POKE)
    b.pose(T_TAP_AXE, dict(POKE, **{"arm_up.R": (-68, 0, 6)}), easing="EASE_IN")
    b.pose(T_TAP_AXE + 3, POKE)
    b.pose(T_TAP_AXE + 6, dict(POKE, **{"arm_up.R": (-68, 0, 6)}), easing="EASE_IN")
    b.pose(T_TAP_AXE + 10, "idle", extra={"head": (24, 0, 0)})
    for fr in (T_TAP_AXE, T_TAP_AXE + 6):                # «дзынь» по алмазу
        sfx.at(fr, "block/amethyst/step", obj=b.rig, vol=0.55, pitch=1.3)
    b.pose(T_TAP_AXE + 15, "idle", extra={"head": (4, 0, 0)})
    b.face(T_TAP_AXE + 8, brows="up", mouth=0.22)
    # к стойке: меч с перекладины
    # мечи висят на северной грани перекладины: берёт с севера, лицом на юг
    rx = sets.RACK_X[2]
    take_at = (rx, sets.RACK_Y + 0.62)
    f = b.walk(T_TAP_AXE + 18, [BELIY1 + (Z,), take_at + (Z,)], speed=1.7)
    turn_rack = anim.Anim.heading(rx - take_at[0], sets.RACK_Y - take_at[1])
    b.place(f, turn=b._turn)
    b.place(f + 4, turn=turn_rack)
    T_TAKE = f + 8
    reach = {"arm_up.R": (-112, 0, 4), "arm_lo.R": (-14, 0, 0), "head": (-10, 0, 0)}
    b.pose(T_TAKE - 4, reach, easing="EASE_OUT")
    b.pose(T_TAKE + 1, reach)
    # смотрит на меч: держит перед собой, равнодушно
    look_sw = {"arm_up.R": (-62, 0, -4), "arm_lo.R": (-48, 0, 0), "head": (12, -8, 0)}
    b.pose(T_TAKE + 8, look_sw)
    sfx.at(T_TAKE, "dig/wood", obj=b.rig, vol=0.3, pitch=1.35)
    b.face(T_TAKE + 8, brows="down", mouth=0.04)
    b.pose(T_TAKE + 18, look_sw, extra={"head": (14, 6, 4)})
    # отбрасывает в траву (на запад) кистью, не глядя
    T_TOSS = T_TAKE + 24
    b.pose(T_TOSS - 3, {"arm_up.R": (-50, 0, 24), "arm_lo.R": (-40, 0, 0),
                        "head": (6, 0, 0)})
    b.pose(T_TOSS + 2, {"arm_up.R": (-40, 0, -50), "arm_lo.R": (-8, 0, 0),
                        "head": (4, 10, 0)}, easing="EASE_OUT")
    b.pose(T_TOSS + 8, "idle", extra={"head": (8, 0, 0)})
    sfx.at(T_TOSS + 1, "synth/whoosh", obj=b.rig, vol=0.2, pitch=1.4)
    sfx.at(T_TOSS + 9, "dig/wood", pos=(rx, sets.RACK_Y, Z + 1.0), vol=0.35, pitch=1.25)
    # к 1DEX1 вплотную: два стука пальцем по груди
    f = b.walk(T_TOSS + 4, [take_at + (Z,), BELIY2 + (Z,)], speed=1.7)
    turn_dex2 = anim.Anim.heading(DEX[0] - BELIY2[0], DEX[1] - BELIY2[1])
    b.place(f, turn=b._turn)
    b.place(f + 4, turn=turn_dex2)
    T_CHEST = f + 6
    b.pose(T_CHEST - 4, dict(TAP_CHEST, **{"arm_up.R": (-70, 0, 8)}))
    b.pose(T_CHEST, TAP_CHEST, easing="EASE_IN")
    for fr in (T_CHEST, T_CHEST + 8):
        sfx.at(fr, "synth/thud", obj=b.rig, vol=0.18, pitch=1.3)
    b.pose(T_CHEST + 4, dict(TAP_CHEST, **{"arm_up.R": (-72, 0, 8)}))
    b.pose(T_CHEST + 8, TAP_CHEST, easing="EASE_IN")
    b.pose(T_CHEST + 14, "idle", extra={"head": (6, 0, 0)})
    b.face(T_CHEST + 10, brows=0, mouth=0.16)
    # уходит во двор, на северо-запад
    # сперва шаг назад-влево, прочь от 1DEX1 (не сквозь топор в его руке)
    b.walk(T_CHEST + 18, [BELIY2 + (Z,), (12.2, -26.65, Z), (10.0, -22.0, Z)], speed=1.5)
    b.life(1, F1, seed=141, amount=0.4)

    # --- 1DEX1 ---
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.hold(dex, items.build("diamond_axe"), "R", tilt=20)
    a = anim.Anim(dex)
    to_beliy0 = anim.Anim.heading(BELIY0[0] - DEX[0], BELIY0[1] - DEX[1])
    to_beliy1 = anim.Anim.heading(BELIY1[0] - DEX[0], BELIY1[1] - DEX[1])
    a.place(F0, (*DEX, Z), turn=19)
    a.pose(F0, SHOW, extra={"head": (-10, 10, 0)})
    a.face(F0, brows="one_up", mouth=0.2)
    # хлопок 1 (кадр 12): вздрогнул, подпрыгнул, глаза круглые
    a.place(12, (*DEX, Z), turn=19)
    a.place(15, (DEX[0], DEX[1], Z + 0.12), turn=8)
    a.place(18, (*DEX, Z), turn=to_beliy0)
    a.pose(13, SHOW, extra={"head": (-14, -20, 0), "drop": -0.6})
    a.face(13, brows="up", mouth=0.45, lids=0.0)
    a.look(13, 0)
    # прячет топор за спину, виноватая улыбка
    a.pose(20, HIDE, easing="EASE_OUT")
    a.face(22, brows="sad", mouth=0.12)
    a.pose(30, HIDE, extra={"head": (-6, 0, 10)})
    a.look(34, -1)                                     # отводит глаза
    a.look(44, 0)
    a.pose(50, HIDE, extra={"head": (-8, 0, 4), "chest": (0, -6, 0)})
    a.pose(T_B, HIDE, extra={"head": (-10, 0, 2)})
    a.blink(56)
    # смотрит, как Белый изображает его взмах: брови вниз, обиделся
    a.pose(96, HIDE, extra={"head": (-12, 0, 8)})
    a.face(98, brows="down", mouth=0.05)
    a.pose(T_C - 2, HIDE, extra={"head": (-10, 0, 4)})
    # объясняет: топор из-за спины, пожимает плечами
    a.pose(T_C + 4, "hold", extra={"head": (-8, 0, 0)})
    a.face(T_C + 4, brows=0, mouth=0.05)
    # правая рука с топором остаётся низко: лезвие не должно закрывать лицо
    shrug = dict(anim.POSES["shrug"], **{"arm_up.R": (-6, 0, -30), "arm_lo.R": (-30, 0, 0)})
    a.pose(T_C + 10, shrug, easing="EASE_OUT")
    a.pose(T_C + 17, shrug, extra={"head": (0, 0, 10)})
    # кивок на стойку (за спиной Белого, справа от 1DEX1) — топором, низко
    a.pose(T_C + 24, {"arm_up.R": (-38, 0, -30), "arm_lo.R": (-8, 0, 0),
                      "arm_up.L": (0, 0, 3), "arm_lo.L": (-6, 0, 0),
                      "head": (4, -30, 0), "chest": (0, -10, 0)})
    a.pose(T_C + 31, {"arm_up.R": (-34, 0, -30), "arm_lo.R": (-8, 0, 0),
                      "arm_up.L": (0, 0, 3), "arm_lo.L": (-6, 0, 0),
                      "head": (14, -30, 0), "chest": (0, -10, 0)})
    # левой рукой — на поленницу в сарае (слева от него, на востоке)
    a.pose(T_C + 40, {"arm_up.L": (-62, 0, 48), "arm_lo.L": (-8, 0, 0),
                      "arm_up.R": (-10, 0, -4), "arm_lo.R": (-20, 0, 0),
                      "head": (2, 40, 0), "chest": (0, 18, 0)}, easing="EASE_OUT")
    a.pose(T_C + 47, {"arm_up.L": (-58, 0, 48), "arm_lo.L": (-8, 0, 0),
                      "arm_up.R": (-10, 0, -4), "arm_lo.R": (-20, 0, 0),
                      "head": (12, 40, 0), "chest": (0, 18, 0)})
    # разводит руками: так положено (правая с топором — прямая, топор висит в стороне)
    wide = {"head": (6, 0, 8), "arm_up.R": (-14, 0, -42), "arm_lo.R": (-6, 0, 0)}
    a.pose(T_C + 57, "arms_wide", extra=wide)
    a.face(T_C + 57, brows="up", mouth=0.1)
    a.pose(T_D - 2, "arms_wide", extra=dict(wide, head=(6, 0, 6)))
    a.pose(T_D + 10, "hold", extra={"head": (-6, 0, 0)})
    # Белый подходит — 1DEX1 поворачивается к нему, показывает топор
    a.place(T_D + 30, (*DEX, Z), turn=to_beliy0)
    a.place(T_D + 44, (*DEX, Z), turn=to_beliy1)
    a.pose(T_D + 46, "hold", extra={"head": (-10, 0, 0)})
    a.pose(T_TAP_AXE - 8, PRESENT, easing="EASE_OUT")
    a.pose(T_TAP_AXE + 14, PRESENT, extra={"head": (6, 0, 0)})
    a.face(T_TAP_AXE + 2, brows="up", mouth=0.15)
    # Белый уходит к стойке (за его спиной, на западе) — 1DEX1 следит;
    # меч летит в траву — брови вверх
    a.pose(T_TAP_AXE + 24, "hold", extra={"head": (-4, 0, 0)})
    a.pose(T_TOSS - 4, "hold", extra={"head": (4, -8, 0)})
    a.face(T_TOSS + 4, brows="up", mouth=0.3)
    # стук по груди: смотрит на палец
    a.pose(T_CHEST - 4, "hold", extra={"head": (22, 0, 0), "chest": (-4, 0, 0)})
    a.pose(T_CHEST + 10, "hold", extra={"head": (26, 0, 0), "chest": (-6, 0, 0)})
    a.face(T_CHEST, brows=0, mouth=0.05)
    # Белый ушёл: на топор, потом на свою грудь
    # Белый прошёл мимо — 1DEX1 разворачивается к свету (к камере E): лицо видно
    # разворот — когда Белый уже отошёл: рука с топором не цепляет его
    a.place(T_CHEST + 24, (*DEX, Z), turn=to_beliy1)
    a.place(T_CHEST + 36, (*DEX, Z), turn=24)
    a.pose(T_CHEST + 22, "hold", extra={"head": (10, -12, 0)})
    a.pose(T_CHEST + 30, PRESENT, extra={"head": (14, -4, 0)})
    a.pose(F1 - 12, PRESENT, extra={"head": (18, 4, 0)})     # на свою грудь
    a.pose(F1, PRESENT, extra={"head": (20, 4, 0)})
    a.lids(F1 - 18, 0.0)
    a.lids(F1 - 10, 0.35)                                # задумался: веки чуть ниже
    a.face(F1 - 14, brows="sad", mouth=0.05)
    a.face(F1 - 2, brows="one_up", mouth=0.12)
    a.life(1, F1, seed=140, amount=0.35)

    # оружие «живое» в свободные моменты
    fidget.weapon_idle(a, fidget.held(a), F0, F1, seed=141)
    fidget.weapon_idle(b, fidget.held(b), F0, F1, seed=142)
    for x in (a, b):
        x.finish()

    # --- деревянные мечи на стойке; один — в руку Белому, потом в траву ---
    rack = sets.rack_swords(Z)
    rs = rack[2]
    rs["grip_skip"] = ["Beliy_RIG:arm_lo.R"]            # снимает и бросает Белый
    m_rack = rs.matrix_world.copy()
    _vis(sword_h, [(T_TAKE + 2, T_TOSS + 1)])
    _vis(rs, [(F0, T_TAKE + 2), (T_TOSS + 1, F1 + 1)])
    kr = _Keyer(rs)
    kr(F0, m_rack)
    kr(T_TAKE - 2, m_rack)
    for k in range(0, 3):                       # снимает: меч идёт к кисти
        sc.frame_set(T_TAKE + k)
        mh = sword_h.matrix_world.copy()
        u = (k + 1) / 3
        q = m_rack.to_quaternion().slerp(mh.to_quaternion(), u)
        p = m_rack.translation.lerp(mh.translation, u)
        kr(T_TAKE + k, Matrix.Translation(p) @ q.to_matrix().to_4x4())
    # бросок: из руки по дуге, кувырок, ложится плашмя в траву
    sc.frame_set(T_TOSS + 1)
    m0 = sword_h.matrix_world.copy()
    land = Vector((take_at[0] - 1.8, take_at[1] + 0.9, Z + 0.03))   # к северо-западу, мимо стойки
    n = 14
    q0 = m0.to_quaternion()
    q1 = Quaternion((0, 0, 1), math.radians(-120)) @ Quaternion((1, 0, 0), math.radians(0))
    # плашмя: плоскость спрайта горизонтальна (нормаль вверх)
    p0 = m0.translation
    for k in range(n + 1):
        u = k / n
        p = p0.lerp(land, u) + Vector((0, 0, 0.9 * 4 * u * (1 - u)))
        q = q0.slerp(q1, u) @ Quaternion((0, 0, 1), -2 * math.pi * (1 - u))
        kr(T_TOSS + 1 + k, Matrix.Translation(p) @ q.to_matrix().to_4x4())
    kr(T_TOSS + 1 + n + 2, Matrix.Translation(land + Vector((0, 0, 0.05))) @
       q1.to_matrix().to_4x4())
    kr(T_TOSS + 1 + n + 4, Matrix.Translation(land) @ q1.to_matrix().to_4x4())
    sc.frame_set(F0)
    T_E = T_CHEST + 20                                 # склейка на финальный крупный
    print(f"s1_140: take={T_TAKE} toss={T_TOSS} chest={T_CHEST} E={T_E}")
    # финал (на топор, потом на свою грудь) — не меньше 2 с после стука
    assert T_CHEST + 50 <= F1, f"s1_140: финал не помещается (chest={T_CHEST}, F1={F1})"

    # --- свет ---
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    look.world("golden", fog_density=0, **sets.YARD_SUN)
    look.sun("golden", power=4.2, **sets.YARD_SUN)
    look.compositor(grade="warm", bloom=0.5, vignette=0.32)
    # оба стоят к солнцу боком/спиной: мягкая подсветка лиц со стороны двора
    look.area("Face_fill", (16.6, -27.0, Z + 2.6), (13.8, -28.6, Z + 1.7), size=2.5,
              power=260, color=(1.0, 0.88, 0.74))
    look.point("Beliy_fill", (14.2, -29.6, Z + 4.6), color=(1.0, 0.88, 0.72), power=220,
               radius=1.0)

    # --- камеры ---
    for cam in (camA, camB, camC, camD, camE):
        cam.data.clip_end = 2200
    look.camera_move(camA, [
        (F0, (11.6, -24.0, Z + 2.6), (13.8, -31.0, Z + 2.2), 28),
        (T_B, (11.8, -24.3, Z + 2.55), (13.8, -31.0, Z + 2.3), 30),
    ], ease="EASE_IN_OUT", shake=0.025, seed=31)
    look.camera_move(camB, [
        (T_B, (14.7, -26.5, Z + 2.0), (13.75, -32.0, Z + 3.25), 42),
        (T_C, (14.6, -26.6, Z + 2.0), (13.75, -32.0, Z + 3.35), 48),
    ], ease="EASE_IN_OUT", shake=0.02, seed=32)
    look.camera_move(camC, [
        (T_C, (13.4, -30.7, Z + 2.5), (14.0, -27.3, Z + 1.5), 38),
        (T_D, (13.5, -30.6, Z + 2.45), (14.0, -27.3, Z + 1.55), 44),
    ], ease="EASE_IN_OUT", shake=0.02, seed=33)
    # D — пара в профиль со двора (с севера): 1DEX1 слева, Белый справа, за
    # ними стойка и лестница, с которой он спрыгнул
    look.camera_move(camD, [
        (T_D, (13.2, -23.4, Z + 2.1), (13.4, -30.0, Z + 1.6), 30),
        (T_D + 60, (13.1, -23.5, Z + 2.0), (13.3, -27.6, Z + 1.45), 32),
        (T_TAKE, (12.7, -23.5, Z + 2.0), (12.4, -27.6, Z + 1.45), 32),
        (T_CHEST, (13.2, -23.6, Z + 1.95), (13.55, -27.4, Z + 1.5), 36),
        (T_E, (13.25, -23.65, Z + 1.95), (13.6, -27.3, Z + 1.5), 38),
    ], ease="EASE_IN_OUT", shake=0.025, seed=34)
    # E: финал — лицо 1DEX1 (3/4 с юго-востока, чуть снизу — под чёлку), Белый
    # уходит на северо-запад за его спиной; медленный наезд
    look.camera_move(camE, [
        (T_E, (15.7, -29.5, Z + 1.25), (14.0, -27.35, Z + 1.6), 38),
        (F1, (15.5, -29.3, Z + 1.25), (14.0, -27.35, Z + 1.62), 46),
    ], ease="EASE_IN_OUT", shake=0.02, seed=35)
    for fr, cam in ((F0, camA), (T_B, camB), (T_C, camC), (T_D, camD), (T_E, camE)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    return dict(frames=(F0, F1))
