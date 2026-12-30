"""Exact dates, replacement charges and missing-address interventions."""

from collections import Counter
from itertools import product

from ..fiftysix.sharednodes import GROUPS
from ..fortyseven.common import past


def regret(walk, c):
    T = walk["traces"]

    # Fixed versus customer-activated. Every live slot was enumerated in
    # LVII; a two-client block never needs more than two such slots.
    def fees(B):
        L = [
            min(
                max(v[j] for j in B) + c * (len(slots) > 1)
                for s, slots, v, _ in walk["sets"]
                if s == i
            )
            for i in range(len(T))
        ]
        return [v - min(L) for v in L]

    return [[fees(B) for B in block] for block in GROUPS[1:3]]


def dated(T, x, y):
    # Publish a value on market x. If the market changes to y one
    # purchased position may change. Charge only on the changed history.
    rows = []
    for d in range(1, 1 + min(len(t[3]) for t in T)):

        def diff(i, j, d=d):
            return tuple(k for k in range(d) if T[i][3][k] != T[j][3][k])

        V = [(i, j, diff(i, j)) for i, j in product(range(len(T)), repeat=2)]
        base = min(max(x[i], y[j]) for i, j, k in V if not k)

        def events(u, v, V=V, base=base):
            pairs = sorted(
                {
                    (u[i], v[j])
                    for i, j, k in V
                    if len(k) == 1 and max(u[i], v[j]) < base
                }
            )
            hot = []
            for a, b in pairs:
                if not hot or b < hot[-1][1]:
                    hot.append((a, b))
            return hot

        # A revealed deletion at an adversarial address requires exact
        # change there. A single initial prefix must work before address
        # and market, previous customer may also remain.
        losses = []
        for i in range(len(T)):
            L = [[j for h, j, k in V if h == i and k == (slot,)] for slot in range(d)]
            if all(L):
                losses.append(
                    (
                        max(
                            [x[i], y[i]]
                            + [min(U[j] for j in g) for g in L for U in (x, y)]
                        ),
                        i,
                    )
                )
        rows.append((base, events(x, y), events(y, x), min(losses, default=None)))
    return rows


def run(times, inputs):
    hist = past(57, "calibrations_markets")["jets"]
    cases = past(56, "sharednodes")["walks"][:26]
    ans = []
    stats = Counter()
    for w, old in zip(cases, hist, strict=True):
        prices = []
        for c, _, control in old:
            b, a = regret(w, c)
            records = []
            for k, (x, y) in enumerate(zip(b, a, strict=True)):
                row = dated(w["traces"], x, y)
                assert [z[0] for z in row] == [
                    p[0] for p in control[k]["regret"][1 : 1 + len(row)]
                ]
                for d, (r, u, v, t) in enumerate(row, 1):
                    stats[c, k, d, bool(r), bool(u), bool(v), t is not None] += 1
                records.append(row)
            prices.append(records)
        ans.append(prices)
    return {
        "charges": [0, 1, 11, 12],
        "dated": ans,
        "counts": sorted([*key, n] for key, n in stats.items()),
    }
