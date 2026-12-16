"""Звуки шота: renders/<шот>/sfx.json → renders/<шот>/sfx.wav (48 кГц, стерео).

    python3 tools/sfx_mix.py renders/s1_030/sfx.json [out.wav]

Каждое событие {t, file, vol, pitch, pan}: ogg декодирует ffmpeg, высота тона
— передискретизацией (как в игре: выше — короче), панорама — равной мощности.
"synth/..." — звуки, которых нет в игре, синтезируются здесь (SYNTH).
"""

import json
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000
_cache = {}


def decode(path):
    """ogg → float32 (n, 2) @ 48 кГц. Есть ffmpeg — им; нет (Windows, внутри
    Blender) — встроенным в Blender audaspace, результат тот же."""
    if path not in _cache:
        import shutil
        if shutil.which("ffmpeg"):
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le",
                                  "-ac", "2", "-ar", str(SR), "-"],
                                 check=True, capture_output=True).stdout
            x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
        else:
            import aud
            snd = aud.Sound(path)
            if int(snd.specs[0]) != SR:
                snd = snd.resample(SR, True)
            x = np.asarray(snd.data(), dtype=np.float32)
            if x.ndim == 1:
                x = x[:, None]
            # моно → стерео как у ffmpeg: в каждый канал с −3 дБ (по нему настроен микс)
            x = np.repeat(x * np.float32(0.70710677), 2, axis=1) if x.shape[1] == 1 \
                else x[:, :2].copy()
        _cache[path] = x
    return _cache[path]


# ---------------------------------------------------------------------------
# синтез
# ---------------------------------------------------------------------------

def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / d)


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _lowpass(x, cut):
    k = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):          # короткие звуки: хватает и цикла
        acc = (1 - k) * x[i] + k * acc
        y[i] = acc
    return y


def synth(name, seed=0, dur=None):
    if name == "synth/wind":                       # ветер: фон на улице
        n = int((dur or 8.0) * SR)
        rng = np.random.default_rng(seed)
        x = rng.standard_normal(n).astype(np.float32)
        # розовее: два фильтра, порывы — медленная модуляция
        k1 = np.exp(-2 * np.pi * 380 / SR)
        y = np.empty_like(x)
        acc = 0.0
        step = 2048                                  # блоками: цикл по всем отсчётам медленный
        for i in range(0, n, step):
            seg = x[i:i + step]
            out = np.empty_like(seg)
            for j in range(len(seg)):
                acc = (1 - k1) * seg[j] + k1 * acc
                out[j] = acc
            y[i:i + step] = out
        t = np.arange(n) / SR
        g = 0.55 + 0.25 * np.sin(2 * np.pi * 0.11 * t + rng.uniform(0, 6)) + \
            0.2 * np.sin(2 * np.pi * 0.047 * t + rng.uniform(0, 6))
        fade = np.minimum(np.minimum(t / 1.0, 1.0), np.minimum((t[-1] - t) / 1.0, 1.0))
        y = y * g * fade
        y = 0.8 * y / (np.abs(y).max() + 1e-9)
        yl = y
        yr = np.roll(y, int(0.013 * SR))             # немного шире стерео
        return np.stack([yl, yr], axis=1).astype(np.float32)
    if name == "synth/clap":                       # хлопок ладоней
        n = int(0.16 * SR)
        x = _noise(n, seed)
        x = x - _lowpass(x, 900)                   # без низа
        e = np.zeros(n)
        for off, amp in ((0.0, 0.6), (0.008, 0.8), (0.016, 1.0)):
            i = int(off * SR)
            e[i:] += amp * _env(n - i, 0.001, 0.012)
        y = 0.9 * x * e / (np.abs(x * e).max() + 1e-9)
    elif name == "synth/heartbeat":                # «тук-тук»
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        y = np.zeros(n)
        for off, amp in ((0.0, 1.0), (0.24, 0.7)):
            m = t >= off
            tt = t[m] - off
            y[m] += amp * np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 30)) * tt) * \
                np.exp(-tt * 14) * np.minimum(tt / 0.004, 1)
        y = 0.95 * y / np.abs(y).max()
    elif name == "synth/whoosh":                   # свист в воздухе
        n = int(0.45 * SR)
        x = _noise(n, seed)
        x = _lowpass(x, 2500) - _lowpass(x, 400)
        t = np.arange(n) / n
        y = x * np.sin(np.pi * t) ** 2
        y = 0.8 * y / (np.abs(y).max() + 1e-9)
    elif name == "synth/shh":                      # «тс-с-с»
        n = int(0.85 * SR)
        x = _noise(n, seed)
        x = x - _lowpass(x, 2200)
        x = _lowpass(x, 7000)
        t = np.arange(n) / n
        y = x * np.minimum(t / 0.12, 1.0) * np.minimum((1 - t) / 0.35, 1.0)
        y = 0.7 * y / (np.abs(y).max() + 1e-9)
    elif name == "synth/thud":                     # глухой удар
        n = int(0.35 * SR)
        t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 12)
        y += 0.3 * _lowpass(_noise(n, seed), 600) * np.exp(-t * 30)
        y = 0.9 * y / np.abs(y).max()
    else:
        raise KeyError(name)
    y = y.astype(np.float32)
    return np.stack([y, y], axis=1)


