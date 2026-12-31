"""Complete the last two products without relying on search order at the cap."""

from collections import Counter

from . import horizons_meta as base
from .horizons_subtract import visible


def run():
    t = 3
    leaves = (3,)
    prescriptions = [
        (a, 1, 1, 1, 1, 0, 0, 2 - a, 1, 2, 0, 2, 0, 1, 2) for a in range(2)
    ]
    gate = base.tests(t, leaves)
    ids = [
        k
        for k in base.old(58, "horizons")["pivots"][str(t)]["probes"]
        if k % 9 in (3, 4, 5)
    ]
    first = (4, 5, 32)
    assert set(first) <= set(ids)
    probes = {k: visible(t, leaves, k) for k in first}
    out = []
    for z in prescriptions:
        a, b = base.slack(t, leaves, z)
        dock = gate(z, a, b, gather=True)
        slots = dict(dock["candidates"])[9]
        count = sum(m.bit_count() for u, m in slots)
        dropped = Counter()
        good = []
        for u, w in slots:
            while w:
                bit = w & -w
                w ^= bit
                v = bit.bit_length() - 1
                for p in [*first, *(k for k in ids if k not in first)]:
                    if p not in probes:
                        probes[p] = visible(t, leaves, p)
                    price, charges, ok = probes[p]
                    if not ok(9, u, v):
                        dropped[p] += 1
                        break
                else:
                    good.append([u, v])
        for p, (price, charges, test) in probes.items():
            assert sum(x * y for x, y in zip(z, charges[1:], strict=True)) == price
        assert count == sum(dropped.values()) + len(good)
        out.append([z, count, sorted(dropped.items()), good])
    return out
