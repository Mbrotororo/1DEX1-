"""«Папка 667»: порядок сцен. Каждая сцена — модуль scN со списком SHOTS и длиной END (своё время от нуля)."""
import importlib

SCENES = ["sc1", "sc2", "sc3", "sc4", "sc5", "sc6", "sc7", "sc8", "sc9", "sc10"]
FPS = 60


def load(names=None):
    """→ [(имя шота, начало в фильме, конец, начало сцены, сборка)], {сцена: начало}, длина. Сцен, которых ещё нет, просто не будет."""
    import play                                                     # noqa: F401  (пути к движку)
    out, st, t = [], {}, 0.
    for n in names or SCENES:
        try:
            m = importlib.import_module(n)
        except ModuleNotFoundError as e:
            if e.name != n:
                raise
            continue
        st[n] = t
        for q in m.SHOTS:
            assert not out or abs(out[-1][2] - (t + q[1])) < 1e-6, (q[0], out[-1][2] - t, q[1])
            out.append((q[0], t + q[1], t + q[2], t, q[3]))
        t += round(m.END * FPS) / FPS
    return out, st, t
