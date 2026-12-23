"""Финальный рендер на своём ПК (видеокарта). Запускается из RENDER_*.bat:

    blender -b --factory-startup --python pc/render_pc.py -- part1 [--test]
            [--quality final] [--fps 60] [--workers 1|2]

1. Докачивает, чего нет: текстуры и звуки Minecraft (с серверов Mojang),
   музыку (Kevin MacLeod, CC BY).
2. --test: два тестовых кадра → сколько секунд кадр и сколько займёт вся часть.
3. Иначе: рендерит все шоты части (уже готовые пропускает, прерванный шот
   продолжает с того кадра, где остановился), пишет звуки шотов и собирает
   renders/<часть>_<качество><fps>.mp4 со звуком и музыкой.

Быстрый режим: два шота считаются одновременно, если это правда быстрее.
Первый запуск сам делает замер (~5 мин, tune_workers) и запоминает итог в
renders/pc_settings.json ("workers"). Замерить заново — удалить оттуда
"workers"; задать вручную — --workers 1 или 2. Качество картинки не меняется.
На время рендера включается схема питания «Высокая производительность».

Окно можно закрыть в любой момент: при следующем запуске всё продолжится.
"""

import atexit
import json
import os
import re
import shutil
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


PEEK = 30       # как часто смотреть в логи, хватает ли памяти видеокарты, с
HIGH_PERF = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"


def power_plan(guid=None):
    """Без guid — текущая схема питания Windows, с guid — включить её."""
    try:
        out = subprocess.run(["powercfg"] + (["/setactive", guid] if guid else ["/getactivescheme"]),
                             capture_output=True, timeout=10).stdout
    except Exception:
        return None
    m = re.search(rb"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", out)
    return m.group().decode() if m else None


def fast_power():
    """«Высокая производительность» на время рендера; прежняя схема
    запоминается в файле и возвращается, даже если окно закрыли раньше."""
    if sys.platform != "win32":
        return
    st = load_settings()
    was = st.get("power_was") or power_plan()
    if not was or was == HIGH_PERF:
        return
    st["power_was"] = was
    save_settings(st)
    power_plan(HIGH_PERF)

    def back():
        power_plan(was)
        cur = load_settings()
        cur.pop("power_was", None)
        save_settings(cur)
    atexit.register(back)


def start_blender(args, logfile, env=None):
    """Blender в фоне, приоритет чуть выше обычного. Возвращает процесс."""
    with open(logfile, "w", encoding="utf-8", errors="replace") as f:
        return subprocess.Popen([BLENDER, "-b", "--factory-startup"] + args, cwd=FILM,
                                stdout=f, stderr=subprocess.STDOUT,
                                env=dict(os.environ, **(env or {})),
                                creationflags=0x8000 if sys.platform == "win32" else 0)


def read_log(logfile):
    with open(logfile, encoding="utf-8", errors="replace") as f:
        return f.read()


def frames_in(d):
    """Готовые кадры в папке: [(путь, когда записан)], пустые не считаются."""
    if not os.path.isdir(d):
        return []
    r = [(os.path.join(d, fn), os.stat(os.path.join(d, fn))) for fn in sorted(os.listdir(d))
         if fn[:4].isdigit() and fn.endswith(".jpg")]
    return [(p, s.st_mtime) for p, s in r if s.st_size > 0]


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


def same_picture(a, b):
    """Кадры одинаковые (средняя разница меньше 1 %)? Если видеокарте не
    хватило памяти, кадр выходит тёмным."""
    import numpy as np
    px = []
    for p in (a, b):
        im = bpy.data.images.load(p)
        v = np.empty(len(im.pixels), dtype=np.float32)
        im.pixels.foreach_get(v)
        bpy.data.images.remove(im)
        px.append(v)
    return px[0].shape == px[1].shape and float(np.abs(px[0] - px[1]).mean()) < 0.01


def tune_workers(shot):
    """Один и тот же кусок шота: сначала один Blender, потом два сразу.
    Возвращает 2, если вдвоём быстрее хотя бы на 15 % и картинка та же."""
    log("Замер скорости (один раз, ~5 мин): один шот за раз или два сразу?")
    root = os.path.join(RENDERS, "_tune")
    mid = (shot["in"] + shot["out"]) // 2
    rng = f"{mid}-{min(mid + 7, shot['out'])}"

    def go(tags):
        ps = []
        for tag in tags:
            os.makedirs(os.path.join(root, tag), exist_ok=True)
            lf = os.path.join(RENDERS, "logs", f"tune_{tag}.txt")
            ps.append((start_blender(["--python", os.path.join(FILM, "blender", "render_shot.py"),
                                      "--", shot["shot"], quality, "--fps", str(fps),
                                      "--frames", rng],
                                     lf, {"MCFILM_RENDERS": os.path.join(root, tag)}), lf))
        ok = all([p.wait() == 0 for p, _ in ps]) and not any(ATLAS_ERR in read_log(l) for _, l in ps)
        return ok, [frames_in(os.path.join(root, t, shot["shot"], qdir)) for t in tags]

    try:
        shutil.rmtree(root, ignore_errors=True)
        ok, (solo,) = go(["solo"])
        if not ok or len(solo) < 6:
            log("   замер не получился — считаю по одному шоту.")
            return 1
        one = (solo[-1][1] - solo[2][1]) / (len(solo) - 3)      # первые кадры — шейдеры
        ok, (a, b) = go(["a", "b"])
        if not ok or min(len(a), len(b)) < 6:
            log("   вдвоём не хватает памяти видеокарты — считаю по одному шоту.")
            return 1
        # только время, когда считали оба
        t0, t1 = max(a[2][1], b[2][1]), min(a[-1][1], b[-1][1])
        n = sum(t0 < t <= t1 for _, t in a + b)
        if n < 4 or t1 <= t0:
            log("   замер не получился — считаю по одному шоту.")
            return 1
        two = (t1 - t0) / n
        same = same_picture(solo[-1][0], a[-1][0]) and same_picture(solo[-1][0], b[-1][0])
        w = 2 if same and one / two >= 1.15 else 1
        log(f"   один: {one:.1f} с/кадр, два сразу: {two:.1f} с/кадр (быстрее в {one / two:.2f} раза), "
            f"картинка {'та же' if same else 'ДРУГАЯ'} → считаю {'по два шота' if w == 2 else 'по одному шоту'}")
        return w
    finally:
        shutil.rmtree(root, ignore_errors=True)


