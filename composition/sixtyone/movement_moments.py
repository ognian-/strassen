"""Third omissions. Two endpoint counts or two power sums suffice."""

import argparse
import json
from itertools import combinations, product
from math import isqrt
from pathlib import Path

from . import movement_classes as c


def paircounts(n, a, b):
    return tuple(sorted([n - a] * a + [n - b] * b + [n - 1] * (n - a - b)))


def triangular(y):
    v = isqrt(8 * y + 1)
    return (v + 1) // 2 if v * v == 8 * y + 1 else None


def endpoints(d, x, y):
    # Return (active partners, largest class, second class).
    if d == x * y:
        return x + y, y, x
    assert d < x * y
    n = y + 1
    a = n - x
    b = triangular(x * y - d - x * (x - 1) // 2)
    assert b is not None and 1 <= b <= a and a + b < n
    return n, a, b


def sums(n, a, b):
    return tuple(
        a * (n - a) ** k + b * (n - b) ** k + (n - a - b) * (n - 1) ** k
        for k in (1, 2, 3)
    )


def inverse(nmax, target):
    # Integer enumeration is enough for the finite reconstruction.
    for n in range(2, nmax + 1):
        need = (n * (n - 1) - target[0]) // 2
        if need < 0:
            continue
        for a in range(1, n):
            v = need - a * (a - 1) // 2
            if v < 0:
                break
            b = triangular(v)
            if b and b <= a and a + b <= n and sums(n, a, b) == target:
                return n, a, b
    raise AssertionError("inconsistent moments")


def decode(h, method):
    n = len(h)
    rows = []
    for r in h:
        active = [x for x in r if x > 0]
        if method:
            t = inverse(n - 1, tuple(sum(x**k for x in r) for k in (1, 2, 3)))
        else:
            t = endpoints(sum(active) // 2, min(active), max(active))
        rows.append((0,) * (n - 1 - t[0]) + paircounts(*t))
    assert rows == h
    return c.recover(rows)


def polynomial():
    # Degree <=6 in each variable. Tensor interpolation on a 7^3 grid.
    for x, y, t in product(range(7), repeat=3):
        a, b = x + 1, y + 1
        n = a + b + t

        def row(k, n=n, a=a, b=b, t=t):
            d = (n - 1) ** k + k * sum(
                q * (n - q) ** (k - 1) for q in (a, b, *([1] * t))
            )
            u, v = [
                (n - z) ** k - k * z * (n - z) ** (k - 1) - (n - 1) ** k for z in (a, b)
            ]
            return d, u, v

        D, U, V = row(1)
        E, S, T = row(2)
        F, L, R = row(3)
        det = D * (S * R - T * L) - E * (U * R - V * L) + F * (U * T - V * S)
        h = x + y
        q = x * y
        c3 = 6 * q + 3 * h + 2
        c2 = 10 * q * h + 5 * h * h + 16 * q + 12 * h + 6
        c1 = (
            h**3
            + 2 * q * h * h
            + 24 * q * q
            + 32 * q * h
            + 10 * h * h
            + 26 * q
            + 15 * h
            + 6
        )
        c0 = (
            2 * q * q * h
            + 3 * q * h * h
            + h**3
            + 8 * q * q
            + 14 * q * h
            + 5 * h * h
            + 10 * q
            + 6 * h
            + 2
        )
        assert det == (a - b) * (c0 + t * (c1 + t * (c2 + t * c3)))
        assert U * T - V * S == (a - b) * c3
        if a == b:
            assert (
                D * S - E * U
                == -4 * a**3 + 5 * a * a - 2 * a - 2 * a * a * t - (2 * a - 1) * t * t
            )
    return 7**3


def chamber(m, n, a, b):
    # Omit the first job. Other jobs have supports realizing exactly the
    # prescribed complete multipartite graph, with isolated partners padded.
    r = m - 3
    jobs = (
        [(1, r)]
        + [(1, n - b - 1)] * a
        + [(a, n - 2)] * b
        + [(a, n - b - 1)] * (n - a - b)
    )
    jobs.extend((j, j) for j in range(n - 1, r + 1))
    assert len(jobs) == m and all(1 <= x <= y <= r for x, y in jobs)
    stars = [[0] * m for _ in jobs]
    for T in combinations(range(m), 3):
        free = set(range(1, r + 1))
        for i, j in sorted(
            (slot for z, slot in enumerate(jobs) if z not in T), key=lambda p: p[1]
        ):
            p = min((k for k in free if i <= k <= j), default=0)
            if not p:
                break
            free.remove(p)
        if not free:
            for x, y in combinations(T, 2):
                stars[x][y] += 1
                stars[y][x] += 1
    h = sorted(tuple(sorted(r)[1:]) for r in stars)
    assert all(max(r) > 0 for r in h)
    assert decode(h, False) == decode(h, True)
    own = tuple(sorted(stars[0])[1:])
    assert own == (0,) * (m - 1 - n) + paircounts(n, a, b)
    return [jobs, own, sums(n, a, b)]


def census(limit=65):
    known = [{} for _ in range(4)]
    clashes = [0] * 4
    total = 0
    for n in range(2, limit + 1):
        for a in range(1, n):
            for b in range(1, min(n - a, a) + 1):
                total += 1
                u, v, w = sums(n, a, b)
                x = n - a
                y = n - 1 if n > a + b else n - b
                m = (n, a, b)
                assert endpoints(u // 2, x, y) == m
                for j, key in enumerate(((u, v), (u, v, w), (u, v, y), (u, v, n))):
                    before = known[j].setdefault(key, m)
                    clashes[j] += int(before != m)
    assert clashes == [148, 0, 2, 0]
    return [limit, total, clashes]


def run():
    examples = [
        [chamber(7, 5, 2, 1), chamber(7, 6, 4, 1)],
        [chamber(12, 9, 4, 4), chamber(12, 11, 8, 3)],
        [chamber(11, 10, 4, 1), chamber(11, 10, 3, 3)],
    ]
    assert all(a[2][:2] == b[2][:2] and a[2][2] != b[2][2] for a, b in examples[:2])
    assert examples[1][0][1][-1] == examples[1][1][1][-1]
    a, b = examples[2]
    assert a[2][0] == b[2][0] and a[1][-4:] == b[1][-4:]
    return {"interpolation": polynomial(), "census": census(), "local": examples}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