# ---------------------------------------------------------------------------
# микс
# ---------------------------------------------------------------------------

def pitched(x, pitch):
    if abs(pitch - 1.0) < 1e-3:
        return x
    n = max(2, int(len(x) / pitch))
    src = np.linspace(0, len(x) - 1, n)
    i = np.floor(src).astype(int)
    f = (src - i)[:, None]
    j = np.minimum(i + 1, len(x) - 1)
    return (x[i] * (1 - f) + x[j] * f).astype(np.float32)


def mix(json_path, out=None):
    d = json.load(open(json_path))
    fps, f0, f1 = d["fps"], d["f0"], d["f1"]
    root = d.get("sounds") or os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "minecraft_assets", "sounds")
    if not os.path.isdir(root):
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "minecraft_assets", "sounds")
    dur = (f1 - f0 + 1) / fps
    buf = np.zeros((int(dur * SR) + SR * 4, 2), dtype=np.float32)
    for k, e in enumerate(d["events"]):
        if e["file"].startswith("synth/"):
            x = synth(e["file"], seed=k, dur=e.get("dur"))
        else:
            x = decode(os.path.join(root, e["file"]))
        x = pitched(x, e.get("pitch", 1.0))
        if e.get("fade"):                               # плавно стихает (секунды от начала звука)
            ta, tb = e["fade"]
            tt = np.arange(len(x)) / SR
            env = np.clip((tb - tt) / max(tb - ta, 1e-3), 0.0, 1.0).astype(np.float32)
            x = x * env[:, None]
        pan = e.get("pan", 0.0)
        a = (pan + 1) * np.pi / 4                       # равная мощность
        g = np.array([np.cos(a), np.sin(a)], dtype=np.float32) * np.sqrt(2) * e["vol"]
        i = int(round(e["t"] * SR))
        if i < 0:
            x = x[-i:]
            i = 0
        n = min(len(x), len(buf) - i)
        if n > 0:
            buf[i:i + n] += x[:n] * g
    buf = buf[:int(dur * SR)]
    peak = float(np.abs(buf).max()) if len(buf) else 0.0
    if peak > 0.95:                                     # мягкий ограничитель
        buf = np.tanh(buf / 0.95) * 0.95
    out = out or os.path.splitext(json_path)[0] + ".wav"
    pcm = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{out}: {dur:.1f} с, {len(d['events'])} звуков, пик {peak:.2f}")
    return out


if __name__ == "__main__":
    mix(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
