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


def rect(im, x0, y0, x1, y1, c, k=1.):
    H, W = im.shape[:2]
    y0, y1, x0, x1 = (int(round(q)) for q in (y0 * H, y1 * H, x0 * W, x1 * W))
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k) + np.array(c) * k


def write(im, s, x, y, h, c, k=1.):
    """Строка шрифтом игры: x, y — левый верх, h — высота букв в долях кадра."""
    H, W = im.shape[:2]
    m = mask(s)
    q = np.asarray(Image.fromarray((m * 255).astype("u1")).resize((int(m.shape[1] * h * H / m.shape[0]), int(h * H)), 0), float) / 255 * k
    x, y = int(x * W), int(y * H)
    x0 = max(-x, 0)
    q = q[:max(H - y, 0), x0:x0 + max(W - max(x, 0), 0)]
    x = max(x, 0)
    if q.size:
        im[y:y + q.shape[0], x:x + q.shape[1]] = im[y:y + q.shape[0], x:x + q.shape[1]] * (1 - q[..., None]) + np.array(c) * q[..., None]


def onair(im, t, t0, dead):
    """Плашки новостей поверх студии; dead — когда пропадёт сигнал."""
    H, W = im.shape[:2]
    x = im.astype(float)
    rect(x, 0, .80, 1, .90, (150, 14, 20), .94), rect(x, 0, .90, 1, .965, (232, 234, 240), .95)
    rect(x, 0, .80, .205, .90, (226, 40, 40), 1.)
    write(x, "СРОЧНО", .022, .822, .058, (255, 255, 255))
    write(x, "ГОРОД ОСТАЛСЯ БЕЗ СВЕТА", .225, .826, .048, (255, 255, 255))
    run = "ОСТАВАЙТЕСЬ ДОМА   ///   НЕ ВЫКЛЮЧАЙТЕ СВЕТ   ///   ПОЛИЦИЯ НЕ ОТВЕЧАЕТ   ///   ОСТАВАЙТЕСЬ ДОМА   ///   НЕ ВЫКЛЮЧАЙТЕ СВЕТ   ///"
    write(x, run, .02 - (t - t0) * .075, .912, .038, (40, 10, 14))
    rect(x, .855, .055, .965, .115, (200, 22, 26), 1. if (t - t0) % 1. < .6 else .55)
    write(x, "ЭФИР", .876, .066, .038, (255, 255, 255))
    y = np.arange(H)[:, None, None]
    x *= 1 - .10 * (np.floor(y * 360 / H) % 2)                      # строки экрана
    g = np.random.default_rng(int(t * 60))
    k = np.clip((t - dead) / .25, 0, 1)
    if k > 0:                                                       # сигнал рвётся
        n = g.random((H // max(1, H // 180) + 1, W // max(1, W // 320) + 1)).repeat(max(1, H // 180), 0).repeat(max(1, W // 320), 1)[:H, :W]
        for _ in range(8):
            a = int(g.integers(0, H - 8))
            x[a:a + H // 30] = np.roll(x[a:a + H // 30], int(g.integers(-W // 8, W // 8)), 1)
        x = x * (1 - k) + n[..., None] * 200 * k
    return np.clip(x, 0, 255).astype("u1")


CREDITS = [("ПАПКА", .075, (.86, .90, .95), .02), ("667", .150, (1., .06, .05), .12),
           ("В РОЛЯХ", .030, (.55, .58, .64), .035), ("1DEX1", .046, (.90, .82, 1.), .012), ("Jony_XD", .046, (.90, .82, 1.), .08),
           ("КРЕСТОНОСЦЫ", .030, (.55, .58, .64), .035), ("Магистр", .042, (1., .86, .46), .010), ("Повар", .042, (1., .86, .46), .010), ("Учитель", .042, (1., .86, .46), .010), ("Молчун", .042, (1., .86, .46), .08),
           ("ДЕМОНЫ", .030, (.55, .58, .64), .035), ("Хозяин", .042, (1., .20, .16), .010), ("Бык", .042, (1., .20, .16), .010), ("Шип", .042, (1., .20, .16), .010), ("Обломок", .042, (1., .20, .16), .08),
           ("МУЗЫКА", .030, (.55, .58, .64), .035), ("Kevin MacLeod", .044, (.92, .92, .95), .014), ("incompetech.com", .030, (.80, .82, .86), .014), ("Creative Commons: By Attribution 4.0", .026, (.70, .72, .78), .024),
           ("Unseen Horrors, Crypto, The Dread, Grave Blow", .024, (.70, .72, .78), .012), ("Lightless Dawn, Virtutes Instrumenti", .024, (.70, .72, .78), .012), ("Local Forecast - Elevator, Crusade, Heartbreaking", .024, (.70, .72, .78), .012), ("Satiate, Despair and Triumph, Rains Will Fall, Darkest Child", .024, (.70, .72, .78), .08),
           ("ЗВУКИ И ТЕКСТУРЫ", .030, (.55, .58, .64), .035), ("Minecraft, Mojang Studios", .040, (.92, .92, .95), .14),
           ("СПАСИБО, ЧТО ПОСМОТРЕЛИ", .046, (.86, .90, .95), .0)]
_CR = {}


def strip(W, H):
    """Вся лента титров одной картинкой."""
    if (W, H) not in _CR:
        n = int(sum(h * 9 / 8 + g for _, h, _, g in CREDITS) * H) + 40 + 7 * len(CREDITS)
        x = np.zeros((n, W, 3))
        y = 20
        for s, h, c, g in CREDITS:
            m = mask(s)
            hh = max(int(h * H * 9 / 8), 6)
            ww = int(m.shape[1] * hh / m.shape[0])
            a = np.asarray(Image.fromarray((m * 255).astype("u1")).resize((m.shape[1] * 8, m.shape[0] * 8), 0).resize((ww, hh), Image.LANCZOS), float) / 255
            x0 = (W - ww) // 2
            x[y:y + hh, x0:x0 + ww] = a[..., None] * np.array(c)
            y += hh + int(g * H)
        pad = H // 4
        q = np.pad(x, ((pad, pad), (0, 0), (0, 0)))
        f = lambda r: np.stack([glow(q[..., i], r) for i in range(3)], -1)      # noqa: E731
        q = q * 1.15 + f(10 * W / 1920) * .45 + f(44 * W / 1920) * .20
        _CR[W, H] = (np.clip((q / (1 + q * .25)) ** (1 / 2.2), 0, 1) * 253).astype("f4")
    return _CR[W, H]


def credits_len(H=1080):
    return (sum(h * 9 / 8 + g for _, h, _, g in CREDITS) * H + H * 1.0) / 120.


def credits(t, W, H, dur):
    """Титры едут вверх: ровно два пикселя за кадр на 1080p."""
    x = strip(W, H)
    y = int(round(t * 120 * W / 1920)) - H + H // 4
    o = np.zeros((H, W, 3), "f4")
    a, b = max(y, 0), min(y + H, len(x))
    if b > a:
        o[a - y:b - y] = x[a:b]
    k = int(H * .10)
    v = (np.arange(k, dtype="f4") / k)[:, None, None]                # края мягкие
    o[:k] *= v
    o[-k:] *= v[::-1]
    o *= float(np.clip((dur - t) / .6, 0, 1))
    r = np.random.default_rng(int(t * 60) % 997).integers(0, 3, (H, W, 1), "u1")
    return o.astype("u1") + np.where(o.max(-1, keepdims=True) < 250, r, 0).astype("u1")
