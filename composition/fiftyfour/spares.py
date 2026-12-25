"""Integral erasures on a 37-coordinate carrier. No assumptions on an octic receiver."""

from collections import Counter
from itertools import combinations, product
from math import comb, gcd, lcm
from time import perf_counter

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form


def pascal(n, d):
    return sp.Matrix(n, d, lambda j, k: comb(int(j), int(k)))


def polynomial(d=37, r=8):
    n = d + r
    Q = pascal(n, d)
    assert Q[:d, :].det() == 1
    H = sp.zeros(r, n)
    for i in range(r):
        for j in range(d + 1):
            H[i, i + j] = (-1) ** j * comb(d, j)
    assert H * Q == sp.zeros(r, d) and abs(H[:, d:].det()) == 1
    # Reduction at d=37 is a set of paired unit columns and internal zeros.
    assert sp.isprime(d) and r < d
    for j in range(n):
        assert tuple(int(v % d) for v in H[:, j]) == tuple(
            (int(j == i) - int(j == i + d)) % d for i in range(r)
        )
    counts = Counter()
    ideal = Counter()
    unusual = []
    miss = None
    for t in product((0, -1, 1), repeat=r):
        e = tuple(sorted(j if v == 1 else j + d for j, v in enumerate(t) if v))
        if not e:
            continue
        k = len(e)
        easy = any(all(j < i or j >= i + d for j in e) for i in range(r + 1))
        m = abs(int(smith_normal_form(H[:, e], domain=sp.ZZ)[k - 1, k - 1]))
        assert m > 0
        if m == 1:
            counts[k] += 1
            if easy:
                ideal[k] += 1
            else:
                unusual.append(e)
        else:
            assert not easy
            if miss is None or k < miss[0]:
                miss = (k, e, m)
    assert len(unusual) == 8 and counts[1] == 2 * r
    # A single internal coefficient change visible only at row r modulo 37.
    v = Q[:d, :].inv()[:, r]
    assert [int(x % d) for x in Q * v] == [int(j == r) for j in range(n)]
    # An explicit [45,37,9] word.
    h = Q[:, -1]
    assert sum(bool(a) for a in h) == r + 1
    return {
        "safe": counts,
        "consecutive": ideal,
        "extra": sorted(unusual),
        "failed": miss,
        "single_mod37": {"erased": r, "input": list(map(int, v))},
        "rational_word": list(map(int, h[d - 1 :])),
    }


PAIRS = list(combinations(range(8), 2))
TRIPLES = list(combinations(range(8), 3))


def minors(a, b, c):
    for i, j in PAIRS:
        x, y, z = (
            a[i] * b[j] - b[i] * a[j],
            c[i] * a[j] - a[i] * c[j],
            b[i] * c[j] - c[i] * b[j],
        )
        for k in range(j + 1, 8):
            yield x * c[k] + y * b[k] + z * a[k]


def primitive(a, b, c):
    t = 0
    for v in minors(a, b, c):
        t = gcd(v, t)
        if t == 1:
            return True
    return False


def choose():
    columns = [[int(i == j) for j in range(8)] for i in range(8)]
    labels = []
    scales = []
    attempts = []
    for j in range(8, 45):
        choices = []
        for k in range(1, 24):
            v = [(k * pow(j - i, -1, 47)) % 47 for i in range(8)]
            for t in TRIPLES:
                if t not in labels:
                    w = [x if x % 2 == (i in t) else x - 47 for i, x in enumerate(v)]
                    choices.append((max(map(abs, w)), sum(map(abs, w)), t, k, w))
        for tries, (_, _, t, k, w) in enumerate(sorted(choices), 1):
            if all(primitive(a, b, w) for a, b in combinations(columns, 2)):
                columns.append(w)
                labels.append(t)
                scales.append(k)
                attempts.append(tries)
                break
        else:
            raise ValueError(j)
    return columns, scales, attempts


