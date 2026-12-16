"""Монтаж внутри Blender (без ffmpeg): кадры шотов + музыка + звуки → MP4.

    blender -b --factory-startup -P tools/assemble.py -- edit/part1.json final60
    blender -b --factory-startup -P tools/assemble.py -- edit/part1.json preview --fps 60

Второй аргумент — папка кадров шота: renders/<шот>/<папка>/NNNN.png|jpg.
Частота видео: --fps, иначе число в конце имени папки (final60 → 60), иначе
"fps" монтажного листа (24). Тайминг монтажного листа (in/out шотов в кадрах
анимации 24/с, "at"/"from"/"until" музыки в секундах) от частоты не зависит:
длительность фильма та же, кадров в секунду больше.

Шот в листе может нести "look": "memory" (вспышка памяти: обесцвечен, белые
вспышки на краях) и "mute": true (без своих звуков).

Звук: музыка декодируется встроенным в Blender audaspace (mp3), звуки шотов —
renders/<шот>/sfx.wav (blender/export_sfx.py). Всё сводится в numpy, сверху
мягкий ограничитель (не хрипит на пиках), и ложится одной дорожкой.
"""

import json
import math
import os
import re
import sys
import wave

import aud
import bpy
import numpy as np

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.environ.get("MCFILM_RENDERS", os.path.join(FILM, "renders"))
TRACKS = os.path.join(FILM, "music", "tracks")
SR = 48000
LIMIT = 0.93


def frames_of(d):
    out = {}
    if os.path.isdir(d):
        for f in os.listdir(d):
            stem, ext = os.path.splitext(f)
            if ext.lower() in (".png", ".jpg", ".jpeg") and stem.isdigit() \
                    and os.path.getsize(os.path.join(d, f)) > 0:
                out[int(stem)] = f
    return out


def _resampled(snd):
    rate = snd.specs[0]
    if int(rate) == SR:
        return snd
    for args in ((SR, aud.RESAMPLE_QUALITY_HIGH) if hasattr(aud, "RESAMPLE_QUALITY_HIGH")
                 else (), (SR, True), (SR,)):
        try:
            return snd.resample(*args)
        except (TypeError, AttributeError):
            continue
    return snd


def music_track(m, total_s, gain):
    """Один трек: кусок [from, from+длина), затухания, громкость → (начало, сэмплы)."""
    at = m.get("at", 0.0)
    until = min(m.get("until", total_s), total_s)
    length = max(until - at, 0.1)
    snd = aud.Sound(os.path.join(TRACKS, m["track"]))
    snd = _resampled(snd.limit(m.get("from", 0.0), m.get("from", 0.0) + length))
    if snd.specs[1] != 2:
        snd = snd.rechannel(2)
    x = np.asarray(snd.data(), dtype=np.float32)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    rate = snd.specs[0]
    if int(rate) != SR:   # запасной путь, если resample не сработал
        t = np.arange(int(len(x) * SR / rate)) * (rate / SR)
        x = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)
    x = x[:int(length * SR)].copy()
    n = len(x)
    fi, fo = m.get("fade_in", 0.5), m.get("fade_out", 1.5)
    env = np.ones(n, dtype=np.float32)
    k = min(int(fi * SR), n)
    if k > 0:
        env[:k] = np.linspace(0.0, 1.0, k)
    k = min(int(fo * SR), n)
    if k > 0:
        env[n - k:] *= np.linspace(1.0, 0.0, k)
    x *= (env * m.get("volume", 0.9) * gain)[:, None]
    return int(round(at * SR)), x


def limiter(x, limit=LIMIT, block=240, release_s=0.25):
    """Мягкий ограничитель по блокам 5 мс: атака мгновенная (с заглядыванием на
    блок вперёд), отпускание плавное."""
    n = len(x)
    nb = (n + block - 1) // block
    pad = np.zeros((nb * block, 2), dtype=np.float32)
    pad[:n] = x
    peak = np.abs(pad).reshape(nb, block, 2).max(axis=(1, 2))
    g = np.minimum(1.0, limit / np.maximum(peak, 1e-9))
    g = np.minimum(g, np.concatenate([g[1:], g[-1:]]))          # заглянуть вперёд
    step = block / (release_s * SR)
    out = g.copy()
    for i in range(1, nb):
        out[i] = min(g[i], out[i - 1] + step)
    per = np.interp(np.arange(nb * block), np.arange(nb) * block + block / 2, out)
    y = pad * per[:, None].astype(np.float32)
    return np.clip(y[:n], -0.999, 0.999)


