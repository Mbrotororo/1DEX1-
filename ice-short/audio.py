"""Звук ролика: трек целиком (30 с) и тихие эффекты под ним — лёд, взмахи, лязг, камни, гром.

audio.py трек.wav выход.wav. Трек и звуки игры в git не кладём."""
import os
import subprocess
import sys
import wave
import numpy as np
from stage import bt

SR, DUR = 48000, 30.0
HERE = os.path.dirname(os.path.abspath(__file__))
SND = os.environ.get("MC_SOUNDS", os.path.join(HERE, "..", "minecraft-film", "minecraft_assets", "sounds"))
N = int(DUR * SR)
rng = np.random.default_rng(5)
_C = {}


def dec(p, pitch=1.0):
    """Файл → стерео float; pitch меняет высоту вместе с длиной, как в игре."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", f"aresample={SR},asetrate={int(SR * pitch)},aresample={SR}",
                        "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").reshape(-1, 2).astype(float)


def snd(n, pitch=1.0, cut=None):
    k = n, round(pitch, 2)
    if k not in _C:
        a = dec(os.path.join(SND, n + ".ogg"), k[1])
        _C[k] = a / (np.abs(a).max() + 1e-9)
    a = _C[k]
    if cut:                                                         # обрезать с затуханием
        a = a[:int(cut * SR)] * np.linspace(1, 0, min(len(a), int(cut * SR)))[:, None] ** .7
    return a


def flt(x, lo=None, hi=None):
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if hi:
        g /= np.sqrt(1 + (f / hi) ** 6)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6)
    return np.fft.irfft(X * g[:, None], len(x), axis=0)


out = np.zeros((N + SR * 4, 2))


def put(x, t, g=1.0, pan=0.0):
    i = max(int(t * SR), 0)
    x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)]) * g
    n = min(len(x), len(out) - i)
    out[i:i + n] += x[:n]


def clang(b, g=.24, pan=0., p=1.):
    """Клинок в клинок."""
    t = bt(b)
    k = int(b * 2)
    put(snd("random/anvil_land", 1.75 * p, .5), t, g * .75, pan)
    put(snd(f"item/trident/ground_impact{k % 4 + 1}", 1.35 * p, .5), t, g, pan)
    put(snd(f"item/shield/block{k % 5 + 1}", 1.1 * p, .3), t, g * .5, -pan)


def swing(b, g=.15, p=1., pan=0.):
    put(snd(f"entity/player/attack/sweep{int(b * 3) % 7 + 1}", p), bt(b) - .05, g, pan)


def boom(t, g=.40, f=40.):
    s = np.arange(int(1.4 * SR)) / SR
    x = np.sin(2 * np.pi * (f * s + 46 * (1 - np.exp(-s * 16)) / 16)) * np.exp(-s * 3.2) * np.minimum(s / .002, 1)
    put(np.stack([x, x], 1), t, g)


# --- музыка
m = dec(sys.argv[1])[:N]
e = np.ones(len(m))
k = int(.5 * SR)
e[-k:] = np.linspace(1, 0, k) ** 1.5
put(m * e[:, None], 0, .92)
ref = np.sqrt((m ** 2).mean())
# --- зал: лава и треск льда
put(snd("liquid/lava", .7), .05, .10)
put(snd("liquid/lava", .8), 4.2, .07, .3)
for t, p in ((.45, 1.2), (.94, 1.05), (1.43, .9)):
    put(snd("random/glass2", p * .8, .5), t, .16, rng.uniform(-.4, .4))
    put(snd(f"block/amethyst/break{rng.integers(1, 5)}", p), t, .16)
put(snd("block/beacon/activate", 1.5, 1.), 1.50, .12)
T = bt(0)
boom(T, .30)
for i in range(3):
    put(snd(f"random/glass{i + 1}", (.75, .9, 1.1)[i]), T + .01 * i, .30, (-.4, .0, .4)[i])
put(snd("random/explode1", 1.1, 1.2), T, .16)
for t in np.sort(rng.uniform(T + .2, bt(4), 26)):                     # звон осколков
    put(snd(f"block/amethyst/step{rng.integers(1, 15)}", rng.uniform(1.1, 1.8)), t, rng.uniform(.03, .08), rng.uniform(-.8, .8))
for b, n, p in ((6, "item/trident/throw1", .9), (7, "item/trident/return1", .8), (8, "fire/ignite", .7)):
    put(snd(n, p, .8), bt(b), .14)
for i in range(6):
    put(snd(f"step/stone{i % 6 + 1}", .75), bt(9 + i * .5), .13, (-.3, .3)[i % 2])
# --- руины
put(snd("ambient/weather/thunder1", .85, 3.), bt(12), .16)
put(snd("item/armor/equip_diamond2", .9), bt(15.2), .13)
swing(17.9, .13, .8)
for i, b in enumerate((19.2, 19.35, 19.5)):
    put(snd(f"mob/enderdragon/wings{i + 1}", 1.3, .5), bt(b), .12, (-.4, .4, .6)[i])
for b in np.arange(20, 20.9, .22):
    put(snd(f"step/stone{rng.integers(1, 7)}", 1.05), bt(b), .11, .4)
swing(20.9)
clang(21, .26)
clang(21.5, .22, .2, 1.1)
swing(22.3, .17, .75)
put(snd("entity/player/attack/knockback2", .8), bt(23.25), .30)
put(snd("mob/wither_skeleton/hurt2", .8), bt(23.3), .12)
swing(24.9, .14, 1.2)
clang(25.1, .25, -.2)
put(snd("entity/player/attack/strong3", .85), bt(25.55), .28)
T = bt(27)
put(snd("item/mace/smash_ground3", 1.05), T, .26)
boom(T, .20, 46)
clang(28, .22, .1, .9)
for b in np.arange(28.1, 29, .16):
    put(snd(f"item/axe/scrape{rng.integers(1, 4)}", rng.uniform(1.2, 1.6), .2), bt(b), .08, rng.uniform(-.3, .3))
put(snd("entity/player/attack/crit2", .8), bt(29.45), .30)
put(snd("block/amethyst/break2", .7), bt(29.5), .16)
put(snd("item/trident/throw2", 1.1), bt(30.25), .20, .3)
put(snd("entity/player/attack/strong5", .9), bt(30.5), .28, -.3)
put(snd("item/trident/return2", 1.2, .5), bt(30.75), .14)
swing(31.9, .22, .8)
put(snd("item/trident/pierce2", .9), bt(32), .28)
put(snd("block/amethyst/break4", .6), bt(32.7), .14)
x = snd("item/trident/riptide1", .6, 1.1)
put(flt(x, None, 1600), bt(34), .20)
# --- приземление Херобрина
T = bt(35)
boom(T, .42, 34)
put(snd("item/mace/smash_ground_heavy", .8), T, .42)
put(snd("random/explode3", .8, 1.6), T, .22)
for t in np.sort(T + rng.exponential(.5, 30)):
    if t < bt(38):
        put(snd(f"dig/stone{rng.integers(1, 5)}", rng.uniform(.6, .95)), t, rng.uniform(.05, .12), rng.uniform(-.8, .8))
# --- дуэль
swing(36.9, .2, .9)
put(snd("dig/stone2", .7), bt(37), .32)
put(snd("item/mace/smash_ground1", 1.2, .5), bt(37), .20)
swing(37.5, .16, .7)
for b, p, q in ((38.5, 1., .1), (39, 1.12, -.2), (39.5, .95, .2), (40, .85, 0), (44.5, 1., -.1), (45, 1.1, .2), (45.5, .92, -.2), (47.5, 1.05, .1), (48, .85, 0)):
    swing(b - .15, .12, p)
    clang(b, .27, q, p)
for a, b in ((40.1, 42), (48.1, 51)):                                 # скрежет в клинче, к концу громче
    for q in np.arange(a, b, .15):
        put(snd(f"item/axe/scrape{rng.integers(1, 4)}", rng.uniform(1.1, 1.6), .22), bt(q), .07 + .05 * (q - a) / (b - a), rng.uniform(-.4, .4))
for b in (48.6, 49.3, 49.9, 50.3, 50.7):
    put(snd("item/trident/thunder2", 1.5, .4), bt(b), .10, rng.uniform(-.5, .5))
swing(42.9, .24, .7)
put(snd(f"mob/enderdragon/wings3", 1.2, .5), bt(43.05), .14)
T = bt(46.75)
swing(46.6, .16, .75)
put(snd("item/mace/smash_ground2", .85), T, .30)
boom(T, .26, 42)
for t in np.sort(T + rng.exponential(.3, 12)):
    put(snd(f"dig/stone{rng.integers(1, 5)}", rng.uniform(.7, 1.)), t, rng.uniform(.05, .11), rng.uniform(-.8, .8))
T = bt(51)
boom(T, .38, 36)
put(snd("random/explode4", .85, 1.8), T, .28)
put(snd("item/trident/thunder1", .9, 1.2), T, .20)
# --- финал
for i in range(9):
    put(snd(f"item/axe/scrape{i % 3 + 1}", .8, .15), bt(52) + i * .035, .06)
put(snd("block/beacon/power1", .8, .8), bt(53.45), .10)
for q in np.arange(bt(54.4), bt(55.4), .145):
    put(snd(f"step/stone{rng.integers(1, 7)}", rng.uniform(.9, 1.1)), q, .15, -.35)
    put(snd(f"step/stone{rng.integers(1, 7)}", rng.uniform(.7, .85)), q + .07, .15, .35)
swing(55.75, .22, .65)
T = bt(56)
boom(T, .45, 34)
put(snd("item/mace/smash_ground_heavy", .85, .62), T, .45)
put(snd("random/anvil_land", 1.25, .60), T, .28, -.15)
put(snd("item/trident/thunder1", .8, .62), T, .24)

y = out[:N]
y[-int(.30 * SR):] *= np.linspace(1, 0, int(.30 * SR))[:, None]
# мягкий лимитер: огибающая по 4 мс
pk = np.abs(y).max(1)
W = int(.004 * SR)
pk = np.array([pk[i:i + W].max() for i in range(0, N, W)])
pk = np.maximum.reduce([np.roll(pk, i) for i in range(-2, 3)])
g = np.minimum(1, .93 / np.maximum(pk, 1e-6))
for i in range(1, len(g)):                                          # медленный отпуск
    g[i] = min(g[i], g[i - 1] + .02)
y = np.clip(y * np.interp(np.arange(N), np.arange(len(g)) * W + W / 2, g)[:, None], -.98, .98)
with wave.open(sys.argv[2], "wb") as h:
    h.setnchannels(2)
    h.setsampwidth(2)
    h.setframerate(SR)
    h.writeframes((y * 32767).astype("<i2").tobytes())
fx_ = y - np.pad(m * e[:, None] * .92, ((0, N - len(m)), (0, 0)))
print("пик", round(float(np.abs(y).max()), 3), "ср.кв. трека", round(float(ref), 3), "итога", round(float(np.sqrt((y ** 2).mean())), 3), "эффектов", round(float(np.sqrt((fx_ ** 2).mean())), 3), "мин. усиление", round(float(g.min()), 2),
      "доля времени под лимитером", round(float((g < .95).mean()), 2))
