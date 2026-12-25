"""The complete deterministic, minimax Walsh regret curve for raw questions."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._askdates import build, price


def choices(table):
    p, q, r = [table["hubs"].index(x) for x in ([1, 2], [0, 2], [1, 3])]
    for w, b, R in table["rows"]:
        mask = 6 if b else 1
        L = [{table["vectors"][z][j][0] for z, n in R} for j in range(10)]
        assert all(len(L[j]) == 1 for j in (p, q, r))
        W = [
            (max(s), max(table["vectors"][z][j][1] for z, n in R))
            for j, s in enumerate(L)
        ]
        assert all(
            any(list(v) == table["vectors"][z][j] for z, n in R)
            for j, v in enumerate(W)
        )
        if b:
            assert W[p] == (-1, 1) and W[q] == W[r] == (0, 0)
            assert all(
                y >= 1 and x >= 0 for j, (x, y) in enumerate(W) if j not in {p, q, r}
            )
            assert (w & 15) in (6, 9)
            # Every decision other than Q and R is dominated by P
            # in the sublevel problem below r-1.
        else:
            assert W[p] == (0, 0) and all(
                x >= 1 and y >= 0 for j, (x, y) in enumerate(W) if j != p
            )
            for s, j in ((2, q), (4, r)):
                assert W[j] in ((1, 0), (1, 1))
                if W[j] == (1, 0):
                    mask |= s
            assert mask == 7 or (w & 15) in (5, 10)
        yield w, b, mask


def run(times, inputs):
    T = get("hubfaces", inputs)
    V = list(choices(T))
    out = {"order": [[1, 2], [0, 2], [1, 3]], "masks": V}
    with TemporaryDirectory() as d:
        path = Path(d) / "ask"
        build(path)
        for k, M in [
            ("exact", [(w, 1 << b) for w, b, m in V]),
            ("unit", [(w, m) for w, b, m in V]),
            ("two", [(w, m & 3) for w, b, m in V]),
        ]:
            out[k] = [price(path, M, 3, e, False, 0, 11, 12) for e in range(2)]
    return out
