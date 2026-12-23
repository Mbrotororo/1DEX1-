"""Звуки фильма: каждый собран только из звуков Minecraft.

zvuk.py папка [имя…]   — собрать звуки в wav; без имён собирает все.
Сами звуки игры в git не кладём: недостающие скрипт докачивает с серверов Mojang в MC_SOUNDS (или в папку «игра» рядом с выходом)."""
import json
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(HERE, "..", "minecraft-film", "minecraft_assets", "sounds")
META = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
HP, FB, MG = "entity/player/attack/", "fireworks/", "mob/warden/"

# слой: (звук, через сколько секунд, высота, громкость[, обрезать до, с][, ниже скольких герц][, выше скольких герц])
CASE = [("block/chain/step1", .46, 2.0, .10), ("block/chain/step4", .60, 2.2, .06)]          # гильза
PISTOL = [("random/explode2", 0, 2.3, .85, .20), (FB + "blast1", 0, .95, .95, .30), ("tile/piston/out", .004, 2.0, .38, .16), (FB + "blast_far1", .03, .80, .34, 1.1), ("block/iron_trapdoor/close1", .06, 2.3, .24, .12)]
BOOM = [("random/explode1", 0, 1.25, 1., 1.3), (FB + "largeblast1", 0, .72, .95, .9), ("item/mace/smash_ground_heavy", 0, 1.35, .55, .8), (FB + "largeblast_far1", .05, .66, .40)]
S = {
    # оружие
    "пистолет": PISTOL + CASE,
    "пистолет с крестом": PISTOL + CASE + [("block/amethyst/resonate2", .01, 1.5, .55), ("item/trident/return1", .02, 1.6, .30, .7)],
    "фиолетовый пистолет Джони": [(n, t, p * .86, *q) for n, t, p, *q in PISTOL] + CASE + [("block/amethyst/shimmer", .02, .8, .5, 1.4)],
    "дробовик Магистра": BOOM + [("block/iron_trapdoor/open1", .62, 1.35, .42), ("block/iron_trapdoor/close2", .82, 1.15, .50), ("block/chain/step2", 1.02, 1.6, .16)],
    "четыре ствола Повара": [(n, t + d, p * k, g * .62, *q) for d, k in ((0, 1.), (.022, .93), (.045, 1.07), (.07, .88)) for n, t, p, g, *q in BOOM] + [("item/trident/thunder1", .02, .9, .35, 2.6)],
    "дробовик Учителя": [(n, t, p * 1.14, *q) for n, t, p, *q in BOOM] + [("tile/piston/in", .52, 1.7, .40, .20), ("block/iron_trapdoor/open3", .53, 1.9, .28), ("tile/piston/out", .76, 1.9, .42, .20), ("block/iron_trapdoor/close3", .78, 1.8, .36), ("block/chain/step3", .98, 1.7, .14)],
    "зарядить патроны": [(n, .42 * i + d, p, g) for i in range(3) for n, d, p, g in (("item/crossbow/loading_middle1", 0, 1.5, .55), ("block/iron_trapdoor/close4", .11, 2.1, .28))] + [("block/iron_trapdoor/close1", 1.45, 1.1, .6)],
    "нет патронов": [("random/click", 0, 1.8, .7), ("block/iron_trapdoor/close2", .01, 2.6, .22, .1), ("random/click", .38, 1.8, .7), ("block/iron_trapdoor/close2", .39, 2.6, .22, .1)],
    "божий меч": [(HP + "sweep1", 0, .62, 1.), (HP + "sweep4", .03, .8, .6), ("item/trident/throw1", 0, .7, .55), ("block/beacon/power1", .02, 1.35, .45, 1.8), ("block/amethyst/resonate3", .08, .9, .6)],
    "меч рубит": [(HP + "sweep2", 0, .9, .7), (HP + "crit1", .13, .8, .9), ("block/honeyblock/break1", .13, .75, .9), ("mob/zombie/woodbreak", .14, 1.6, .22, .3), ("liquid/splash", .24, 1.5, .16, .7)],
    "щит держит удар": [("item/shield/block1", 0, .82, 1.), ("random/anvil_land", 0, 1.3, .30, .9), ("item/mace/smash_ground1", 0, .9, .55)],
    # демоны
    "Хозяин рядом": [(MG + f"heartbeat_{i % 4 + 1}", .85 * i, .85, .9) for i in range(4)] + [("ambient/cave/cave13", .1, .8, .45, 3.6), (MG + "sniff_2", 1.7, .75, .5)],
    "шаги Хозяина": [(MG + f"step_{i % 4 + 1}", .72 * i, .72, 1.) for i in range(4)] + [("item/mace/smash_ground2", .72 * i, .7, .30, .5) for i in range(4)],
    "Хозяин кричит": [(MG + "roar_1", 0, .82, 1.), ("mob/enderdragon/growl2", .1, .62, .7), ("block/sculk_shrieker/shriek2", .15, .8, .4)],
    "Бык ревёт": [("mob/ravager/roar1", 0, .78, 1.), ("mob/enderdragon/growl1", .05, .75, .4)],
    "Шип стрекочет": [(f"block/sculk_sensor/sculk_clicking{i % 6 + 1}", .21 * i, 1.35 + .1 * (i % 3), .6) for i in range(9)] + [("mob/spider/say2", .5, 1.4, .8), ("mob/phantom/idle3", 1.2, 1.3, .4)],
    "Обломок бьёт": [("item/mace/smash_ground_heavy", 0, .8, 1.), ("block/heavy_core/break1", 0, .6, .8), ("dig/stone3", .05, .6, .8), ("random/explode3", 0, .8, .3, .7)],
    "демон стал пеплом": [("random/fizz", 0, .55, .5), ("dig/sand2", .05, .6, .9), ("dig/sand4", .22, .5, .8), ("enchant/soulspeed/soulspeed3", .1, .7, .8), ("block/sculk_catalyst/break3", .1, .6, .6)],
    "искажённые идут": [(f"mob/zombie/step{i % 5 + 1}", .23 * i, .8 + .06 * (i % 4), .6) for i in range(13)] + [("mob/endermen/idle2", .4, .6, .6), ("mob/zombie/say2", 1.3, .6, .4)],
    # места
    "звонит телефон": [("note/bell", .045 * i + 1.7 * k, 1.55 if i % 2 else 1.95, .42, .25) for k in range(2) for i in range(20)],
    "гудки": [("note/bit", 1.1 * i, .8, .5, .5) for i in range(3)],
    "сняли трубку": [("block/iron_trapdoor/open2", 0, 2.4, .35, .15), ("random/click", .05, .9, .6), ("item/armor/equip_generic1", .06, 1.3, .5)],
    "решётка вентиляции упала": [("block/iron_door/open1", 0, .8, .6), ("block/iron/break1", .55, .8, .9), ("random/anvil_land", .55, 1.7, .28, .5), ("block/chain/break2", .82, 1.2, .5)],
    "свет погас": [("block/copper_bulb/toggle", 0, .7, .9), ("block/beacon/deactivate", 0, .85, .8), ("random/fizz", .02, 1.6, .16, .3)],
    "свет загорелся": [("block/copper_bulb/toggle", 0, 1.1, .9), ("block/beacon/activate", 0, 1.2, .55, 1.8)],
    "лампы лопаются": [(f"random/glass{i % 3 + 1}", d, p, .7) for i, (d, p) in enumerate(((0, 1.1), (.13, 1.4), (.21, 1.), (.40, 1.5), (.47, 1.2), (.7, 1.35)))] + [("random/fizz", .1, 1.7, .2, .5)],
    "лифт приехал": [("note/bell", 0, 1.33, .9), ("block/iron_door/open2", .65, .7, .8), ("minecart/base", .5, .5, .22, 1.3)],
    "стену проломили": [("random/explode4", 0, .8, 1.), ("item/mace/smash_ground_heavy", 0, .7, .9)] + [(f"dig/stone{i % 4 + 1}", .1 + .11 * i, .6 + .09 * i, .7) for i in range(7)],
    "гроза": [("ambient/weather/rain3", 0, 1., .5, 4.), ("ambient/weather/rain5", 1.6, 1., .5, 2.6), ("ambient/weather/thunder2", .5, .9, .95, 3.6)],
    "сломал печенье": [("random/break", 0, 1.6, .5, .12), ("dig/gravel2", .01, 1.9, .5, .2), ("random/eat2", .75, 1., .7), ("random/eat3", 1.0, 1.05, .7)],
    "стукнулись кулаками": [(HP + "weak1", 0, .9, .9), ("dig/cloth2", 0, .8, .8), ("damage/hit2", 0, 1.3, .22, .2)],
    "папка": [("item/book/open_flip1", 0, .9, 1.), ("item/book/open_flip3", .45, 1.1, .8), ("item/book/close_put1", 1.0, .9, .9)],
    "огонь": [("fire/ignite", 0, .9, .8), ("fire/fire", .1, 1., .9, 2.8)],
}