def egcd(a, b):
    # Return x,y,g with ax+by=g>=0.
    x, y, z, w = 1, 0, 0, 1
    while b:
        q, a, b = a // b, b, a % b
        x, y, z, w = z, w, x - q * z, y - q * w
    return (x, y, a) if a > 0 else (-x, -y, -a)


def certify(a, b, c):
    """Build and check an integral left inverse, even without one unit minor."""
    values = list(minors(a, b, c))
    i = 0
    cert = []
    for j in sorted(range(len(values)), key=lambda h: abs(values[h])):
        v = values[j]
        if v:
            x, y, g = egcd(i, v)
            if g < i or not i:
                cert = [(t, u * x) for t, u in cert if x]
                cert.append((TRIPLES[j], y))
                i = g
                if g == 1:
                    break
    assert i == 1
    L = [[0] * 8 for _ in range(3)]
    for (i, j, k), t in cert:
        for q, (x, y) in enumerate([(b, c), (c, a), (a, b)]):
            for r, s, u in [(i, j, k), (j, k, i), (k, i, j)]:
                L[q][r] += t * (x[s] * y[u] - x[u] * y[s])
    assert [
        [sum(x * y for x, y in zip(row, col)) for col in (a, b, c)] for row in L
    ] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    return max(sum(map(abs, row)) for row in L), len(cert), L


def hybrid():
    H, S, A = choose()
    assert H[:8] == [[int(i == j) for i in range(8)] for j in range(8)]
    assert len(H) == 45 and len(S) == 37
    for j, coeff in enumerate(S, 8):
        assert 0 < coeff < 47
        assert all(((j - i) * v - coeff) % 47 == 0 for i, v in enumerate(H[j]))
        assert sum(v % 2 for v in H[j]) == 3
    assert len({tuple(x % 2 for x in h) for h in H}) == 45
    histogram = Counter()
    peak = (0,)
    witness = None
    for e in combinations(range(45), 3):
        value, k, L = certify(*(H[j] for j in e))
        histogram[k] += 1
        if value > peak[0]:
            peak = (value, e, L)
        if k > 1 and witness is None:
            witness = [e, L]
    assert sum(histogram.values()) == comb(45, 3)
    # From the mod 2 support find a 4-erasure obstruction and replay a lift.
    e = [i for i, v in enumerate(H[8]) if v % 2] + [8]
    assert all(sum(H[j][i] for j in e) % 2 == 0 for i in range(8))
    # A unit input has weight nine over Q and weight four after reduction.
    exact = [-x for x in H[8]] + [1] + [0] * 36
    assert sum(bool(x) for x in exact) == 9
    assert [i for i, x in enumerate(exact) if x % 2] == e
    return {
        "columns": H,
        "scales": S,
        "trials": A,
        "max": max(abs(v) for c in H for v in c),
        "l1_sum": sum(abs(v) for c in H[8:] for v in c),
        "minors_used": histogram,
        "bezout": witness,
        "largest_constructed": peak,
        "four": e,
        "rational": exact[:9],
    }


def decisions():
    out = {}
    D = 37
    for tag, M in [
        ("direct", sp.eye(D)),
        ("binomial", pascal(D, D).T),
        ("power", sp.Matrix(D, D, lambda i, j: j**i)),
    ]:
        R = M.inv()
        assert R * M == M * R == sp.eye(D)
        rows = []
        for j in range(D):
            v = R[:, j]
            t = lcm(*(int(x.q) for x in v))
            V = list(map(int, v * t))
            g = gcd(*V)
            w = [x // g for x in V]
            assert M * sp.Matrix(w) == sp.eye(D)[:, j] * sp.Rational(t, g)
            rows.append(w)
        out[tag] = {
            "directions": len(rows),
            "half_last": rows[-1],
            "max_bits": max(abs(x).bit_length() for a in rows for x in a),
        }
    return out


def run(times, inputs):
    result = {}
    for f in (polynomial, hybrid, decisions):
        t = perf_counter()
        result[f.__name__] = f()
        times[f.__name__] = perf_counter() - t
    return result
