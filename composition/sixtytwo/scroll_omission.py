"""Physical omissions on the eleven-column by three-phase scroll calendar."""

from itertools import combinations
from math import comb

from ..sixtyone.scroll_chart import A
from ..sixtyone.traces import counts, dim, terms
from ._write import emit


def sample(d):
    # v_i=floor((N-11d+4-i)/5).  One activation price per column.
    events = {}
    for a, b, c, e, f in terms(d):
        t = (
            11 * d
            - 4
            + max(
                0,
                -5 * (16 * a + b - 2 * c + 4 * e - 8 * f),
                1 - 5 * (-8 * a + 16 * b + c - 2 * e + 4 * f),
                2 - 5 * (4 * a - 8 * b + 16 * c + e - 2 * f),
                3 - 5 * (-2 * a + 4 * b - 8 * c + 16 * e + f),
                4 - 5 * (a - 2 * b + 4 * c - 8 * e + 16 * f),
            )
        )
        if t > 395:
            continue
        mode = (a + 9 * b + 4 * c + 3 * e + 5 * f) % 11
        cut = bool((a + e) * (b + f) * (c + a) * (e + b) * (f + c))
        events.setdefault(max(t, 11 * d), []).append((mode, cut))
    numbers = [[0] * 11 for _ in range(2)]
    first = None
    for t, col in sorted(events.items()):
        for i, k in col:
            numbers[0][i] += 1
            if k:
                numbers[1][i] += 1
        for k, r in enumerate(numbers):
            if first is None and sum(r) > 8 * (dim(d) - 15 * k) - 9 * 28:
                first = [t, k, sum(r), 8 * (dim(d) - 15 * k) - 9 * 28]
    return {
        "D": d,
        "first": first,
        "modes_395": numbers,
        "surplus_395": [
            [sum(r) - n * (dim(d) - 15 * k) + 9 * comb(n, 2) for n in (8, 9)]
            for k, r in enumerate(numbers)
        ],
    }


def pairs():
    rows = []
    for t in range(33):
        x = [(t * a + 32 * (j == 4)) % 33 for j, a in enumerate(A)]
        m, r = divmod(395 - sum(x), 33)
        assert not r and m <= 11
        powers = [2 * x[i] + x[(i - 1) % 5] for i in range(5)] + [3 * x[5]]
        rows.append((m, powers))

    def score(i, j):
        m, a = rows[i]
        n, b = rows[j]
        v = [min(r, s) for r, s in zip(a, b, strict=True)]
        assert all((r - s) % 33 == 0 for r, s in zip(a, b, strict=True))
        d, e = divmod(3 * 395 - sum(v), 33)
        assert not e
        return comb(m + 4, 4) + comb(n + 4, 4) - dim(d), i, j, d

    bounds = [score(i, j) for i, j in combinations(range(33), 2)]
    assert min(bounds)[0] == 4 and max(bounds)[0] == 649
    return {
        "degrees": [m for m, _ in rows],
        "best": max(bounds),
        "worst": min(bounds),
        "count": len(bounds),
    }


def run():
    trials = [sample(d) for d in range(17, 25)]
    design = []
    for d, v in ((20, (35, 35, 34, 34, 34)), (20, (35,) * 5)):
        r = counts(d, v)
        bounds = []
        for n, m in ((11, 0), (10, 2), (10, 3)):
            # n projected labels with m full triples. The rest are doubles.
            rank = n * (dim(d) + dim(d - 1)) + m * dim(d - 2)
            cuts = 15 * (2 * n + m)
            price = 12 * comb(n - m, 2) + 18 * m * (n - m) + 27 * comb(m, 2)
            bound = rank - cuts - price
            bounds.append([n, m, bound, r["kept"] - bound])
        design.append([r, bounds])
    return {
        "trials": trials,
        "first": min((t["first"], t["D"]) for t in trials if t["first"]),
        "design": design,
        "nonzero_pairs": pairs(),
    }


if __name__ == "__main__":
    emit(run)
