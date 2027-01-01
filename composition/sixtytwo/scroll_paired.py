"""Real and twisted descent of the degree-359 stock and its full matched contact."""

import json
from itertools import combinations, product

import numpy as np

from ..sixtyone.scroll_descent import mu
from ..sixtyone.scroll_field import K, X, galois
from ..sixtyone.scroll_surface import HERE
from ..sixtyone.traces import counts, dim, terms
from ..sixtyone.traces_mixed import absolute_determinant, marked_columns
from ._write import emit

J = (9, 0, 2, 4, 6)


def stock():
    data = json.loads((HERE / "scroll_normal.json").read_text())
    a, b = [K(*f["u"]) for f in data["families"]]
    allstock = {u * X**j * sign for u in (a, b) for sign in (-1, 1) for j in range(33)}
    assert len({galois(u, p) for p in (1, 16, 25, 4, 31) for u in allstock}) == 660
    columns = marked_columns()
    g, h = data["families"][0]["gram"], data["cross"]
    output = []
    for sign, k in ((1, 3), (-1, 0)):
        for u, v in ((a, b), (b, a)):
            assert mu(32, k) * galois(u, 32) == sign * X**12 * v

        def score(t, h=h, sign=sign):
            p = t + tuple((-x) % 3 for x in t[::-1])
            addr = [3 * j + 11 * x for j, x in zip(J * 2, p, strict=True)]
            return sum(
                (g if i // 5 == j // 5 else h)[(addr[i] - addr[j]) % 33]
                * (1 if i // 5 == j // 5 else sign)
                for i, j in combinations(range(10), 2)
                if i % 5 != j % 5
            )

        bonus, t = max((score(q), q) for q in product(range(3), repeat=5))
        omit = t + tuple((-x) % 3 for x in t[::-1])
        det = absolute_determinant(
            [
                [(1 if i < 5 else sign) * x for x in columns[i // 5][j][h]]
                for i, j in enumerate(J * 2)
                for h in range(3)
                if omit[i] != h
            ]
        )
        assert det == 1 and bonus == 23
        output.append([sign, k, bonus, det, omit])
    return output


def run():
    trials = []
    for d, v in (
        (18, (31, 31, 34, 31, 34)),
        (18, (32,) * 5),
        (17, (34, 35, 34, 34, 34)),
    ):
        c = counts(d, v)
        rank = 10 * (dim(d) + dim(d - 1)) - 35 * d - 300 - 480 - 23
        trials.append([d, v, c, rank, c["kept"] - rank])
    tangents = []
    b = np.array([np.roll([16, -8, 4, -2, 1], i) for i in range(5)])
    for d in range(17, 21):
        quota = (358 - 11 * d + np.arange(5)[::-1]) // 5
        x = np.array([u for h in range(3) for u in terms(d - h)])
        x = x[(-x @ b <= quota).all(axis=1)]
        y = x[((x + np.roll(x, 2, axis=1)) != 0).all(axis=1)]
        z = np.roll(y, 2, axis=1)
        p = ((y == 1) & (z == 0)).sum(axis=0).tolist()
        q = ((y == 0) & (z == 1)).sum(axis=0).tolist()
        target = 10 * (dim(d) + dim(d - 1)) - 35 * d - 803
        tangents.append([d, quota.tolist(), len(y) - target, p, q])
    return {"stable": stock(), "full_intersection": trials, "tangents": tangents}


if __name__ == "__main__":
    emit(run)
