"""
Скачивает оригинальные текстуры и звуки Minecraft прямо с серверов Mojang
и раскладывает их по понятным папкам для работы в Blender.

Что получится (папка minecraft_assets):
  01_weapons/             мечи, топоры, копья, булава, лук, арбалет, трезубец, стрелы
  01_weapons/3d/          текстуры щитов, трезубца и стрел для 3D-моделей
  02_pvp_items/           тотем, жемчуг, заряд ветра, кристалл, фейерверки, вёдра, яблоки, зелья
  03_tools/               кирки, лопаты, мотыги, удочка, ножницы
  04_armor_icons/         иконки шлемов, нагрудников, поножей, ботинок
  05_armor_on_body/       как броня выглядит НА персонаже (развёртка как у скина)
  06_armor_trims/         узоры на броню и палитры цветов
  07_enchant_glint/       фиолетовое свечение зачарования
  08_hit_effects/         все частицы: удар с размахом (sweep), криты, урон, взрывы, искры...
  09_default_skins/       стандартные скины Стива, Алекс и остальных (тонкие и широкие руки)
  10_mobs/                все мобы (зомби, скелеты, визер, дракон, пиглины и т.д.)
  11_blocks/              все блоки для карты
  12_items_all/           вообще все предметы
  13_environment/         солнце, луна, облака, дождь, снег, виньетка, тень
  14_hud/                 сердечки, броня, хотбар, иконки эффектов
  15_font/                шрифт Minecraft (для титров): textures/font/*.png + font/*.json
  _big/                   оружие, PvP-предметы и броня увеличенные до 512 px (если есть Pillow)
  sounds/                 звуки ударов, урона, брони, оружия, взрывов, Ада, грома, шагов
  catalog.html            открой в браузере: все картинки по разделам

Запуск (любой способ):
  1) Обычный Python 3.8+:  python fetch_minecraft_assets.py
     Ключи: --out ПАПКА   --version 1.21.4   --no-sounds   --no-big
  2) Прямо в Blender: вкладка Scripting -> Open -> этот файл -> Run Script.
     Папка minecraft_assets появится рядом с сохранённым .blend
     (или в домашней папке, если .blend ещё не сохранён).

Ассеты принадлежат Mojang. Для своих роликов ими пользоваться можно,
выкладывать сами файлы в открытый доступ (например, в публичный GitHub) — нет.
Поэтому в репозитории лежит только этот скрипт.
"""

import argparse
import hashlib
import html
import io
import json
import os
import shutil
import sys
import urllib.request
import zipfile

MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
RESOURCES_URL = "https://resources.download.minecraft.net/"
USER_AGENT = "minecraft-film-asset-fetcher/1.0"

T = "assets/minecraft/textures/"

# ---------------------------------------------------------------- what goes where

def _has(name, words):
    return any(w in name for w in words)

WEAPON_WORDS = ("_sword", "_axe", "_spear", "mace", "bow", "crossbow", "trident",
                "arrow")
PVP_ITEMS = {  # точные имена файлов без .png
    "totem_of_undying", "ender_pearl", "wind_charge", "end_crystal", "firework_rocket",
    "firework_star", "firework_star_overlay", "fire_charge", "flint_and_steel",
    "bucket", "lava_bucket", "water_bucket", "powder_snow_bucket", "golden_apple",
    "potion", "potion_overlay", "splash_potion", "lingering_potion",
    "experience_bottle", "snowball", "egg", "golden_carrot", "cooked_beef",
    "ender_eye", "breeze_rod", "heavy_core", "chorus_fruit", "nether_star",
    "blaze_rod", "blaze_powder", "ghast_tear", "dragon_breath", "echo_shard",
    "heart_of_the_sea", "music_disc_pigstep",
}
TOOL_WORDS = ("_pickaxe", "_shovel", "_hoe", "fishing_rod", "shears", "brush",
              "spyglass")
ARMOR_WORDS = ("_helmet", "_chestplate", "_leggings", "_boots", "_horse_armor",
               "elytra", "turtle_helmet", "wolf_armor", "_nautilus_armor")

