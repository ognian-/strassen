"""Online ternary codes through two hints and a damaged clock."""

from itertools import combinations, pairwise, product
from math import exp, pi, sin

from ..sixty.horizons_contact import trank
from .horizons import emit


def columns(k, r):
    assert k >= 2 and r >= 3 and 2 * (k + r) < 3**r
    if r > k + 1:
        return [v + (0,) * (r - k - 1) for v in columns(k, k + 1)]
    # Reserve one of the two projective points on the last coordinate pair.
    last = (0,) * (r - 2) + (1, 1)
    out = [(0,) * j + (1,) + (0,) * (r - 2 - j) + (1,) for j in range(r - 2)]
    for j in range(r - 1):
        for tail in product(range(3), repeat=r - 1 - j):
            v = (0,) * j + (1,) + tail
            if any(tail) and v != last and v not in out:
                out.append(v)
            if len(out) == k - 1:
                return sorted(out, key=lambda a: a.index(1)) + [last]
    raise AssertionError


def bank(m, a, b):
    h = b - a
    assert 1 <= h <= m - a
    n = m + a
    k = 2 * a
    q = m - a
    r = 2 * q + 1
    P = columns(k, r)
    N = 2 * m + 1
    cards = [m, m + 1]
    units = [tuple(int(i == j) for j in range(n)) for i in range(n)]
    # Physical slots. The first a systematics per bank are the two streams.
    side = [j % 2 for j in range(k)] + [0] * q + [1] * (q + 1)
    old = [(0,) * n] * N
    writes = 0
    tests = [0] * 5

    def verify(now, losses, want, stage):
        rows = [v for j, v in now.items() if j not in losses]
        assert trank(rows) == trank([*rows, *want])
        tests[stage] += 1

    for j, v in enumerate(P):
        old[j] = units[j]
        writes += 1
        for c in [v.index(1)] if j != k - 1 else [i for i, x in enumerate(v) if x]:
            old[k + c] = tuple(P[i][c] if i <= j else 0 for i in range(n))
            writes += 1
        for e in range(N):
            verify(dict(enumerate(old)), [e], units[: j + 1], 0)
    assert old[k:] == [tuple(x) + (0,) * (m - a) for x in zip(*P, strict=True)]
    assert writes == 2 * k + 1
    for lost in combinations(range(N), 2):
        verify(dict(enumerate(old)), lost, units[:k], 1)
    examples = []
    for death, w in product(range(N), range(2)):
        indices = list(range(k))
        if death < k:
            indices[death] = k + P[death].index(1)
        keep = {j: old[j] for j in indices}
        assert trank(keep.values()) == k
        new = []
        for s in range(2):
            cap = a + h + s - int(s == side[death]) - sum(side[i] == s for i in keep)
            assert cap >= 0
            new += [
                i for i in range(N) if i != death and side[i] == s and i not in keep
            ][:cap]
        assert len(new) == 2 * h
        # Keep a complete basis, so a unit-coefficient parity suffices even
        # when a missing old systematic lies in the selected stream.
        current = dict(keep)
        want = list(units[w:k:2])
        for j in range(1, h + 1):
            v = units[k + j - 1]
            current[new[j]] = v
            current[new[0]] = tuple(
                sum(s) % 3
                for s in zip(
                    *(current[i] for i in [*indices, *new[1 : j + 1]]), strict=True
                )
            )
            want.append(v)
            for e in range(N):
                if e != death:
                    verify(current, [e], want, 2 if j < h else 3)
        if death in (0, 1, N - 1) and w == 0:
            examples.append([death, indices, new[: h + 1]])
        for good in (0, 1):
            late = [
                i
                for i in range(N)
                if i != death and side[i] == good and i not in current
            ]
            assert len(late) >= m - b
            final = current.copy()
            for j in range(m - b):
                final[late[j]] = units[k + h + j]
            for e in range(N):
                if e != death and side[e] != good:
                    verify(final, [e], [*want, *units[k + h :]], 4)
    assert [side.count(0), side.count(1)] == cards
    return {
        "m": m,
        "a": a,
        "b": b,
        "price": writes + 2 * h + m - b,
        "columns": P,
        "examples": examples,
        "tests": tests,
    }


def heat(d, l):
    from scipy.integrate import quad
    from scipy.optimize import brentq

    def F(a, t):
        return quad(
            lambda x: exp(-8 * sin(pi * l / 5) ** 2 * t * x ** (2 * d)),
            a,
            float("inf"),
            epsabs=1.0e-19,
        )[0]

    x = [F(0, t) for t in range(1, 6)]
    y = [F(1, t) for t in range(1, 6)]
    odds = sorted(a / b for a in x for b in y)
    margin = min(b / a for a, b in pairwise(odds))
    assert margin > 1 and max(y) < min(x)
    collision = brentq(lambda t: F(1, t) * x[0] - x[1] * y[0], 1, 2)
    return {
        "d": d,
        "l": l,
        "ratios": x,
        "displaced": y,
        "min_factor": margin,
        "collision": collision,
    }


def run():
    return {
        "banks": [
            bank(*z)
            for z in [
                (2, 1, 2),
                (3, 2, 3),
                (5, 4, 5),
                (6, 5, 6),
                (7, 5, 6),
                (7, 5, 7),
                (8, 5, 7),
                (8, 5, 8),
            ]
        ],
        "heat": [heat(d, l) for d, l in product((2, 3), (1, 2))],
        "max_pairs": {
            q: (3 ** (2 * q + 1) - 1 - 2 * (2 * q + 1)) // 4 for q in range(1, 6)
        },
    }


if __name__ == "__main__":
    emit(run)
