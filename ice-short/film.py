"""«Побег из льда»: порядок шотов по битам трека (122,38 BPM). Время — в секундах."""
import duelscene
import hallscene
import move
import ruinscene
import stage

SHOTS = [*hallscene.SHOTS, *ruinscene.SHOTS, *duelscene.SHOTS]

BLACK = duelscene.bt(56) + .36                                     # дальше — темнота


def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s[1] - 1e-6 <= t < s[2] - 1e-6:
            return i
    return len(SHOTS) - 1


_M = {}


def make(i):
    if i not in _M:
        stage.ACTS.clear()
        _M[i] = SHOTS[i][3]()
        if SHOTS[i][0][0] != "a":                                   # в зале не дерутся
            move.clean([(a.tr, a.wpn) for a in stage.ACTS])
    return _M[i]