SOUND_PREFIXES = (
    # удары, урон, броня, оружие
    "entity/player/", "damage/", "item/armor/", "item/axe/", "item/crossbow/",
    "item/mace/", "item/shield/", "item/spear/", "item/trident/", "item/totem/",
    "item/elytra/", "random/bow", "random/explode", "random/successful_hit",
    "random/break", "random/anvil_land", "random/fuse", "random/levelup",
    "random/orb", "random/glass", "random/fizz", "entity/wind_charge/",
    # огонь, порталы, погода, атмосфера Ада и пещер
    "fire/", "fireworks/", "portal/", "ambient/weather/", "ambient/nether/",
    "ambient/cave/", "liquid/lava",
    # мобы, которые подходят для войны Рая и Ада
    "mob/zombie/", "mob/skeleton/", "mob/wither/", "mob/wither_skeleton/",
    "mob/enderdragon/", "mob/blaze/", "mob/ghast/", "mob/piglin/",
    "mob/piglin_brute/", "mob/zombified_piglin/", "mob/warden/", "mob/endermen/",
    "mob/vex/", "mob/allay/", "mob/phantom/", "mob/irongolem/", "mob/horse/",
    # шаги, блоки, «святые» звуки
    "step/", "dig/", "block/respawn_anchor/", "block/beacon/", "block/bell/",
    "block/end_portal/", "block/chain/", "block/amethyst/", "note/bell",
    "note/pling", "note/chime", "note/icechime", "event/", "ui/toast/",
    # быт замка (Часть 1): куры, еда, двери, бочки, фонарь, лестница, предметы
    "mob/chicken/", "mob/villager/", "random/eat", "random/burp", "random/pop",
    "random/door_", "random/wood_click", "random/click", "random/chest",
    "block/lantern/", "block/barrel/", "block/wood/", "block/ladder/",
    "block/hay/", "block/note_block/", "item/bucket/", "random/swim", "random/splash",
    "entity/item/", "ambient/weather/",
    # Легенда, осада, тоннели: страницы книги, крипер, вагонетки, падения
    "item/book/", "mob/creeper/", "minecart/", "entity/generic/", "block/vine/",
    "block/grass/", "block/gravel/", "mob/spider/",
)


def target_folder(rel):
    """rel: path inside assets/minecraft/textures/. Returns list of folders."""
    out = []
    name = rel.rsplit("/", 1)[-1]
    if rel.startswith("item/"):
        out.append("12_items_all")
        if _has(name, WEAPON_WORDS) and "bowl" not in name:
            out.append("01_weapons")
        elif _has(name, ARMOR_WORDS):
            out.append("04_armor_icons")
        elif name[:-4] in PVP_ITEMS:
            out.append("02_pvp_items")
        elif _has(name, TOOL_WORDS):
            out.append("03_tools")
        if _has(name, ARMOR_WORDS) and "04_armor_icons" not in out:
            out.append("04_armor_icons")
    elif rel.startswith(("entity/shield/", "entity/trident/", "entity/projectiles/")):
        out.append("01_weapons/3d")
    elif rel.startswith("entity/equipment/humanoid") or rel.startswith("entity/equipment/wings"):
        out.append("05_armor_on_body")
    elif rel.startswith(("trims/", "palettes/trim")):
        out.append("06_armor_trims")
    elif rel.startswith("misc/enchanted_glint"):
        out.append("07_enchant_glint")
    elif rel.startswith("particle/"):
        out.append("08_hit_effects")
    elif rel.startswith("entity/player/"):
        out.append("09_default_skins")
    elif rel.startswith("entity/"):
        out.append("10_mobs")
    elif rel.startswith("block/"):
        out.append("11_blocks")
    elif rel.startswith(("environment/", "misc/")):
        out.append("13_environment")
    elif rel.startswith(("gui/sprites/hud/", "mob_effect/")):
        out.append("14_hud")
    return out


def strip_prefix(rel, folder):
    """Keep sub-folders that carry meaning (mobs/zombie/..., skins/slim/...)."""
    first = rel.split("/", 1)
    if folder in ("05_armor_on_body", "10_mobs", "09_default_skins"):
        rest = rel.split("/", 1)[1]            # drop "entity/"
        if folder == "05_armor_on_body":
            rest = rest.split("/", 1)[1]       # drop "equipment/"
        if folder == "09_default_skins":
            rest = rest.split("/", 1)[1]       # drop "player/"
        return rest
    if folder in ("06_armor_trims", "08_hit_effects", "11_blocks", "13_environment",
                  "14_hud", "01_weapons/3d"):
        return first[1] if folder != "06_armor_trims" else rel
    return rel.rsplit("/", 1)[-1]


# ---------------------------------------------------------------- download helpers

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def fetch_json(url):
    return json.loads(fetch(url).decode("utf-8"))


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def log(msg):
    print(msg)
    sys.stdout.flush()


# ---------------------------------------------------------------- main steps

def get_version(version):
    manifest = fetch_json(MANIFEST_URL)
    if not version:
        version = manifest["latest"]["release"]
    for v in manifest["versions"]:
        if v["id"] == version:
            return version, fetch_json(v["url"])
    raise SystemExit("Версия %s не найдена у Mojang" % version)


