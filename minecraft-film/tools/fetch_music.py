"""Скачивает музыку для фильма: боевая, без слов и хора.

Kevin MacLeod (CC BY 4.0) и треки CC0.

    python tools/fetch_music.py            # всё в music/tracks/
    python tools/fetch_music.py --out DIR

Список треков, сцены и текст для описания ролика — в music/MUSIC.md.
Только стандартная библиотека Python (работает и внутри Blender).
"""

import argparse
import io
import os
import sys
import urllib.parse
import urllib.request
import zipfile

INCOMPETECH = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
OGA = "https://opengameart.org/sites/default/files/"

# (файл, название, сцена)
MACLEOD = [
    ("Rynos Theme.mp3", "Rynos Theme", "0 Легенда"),
    ("Dangerous.mp3", "Dangerous", "0 Легенда: глаза в лесу"),
    ("Strength of the Titans.mp3", "Strength of the Titans", "Название"),
    ("Heroic Age.mp3", "Heroic Age", "1 Утро в замке, тренировка"),
    ("Clenched Teeth.mp3", "Clenched Teeth", "1 Сарай с топором"),
    ("Mistake the Getaway.mp3", "Mistake the Getaway", "1 Погоня за пирогом"),
    ("Impending Boom.mp3", "Impending Boom", "2 Башня яйца"),
    ("Gustav Sting.mp3", "Gustav Sting", "2 Луна краснеет"),
    ("Black Vortex.mp3", "Black Vortex", "3 Сбор злодеев"),
    ("Evil March.mp3", "Evil March", "3 Сэр Грей — предатель"),
    ("Colossus.mp3", "Colossus", "4 Кровавая луна"),
    ("Five Armies.mp3", "Five Armies", "5 Осада"),
    ("Stoneworld Battle.mp3", "Stoneworld Battle", "5 Осада"),
    ("The Descent.mp3", "The Descent", "6 Башня"),
    ("Movement Proposition.mp3", "Movement Proposition", "7 Тайные ходы"),
    ("Full On.mp3", "Full On", "8 Дракон"),
    ("Achilles.mp3", "Achilles", "8 Смерть дракона"),
    ("Curse of the Scarab.mp3", "Curse of the Scarab", "9 Один на один"),
    ("Mighty and Meek.mp3", "Mighty and Meek", "10 Рассвет"),
    ("Exciting Trailer.mp3", "Exciting Trailer", "Титры"),
    ("Power Restored.mp3", "Power Restored", "После титров"),
]

# (url, имя файла, автор, название, страница, сцена)
CC0 = [
    (OGA + "boss_battle_%232_metal_pack.zip", "boss_battle_2_metal_pack.zip",
     "nene", "Boss Battle #2 [Symphonic Metal]",
     "https://opengameart.org/node/84428", "9 Один на один (запасной)"),
    (OGA + "battleThemeA.mp3", "battleThemeA.mp3", "cynicmusic", "Battle Theme A",
     "https://opengameart.org/content/battle-theme-a", "5 Осада (запасной)"),
    (OGA + "battle_8.mp3", "medieval_battle.mp3", "RandomMind", "Medieval Battle",
     "https://opengameart.org/content/medieval-battle", "5 Осада (запасной)"),
]


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "minecraft-film-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default=os.path.join(here, "..", "music", "tracks"))
    if argv is None:
        argv = sys.argv[1:]
        if "--" in argv:                  # blender --python fetch_music.py -- --out ...
            argv = argv[argv.index("--") + 1:]
        elif "bpy" in sys.modules:
            argv = []
    a = p.parse_args(argv)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    jobs = [(INCOMPETECH + urllib.parse.quote(f), f) for f, _, _ in MACLEOD]
    jobs += [(u, f) for u, f, *_ in CC0]
    keep = {name for _, name in jobs}
    for old in os.listdir(out):
        if old.endswith(".mp3") and old not in keep:
            os.remove(os.path.join(out, old))   # трек убран из подбора
            print("убран ", old)
    for url, name in jobs:
        dst = os.path.join(out, name)
        if os.path.exists(dst) and os.path.getsize(dst) > 0:
            print("есть  ", name)
            continue
        data = _get(url)
        with open(dst, "wb") as fh:
            fh.write(data)
        print("скачан", name, f"{len(data) / 1e6:.1f} МБ")
        if name.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                z.extractall(os.path.join(out, name[:-4]))
    print("Готово:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
