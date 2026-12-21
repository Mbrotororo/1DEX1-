"""Рендер ролика кусками (можно прервать и продолжить): render.py ШхВ fps подкадры папка [выдержка]

Куски — lossless-близкий x264, потом render.py --join склеивает их со звуком."""
import os
import subprocess
import sys
import time

CH = 30


def main():
    W, H = map(int, sys.argv[1].split("x"))
    fps, NS, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sh = float(sys.argv[5]) if len(sys.argv) > 5 else .5
    import numpy as np
    import engine
    import film
    os.makedirs(out, exist_ok=True)
    E = engine.Engine(W, H)
    E.sky(15., .31)
    film.ID.update(E.skin_id)
    N = int(film.DUR * fps)
    t0, done = time.time(), 0
    for c in range(0, N, CH):
        p = f"{out}/{c:05d}.mkv"
        if os.path.exists(p):
            continue
        q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv444p", p + ".tmp.mkv"], stdin=subprocess.PIPE)
        for f in range(c, min(c + CH, N)):
            t = f / fps
            if t > film.TH + .66:                                 # уже темнота
                im = np.zeros((H, W, 3), "u1")
            else:
                im = E.frame(film.make(film.shot_at(t)), [t + i / NS * sh / fps for i in range(NS)])
            q.stdin.write(im.tobytes())
            done += 1
        q.stdin.close()
        if q.wait():
            raise SystemExit("ffmpeg упал")
        os.replace(p + ".tmp.mkv", p)
        print(f"{min(c + CH, N)}/{N}  {(time.time() - t0) / done:.2f} с/кадр", flush=True)


def join():
    """render.py --join папка звук.wav выход.mp4 [crf]"""
    d, wav, out = sys.argv[2:5]
    crf = sys.argv[5] if len(sys.argv) > 5 else "16"
    fs = sorted(f for f in os.listdir(d) if f.endswith(".mkv") and ".tmp" not in f)
    with open(d + "/list.txt", "w") as h:
        h.writelines(f"file '{f}'\n" for f in fs)
    a = ["-i", wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] if wav != "-" else []
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/list.txt", *a, "-c:v", "libx264", "-preset", "slow", "-crf", crf,
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-movflags", "+faststart", out])


if __name__ == "__main__":
    join() if sys.argv[1] == "--join" else main()
