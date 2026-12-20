"""A rational tube around both XXI paths plus a rectangular factor search."""

from itertools import product
from math import gcd
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twenty import fox as old
from ..twentyone import fox as x

f = x.f
D = x.D
SCALE = 10**22


def vectors():
    # A homogeneous factor is represented by its primitive nonnegative integer vector.
    right = [v for v in product(range(7), repeat=6) if gcd(*v) == 1]
    small = [
        v
        for v in product(range(11), repeat=6)
        if sum(a > 0 for a in v) <= 2 and gcd(*v) == 1
    ]
    dense = Random(22006).sample([v for v in right if max(v) == 6 and min(v) > 0], 1000)
    return small + dense, right


def pencil():
    left, right = vectors()
    t, base, _, _ = x.panel()
    data = [(len(left), len(right)), *base, *right, *left]
    with TemporaryDirectory(prefix="xxii-math-") as tmp:
        exe = f.build(tmp, "fox", Path(__file__).parent)
        out = check_output(
            [exe], input="".join(" ".join(map(str, v)) + "\n" for v in data), text=True
        )

    def evaluate(v):
        return [
            [
                sum(
                    c * (v[i - 1] * (j == k) + v[j - 1] * (i == k and i != j))
                    for (i, j), c in zip(t, row)
                )
                for k in range(1, 7)
            ]
            for row in base
        ]

    replay = []
    diagonal = set()
    for line in out.splitlines():
        i, j = map(int, line.split())
        a, b = left[i], right[j]
        if a == b:
            diagonal.add(a)
        else:
            replay.append(
                [a, b, f.rank([e + g for e, g in zip(evaluate(a), evaluate(b))])]
            )
    assert diagonal == set(left).intersection(right)
    n = len(diagonal)
    return dict(
        sparse=len(left) - 1000,
        dense=1000,
        right=len(right),
        diagonal=n,
        unordered=len(left) * len(right) - n * (n + 1) // 2,
        drops=replay,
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
    beta = lip = curv = 0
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
        beta = max(
            beta,
            abs(x.dot(p, f0))
            + abs(x.dot(p, f1) + x.dot(q, f0))
            + abs(x.dot(p, f2) + x.dot(q, f1))
            + abs(x.dot(q, f2)),
        )
        lip = max(
            lip,
            sum(
                abs(x.dot(p, c1) + x.dot(q, c0)) + abs(x.dot(q, c1))
                for c0, c1 in zip(j0, j1)
            ),
        )
        curv = max(curv, sum((abs(v0) + abs(v1)) * m for v0, v1, m in zip(p, q, quad)))
    amp = 2 * D * max(abs(row[-1]) for row in inv)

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
    # Report one common correction ball, including a simultaneous box in
    # the two added parameters by convexity after halving their limits.
    rad = 1 + 2 * beta // den
    best = None
    while lip + 2 * curv * rad < den:
        lo = [
            a - abs(b) - (rad if k in cols else 0) for k, (a, b) in enumerate(zip(u, v))
        ]
        hi = [
            a + abs(b) + (rad if k in cols else 0) for k, (a, b) in enumerate(zip(u, v))
        ]
        gap = lo[12] * lo[18] - hi[0] * hi[6]
        if min(lo) <= 0 or gap <= 0:
            break
        val = (den - lip - curv * rad) * rad - beta
        jac = den - lip - 2 * curv * rad

        def bound(z, index, m):
            return min(
                (SCALE * val - 1) // (amp * (z + index * rad + m * rad**2)),
                (SCALE * jac - 1) // (amp * (index + 2 * m * rad)),
            )

        radii = [bound(*norm) for norm in norms]
        if not best or radii[0] > best[2]:
            best = [i, j, *radii, rad, min(lo), gap]
        if not curv:
            break
        rad *= 2
    assert best and min(best[2:4]) > 0
    return best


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
    for name, fn in [("pencil", pencil), ("tube", paths), ("seven", old.seven)]:
        start = perf_counter()
        result[name] = fn()
        times[name] = perf_counter() - start
    return result
