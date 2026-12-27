"""Exact prior-dependent cost of a bit decision on two certified displays."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import pairwise

import numpy as np

from ..fiftyfour.polecuts import SENSORS, labels, lists

I, J = SENSORS.index((0, 12)), SENSORS.index((2, 2))
BITS = 52


def code(word):
    return int.from_bytes(np.packbits(word, bitorder="little"), "little")


def tables(R, limit):
    return tuple(
        tuple(code((v >> (BITS - d)) & 1) for d in range(1, limit + 1)) for v in R
    )


def fixed(A, B, T, cap):
    # All undominated schedules by a nondecreasing recursion over labels.
    count = Counter()
    best = []

    def walk(rows, path, start, n):
        if not rows:
            count[len(path)] += 1
            if len(best) < 32:
                best.append(path)
            return
        if len(path) == cap:
            return
        for j in range(start, len(T)):
            k = n if j == start else 0
            W = T[j][k]
            mixed = []
            for a, b in rows:
                u, v = a & W, b & W
                if u and v:
                    mixed.append((u, v))
                if u != a and v != b:
                    mixed.append((a ^ u, b ^ v))
                if mixed and len(path) + 1 == cap:
                    break
            if mixed and len(path) + 1 == cap:
                continue
            walk(mixed, path + (j,), j, k + 1)

    walk([(A, B)], (), 0, 0)
    return sorted(count.items()), best


def envelope(points):
    # Closed lower frontier. Retain all equal-cost lines at a switch.
    if not points:
        return ()
    out = []
    best = None
    for a, b in sorted(points):
        if best is not None and b >= best:
            continue
        while len(out) > 1:
            (x, y), (u, v) = out[-2:]
            if (v - y) * (a - u) <= (b - v) * (u - x):
                break
            out.pop()
        out.append((a, b))
        best = b
    return tuple((a, b, *points[a, b]) for a, b in out)


def adapt(A, B, T, cap):
    def records(x, y, paid, remaining):
        if not y:
            return ((0, 0, 2, "00"),)
        if not x:
            return ((0, 0, 2, "01"),)
        if remaining == 1:
            for j, row in enumerate(T):
                w = row[paid >> (4 * j) & 15]
                u = x & w
                if u not in (0, x):
                    continue
                v = y & w
                if not u and v == y or u and not v:
                    return (
                        (
                            x.bit_count(),
                            y.bit_count(),
                            11,
                            f"1{j:06b}" + ("0100" if u else "0001"),
                        ),
                    )
            return ()
        return solve(x, y, paid, remaining)

    @cache
    def solve(x, y, paid, remaining):
        S = {}
        n, m = x.bit_count(), y.bit_count()
        for j, row in enumerate(T):
            z = 4 * j
            w = row[paid >> z & 15]
            u, v = x & w, y & w
            level = paid + (1 << z)
            right = records(u, v, level, remaining - 1)
            if not right:
                continue
            left = records(x ^ u, y ^ v, level, remaining - 1)
            for a, b, h, g in left:
                for c, d, k, f in right:
                    p = (n + a + c, m + b + d)
                    best = (7 + h + k, f"1{j:06b}" + g + f)
                    if p not in S or best < S[p]:
                        S[p] = best
        out = []
        for (a, b), (z, g) in sorted(S.items()):
            if all(y > b or zz > z for x, y, zz, gg in out):
                out.append((a, b, z, g))
        return tuple(out)

    ans = records(A, B, 0, cap)
    n = solve.cache_info().currsize
    solve.cache_clear()
    return ans, n


def cut(data, n, m):
    out = []
    for (a, b, *_), (c, d, *_) in pairwise(data):
        t = Q((c - a) * m, (c - a) * m + (b - d) * n)
        assert 0 < t < 1
        out.append(t)
    assert sorted(out) == out
    return list(map(str, out))


def scan(word, T, x, y):
    # Prefix-traversal verifier charges every register, even when implied.
    def visit(path, x, y):
        nonlocal word
        if word[0] == "0":
            assert not x if word[1] == "1" else not y
            word = word[2:]
            return Counter({(int(bool(y)), len(path)): x.bit_count() + y.bit_count()})
        j = int(word[1:7], 2)
        word = word[7:]
        w = T[j][path.count(j)]
        return visit(path + [j], x & ~w, y & ~w) + visit(path + [j], x & w, y & w)

    result = visit([], x, y)
    assert not word
    return [[i, j, n] for (i, j), n in sorted(result.items())]


def readout(R, b):
    # When a single register must suffice, opposite adjacent values in
    # sorted order certify the first cut distinguishing the two classes.
    order = np.argsort(R, kind="stable", axis=1)
    w = np.take_along_axis(R, order, axis=1)
    M = b[order]
    val = np.where(M[:, :-1] != M[:, 1:], w[:, :-1] ^ w[:, 1:], 1 << BITS).min(axis=1)
    return [BITS + 1 - int(z).bit_length() if z else None for z in val]


def decide(R, d, length=12, reverse=False):
    cap = 2 * d
    T = tables(R, cap)
    u = R[J] >> (BITS - d)
    v = R[length - 2] >> (BITS - d)
    b = v > u if reverse else u > v
    A, B = code(~b), code(b)
    n, m = A.bit_count(), B.bit_count()
    profiles = []
    for k in range(1, cap + 1):
        a, c = adapt(A, B, T, k)
        if not a:
            continue
        rows = []
        for x, y, z, g in a:
            report = scan(g, T, A, B)
            assert all(
                sum(length * i for label, length, i in report if label == h) == v
                for h, v in enumerate([x, y])
            )
            assert len(g) == z
            rows.append([x, y, z, g, report])
        raw = envelope({(x, y): (z, g) for x, y, z, g in a})
        profiles.append([k, c, cut(raw, n, m), rows])
    return {
        "size": [n, m],
        "single": readout(R, b),
        "fixed": fixed(A, B, T, cap),
        "expected": profiles,
    }


def run(times, inputs):
    X = lists(6)
    R = np.array([labels(X, j, k)[0] for j, k in SENSORS], dtype=np.int64)
    assert np.array_equal(R[I], R[SENSORS.index((1, 0))])
    other = []
    for L in range(2, 13):
        b = (R[L - 2] >> 50) > (R[J] >> 50)
        A, B = code(~b), code(b)
        T = tables(R, 4)
        q, _ = adapt(A, B, T, 4)
        raw = envelope({(x, y): (z, g) for x, y, z, g in q})
        other.append(
            [
                L,
                A.bit_count(),
                B.bit_count(),
                cut(raw, A.bit_count(), B.bit_count()),
                len(q),
            ]
        )
    return {
        "control": decide(R, 1),
        "paired": decide(R, 2),
        "ordinary_wins": other,
        "turn": decide(R, 2, 2, True),
    }
