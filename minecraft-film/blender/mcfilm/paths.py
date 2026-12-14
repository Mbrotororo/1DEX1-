"""Где лежат текстуры, скины, музыка и куда класть рендеры."""

import os

FILM = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Текстуры Mojang: tools/fetch_minecraft_assets.py кладёт их в minecraft_assets/
ASSETS = os.environ.get("MCFILM_ASSETS", os.path.join(FILM, "minecraft_assets"))
SKINS = os.path.join(FILM, "skins")
MUSIC = os.path.join(FILM, "music", "tracks")
RENDERS = os.environ.get("MCFILM_RENDERS", os.path.join(FILM, "renders"))

BLOCKS = os.path.join(ASSETS, "11_blocks")
MOBS = os.path.join(ASSETS, "10_mobs")
EFFECTS = os.path.join(ASSETS, "08_hit_effects")
DEFAULT_SKINS = os.path.join(ASSETS, "09_default_skins")
ARMOR = os.path.join(ASSETS, "05_armor_on_body")
ITEMS = os.path.join(ASSETS, "12_items_all")
ENV = os.path.join(ASSETS, "13_environment")


def check():
    if not os.path.isdir(BLOCKS):
        raise RuntimeError(
            "Нет текстур Minecraft: запусти python tools/fetch_minecraft_assets.py "
            f"(ожидалась папка {ASSETS})")


def asset(*parts):
    p = os.path.join(ASSETS, *parts)
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p
