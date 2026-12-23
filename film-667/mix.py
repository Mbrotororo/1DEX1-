"""Звук всего фильма: звуки игры по меткам сцен, тихая музыка, голоса.

mix.py выход.wav [--music папка] [--voice папка] [--only sc3,sc4]
Музыка: чего нет в папке, скачивается с incompetech.com (Kevin MacLeod, CC BY 4.0). Звуки игры — см. zvuk.py (MC_SOUNDS).
Голоса: файл с номером реплики в начале имени (07.wav, 07 декс.m4a …) сам встаёт на своё место. Нет файла — остаётся пауза."""
import argparse
import contextlib
import io
import os
import re
import subprocess
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
# сцена, с, до (секунды сцены; None — до конца), песня, с какой секунды песни, громкость (дБ), нарастание, спад
MUSIC = [("sc1", 0., 24.6, "Unseen Horrors", 0., -31, 2.5, 1.2), ("sc1", 32., 53.2, "Unseen Horrors", 146., -28, .3, 1.5),
         ("sc2", .3, 39.0, "Crypto", 0., -31, 1.5, 3.), ("sc2", 38., 83.5, "The Dread", 8., -29, 2., 2.),
         ("sc3", 0., 22.4, "Grave Blow", 6., -28, .6, 2.), ("sc4", .5, 40., "Lightless Dawn", 150., -30, 2., 2.5),
         ("sc5", .5, 39.9, "Virtutes Instrumenti", 128., -27, 1.5, 2.), ("sc6", .5, 40.2, "The Dread", 100., -31, 2.5, .8),
         ("sc6", 40.5, 45.4, "Local Forecast - Elevator", 0., -27, .15, .25), ("sc6", 45.4, 89.5, "Crusade", 86., -23.5, .05, 4.), ("sc6", 86., 99.1, "Unseen Horrors", 60., -30, 3., 2.),
         ("sc7", 0., 30.6, "Heartbreaking", 0., -29, 1., 2.), ("sc8", 0., 53., "Satiate", 0., -24.5, .4, 4.), ("sc8", 50.5, 90., "Despair and Triumph", 142.3, -25, 3., 2.5),
         ("sc9", .5, 36.5, "Rains Will Fall", 0., -28, 2., 2.5), ("sc9", 37.0, None, "Darkest Child", 0., -20, .6, 3.5)]
BEDS = [("sc6", 17., 99.1, "архив гул", .30), ("sc5", 11., 39.9, "офис гул", .15), ("sc7", 29., 30.6, "ветер", .3)]
WET = dict(sc1=.07, sc2=.12, sc3=.10, sc4=.20, sc5=.08, sc6=.17, sc7=.26, sc8=.09, sc9=.03, sc10=.34)      # эхо места
VARY = ("шаг", "бег", "шаг эхо", "шаги в доспехе", "капля", "доспех", "гильза", "кулак по железу", "гром", "пистолет", "пистолет с крестом", "фиолетовый пистолет Джони", "хлопок по огню", "сердце")
CLIMB = ("пистолет", "дробовик", "ствола", "название", "вспышка", "гром", "стену", "Хозяин кричит", "Бык", "стекло стены", "Обломок бьёт")      # то, чему можно быть громким

db = lambda x: 10 ** (x / 20)                                       # noqa: E731
rms = lambda a: float(np.sqrt((a ** 2).mean()) + 1e-9)              # noqa: E731


def dec(p, *a, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", *a, "-i", p, *(["-af", af] if af else []), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").reshape(-1, 2).copy()


def fade(a, i, o):
    i, o = min(int(i * SR), len(a)), min(int(o * SR), len(a))
    a = a.copy()
    if i:
        a[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None] ** 2
    if o:
        a[-o:] *= np.sin(np.linspace(np.pi / 2, 0, o))[:, None] ** 2
    return a


