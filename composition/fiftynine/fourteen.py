"""Replace five reserve bins by four. Pay only the residual pairs from the first ten."""

import json
from itertools import combinations
from math import comb

from ._binprices import Instrument
from ._binsecond import prices, relations

REQUIRES = ("binboth",)


def pairs(X, p):
    groups = {}
    bad = set()
    for i, x in enumerate(X):
        row = [int(v % p) for v in x]
        a = next((v for v in row if v), None)
        if a is None:
            bad.update((min(i, j), max(i, j)) for j in range(len(X)) if j != i)
        else:
            c = pow(a, -1, p)
            t = tuple((u * c) % p for u in row)
            groups.setdefault(t, []).append(i)
    for k in groups.values():
        bad.update(combinations(k, 2))
    return bad


def run(times, inputs):
    panel = json.loads((inputs / "binboth.json").read_text())[-1]["certified"]
    assert not panel["unrepaired"]
    cost = sum(v for k, v, w in panel["costs"] if k <= 10)
    B = Instrument(8)
    kits = panel["chosen"][:10] + [1509, 1512, 1651, 1511]
    assert len(set(kits)) == 14 and set(kits).isdisjoint(B.physical)
    X = relations(B, kits)
    Y = [x[:12] for x in X]
    total = comb(len(X), 2) - cost
    bad = set()
    count = []
    for p in (
        2,
        3,
        5,
        7,
        11,
        13,
        17,
        19,
        23,
        29,
        31,
        37,
        41,
        43,
        47,
        53,
        59,
        61,
        67,
        71,
        73,
        79,
        83,
        89,
        97,
    ):
        S = pairs(Y, p)
        count.append([p, len(S), len(S - bad)])
        bad |= S
        if len(bad) == total:
            break
    assert len(bad) == total, (len(bad), total, count)
    cases = []
    for i, j in sorted(bad):
        _, gap = prices([Y[i], Y[j]])
        assert len(gap) == 1
        spec, failed = prices([X[i], X[j]])
        assert not failed, (i, j, failed)
        assert spec[0][0] > 10
        cases.append([i, j, gap[0][-1], spec[0][0]])
    return {"size": B.n, "old": cost, "new": kits, "primes": count, "residual": cases}
