"""Calibrate the drop date to the least effective cap across customers."""

from itertools import product

from ..sixtyfive.choicestwo import Verify, loads, past, route
from ._write import emit


def run():
    base = past(61, "choicesdispatch")
    W = base["base"]
    M = Verify()
    tests = []
    for h, k, e, d in product([15, 16], [17, 18, 31, 32], [0, 2, 4], [0, 2, 4]):
        a = min(22 - h % 2 + e, 22 - k % 2 + d)
        t = h + a - 1
        menus = []
        for j, c in [(h, e), (k, d)]:
            p = 34 + t % 2
            s = (j - h) % 2
            w = (
                W[:p]
                + [903] * (t - p + j - h - s)
                + [755] * s
                + W[35:]
                + [755] * ((j + a) % 2)
            )
            v = loads(route(M, w, 1017), j)
            diff = len(w) - (j + 44 - j % 2)
            req = 632 + 26 * (31 + 2 * ((j - 14) // 2)) - (8 if j % 2 else 22)
            assert max(v) == 26 and 0 <= diff <= c and sum(v) == req + 12 * diff
            menus.append((w, v, diff))
        (x, b, m), (y, u, n) = menus
        assert x[:t] == y[:t] and x[t] != y[t] and b[: t + 1] == u[: t + 1]
        tests.append([h, k, e, d, t, m, n, b[23], sum(b), sum(u)])
    return tests


if __name__ == "__main__":
    emit(run)
