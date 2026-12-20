"""One physical pair basis on families of unequal multiplicities."""

import json
import subprocess
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb, gcd, lcm, prod
from pathlib import Path
from random import Random
from shutil import which
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyfive import chiral
from ..twentyfive import pascal as old
from ..twentyfour.pascal import ORDERS, PAIRS
from .common import get


@cache
def prefixes():
    out = []
    for w in product(range(4), repeat=4):
        seen = tuple(dict.fromkeys(w))
        if seen != tuple(range(len(seen))) or len(seen) < 2:
            continue
        for g, (i, j) in enumerate(PAIRS):
            if w[i] != w[j]:
                out.append((g, w[i], w[j], tuple(w.count(t) for t in seen)))
    return out


def reduced(mu):
    blocks = [[[0] * 24 for h in range(16)] for p in PAIRS]
    for j, w in enumerate(ORDERS):
        n = [mu[u] for u in w]
        tails = [sum(n[i:]) for i in range(4)]
        for g, i, k, counts in prefixes():
            z = prod(tails[2 : len(counts)])
            for q, c in enumerate(counts):
                for a in range(1, c):
                    z *= n[q] - a
            blocks[g][4 * w[i] + w[k]][j] += z
    return blocks


def content(a, m, h):
    return (m,) * a + (m + h,) * (4 - a)


