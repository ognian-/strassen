"""The last two all-invertible headers are one-parameter families."""

import json
from itertools import product

from ..fiftyseven._singlecell import sign
from ._realpairs import domain, factors, look

REQUIRES = ("cellpath",)


def curves(e, board):
    cols = (
        [(0, 7), (10, 1), (2, 5), (4, 15)]
        if not e
        else [(0, 7), (10, 1), (8, 3), (14, 9)]
    )
    L = [(1, 0), (2, 3), (4, 8), (10, 6), *cols]
    assert [16 * min(v) + max(v) for v in L] == board
    R, x = domain(2)
    V = [(R.one, x), (-x, R.one)]
    Y = [
        V[i] for i in ((1, 0, 1, 0, 0, 1, 1, 0) if not e else (1, 0, 0, 1, 0, 1, 0, 1))
    ]

    def pair(i, j):
        return sum(
            a * b * sign(k, l)
            for k, a in zip(L[i], Y[i], strict=True)
            for l, b in zip(L[j], Y[j], strict=True)
        )

    assert all(pair(i, j) == 1 + x * x for i, j in product(range(4), range(4, 8)))
    special = set()

    def nz(p):
        if p and not isinstance(p, int):
            special.update(factors(p))
        return bool(p)

    w = [16 * a + b for a, b in L]
    generic = look(4, w, Y, (0, 4), nz)
    assert generic == [[], []]
    trials = []
    for f in sorted(special, key=str):
        real = f.as_expr().as_poly().count_roots()
        if not real:
            continue
        r = look(
            4,
            w,
            Y,
            (0, 4),
            lambda p, f=f: bool(p) and (isinstance(p, int) or f not in factors(p)),
        )
        assert r == generic
        trials.append([str(f), int(real), r])
    return {
        "oriented": L,
        "generic": generic,
        "real": trials,
        "nonreal": len(special) - len(trials),
    }


def run(times=None, inputs=None):
    data = json.loads((inputs / "cellpath.json").read_text())
    boards = [w for n, k, *w in data["remaining"] if k == n * (8 - n)]
    assert len(boards) == 2
    return [curves(e, w) for e, w in enumerate(boards)]
