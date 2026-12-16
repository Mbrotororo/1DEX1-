"""Анимация персонажей: позы по ключам, походка, трюки и «слой жизни».

    from mcfilm import anim, character
    ch = character.build("1DEX1", "skins/10_1dex1.png")
    a = anim.Anim(ch)
    a.place(1, (0, 0, 0), turn=0)          # где стоит (м) и куда смотрит (градусы)
    a.pose(1, "idle")                      # готовая поза из POSES
    a.pose(20, {"head": (0, 25, 0)}, reset=False)   # только голова
    f = a.walk(30, [(0, 0, 0), (4, -2, 0)], speed=1.4)   # вернёт кадр конца
    a.flip(f + 5)                          # сальто вперёд
    a.swing(f + 40, "chop")                # удар топором сверху
    a.face(60, brows="angry", mouth=0.4)   # лицо
    a.life(1, 400, seed=3)                 # дыхание, моргание, взгляд, микродвижения

Углы в градусах, как в тестах (ANIMATIONS.md, раздел 1):
    x — наклон вперёд/назад: у рук и ног минус = вперёд, у груди и головы плюс = вперёд;
    y — поворот вокруг своей оси (голова: плюс = влево от персонажа);
    z — наклон вбок (правая рука: минус = в сторону от тела, левая: плюс;
        у ПОДНЯТОЙ вверх руки наоборот — ось z не поворачивается вместе с рукой).
Колено сгибается плюсом по x у leg_lo, локоть — минусом по x у arm_lo.

Кадры: 24 в секунду. Всё «живое» (дыхание, покачивание, шум головы) кладётся
модификаторами F-кривых поверх ключей и не мешает позам.
"""

import bisect
import math
import random

import bpy

from . import sfx
from .character import PX

FPS = 24
# лёжа на спине: голова-куб (8 px) толще тела (4 px), поэтому плечи
# приподняты — тело под 84°, а не 90°, иначе затылок в земле
LIE = -84.0
_CLIMB_DEBUG = False   # отладка climb
R = math.radians

COG_ROT = 'pose.bones["cog"].rotation_euler'
BODY = ["cog", "hips", "chest", "head",
        "arm_up.R", "arm_lo.R", "arm_up.L", "arm_lo.L",
        "leg_up.R", "leg_lo.R", "leg_up.L", "leg_lo.L"]

# ---------------------------------------------------------------------------
# Позы. Значение — (x, y, z) в градусах; "drop" — насколько опустить центр
# тела (px); "lean" — наклон всего тела вокруг центра (градусы по x).
# drop подобран замером (dbg posefloor): нижний угол ног на полу, как у
# стоящего (−0,25 px — второй слой штанов). Ноги-коробки при сгибе почти не
# укорачиваются: их нижние углы опускаются. Больше drop — ноги уходят в пол.
# ---------------------------------------------------------------------------

POSES = {
    "stand": {},
    "idle": {"arm_up.R": (0, 0, -3), "arm_up.L": (0, 0, 3),
             "arm_lo.R": (-6, 0, 0), "arm_lo.L": (-6, 0, 0)},
    "hold": {"arm_up.R": (-18, 0, -3), "arm_lo.R": (-14, 0, 0),
             "arm_up.L": (0, 0, 3), "arm_lo.L": (-6, 0, 0)},
    "guard": {"chest": (6, -12, 0), "head": (-4, 12, 0),
              "arm_up.R": (-38, 0, -10), "arm_lo.R": (-62, 0, 0),
              "arm_up.L": (-30, 0, 18), "arm_lo.L": (-50, 0, 0),
              "leg_up.R": (-16, 0, -4), "leg_lo.R": (24, 0, 0),
              "leg_up.L": (12, 0, 4), "leg_lo.L": (18, 0, 0), "drop": -0.25},
    "crouch": {"chest": (28.6, 0, 0), "head": (-20, 0, 0),
               "arm_up.R": (23, 0, -4), "arm_up.L": (23, 0, 4),
               "leg_up.R": (-55, 0, 0), "leg_lo.R": (85, 0, 0),
               "leg_up.L": (-55, 0, 0), "leg_lo.L": (85, 0, 0), "drop": 2.27},
    "tuck": {"chest": (40, 0, 0), "head": (20, 0, 0),
             "arm_up.R": (-60, 0, -10), "arm_lo.R": (-80, 0, 0),
             "arm_up.L": (-60, 0, 10), "arm_lo.L": (-80, 0, 0),
             "leg_up.R": (-110, 0, -6), "leg_lo.R": (130, 0, 0),
             "leg_up.L": (-110, 0, 6), "leg_lo.L": (130, 0, 0)},
    "point": {"chest": (0, -10, 0), "head": (0, -8, 0),
              "arm_up.R": (-88, 10, -6), "arm_lo.R": (-4, 0, 0),
              "arm_up.L": (0, 0, 4), "arm_lo.L": (-8, 0, 0)},
    # предплечье развёрнуто наружу поворотом плеча вокруг своей оси (Y у arm_up):
    # у arm_lo Y — поворот самого предплечья вокруг своей оси (см. character)
    "shrug": {"head": (-6, 0, 8), "arm_up.R": (-9.2, 29.7, -36.6), "arm_lo.R": (-85, 0, 0),
              "arm_up.L": (-9.2, -29.7, 36.6), "arm_lo.L": (-85, 0, 0)},
    "facepalm": {"head": (22, 0, 0), "chest": (10, 0, 0),
                 "arm_up.R": (-112, 0, 22), "arm_lo.R": (-118, 0, 0),
                 "arm_up.L": (0, 0, 3), "arm_lo.L": (-6, 0, 0)},
    "scratch_head": {"head": (10, 0, -8), "arm_up.R": (-150, 0, -15),
                     "arm_lo.R": (-95, 0, 0), "arm_up.L": (0, 0, 3)},
    "hands_on_hips": {"arm_up.R": (15.5, -39, -47.9), "arm_lo.R": (-95, 0, 0),
                      "arm_up.L": (15.5, 39, 47.9), "arm_lo.L": (-95, 0, 0),
                      "chest": (-4, 0, 0)},
    "salute": {"arm_up.R": (-60, 0, -60), "arm_lo.R": (-125, 0, 0), "head": (-3, 0, 0)},
    "finger_to_lips": {"head": (-3, 0, 0), "arm_up.R": (-58, 0, 20),
                       "arm_lo.R": (-118, 0, 0)},
    "listen": {"head": (6, 0, 12), "arm_up.R": (-60, 0, -10), "arm_lo.R": (-20, 0, 0)},
    "kneel": {"leg_up.R": (-70, 0, 0), "leg_lo.R": (70, 0, 0),
              "leg_up.L": (0, 0, 0), "leg_lo.L": (90, 0, 0),
              "arm_up.R": (-20, 0, -4), "arm_lo.R": (-40, 0, 0), "drop": 3.95},
    "sit": {"leg_up.R": (-90, 0, -4), "leg_lo.R": (85, 0, 0),
            "leg_up.L": (-90, 0, 4), "leg_lo.L": (85, 0, 0),
            "arm_up.R": (-30, 0, -6), "arm_lo.R": (-30, 0, 0),
            "arm_up.L": (-30, 0, 6), "arm_lo.L": (-30, 0, 0), "drop": 6.0},
    "arms_wide": {"arm_up.R": (-20, 0, -70), "arm_lo.R": (-20, 0, 0),
                  "arm_up.L": (-20, 0, 70), "arm_lo.L": (-20, 0, 0), "head": (-8, 0, 0)},
    "cheer": {"arm_up.R": (-170, 0, 20), "arm_lo.R": (-10, 0, 0),
              "arm_up.L": (-170, 0, -20), "arm_lo.L": (-10, 0, 0), "head": (-15, 0, 0)},
    "sad": {"head": (22, 0, 0), "chest": (10, 0, 0),
            "arm_up.R": (4, 0, -1), "arm_up.L": (4, 0, 1)},
    # потягивается и зевает (лицо: mouth=1, lids=0.8)
    "yawn": {"chest": (-8, 0, 0), "head": (-24, 0, 0),
             "arm_up.R": (-165, 0, 10), "arm_lo.R": (-40, 0, 0),
             "arm_up.L": (-165, 0, -10), "arm_lo.L": (-40, 0, 0)},
    # опирается на зубец / парапет руками
    # спит на спине (вместе с tilt(x=-90)): правая рука на груди, левая вдоль тела
    "sleep": {"head": (-6, 10, 0), "arm_up.R": (-28, 0, 14), "arm_lo.R": (-78, 0, 0),
              "arm_up.L": (-6, 0, 8), "arm_lo.L": (-10, 0, 0),
              "leg_up.R": (-10, 0, -6), "leg_lo.R": (14, 0, 0),
              "leg_up.L": (4, 0, 6), "leg_lo.L": (2, 0, 0)},
    # меч двумя руками, как колун (неуклюже): кисти вместе перед животом
    "two_hand": {"chest": (4, 0, 0),
                 "arm_up.R": (-24, 0, 26), "arm_lo.R": (-58, 0, 0),
                 "arm_up.L": (-28, 0, -36), "arm_lo.L": (-52, 0, 0)},
    # замах из-за головы двумя руками. У поднятой выше плеча руки знак z
    # обратный: у правой плюс — наружу (минус сводит кисти над макушкой, и
    # рукоять уходит в голову), у левой — минус
    "two_hand_up": {"chest": (-14, 0, 0), "head": (-8, 0, 0),
                    "arm_up.R": (-168, 0, 8), "arm_lo.R": (-55, 0, 0),
                    "arm_up.L": (-168, 0, -6), "arm_lo.L": (-55, 0, 0),
                    "leg_up.R": (8, 0, 0), "leg_up.L": (-14, 0, 0), "leg_lo.L": (14, 0, 0)},
    # ударил сверху и провалился вперёд
    "two_hand_down": {"chest": (34, 0, 0), "head": (6, 0, 0),
                      "arm_up.R": (-58, 0, 20), "arm_lo.R": (-6, 0, 0),
                      "arm_up.L": (-58, 0, -24), "arm_lo.L": (-6, 0, 0),
                      "leg_up.R": (-28, 0, 0), "leg_lo.R": (34, 0, 0),
                      "leg_up.L": (14, 0, 0), "leg_lo.L": (8, 0, 0), "drop": -0.2},
    # толчок щитом (щит на левой руке): плечо вперёд, рука выпрямлена
    "shield_bash": {"chest": (8, -24, 0), "head": (-4, 20, 0),
                    "arm_up.L": (-82, 0, -14), "arm_lo.L": (-6, 0, 0),
                    "arm_up.R": (-14, 0, -8), "arm_lo.R": (-40, 0, 0),
                    "leg_up.R": (16, 0, 0), "leg_lo.R": (10, 0, 0),
                    "leg_up.L": (-30, 0, 0), "leg_lo.L": (28, 0, 0), "drop": -0.1},
    # отброшен ударом: корпус назад, руки вперёд
    # корпус назад не больше ~16°: сильнее — низ топора за спиной уходит в таз
    "knocked": {"chest": (-16, 0, 0), "head": (-24, 0, 0),
                "arm_up.R": (-75, 0, -30), "arm_lo.R": (-20, 0, 0),
                "arm_up.L": (-75, 0, 30), "arm_lo.L": (-20, 0, 0),
                "leg_up.R": (-32, 0, 0), "leg_lo.R": (10, 0, 0),
                "leg_up.L": (-12, 0, 0)},
    # лежит на спине, раскинув руки (с tilt(x=-90))
    # лежит на спине (наклон LIE): голова не запрокинута — затылок на земле,
    # руки чуть назад — лежат на земле, а не висят над ней
    "sprawl": {"head": (4, 0, 0), "arm_up.R": (6, 0, -62), "arm_lo.R": (-10, 0, 0),
               "arm_up.L": (6, 0, 62), "arm_lo.L": (-10, 0, 0),
               "leg_up.R": (-6, 0, -10), "leg_up.L": (-4, 0, 12)},
    # сидит на земле, упираясь руками сзади
    "sit_ground": {"chest": (-12, 0, 0), "head": (6, 0, 0),
                   "arm_up.R": (28, 0, -18), "arm_lo.R": (-4, 0, 0),
                   "arm_up.L": (28, 0, 18), "arm_lo.L": (-4, 0, 0),
                   "leg_up.R": (-108, 0, -8), "leg_lo.R": (36, 0, 0),
                   "leg_up.L": (-100, 0, 10), "leg_lo.L": (26, 0, 0), "drop": 9.08},
    # смеётся: корпус назад, рука на животе (тряску плечами даёт шот)
    "laugh": {"chest": (-10, 0, 0), "head": (-18, 0, 0),
              "arm_up.R": (-30, 0, 22), "arm_lo.R": (-80, 0, 0),
              "arm_up.L": (0, 0, 6), "arm_lo.L": (-10, 0, 0)},
    "lean": {"chest": (14, 0, 0), "head": (-10, 0, 0),
             "arm_up.R": (-62, 0, 4), "arm_lo.R": (-30, 0, 0),
             "arm_up.L": (-62, 0, -4), "arm_lo.L": (-30, 0, 0)},
}

