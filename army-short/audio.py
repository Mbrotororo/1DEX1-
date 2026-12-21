"""Звук ролика: трек целиком (15 с) и тихие эффекты под ним — ветер, гром, топот, лязг, удар.

audio.py трек.wav выход.wav. Трек и звуки игры в git не кладём."""
import os
import subprocess
import sys
import numpy as np
from film import bt, DUR

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SND = os.environ.get("MC_SOUNDS", os.path.join(HERE, "..", "minecraft-film", "minecraft_assets", "sounds"))
N = int(DUR * SR)
rng = np.random.default_rng(5)


def dec(p, pitch=1.0):
    """Файл → стерео float; pitch меняет высоту вместе с длиной, как в игре."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", f"aresample={SR},asetrate={int(SR * pitch)},aresample={SR}",
                        "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").reshape(-1, 2).astype(float)


def snd(n, pitch=1.0):
    a = dec(os.path.join(SND, n + ".ogg"), pitch)
    return a / (np.abs(a).max() + 1e-9)


def flt(x, lo=None, hi=None):
    """Мягкий полосовой фильтр через спектр."""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if hi:
        g /= np.sqrt(1 + (f / hi) ** 6)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6)
    return np.fft.irfft(X * g[:, None], len(x), axis=0)


def curve(*p):
    t = np.arange(N) / SR
    return np.interp(t, [a for a, _ in p], [b for _, b in p])[:, None]


out = np.zeros((N + SR * 4, 2))


def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)]) * g
    n = min(len(x), len(out) - i)
    out[i:i + n] += x[:n]


# --- музыка
m = dec(sys.argv[1])
e = np.ones(len(m))
k = int(.35 * SR)
e[-k:] = np.linspace(1, 0, k) ** 1.5
put(m * e[:, None], 0, .92)
ref = np.sqrt((m ** 2).mean())
# --- ветер в колосьях
w = rng.normal(size=(N, 2))
t = np.arange(N) / SR
g = (.6 + .4 * np.sin(t * 1.9) * np.sin(t * .83 + 1))[:, None]
out[:N] += flt(w, 180, 900) * g * curve((0, 0), (.3, .055), (6.5, .05), (7., .03), (13.4, .02), (13.8, 0))
out[:N] += flt(w[::-1], 2500, 7000) * g * curve((0, 0), (.3, .012), (5, .012), (13.4, .008), (13.7, 0))
# --- гром
for b, n, q in ((1.55, 1, .30), (8.9, 2, .30), (24.35, 3, .26)):
    x = snd(f"ambient/weather/thunder{n}", .9)[:int(3.2 * SR)]
    put(x * np.linspace(1, 0, len(x))[:, None], bt(b) + .08, q)
# --- строй: латы на склейках, удар оружием вверх
for i, b in enumerate((4, 5, 6, 7)):
    put(snd(f"item/armor/equip_netherite{i + 1}", .95), bt(b), .16, (-.4, .4)[i % 2])
put(snd("item/armor/equip_iron3", .9), bt(12.7), .12)
put(snd("entity/player/attack/sweep2", .8), bt(14.1), .26, -.2)
for b in (15.0, 15.55):
    for j in range(7):
        put(snd(f"item/armor/equip_{['iron', 'chain', 'netherite'][j % 3]}{j % 4 + 1}", rng.uniform(.8, 1.05)), bt(b) + rng.uniform(0, .05), .12, rng.uniform(-.8, .8))
    put(snd("item/trident/ground_impact2", .7), bt(b), .16)
# --- топот: герои близко, армия — гулом
for q in np.arange(bt(16.2), bt(30), 1 / 3.44):
    put(snd(f"step/grass{rng.integers(1, 7)}", rng.uniform(.8, .95)), q, .17, -.15)
    put(snd(f"step/grass{rng.integers(1, 7)}", rng.uniform(.95, 1.1)), q + .13, .13, .2)
for q in np.sort(rng.uniform(bt(17.9), bt(31.5), 420)):
    v = np.interp(q, [bt(18), bt(26), bt(30), bt(31.5)], [.05, .06, .085, .03])
    put(snd(f"step/{['grass', 'gravel', 'wet_grass'][rng.integers(3)]}{rng.integers(1, 5)}", rng.uniform(.55, .85)), q, v, rng.uniform(-.9, .9))
rum = flt(rng.normal(size=(N, 2)), 28, 95) * (1 + .5 * np.sin(2 * np.pi * t * 6.4))[:, None]
out[:N] += rum * curve((bt(17.6), 0), (bt(18.4), .10), (bt(28), .20), (bt(30), .22), (bt(31.7), .06), (bt(32), 0))
for b, p in ((20, 1.1), (26, .9), (28, 1.2), (29, 1.0)):
    put(snd(f"entity/player/attack/sweep{int(p * 5)}", p), bt(b), .15)
# --- замедление и «БАЦ»
x = snd("item/trident/riptide1", .55)
put(flt(x, None, 1400), bt(30.1), .16)
put(snd("entity/player/attack/sweep7", .55), bt(31.35), .30)
T = bt(32)
s = np.arange(int(1.5 * SR)) / SR
sub = np.sin(2 * np.pi * (38 * s + 46 * (1 - np.exp(-s * 16)) / 16)) * np.exp(-s * 3.0) * np.minimum(s / .002, 1)
put(np.stack([sub, sub], 1), T, .42)
put(snd("item/mace/smash_ground_heavy", .85), T, .50)
put(snd("random/anvil_land", 1.25)[:int(1.1 * SR)], T, .30, -.15)
put(snd("item/trident/ground_impact4", 1.1), T, .32, .2)
put(snd("item/trident/thunder1", .8)[:int(1.4 * SR)] * np.linspace(1, 0, int(1.4 * SR))[:len(snd("item/trident/thunder1", .8)[:int(1.4 * SR)]), None], T + .01, .24)

y = out[:N]
y[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
# мягкий лимитер: огибающая по 4 мс
pk = np.abs(y).max(1)
W = int(.004 * SR)
pk = np.array([pk[i:i + W].max() for i in range(0, N, W)])
pk = np.maximum.reduce([np.roll(pk, i) for i in range(-2, 3)])
g = np.minimum(1, .93 / np.maximum(pk, 1e-6))
for i in range(1, len(g)):                                        # медленный отпуск
    g[i] = min(g[i], g[i - 1] + .02)
y = np.clip(y * np.interp(np.arange(N), np.arange(len(g)) * W + W / 2, g)[:, None], -.98, .98)
import wave                                                        # noqa: E402
with wave.open(sys.argv[2], "wb") as h:
    h.setnchannels(2)
    h.setsampwidth(2)
    h.setframerate(SR)
    h.writeframes((y * 32767).astype("<i2").tobytes())
print("пик", round(float(np.abs(y).max()), 3), "ср.кв. трека", round(float(ref), 3), "итога", round(float(np.sqrt((y ** 2).mean())), 3), "мин. усиление", round(float(g.min()), 2))
