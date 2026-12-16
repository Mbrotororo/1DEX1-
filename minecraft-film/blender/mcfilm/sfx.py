"""Звуки шота: реплики «кадр → звук» → renders/<шот>/sfx.json → sfx.wav.

Два источника реплик:

* сами движения. anim.walk / jump / hop_* / roll / fall_* / climb / swing и
  mobs.walk / horse_walk отмечают на риге шаги, толчки, приземления, падения,
  взмахи (mark). Звук шага берётся по блоку под ногами: луч вниз, материал
  грани (mc_oak_planks → дерево, mc_grass_block → трава, …), как в игре;
* ручные реплики в build() шота: sfx.at(кадр, "block/bell/bell_use", obj=...)
  — колокол, хлопок, звон мечей, телепорт эндермена.

После сборки шота export() раскладывает всё по времени: громкость и панорама
— от активной камеры в этом кадре (как в игре: чем дальше, тем тише, слева
— левее), вариант звука (step/wood1..6) и высота тона — случайно, но
одинаково при каждой сборке. Микс в WAV — tools/sfx_mix.py (numpy + ffmpeg).

Звук — имя без .ogg от minecraft_assets/sounds: "random/door_open",
"step/stone" (варианты stone1..6 выберутся сами), "mob/chicken/say".
"synth/..." — синтезированные (хлопок, сердце, свист): см. sfx_mix.SYNTH.
"""

import json
import math
import os
import random

import bpy
from mathutils import Vector

FPS = 24
SOUNDS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "minecraft_assets", "sounds")

# громкость, высота тона по видам авто-отметок (как в игре: шаг 0,15 от звука
# блока, падение — его же звук ниже и громче)
KINDS = {
    "step":  dict(vol=0.32, pitch=1.0),
    "run":   dict(vol=0.42, pitch=1.05),
    "jump":  dict(vol=0.22, pitch=1.0),
    "land":  dict(vol=0.65, pitch=0.75),
    "roll":  dict(vol=0.45, pitch=0.85),
    "fall":  dict(vol=0.85, pitch=0.8),
    "sit":   dict(vol=0.5, pitch=0.85),
    "swing": dict(vol=0.55, pitch=1.0),
}


# ---------------------------------------------------------------------------
# отметки
# ---------------------------------------------------------------------------

def _get(idb, key):
    raw = idb.get(key)
    return json.loads(raw) if raw else []


def _put(idb, key, items):
    idb[key] = json.dumps(items)


def mark(obj, frame, kind, **kw):
    """Авто-отметка движения на риге (obj): kind из KINDS; kw — side, amp,
    sound (свой звук вместо звука блока), vol, pitch."""
    if obj is None:
        return
    items = _get(obj, "sfx")
    items.append({"f": float(frame), "k": kind, **kw})
    _put(obj, "sfx", items)


def unmark(obj, f0, f1, kinds=("step", "run")):
    """Убрать отметки kinds на кадрах f0..f1 (climb ставит свои шаги поверх walk)."""
    items = [e for e in _get(obj, "sfx") if not (e["k"] in kinds and f0 <= e["f"] <= f1)]
    _put(obj, "sfx", items)


def at(frame, sound, *, obj=None, pos=None, vol=1.0, pitch=1.0, var=0.05, reach=1.0,
       flat=False, dur=None, fade=None):
    """Ручная реплика. obj (объект или имя) или pos (x, y, z) — где звучит;
    без них — «в голове» зрителя (без панорамы и затухания) или flat=True.
    var — разброс тона (±), reach — во сколько раз дальше слышно (колокол 4).
    fade=(fa, fb) — кадры: до fa громкость полная, к fb плавно стихает до нуля."""
    sc = bpy.context.scene
    items = _get(sc, "sfx_cues")
    name = obj.name if hasattr(obj, "name") else obj
    items.append({"f": float(frame), "s": sound, "obj": name,
                  "pos": list(pos) if pos is not None else None, "vol": vol,
                  "pitch": pitch, "var": var, "reach": reach, "dur": dur,
                  "flat": bool(flat or (obj is None and pos is None)),
                  "fade": list(fade) if fade else None})
    _put(sc, "sfx_cues", items)


def clash(frame, obj=None, pos=None, vol=1.0):
    """Клинок о клинок: звон (наковальня тоном выше) и удар."""
    at(frame, "random/anvil_land", obj=obj, pos=pos, vol=0.2 * vol, pitch=1.9, var=0.08)
    at(frame, "entity/player/attack/strong", obj=obj, pos=pos, vol=0.45 * vol, var=0.06)


