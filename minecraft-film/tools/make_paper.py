"""Старая бумага для Легенды: props/paper.png (2048×1152) и props/paper_back.png.

Кремовая основа, пятна, волокна, зерно, «рыжие» точки, тёмные обожжённые края.
Без внешних картинок: всё шумом (numpy), сид фиксированный.

    python3 tools/make_paper.py
"""

import os

import numpy as np
from PIL import Image, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "props")
W, H = 2048, 1152


def _noise(rng, w, h, scale):
    """Плавный шум: случайная сетка, увеличенная бикубически."""
    gw, gh = max(2, w // scale), max(2, h // scale)
    g = rng.random((gh, gw)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0


def _fbm(rng, w, h, scales):
    acc = np.zeros((h, w), np.float32)
    tot = 0.0
    for s, a in scales:
        acc += _noise(rng, w, h, s) * a
        tot += a
    return acc / tot


def make(seed=7, base=(236, 221, 186)):
    rng = np.random.default_rng(seed)
    img = np.ones((H, W, 3), np.float32) * np.array(base, np.float32) / 255.0
    # крупные пятна и мелкая неравномерность
    mott = _fbm(rng, W, H, [(380, 1.0), (140, 0.6), (40, 0.25)])
    img *= (0.93 + 0.12 * mott)[..., None]
    # зерно
    grain = rng.normal(0, 1, (H, W)).astype(np.float32)
    grain = np.asarray(Image.fromarray(((grain * 0.5 + 2) * 60).clip(0, 255).astype(np.uint8))
                       .filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255.0
    img *= (0.975 + 0.05 * (grain - grain.mean()) / (grain.std() + 1e-6) * 0.5)[..., None]
    # волокна: короткие тонкие штрихи
    fib = Image.new("L", (W, H), 0)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(fib)
    for _ in range(5200):
        x, y = rng.random() * W, rng.random() * H
        a = rng.random() * np.pi
        L = 6 + rng.random() * 26
        dr.line([(x, y), (x + np.cos(a) * L, y + np.sin(a) * L)],
                fill=int(40 + rng.random() * 90), width=1)
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255.0
    img *= (1.0 - 0.07 * fib)[..., None]
    # чайные пятна с тёмным ободком
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    stain_col = np.array([0.78, 0.62, 0.40], np.float32)
    for _ in range(7):
        cx, cy = rng.random() * W, rng.random() * H
        r = 60 + rng.random() * 220
        wob = _noise(rng, W, H, 90) * 0.35 + 0.82
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (r * wob)
        inside = np.clip(1.0 - d, 0, 1) ** 0.6 * 0.10
        rim = np.exp(-((d - 1.0) / 0.035) ** 2) * 0.10
        k = (inside + rim)[..., None] * rng.uniform(0.4, 1.0)
        img = img * (1 - k) + img * stain_col * k
    # рыжие точки (foxing)
    for _ in range(140):
        cx, cy = rng.random() * W, rng.random() * H
        r = 1.5 + rng.random() ** 3 * 9
        x0, x1 = int(max(cx - 3 * r, 0)), int(min(cx + 3 * r, W))
        y0, y1 = int(max(cy - 3 * r, 0)), int(min(cy + 3 * r, H))
        if x1 <= x0 or y1 <= y0:
            continue
        sub_d = np.sqrt((xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2) / r
        k = (np.exp(-sub_d ** 2) * rng.uniform(0.15, 0.45))[..., None]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - k) + np.array([0.55, 0.36, 0.18]) * k
    # обожжённые неровные края
    ex = np.minimum(xx, W - 1 - xx) / W
    ey = np.minimum(yy, H - 1 - yy) / H
    edge = np.minimum(ex * 1.0, ey * 1.6)
    jag = _fbm(rng, W, H, [(60, 1.0), (16, 0.5)])
    e = np.clip((edge + (jag - 0.5) * 0.035) / 0.11, 0, 1)
    burn = (1 - e) ** 2.2
    img = img * (1 - 0.55 * burn[..., None]) + np.array([0.30, 0.17, 0.07]) * 0.55 * burn[..., None] * 0.6
    img = np.clip(img, 0, 1)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    front = make(7)
    Image.fromarray((front * 255).astype(np.uint8)).save(os.path.join(OUT, "paper.png"))
    back = make(11, base=(226, 210, 172))
    Image.fromarray((back * 255).astype(np.uint8)).save(os.path.join(OUT, "paper_back.png"))
    print("props/paper.png, props/paper_back.png")


if __name__ == "__main__":
    main()