def memory_look(sed, st, name, g0, n, fps):
    """Вспышка памяти: почти без цвета, светлее и мягче, белая вспышка на входе
    и на выходе (монтажный лист: "look": "memory")."""
    st.color_saturation = 0.12
    st.color_multiply = 1.06
    m = st.modifiers.new("memory_bc", type="BRIGHT_CONTRAST")
    m.bright = 0.05
    m.contrast = -0.15
    fl = sed.strips.new_effect(f"{name}_flash", type="COLOR", channel=3, frame_start=g0 + 1,
                               length=n)
    fl.color = (1.0, 1.0, 1.0)
    fl.blend_type = "ADD"
    k_in = max(2, int(round(0.3 * fps)))
    k_out = max(2, int(round(0.25 * fps)))
    for f, v in ((g0 + 1, 0.9), (g0 + 1 + k_in, 0.0), (g0 + n - k_out, 0.0), (g0 + n, 0.85)):
        fl.blend_alpha = v
        fl.keyframe_insert("blend_alpha", frame=f)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    edl_path, qdir = argv[0], argv[1]
    edl = json.load(open(edl_path if os.path.isabs(edl_path) else os.path.join(FILM, edl_path)))
    anim_fps = edl.get("fps", 24)
    if "--fps" in argv:
        fps = int(argv[argv.index("--fps") + 1])
    else:
        mm = re.search(r"(\d+)$", qdir)
        fps = int(mm.group(1)) if mm else anim_fps
    name = os.path.splitext(os.path.basename(edl_path))[0]
    out = os.path.join(RENDERS, f"{name}_{qdir}{'' if qdir.endswith(str(fps)) else fps}.mp4")
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]

    # --- шоты на общей шкале времени (секунды) ---
    shots, t = [], 0.0
    for s in edl["shots"]:
        d = os.path.join(RENDERS, s["shot"], qdir)
        fr = frames_of(d)
        if not fr:
            raise SystemExit(f"нет кадров: {d}")
        rng = {}
        rp = os.path.join(d, "range.json")
        if os.path.exists(rp):
            rng = json.load(open(rp))
        dir_fps = rng.get("fps", fps if re.search(r"\d+$", qdir) else anim_fps)
        r = dir_fps / anim_fps
        a = s.get("in", rng.get("f0", math.ceil(min(fr) / r)))
        b = s.get("out", rng.get("f1", math.floor(max(fr) / r)))
        dur = (b - a + 1) / anim_fps
        shots.append(dict(shot=s["shot"], dir=d, fr=fr, a=a, b=b, r=r, t0=t, dur=dur,
                          look=s.get("look"), mute=bool(s.get("mute", False))))
        t += dur
    total = t
    n_frames = int(round(total * fps))
    print(f"ASSEMBLE {name}: {len(shots)} шотов, {total:.2f} с, {n_frames} кадров по {fps}/с")

    # --- видео: какой кадр шота в каждый кадр фильма ---
    sc = bpy.context.scene
    sed = sc.sequence_editor_create()
    keys_cache = {}
    first_img = None
    for sh in shots:
        g0 = int(round(sh["t0"] * fps))
        g1 = int(round((sh["t0"] + sh["dur"]) * fps))
        ks = keys_cache.setdefault(sh["shot"], sorted(sh["fr"]))
        names = []
        for g in range(g0, g1):
            local = sh["a"] + (g / fps - sh["t0"]) * anim_fps   # кадр анимации (дробный)
            want = int(round(local * sh["r"]))
            if want in sh["fr"]:
                k = want
            else:   # нет такого кадра (превью через кадр): ближайший предыдущий
                prev = [v for v in ks if v <= want]
                k = prev[-1] if prev else ks[0]
            names.append(sh["fr"][k])
        if not names:
            continue
        st = sed.strips.new_image(sh["shot"], os.path.join(sh["dir"], names[0]),
                                  channel=2, frame_start=g0 + 1)
        for nm in names[1:]:
            st.elements.append(nm)
        try:
            st.colorspace_settings.name = "sRGB"
        except TypeError:
            pass
        if sh["look"] == "memory":
            memory_look(sed, st, sh["shot"], g0, len(names), fps)
        if first_img is None:
            first_img = os.path.join(sh["dir"], names[0])

    # --- звук ---
    total_n = int(round(total * SR))
    mix = np.zeros((total_n, 2), dtype=np.float32)
    gain = edl.get("music_gain", 1.0)
    for m in edl.get("music", []):
        i0, x = music_track(m, total, gain)
        j = min(len(x), total_n - i0)
        if j > 0:
            mix[i0:i0 + j] += x[:j]
    sfx_vol = edl.get("sfx_volume", 1.0)
    for sh in shots:
        js = os.path.join(RENDERS, sh["shot"], "sfx.json")
        wv = os.path.join(RENDERS, sh["shot"], "sfx.wav")
        if sh["mute"]:
            continue
        if not (os.path.exists(js) and os.path.exists(wv)):
            print(f"  нет звуков шота {sh['shot']}")
            continue
        f0 = json.load(open(js))["f0"]
        with wave.open(wv) as w:
            rate = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2)
        x = x.astype(np.float32) / 32768.0
        if rate != SR:
            tt = np.arange(int(len(x) * SR / rate)) * (rate / SR)
            x = np.stack([np.interp(tt, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)
        i = int(round((sh["a"] - f0) / anim_fps * SR))
        n = int(round(sh["dur"] * SR))
        seg = x[max(i, 0):max(i, 0) + n]
        o = int(round(sh["t0"] * SR))
        j = min(len(seg), total_n - o)
        mix[o:o + j] += seg[:j] * sfx_vol
    peak = float(np.abs(mix).max()) if total_n else 0.0
    mix = limiter(mix)
    wav = os.path.splitext(out)[0] + "_audio.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())
    snd = sed.strips.new_sound("audio", wav, channel=1, frame_start=1)
    print(f"  звук: пик до ограничителя {peak:.2f}")

    # --- вывод ---
    img = bpy.data.images.load(first_img)
    sc.render.resolution_x, sc.render.resolution_y = img.size
    sc.render.resolution_percentage = 100
    sc.render.fps, sc.render.fps_base = fps, 1.0
    sc.frame_start, sc.frame_end = 1, n_frames
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.use_sequencer = True
    sc.render.use_compositing = False
    im = sc.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    ff = sc.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "HIGH"
    ff.ffmpeg_preset = "GOOD"
    ff.gopsize = fps
    ff.audio_codec = "AAC"
    ff.audio_bitrate = 256
    ff.audio_channels = "STEREO"
    ff.audio_mixrate = SR
    sc.render.filepath = out
    bpy.ops.render.render(animation=True)
    print(f"DONE {out}: {total:.1f} с, {n_frames} кадров, {fps} кадров/с")


main()
