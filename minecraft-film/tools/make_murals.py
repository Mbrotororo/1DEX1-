"""Росписи на стенах комнаты яйца (пиксель-арт, 16 пикселей на блок).

    python3 tools/make_murals.py        → props/mural_*.png (112×48 = 7×3 блока)

Старая фреска по известняку: выцветшие краски, тёмный контур, рамка, трещины.
* mural_moon     (запад)  — три картинки: красная луна над яйцом, трещина,
                            из скорлупы выглядывает дракончик;
* mural_chosen   (юг)    — фигурка без лица держит светящееся яйцо;
* mural_dragons  (восток) — стая драконов над горами (Легенда);
* mural_oath     (север)  — рыцари скрестили мечи над яйцом на постаменте.
"""

import os
import random

from PIL import Image, ImageDraw

W, H = 112, 48
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "props")

PLASTER = (214, 204, 182)
INK = (58, 44, 40)
FRAME = (120, 62, 44)
OCHRE = (196, 150, 82)
NIGHT = (52, 62, 96)
NIGHT2 = (70, 82, 120)
EGG = (34, 22, 44)
EGG_HI = (88, 52, 112)
PURPLE = (176, 92, 214)
RED = (178, 48, 40)
GOLD = (226, 186, 92)
GLOW = (252, 238, 196)
STONE = (126, 122, 118)
GREEN = (96, 124, 72)
SNOW = (232, 232, 228)
STEEL = (170, 176, 184)


def canvas(bg=PLASTER):
    im = Image.new("RGB", (W, H), bg)
    return im, ImageDraw.Draw(im)


def frame(d, x0=0, y0=0, x1=W - 1, y1=H - 1):
    d.rectangle((x0, y0, x1, y1), outline=FRAME)
    d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), outline=OCHRE)


