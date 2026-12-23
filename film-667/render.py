"""Рендер «Папки 667» кусками по 30 кадров: можно прервать и продолжить, готовое не пересчитывается.

render.py папка [--size 1920x1080] [--ns 8] [--fps 60] [--only sc3,s2_04] [--part 1/4] [--time 540] [--subs]   — считать
render.py --join папка звук.wav выход.mp4 [--crf 16] [--only …] [--fps 60]                                      — склеить

--time — остановиться через столько секунд (код 3: ещё не всё), --part — часть работы для параллельного счёта, --subs — субтитры в первой сцене."""
import argparse
import os
import shutil
import subprocess
import sys
import time

CH = 30


def ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def pieces(SH, fps, only=None):
    """→ [(шот, кусок, первый кадр, последний, начало сцены, сборка)]"""
    out = []
    for name, a, b, s0, mk in SH:
        if only and not any(q == name or q == "sc" + name[1:].split("_")[0] for q in only):
            continue
        f0, f1 = round(a * fps), round(b * fps)
        out += [(name, i, c, min(c + CH, f1), s0, mk) for i, c in enumerate(range(f0, f1, CH))]
    return out


def main(o):
    import numpy as np
    import film667 as film
    import play
    import scenes_places                                            # noqa: F401
    import scenes_still
    import titles
    import eng
    W, H = map(int, o.size.split("x"))
    SH, _, N = film.load(sorted({q if q.startswith("sc") else "sc" + q[1:].split("_")[0] for q in o.only}) if o.only else None)
    todo = pieces(SH, o.fps, o.only)
    if o.part:
        i, n = map(int, o.part.split("/"))
        k = len(todo)
        todo = todo[k * (i - 1) // n:k * i // n]
    os.makedirs(o.out, exist_ok=True)
    todo = [q for q in todo if not os.path.exists(f"{o.out}/{q[0]}_{q[1]:03d}.mkv")]
    if not todo:
        print("всё готово")
        return
    E = eng.Engine(W, H)
    scenes_still.E = E
    ff, t0, done, all_ = ffmpeg(), time.time(), 0, sum(q[3] - q[2] for q in todo)
    code = ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "8", "-pix_fmt", "yuv444p"] if W > 1000 or not o.subs else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    cur, fn = None, None
    for name, i, a, b, s0, mk in todo:
        if name != cur:
            cur, fn = name, mk()
        L = [q for q in play.LINES if q["scene"] == name[1:].split("_")[0]] if o.subs and name.startswith("s1_") else []      # 1DEX1: титры только в начале
        p = f"{o.out}/{name}_{i:03d}.mkv"
        q = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(o.fps), "-i", "-", *code, p + ".tmp.mkv"], stdin=subprocess.PIPE)
        for f in range(a, b):
            t = f / o.fps - s0
            play.CHECK.clear()
            if getattr(fn, "flat", False):
                im = fn(t, W, H)
            else:
                im = E.frame(fn, [t + (j + .5) / o.ns * .5 / 60 for j in range(o.ns)])
                if hasattr(fn, "over"):
                    im = fn.over(t, im)
            for l in L:
                if l["t"] <= t < l["t"] + l["d"] + .15:
                    im = titles.subtitle(im, l["who"], l["text"])
            q.stdin.write(np.ascontiguousarray(im).tobytes())
            done += 1
        q.stdin.close()
        if q.wait():
            raise SystemExit("ffmpeg упал")
        os.replace(p + ".tmp.mkv", p)
        v = (time.time() - t0) / done
        print(f"{name} {i}  {done}/{all_}  {v:.3f} с/кадр  осталось {v * (all_ - done) / 60:.1f} мин", flush=True)
        if o.time and time.time() - t0 > o.time and done < all_:
            sys.exit(3)
    print("всё готово")


def join(o):
    import film667 as film
    SH, _, N = film.load(sorted({q if q.startswith("sc") else "sc" + q[1:].split("_")[0] for q in o.only}) if o.only else None)
    want = [f"{q[0]}_{q[1]:03d}.mkv" for q in pieces(SH, o.fps, o.only)]
    no = [q for q in want if not os.path.exists(f"{o.out}/{q}")]
    if no:
        raise SystemExit(f"не хватает кусков: {len(no)}, первые: {no[:5]}")
    with open(o.out + "/list.txt", "w", encoding="utf-8") as h:
        h.writelines(f"file '{f}'\n" for f in want)
    a = ["-i", o.wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] if o.wav and o.wav != "-" else []
    subprocess.check_call([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", o.out + "/list.txt", *a, "-c:v", "libx264", "-preset", o.preset, "-crf", str(o.crf), "-pix_fmt", "yuv420p",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-movflags", "+faststart", o.mp4])


if __name__ == "__main__":
    A = argparse.ArgumentParser()
    A.add_argument("--join", action="store_true"), A.add_argument("out"), A.add_argument("wav", nargs="?"), A.add_argument("mp4", nargs="?")
    A.add_argument("--size", default="1920x1080"), A.add_argument("--ns", type=int, default=8), A.add_argument("--fps", type=int, default=60), A.add_argument("--only", type=lambda s: s.split(","))
    A.add_argument("--part"), A.add_argument("--time", type=float), A.add_argument("--subs", action="store_true"), A.add_argument("--crf", type=int, default=16), A.add_argument("--preset", default="slow")
    o = A.parse_args()
    join(o) if o.join else main(o)
