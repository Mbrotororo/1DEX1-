"""Плоские кадры: название, титры, субтитры черновика. Буквы — шрифт игры."""
import numpy as np
from PIL import Image
import city


def mask(s):
    """Строка → маска в пикселях шрифта, обрезанная по буквам."""
    g = city.glyphs()
    c = [np.zeros((9, 3), bool) if ch == " " else np.pad(g.get(ch, g["?"]), ((0, 1), (0, 1))) for ch in s]
    return np.hstack(c)[:, :-1]


def fit(m, w, h, W, H, cx, cy):
    """Маску растянуть до w×h и поставить серединой в (cx, cy) на полотне W×H, края мягкие на полпикселя."""
    im = Image.fromarray((m * 255).astype("u1")).resize((m.shape[1] * 8, m.shape[0] * 8), 0).resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)
    o = Image.new("L", (W, H))
    o.paste(im, (int(round(cx - w / 2)), int(round(cy - h / 2))))
    return np.asarray(o, float) / 255


def glow(a, r):
    from scipy.ndimage import gaussian_filter
    k = max(1, int(r / 3))
    h, w = a.shape
    b = a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).mean((1, 3))
    b = gaussian_filter(np.pad(b, int(4 * r / k)), r / k, truncate=4)
    p = int(4 * r / k)
    b = b[p:-p, p:-p]
    return np.asarray(Image.fromarray(b.astype("f4")).resize((w, h), Image.BICUBIC), float)


def out(x, t=0.):
    """Линейный цвет → кадр с зерном."""
    r = np.random.default_rng(int(t * 60) % 997)
    x = np.clip(x, 0, None)
    x = x / (1 + x * .25)
    return (np.clip(x ** (1 / 2.2) + (r.random(x.shape[:2] + (1,)) - .5) * .012, 0, 1) * 255).astype("u1")


def title(t, W, H, words=("ПАПКА", "667"), dur=2.9):
    """ПАПКА 667: загорается с перебоями, медленно наезжает, гаснет."""
    x = np.zeros((H, W, 3))
    if t < 0:
        return out(x, t)
    k = 1 + .035 * t / dur
    on = [(0., .05), (.12, .16), (.30, .34), (.42, 9.)]
    f0 = 1. if any(a <= t < b for a, b in on) else .06
    f1 = 1. if any(a + .22 <= t < b + .22 for a, b in on) else 0.
    e = np.clip((dur - t) / .35, 0, 1) ** 1.5
    if 1.72 < t < 1.80 or 1.90 < t < 1.93:
        f0 *= .35
    a, b = mask(words[0]), mask(words[1])
    px = W / 1920 * 17 * k
    A = fit(a, a.shape[1] * px, a.shape[0] * px, W, H, W / 2, H * .5 - 128 * W / 1920 * k)
    B = fit(b, b.shape[1] * px * 2.05, b.shape[0] * px * 2.05, W, H, W / 2, H * .5 + 105 * W / 1920 * k)
    for m, c, f in ((A, (.86, .90, .95), f0), (B, (1., .035, .03), f1)):
        if f > 0:
            s = W / 1920
            x += (m[..., None] * 1.25 + glow(m, 9 * s)[..., None] * .55 + glow(m, 42 * s)[..., None] * .60) * np.array(c) * f * e
    return out(x, t)


_F = {}


def subtitle(im, who, text):
    """Подпись реплики внизу кадра (черновик, пока нет голосов)."""
    H, W = im.shape[:2]
    k = (who, text, W)
    if k not in _F:
        px = max(1, round(W / 480))
        L, cur = [], ""
        for w in (who + ": " + text).split():
            if len(cur) + len(w) > 46:
                L.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        L.append(cur)
        ms = [mask("".join(ch if ch in city.glyphs() or ch == " " else {"«": '"', "»": '"', "…": "."}.get(ch, " ") for ch in q)).repeat(px, 0).repeat(px, 1) for q in L]
        a = np.zeros((H, W))
        y = H - int(H * .06) - len(ms) * 10 * px
        for m in ms:
            x = (W - m.shape[1]) // 2
            a[y:y + m.shape[0], max(x, 0):max(x, 0) + m.shape[1]] = m[:, :W]
            y += 10 * px
        sh = np.zeros_like(a)
        sh[px:, px:] = a[:-px, :-px]
        _F.clear()
        _F[k] = a, np.maximum(sh, 0)
    a, sh = _F[k]
    x = im.astype(float) * (1 - .8 * sh[..., None])
    return np.where(a[..., None] > 0, 245, x).astype("u1")
