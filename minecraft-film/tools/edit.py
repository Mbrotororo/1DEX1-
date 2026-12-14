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

Кадры берутся из renders/<shot>/<качество>/NNNN.png. В превью рендерится
каждый второй кадр: недостающие кадры повторяются, длительность не меняется.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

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
        last = None
        for f in range(a, b + 1):
            src = fr.get(f) or last
            if src is None:
                src = fr[min(k for k in fr if k >= f)]
            last = src
            n += 1
            os.symlink(src, os.path.join(tmp, f"{n:06d}.png"))
    dur = n / fps
    out = os.path.join(RENDERS, f"{name}_{q}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
           "-i", os.path.join(tmp, "%06d.png")]
    filters = []
    labels = []
    for i, m in enumerate(edl.get("music", [])):
        cmd += ["-ss", str(m.get("from", 0.0)), "-i", os.path.join(TRACKS, m["track"])]
        at = m.get("at", 0.0)
        until = min(m.get("until", dur), dur)
        length = max(until - at, 0.1)
        fi, fo = m.get("fade_in", 0.5), m.get("fade_out", 1.5)
        vol = m.get("volume", 0.9)
        filters.append(
            f"[{i + 1}:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={fi},afade=t=out:st={max(length - fo, 0):.3f}:d={fo},"
            f"volume={vol},adelay={int(at * 1000)}:all=1[m{i}]")
        labels.append(f"[m{i}]")
    if labels:
        filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,"
                       f"atrim=0:{dur:.3f}[aout]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-t", f"{dur:.3f}", out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp)
    print(f"{out}: {dur:.1f} с, {n} кадров")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "preview")