def shield(frame, obj=None, pos=None, vol=1.0):
    """Удар в щит."""
    at(frame, "item/shield/block", obj=obj, pos=pos, vol=0.8 * vol, var=0.06)


def rustle(frame, obj, metal="iron", vol=1.0):
    """Шорох брони (повернулся, поднял руку)."""
    at(frame, f"item/armor/equip_{metal}", obj=obj, vol=0.14 * vol, var=0.08)


# ---------------------------------------------------------------------------
# звук блока под ногами
# ---------------------------------------------------------------------------

_STEP = (
    ("ladder", "ladder"), ("scaffold", "scaffold"),
    ("planks", "wood"), ("_log", "wood"), ("_wood", "wood"), ("barrel", "wood"),
    ("door", "wood"), ("crafting", "wood"), ("bookshelf", "wood"), ("chest", "wood"),
    ("fence", "wood"), ("stripped", "wood"), ("lectern", "wood"), ("loom", "wood"),
    ("composter", "wood"), ("smithing", "wood"), ("fletching", "wood"),
    ("wool", "cloth"), ("carpet", "cloth"),
    ("dirt_path", "grass"), ("grass", "grass"), ("leaves", "grass"), ("hay", "grass"),
    ("moss", "grass"), ("fern", "grass"),
    ("farmland", "gravel"), ("dirt", "gravel"), ("gravel", "gravel"), ("podzol", "gravel"),
    ("mud", "gravel"), ("clay", "gravel"),
    ("red_sand", "sand"), ("sand", "sand"), ("snow", "snow"),
)


def step_kind(mat_name):
    n = (mat_name or "").lower()
    if not n.startswith("mc_"):
        return None
    n = n[3:]
    if n.endswith("_t"):
        n = n[:-2]
    if "sandstone" in n:
        return "stone"
    for key, kind in _STEP:
        if key in n:
            return kind
    return "stone"


def surface(x, y, z, dg=None):
    """Звук шага (stone, wood, …) по блоку под точкой (x, y, z): луч вниз,
    персонажи и предметы пропускаем (берём только грани блоков mc_*)."""
    sc = bpy.context.scene
    dg = dg or bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, z + 0.35))
    for _ in range(8):
        hit, loc, _n, idx, ob, _m = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=2.5)
        if not hit:
            return None
        ev = ob.evaluated_get(dg)
        me = ev.data if ev.type == "MESH" else None
        mat = None
        if me is not None and idx < len(me.polygons) and ev.material_slots:
            mi = me.polygons[idx].material_index
            if mi < len(ev.material_slots):
                mat = ev.material_slots[mi].material
        kind = step_kind(mat.name if mat else "")
        if kind:
            return kind
        o = loc - Vector((0, 0, 0.002))
    return None


# ---------------------------------------------------------------------------
# раскладка: громкость и панорама от камеры
# ---------------------------------------------------------------------------

def _camera_at(sc, f):
    cams = [(m.frame, m.camera) for m in sc.timeline_markers if m.camera]
    cams.sort(key=lambda t: t[0])
    cam = sc.camera
    for fr, c in cams:
        if fr <= f:
            cam = c
    if cam is None and cams:
        cam = cams[0][1]
    return cam


def _space(cam, p, reach):
    """(громкость 0..1, панорама −1..1) для точки p из камеры cam."""
    if cam is None or p is None:
        return 1.0, 0.0
    q = cam.matrix_world.inverted() @ Vector(p)
    d = q.length
    g = 1.0 / (1.0 + (max(d - 3.0, 0.0) / (7.0 * reach)) ** 2)
    half = math.tan(cam.data.angle_x / 2) if cam.type == "CAMERA" else 1.0
    if q.z < -1e-3:
        pan = max(-1.0, min(1.0, q.x / (-q.z * half)))
    else:                                   # за камерой: сбоку и тише
        pan = 1.0 if q.x >= 0 else -1.0
        g *= 0.7
    return g, 0.75 * pan


