"""Path projections, price jumps and an exact three-way address experiment."""

import json
from collections import Counter
from itertools import combinations
from math import lcm

from .niven import ROOT, cyclo, divmod_monic, primitive, replay, square, stab, units
from .niven_path import action
from .niven_repair import smith


def rows(h, r):
    out = []
    for j in range(1, r * h):
        block, i = divmod(j, h)
        out.append(
            [
                0 if not i else -int(k == h - i) if block % 2 else int(k == i)
                for k in range(1, h)
            ]
        )
    return out


def mult(U, V):
    # Signed incidence rows have at most two nonzero entries in these tests.
    return [
        [
            sum(a * b for a, b in zip(u, v, strict=True) if a)
            for v in zip(*V, strict=True)
        ]
        for u in U
    ]


def fold(h, r):
    M = rows(h, r)
    G = mult(list(zip(*M, strict=True)), M)
    assert G == [[r * int(i == j) for i in range(1, h)] for j in range(1, h)]
    I = rows(h, 1)
    assert action(M) == mult(M, action(I))
    assert M[: h - 1] == I
    if h == 3:
        line = [[sum(w)] for w in M]
        assert action(line) == line and sum(t[0] ** 2 for t in line) == 2 * r
    if r in (1, 2, 3, 4):
        for s in (2, 3):
            assert mult(rows(h * r, s), M) == rows(h, r * s)
    # Differences between a vertex of the next copy oriented back to
    # the initial arm and the initial vertex, together with the zero seams.
    if r * h <= 36:
        columns = list(zip(*M, strict=True))
        for i, u in enumerate(M[h - 1 :], h - 1):
            w = [0] * len(M)
            w[i] = 1
            w[: h - 1] = [-x for x in u]
            columns.append(w)
        if r > 1:
            assert not any(
                map(
                    any,
                    mult(columns[: h - 1], list(zip(*columns[h - 1 :], strict=True))),
                )
            )
        assert smith(columns) == [1] * (h * (r - 1)) + [r] * (h - 1)
    return r * h <= 36


def heights(n, price):
    states = Counter({(0, 0): 1})
    for i in range(2 * n):
        new = Counter()
        for (u, H), c in states.items():
            for v in (u - 1, u + 1):
                if 0 <= v <= 2 * n - 1 - i:
                    new[v, max(v, H)] += c
        states = new
    ct = Counter()
    for (u, H), c in states.items():
        if H >= 2:
            ct[str(price[(H + 1) // 3])] += c
    return dict(ct)


def checks():
    orders = {}
    d = 2
    for r in range(1, 49):
        cost = lcm(d, 2 * r)
        if r > 1:
            a, b = divmod_monic(cyclo(6 * r), cyclo(6))[1]
            assert a * a + a * b + b * b == (cost // d) ** 2
        orders[r] = d = cost
    old = json.loads((ROOT / "artifacts/campaign26/knots.json").read_text())["heights"]
    for row in old:
        assert heights(row["n"], orders) == row["factors"]
    return {
        "changes": [[r, p] for r, p in orders.items() if r == 1 or orders[r - 1] != p],
        "checked": [x["n"] for x in old],
    }


def triangle():
    U = units(24)

    def bits(n):
        X = primitive(24, square(n))
        # Nonzero ratios below one at the principal point, by the sine lemma.
        # Both cosets have the same size, with norm one verified independently.
        small = stab(X)
        assert len(small) == 4
        high = tuple(int(a not in small) for a in U)
        vals = [tuple(X[a * j % 24] for j in range(24)) for a in U]
        assert len(set(vals)) == 2
        return high

    x, y, z = map(bits, (15, 33, 55))
    flip = tuple(z[U.index(5 * u % 24)] for u in U)
    assert flip == tuple(1 - t for t in z)
    records = []
    for k, W in enumerate((z, flip)):
        full = list(zip(x, y, W, strict=True))
        assert all(sum(v) % 2 == k for v in full)
        for i, j in combinations(range(3), 2):
            assert sorted(Counter((a[i], a[j]) for a in full).values()) == [2] * 4
        records.append([list(v) for v in full[:4]])
    new = (47, 53, 59, 61, 67, 71)
    table = [primitive(24, square(p * q)) for p, q in combinations(new, 2)]
    common = set(U)
    for X in table:
        common.intersection_update(stab(X))
    return {
        "points": U[:4],
        "observations": records,
        "reserved_stabilizer": sorted(common),
        "reserved_degrees": [
            [p, q, len(U) // len(stab(X))]
            for (p, q), X in zip(combinations(new, 2), table, strict=True)
        ],
    }


def transfer(samples):
    masks = [sum(1 << i for i in triple) for triple in combinations(range(6), 3)]
    pure = [
        {sum(1 << (2 * i + b) for i, b in enumerate(triple)) for triple in T}
        for T in samples
    ]
    group = set.union(*pure)
    assert len(group) == 8
    Z = {m: int(m in pure[0]) - int(m in pure[1]) for m in masks}
    law = [[4 - 3 * abs(Z[m]) + 6 * int(m in S) for m in masks] for S in pure]
    assert all(sum(x) == 80 for x in law)
    assert all(law[j] == [4 + (-1) ** j * 3 * Z[m] for m in masks] for j in (0, 1))
    # One positive representative per six-step parity word in chronological order.
    offsets = {}
    for start in range(1, 65):
        x = start
        code = 0
        for j in range(6):
            if x % 2:
                code |= 1 << j
                x = (3 * x + 1) // 2
            else:
                x //= 2
        if code.bit_count() == 3:
            assert code not in offsets
            offsets[code] = 64 * x - 27 * start
    assert set(offsets) == set(masks)
    rows = []
    for order in ("012345", "012435"):
        trials = []
        for i in range(6):
            seq = list(map(int, order[i:] + order[:i]))

            def cost(m, seq=seq):
                return offsets[sum(((m >> k) & 1) << i for i, k in enumerate(seq))]

            short = [sum(cost(m) for m in S) for S in pure]
            full = [
                sum(t * cost(m) for m, t in zip(masks, P, strict=True)) for P in law
            ]
            assert full[0] - full[1] == 6 * (short[0] - short[1])
            trials.append([*short, *full])
        rows.append(trials)
    assert [[v[0] - v[1] for v in group] for group in rows] == [
        [0] * 6,
        [0, 16, 0, 0, -16, 0],
    ]
    return {"masks": masks, "priors": law, "offsets": rows}


def run():
    proof = triangle()
    folds = [fold(h, r) for h in range(2, 11) for r in range(1, 13)]
    return {
        "cases": len(folds),
        "direct_smith": sum(folds),
        "heights": checks(),
        "triangle": proof,
        "transfer": transfer(proof["observations"]),
    }


if __name__ == "__main__":
    replay("niven_folds", run)
