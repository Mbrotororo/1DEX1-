"""Рендер ролика кусками по 30 кадров (можно прервать и продолжить).

render.py папка [от_с до_с] [подкадры]         — считать
render.py --shots папка d1,d2*24,…             — пересчитать только эти шоты в готовых кусках (*24 — подкадры)
render.py --join папка звук.wav выход.mp4 [crf] — склеить"""
import os
import subprocess
import sys
import time

W, H, FPS, CH = 1920, 1080, 60, 30
DUR = 30.0


def main():
    out = sys.argv[1]
    a, b = (float(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, DUR)
    NS = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    import numpy as np
    import rend
    import film
    import stage
    os.makedirs(out, exist_ok=True)
    E = rend.Engine(W, H)
    stage.SKIN.update(E.skin)
    film.ruinscene.DEB["layer"] = E.deb_layer.astype(float)
    N = int(DUR * FPS)
    t0, done = time.time(), 0
    for c in range(int(a * FPS) // CH * CH, min(N, int(np.ceil(b * FPS))), CH):
        p = f"{out}/{c:05d}.mkv"
        if os.path.exists(p):
            continue
        q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "ultrafast", "-crf", "8", "-pix_fmt", "yuv444p", p + ".tmp.mkv"], stdin=subprocess.PIPE)
        for f in range(c, min(c + CH, N)):
            t = f / FPS
            if t > film.BLACK:                                      # уже темнота
                im = np.zeros((H, W, 3), "u1")
            else:
                im = E.frame(film.make(film.shot_at(t)), [t + (i + .5) / NS * .5 / FPS for i in range(NS)])
            q.stdin.write(im.tobytes())
            done += 1
        q.stdin.close()
        if q.wait():
            raise SystemExit("ffmpeg упал")
        os.replace(p + ".tmp.mkv", p)
        print(f"{min(c + CH, N)}/{N}  {(time.time() - t0) / done:.2f} с/кадр", flush=True)


def shots():
    """Поправили шот — заменить только его кадры, остальное в кусках остаётся как было."""
    out, names = sys.argv[2], {n.partition("*")[0]: int(n.partition("*")[2] or 8) for n in sys.argv[3].split(",")}
    import numpy as np
    import rend
    import film
    import stage
    E = rend.Engine(W, H)
    stage.SKIN.update(E.skin)
    film.ruinscene.DEB["layer"] = E.deb_layer.astype(float)
    assert set(names) <= {s[0] for s in film.SHOTS}, names
    N = int(DUR * FPS)
    F = [f for f in range(N) if f / FPS <= film.BLACK and film.SHOTS[film.shot_at(f / FPS)][0] in names]
    t0, done = time.time(), 0
    for c in sorted({f // CH * CH for f in F}):
        p, ok = f"{out}/{c:05d}.mkv", f"{out}/{c:05d}.ok"
        if os.path.exists(ok):                                      # уже пересчитан в прошлый запуск
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        old = np.frombuffer(raw, "u1").reshape(-1, H, W, 3)
        assert len(old) == CH, (p, len(old))
        q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "ultrafast", "-crf", "8", "-pix_fmt", "yuv444p", p + ".tmp.mkv"], stdin=subprocess.PIPE)
        for f in range(c, c + CH):
            im = old[f - c]
            if f in F:
                t = f / FPS
                NS = names[film.SHOTS[film.shot_at(t)][0]]
                im = E.frame(film.make(film.shot_at(t)), [t + (i + .5) / NS * .5 / FPS for i in range(NS)])
                done += 1
            q.stdin.write(im.tobytes())
        q.stdin.close()
        if q.wait():
            raise SystemExit("ffmpeg упал")
        os.replace(p + ".tmp.mkv", p)
        open(ok, "w").close()
        print(f"{done}/{len(F)}  {(time.time() - t0) / done:.2f} с/кадр", flush=True)


def join():
    d, wav, out = sys.argv[2:5]
    crf = sys.argv[5] if len(sys.argv) > 5 else "16"
    fs = sorted(f for f in os.listdir(d) if f.endswith(".mkv") and ".tmp" not in f)
    want = [f"{c:05d}.mkv" for c in range(0, int(DUR * FPS), CH)]
    if fs != want:
        raise SystemExit(f"не хватает кусков: {sorted(set(want) - set(fs))}")
    with open(d + "/list.txt", "w") as h:
        h.writelines(f"file '{f}'\n" for f in fs)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/list.txt", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k",
                           "-c:v", "libx264", "-preset", "slow", "-crf", crf, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-movflags", "+faststart", out])


if __name__ == "__main__":
    {"--join": join, "--shots": shots}.get(sys.argv[1], main)()
