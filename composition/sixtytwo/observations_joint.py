"""One compulsory job reprices its neighbours across sensors."""

import subprocess
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixtyone import observations_triangles as tri
from ..sixtyone.observations_clocks import trial
from ..sixtyone.observations_glue import PRICE, N, letters, proof, reconstruct, six
from ..sixtyone.observations_sales import expected, finite, offers, ordinary_bound, past
from ._write import emit


def half():
    p = proof()
    G = p["good"]
    C = p["aligned"]
    _r, d, b, *_ = PRICE.values()
    for m, *_, t, L in p["local"]:
        e = 18 * (m - 6) + 7 * (t - 2 * (m - 6))
        assert (L * G ** (m - 7)) ** 9 * 100**e > (C ** (m - 6)) ** 9 * 153**e
    floor = (b * d) ** 9
    assert (floor * G**2) ** 9 * 100**243 > C**27 * 153**243
    assert G**9 * 100**81 > C**9 * 153**81
    assert 9 ** (18 * 247) * G**241 * (C * 153) ** 6 > N ** (18 * 247) * 100**6
    # Enumerate roots of the three-dimensional excess incidence graph.
    U = [letters(o) for o in six()]
    W = [[letters(o) for _, o, *_ in chart] for chart in reconstruct()["seven"]]
    leaves = list(product(*W, U))
    X = Counter(t for cell in leaves for t in product(*cell))
    assert len(X) == 18**3 and len(leaves) == 294
    rows = []
    for q in range(3):
        R = Counter()
        for cell in leaves:
            for i in product(*(a for j, a in enumerate(cell) if j != q)):
                R[i] += 1
        assert len(R) == 18**2
        rows.append(sorted(Counter(R.values()).items()))
    return {
        "triple": rows,
        "offers": len(leaves),
        "census": sorted(Counter(X.values()).items()),
        "tax": [153, 100, 247],
    }


def triangle():
    old = past(61, "observations_triangles")
    keep = {
        j: result
        for j, (label, price, _, result) in enumerate(old["regular"])
        if price == 48 and result[3]
    }
    rows = []
    for j, (label, words, prices, extra) in enumerate(past(59, "nine")["other"]):
        assert old["regular"][j][:3] == [label, sum(prices), extra]
        if j in keep:
            rows.append(
                ([j, sum(prices), extra], tuple(map(tuple, words)), [(-1,) * 9])
            )
    assert len(rows) == len(keep) == 34
    # Two nested levels. Tighten second choice without revisiting earlier receipts.
    src = Path(tri.__file__).with_suffix(".cpp").read_text()
    assert src.count("P.test(price,49,d)") == 1
    src = src.replace("P.test(price,49,d)", "P.test(price,49,2*d)")
    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        subprocess.run(
            ["c++", "-x", "c++", "-std=c++20", "-O2", "-", "-o", exe],
            input=src,
            text=True,
            check=True,
        )
        records = subprocess.check_output(
            [exe], text=True, input=tri.inputs(rows)
        ).splitlines()
    data = []
    for ((label, _, _), _, _), row in zip(rows, records, strict=True):
        s, a, b, c, *z = map(int, row.split())
        assert s == 1 and a + b + c == 9
        data.append([label, keep[label][3], c, z[-1], z[:-1] if c else []])
    return {
        "controls": tri.replay(),
        "receipts": data,
        "rejected": sum(v[2] == 0 for v in data),
    }


def masks():
    savings = []
    count = 0
    for name, _, group in past(60, "observations_clocks")["records"]:
        for pos, obj in enumerate(group):
            count += 1
            for b, a, blind, blocks in trial(obj):
                late = []
                for g, _, C in blocks:
                    n = g.bit_count()
                    x, y = map(len, C)
                    assert max(x, y) <= b and n <= x * y
                    late.append([n, x, y, max(x, y) ** 2, n * max(x, y), n * n])
                savings.append([name, pos, b, a, blind, late])
    assert count == 148 and len(savings) == 8
    return savings


def quotas():
    data = past(54, "offers")
    D = [[2 * x for x in row] for row in data["early"]]
    rows = []
    for q, w in [(24, 13), (13, 24)]:
        L = [[[4 * x for x in row] for row in K] for K in data["late"]]
        L[1][4][5] = q
        L[0][5][4] = w
        K = offers(D, L, 2, True)
        assert K == [[(0, q)], [(w, 0)]]
        Y = finite(K, 115)
        for H in (0, 2):
            T = finite(offers(D, L, 5, not H), 115)
            first = None
            checks = []
            for n, G in enumerate(T, 1):
                W = Y[n - 1][-1][0]
                assert W == n // 2 * 37 + (n % 2) * q
                for l, (v, t) in enumerate(G):
                    a = min(i * n + j * l for i, j in expected(36, 32, H))
                    if (a - 37 * n) * (v - W) < 0 and first is None:
                        first = [n, l, a, 37 * n, v, W]
                    goal = 37 * n + 1 if not H else 11 * n + 1
                    if n % 2 and goal == (76 if not H else 24) * l:
                        assert (v, t) == ordinary_bound(n, l, 36, H)
                        assert a > 37 * n and (v < W) == (q == 24)
                        checks.append([n, l, a, 37 * n, v, W])
            rows.append([q, w, H, first, checks])
    return rows


def run():
    return {
        "planes": half(),
        "assignments": triangle(),
        "loss": masks(),
        "finite": quotas(),
    }


if __name__ == "__main__":
    emit(run)
