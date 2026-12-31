"""Common-tree prices on the full tariff region and collision coefficients."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyeight.choicesmark import activate
from ..fiftythree._serial import graph, paired
from ._jacobicones import check


@cache
def pairings(items):
    if not items:
        return ((),)
    h, *t = items
    return (
        *pairings(tuple(t)),
        *(((h, j), *r) for j in t for r in pairings(tuple(i for i in t if i != j))),
    )


def wick(n):
    labeled = tuple(range(n))
    refs = set(pairings(labeled))
    count = 0
    for m in range(1, n):
        for X in combinations(labeled, m):
            Y = tuple(i for i in labeled if i not in X)
            got = []
            for left, right in product(pairings(X), pairings(Y)):
                marked = {x for p in left + right for x in p}
                live = tuple(i for i in labeled if i not in marked)
                for cross in pairings(live):
                    if all((i in X) != (j in X) for i, j in cross):
                        got.append(tuple(sorted(left + right + cross)))
            assert len(got) == len(refs) and set(got) == refs
            count += 1
    return [n, len(refs), count]


def jets():
    # Coordinates are x=z1-z2, y=z2-z3. Read the one-current coefficient
    # at final position zero. Retain k up to 10 for margin on both sides.
    data = []
    for reverse in (False, True):
        f = Counter({(-2, 0): 1, (0, -2): 1})
        for j in range(11):
            a = (j, -j - 2)
            f[a[::-1] if reverse else a] += (-1) ** j * (j + 1)
        v = []
        for d in range(3):
            v.append(f[0, d - 2])
            if d == 2:
                core = sorted(
                    (k, c) for k, c in f.items() if c and max(map(abs, k)) <= 8
                )
            g = Counter()
            for (x, y), c in f.items():
                g[x + 1, y] += c
                g[x, y + 1] += c
            f = g
        data.append([v, core])
    assert [r[0] for r in data] == [[2, 2, 3], [1, 1, 3]]
    assert data[0][1] == data[1][1]
    gate = activate()
    price = []
    for t in range(3):
        value = [r[0][t] for r in data]
        early = gate["activated"][0] if value[0] != value[1] else gate["fixed"][0]
        price.append([t, value, early, gate["fixed"][0]])
    return {"expansions": data, "prices": price, "gate": gate}


def run(times, inputs):
    z = check()
    assert z["budget"] == z["flags"] == z["tail"] == "unsat"
    g = graph(3, True)
    cases = [(17, 0, 0, 0), (17, 0, 0, 5), (20, 10, 40, 28), (92, 73, 78, 0)]
    samples = [
        paired(g, P[:3], P[3], 1 if i < 3 else 3)[2] for i, P in enumerate(cases)
    ]
    assert samples[0] == [(110, 110)] and samples[1] == [
        (123, 128),
        (125, 125),
        (128, 120),
    ]
    assert samples[2] == [(157, 213), (160, 160), (185, 157)]
    assert samples[3][0][0] <= 404
    return {
        "cone": z,
        "prices": samples,
        "wick": [wick(n) for n in range(2, 7)],
        "jets": jets(),
    }