# крадётся на цыпочках: прибавка к walk(extra=SNEAK), скорость ~0,8
SNEAK = {"chest": (16, 0, 0), "head": (-12, 0, 0), "drop": -0.25,
         "leg_up.R": (-16, 0, 0), "leg_up.L": (-16, 0, 0),
         "leg_lo.R": (26, 0, 0), "leg_lo.L": (26, 0, 0),
         "arm_up.R": (-25, 0, -18), "arm_lo.R": (-60, 0, 0),
         "arm_up.L": (-25, 0, 18), "arm_lo.L": (-60, 0, 0)}

# Удары: список (доля длительности, поза). Поза добавляется к текущей стойке.
SWINGS = {
    # ванильный взмах (ANIMATIONS.md, раздел 4): 7 кадров
    "mc": (7, [(0.0, {}),
               (1 / 7, {"chest": (0, -8, 0), "arm_up.R": (-81, 17, 10)}),
               (2 / 7, {"chest": (0, 2, 0), "arm_up.R": (-75, -4, 18)}),
               (3 / 7, {"chest": (0, 9, 0), "arm_up.R": (-54, -18, 22)}),
               (4 / 7, {"chest": (0, 11.5, 0), "arm_up.R": (-38, -23, 23)}),
               (5 / 7, {"chest": (0, 10, 0), "arm_up.R": (-27, -20, 19)}),
               (6 / 7, {"chest": (0, 6, 0), "arm_up.R": (-15, -12, 12)}),
               (1.0, {})]),
    # топор сверху вниз, как колун: замах за голову, резкий удар, доводка
    "chop": (16, [(0.0, {}),
                  # замах: руки над плечом, а не за затылком (кисть не у головы —
                  # клинку есть куда встать; над головой плюс по z — наружу)
                  (0.40, {"chest": (-12, -6, 0), "head": (-10, 0, 0),
                          "arm_up.R": (-142, 0, 24), "arm_lo.R": (-30, 0, 0),
                          "arm_up.L": (-130, 0, -20), "arm_lo.L": (-40, 0, 0)}),
                  (0.55, {"chest": (22, 0, 0), "head": (8, 0, 0),
                          "arm_up.R": (-70, 0, 18), "arm_lo.R": (-5, 0, 0),
                          "arm_up.L": (-62, 0, -16), "arm_lo.L": (-8, 0, 0),
                          "leg_up.R": (-14, 0, 0), "leg_lo.R": (24, 0, 0),
                          "leg_up.L": (-14, 0, 0), "leg_lo.L": (24, 0, 0)}),
                  (0.70, {"chest": (26, 0, 0), "head": (10, 0, 0),
                          "arm_up.R": (-48, 0, 18), "arm_lo.R": (-4, 0, 0),
                          "arm_up.L": (-44, 0, -16), "arm_lo.L": (-6, 0, 0),
                          "leg_up.R": (-18, 0, 0), "leg_lo.R": (30, 0, 0),
                          "leg_up.L": (-18, 0, 0), "leg_lo.L": (30, 0, 0)}),
                  (1.0, {})]),
    # горизонтальный удар справа налево: замах вправо-назад, проводка на
    # уровне груди (не перед лицом — клинок не проходит сквозь голову)
    "slash": (12, [(0.0, {}),
                   (0.35, {"chest": (4, 38, 0), "head": (0, -18, 0),
                           "arm_up.R": (-62, -30, 55), "arm_lo.R": (-10, 0, 0)}),
                   (0.55, {"chest": (4, -20, 0), "head": (0, 10, 0),
                           "arm_up.R": (-62, 20, -26), "arm_lo.R": (-5, 0, 0)}),
                   (0.75, {"chest": (0, -30, 0), "head": (0, 15, 0),
                           "arm_up.R": (-50, 30, -40), "arm_lo.R": (-12, 0, 0)}),
                   (1.0, {})]),
    # колющий выпад
    # колющий выпад: локоть назад, предплечье вперёд (клинок у пояса смотрит
    # вперёд), затем рука выстреливает вперёд — клинок продолжает руку
    "thrust": (10, [(0.0, {}),
                    # предплечье согнуто не до упора: навершие не упирается в локоть
                    (0.35, {"chest": (-4, -20, 0), "arm_up.R": (40, 0, -8),
                            "arm_lo.R": (-45, 0, 0), "leg_up.R": (10, 0, 0)}),
                    (0.55, {"chest": (16, 10, 0), "arm_up.R": (-70, 0, 6),
                            "arm_lo.R": (10, 0, 0), "leg_up.R": (-40, 0, 0),
                            "leg_lo.R": (30, 0, 0), "leg_up.L": (25, 0, 0), "drop": 0.2}),
                    (1.0, {})]),
}

# желаемый поворот хвата (°, как items.regrip: + — клинок вперёд/вниз от локтя)
# по ходу удара: (t, угол); в начале и в конце удара — 0
SWING_GRIP = {
    "thrust": [(0.2, 60.0), (0.35, 100.0), (0.55, 105.0), (0.8, 60.0)],
}

# ---------------------------------------------------------------------------


def _deg3(v):
    return tuple(R(a) for a in v)