def egg(d, cx, cy, w=7, h=9, glow=False):
    d.ellipse((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), fill=EGG, outline=INK)
    d.point([(cx - 1, cy - 2), (cx + 1, cy), (cx - 2, cy + 1)], fill=EGG_HI)
    d.point([(cx + 1, cy - 3), (cx - 1, cy + 2)], fill=PURPLE)
    if glow:
        for r in (w + 4, w + 2):
            d.ellipse((cx - r // 2 - 2, cy - h // 2 - 3, cx + r // 2 + 2, cy + h // 2 + 3),
                      outline=GLOW)


def pedestal(d, cx, base):
    d.rectangle((cx - 5, base - 3, cx + 5, base), fill=(40, 34, 52), outline=INK)
    d.line((cx - 4, base - 2, cx + 4, base - 2), fill=(70, 56, 92))


def person(d, x, y, body=(120, 80, 60), head=(214, 170, 130), face=True, kneel=False,
           arms_up=False):
    """Человечек в духе Minecraft, x, y — левый верхний угол головы (3×3)."""
    d.rectangle((x, y, x + 2, y + 2), fill=head)
    if not face:
        d.rectangle((x, y, x + 2, y + 2), fill=GLOW)
    d.rectangle((x, y + 3, x + 2, y + 6), fill=body)
    if arms_up:
        d.line((x - 1, y + 3, x - 1, y), fill=body)
        d.line((x + 3, y + 3, x + 3, y), fill=body)
    else:
        d.line((x - 1, y + 3, x - 1, y + 6), fill=body)
        d.line((x + 3, y + 3, x + 3, y + 6), fill=body)
    if kneel:
        d.line((x, y + 7, x + 2, y + 7), fill=(70, 60, 70))
        d.point((x + 3, y + 7), fill=(70, 60, 70))
    else:
        d.line((x, y + 7, x, y + 9), fill=(70, 60, 70))
        d.line((x + 2, y + 7, x + 2, y + 9), fill=(70, 60, 70))


def dragon(d, x, y, s=1.0, col=(30, 26, 38), eye=PURPLE, flip=False):
    """Силуэт дракона Края в полёте: тело, шея, голова, крылья, хвост."""
    def P(px, py):
        return (x + (-px if flip else px) * s, y + py * s)
    d.polygon([P(0, 0), P(10, -1), P(14, 1), P(10, 2), P(0, 2)], fill=col)      # тело
    d.polygon([P(10, -1), P(15, -3), P(17, -3), P(17, -1), P(14, 1)], fill=col)   # шея, голова
    d.polygon([P(3, 0), P(6, -8), P(9, -9), P(8, 0)], fill=col)                    # крыло
    d.polygon([P(4, 1), P(2, 6), P(7, 3)], fill=(54, 48, 64))                      # дальнее крыло
    d.line([P(0, 1), P(-6, 2), P(-9, 0)], fill=col)                                # хвост
    d.point(P(16, -2), fill=eye)


def mountains(d, base, rng, col=(108, 112, 128), snow=SNOW):
    x = 2
    while x < W - 2:
        h = rng.randint(8, 16)
        w = rng.randint(10, 18)
        d.polygon([(x, base), (x + w // 2, base - h), (x + w, base)], fill=col)
        d.polygon([(x + w // 2 - 2, base - h + 3), (x + w // 2, base - h),
                   (x + w // 2 + 2, base - h + 3)], fill=snow)
        x += w - rng.randint(2, 5)


def age(im, rng, fade=0.22, cracks=5):
    """Выцветание к цвету штукатурки, зерно, трещины, осыпавшиеся пятна."""
    px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            n = rng.randint(-9, 9)
            px[x, y] = tuple(max(0, min(255, int(c * (1 - fade) + p * fade) + n))
                             for c, p in zip((r, g, b), PLASTER))
    d = ImageDraw.Draw(im)
    for _ in range(cracks):
        x, y = rng.randint(4, W - 5), rng.randint(3, H - 4)
        for _ in range(rng.randint(4, 9)):
            nx, ny = x + rng.choice((-1, 0, 1)), y + rng.choice((-1, 1))
            if 2 <= nx < W - 2 and 2 <= ny < H - 2:
                d.point((nx, ny), fill=(150, 138, 120))
            x, y = nx, ny
    for _ in range(4):                    # осыпалась краска — светлые пятна
        x, y = rng.randint(3, W - 6), rng.randint(3, H - 6)
        d.rectangle((x, y, x + rng.randint(1, 3), y + rng.randint(0, 2)), fill=PLASTER)
    return im


def mural_moon(rng):
    im, d = canvas()
    for i, x0 in enumerate((2, 38, 74)):
        d.rectangle((x0 + 1, 3, x0 + 34, H - 4), fill=NIGHT)
        for _ in range(6):
            d.point((x0 + rng.randint(3, 32), rng.randint(5, 18)), fill=(200, 200, 220))
        frame(d, x0, 2, x0 + 35, H - 3)
    # 1: красная луна над яйцом на постаменте
    d.ellipse((10, 6, 24, 20), fill=RED, outline=(120, 30, 26))
    d.point([(14, 10), (19, 14), (16, 16)], fill=(150, 36, 32))
    egg(d, 19, 32, 7, 9)
    pedestal(d, 19, 41)
    # 2: трещина и искры
    egg(d, 56, 28, 11, 15)
    d.line([(55, 20), (57, 24), (54, 27), (57, 31), (55, 34)], fill=GLOW)
    for p in ((48, 18), (64, 20), (62, 35), (49, 33), (56, 16)):
        d.point(p, fill=PURPLE)
    pedestal(d, 56, 41)
    # 3: скорлупа и дракончик
    d.polygon([(84, 38), (86, 31), (88, 34), (90, 30), (92, 38)], fill=EGG, outline=INK)
    d.polygon([(98, 38), (100, 31), (102, 33), (104, 30), (106, 38)], fill=EGG, outline=INK)
    d.rectangle((90, 26, 99, 33), fill=(30, 26, 38))         # голова
    d.rectangle((99, 29, 102, 32), fill=(30, 26, 38))        # морда
    d.point([(93, 28), (96, 28)], fill=PURPLE)
    d.line((91, 24, 92, 26), fill=(30, 26, 38))
    d.line((97, 24, 96, 26), fill=(30, 26, 38))
    pedestal(d, 95, 41)
    frame(d)
    return age(im, rng)


def mural_chosen(rng):
    im, d = canvas(GOLD)
    cx, cy = W // 2, 22
    for k in range(16):                     # лучи
        import math
        a = k * math.pi / 8
        d.line((cx, cy, cx + int(math.cos(a) * 70), cy + int(math.sin(a) * 40)),
               fill=(236, 206, 128))
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(244, 222, 160))
    d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=GLOW)
    # фигурка без лица, руки вперёд — яйцо в ладонях
    x, y = cx - 2, 16
    d.rectangle((x, y, x + 4, y + 4), fill=GLOW, outline=(200, 170, 110))   # голова-свет
    d.rectangle((x, y + 5, x + 4, y + 13), fill=(96, 96, 140))
    d.rectangle((x - 3, y + 7, x - 1, y + 10), fill=(96, 96, 140))
    d.rectangle((x + 5, y + 7, x + 7, y + 10), fill=(96, 96, 140))
    d.rectangle((x, y + 14, x + 1, y + 20), fill=(70, 60, 80))
    d.rectangle((x + 3, y + 14, x + 4, y + 20), fill=(70, 60, 80))
    egg(d, cx + 2, y + 9, 5, 7, glow=True)
    # по сторонам — склонившиеся рыцари
    for i, px_ in enumerate((14, 26, 82, 94)):
        person(d, px_, 30, body=STEEL, head=STEEL, kneel=True)
    frame(d)
    return age(im, rng, fade=0.18)


def mural_dragons(rng):
    im, d = canvas((150, 172, 196))
    d.rectangle((2, 30, W - 3, H - 3), fill=GREEN)
    mountains(d, 34, rng)
    d.rectangle((2, 36, W - 3, H - 3), fill=GREEN)
    for x in range(6, W - 6, 9):            # лес
        d.polygon([(x, 44), (x + 3, 37), (x + 6, 44)], fill=(54, 84, 50))
    for (x, y, s, f) in ((14, 14, 1.0, False), (40, 9, 1.2, False), (66, 16, 0.9, False),
                         (88, 8, 1.3, True), (30, 22, 0.8, False)):
        dragon(d, x, y, s, flip=f)
    # деревня и люди машут
    d.rectangle((70, 39, 76, 43), fill=(150, 110, 70))
    d.polygon([(69, 39), (73, 35), (77, 39)], fill=RED)
    person(d, 80, 35, body=(60, 90, 150), arms_up=True)
    person(d, 86, 36, body=(150, 60, 60), arms_up=True)
    frame(d)
    return age(im, rng)


def mural_oath(rng):
    im, d = canvas((92, 84, 104))
    d.rectangle((2, 38, W - 3, H - 3), fill=STONE)
    cx = W // 2
    pedestal(d, cx, 38)
    egg(d, cx, 29, 7, 9)
    # рыцари на одном колене по сторонам, мечи скрещены над яйцом
    for k, x in enumerate((cx - 30, cx - 18, cx + 15, cx + 27)):
        person(d, x, 28, body=STEEL, head=STEEL, kneel=True)
        tip_x = cx + (-3 if x < cx else 3)
        d.line((x + (3 if x < cx else -1), 30, tip_x, 12 + k % 2), fill=(220, 226, 232))
        d.point((x + (3 if x < cx else -1), 30), fill=GOLD)
    d.ellipse((cx - 3, 9, cx + 3, 15), outline=GLOW)
    frame(d)
    return age(im, rng)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn, seed in (("moon", mural_moon, 1), ("chosen", mural_chosen, 2),
                           ("dragons", mural_dragons, 3), ("oath", mural_oath, 4)):
        im = fn(random.Random(seed))
        path = os.path.join(OUT, f"mural_{name}.png")
        im.save(path)
        print("saved", path)


if __name__ == "__main__":
    main()