def path(n):
    for d in (OLD, CACHE):
        p = os.path.join(d, *n.split("/")) + ".ogg"
        if os.path.exists(p):
            return p


def fetch(names):
    """Чего нет на диске, скачать с сервера Mojang."""
    miss = sorted({n for n in names if not path(n)})
    if not miss:
        return
    g = lambda u: urllib.request.urlopen(u, timeout=30).read()       # noqa: E731
    m = json.loads(g(META))
    v = json.loads(g(next(q["url"] for q in m["versions"] if q["id"] == m["latest"]["release"])))
    ob = json.loads(g(v["assetIndex"]["url"]))["objects"]

    def one(n):
        o = ob.get(f"minecraft/sounds/{n}.ogg")
        if not o:
            return n
        p = os.path.join(CACHE, *n.split("/")) + ".ogg"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        a = g(f"https://resources.download.minecraft.net/{o['hash'][:2]}/{o['hash']}")
        open(p, "wb").write(a)
    with ThreadPoolExecutor(8) as t:
        bad = [q for q in t.map(one, miss) if q]
    if bad:
        raise SystemExit("нет в игре: " + ", ".join(bad))


_C = {}


def dec(n, pitch):
    k = n, round(pitch, 3)
    if k not in _C:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path(n), "-af", f"aresample={SR},asetrate={int(SR * pitch)},aresample={SR}", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
        a = np.frombuffer(r.stdout, "f4").reshape(-1, 2).astype(float)
        _C[k] = a / (np.abs(a).max() + 1e-9)
    return _C[k]


