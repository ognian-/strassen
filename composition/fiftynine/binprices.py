"""Whole population and physical recovery at every unobstructed single loss."""

from collections import Counter

from ._binpeak import profile, relation
from ._binprices import Instrument, old


def collect(B):
    rows = []
    for i, g in enumerate(B.index):
        if g != 1:
            continue
        row = profile(B, i)
        K, _P, V, _c, _h = relation(B, i)
        v = [int(k == i) - b for k, b in enumerate(V)]
        peak, cost, _, support, word = old.reduce_bill(v, K)
        assert word[i] == 0
        prior = next((x for x in B.before["charged"] if x[0] == i), None)
        if prior:
            assert [peak, cost, support] == [prior[k] for k in (3, 4, 6)]
        rows.append(row + [peak, cost, support])
    wins = [min((r[k], r[0]) for r in rows)[1] for k in [1, 2, 3, 11, 12, 13]]
    return {
        "n": B.n,
        "best": wins,
        "pivot": B.z,
        "old_client": B.before["target"],
        "physical": B.physical,
        "maxima": sorted(Counter(r[4] for r in rows).items()),
        "active": sorted(Counter(r[5] for r in rows).items()),
        "prices": rows,
    }


def run(times=None, inputs=None):
    return [collect(Instrument(p)) for p in (6, 7, 8)]
