"""Directional perturbation certificates and unbounded projective factors."""

from itertools import combinations
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentytwo.fox import SCALE, D, f, old, x

PRIMES = [11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def image(u):
    t, base, _, _ = x.panel()
    rows = []
    for h in range(1, 7):
        a = [
            (u[i - 1] if j == h else 0) + (u[j - 1] if i == h and i != j else 0)
            for i, j in t
        ]
        rows.append([x.dot(a, b) for b in base])
    return rows


def projective():
    rng = Random(23013)
    vectors = [[rng.randrange(1, 32) for i in range(6)] for j in range(48)]
    raw = list(map(image, vectors))
    ranks = [f.rank(raw[i] + raw[i + 1]) for i in range(0, len(raw), 2)]
    assert set(ranks) == {11}
    assert all(
        f.rank(vectors[2 * i : 2 * i + 2] + vectors[2 * j : 2 * j + 2]) == 4
        for i, j in combinations(range(24), 2)
    )
    with TemporaryDirectory(prefix="xxiii-math-") as tmp:
        exe = f.build(tmp, "fox", Path(__file__).parent)
        data = [24] + [v for mat in raw for row in mat for v in row] + PRIMES
        lines = check_output(
            [exe], input=" ".join(map(str, data)), text=True
        ).splitlines()

    def lift(i, a, p):
        u, v = vectors[2 * i : 2 * i + 2]
        return v if a == p else [h + a * k for h, k in zip(u, v)]

    drops = []
    bad = set()
    for line in lines:
        p, i, j, a, b, r = map(int, line.split())
        left, right = lift(i, a, p), lift(j, b, p)
        rank = f.rank(image(left) + image(right))
        drops.append([p, i, j, a, b, r, rank])
        bad.add((i, j, p))
    good = [
        [i, j, [p for p in PRIMES if (i, j, p) not in bad]]
        for j, i in combinations(range(24), 2)
    ]
    return dict(
        vectors=vectors,
        ranks=ranks,
        drops=drops,
        good=good,
        primes=PRIMES,
        tests=sum((p + 1) ** 2 for p in PRIMES) * len(good),
    )


def certify(left, right, sign, third):
    t, base, a, b = x.panel()
    i, j = left[0], right[0]
    cols = left[25:]
    assert 0 <= i < j <= D and len(set(cols)) == len(cols) == 14
    u = [p + q for p, q in zip(left[1:25], right[1:25], strict=True)]
    v = [q - p for p, q in zip(left[1:25], right[1:25], strict=True)]
    obs = base + [[p * (2 * D - i - j) + sign * q * (i + j) for p, q in zip(a, b)]]
    change = [(sign * q - p) * (j - i) for p, q in zip(a, b)]
    f0, J = x.forms(u, t)
    f2, H = x.forms(v, t)
    f1 = [x.dot(row, v) for row in J]
    j0 = [tuple(r[k] for r in J) for k in cols]
    j1 = [tuple(r[k] for r in H) for k in cols]
    mat = [[x.dot(r, c) for c in j0] for r in obs]
    den, inv = x.eliminate(mat, list(range(14)))
    edges = []
    # Number of signed monomials surviving in each quadratic restricted to L.
    quad = [
        sum(
            st + h - 1 in cols and st + 5 + index in cols
            for st in (0, 12)
            for h, index in ([(i, j)] if i == j else [(i, j), (j, i)])
        )
        for i, j in t
    ]
    for k, row in enumerate(inv):
        p = [x.dot(row, c) for c in zip(*obs)]
        q = [row[-1] * v0 for v0 in change]
        assert [x.dot(p, c) for c in j0] == [
            den * int(k == index) for index in range(14)
        ]
        beta = (
            abs(x.dot(p, f0))
            + abs(x.dot(p, f1) + x.dot(q, f0))
            + abs(x.dot(p, f2) + x.dot(q, f1))
            + abs(x.dot(q, f2))
        )
        lip = sum(
            abs(x.dot(p, c1) + x.dot(q, c0)) + abs(x.dot(q, c1))
            for c0, c1 in zip(j0, j1)
        )
        curv = sum((abs(v0) + abs(v1)) * m for v0, v1, m in zip(p, q, quad))
        edges.append((beta, lip, curv, 2 * D * abs(row[-1])))

    # Bound either the whole dual cube or the exact third direction by
    # contracting the observation first, before taking absolute values.
    def bounds(vec):
        def B(w):
            return sum(map(abs, w)) if vec is None else abs(x.dot(vec, w))

        return (
            B(f0) + B(f1) + B(f2),
            sum(B(c) for c in j0 + j1),
            sum(quad) if vec is None else x.dot(list(map(abs, vec)), quad),
        )

    norms = [bounds(None), bounds(third)]

    best = None
    rad = 1 + 2 * max(e[0] for e in edges) // den
    count = 0
    while True:
        valid = True
        for offset in range(8):
            r = rad * (8 + offset) // 8
            lo = [
                a - abs(b) - (r if k in cols else 0)
                for k, (a, b) in enumerate(zip(u, v))
            ]
            hi = [
                a + abs(b) + (r if k in cols else 0)
                for k, (a, b) in enumerate(zip(u, v))
            ]
            gap = lo[12] * lo[18] - hi[0] * hi[6]
            if min(lo) <= 0 or gap <= 0:
                valid = False
                break
            val = jac = None
            for b0, h0, k0, g0 in edges:
                fv = (den - h0 - k0 * r) * r - b0
                fj = den - h0 - 2 * k0 * r
                if fj <= 0:
                    valid = False
                    break
                if fv <= 0:
                    val = -1
                if g0:
                    v0 = (SCALE * fv - 1) // g0
                    w0 = (SCALE * fj - 1) // g0
                    val = v0 if val is None else min(val, v0)
                    jac = w0 if jac is None else min(jac, w0)
            if not valid:
                break
            if val <= 0:
                continue
            count += 1

            def limit(z, a, m):
                return min(val // (z + a * r + m * r * r), jac // (a + 2 * m * r))

            rates = [limit(*row) for row in norms]
            key = (min(5000 * rates[0], 14000 * rates[1]), rates[1], rates[0])
            if not best or key > best[0]:
                best = key, [i, j, *rates, r, min(lo), gap]
        if not valid:
            break
        rad *= 2
    assert best and best[0][0] > SCALE
    return best[1] + [count]


def paths():
    _, base, a, b = x.panel()
    third = f.clock_rows(6)[2][16]
    assert f.rank(base + [a, b, third]) == 16
    chains = []
    for sign, name in [(1, "fox_path.txt"), (-1, "fox_opposite.txt")]:
        points = [
            list(map(int, index.split()))
            for index in Path(x.__file__).with_name(name).read_text().splitlines()
        ]
        end = 0
        results = []
        for p, q in zip(points, points[1:]):
            assert p[0] == end
            if len(p) == 25:
                assert q[0] == p[0]
                continue
            results.append(certify(p, q, sign, third))
            end = q[0]
        assert end == D
        chains.append(
            dict(
                sign=sign,
                minima=[min(row[j] for row in results) for j in (2, 3)],
                intervals=results,
            )
        )
    return dict(scale=SCALE, third=third, chains=chains)


def run(times, inputs):
    result = {}
    for name, fn in [("projective", projective), ("tube", paths), ("seven", old.seven)]:
        start = perf_counter()
        result[name] = fn()
        times[name] = perf_counter() - start
    return result