def make(name):
    """Собрать звук: стерео, 48 кГц, пик −1 дБ."""
    L = []
    for n, t, p, g, *cut in S[name]:
        a = dec(n, p) * g
        if cut:
            m = min(len(a), int(cut[0] * SR))
            f = np.ones(m)
            k = min(m, int(.35 * cut[0] * SR))
            f[-k:] = np.linspace(1, 0, k) ** 1.6
            a = a[:m] * f[:, None]
        L.append((int(t * SR), a))
    o = np.zeros((max(i + len(a) for i, a in L) + int(.05 * SR), 2))
    for i, a in L:
        o[i:i + len(a)] += a
    o = np.tanh(o * 1.15) if np.abs(o).max() > 1 else o              # мягкое ограничение: выстрел плотнее, без хрипа
    return o / (np.abs(o).max() + 1e-9) * .89


def save(p, a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", p], input=a.astype("f4").tobytes(), check=True)


OUT = sys.argv[1] if len(sys.argv) > 1 else "."
CACHE = os.environ.get("MC_SOUNDS", os.path.join(OUT, "игра"))
if __name__ == "__main__":
    L = sys.argv[2:] or list(S)
    fetch([q[0] for n in L for q in S[n]])
    for n in L:
        a = make(n)
        save(os.path.join(OUT, n + ".wav"), a)
        print(f"{n:28s} {len(a) / SR:4.1f} с  слоёв {len(S[n])}")
