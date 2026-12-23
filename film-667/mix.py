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

TILL = {17: 20.}                                                     # реплика кончается ровно в эту секунду сцены: ведущую обрывает, когда гаснет свет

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


def words(m):
    """Где в записи речь: от первого слова до последнего. Щелчки и касания микрофона (короче 0,08 с и в стороне от речи) не считаются."""
    e = np.convolve(m, np.ones(480) / 480, "same")
    on = np.nonzero(e > e.max() * .045)[0]
    j = np.nonzero(np.diff(on) > .15 * SR)[0]
    P = [(a, b) for a, b in zip([on[0], *on[j + 1]], [*on[j], on[-1]])]
    P = [q for q in P if q[1] - q[0] > .08 * SR] or P
    return max(0, P[0][0] - int(.05 * SR)), P[-1][1] + int(.16 * SR)


def ff(a, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, "-f", "f32le", "-"], input=a.astype("f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").reshape(-1, 2).copy()


def demon(a):
    """Хозяин: ниже на три полутона и глухой гул под словами. Ниже нельзя: проверено распознаванием речи, слова пропадают."""
    def low(k, af=""):
        x = ff(a, f"asetrate={int(SR * k)},aresample={SR},atempo={max(.5, .97 / k):.4f}{af}")
        return x / rms(x)
    x, y = low(.84), low(.55, ",lowpass=f=420")
    n = max(len(x), len(y))
    x = np.pad(x, ((0, n - len(x)), (0, 0))) + .5 * np.pad(y, ((0, n - len(y)), (0, 0)))
    return np.tanh(x / rms(x) * .35)


def voice(p, L):
    """Голос: обрезать тишину, выровнять громкость, уложить в паузу, обработать под персонажа. L["room"] — сколько секунд есть до следующей реплики или смены кадра."""
    f = L["fx"]
    a = dec(p, af="highpass=f=75,afftdn=nr=10:nf=-45")
    m = np.abs(a).max(1)
    i, j = words(m)
    a = fade(a[i:j], .02, .10)
    a = np.repeat(a.mean(1, keepdims=True), 2, 1)
    a = ff(a / rms(a) * .1, "acompressor=threshold=-26dB:ratio=3.5:attack=4:release=90,equalizer=f=250:t=q:w=1:g=-2.5,equalizer=f=3000:t=q:w=0.8:g=5")      # тихие слова ровнее, согласные чётче
    if f == "demon" or L["who"] == "ХОЗЯИН":
        a = demon(a)
    k = len(a) / SR / L["room"]
    if k > 1.03:
        q = min(k, 1.3)
        a = ff(a, f"atempo={q:.3f}")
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
        SH, st, T = film667.load(o.only and o.only.split(","))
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
    AT = sorted(st["sc" + L["scene"]] + L["t"] for L in P.LINES if "sc" + L["scene"] in st)
    said = []
    for L in P.LINES:
        s = "sc" + L["scene"]
        if s not in st:
            continue
        t, d = st[s] + L["t"], L["d"]
        if L["n"] in V:
            shot = next((q[2] for q in SH if q[1] <= t < q[2]), T)      # голос может чуть зайти на следующий кадр, но не на чужую реплику
            L["room"] = min(max(d + .25, min(shot - t + .4, d * 1.6 + .5)), next((q for q in AT if q > t + .3), T) - t - .08)
            a = voice(V[L["n"]], L)
            d = len(a) / SR
            if L["n"] in TILL:
                t = st[s] + TILL[L["n"]] - d
            said.append((t, d, L))
        duck[max(0, int((t - .12) * SR)):int((t + d + .15) * SR)] = 0
        if L["n"] in V:
            wet = dict(demon=.15, whisper=.08).get(L["fx"], .5 * WET.get(s, .1))
            r = np.stack([fftconvolve(a[:, i], h[:, i]) for i in range(2)], 1).astype("f4") * wet
            put(vox, a, t, L["g"]), put(vox, r, t, L["g"])
            have += 1

    def soft(q):
        k = int(.18 * SR)
        c = np.cumsum(np.pad(q, (k, k), mode="edge"), dtype="f8")
        q = ((c[2 * k:] - c[:-2 * k]) / (2 * k)).astype("f4")[:N]
        return np.pad(q, (0, N - len(q)), mode="edge")
    duck = soft(duck)
    low = lambda x: (db(x) + (1 - db(x)) * duck)[:, None]           # noqa: E731
    bg = mus * low(-6.5) + amb * low(-3) + sfx * low(-7)

    def over(t, d):                                                 # на сколько дБ голос громче фона в полосе речи
        i, j = int(t * SR), int((t + d) * SR)
        return 20 * np.log10(rms(bp(vox[i:j], 300, 4000)) / rms(bp(bg[i:j], 300, 4000)))
    was, dip, up = [over(t, d) for t, d, L in said], np.zeros(N, "f4"), np.zeros(N, "f4")
    for (t, d, L), q in zip(said, was):                             # где фон громкий (дождь, бой), он уступает голосу ещё, и голос чуть прибавляет
        i, j, need = max(0, int((t - .15) * SR)), int((t + d + .15) * SR), max(0., 14 - q)
        up[i:j] = np.maximum(up[i:j], min(need * .3, 3.))
        dip[i:j] = np.maximum(dip[i:j], min(need * .7, 12.))
    bg *= db(-soft(dip))[:, None]
    vox *= db(soft(up))[:, None]
    for (t, d, L), q in zip(said, was):
        n = over(t, d)
        print(f"   {L['n']:2d} {L['who']:<12} {int(t // 60)}:{t % 60:05.2f}  {d:.2f} с  громче фона на {n:.0f} дБ (было {q:.0f})" + ("   ← плохо слышно" if n < 7 else ""))
    x = bg + vox
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "volume=3dB,alimiter=limit=0.79:attack=3:release=90:level=disabled", "-c:a", "pcm_s16le", o.out], input=x.tobytes(), check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", o.out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    q = re.findall(r"(?:I|LRA|Peak): +(-?[\d.]+) (?:LUFS|LU|dBFS)", r[r.rfind("Summary"):])
    print(f"{o.out}: {T:.1f} с, звуков {len(C)}, песен {len(M)}, голосов {have} из {sum('sc' + L['scene'] in st for L in P.LINES)}; громкость {q[0]} LUFS, разброс {q[1]}, пик {q[2]} дБ")
    if o.only is None and os.environ.get("MIX_STEMS"):
        for n, a in dict(music=mus, sfx=sfx, amb=amb, voice=vox).items():
            zvuk.save(os.path.join(os.environ["MIX_STEMS"], n + ".wav"), a)


if __name__ == "__main__":
    main()
