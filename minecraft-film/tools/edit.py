"""Монтаж: кадры шотов → видео с музыкой (ffmpeg).

    python3 tools/edit.py edit/part1.json preview  → renders/part1_preview.mp4

Монтажный лист (JSON):
{
  "fps": 24,
  "shots": [
    {"shot": "s1_010", "in": 1, "out": 120},     # кадры шота (включительно)
    {"shot": "s1_020"}                            # весь шот
  ],
  "music": [
    {"track": "Heroic Age.mp3", "at": 0.0, "from": 0.0, "fade_in": 1.0,
     "fade_out": 2.0, "until": 60.0, "volume": 0.9}
  ]
}
at — когда трек начинается в фильме (с), from — с какой секунды трека,
until — когда трек кончается в фильме (с).
"sfx_volume" (по умолчанию 1.0) — громкость звуков шотов: renders/<шот>/sfx.wav
(blender/export_sfx.py) ложится под кадры шота с учётом in/out.
"music_gain" (по умолчанию 1.0) — общий множитель музыки.

Кадры берутся из renders/<shot>/<качество>/NNNN.png. В превью рендерится
каждый второй кадр: недостающие кадры повторяются, длительность не меняется.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS = os.environ.get("MCFILM_RENDERS", os.path.join(FILM, "renders"))
TRACKS = os.path.join(FILM, "music", "tracks")


def frames_of(shot, q):
    d = os.path.join(RENDERS, shot, q)
    out = {}
    for f in os.listdir(d):
        if f.endswith(".png") and f[:-4].isdigit():
            out[int(f[:-4])] = os.path.join(d, f)
    return out


def memory_frame(src, dst, t_in, t_out):
    """Вспышка памяти: почти без цвета, светлее, белая вспышка на краях."""
    from PIL import Image
    x = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
    g = x @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    x = x * 0.12 + g[..., None] * 0.88
    x = 0.5 + (x - 0.5) * 0.85 + 0.05
    w = max(0.0, 0.9 * (1 - t_in / 0.3)) + max(0.0, 0.85 * (1 - t_out / 0.25))
    x = np.clip(x + w, 0.0, 1.0)
    Image.fromarray((x * 255).astype(np.uint8)).save(dst)


def sfx_bus(edl, fps, out):
    """Звуки всех шотов в одну дорожку по монтажу. None — если звуков нет."""
    sr = 48000
    parts, total, have = [], 0, False
    for s in edl["shots"]:
        a, b = s["_in"], s["_out"]
        n = round((b - a + 1) / fps * sr)
        js = os.path.join(RENDERS, s["shot"], "sfx.json")
        wv = os.path.join(RENDERS, s["shot"], "sfx.wav")
        if os.path.exists(wv) and os.path.exists(js) and not s.get("mute"):
            f0 = json.load(open(js))["f0"]
            with wave.open(wv) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2)
            i = round((a - f0) / fps * sr)
            seg = x[max(i, 0):max(i, 0) + n]
            buf = np.zeros((n, 2), dtype=np.int16)
            buf[:len(seg)] = seg
            parts.append(buf)
            have = True
        else:
            parts.append(np.zeros((n, 2), dtype=np.int16))
        total += n
    if not have:
        return None
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(np.concatenate(parts).tobytes())
    return out


def main(edl_path, q="preview"):
    edl = json.load(open(edl_path))
    fps = edl.get("fps", 24)
    name = os.path.splitext(os.path.basename(edl_path))[0]
    tmp = tempfile.mkdtemp(prefix="edit_")
    n = 0
    for s in edl["shots"]:
        fr = frames_of(s["shot"], q)
        if not fr:
            raise SystemExit(f"нет кадров для {s['shot']} ({q})")
        a = s.get("in", min(fr))
        b = s.get("out", max(fr))
        s["_in"], s["_out"] = a, b
        last = None
        mem = s.get("look") == "memory"
        for f in range(a, b + 1):
            src = fr.get(f) or last
            if src is None:
                src = fr[min(k for k in fr if k >= f)]
            last = src
            n += 1
            dst = os.path.join(tmp, f"{n:06d}.png")
            if mem:
                memory_frame(src, dst, (f - a) / fps, (b - f) / fps)
            else:
                os.symlink(src, dst)
    dur = n / fps
    out = os.path.join(RENDERS, f"{name}_{q}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
           "-i", os.path.join(tmp, "%06d.png")]
    filters = []
    labels = []
    gain = edl.get("music_gain", 1.0)
    for i, m in enumerate(edl.get("music", [])):
        cmd += ["-ss", str(m.get("from", 0.0)), "-i", os.path.join(TRACKS, m["track"])]
        at = m.get("at", 0.0)
        until = min(m.get("until", dur), dur)
        length = max(until - at, 0.1)
        fi, fo = m.get("fade_in", 0.5), m.get("fade_out", 1.5)
        vol = m.get("volume", 0.9) * gain
        filters.append(
            f"[{i + 1}:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={fi},afade=t=out:st={max(length - fo, 0):.3f}:d={fo},"
            f"volume={vol},adelay={int(at * 1000)}:all=1[m{i}]")
        labels.append(f"[m{i}]")
    bus = sfx_bus(edl, fps, os.path.join(tmp, "sfx.wav"))
    if bus:
        k = len(edl.get("music", [])) + 1
        cmd += ["-i", bus]
        filters.append(f"[{k}:a]volume={edl.get('sfx_volume', 1.0)}[sfx]")
        labels.append("[sfx]")
    if labels:
        filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,"
                       f"alimiter=limit=0.95:level=disabled,atrim=0:{dur:.3f}[aout]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-t", f"{dur:.3f}", out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp)
    print(f"{out}: {dur:.1f} с, {n} кадров")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "preview")
