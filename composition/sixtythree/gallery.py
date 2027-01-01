"""Product changes through two physical guards, and knot probes with the same guards."""

from itertools import combinations, product

from composition.fiftynine.gocstep import I, S, T, basis, mm, purchase

from ._write import emit
from .guards import LETTERS, det, inverse, legal


def path(w, i):
    v = I
    out = []
    m, _ = basis([x for j, x in enumerate(purchase(I, I)) if i != j])
    for c in w:
        v = mm(v, S if c == "s" else T)
        m, row = basis(purchase(v, I), m)
        out.append(row)
    return list(v), out


def knots():
    a, b = (1, 1, 0, 1), (1, 0, -1, 1)
    x, y = mm(a, a), mm(b, b)
    mats = dict(zip(LETTERS, [x, inverse(x), y, inverse(y)], strict=True))
    pool = []
    for w in product(LETTERS, repeat=3):
        t = "g" + "".join(w) + "h"
        if legal(t):
            v = I
            for c in t:
                v = mm(v, mats[c])
            pool.append((t, v))
    for f in combinations(pool, 6):
        d = [det([v for w, v in g], 1009) for g in combinations(f, 4)]
        if all(d):
            break
    else:
        raise AssertionError
    return {"panel": [w for w, v in f], "minors": d}


def run():
    data = {}
    for a, b in product("st", repeat=2):
        paths = []
        for i in range(-1, 7):
            (v, p), (u, q) = [path(a + w + b, i) for w in ["sts", "tst"]]
            assert u == v
            paths.append(
                {
                    "end": v,
                    "prefix": [p, q],
                    "residual": [sum(map(len, row)) for row in (p, q)],
                }
            )
        data[a + b] = paths
    return {"gallery": data, "knots": knots()}


if __name__ == "__main__":
    emit(run)