def candidates(a, seed):
    blocks = reduced(content(a, 1, 1))
    rng = Random(seed)
    perm = []
    for i in range(6):
        w = [j for j in range(16) if j % 4 != j // 4]
        if seed:
            rng.shuffle(w)
        perm.append(w)
    cells = old.balanced([[row[i] for i in p] for row, p in zip(blocks, perm)], (4,) * 6)
    return [(g, perm[g][i]) for g, i in cells] if cells is not None else None


@cache
def coefficients(a):
    tables = [
        reduced(content(a, m, h)) for m, h in ((1, 1), (2, 1), (1, 2), (3, 1), (2, 2), (1, 3))
    ]
    out = {}
    for g, v in product(range(6), range(16)):
        R = []
        for j in range(24):
            x, y, z, t, u, w = [p[g][v][j] for p in tables]
            R.append((x, y - x, z - x, t - 2 * y + x, u - y - z + x, w - 2 * z + x))
        out[g, v] = R
    return out


def value(A, m, h):
    x, y = m - 1, h - 1
    t = x * (x - 1) // 2
    u = x * y
    w = y * (y - 1) // 2
    return [[a + b * x + c * y + d * t + e * u + f * w for a, b, c, d, e, f in row] for row in A]


def differences(v):
    out = []
    while v:
        out.append(v[0])
        v = [j - i for i, j in zip(v, v[1:])]
    return out


def univariate(A, h=1):
    return differences([chiral.determinant(value(A, m, h)) for m in range(1, 50)])


def bivariate(A):
    tab = [
        differences([chiral.determinant(value(A, m, h)) for m in range(1, 51 - h)])
        for h in range(1, 50)
    ]
    return [differences([row[i] for row in tab if len(row) > i]) for i in range(49)]


def ordinary(coeffs):
    a = [Fraction(0)] * len(coeffs)
    t = [Fraction(1)]
    for h, v in enumerate(coeffs, 1):
        for j, c in enumerate(t):
            a[j] += c * v
        t = [(x - h * y) / h for x, y in zip([Fraction(0)] + t, t + [Fraction(0)])]
    while not a[-1]:
        a.pop()
    return a


def factors(f):
    a = ordinary(f)
    roots = []
    for x in sorted(set(Fraction(i, j) for i in range(-24, 25) for j in range(1, 25))):
        times = 0
        while len(a) > 1:
            w = [Fraction(0)]
            for c in a[::-1]:
                w.append(w[-1] * x + c)
            if w[-1]:
                break
            a = [v / x.denominator for v in w[-2:0:-1]]
            times += 1
        if times:
            roots.append([x.denominator, -x.numerator, times])
    q = lcm(*(x.denominator for x in a))
    z = [int(x * q) for x in a]
    c = gcd(*z)
    return roots, [c, q], [x // c for x in z]


def polynomial(c, m, h):
    return sum(
        comb(m - 1, i) * sum(comb(h - 1, j) * z for j, z in enumerate(row))
        for i, row in enumerate(c)
    )


def audit(cells, mu, cases):
    total, one, pairs, triple = old.scalar_rows(mu)
    table = reduced(mu)
    R = [table[g][v] for g, v in cells]
    X = [pairs[g][v] for g, v in cells]
    N = sum(mu)
    for r, x in zip(R, X):
        assert [x[j] * (N - 1) * (N - 2) * (N - 3) for j in range(24)] == [
            r[j] * total[j] * (N - mu[w[0]]) for j, w in enumerate(ORDERS)
        ]
    D = chiral.determinant(R)
    if not D:
        assert len(set(mu)) == 1
        return dict(mu=mu, rank=len(old.old.reduction(R)), reduced=0)
    P = chiral.determinant(X)
    assert P * ((N - 1) * (N - 2) * (N - 3)) ** 24 == D * prod(
        total[j] * (N - mu[w[0]]) for j, w in enumerate(ORDERS)
    )
    inverse = old.old.reduction(X)
    bits = []
    for q in cases:
        scores = [sum(x * y for x, y in zip(row, q)) for row in X]
        assert old.old.recover(inverse, scores) == q
        bits.append(max(abs(x).bit_length() + 1 for x in scores))
    return dict(mu=mu, rank=24, reduced=D, det=P, bits=bits)


def run(times, inputs):
    begin = perf_counter()
    before = get("pascal")

    assert json.loads(json.dumps(old.run({}, inputs))) == before
    times["controls"] = perf_counter() - begin
    # Chosen by exploratory search for a witness common to all three strata.
    # Addresses themselves, rather than a seed, are authoritative.
    cells = [
        (g, t)
        for g, block in enumerate(
            (
                (12, 2, 11, 3),
                (9, 2, 3, 8),
                (11, 6, 12, 3),
                (7, 12, 8, 13),
                (13, 11, 7, 12),
                (14, 2, 1, 11),
            )
        )
        for t in block
    ]
    assert candidates(3, 278) == cells
    epochs = [(cells[4 * g + h], cells[4 * (5 - g) + h]) for g in range(3) for h in range(4)]
    assert all(not set(PAIRS[g]) & set(PAIRS[k]) for (g, i), (k, j) in epochs)
    begin = perf_counter()
    cases = [row["delta"] for row in before["controls"]]
    checks = [audit(cells, tuple(t["content"]), cases) for t in before["checks"]]
    assert sum(t["rank"] == 24 for t in checks) == 13
    times["bills"] = perf_counter() - begin
    certificates = []
    for a in (3, 2, 1):
        begin = perf_counter()
        A = [coefficients(a)[p] for p in cells]
        newton = bivariate(A)
        counts = Counter((x > 0) - (x < 0) for z in newton for x in z)
        assert not counts[1] * counts[-1] and newton[0][0]
        for m, h in ((1, 1), (3, 2), (4, 5), (21, 17), (80, 93)):
            expected = chiral.determinant(value(A, m, h))
            t = reduced(content(a, m, h))
            assert value(A, m, h) == [t[g][i] for g, i in cells]
            assert expected == polynomial(newton, m, h)
        f = univariate(A)
        assert f == [z[0] for z in newton]
        terms, (c, d), res = factors(f)
        shift = [sum(comb(j, i) * x for j, x in enumerate(res) if j >= i) for i in range(len(res))]
        for m in range(1, 50):
            w = prod((e * m + b) ** k for e, b, k in terms)
            assert c * w * sum(x * (m - 1) ** i for i, x in enumerate(shift)) == d * polynomial(
                newton, m, 1
            )
        certificates.append(
            dict(small=a, newton=newton, signs=sorted(counts.items()), factor=[terms, c, d, shift])
        )
        times["family" + str(a)] = perf_counter() - begin

    # Post hoc extension. Use one fixed permutation of weakly sorted
    # multiplicities across the entire positive chamber, including ties.
    start = perf_counter()
    unified = quad(cells, (1, 2, 0, 3))
    assert not unified["first"] and min(unified["minimum"]) > 0
    unified["checks"] = [
        audit(cells, tuple(t["content"][i] for i in unified["order"]), cases)
        for t in before["checks"]
    ]
    assert sum(t["rank"] == 24 for t in unified["checks"]) == 13
    times["four"] = perf_counter() - start
    return dict(
        cells=cells, epochs=epochs, checks=checks, certificates=certificates, unified=unified
    )


def evaluate(C, cap, points, native):
    # GMP speeds up the same fraction-free elimination as chiral.determinant.
    # Check that every C++ integer accumulator is comfortably within its range.
    assert 1 <= cap <= 48 and all(abs(v) <= 100000 for A in C for row in A for v in row)
    if native and which("g++"):
        with TemporaryDirectory() as d:
            exe = Path(d) / "pascal"
            compiler = subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    str(Path(__file__).with_suffix(".cpp")),
                    "-lgmp",
                    "-o",
                    str(exe),
                ],
                check=False,
                capture_output=True,
            )
            if compiler.returncode == 0:
                data = str(cap) + "\n" + "\n".join(" ".join(map(str, row)) for a in C for row in a)
                output = subprocess.check_output([str(exe)], text=True, input=data)
                return dict(zip(points(cap), map(int, output.split()), strict=True))

    def entry(v):
        return [
            1,
            *v,
            *[
                v[i] * v[j] if i != j else comb(v[i], 2)
                for i, j in combinations_with_replacement(range(4), 2)
            ],
        ]

    result = {}
    for p in points(cap):
        basis = entry(p)
        M = [[sum(x * y for x, y in zip(row, basis)) for row in A] for A in C]
        result[p] = chiral.determinant(M)
    return result


