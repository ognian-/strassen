"""Pooled powers, conditional angular repairs and two direct multiple-pair scans."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from math import gcd, isqrt
from pathlib import Path

from composition.sixty.instruments_angles import direct


def allowed(x, y, m):
    return (y - 1) // m == x // m


def direct_scan():
    tallies = Counter()
    first = {}
    for r in range(1, 2501):
        widths = defaultdict(list)
        for x in range(2, (r + 1) // 2):
            y, rem = divmod(r * x, 2 * r - x)
            if rem:
                continue
            for m in range(2 + x - y, 161):
                if (r - x - y) % m == 0 and allowed(x, y, m):
                    widths[m].append((x, y))
        for m, v in sorted(widths.items()):
            assert m != 30 and (m != 7 or (r == 15 and v == [(5, 3)]))
            assert all(x < Y for (x, y), (X, Y) in pairwise(v))
            tallies[len(v)] += 1
            first.setdefault(len(v), [r, m, v])
    return {"counts": dict(tallies), "first": first}


def normalized():
    total = hits = 0
    witnesses = []
    for b in range(3, 700):
        for a in range(1, (b + 1) // 2):
            if gcd(a, b) > 1:
                continue
            r = b * (2 * b - a)
            x = a * (2 * b - a)
            y = a * b
            D = r - x - y
            g = x - y
            for d in range(2, min((D - 1) // g, 20) + 1):
                if not allowed(d * x, d * y, D):
                    continue
                for e in range(max(1, d - 4), d):
                    total += 1
                    target = 8 * (d * r) ** 2 + (e * D) ** 2
                    u = isqrt(target)
                    if u * u != target:
                        continue
                    hits += 1
                    h = 3 * d * r - u
                    X = d * r - e * D + h
                    Y = X - 2 * h
                    if allowed(X, Y, 2 * D):
                        witnesses.append([a, b, d, e])
    return {"pairs": total, "squares": hits, "witnesses": witnesses}


def moment(p, r, x, y, shift=0):
    return (
        (x + shift) ** p
        - (y + shift) ** p
        - (r - y + shift) ** p
        + (r - x + shift) ** p
    )


def determinant3(rows):
    a, b, c = rows
    return sum(a[i] * (b[i - 2] * c[i - 1] - b[i - 1] * c[i - 2]) for i in range(3))


def example():
    tested = []
    for k in (1, 2, 4):
        r, m, x, y = 15 * k, 7 * k, 5 * k, 3 * k
        pairs = [
            (u, r * u // (2 * r - u))
            for u in range(1, r + 1)
            if r * u % (2 * r - u) == 0
        ]
        assert ((x, y), (r - y, r - x)) in direct(pairs, r, m)
        rows = [moment(j, r, x, y) for j in range(10)]
        assert gcd(*rows) == (1 + (r % 2 == 0)) * 14 * k * k
        for z in (0, -1, 7, 100):
            assert 2 * moment(3, r, x, y, z) == 3 * (r + 2 * z) * rows[2]
        tested.append(rows)
    joint = [[v[j] for v in tested] for j in (2, 4, 6, 7, 8)]
    minors = [determinant3(z) for z in combinations(joint, 3)]
    assert all(minors) and all(
        tested[i][j] == (2**i) ** j * tested[0][j] for i in range(3) for j in range(10)
    )
    return {"three_sides": tested, "minors": minors}


def construction():
    # z=8 q t, d=3, e=2
    from fractions import Fraction as Q
    from math import lcm

    from composition.sixty.instruments_angles import rev

    t0 = Q(97)
    z0 = Q(66528)
    t, z = t0, z0
    w = z0 / (t0 - 1)
    for n in range(1, 26):
        if n > 1:
            if n == 2:
                p = ((200 * t**3 - 104 * t) / (2 * z) - w) / (t - 1)
            else:
                p = (z / (t - 1) - w) / (t - t0)
            c = w - p * (t0 + 1)
            value = 2 * p * c / (50 - p * p) - t - t0 - 1
            t, z = value, -(value - 1) * (p * (value - t0) + w)
        assert z * z == 2 * (25 * t * t - 1) * (t * t - 1)
    q = abs(z / (8 * t))
    assert Q(335, 100) < q < Q(336, 100)
    side = []
    for d, b in [(3, abs((5 * t + 1 / t) / 2)), (2, abs((5 * t - 1 / t) / 2))]:
        assert b * b == 8 * q * q + d * d
        g = 3 * q - b
        x = (q - d + g) / 2
        y = x - g
        side.append((x, y))
    m = lcm(q.denominator, *(x.denominator for pair in side for x in pair))
    r = int(m * q)
    pts = [tuple(int(z * m) for z in pair) for pair in side]
    assert pts[0][0] < pts[1][1]
    columns = []
    for d, (x, y) in zip((3, 2), pts, strict=True):
        assert (r - x - y) == d * m and 0 < y < x < r // 2 and allowed(x, y, m)
        assert r * x == y * (2 * r - x) and r * (r - y) == (r - x) * (r + y)
        assert (rev(x, r, m), rev(y, r, m)) == (r - y, r - x)
        assert rev(r - y, r, m) == x and rev(r - x, r, m) == y
        columns.append([moment(p, r, x, y) for p in (2, 3, 4, 5, 6)])
    # d=1 is the only remaining possibility.
    u = isqrt(8 * r * r + m * m)
    check = u * u == 8 * r * r + m * m
    if check:
        g = 3 * r - u
        assert (r - m - g) % 2 or not allowed((r - m + g) // 2, (r - m - g) // 2, m)
    A, B = columns
    assert A[0] * B[1] == A[1] * B[0]
    D = A[0] * B[2] - A[2] * B[0]
    assert D != 0
    assert all(A[i] * B[j] != A[j] * B[i] for i, j in combinations([0, 2, 3, 4], 2))
    return {
        "terms": 25,
        "radius_bits": r.bit_length(),
        "width_bits": m.bit_length(),
        "q_floor": int(10**12 * q),
        "scaled_endpoints": [[u * 10**12 // m for u in p] for p in pts],
        "one_square": check,
        "determinant_bits": abs(D).bit_length(),
        "radius_hex": hex(r),
        "width_hex": hex(m),
    }


def run():
    return {
        "construction": construction(),
        "direct": direct_scan(),
        "normalized": normalized(),
        "example": example(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
