"""Вырезает легендарное оружие из картинки тир-листа (её прислал 1DEX1) и
переводит каждое в пиксель-арт: клинок вертикально, остриё вверх.
Результат — public/war/weapons/<имя>.png, из них в ролике строятся 3D-модели.

Картинку в репозиторий не кладём (это чужие текстуры), запуск:
    python3 scripts/war-weapons.py путь/к/tierlist.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

TEXEL = 4.4  # сколько пикселей картинки занимает один пиксель текстуры

# имя -> рамка на картинке тир-листа (x0, y0, x1, y1)
PICK = {
    'goated': (123, 92, 205, 172),  # 1DEX1: изумрудно-фиолетовый меч
    'ice_scythe': (293, 3, 375, 86),  # Нефор: ледяная коса
    'bone_scythe': (377, 3, 467, 86),  # Пионер: костяная коса
    'dark_scythe': (207, 3, 291, 86),
    'twin_purple': (123, 3, 205, 84),  # Zako: парные кинжалы
    'blood_sword': (123, 350, 210, 438),  # Bloodu455
    'battle_axe': (298, 270, 374, 342),  # BAIN
    'katana': (383, 178, 462, 260),  # Васаби
    'sickle_a': (213, 445, 290, 518),  # Дедлонели — пара серпов
    'sickle_b': (300, 445, 374, 518),
    'red_sword': (297, 180, 377, 262),
    'flame_sword': (463, 442, 551, 525),
    'diamond_long': (300, 530, 374, 606),
    'frost_sword': (557, 263, 634, 356),
    'void_sword': (639, 180, 722, 262),  # FunTime
    'rune_hammer': (817, 442, 897, 523),  # Аквыч
    'fire_axe': (211, 272, 287, 344),
    'trident_blue': (728, 528, 808, 612),
    'spear_gold': (988, 528, 1068, 612),
    'great_axe': (820, 530, 895, 607),
    'dual_teal': (299, 356, 372, 432),
}


def extract(img: np.ndarray, box: tuple[int, int, int, int]) -> Image.Image:
    x0, y0, x1, y1 = box
    cell = img[y0:y1, x0:x1, :3].astype(float)
    # фон — медиана по краю рамки
    edge = np.concatenate([cell[0], cell[-1], cell[:, 0], cell[:, -1]])
    bg = np.median(edge, axis=0)
    dist = np.abs(cell - bg).sum(2)
    alpha = np.clip((dist - 18) / 30, 0, 1)
    # оставляем только самый крупный кусок (соседи по таблице и линии — прочь)
    lab, n = ndimage.label(ndimage.binary_dilation(alpha > 0.3, iterations=1))
    if n > 1:
        sizes = ndimage.sum(np.ones_like(alpha), lab, range(1, n + 1))
        alpha[lab != 1 + int(np.argmax(sizes))] = 0
    rgba = np.dstack([cell, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA').rotate(45, resample=Image.BICUBIC, expand=True)
    a = np.array(im).astype(float)
    ys, xs = np.where(a[:, :, 3] > 60)
    a = a[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    H, W = a.shape[:2]
    nh, nw = max(1, round(H / TEXEL)), max(1, round(W / TEXEL))
    out = np.zeros((nh, nw, 4), np.uint8)
    for j in range(nh):
        for i in range(nw):
            blk = a[int(j * H / nh) : int((j + 1) * H / nh), int(i * W / nw) : int((i + 1) * W / nw)]
            w = blk[:, :, 3] / 255
            if w.mean() < 0.42:
                continue
            col = (blk[:, :, :3] * w[:, :, None]).sum((0, 1)) / max(1e-6, w.sum())
            # чуть контраста против размытия
            col = np.clip((col - 128) * 1.12 + 128 + 6, 0, 255)
            out[j, i, :3] = col
            out[j, i, 3] = 255
    return Image.fromarray(out, 'RGBA')


def main() -> None:
    src = sys.argv[1]
    out = Path(__file__).resolve().parent.parent / 'public' / 'war' / 'weapons'
    out.mkdir(parents=True, exist_ok=True)
    img = np.array(Image.open(src).convert('RGBA'))
    for name, box in PICK.items():
        extract(img, box).save(out / f'{name}.png')
        print('ok', name)


if __name__ == '__main__':
    main()