class Anim:
    """Ключи для одного персонажа (character.Character).

    Движения сами отмечают звуки (шаги, прыжки, падения, взмахи): sfx.mark."""

    def __init__(self, ch):
        self.ch = ch
        self.rig = ch.rig
        rig = ch.rig
        if not rig.animation_data:
            rig.animation_data_create()
        if not rig.animation_data.action:
            rig.animation_data.action = bpy.data.actions.new(f"{ch.name}_act")
        self.act = rig.animation_data.action
        # слот сразу и через RNA: иначе, если сцену пересчитали (view_layer.update)
        # до первого ключа, граф зависимостей «не знает», что риг анимирован, и
        # персонаж стоит в начале координат (фонарь в руке так ломал 1DEX1)
        ad = rig.animation_data
        if ad.action_slot is None:
            slot = next((s for s in self.act.slots if s.identifier == "OB" + rig.name), None)
            if slot is None:
                slot = self.act.slots.new(id_type="OBJECT", name=rig.name)
            ad.action_slot = slot
        self._fc = {}
        self.bones = rig.pose.bones
        self.eye_info = getattr(ch, "eye_info", {}) or {}
        self._turn = math.degrees(rig.rotation_euler[2])
        self._loc = tuple(rig.location)
        self._free = []          # кадры, где ноги не прижимаем к опоре (полёт)
        self._rolls = []         # кувырки: (f0, f1, z0, z1) — тело катится по опоре
        self._cog_direct = set()  # кадры ключей вращения cog, поставленных напрямую
        self._posing = False

    # ---- низкий уровень ------------------------------------------------------

    def fcurve(self, path, index, group=""):
        k = (path, index)
        fc = self._fc.get(k)
        if fc is None:
            fc = self.act.fcurve_ensure_for_datablock(self.rig, path, index=index,
                                                      group_name=group)
            self._fc[k] = fc
        return fc

    def key(self, path, index, frame, value, interp="BEZIER", group="", easing=None):
        if path == COG_ROT and index == 0 and not self._posing:
            self._cog_direct.add(frame)
        fc = self.fcurve(path, index, group)
        kp = fc.keyframe_points.insert(frame, value, options={"FAST"})
        kp.interpolation = interp
        if easing:
            kp.easing = easing
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        return kp

    def bone_rot(self, bone, frame, deg, interp="BEZIER", easing=None):
        if bone not in self.bones:
            return
        path = f'pose.bones["{bone}"].rotation_euler'
        for i, a in enumerate(deg):
            self.key(path, i, frame, R(a), interp, bone, easing)

    def bone_loc(self, bone, frame, loc_m, interp="BEZIER"):
        if bone not in self.bones:
            return
        path = f'pose.bones["{bone}"].location'
        for i, v in enumerate(loc_m):
            self.key(path, i, frame, v, interp, bone)

    def bone_scale(self, bone, frame, sc, interp="BEZIER"):
        if bone not in self.bones:
            return
        path = f'pose.bones["{bone}"].scale'
        for i, v in enumerate(sc):
            self.key(path, i, frame, v, interp, bone)

    def _in_spin(self, frame, gap=48):
        """Кадр внутри вращения cog, заданного ключами напрямую (сальто,
        кувырок, полёт): поза там не ставит cog в ноль — иначе оборот
        сжимается в 1–2 кадра (голова под землёй) или крутится назад."""
        fr = sorted(self._cog_direct)
        if len(fr) < 2:
            return False
        a = b = fr[0]
        for f in fr[1:] + [None]:
            if f is not None and f - b <= gap:
                b = f
                continue
            if a < b and a <= frame <= b:
                return True
            if f is not None:
                a = b = f
        return False

    def _wrap_spins(self):
        """Полный оборот cog возвращается в ноль ключом на соседнем кадре:
        участок перед ним — CONSTANT, иначе при 60 к/с (промежуточные кадры)
        тело за долю кадра прокручивается на 360° назад."""
        fc = self._fc.get((COG_ROT, 0))
        if fc is None:
            return
        kps = sorted(fc.keyframe_points, key=lambda k: k.co[0])
        for k1, k2 in zip(kps, kps[1:]):
            if (k2.co[0] - k1.co[0] <= 1.01
                    and abs(k2.co[1] - k1.co[1]) >= math.radians(350.0)):
                k1.interpolation = "CONSTANT"

    def finish(self, ground=True):
        """Пересчитать ручки кривых (вызвать после всех ключей).

        ground=True: на каждом кадре опустить/поднять центр тела так, чтобы
        нижний угол стоп стоял ровно на высоте place (см. ground_contact)."""
        # ключи ставятся с FAST — ручки кривых ещё не посчитаны. Сначала
        # пересчитать, иначе ground_contact видит не те углы ног, что будут
        # в кадре (до 0,7 px разницы на переходах — стопы в полу)
        self._wrap_spins()
        for fc in self._fc.values():
            fc.update()
        if ground:
            self.ground_contact()
        for fc in self._fc.values():
            fc.update()
        if self._rolls:
            self.roll_contact()
            for fc in self._fc.values():
                fc.update()

    def _support_needs(self, solid, f):
        """Кадр f: [(точка мира, на сколько поднять, чтобы она вышла из опоры
        до 0,25 px — как у стоящего)] для вершин меша в блоках/рельефе."""
        sc = bpy.context.scene
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        sink = 0.25 * PX
        out = []
        for ob in self.rig.children:
            if ob.type != "MESH" or ob.hide_render:
                continue
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            m = ev.matrix_world
            for v in me.vertices:
                p = m @ v.co
                if solid.at(p.x, p.y, p.z + sink) is None:
                    continue
                t = 0.01
                while t < 1.5 and solid.at(p.x, p.y, p.z + sink + t) is not None:
                    t += 0.01
                lo, hi = t - 0.01, t
                for _ in range(5):
                    mid = (lo + hi) / 2
                    if solid.at(p.x, p.y, p.z + sink + mid) is None:
                        hi = mid
                    else:
                        lo = mid
                if hi > 0.002:
                    out.append((p, hi))
            ev.to_mesh_clear()
        return out

    def _clearance(self, solid, f, n_low=40):
        """Кадр f: зазор (м) между низом тела и опорой под ним (по n_low самым
        низким вершинам; внешний слой — на 0,25 px в опоре); < 0 — в опоре."""
        sc = bpy.context.scene
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        sink = 0.25 * PX
        pts = []
        for ob in self.rig.children:
            if ob.type != "MESH" or ob.hide_render:
                continue
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            m = ev.matrix_world
            pts += [m @ v.co for v in me.vertices]
            ev.to_mesh_clear()
        best = None
        for p in sorted(pts, key=lambda q: q.z)[:n_low]:
            top = solid.surface_below(p.x, p.y, p.z + 1.5, max_drop=5.0, step=0.02)
            if top is None:
                continue
            g = p.z + sink - top
            best = g if best is None or g < best else best
        return best

    def lift_contact(self, f0, f1, *, smooth=1, passes=2, snap=False):
        """Кувырок, падение, перекат по полу (вращения костей/наклон, у которых
        ось не на опоре): на кадрах f0…f1 корень поднимается ровно настолько,
        чтобы ни одна вершина не была в опоре глубже 0,25 px (блоки и рельеф).
        Огибающая по ±smooth кадрам — без дрожи. Вызывать после finish().
        → наибольший подъём, м."""
        from .solid import Solid
        sc = bpy.context.scene
        keep = sc.frame_current
        solid = Solid()
        fz = self.fcurve("location", 2, "root")
        total = {}
        if snap:
            smooth = 0
        for _ in range(passes):
            need = {}
            for f in range(f0, f1 + 1):
                if snap:
                    # катится по опоре: низ тела ровно на ней (и вниз, если висит)
                    g = self._clearance(solid, f)
                    if g is not None and abs(g) > 0.002:
                        need[f] = -g
                    continue
                pts = self._support_needs(solid, f)
                if pts:
                    need[f] = max(n for _p, n in pts)
            if not need:
                break
            if snap:
                lift = {f: need.get(f, 0.0) for f in range(f0 - 1, f1 + 2)}
            else:
                lift = {f: max(need.get(g, 0.0) for g in range(f - smooth, f + smooth + 1))
                        for f in range(f0 - smooth - 1, f1 + smooth + 2)}
            # ключ на каждом кадре участка (и с нулевым подъёмом — чтобы
            # кривая между новыми ключами не выгибалась)
            vals = {f: fz.evaluate(f) + v for f, v in lift.items()}
            for f, z in vals.items():
                self.key("location", 2, f, z, "BEZIER", "root")
                total[f] = total.get(f, 0.0) + lift[f]
            fz.update()
        sc.frame_set(keep)
        return max((abs(v) for v in total.values()), default=0.0)

    def lie_contact(self, f0, f1, *, min_tilt=45.0, ramp=4, passes=3):
        """Лежит (наклон тела ≥ min_tilt°): ни одна вершина не в опоре глубже
        0,25 px (как у стоящего). Голова Minecraft-персонажа вдвое толще
        туловища, а повёрнутая вбок опускается углом куба ещё ниже: лёжа на
        спине с корнем на полтолщины туловища затылок уходил в землю на 10–30 см.
        Как у настоящего тела: голова лежит на земле, корпус наклонён от ног
        (наклон тела к вертикали — на δ), а если в опоре ноги/таз — корень выше.
        Вызывать после finish(). → (наибольший подъём, наибольший δ°)."""
        from .solid import Solid
        from mathutils import Vector
        sc = bpy.context.scene
        keep = sc.frame_current
        solid = Solid()
        rig = self.rig
        meshes = [ob for ob in rig.children if ob.type == "MESH"]
        sink = 0.25 * PX

        def up_depth(x, y, z):
            if solid.at(x, y, z) is None:
                return 0.0
            t = 0.01
            while t < 1.0 and solid.at(x, y, z + t) is not None:
                t += 0.01
            lo, hi = t - 0.01, t
            for _ in range(5):
                m = (lo + hi) / 2
                if solid.at(x, y, z + m) is None:
                    hi = m
                else:
                    lo = m
            return hi

        fx = self.fcurve("rotation_euler", 0, "root")
        fy = self.fcurve("rotation_euler", 1, "root")
        fz = self.fcurve("location", 2, "root")
        tot_a, tot_d = {}, {}
        for _ in range(passes):
            corr = {}
            for f in range(f0, f1 + 1):
                rx, ry = fx.evaluate(f), fy.evaluate(f)
                if max(abs(math.degrees(rx)), abs(math.degrees(ry))) < min_tilt:
                    continue
                sc.frame_set(f)
                dg = bpy.context.evaluated_depsgraph_get()
                mw = rig.matrix_world
                root = mw.translation.copy()
                ax = mw.to_3x3() @ Vector((0.0, 0.0, 1.0))
                ax.z = 0.0
                if ax.length < 1e-6:
                    continue
                ax.normalize()
                pts = []
                for ob in meshes:
                    if ob.hide_render:
                        continue
                    ev = ob.evaluated_get(dg)
                    me = ev.to_mesh()
                    m = ev.matrix_world
                    for v in me.vertices:
                        p = m @ v.co
                        n = up_depth(p.x, p.y, p.z + sink)
                        if n > 0.002:
                            pts.append((max((p - root).dot(ax), 0.0), n))
                    ev.to_mesh_clear()
                if not pts:
                    continue
                a = max([n for d, n in pts if d < 0.9] or [0.0])
                b = max([(n - a) / d for d, n in pts if d >= 0.9 and n > a] or [0.0])
                corr[f] = (a, min(math.atan(b), math.radians(25.0)))
            if not corr:
                break
            for f, (a, d) in corr.items():
                tot_a[f] = tot_a.get(f, 0.0) + a
                tot_d[f] = tot_d.get(f, 0.0) + d
            # плавные края: кадры рядом с лежачими (падает, встаёт) — по рампе
            fr = sorted(corr)
            vals = {}
            for f in range(max(f0, fr[0] - ramp), min(f1, fr[-1] + ramp) + 1):
                if f in corr:
                    vals[f] = corr[f]
                    continue
                near = [g for g in fr if abs(g - f) <= ramp]
                if not near:
                    continue
                g = min(near, key=lambda g: abs(g - f))
                k = 1.0 - abs(g - f) / (ramp + 1)
                vals[f] = (corr[g][0] * k, corr[g][1] * k)
            new = {}
            for f, (a, d) in vals.items():
                rx, ry = fx.evaluate(f), fy.evaluate(f)
                if abs(rx) >= abs(ry):
                    rx -= math.copysign(d, rx)
                else:
                    ry -= math.copysign(d, ry)
                new[f] = (rx, ry, fz.evaluate(f) + a)
            for f, (rx, ry, z) in new.items():
                self.key("rotation_euler", 0, f, rx, "BEZIER", "root")
                self.key("rotation_euler", 1, f, ry, "BEZIER", "root")
                self.key("location", 2, f, z, "BEZIER", "root")
            for fc in (fx, fy, fz):
                fc.update()
        sc.frame_set(keep)
        return (max(tot_a.values(), default=0.0),
                math.degrees(max(tot_d.values(), default=0.0)))

    def roll_contact(self):
        """Кувырок: тело катится по опоре, а не проходит сквозь неё. На каждом
        кадре кувырка — самая низкая вершина меша (по-настоящему, после костей);
        если она ниже опоры (z от place до place с dz — по прямой), корень
        поднимается на эту разницу."""
        sc = bpy.context.scene
        keep = sc.frame_current
        meshes = [ob for ob in self.rig.children if ob.type == "MESH"]
        lifts = {}
        for f0, f1, z0, z1 in self._rolls:
            for f in range(f0, f1 + 1):
                sc.frame_set(f)
                dg = bpy.context.evaluated_depsgraph_get()
                lo = None
                for ob in meshes:
                    if ob.hide_render:
                        continue
                    ev = ob.evaluated_get(dg)
                    me = ev.to_mesh()
                    mw = ev.matrix_world
                    for v in me.vertices:
                        z = (mw @ v.co).z
                        lo = z if lo is None or z < lo else lo
                    ev.to_mesh_clear()
                if lo is None:
                    continue
                base = z0 + (z1 - z0) * (f - f0) / max(f1 - f0, 1)
                # как у стоящего: внешний слой штанов на 0,25 px в опоре
                need = base - lo - 0.25 * PX
                if need > 0.003:
                    lifts[f] = max(lifts.get(f, 0.0), need)
        fz = self._fc.get(("location", 2))
        if fz is not None and lifts:
            # ключ на каждом кадре кувырка: подъём ровно там, где нужен
            vals = {f: fz.evaluate(f) + lifts.get(f, 0.0)
                    for f0, f1, _z0, _z1 in self._rolls for f in range(f0, f1 + 1)}
            for f, v in vals.items():
                self.key("location", 2, f, v, "BEZIER", "root")
        sc.frame_set(keep)
        self.roll_lift = max(lifts.values()) if lifts else 0.0

    def free(self, f0, f1):
        """Не прижимать ноги к опоре на кадрах f0..f1 (висит, сидит на краю,
        ноги болтаются, полёт)."""
        self._free.append((f0, f1))

    def ground_contact(self, full_px=2.0, none_px=4.5):
        """Ноги на опоре на каждом кадре — и в позах, и в переходах между ними.

        Позы задают углы ног и drop (насколько опустить центр тела), но между
        ключами углы и drop интерполируются по-разному: ноги-коробки укорачиваются
        как (1 − cos угла), а drop — линейно, и посреди перехода стопы уходят в пол.
        Здесь по кривым (без пересчёта сцены) считаем прямую кинематику ног
        с настоящими вершинами коробок и подбираем высоту кости cog так, чтобы
        самая низкая вершина ног была на высоте place − 0,25 px (второй слой
        штанов, как у стоящего).

        Не трогаем кадры: наклон тела больше 20° (лежит, ныряет, падает),
        вращение cog больше 25° (сальто, кувырок), полёт прыжка и free().
        Если нужная высота отличается от заданной позой больше чем на none_px —
        это задумано (сидит на краю, ноги висят): плавно отпускаем от full_px."""
        from mathutils import Euler, Matrix, Vector
        rig, arm = self.rig, self.rig.data
        legs = ["leg_up.R", "leg_lo.R", "leg_up.L", "leg_lo.L"]
        chain = ["root", "cog", "hips"] + legs
        if any(b not in arm.bones for b in chain):
            return
        # вершины ног в покое (пространство рига)
        verts = {b: [] for b in legs}
        for ob in rig.children:
            if ob.type != "MESH" or not ob.vertex_groups:
                continue
            names = {g.index: g.name for g in ob.vertex_groups}
            for v in ob.data.vertices:
                if not v.groups:
                    continue
                g = max(v.groups, key=lambda g: g.weight)
                n = names.get(g.group)
                if n in verts:
                    verts[n].append(ob.matrix_parent_inverse @ ob.matrix_basis @ v.co)
        if not any(verts.values()):
            return
        rest = {b: arm.bones[b].matrix_local.copy() for b in chain}
        parent = {b: (arm.bones[b].parent.name if arm.bones[b].parent else None)
                  for b in chain}

        def fc_of(path, i):
            return self._fc.get((path, i))

        cog_y = fc_of('pose.bones["cog"].location', 1)
        frames = [kp.co[0] for fc in self._fc.values() for kp in fc.keyframe_points]
        if not frames:
            return
        f0, f1 = int(math.floor(min(frames))), int(math.ceil(max(frames)))
        if cog_y is None:
            cog_y = self.fcurve('pose.bones["cog"].location', 1, "cog")
            cog_y.keyframe_points.insert(f0, 0.0, options={"FAST"})

        def val(path, i, f, default=0.0):
            fc = fc_of(path, i)
            return fc.evaluate(f) if fc is not None else default

        def keys_only(fc, f):
            mods = [m for m in fc.modifiers if not m.mute]
            for m in mods:
                m.mute = True
            v = fc.evaluate(f)
            for m in mods:
                m.mute = False
            return v

        def free(f):
            return any(a <= f <= b for a, b in self._free)

        # кадры поз (ключи опускания): на них видно, задумана ли поза на опоре
        keyed = sorted({int(round(kp.co[0])) for kp in cog_y.keyframe_points})
        out, corr, wraw = {}, {}, {}
        for f in range(f0, f1 + 1):
            total = cog_y.evaluate(f)
            base = keys_only(cog_y, f)
            out[f] = base
            if free(f):
                continue
            tx = val("rotation_euler", 0, f, rig.rotation_euler[0])
            ty = val("rotation_euler", 1, f, rig.rotation_euler[1])
            if abs(tx) > R(20) or abs(ty) > R(20):
                continue
            # сальто кончается на 360°: это снова стоя
            cr = val('pose.bones["cog"].rotation_euler', 0, f)
            if abs((cr + math.pi) % (2 * math.pi) - math.pi) > R(25):
                continue
            # прямая кинематика: кость cog без опускания (loc y = 0)
            pm = {}
            for b in chain:
                loc = Vector([val(f'pose.bones["{b}"].location', i, f) for i in range(3)])
                if b == "cog":
                    loc.y = 0.0
                rot = Euler([val(f'pose.bones["{b}"].rotation_euler', i, f) for i in range(3)],
                            "XYZ")
                basis = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
                pr = parent[b]
                if pr is None:
                    pm[b] = rest[b] @ basis
                else:
                    pm[b] = pm[pr] @ (rest[pr].inverted() @ rest[b]) @ basis
            tilt = Euler((tx, ty, 0.0), "XYZ").to_matrix()
            low = min((tilt @ (pm[b] @ rest[b].inverted() @ co)).z
                      for b in legs for co in verts[b])
            up = (tilt @ Vector((0, 0, 1))).z        # куда двигает cog loc y
            need = (-0.25 * PX - low) / max(up, 0.3)
            diff = abs(need - total) / PX
            wraw[f] = 1.0 if diff <= full_px else max(0.0, (none_px - diff) / (none_px - full_px))
            corr[f] = need - total
        # Между ключами углы ног и опускание интерполируются по-разному, и
        # посреди перехода разница «нужно − задано» бывает в 2–4 px, хотя обе
        # позы стоят на опоре: такой кадр нельзя отпускать — стопы уйдут в пол.
        # Поэтому доля прижима не меньше той, что даёт линия между позами.
        for f, c in corr.items():
            w = wraw[f]
            i = bisect.bisect_left(keyed, f)
            kp = keyed[i - 1] if i > 0 else None
            kn = keyed[i] if i < len(keyed) else None
            if kn == f:
                kp = None
            if kp is not None and kn is not None and kp in wraw and kn in wraw:
                t = (f - kp) / (kn - kp)
                w = max(w, wraw[kp] + (wraw[kn] - wraw[kp]) * t)
            if w <= 0:
                continue
            out[f] = out[f] + w * c
        for f, v in out.items():
            kp = cog_y.keyframe_points.insert(f, v, options={"FAST"})
            kp.interpolation = "LINEAR"

    # ---- положение в мире ----------------------------------------------------

    def place(self, frame, loc=None, turn=None, interp="BEZIER"):
        """loc — (x, y, z) ног в метрах; turn — куда смотрит, градусы (0 = -Y)."""
        if loc is not None:
            self._loc = tuple(loc)
            for i, v in enumerate(loc):
                self.key("location", i, frame, v, interp, "root")
        if turn is not None:
            self._turn = turn
            self.key("rotation_euler", 2, frame, R(turn), interp, "root")

    def tilt(self, frame, x=0.0, y=0.0, interp="BEZIER"):
        """Наклон всего тела (градусы): x=-90 — лежит на спине, x=90 — ничком,
        y=±90 — на боку. Ось вращения — у ног, поэтому для «лёжа» поднимите
        loc по z на полтолщины тела (≈0,12 м)."""
        self.key("rotation_euler", 0, frame, R(x), interp, "root")
        self.key("rotation_euler", 1, frame, R(y), interp, "root")

    @staticmethod
    def heading(dx, dy):
        """Угол turn (градусы), чтобы смотреть в направлении (dx, dy)."""
        return math.degrees(math.atan2(dx, -dy))

    # ---- позы ----------------------------------------------------------------

    def pose(self, frame, pose, *, reset=True, interp="BEZIER", easing=None, extra=None):
        """pose — имя из POSES или dict. reset=True: кости, которых нет в позе, в ноль."""
        p = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
        if extra:
            p = _add(p, extra)
        drop = p.pop("drop", None)
        spin = self._in_spin(frame)
        self._posing = True
        try:
            for b in BODY:
                if b == "cog" and spin:
                    continue
                if b in p:
                    self.bone_rot(b, frame, p[b], interp, easing)
                elif reset:
                    self.bone_rot(b, frame, (0, 0, 0), interp, easing)
        finally:
            self._posing = False
        if drop is not None or reset:
            # кость cog смотрит вверх: её локальная ось Y — мировая Z
            self.bone_loc("cog", frame, (0, -(drop or 0) * PX, 0), interp)
        return frame

    def hold(self, f0, f1, pose, **kw):
        self.pose(f0, pose, **kw)
        self.pose(f1, pose, **kw)
        return f1

    # ---- лицо ----------------------------------------------------------------

    def blink(self, frame, closed=3):
        for s in ("R", "L"):
            b = f"lid.{s}"
            self.bone_scale(b, frame, (1, 0.001, 1))
            self.bone_scale(b, frame + 2, (1, 1, 1))
            self.bone_scale(b, frame + 2 + closed - 1, (1, 1, 1))
            self.bone_scale(b, frame + 2 + closed + 2, (1, 0.001, 1))

    def lids(self, frame, amount, interp="BEZIER", side=None):
        """0 — глаза открыты, 1 — закрыты, 0.5 — прищур. side="R"/"L" — один глаз."""
        for s in ((side,) if side else ("R", "L")):
            self.bone_scale(f"lid.{s}", frame, (1, max(amount, 0.001), 1), interp)

    def look(self, frame, side):
        """Зрачки: side = -1 вправо (от персонажа), 0 по центру, +1 влево. Мгновенно."""
        for i, s in ((0, "R"), (1, "L")):
            inf = self.eye_info.get(i)
            if not inf:
                continue
            w = inf.get("w", 2)
            target = {-1: 0, 0: inf["col"], 1: w - 1}[side]
            dx = (target - inf["col"]) * PX
            self.bone_loc(f"eye.{s}", frame, (dx, 0, 0), "CONSTANT")

    def face(self, frame, *, brows=None, mouth=None, lids=None, interp="BEZIER"):
        """brows: "up" | "down" | "angry" | "sad" | "one_up" | 0 (обычно).
        mouth: 0..1 (раскрыт). lids: 0..1."""
        if brows is not None:
            up, tilt_r, tilt_l, one = 0.0, 0.0, 0.0, False
            if brows == "up":
                up = 0.7
            elif brows == "down":
                up = -0.4
            elif brows == "angry":
                up, tilt_r, tilt_l = -0.3, -14, 14
            elif brows == "sad":
                up, tilt_r, tilt_l = 0.2, 14, -14
            elif brows == "one_up":
                one = True
            for s, tilt in (("R", tilt_r), ("L", tilt_l)):
                u = 0.8 if (one and s == "L") else up
                self.bone_loc(f"brow.{s}", frame, (0, u * PX, 0), interp)
                self.bone_rot(f"brow.{s}", frame, (0, 0, tilt), interp)
        if mouth is not None:
            self.bone_scale("mouth", frame, (1, max(mouth, 0.001), 1), interp)
        if lids is not None:
            self.lids(frame, lids, interp)

    # ---- удары ---------------------------------------------------------------

    def swing(self, frame, kind="mc", base="hold", speed=1.0):
        """Удар. Возвращает кадр конца. base — стойка, к которой прибавляется удар."""
        n, keys = SWINGS[kind]
        n = max(4, round(n / speed))
        basep = dict(POSES[base]) if isinstance(base, str) else dict(base)
        last = frame
        hold = POSES["hold"]
        # желаемый хват предмета в правой руке по ходу удара (grip.settle):
        # в выпаде клинок продолжает руку, а не торчит вверх
        if kind in SWING_GRIP:
            pref = list(self.rig.get("grip_pref_R", []))
            for t, ang in [(0.0, 0.0)] + SWING_GRIP[kind] + [(1.0, 0.0)]:
                pref += [float(frame + round(t * n)), float(ang)]
            self.rig["grip_pref_R"] = pref
        # свист взмаха (во время замаха — как в игре)
        sfx.mark(self.rig, frame + round(0.25 * n), "swing", amp=0.35 if kind == "mc" else 1.0)
        for t, d in keys:
            f = frame + round(t * n)
            if f == last and t > 0:
                f += 1
            p = _add(basep, d)
            # руки в ударе — от стойки «hold», а не от base: удар из «guard»
            # (рука уже поднята и согнута) иначе уводит клинок за голову
            for b, v in d.items():
                if b.startswith("arm_"):
                    h = hold.get(b, (0.0, 0.0, 0.0))
                    p[b] = tuple(h[i] + v[i] for i in range(3))
            self.pose(f, p, easing="EASE_OUT" if t > 0.3 else "EASE_IN")
            last = f
        return last

    # ---- трюки ---------------------------------------------------------------

    def jump(self, frame, height=1.2, dist=0.0, dur=None, land_pose="idle", spin=0.0,
             tuck=False, dz=0.0):
        """Прыжок от текущего place: вверх на height м, вперёд на dist м.
        spin — сальто: градусы вокруг центра тела (360 = вперёд, -360 = назад).
        dz — приземлиться выше/ниже (спрыгнуть с сена, запрыгнуть на телегу)."""
        g = 9.81 * 1.6       # «киношная» гравитация: прыжки бодрее
        t_air = 2 * math.sqrt(2 * height / g) if dur is None else dur / FPS
        n_air = max(6, round(t_air * FPS))
        x0, y0, z0 = self._loc
        a = R(self._turn)
        fx, fy = math.sin(a), -math.cos(a)
        # присед перед толчком
        self.pose(frame, "idle")
        self.pose(frame + 4, "crouch")
        f_off = frame + 6
        for k in range(n_air + 1):
            t = k / n_air
            z = z0 + dz * t + 4 * height * t * (1 - t)
            self.place(f_off + k, (x0 + fx * dist * t, y0 + fy * dist * t, z), interp="LINEAR")
        if spin:
            # сначала оборот, потом позы: внутри оборота позы cog не трогают
            # (раньше «группировка» и приземление ставили cog в ноль — сальто
            # не было вовсе)
            path = COG_ROT
            self.key(path, 0, f_off, 0.0, "BEZIER", "cog", "EASE_IN_OUT")
            # 360° держим до следующего кадра (CONSTANT): иначе между приземлением
            # и следующим кадром кость «откручивается» назад — размытие в final
            self.key(path, 0, f_off + n_air, R(spin), "CONSTANT", "cog")
            self.key(path, 0, f_off + n_air + 1, 0.0, "CONSTANT", "cog")
        if tuck or spin:
            self.pose(f_off + 2, "tuck", interp="BEZIER")
            self.pose(f_off + n_air - 3, "tuck")
        f_land = f_off + n_air
        self._free.append((f_off + 1, f_land - 1))
        sfx.mark(self.rig, f_off, "jump")
        sfx.mark(self.rig, f_land, "land", amp=min(1.0, 0.5 + height * 0.4 - min(dz, 0) * 0.3))
        self.pose(f_land, "crouch", reset=True)
        self.pose(f_land + 6, land_pose)
        self._loc = (x0 + fx * dist, y0 + fy * dist, z0 + dz)
        return f_land + 6

    def hop_down(self, frame, dist, dz, *, height=0.5, n_air=16, land_pose="idle",
                 override=None):
        """Спрыгнуть с уступа (ступени, телеги) вперёд на dist м и вниз на dz (< 0).
        В отличие от jump(dz=...) — сначала вперёд и чуть вверх (ступни проходят
        над краем уступа), потом вниз: у jump с dz < 0 тело сразу идёт вниз и ноги
        проходят сквозь край. override — кости, которые держат позу весь прыжок
        (рука с фонарём). Возвращает кадр, когда он снова стоит."""
        x0, y0, z0 = self._loc
        fx, fy = self._fwd()

        def ov(p):
            if not override:
                return p
            q = dict(POSES[p]) if isinstance(p, str) else dict(p)
            q.update(override)
            return q

        self.pose(frame, ov("idle"))
        self.pose(frame + 4, ov("crouch"))
        f_off = frame + 6
        for k in range(n_air + 1):
            t = k / n_air
            u = math.sin(math.pi * t / 2)                 # вперёд — сразу, к концу тише
            z = z0 + height * math.sin(math.pi * t) + dz * t * t
            self.place(f_off + k, (x0 + fx * dist * u, y0 + fy * dist * u, z), interp="LINEAR")
        self.pose(f_off + 3, ov({"leg_up.R": (-40, 0, 0), "leg_lo.R": (60, 0, 0),
                                 "leg_up.L": (-30, 0, 0), "leg_lo.L": (50, 0, 0),
                                 "arm_up.R": (-30, 0, -20), "arm_up.L": (-30, 0, 20)}),
                  easing="EASE_OUT")
        self.pose(f_off + n_air - 4, ov({"arm_up.R": (-40, 0, -25), "arm_up.L": (-40, 0, 25)}))
        f_land = f_off + n_air
        self._free.append((f_off + 1, f_land - 1))
        sfx.mark(self.rig, f_off, "jump", amp=0.6)
        sfx.mark(self.rig, f_land, "land", amp=min(1.0, 0.5 - dz * 0.4))
        self.pose(f_land, ov("crouch"), reset=True)
        self.pose(f_land + 6, ov(land_pose))
        self._loc = (x0 + fx * dist, y0 + fy * dist, z0 + dz)
        return f_land + 6

    def hop_to(self, frame, q, *, height=0.32, n_air=9, crouch=3, extra=None, override=None,
               turn_rate=720.0):
        """Запрыгнуть на блок (ступень) в точку q = (x, y, z ног): как автопрыжок в
        игре. Сначала вверх, вперёд — когда ноги уже выше края: ступни
        перелетают над ребром блока с запасом (ноги поджаты).
        Возвращает кадр, когда он снова стоит."""
        x0, y0, z0 = self._loc
        x1, y1, z1 = q
        dz = z1 - z0
        want = self.heading(x1 - x0, y1 - y0)
        turn = self._turn + ((want - self._turn + 180) % 360 - 180)
        base = dict(extra or {})
        crouch_p = {**POSES["crouch"], **base, **(override or {})}
        self.pose(frame + crouch, crouch_p, easing="EASE_OUT")
        f_off = frame + crouch
        self.place(f_off, (x0, y0, z0), turn, interp="LINEAR")
        for k in range(1, n_air + 1):
            t = k / n_air
            s = t * t * (3 - 2 * t)
            z = z0 + dz * s + 4 * height * t * (1 - t)
            u = t ** 2.2                       # вперёд — с запозданием
            self.place(f_off + k, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z), turn,
                       interp="LINEAR")
        tuck = {"chest": (16, 0, 0), **base, **(override or {}),
                "leg_up.R": (-62, 0, 0), "leg_lo.R": (88, 0, 0),
                "leg_up.L": (-56, 0, 0), "leg_lo.L": (82, 0, 0)}
        self.pose(f_off + 3, tuck, easing="EASE_OUT")
        self.pose(f_off + n_air - 2, tuck)
        f_land = f_off + n_air
        self._free.append((f_off + 1, f_land - 1))
        sfx.mark(self.rig, f_off, "jump", amp=0.5)
        sfx.mark(self.rig, f_land, "land", amp=0.45)
        self.pose(f_land, crouch_p)
        self._turn = turn
        self._loc = (x1, y1, z1)
        return f_land + 3

    def flip(self, frame, height=1.6, dist=1.5, back=False, dz=0.0):
        return self.jump(frame, height=height, dist=dist, spin=-360 if back else 360,
                         tuck=True, dz=dz)

    def roll(self, frame, dist=2.5, dur=16, dz=0.0):
        """Кувырок вперёд по земле (dz — скатиться ниже: с сена, с крыши)."""
        x0, y0, z0 = self._loc
        a = R(self._turn)
        fx, fy = math.sin(a), -math.cos(a)
        self.pose(frame, "crouch")
        sfx.mark(self.rig, frame + 4, "roll")
        sfx.mark(self.rig, frame + dur, "step", amp=0.8)
        path = COG_ROT
        # оборот — ключами cog напрямую; позы внутри него cog не трогают
        # (раньше «группировка» ставила cog в ноль, и весь оборот шёл за
        # 2 кадра (dur−3 … dur−1) — на полуобороте голова была под землёй)
        self.key(path, 0, frame + 2, 0.0, "BEZIER", "cog")
        self.key(path, 0, frame + dur - 1, R(360), "CONSTANT", "cog")
        self.key(path, 0, frame + dur, 0.0, "CONSTANT", "cog")
        self.pose(frame + 3, "tuck", extra={"drop": 6})
        self.pose(frame + dur - 3, "tuck", extra={"drop": 6})
        self._rolls.append((frame + 2, frame + dur, z0, z0 + dz))
        self.place(frame + 2, (x0, y0, z0), interp="LINEAR")
        self.place(frame + dur, (x0 + fx * dist, y0 + fy * dist, z0 + dz))
        self.pose(frame + dur, "crouch")
        self.pose(frame + dur + 6, "idle")
        self._loc = (x0 + fx * dist, y0 + fy * dist, z0 + dz)
        return frame + dur + 6

    # ---- падения -------------------------------------------------------------

    def _fwd(self):
        a = R(self._turn)
        return math.sin(a), -math.cos(a)

    def fall_back(self, frame, dist=1.2, dur=10, land_pose="sprawl", height=0.3):
        """Сбит с ног: отлетает назад на dist м и падает навзничь (на спину).
        Ось наклона — у ног, поэтому тело ложится головой назад. Возвращает
        кадр, когда лёг (с небольшим отскоком после)."""
        x0, y0, z0 = self._loc
        fx, fy = self._fwd()
        self.pose(frame, "knocked", easing="EASE_OUT")
        for k in range(dur + 1):
            t = k / dur
            z = z0 + height * 4 * t * (1 - t) + 0.12 * t     # подлёт + полтолщины тела
            self.place(frame + k, (x0 - fx * dist * t, y0 - fy * dist * t, z), interp="LINEAR")
            self.tilt(frame + k, x=-8 * min(1, 4 * t) + (LIE + 8) * t * t, interp="LINEAR")
        f = frame + dur
        sfx.mark(self.rig, f, "fall")
        self.pose(f, land_pose)
        self.tilt(f + 3, x=LIE + 8)                           # отскок о землю
        self.place(f + 3, (x0 - fx * dist, y0 - fy * dist, z0 + 0.16))
        self.tilt(f + 6, x=LIE)
        self.place(f + 6, (x0 - fx * dist, y0 - fy * dist, z0 + 0.12))
        self._loc = (x0 - fx * dist, y0 - fy * dist, z0)
        return f + 6

    def fall_sit(self, frame, dist=0.6, dur=8):
        """Отброшен и сел на землю (на пятую точку). Возвращает кадр, когда сел."""
        x0, y0, z0 = self._loc
        fx, fy = self._fwd()
        self.pose(frame, "knocked", easing="EASE_OUT")
        self.place(frame, (x0, y0, z0))
        self.place(frame + dur, (x0 - fx * dist, y0 - fy * dist, z0), interp="BEZIER")
        sfx.mark(self.rig, frame + dur, "sit")
        self.pose(frame + dur, "sit_ground", extra={"chest": (-4, 0, 0), "head": (-12, 0, 0)})
        self.pose(frame + dur + 4, "sit_ground", extra={"chest": (6, 0, 0), "head": (8, 0, 0)})
        self.pose(frame + dur + 8, "sit_ground")
        self._loc = (x0 - fx * dist, y0 - fy * dist, z0)
        return frame + dur + 8

    def get_up(self, frame, dur=30, *, lying=True, end_pose="idle"):
        """Встаёт с земли. lying=True — лежит на спине (после fall_back):
        садится, подтягивает ноги, встаёт. lying=False — уже сидит (fall_sit).
        Таз при этом остаётся на месте: ноги (точка опоры) сдвигаются."""
        x0, y0, z0 = self._loc
        fx, fy = self._fwd()
        L = 12 * PX
        f = frame
        if lying:
            fs = frame + round(dur * 0.4)
            self.tilt(frame, LIE)
            self.place(frame, (x0, y0, z0 + 0.12))
            self.pose(frame, "sprawl")
            # садится: таз неподвижен, значит «ноги» корня уходят назад на длину ноги
            sx, sy = x0 - fx * L, y0 - fy * L
            self.tilt(fs, 0)
            self.place(fs, (sx, sy, z0))
            self.pose(fs, "sit_ground", extra={"chest": (10, 0, 0)})
            x0, y0 = sx, sy
            f = fs
        f_c = f + round(dur * 0.3)
        self.pose(f_c, "crouch", extra={"arm_up.R": (-40, 0, 0), "arm_up.L": (-40, 0, 0)})
        f_e = max(f_c + 6, frame + dur)
        sfx.mark(self.rig, f_c, "step", amp=0.5)
        sfx.mark(self.rig, f_e, "step", amp=0.6)
        self.pose(f_e, end_pose)
        self._loc = (x0, y0, z0)
        return f_e

    def shake_head(self, frame, times=3, amp=18, period=8, base=None):
        """Медленно качает головой «нет» (поверх позы base, если она дана)."""
        base = dict(base or {})
        hy = base.get("head", (0, 0, 0))
        for k in range(times * 2 + 1):
            yaw = 0 if k in (0, times * 2) else (amp if k % 2 else -amp)
            p = dict(base, head=(hy[0], hy[1] + yaw, hy[2]))
            self.pose(frame + k * period // 2, p)
        return frame + times * period

    # ---- смех ---------------------------------------------------------------

    def laugh(self, f0, f1, style="belly", seed=0, period=4, strength=1.0):
        """Смеётся: плечи и голова трясутся. style: "belly" — рука на животе,
        "point" — показывает пальцем (правой), "bend" — согнулся пополам,
        "slap" — хлопает себя по колену."""
        rnd = random.Random(seed)
        base = dict(POSES["laugh"])
        if style == "point":
            base.update({"arm_up.R": (-86, 0, -8), "arm_lo.R": (-4, 0, 0),
                         "arm_up.L": (-30, 0, -22), "arm_lo.L": (-80, 0, 0)})
        elif style == "bend":
            base.update({"chest": (34, 0, 0), "head": (-22, 0, 0),
                         "arm_up.R": (-34, 0, 18), "arm_lo.R": (-60, 0, 0),
                         "arm_up.L": (-34, 0, -18), "arm_lo.L": (-60, 0, 0),
                         "leg_up.R": (-10, 0, 0), "leg_lo.R": (16, 0, 0),
                         "leg_up.L": (-10, 0, 0), "leg_lo.L": (16, 0, 0), "drop": 0.0})
        elif style == "slap":
            base.update({"chest": (20, 0, 0), "head": (-14, 0, 0),
                         "arm_up.R": (-26, 0, 6), "arm_lo.R": (-30, 0, 0)})
        self.pose(f0, base)
        self.face(f0, mouth=0.8, brows="up", lids=0.35)
        f, k = f0 + 2, 0
        while f < f1 - 2:
            amp = 4.5 * strength * rnd.uniform(0.7, 1.25)
            sg = 1 if k % 2 else -1
            ex = {"chest": (sg * amp, 0, 0), "head": (-sg * amp * 0.9, 0, 0), "drop": 0.25 * sg}
            if style == "slap" and k % 4 == 0:
                ex["arm_up.R"], ex["arm_lo.R"] = (-30, 0, 0), (-50, 0, 0)
                sfx.at(f + 1, "synth/clap", obj=self.rig, vol=0.3 * strength, pitch=0.75)
            metal = self.rig.get("armor_metal", "")
            if metal and k % 3 == 0:                 # броня звякает в такт смеху
                sfx.at(f, f"item/armor/equip_{metal}", obj=self.rig, vol=0.08 * strength,
                       pitch=1.2)
            self.pose(f, base, extra=ex)
            if k % 3 == 0:
                self.face(f, mouth=rnd.uniform(0.6, 1.0))
            f += period + rnd.choice((0, 0, 1))
            k += 1
        self.pose(f1, base)
        return f1

    # ---- ходьба --------------------------------------------------------------

    def walk(self, frame, pts, speed=1.4, *, ease=0.35, arms=True, hold_item=False,
             turn_rate=360.0, look_ahead=True, extra=None, override=None):
        """Идёт (или бежит при speed > 3.5) по ломаной pts [(x, y, z), ...].
        Возвращает кадр, в который остановился.
        extra — поза, которая прибавляется к каждому шагу (SNEAK — крадётся);
        override — кости, которые не качаются, а держат позу (бежит с мечом над головой)."""
        pts = [tuple(p) for p in pts]
        segs = []
        total = 0.0
        for p, q in zip(pts, pts[1:]):
            d = math.dist(p[:2], q[:2])
            segs.append((total, d, p, q))
            total += d
        if total < 1e-6:
            return frame
        v = speed
        ta = min(ease, total / v / 2)
        T = total / v + ta
        n = max(2, round(T * FPS))
        run = speed > 3.5
        cyc = min(max(0.55 * math.sqrt(4.3 / v), 0.45), 1.25)
        stride = v * cyc
        leg_a = min(80.0, 1.15 * math.degrees(math.asin(min(stride / (4 * 0.70), 0.95))))
        arm_a = leg_a * (0.72 if arms else 0.15) * (0.5 if hold_item else 1.0)
        knee_a = 35 + (40 if run else 0)
        lean = 9 if run else 2
        elbow = -55 if run else -10

        def s_of(t):
            if t < ta:
                return v * t * t / (2 * ta)
            if t > T - ta:
                r = T - t
                return total - v * r * r / (2 * ta)
            return v * (t - ta / 2)

        def at(s):
            for s0, d, p, q in segs:
                if s <= s0 + d or (s0, d, p, q) == segs[-1]:
                    u = 0 if d == 0 else min(max((s - s0) / d, 0), 1)
                    return tuple(p[i] + (q[i] - p[i]) * u for i in range(3)), (q[0] - p[0], q[1] - p[1])
            return pts[-1], (0, -1)

        def falls(sv):        # номер последнего шага (стопа на земле) к пути sv
            return math.floor((sv / stride - 0.25) * 2) if sv >= 0.25 * stride else -1

        last_fall = -1
        turn = self._turn
        for k in range(n + 1):
            t = k / FPS
            s = s_of(min(t, T))
            pos, dirv = at(s)
            want = self.heading(*dirv)
            dd = (want - turn + 180) % 360 - 180
            turn += max(-turn_rate / FPS, min(turn_rate / FPS, dd))
            f = frame + k
            self.place(f, pos, turn, interp="LINEAR")
            amp = min(1.0, (s_of(min(t + 1 / FPS, T)) - s) * FPS / v) if k < n else 0.0
            j = falls(s)
            if j > last_fall:     # стопа встала: шаг (на максимуме размаха ноги)
                sfx.mark(self.rig, f, "run" if run else "step", side="RL"[j % 2],
                         amp=max(0.35, amp) * (0.25 if extra is SNEAK else 1.0))
                last_fall = j
            if k == n and n > 4:  # остановился: приставил ногу
                sfx.mark(self.rig, f, "step", amp=0.45)
            ph = 2 * math.pi * s / stride
            sn, cs = math.sin(ph), math.cos(ph)
            p = {
                "leg_up.R": (-leg_a * amp * sn, 0, 0),
                "leg_up.L": (leg_a * amp * sn, 0, 0),
                "leg_lo.R": (knee_a * amp * max(0.0, cs) ** 1.5, 0, 0),
                "leg_lo.L": (knee_a * amp * max(0.0, -cs) ** 1.5, 0, 0),
                "arm_up.R": (arm_a * amp * sn - (18 if hold_item else 0), 0, -3),
                "arm_up.L": (-arm_a * amp * sn, 0, 3),
                "arm_lo.R": (elbow * (0.4 + 0.6 * amp) - (14 if hold_item else 0), 0, 0),
                "arm_lo.L": (elbow * (0.4 + 0.6 * amp), 0, 0),
                "chest": (lean * amp, 5 * amp * sn, 0),
                "head": (-lean * amp * 0.6, -5 * amp * sn, 0),
                "drop": 0.45 * amp * (1 - math.cos(2 * ph)) / 2 * (2 if run else 1),
            }
            if extra:
                p = _add(p, extra)
            if override:
                p.update(override)
            self.pose(f, p)
        self._turn = turn
        self._loc = pts[-1]
        return frame + n

    def climb(self, f0, f1, treads, *, first="R", ahead=0.30, behind=0.0, lift=0.06,
              lean=16.0, blend=3, start=None, back=0.05):
        """Бег по ступеням: стопы встают НА ступени, а не в них.

        Корень (place) уже двигает walk; здесь на кадрах f0..f1 поверх него
        ставятся ноги и высота таза. treads — точки опоры [(x, y, z верха), ...]
        по порядку подъёма, ноги чередуются (first — первая). start — где обе
        стопы стоят на f0 (по умолчанию — на treads[0], тогда он не шаг).

        Опорная стопа стоит на своей ступени (на back м ближе к задней
        кромке), пока корень от неё по ходу в пределах [-ahead, +behind] м;
        переносимой намечен путь над профилем ступеней (Solid) с запасом lift.
        Высоту таза и углы ног подбирает climbsolve: коробки бедра и голени не
        входят в ступени, опорная стопа стоит на своей. Корпус наклоняется
        вперёд на lean°.
        Ступень Minecraft (0,5 м) — 70% длины ноги: шагать можно только на
        каждую полуступень, а переносимая стопа сначала идёт вверх, потом
        вперёд над носиком (иначе носик выше таза) — колени высоко.
        Ноги-коробки: нижний угол стопы ниже кости на 2 px·|sin наклона голени|.
        На кадрах f0+blend..f1-blend ground_contact ноги не трогает (free)."""
        from mathutils import Vector
        from .solid import Solid
        solid = Solid()
        L = 6 * PX
        reach = 2 * L * 0.985
        fc_loc = [self.fcurve("location", i) for i in range(3)]
        fc_turn = self.fcurve("rotation_euler", 2)
        frames = list(range(f0, f1 + 1))
        P = {f: Vector([fc.evaluate(f) for fc in fc_loc]) for f in frames}
        TH = {f: fc_turn.evaluate(f) for f in frames}
        start = Vector(start) if start is not None else Vector(treads[0])
        steps = [Vector(t) for t in treads]
        if (steps[0] - start).length < 1e-6:
            steps = steps[1:]
        d = Vector((steps[-1].x - start.x, steps[-1].y - start.y, 0.0))
        dirv = d.normalized()

        def along(v):
            return (v.x - start.x) * dirv.x + (v.y - start.y) * dirv.y

        S = {f: along(P[f]) for f in frames}
        # стопа — у задней кромки ступени: колену до следующей больше места
        bk = Vector((dirv.x, dirv.y, 0.0)) * back
        sup = [(0.0, start.z)] + [(along(t), t.z) for t in steps]

        def z_sup(s):
            if s <= sup[0][0]:
                return sup[0][1]
            for (sa, za), (sb, zb) in zip(sup, sup[1:]):
                if s <= sb:
                    return za + (zb - za) * (s - sa) / max(sb - sa, 1e-6)
            return sup[-1][1]

        slope = max(0.0, (sup[-1][1] - sup[0][1]) / max(sup[-1][0] - sup[0][0], 1e-6))
        half, sole = self._leg_geo()
        from . import climbsolve
        # сапоги длиннее ноги: таз выше на столько же
        hip_h = math.sqrt(reach ** 2 - behind ** 2) - slope * behind - 0.02 + \
            (sole - climbsolve.SINK)

        def first_frame(cond, default):
            for f in frames:
                if cond(f):
                    return f
            return default

        # опоры каждой ноги: (стопа, кадр постановки, кадр отрыва)
        other = "L" if first == "R" else "R"
        cont = {first: [], other: []}
        lift0 = first_frame(lambda f: S[f] >= behind * 0.5 + 0.02, f0)
        cont[first].append((start - bk, f0, lift0))
        cont[other].append((start - bk, f0, lift0 + 1))
        for j, t in enumerate(steps):
            side = first if j % 2 == 0 else other
            st = along(t)
            fl = first_frame(lambda f: S[f] >= st - ahead, f1)
            fo = first_frame(lambda f: S[f] >= st + behind, f1 + 1)
            cont[side].append((t - bk, fl, max(fo, fl + 1)))
        # шаги — на ступенях, а не по ритму walk
        sfx.unmark(self.rig, f0 + blend, f1 - blend)
        for j, t in enumerate(steps):
            side = first if j % 2 == 0 else other
            fl = cont[side][j // 2 + 1][1]
            if f0 + blend <= fl <= f1 - blend:
                sfx.mark(self.rig, fl, "run", side=side)

        def prof(x, y, ztop):
            z = solid.surface_below(x, y, ztop + 0.6, max_drop=3.0)
            return -1e9 if z is None else z

        def foot_target(side, f):
            cs = cont[side]
            for i, (t, fl, fo) in enumerate(cs):
                if fl <= f < fo:
                    return t.copy(), True
                nxt = cs[i + 1] if i + 1 < len(cs) else None
                if nxt is not None and fo <= f < nxt[1]:
                    tb, fb = nxt[0], nxt[1]
                    u = (f - fo) / max(fb - fo, 1)
                    # сначала вверх, вперёд — с задержкой: носик впереди выше таза
                    ux = min(1.0, max(0.0, (u - 0.2) / 0.8))
                    ux = ux * ux * (3 - 2 * ux)
                    uz = min(1.0, u / 0.6)
                    uz = uz * uz * (3 - 2 * uz)
                    p = t.lerp(tb, ux)
                    zl = t.z + (tb.z - t.z) * uz
                    fw = Vector((math.sin(TH[f]), -math.cos(TH[f]), 0.0))
                    ks = (-0.13, 0.0, 0.13, 0.22) if u < 0.75 else (-0.13, 0.0, 0.13)
                    floor = max(prof(*(p + fw * k).xy, max(zl, t.z) + 0.6) for k in ks)
                    fade = min(1.0, (1.0 - u) / 0.25)
                    p.z = max(zl + lift * fade, floor + lift * fade)
                    return p, False
            t, fl, fo = cs[-1]
            return None, False           # после последней опоры — нога как у walk

        # поиск позы по кадрам (climbsolve): таз и углы ног без проникновений
        import numpy as np
        s0, ds = -0.9, 0.02
        sg = np.arange(s0, 0.9 + 1e-9, ds)
        hz_nom = np.array([z_sup(S[f]) + hip_h for f in frames])
        legs = {}
        for sd in ("R", "L"):
            kind = np.zeros(len(frames), int)
            tgt = np.zeros((len(frames), 2))
            pf = np.full((len(frames), len(sg)), -1e3)
            fixed = np.zeros((len(frames), 2))
            for i, f in enumerate(frames):
                th = TH[f]
                fw = Vector((math.sin(th), -math.cos(th), 0.0))
                rv = Vector((-math.cos(th), -math.sin(th), 0.0))
                hp = P[f] + rv * (1.9 * PX if sd == "R" else -1.9 * PX)
                t, stance = foot_target(sd, f)
                if t is not None:
                    kind[i] = 1 if stance else 2
                    tgt[i] = ((t - hp).dot(fw), t.z)
                else:                    # нога ходьбы: таз — и над ней
                    kind[i] = 3
                    fixed[i] = (-self.fcurve(f'pose.bones["leg_up.{sd}"].rotation_euler', 0,
                                             f"leg_up.{sd}").evaluate(f),
                                self.fcurve(f'pose.bones["leg_lo.{sd}"].rotation_euler', 0,
                                            f"leg_lo.{sd}").evaluate(f))
                ztop = hz_nom[i] + 0.35
                for j, sv in enumerate(sg):
                    best = -1e3
                    for lat in (-0.1, 0.0, 0.1):
                        q = hp + fw * float(sv) + rv * lat
                        z = solid.surface_below(q.x, q.y, ztop, max_drop=2.5)
                        if z is not None and z > best:
                            best = z
                    pf[i, j] = best
            legs[sd] = dict(kind=kind, tgt=tgt, prof=pf, fixed=fixed)
        hz, sol = climbsolve.solve(hz_nom, legs, s0, ds, half=half, sole=sole)
        pen = climbsolve.evaluate(hz, sol, legs, s0, ds)
        out = {}
        for i, f in enumerate(frames):
            ang = {}
            for sd in ("R", "L"):
                A, B = sol[sd]
                ang[sd] = None if np.isnan(A[i]) else (-math.degrees(A[i]), math.degrees(B[i]))
            out[f] = (ang, float(hz[i]) - (P[f].z + 12 * PX))
            if _CLIMB_DEBUG:
                print(f"CLD {f}: S={S[f]:.2f} hz={hz[i]:.2f} dz={hz[i] - hz_nom[i]:+.2f} "
                      + " ".join(f"{sd}{'-+sw'[legs[sd]['kind'][i]]}"
                                 f"{'' if ang[sd] is None else f' up={ang[sd][0]:.0f} lo={ang[sd][1]:.0f}'}"
                                 f" pen={pen[sd][i] * 100:.1f}" for sd in ("R", "L")), flush=True)
        sm = [out[f][1] for f in frames]
        # последний кадр с опорой/переносом: дальше — ходьба и ground_contact
        busy = [f for i, f in enumerate(frames)
                if any(legs[sd]["kind"][i] in (1, 2) for sd in ("R", "L"))]
        f_end = min(f1, max(busy) if busy else f1)
        cp = 'pose.bones["cog"].location'
        for i, f in enumerate(frames):
            w = min(1.0, (f - f0) / max(blend, 1), (f_end + blend - f) / max(blend, 1))
            if w <= 0.0:
                continue
            ang, _ = out[f]
            for sd in ("R", "L"):
                if ang[sd] is None:
                    continue
                for bone, v in ((f"leg_up.{sd}", ang[sd][0]), (f"leg_lo.{sd}", ang[sd][1])):
                    pth = f'pose.bones["{bone}"].rotation_euler'
                    old = self.fcurve(pth, 0, bone).evaluate(f)
                    self.key(pth, 0, f, old + (R(v) - old) * w, "LINEAR", bone)
                    for ax in (1, 2):
                        o2 = self.fcurve(pth, ax, bone).evaluate(f)
                        self.key(pth, ax, f, o2 * (1 - w), "LINEAR", bone)
            oc = self.fcurve(cp, 1, "cog").evaluate(f)
            self.key(cp, 1, f, oc + (sm[i] - oc) * w, "LINEAR", "cog")
            chp = 'pose.bones["chest"].rotation_euler'
            och = self.fcurve(chp, 0, "chest").evaluate(f)
            self.key(chp, 0, f, och + R(lean) * w, "LINEAR", "chest")
        if f_end > f0 + blend:
            self.free(f0 + blend, f_end)
        return cont

    def _leg_geo(self):
        """Полуширина ноги и насколько низ ниже конца кости голени — по мешу
        (второй слой скина, броня: сапоги на 1 px шире и ниже)."""
        from . import climbsolve
        arm = self.rig.data
        if "leg_lo.R" not in arm.bones:
            return climbsolve.HALF, climbsolve.SOLE
        half, sole = 0.0, 0.0
        for side in ("R", "L"):
            for bn in (f"leg_up.{side}", f"leg_lo.{side}"):
                b = arm.bones[bn]
                ax = b.tail_local
                for ob in self.rig.children:
                    if ob.type != "MESH" or not ob.vertex_groups:
                        continue
                    gi = ob.vertex_groups.get(bn)
                    if gi is None:
                        continue
                    m = ob.matrix_parent_inverse @ ob.matrix_basis
                    for v in ob.data.vertices:
                        if not v.groups:
                            continue
                        g = max(v.groups, key=lambda g: g.weight)
                        if g.group != gi.index:
                            continue
                        co = m @ v.co
                        half = max(half, abs(co.x - ax.x), abs(co.y - ax.y))
                        if bn.startswith("leg_lo"):
                            sole = max(sole, ax.z - co.z)
        if half <= 0.0:
            return climbsolve.HALF, climbsolve.SOLE
        return half, sole

    # ---- жизнь ---------------------------------------------------------------

    def life(self, f0, f1, seed=0, amount=1.0, blinks=True, gaze=True, sway=True):
        """Дыхание, покачивание рук, шум головы, моргание, взгляд.

        Модификаторы F-кривых работают поверх любых поз. amount — сила
        (0.3 в бою, 1 в спокойных сценах)."""
        rnd = random.Random(seed)

        def ensure(bone, path, idx):
            fc = self.fcurve(f'pose.bones["{bone}"].{path}', idx, bone)
            if len(fc.keyframe_points) == 0:
                cur = getattr(self.bones[bone], path)[idx]
                fc.keyframe_points.insert(f0, cur, options={"FAST"})
            return fc

        def gen(fc, amp, period_s, phase):
            m = fc.modifiers.new("FNGENERATOR")
            m.function_type = "SIN"
            m.use_additive = True
            m.amplitude = amp
            m.phase_multiplier = 2 * math.pi / (period_s * FPS)
            m.phase_offset = phase
            m.use_restricted_range = True
            m.frame_start, m.frame_end = f0, f1
            m.blend_in = m.blend_out = 12
            return m

        def noise(fc, strength, scale, phase):
            m = fc.modifiers.new("NOISE")
            m.strength = strength
            m.scale = scale
            m.phase = phase
            m.depth = 1
            m.use_restricted_range = True
            m.frame_start, m.frame_end = f0, f1
            m.blend_in = m.blend_out = 12
            return m

        if sway and "chest" in self.bones:
            # дыхание: грудь чуть наклоняется, цикл около 3,2 с
            gen(ensure("chest", "rotation_euler", 0), R(1.3) * amount, 3.2, rnd.random() * 6)
            gen(ensure("cog", "location", 1), 0.12 * PX * amount, 3.2, rnd.random() * 6)
            # руки «плавают», как в игре: в стороны 3,5 с, вперёд-назад 4,7 с
            for side, sg in (("R", -1), ("L", 1)):
                b = f"arm_up.{side}"
                gen(ensure(b, "rotation_euler", 2), R(2.8) * amount * sg, 3.5, 0.0)
                gen(ensure(b, "rotation_euler", 0), R(2.9) * amount * sg, 4.7, 0.0)
            # голова живёт: медленный шум поворота и наклона
            noise(ensure("head", "rotation_euler", 1), R(9) * amount, 70, rnd.random() * 100)
            noise(ensure("head", "rotation_euler", 0), R(5) * amount, 95, rnd.random() * 100)
            noise(ensure("head", "rotation_euler", 2), R(3) * amount, 120, rnd.random() * 100)
        if blinks and "lid.R" in self.bones:
            f = f0 + rnd.randint(10, 60)
            while f < f1 - 8:
                self.blink(f, closed=rnd.choice((2, 3, 3, 4)))
                if rnd.random() < 0.15:          # двойное моргание
                    f += 9
                    self.blink(f, closed=2)
                f += rnd.randint(int(2.0 * FPS), int(5.5 * FPS))
        if gaze and self.eye_info:
            f = f0 + rnd.randint(20, 70)
            side = 0
            self.look(f0, 0)
            while f < f1 - 10:
                side = rnd.choice([s for s in (-1, 0, 1) if s != side])
                self.look(f, side)
                f += rnd.randint(int(0.8 * FPS), int(3.5 * FPS))
            self.look(f1, 0)


def mirror(p):
    """Зеркальная поза: правое ↔ левое (оси y и z углов меняют знак)."""
    if isinstance(p, str):
        p = POSES[p]
    out = {}
    for k, v in p.items():
        if k in ("drop", "lean"):
            out[k] = v
            continue
        k2 = k[:-2] + ".L" if k.endswith(".R") else (k[:-2] + ".R" if k.endswith(".L") else k)
        out[k2] = (v[0], -v[1], -v[2])
    return out


# чешет затылок левой (в правой — меч или топор: клинок не идёт сквозь голову)
POSES["scratch_head_L"] = mirror("scratch_head")


def _add(a, b):
    """Сложить две позы (углы и drop)."""
    out = dict(a)
    for k, v in b.items():
        if k == "drop":
            out[k] = out.get(k, 0) + v
        elif k in out:
            out[k] = tuple(x + y for x, y in zip(out[k], v))
        else:
            out[k] = v
    return out


def hard_cut(anim_obj, frame):
    """Склейка внутри шота: персонаж «перескакивает» на кадре frame. Ключи на
    кадре frame-1 делаем CONSTANT, чтобы размытие движения не тянуло шлейф
    между старым и новым местом."""
    from . import tex
    for fc in tex.fcurves(anim_obj.rig):
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - (frame - 1)) < 0.01:
                kp.interpolation = "CONSTANT"