def run_part(edl):
    st = load_settings()
    fast_power()
    shots = edl["shots"]
    count = {s["shot"]: int((s["out"] - s["in"] + 1) * fps / 24) for s in shots}

    def sdir(name):
        return os.path.join(RENDERS, name, qdir)

    def done(name):
        return os.path.exists(os.path.join(sdir(name), "DONE"))

    def left():
        return sum(max(0, count[n] - len(frames_in(sdir(n)))) for n in count if not done(n))

    log(f"РЕНДЕР {part}: {len(shots)} шотов, {sum(count.values())} кадров, {quality}, "
        f"{fps} кадров/с, видеокарта {gpu_name()}")
    num = {s["shot"]: f"[{i}/{len(shots)}] {s['shot']}" for i, s in enumerate(shots, 1)}
    queue = [s for s in shots if not done(s["shot"])]
    log(f"Уже готово шотов: {len(shots) - len(queue)}. Осталось кадров: {left()}")
    if "--workers" in argv:
        workers = int(argv[argv.index("--workers") + 1])
    else:
        if queue and "workers" not in st:
            w = tune_workers(max(queue, key=lambda s: s["out"] - s["in"]))
            st = load_settings()
            st["workers"] = w
            save_settings(st)
        workers = st.get("workers", 1)
    t_start, left0 = time.time(), left()
    queue = [s["shot"] for s in queue]
    running = {}            # шот -> (процесс, лог, когда начат)
    shared = set()          # шоты, которые хоть раз считались вдвоём
    checked = time.time()
    while queue or running:
        while queue and len(running) < workers:
            name = queue.pop(0)
            log(f"{num[name]}: {count[name]} кадров...")
            lf = os.path.join(RENDERS, "logs", f"{name}_{qdir}.txt")
            running[name] = (start_blender([
                "--python", os.path.join(FILM, "blender", "render_shot.py"), "--",
                name, quality, "--fps", str(fps), "--resume"], lf), lf, time.time())
            if len(running) > 1:
                shared.update(running)
        time.sleep(1)
        look = time.time() - checked > PEEK
        if look:
            checked = time.time()
        for name, (proc, lf, t) in list(running.items()):
            code = proc.poll()
            if code is None and not (look and name in shared):
                continue
            out = read_log(lf)
            if ATLAS_ERR in out and name in shared:
                # двоим не хватило памяти видеокарты: кадры этого запуска
                # могли выйти тёмными — убрать и дальше по одному шоту
                if code is None:
                    proc.kill()
                    proc.wait()
                del running[name]
                shared.discard(name)
                for p, m in frames_in(sdir(name)):
                    if m >= t:
                        os.remove(p)
                queue.insert(0, name)
                workers = 1
                st = load_settings()
                st["workers"] = 1
                save_settings(st)
                log(f"   {name}: двум шотам сразу не хватило памяти видеокарты — "
                    "переделаю его, дальше по одному.")
                continue
            if code is None:
                continue
            del running[name]
            if ATLAS_ERR in out:
                log(f"   ВНИМАНИЕ: в {name} не хватило памяти видеокарты на тени. "
                    "Закрой игры/браузер и запусти RENDER_TEST.bat — он подберёт настройку.")
            if code != 0 or f"RENDER {name}" not in out:
                log(f"   ОШИБКА в {name}: смотри renders/logs/{name}_{qdir}.txt "
                    "(пришли его мне). Иду дальше.")
                continue
            open(os.path.join(sdir(name), "DONE"), "w").close()
            rest = left()
            per = (time.time() - t_start) / max(left0 - rest, 1)
            log(f"   {name} готов за {hms(time.time() - t)}. Скорость {per:.1f} с/кадр. "
                f"До конца {part} примерно {hms(per * rest)}")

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
    log(f"Всего за этот запуск ушло {hms(time.time() - t_start)}.")
    log("Кадры шотов можно удалить (папки renders/<шот>/" + qdir + "), видео уже собрано.")


edl = ensure_assets()
if test:
    run_test()
else:
    run_part(edl)