def loop(a, n):
    """Повторить кусок до n отсчётов, стыки внахлёст."""
    if len(a) >= n:
        return a[:n]
    k = min(int(.5 * SR), len(a) // 3)
    b, o, t = fade(a, k / SR, k / SR), np.zeros((n + len(a), 2), "f4"), 0
    while t < n:
        q = b if t else np.vstack([a[:k], b[k:]])
        o[t:t + len(q)] += q
        t += len(a) - k
    return o[:n]


def pitch(a, p):
    if abs(p - 1) < .003:
        return a
    x = np.arange(0, len(a) - 1, p)
    i = x.astype(int)
    f = (x - i)[:, None].astype("f4")
    return a[i] * (1 - f) + a[i + 1] * f


def put(bus, a, t, g=1., pan=0.):
    i = int(round(t * SR))
    if i < 0:
        a, i = a[-i:], 0
    a = a[:max(0, len(bus) - i)]
    if len(a):
        c = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 2 ** .5
        bus[i:i + len(a)] += a * (g * c).astype("f4")


def room(sec=1.5, seed=1):
    """Отклик комнаты: затухающий шум, верхние частоты гаснут быстрее."""
    g = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    h = np.zeros((n, 2), "f4")
    for lo, hi, d in ((90, 700, 4.2), (700, 2600, 5.6), (2600, 7000, 9.)):
        h += (sosfilt(butter(2, (lo, hi), "band", fs=SR, output="sos"), g.normal(size=(n, 2)), axis=0) * np.exp(-t * d)[:, None]).astype("f4")
    h[:int(.012 * SR)] = 0
    return h / np.sqrt((h ** 2).sum(0))


def bp(a, lo, hi, n=2):
    return sosfilt(butter(n, (lo, hi), "band", fs=SR, output="sos"), a, axis=0).astype("f4")


def voice(p, L):
    """Голос: обрезать тишину, выровнять громкость, уложить в паузу, обработать под персонажа."""
    f = L["fx"]
    a = dec(p, af="highpass=f=75,afftdn=nr=10:nf=-45")
    m = np.abs(a).max(1)
    e = np.convolve(m, np.ones(480) / 480, "same")
    on = np.nonzero(e > e.max() * .03)[0]
    a = a[max(0, on[0] - int(.04 * SR)):on[-1] + int(.10 * SR)]
    a = np.repeat(a.mean(1, keepdims=True), 2, 1)
    if f == "demon":                                                # ниже почти на квинту, снизу ещё голос на октаву
        def low(k):
            r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"asetrate={int(SR * k)},aresample={SR},atempo={max(.5, 1 / k * .94):.4f}", "-f", "f32le", "-"], input=a.astype("f4").tobytes(), capture_output=True, check=True)
            return np.frombuffer(r.stdout, "f4").reshape(-1, 2)
        x, y = low(.74), low(.52)
        n = max(len(x), len(y))
        a = np.pad(x, ((0, n - len(x)), (0, 0))) + .55 * np.pad(y, ((0, n - len(y)), (0, 0)))
        a = np.tanh(a / rms(a) * .35)
    k = len(a) / SR / (L["d"] + .25)
    if k > 1.03:
        q = min(k, 1.3)
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"atempo={q:.3f}", "-f", "f32le", "-"], input=a.astype("f4").tobytes(), capture_output=True, check=True)
        a = np.frombuffer(r.stdout, "f4").reshape(-1, 2).copy()
        print(f"   реплика {L['n']}: длиннее паузы в {k:.2f} раза, ускорена в {q:.2f}" + (" — лучше перезаписать быстрее" if k > 1.3 else ""))
    lv = -19.
    if f in ("phone", "radio"):
        a = np.tanh(bp(a / rms(a) * .25, 380, 3100) * 2.2)
        if f == "radio":
            a += bp(np.random.default_rng(1).normal(0, .03, a.shape), 500, 3000)
        lv = -21.
    elif f == "helmet":
        d = int(.0034 * SR)
        a = bp(a, 90, 3200, 1)
        a[d:] += .45 * a[:-d]
    elif f == "whisper":
        lv = -21.
    v = a[np.abs(a).max(1) > np.abs(a).max() * .08]
    return fade(np.tanh(a / rms(v) * db(lv) * 1.15) / 1.15, .01, .05)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"), ap.add_argument("--music", default="music"), ap.add_argument("--voice", default="golosa"), ap.add_argument("--only")
    o = ap.parse_args()
    with contextlib.redirect_stdout(io.StringIO()):
        import film667
        import play as P
        _, st, T = film667.load(o.only and o.only.split(","))
    os.environ.setdefault("MC_SOUNDS", os.path.join(os.path.dirname(os.path.abspath(o.out)), "igra"))
    import zvuk
    N = int(round(T * SR))
    # --------------------------------------------- музыка
    os.makedirs(o.music, exist_ok=True)

    def song(t):
        p = os.path.join(o.music, t + ".mp3")
        if not os.path.exists(p):
            q = urllib.request.Request(SITE + urllib.parse.quote(t) + ".mp3", headers={"User-Agent": "Mozilla/5.0"})
            b = urllib.request.urlopen(q, timeout=120).read()
            open(p, "wb").write(b)
        return p
    mus = np.zeros((N, 2), "f4")
    M = [m for m in MUSIC if m[0] in st]
    ends = {n: ([*st.values(), T][i + 1]) for i, n in enumerate(st)}
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(song, sorted({m[3] for m in M})))
        for m, a in zip(M, ex.map(lambda m: dec(song(m[3]), "-ss", str(m[4]), "-t", str((m[2] or ends[m[0]] - st[m[0]]) - m[1])), M)):
            put(mus, fade(a / rms(a) * db(m[5]), m[6], m[7]), st[m[0]] + m[1])
    # --------------------------------------------- звуки игры
    C = [dict(c, at=st["sc" + c["scene"]] + c["t"], sc="sc" + c["scene"]) for c in P.CUES if "sc" + c["scene"] in st and c["name"] != "музыка лифта"]      # её играет сама песня
    C += [dict(name=n, at=st[s] + a, d=b - a, g=g, pan=0., pitch=1., sc=s) for s, a, b, n, g in BEDS if s in st]
    for c in C:
        if c["name"] not in zvuk.S:                                 # прямо звук игры
            zvuk.S[c["name"]] = [(c["name"], 0, 1., 1.)]
    names = sorted({c["name"] for c in C})
    zvuk.fetch([q[0] for n in names for q in zvuk.S[n]])
    with ThreadPoolExecutor(4) as ex:
        W = dict(zip(names, ex.map(lambda n: zvuk.make(n).astype("f4"), names)))
    sfx, amb = np.zeros((N, 2), "f4"), np.zeros((N, 2), "f4")
    g = np.random.default_rng(667)
    for c in C:
        a, d, n = W[c["name"]], c.get("d"), c["name"]
        p = c["pitch"] * (1 + g.uniform(-.045, .045) if n in VARY else 1.)
        a = pitch(a, p)
        if d and d >= 2.2 and n not in ("город гаснет", "время замедлилось", "скольжение"):      # место: ровный фон
            a = loop(a, int(d * SR))
            put(amb, fade(a / rms(a) * db(-29.5) * c["g"] / .5, min(.6, d / 4), min(.7, d / 4)), c["at"], 1., c["pan"])
            continue
        if d:
            a = fade(loop(a, int(d * SR)) if len(a) < d * SR else a[:int(d * SR)], .004, min(.25, d / 3))
        k = .50 if any(q in n for q in CLIMB) else .42
        put(sfx, a, c["at"], c["g"] * k, float(np.clip(c["pan"], -.8, .8)))
    w = np.zeros(N, "f4")
    for n, t in st.items():
        w[int(t * SR):int(ends[n] * SR)] = WET.get(n, .1)
    h = room()
    send = sfx * w[:, None]
    sfx += np.stack([fftconvolve(send[:, i], h[:, i])[:N] for i in range(2)], 1).astype("f4")
    # --------------------------------------------- голоса
    vox, V, have = np.zeros((N, 2), "f4"), {}, 0
    if os.path.isdir(o.voice):
        for f in sorted(os.listdir(o.voice)):
            m = re.match(r"0*(\d+)", f)
            if m and f.lower().rsplit(".", 1)[-1] in ("wav", "mp3", "m4a", "ogg", "oga", "opus", "aac", "flac", "webm", "mp4"):
                V[int(m[1])] = os.path.join(o.voice, f)
    duck = np.ones(N, "f4")
    for L in P.LINES:
        s = "sc" + L["scene"]
        if s not in st:
            continue
        t = st[s] + L["t"]
        duck[int((t - .12) * SR):int((t + L["d"] + .15) * SR)] = 0
        if L["n"] in V:
            a = voice(V[L["n"]], L)
            wet = dict(demon=.30, whisper=.14).get(L["fx"], .5 * WET.get(s, .1))
            r = np.stack([fftconvolve(a[:, i], h[:, i]) for i in range(2)], 1).astype("f4") * wet
            put(vox, a, t, L["g"]), put(vox, r, t, L["g"])
            have += 1
    k = int(.18 * SR)
    c = np.cumsum(np.pad(duck, (k, k), mode="edge"), dtype="f8")
    duck = ((c[2 * k:] - c[:-2 * k]) / (2 * k)).astype("f4")[:N]
    duck = np.pad(duck, (0, N - len(duck)), mode="edge")
    low = lambda x: (db(x) + (1 - db(x)) * duck)[:, None]           # noqa: E731
    x = mus * low(-6.5) + amb * low(-3) + sfx * low(-7) + vox
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "volume=3dB,alimiter=limit=0.79:attack=3:release=90:level=disabled", "-c:a", "pcm_s16le", o.out], input=x.tobytes(), check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", o.out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    q = re.findall(r"(?:I|LRA|Peak): +(-?[\d.]+) (?:LUFS|LU|dBFS)", r[r.rfind("Summary"):])
    print(f"{o.out}: {T:.1f} с, звуков {len(C)}, песен {len(M)}, голосов {have} из {sum('sc' + L['scene'] in st for L in P.LINES)}; громкость {q[0]} LUFS, разброс {q[1]}, пик {q[2]} дБ")
    if o.only is None and os.environ.get("MIX_STEMS"):
        for n, a in dict(music=mus, sfx=sfx, amb=amb).items():
            zvuk.save(os.path.join(os.environ["MIX_STEMS"], n + ".wav"), a)


if __name__ == "__main__":
    main()