def extract_textures(jar_bytes, out):
    counts = {}
    with zipfile.ZipFile(io.BytesIO(jar_bytes)) as jar:
        for info in jar.infolist():
            path = info.filename
            if not path.startswith(T) or info.is_dir():
                continue
            if not (path.endswith(".png") or path.endswith(".png.mcmeta")):
                continue
            rel = path[len(T):]
            folders = target_folder(rel)
            if not folders:
                continue
            data = jar.read(info)
            for folder in folders:
                dst = os.path.join(out, folder, *strip_prefix(rel, folder).split("/"))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as f:
                    f.write(data)
                if path.endswith(".png"):
                    counts[folder] = counts.get(folder, 0) + 1
    return counts


def extract_font(jar_bytes, out):
    """Шрифт Minecraft (для титров): картинки font/*.png и описания font/*.json
    → 15_font/textures/font/… и 15_font/font/… (как в client.jar)."""
    n = 0
    root = os.path.join(out, "15_font")
    shutil.rmtree(root, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(jar_bytes)) as jar:
        for info in jar.infolist():
            path = info.filename
            if info.is_dir():
                continue
            if path.startswith(T + "font/") and path.endswith(".png"):
                pass
            elif path.startswith("assets/minecraft/font/") and path.endswith(".json"):
                pass
            else:
                continue
            dst = os.path.join(root, *path[len("assets/minecraft/"):].split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(jar.read(info))
            n += 1
    return n


def make_big_copies(out, size=512):
    try:
        from PIL import Image
    except ImportError:
        log("  Pillow не установлен — увеличенные копии пропущены (pip install pillow)")
        return 0
    n = 0
    for folder in ("01_weapons", "02_pvp_items", "04_armor_icons"):
        src_dir = os.path.join(out, folder)
        dst_dir = os.path.join(out, "_big", folder)
        os.makedirs(dst_dir, exist_ok=True)
        for name in sorted(os.listdir(src_dir)):
            if not name.endswith(".png"):
                continue
            im = Image.open(os.path.join(src_dir, name)).convert("RGBA")
            w, h = im.size
            if h > w:      # animated strip: keep the first frame only
                im = im.crop((0, 0, w, w))
                h = w
            k = max(1, size // max(w, h))
            im.resize((w * k, h * k), Image.NEAREST).save(os.path.join(dst_dir, name))
            n += 1
    return n


def download_sounds(version_json, out):
    index = fetch_json(version_json["assetIndex"]["url"])["objects"]
    wanted = []
    for key, obj in index.items():
        if not (key.startswith("minecraft/sounds/") and key.endswith(".ogg")):
            continue
        rel = key[len("minecraft/sounds/"):]
        if rel.startswith(SOUND_PREFIXES):
            wanted.append((rel, obj["hash"]))
    wanted.sort()
    log("  звуков к скачиванию: %d" % len(wanted))
    done = 0
    for i, (rel, h) in enumerate(wanted, 1):
        dst = os.path.join(out, "sounds", *rel.split("/"))
        if os.path.exists(dst):
            with open(dst, "rb") as f:
                if sha1(f.read()) == h:
                    done += 1
                    continue
        data = fetch(RESOURCES_URL + h[:2] + "/" + h)
        if sha1(data) != h:
            log("  ! контрольная сумма не совпала: " + rel)
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(data)
        done += 1
        if i % 100 == 0:
            log("  ... %d / %d" % (i, len(wanted)))
    return done


SECTION_TITLES = [
    ("01_weapons", "Оружие"),
    ("01_weapons/3d", "Оружие — текстуры для 3D (щиты, трезубец, стрелы)"),
    ("02_pvp_items", "PvP-предметы"),
    ("04_armor_icons", "Броня — иконки"),
    ("05_armor_on_body", "Броня на теле (развёртка как у скина)"),
    ("06_armor_trims", "Узоры брони"),
    ("07_enchant_glint", "Свечение зачарования"),
    ("08_hit_effects", "Частицы и эффекты ударов"),
    ("09_default_skins", "Стандартные скины"),
    ("03_tools", "Инструменты"),
    ("10_mobs", "Мобы"),
    ("14_hud", "HUD: сердечки, броня, эффекты"),
    ("13_environment", "Небо и окружение"),
    ("11_blocks", "Блоки"),
]


def write_catalog(out, version):
    parts = [
        "<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'>",
        "<title>Minecraft %s — текстуры</title>" % html.escape(version),
        "<style>body{background:#1d1d22;color:#eee;font:15px system-ui,sans-serif;margin:24px}",
        "h2{margin-top:40px;border-bottom:1px solid #444;padding-bottom:6px}",
        ".g{display:flex;flex-wrap:wrap;gap:10px}",
        ".c{width:112px;text-align:center;font-size:11px;word-break:break-all;color:#aaa}",
        ".c img{width:96px;height:96px;object-fit:contain;image-rendering:pixelated;",
        "background:#2c2c33;border-radius:6px;display:block;margin:0 auto 4px}</style></head><body>",
        "<h1>Minecraft %s — оригинальные текстуры</h1>" % html.escape(version),
        "<p>Нажми на картинку, чтобы открыть файл. Звуки лежат в папке <code>sounds/</code>.</p>",
    ]
    for folder, title in SECTION_TITLES:
        root = os.path.join(out, *folder.split("/"))
        if not os.path.isdir(root):
            continue
        files = []
        for dirpath, dirnames, filenames in os.walk(root):
            if folder == "01_weapons" and dirpath != root:
                continue
            for fn in filenames:
                if fn.endswith(".png"):
                    files.append(os.path.relpath(os.path.join(dirpath, fn), out))
        files.sort()
        parts.append("<h2>%s <small>(%d)</small></h2><div class='g'>" % (title, len(files)))
        for rel in files:
            url = rel.replace(os.sep, "/")
            label = html.escape(os.path.relpath(os.path.join(out, rel), root).replace(os.sep, "/"))
            parts.append("<a class='c' href='%s'><img loading='lazy' src='%s'>%s</a>"
                         % (html.escape(url), html.escape(url), label))
        parts.append("</div>")
    parts.append("</body></html>")
    with open(os.path.join(out, "catalog.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def default_out_dir():
    try:
        import bpy  # noqa: F401  (running inside Blender)
        base = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.expanduser("~")
        return os.path.join(base, "minecraft_assets")
    except ImportError:
        here = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(os.path.dirname(here), "minecraft_assets")


def parse_args():
    argv = sys.argv[1:]
    if "--" in argv:                      # blender --python script.py -- --out ...
        argv = argv[argv.index("--") + 1:]
    elif "bpy" in sys.modules:
        argv = []
    p = argparse.ArgumentParser(description="Скачать текстуры и звуки Minecraft с серверов Mojang")
    p.add_argument("--out", default=None, help="куда сложить (по умолчанию minecraft_assets)")
    p.add_argument("--version", default=None, help="версия игры, например 1.21.4 (по умолчанию последняя)")
    p.add_argument("--no-sounds", action="store_true", help="не качать звуки")
    p.add_argument("--no-big", action="store_true", help="не делать увеличенные копии")
    p.add_argument("--sounds-only", action="store_true",
                   help="только докачать звуки (текстуры не трогать)")
    p.add_argument("--font-only", action="store_true",
                   help="только шрифт для титров (15_font), остальное не трогать")
    return p.parse_args(argv)


def main():
    args = parse_args()
    out = os.path.abspath(args.out or default_out_dir())
    log("Папка: " + out)

    version, vjson = get_version(args.version)
    if args.sounds_only:
        log("Версия Minecraft: %s. Докачиваю звуки..." % version)
        download_sounds(vjson, out)
        return
    client = vjson["downloads"]["client"]
    log("Версия Minecraft: %s. Качаю client.jar (%.0f МБ) с серверов Mojang..."
        % (version, client["size"] / 1e6))
    jar = fetch(client["url"])
    if sha1(jar) != client["sha1"]:
        raise SystemExit("client.jar скачался битым, запусти ещё раз")
    if args.font_only:
        os.makedirs(out, exist_ok=True)
        log("  шрифт: %d файлов" % extract_font(jar, out))
        return

    for folder, _ in SECTION_TITLES:
        shutil.rmtree(os.path.join(out, *folder.split("/")), ignore_errors=True)
    shutil.rmtree(os.path.join(out, "12_items_all"), ignore_errors=True)
    shutil.rmtree(os.path.join(out, "_big"), ignore_errors=True)
    os.makedirs(out, exist_ok=True)

    log("Раскладываю текстуры по папкам...")
    counts = extract_textures(jar, out)
    counts["15_font"] = extract_font(jar, out)
    del jar
    for folder in sorted(counts):
        log("  %-20s %5d PNG" % (folder, counts[folder]))

    if not args.no_big:
        n = make_big_copies(out)
        if n:
            log("  _big: %d увеличенных копий" % n)

    if not args.no_sounds:
        log("Качаю звуки...")
        n = download_sounds(vjson, out)
        log("  звуков готово: %d" % n)

    write_catalog(out, version)
    with open(os.path.join(out, "VERSION.txt"), "w", encoding="utf-8") as f:
        f.write("Minecraft %s\nСкачано с серверов Mojang скриптом fetch_minecraft_assets.py\n" % version)
    log("Готово! Открой %s" % os.path.join(out, "catalog.html"))


if __name__ == "__main__":
    main()
