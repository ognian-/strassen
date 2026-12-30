"""Offline sensor cross-checks and paid retention of an earlier action."""

from collections import Counter
from itertools import combinations, permutations

import sympy as sp

from ..fiftysix.paidread import coefficient
from ..fortyseven.common import past


def continuity():
    # Normalized three-axis determinant derivative and two-site quotient check.
    x, y, z = sp.symbols("x y z", positive=True)
    F = 1 - x * x - y * y - z * z + 2 * x * y * z
    deriv = -2 * F - sum(sp.diff(F, t) * (1 - t**2) / (2 * t) for t in (x, y, z))
    assert sp.factor(deriv - (1 - y * z / x) * (1 - x * z / y) * (1 - x * y / z)) == 0
    return str(sp.factor(deriv))


def forest():
    def p(S):
        return L * D.extract(S, S).det()

    # A centered star realizes the equal-correlation ambiguity with a
    # swapped outsider. All comparisons are of raw numbers.
    data = []
    for blocks in (
        ((0, 1, 2, 3, 4), (5,)),
        ((0, 1, 2), (3, 4, 5)),
        ((0, 1, 2, 3), (4, 5)),
    ):
        C = sp.eye(6)
        for group in blocks:
            for i, j in combinations(group, 2):
                C[i, j] = C[j, i] = (
                    sp.Rational(1, 4) if i == group[0] else sp.Rational(1, 16)
                )
        D = C + sp.eye(6)
        inv = C.inv()
        assert sum(bool(inv[i, j]) for i, j in combinations(range(6), 2)) == 4
        L = sp.Rational(7, 3)
        y = [p([i]) for i in range(6)]
        cov = []
        for i, j, k in combinations(range(6), 3):
            ratios = [
                p([i, j]) / y[i] / y[j],
                p([i, k]) / y[i] / y[k],
                p([j, k]) / y[j] / y[k],
            ]
            r = [sp.sqrt(1 - L * t) for t in ratios]
            x, y0, z = r
            assert (
                sp.simplify(
                    y[i]
                    * y[j]
                    * y[k]
                    * (1 - x * x - y0 * y0 - z * z + 2 * x * y0 * z)
                    / L**2
                    - p([i, j, k])
                )
                == 0
            )
            cov.append(sum(bool(t) for t in r))
        for i in range(6):
            assert y[i] == L * max(p([i, j]) / y[j] for j in range(6) if i != j)
        data.append([blocks, dict(sorted(Counter(cov).items()))])
    # Make the hub and outsider interchangeable on the raw pair panel.
    C = sp.eye(6)
    for i, j in combinations(range(5), 2):
        C[i, j] = C[j, i] = sp.Rational(1, 4) if i == 0 else sp.Rational(1, 16)
    C[5, 5] = sp.Rational(31, 32)
    D = C + sp.eye(6)

    def swap(i):
        return 5 - i if i in (0, 5) else i

    changes = [
        [s for s in combinations(range(6), k) if p(s) != p(list(map(swap, s)))]
        for k in (1, 2, 4)
    ]
    assert list(map(len, changes)) == [2, 0, 8]
    return {"factor": continuity(), "blocks": data, "swap": changes}


def controller():
    # Hamming error on an earlier decision as measured by actual script bills.
    tbl = past(56, "paidread")["tables"]
    records = []
    for title, (pair, axes, prices, delta, k, rows) in tbl.items():
        assert coefficient(delta) == k
        for trigger in (31, 1):
            # Triggering on a weight-one input forces retention of the list.
            allrows = []
            for g in (0, 1):
                for block in prices:
                    for mask in range(32):
                        allrows.append(
                            35
                            + mask.bit_count()
                            + block[(1 + int(mask == trigger)) * g]
                        )
            assert coefficient(allrows) == k
            if trigger == 31:
                assert allrows == rows
            # Reconstruct the one-bit interface at every prefix by distinct
            # future effects. Subtract the already paid base first.
            widths = []
            for n in range(1, 6):
                tails = [
                    tuple(
                        allrows[i :: 1 << n][j] - i.bit_count()
                        for j in range(1 << (8 - n))
                    )
                    for i in range(1 << n)
                ]
                widths.append(len(set(tails)))
            assert widths == [2] * 5
            records.append(
                [title, trigger, pair, axes, k, delta, widths, max(map(abs, delta))]
            )
    directed = []
    # Number of exact selector bits crossing a cut for an ordered Jones face.
    for order in permutations(range(3)):
        for mask in (4, 5, 7):
            for cut in (1, 2):
                prefix = sum(1 << i for i in order[:cut])
                needed = bool(prefix & mask)
                # Compare common continuations amongst all feasible truth tables.
                values = []
                for U in range(256):
                    if any(
                        (U >> i & 1) != int(i & mask == mask)
                        for i in range(8)
                        if i | (mask) == 7
                    ):
                        continue
                    v = {
                        tuple(U >> (i | j) & 1 for j in range(8) if not j & prefix)
                        for i in range(8)
                        if not i & ~prefix
                    }
                    values.append(len(v))
                assert min(values) == 1 + needed
                directed.append([order, mask, cut, min(values)])
    return {"bills": records, "ordered": directed}