def variants(sound):
    """Файлы звука: точный sound.ogg или sound1.ogg, sound2.ogg, … (пути от SOUNDS)."""
    if sound.startswith("synth/"):
        return [sound]
    p = os.path.join(SOUNDS, sound + ".ogg")
    if os.path.exists(p):
        return [sound + ".ogg"]
    d, base = os.path.split(sound)
    folder = os.path.join(SOUNDS, d)
    out = []
    if os.path.isdir(folder):
        for fn in sorted(os.listdir(folder)):
            stem = fn[:-4]
            if fn.endswith(".ogg") and stem.startswith(base) and stem[len(base):].isdigit():
                out.append(os.path.join(d, fn))
    return out


def _sound_for(e, kind_surface):
    k = e["k"]
    if e.get("sound"):
        return e["sound"]
    if k == "swing":
        return "entity/player/attack/sweep" if e.get("amp", 1.0) > 0.6 else \
            "entity/player/attack/weak"
    if k == "fall":
        return "damage/fallbig"
    if k == "sit":
        return "damage/fallsmall"
    return f"step/{kind_surface or 'stone'}"


def resolve(f0, f1, fps=FPS, seed=0):
    """Все реплики шота на кадрах f0..f1 → список {t, file, vol, pitch, pan}."""
    sc = bpy.context.scene
    rnd = random.Random(seed)
    raw = []
    for ob in sc.objects:
        for e in _get(ob, "sfx"):
            raw.append(("mark", ob, e))
    for e in _get(sc, "sfx_cues"):
        raw.append(("cue", None, e))
    raw = [r for r in raw if f0 - 0.5 <= r[2]["f"] <= f1 + 0.5]
    raw.sort(key=lambda r: r[2]["f"])
    out = []
    keep = sc.frame_current
    for typ, ob, e in raw:
        f = e["f"]
        sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        dg = bpy.context.evaluated_depsgraph_get()
        cam = _camera_at(sc, f)
        if typ == "mark":
            p = ob.matrix_world.translation.copy()
            kind = e["k"]
            surf = None if e.get("sound") or kind == "swing" else surface(p.x, p.y, p.z, dg)
            if surf is None and kind not in ("swing", "fall", "sit") and not e.get("sound"):
                # под ногами нет блока (в воздухе, на мобе): тихо
                if kind in ("step", "run"):
                    continue
            base = KINDS.get(kind, KINDS["step"])
            vol = e.get("vol", base["vol"]) * e.get("amp", 1.0) ** 0.5
            pitch = e.get("pitch", base["pitch"]) * (1 + rnd.uniform(-0.06, 0.06))
            g, pan = _space(cam, p, 1.0)
            files = variants(_sound_for(e, surf))
            extra = []
            if kind == "fall" and surf:      # удар о землю: и звук блока
                extra = variants(f"step/{surf}")
        else:
            p = None
            if e.get("obj") and e["obj"] in bpy.data.objects:
                p = bpy.data.objects[e["obj"]].evaluated_get(dg).matrix_world.translation.copy()
            elif e.get("pos"):
                p = Vector(e["pos"])
            g, pan = (1.0, 0.0) if e.get("flat") else _space(cam, p, e.get("reach", 1.0))
            vol = e.get("vol", 1.0)
            pitch = e.get("pitch", 1.0) * (1 + rnd.uniform(-e.get("var", 0.05), e.get("var", 0.05)))
            files = variants(e["s"])
            extra = []
        if not files:
            print(f"SFX: нет звука для {e}")
            continue
        v = vol * g
        if v < 0.02:
            continue
        t = (f - f0) / fps
        ev = {"t": round(t, 4), "file": rnd.choice(files), "vol": round(v, 4),
              "pitch": round(pitch, 4), "pan": round(pan, 3)}
        if typ == "cue" and e.get("dur"):
            ev["dur"] = e["dur"]
        if typ == "cue" and e.get("fade"):
            fa, fb = e["fade"]
            ev["fade"] = [round((fa - f) / fps, 4), round((fb - f) / fps, 4)]
        out.append(ev)
        if extra:
            out.append({"t": round(t, 4), "file": rnd.choice(extra), "vol": round(v * 0.6, 4),
                        "pitch": round(pitch * 0.8, 4), "pan": round(pan, 3)})
    sc.frame_set(keep)
    return out


def export(path, f0, f1, fps=FPS):
    ev = resolve(f0, f1, fps)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump({"fps": fps, "f0": f0, "f1": f1, "sounds": SOUNDS, "events": ev}, fh,
                  ensure_ascii=False, indent=0)
    print(f"SFX {path}: {len(ev)} звуков")
    return ev
