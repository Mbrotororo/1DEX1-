"""Финальный рендер на своём ПК (видеокарта). Запускается из RENDER_*.bat:

    blender -b --factory-startup --python pc/render_pc.py -- part1 [--test]
            [--quality final] [--fps 60]

1. Докачивает, чего нет: текстуры и звуки Minecraft (с серверов Mojang),
   музыку (Kevin MacLeod, CC BY).
2. --test: два тестовых кадра → сколько секунд кадр и сколько займёт вся часть.
3. Иначе: рендерит все шоты части (уже готовые пропускает, прерванный шот
   продолжает с того кадра, где остановился), пишет звуки шотов и собирает
   renders/<часть>_<качество><fps>.mp4 со звуком и музыкой.

Окно можно закрыть в любой момент: при следующем запуске всё продолжится.
"""

import json
import os
import subprocess
import sys
import time

import bpy

PC = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(PC)
BLENDER = bpy.app.binary_path
RENDERS = os.environ.get("MCFILM_RENDERS", os.path.join(FILM, "renders"))
ASSETS = os.path.join(FILM, "minecraft_assets")
TRACKS = os.path.join(FILM, "music", "tracks")
MC_VERSION = "26.4"          # та же версия текстур, с которой делался фильм
TEST_SHOT, TEST_FRAMES = "s1_020", (70, 71)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
part = argv[0] if argv and not argv[0].startswith("--") else "part1"
test = "--test" in argv
quality = argv[argv.index("--quality") + 1] if "--quality" in argv else "final"
fps = int(argv[argv.index("--fps") + 1]) if "--fps" in argv else 60
qdir = quality if fps == 24 else f"{quality}{fps}"
os.makedirs(RENDERS, exist_ok=True)
LOG = os.path.join(RENDERS, f"log_{part}.txt")
SETTINGS = os.path.join(RENDERS, "pc_settings.json")
ATLAS_ERR = "Could not allocate shadow atlas"

if sys.platform == "win32":
    # пока идёт рендер, Windows не уходит в сон (само снимается, когда окно закрыто)
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)