def quad(cells, order, cap=48, native=True):
    def matrix(i, j, k, l):
        v = [1 + i, 1 + i + j, 1 + i + j + k, 1 + i + j + k + l]
        raw = reduced(tuple(v[t] for t in order))
        return [raw[g][c] for g, c in cells]

    pairs = list(combinations_with_replacement(range(4), 2))
    A = (
        [matrix(0, 0, 0, 0)]
        + [matrix(*[int(i == j) for i in range(4)]) for j in range(4)]
        + [matrix(*[c.count(i) for i in range(4)]) for c in pairs]
    )
    C = []
    for row in zip(*A):
        t = []
        for z in zip(*row):
            t.append(
                [
                    z[0],
                    *(w - z[0] for w in z[1:5]),
                    *(z[t + 5] - z[i + 1] - z[j + 1] + z[0] for t, (i, j) in enumerate(pairs)),
                ]
            )
        C.append(t)

    def points(n):
        for i in range(n + 1):
            for j in range(n + 1 - i):
                for k in range(n + 1 - i - j):
                    for l in range(n + 1 - i - j - k):
                        yield (i, j, k, l)

    coeff = evaluate(C, cap, points, native)
    for p in list(points(min(cap, 3))) + [
        z for z in ((1, 2, 3, 4), (8, 9, 10, 11)) if sum(z) <= cap
    ]:
        assert coeff[p] == chiral.determinant(matrix(*p))
    for i in range(4):
        for p in points(cap):
            if p[i]:
                continue
            n = cap - sum(p)
            arr = [p[:i] + (t,) + p[i + 1 :] for t in range(n + 1)]
            vals = [coeff[u] for u in arr]
            for u in arr:
                coeff[u] = vals[0]
                vals = [y - x for x, y in zip(vals, vals[1:])]
    stats = Counter((x > 0) - (x < 0) for x in coeff.values())
    assert all(coeff[i, 0, 0, 0] == 0 for i in range(cap + 1))
    neg = [(p, v) for p, v in coeff.items() if v < 0]
    floor = [coeff[0, 1, 0, 0], coeff[0, 0, 1, 0], coeff[0, 0, 0, 1]]
    if cap == 48:
        for p in ((19, 7, 11, 13), (52, 59, 61, 73)):
            bins = [[comb(a, i) for i in range(cap + 1)] for a in p]
            t = sum(
                z * bins[0][i] * bins[1][j] * bins[2][k] * bins[3][l]
                for (i, j, k, l), z in coeff.items()
            )
            assert t == chiral.determinant(matrix(*p))
    profile = [[] for _ in range(cap + 1)]
    for p, v in coeff.items():
        profile[sum(p)].append(v)
    record = [[len(z), min(z), max(z), z.count(0), sum(z)] for z in profile]
    return dict(
        order=order, counts=sorted(stats.items()), minimum=floor, first=neg[:3], profile=record
    )
