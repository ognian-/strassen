"""Exact all-precision degree criterion for a polynomial on the seam strip."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from .north_height import chart, deep, site, vp


def boundary(n):
    v = n - 1
    total = v
    while v:
        v //= 5
        total += v
    return total


def capacity(c):
    a = 1
    b = c + 2
    assert c >= 0
    while b - a > 1:
        m = (a + b) // 2
        if boundary(m) <= c:
            a = m
        else:
            b = m
    return a


def marker(n, c):
    """Minimum marker denominator valuation with n points in one residue."""
    assert boundary(n) <= c
    d = 0
    while n > 1:
        c -= n - 1
        d += n - 1
        n = max(1, n - 4 * capacity(c))
    return d


def points(n, c):
    """Endpoints x=1+5u with the distinguished u=0, before the final shift."""
    if n == 1:
        return [0]
    rem = c - (n - 1)
    room = capacity(rem)
    child = max(1, n - 4 * room)
    X = [5 * v for v in points(child, rem)]
    for j in range(1, 5):
        used = min(room, n - len(X))
        X.extend(j + 5 * v for v in range(used))
    assert len(X) == n
    return X


def denominators(W):
    X = [1 + 5 * w for w in W]
    return [sum(vp(abs(a - b)) for b in X if a != b) for a in X]


def attainment(n, p):
    q = (p - 1) // 3
    W = points(n, p - 1)
    old = denominators(W)
    assert old[0] == marker(n, p - 1) and max(old) < p
    assert old[0] <= 3 * q
    j = max(range(1, n), key=lambda j: vp(W[j]))
    W[j] *= 5 ** (3 * q - old[0])
    new = denominators(W)
    assert len(set(W)) == n and max(new) < p and new[0] == 3 * q
    assert q - max(1 + vp(z) for z in W[1:]) >= p - 3 * q
    return W


def ordinate(a, x, p):
    """Return one of the two analytic unit branches or zero."""
    for c in (0, 4):
        t = 8 if c else 0
        if (site(a, 2, c)[0] - x) % 5:
            continue
        r = a
        j = 1
        while j < p:
            j = min(2 * j, p)
            m = 5**j
            r = (r - (site(r, 2, c)[0] - x) * pow(8 * r + t, -1, m)) % m
        assert (site(r, 2, c)[0] - x) % 5**p == 0
        return pow(r, 3, 5**p)
    return 0


def difference(a, p):
    d = 5 * capacity(p - 1) - 1
    q = 5**p
    total = 0
    b = 1
    for i in range(d + 1):
        total = (b * ordinate(a, i, p) - total) % q
        b = b * (d - i) // (i + 1)
    return total


def decision(p):
    """Return the common degree maximum in both contracts."""
    k = capacity(p - 1)
    d = 5 * k - 1
    if p < 23 or p == 24:
        return d
    if marker(k, p - 1) <= 3 * ((p - 1) // 3):
        return d
    return d if any(difference(a, p) for a in (1, 3)) else d - 1


def choices():
    # Keep unit marker types and exclude every zero variant intersecting them.
    out = []
    for T in ((2,), (4,), (1, 3)):
        live = {site(a, 2, c)[0] % 5 for c in (0, 4) for a in T}
        Z = set()
        for r in range(5, 30):
            for i in (0, 1, 3, 4):
                V = {site(r, i, c)[0] % 25 for c in (0, 4)}
                if not any(z % 5 in live for z in V):
                    Z.update(V)
        out.append([T, sorted(z for z in Z if z % 5 == (0 if T == (2,) else 4))])
    assert out[0][1] == [10, 15] and not out[-1][1]
    assert {site(r, 2, 4)[0] % 25 for r in range(4, 29, 5)} == {22}
    return out


def tiny():
    # Direct valuation minimization on complete small lifted grids.
    out = []
    for n in range(2, 7):
        best = {}
        for vals in combinations(range(1, 11), n - 1):
            d = denominators([0, *vals])
            b = max(d)
            best[b] = min(d[0], best.get(b, d[0]))
        c = boundary(n)
        assert best[c] == marker(n, c)
        out.append([n, c, best[c]])
    return out


def run():
    old = []
    for p in range(17, 25):
        a, b = chart(1, p), chart(3, p)
        d = 5 * capacity(p - 1) - 1
        assert all(
            (u == d) == (difference(i, p) != 0)
            for i, (u, v) in zip((1, 3), (a, b), strict=True)
        )
        old.append([p, d, *a, *b])
    high = [deep(i) for i in (19, 23)]
    assert [z["degree"] for z in high] == [79, 98]
    for p, d, x, y, u, v in old:
        assert max(
            x, u, next((z["degree"] for z in high if z["p"] == p), 0)
        ) == decision(p)
    exact = []
    for p in [*range(23, 56), 153]:
        k = capacity(p - 1)
        q = (p - 1) // 3
        mu = marker(k, p - 1)
        cols = [difference(a, p) for a in (1, 3)] if mu > 3 * q or p == 24 else []
        take = k if mu <= 3 * q else k - 1
        W = attainment(take, p)
        if p != 24:
            c = capacity(p - k)
            assert k > 4 * c
            assert all(
                (r - 1) * ((k - r + 2) // 3 - 1) > p - k for r in range(2, c + 1)
            )
        exact.append([p, k, mu, 3 * q, cols, decision(p), W])
    assert decision(23) == 98 and decision(24) == 99
    assert decision(153) == 623
    return {
        "incidence": choices(),
        "small": tiny(),
        "controls": old,
        "deep": high,
        "degree": exact,
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