def load_settings():
    try:
        st = json.load(open(SETTINGS, encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    if st.get("shadow_pool"):
        os.environ["MCFILM_SHADOW_POOL"] = st["shadow_pool"]
    return st


def save_settings(st):
    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(st, f)


def log(msg=""):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}" if msg else ""
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def hms(s):
    s = int(s)
    return f"{s // 3600} ч {s % 3600 // 60:02d} мин" if s >= 3600 else f"{s // 60} мин {s % 60:02d} с"


def blender(args, logfile):
    """Отдельный Blender на каждый шаг (как у меня на сервере): память
    освобождается, а сбой одного шота не роняет всё остальное."""
    with open(logfile, "w", encoding="utf-8", errors="replace") as f:
        p = subprocess.run([BLENDER, "-b", "--factory-startup"] + args, cwd=FILM,
                           stdout=f, stderr=subprocess.STDOUT)
    with open(logfile, encoding="utf-8", errors="replace") as f:
        return p.returncode, f.read()


def gpu_name():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return out or "?"
    except Exception:
        return "?"


def ensure_assets():
    os.makedirs(os.path.join(RENDERS, "logs"), exist_ok=True)
    if not os.path.isdir(os.path.join(ASSETS, "11_blocks")) or \
            not os.path.isdir(os.path.join(ASSETS, "sounds")):
        log(f"Качаю текстуры и звуки Minecraft {MC_VERSION} с серверов Mojang (один раз, ~10 мин)...")
        code, out = blender(["--python", os.path.join(FILM, "tools", "fetch_minecraft_assets.py"),
                             "--", "--out", ASSETS, "--version", MC_VERSION, "--no-big"],
                            os.path.join(RENDERS, "logs", "fetch_assets.txt"))
        if not os.path.isdir(os.path.join(ASSETS, "11_blocks")):
            log("Не получилось скачать текстуры. Проверь интернет и запусти ещё раз.")
            log("Подробности: renders/logs/fetch_assets.txt")
            sys.exit(1)
    if not os.path.isdir(os.path.join(ASSETS, "15_font")):
        log("Качаю шрифт Minecraft для титров (один раз)...")
        blender(["--python", os.path.join(FILM, "tools", "fetch_minecraft_assets.py"),
                 "--", "--out", ASSETS, "--version", MC_VERSION, "--font-only"],
                os.path.join(RENDERS, "logs", "fetch_font.txt"))
    edl = json.load(open(os.path.join(FILM, "edit", f"{part}.json"), encoding="utf-8"))
    need = {m["track"] for m in edl.get("music", [])}
    if any(not os.path.exists(os.path.join(TRACKS, t)) for t in need):
        log("Качаю музыку (Kevin MacLeod, CC BY 4.0; один раз)...")
        blender(["--python", os.path.join(FILM, "tools", "fetch_music.py"), "--", "--out", TRACKS],
                os.path.join(RENDERS, "logs", "fetch_music.txt"))
        miss = [t for t in need if not os.path.exists(os.path.join(TRACKS, t))]
        if miss:
            log("Не скачалась музыка: " + ", ".join(miss) + " — видео соберётся без неё.")
    return edl


def run_test():
    log(f"ТЕСТ: видеокарта {gpu_name()}, качество {quality}, {fps} кадров/с")
    log("Собираю сцену и считаю 2 тестовых кадра. Первый кадр всегда дольше:")
    log("Blender один раз готовит шейдеры под видеокарту.")
    t = time.time()
    st = load_settings()
    for pool in ([st["shadow_pool"]] if st.get("shadow_pool") else []) + [None, "1024", "512"]:
        if pool:
            os.environ["MCFILM_SHADOW_POOL"] = pool
        code, out = blender([
            "--python", os.path.join(FILM, "blender", "render_shot.py"), "--",
            TEST_SHOT, quality, "--fps", str(fps),
            "--still", ",".join(str(f) for f in TEST_FRAMES)],
            os.path.join(RENDERS, "logs", "test.txt"))
        if ATLAS_ERR not in out:
            if pool:
                st["shadow_pool"] = pool
                save_settings(st)
            break
        log(f"Видеокарте не хватило памяти на тени — пробую меньше ({pool or '2048'} МБ → меньше)...")
    times = [float(l.split(":")[1].split()[0]) for l in out.splitlines() if l.startswith("STILL ")]
    if code != 0 or len(times) < 2:
        log("Тест не прошёл. Пришли мне файл renders/logs/test.txt")
        sys.exit(1)
    per = times[1] - times[0]
    edl = json.load(open(os.path.join(FILM, "edit", f"{part}.json"), encoding="utf-8"))
    n24 = sum(s["out"] - s["in"] + 1 for s in edl["shots"])
    n = int(n24 * fps / 24)
    log(f"Готово за {hms(time.time() - t)}. Один кадр: {per:.1f} с.")
    log(f"Вся {part}: {n24 / 24 / 60:.1f} мин видео = {n} кадров → примерно {hms(n * per * 1.08)}")
    log("(плюс ~1 мин на сборку каждого шота). Тестовые кадры:")
    for f in TEST_FRAMES:
        log("  " + os.path.join(RENDERS, TEST_SHOT,
                                f"{qdir}_still_{round(f * fps / 24):04d}.png"))


def run_part(edl):
    load_settings()
    shots = edl["shots"]
    total = sum(int((s["out"] - s["in"] + 1) * fps / 24) for s in shots)
    log(f"РЕНДЕР {part}: {len(shots)} шотов, {total} кадров, {quality}, {fps} кадров/с, "
        f"видеокарта {gpu_name()}")
    t_start, done_frames = time.time(), 0
    for i, s in enumerate(shots, 1):
        name = s["shot"]
        out_dir = os.path.join(RENDERS, name, qdir)
        mark = os.path.join(out_dir, "DONE")
        n = int((s["out"] - s["in"] + 1) * fps / 24)
        if os.path.exists(mark):
            log(f"[{i}/{len(shots)}] {name}: уже готов")
            continue
        log(f"[{i}/{len(shots)}] {name}: {n} кадров...")
        t = time.time()
        code, out = blender([
            "--python", os.path.join(FILM, "blender", "render_shot.py"), "--",
            name, quality, "--fps", str(fps), "--resume"],
            os.path.join(RENDERS, "logs", f"{name}_{qdir}.txt"))
        if ATLAS_ERR in out:
            log(f"   ВНИМАНИЕ: в {name} не хватило памяти видеокарты на тени. "
                "Закрой игры/браузер и запусти RENDER_TEST.bat — он подберёт настройку.")
        if code != 0 or f"RENDER {name}" not in out:
            log(f"   ОШИБКА в {name}: смотри renders/logs/{name}_{qdir}.txt "
                "(пришли его мне). Иду дальше.")
            continue
        open(mark, "w").close()
        dt = time.time() - t
        done_frames += n
        left = total - done_frames
        el = time.time() - t_start
        eta = el / max(done_frames, 1) * left
        log(f"   готов за {hms(dt)} ({dt / max(n, 1):.1f} с/кадр). Осталось примерно {hms(eta)}")

    missing = [s["shot"] for s in shots
               if not os.path.exists(os.path.join(RENDERS, s["shot"], qdir, "DONE"))]
    if missing:
        log("Не готовы шоты: " + ", ".join(missing) + ". Запусти ещё раз — продолжу с них.")
        sys.exit(1)

    no_sfx = [s["shot"] for s in shots
              if not os.path.exists(os.path.join(RENDERS, s["shot"], "sfx.wav"))]
    if no_sfx:
        log(f"Звуки шотов ({len(no_sfx)})...")
        blender(["--python", os.path.join(FILM, "blender", "export_sfx.py"), "--"] + no_sfx,
                os.path.join(RENDERS, "logs", "sfx.txt"))

    log("Собираю видео со звуком и музыкой...")
    code, out = blender(["--python", os.path.join(FILM, "tools", "assemble.py"), "--",
                         os.path.join(FILM, "edit", f"{part}.json"), qdir],
                        os.path.join(RENDERS, "logs", f"assemble_{part}.txt"))
    done = [l for l in out.splitlines() if l.startswith("DONE ")]
    if code != 0 or not done:
        log("Сборка не удалась: пришли renders/logs/assemble_" + part + ".txt")
        sys.exit(1)
    log("ГОТОВО! " + done[-1][5:])
    log(f"Всего ушло {hms(time.time() - t_start)}.")
    log("Кадры шотов можно удалить (папки renders/<шот>/" + qdir + "), видео уже собрано.")


edl = ensure_assets()
if test:
    run_test()
else:
    run_part(edl)
