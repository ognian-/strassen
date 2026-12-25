"""A public patch order with one optional orientation bit."""

import json
from collections import Counter

from .rdic import SPECIAL


def verify(case):
    s, _n, _w, _b, _cuts, key, hist, tied = case
    assert key == [0, 0, -4, 1]
    assert [[v, k] for v, k in hist if v < 0] == [
        list(r) for r in sorted(Counter(a[3] for a in tied).items())
    ]
    assert all(t[-1] >= 434 for t in tied)
    tag = int(s == [11319])
    first = sorted(range(len(tied)), key=lambda i: -tied[i][1])
    ids = [t[0] for t in tied]

    # The first/last positions in each copy of the large destination are
    # local singleton patches on rows 0 and 1, respectively.
    def price(i):
        _, _, p, _v, t = tied[i]
        return (int(t > 436), p[0][0], -i if tag else i)

    ranking = sorted(first, key=price)
    miss = []
    orient = []
    for mask in range(1 << len(tied)):

        def choose(order, mask=mask):
            return next((i for i in order if not mask >> i & 1), None)

        def delta(i):
            return 0 if i is None else tied[i][3]

        best = min([0] + [tied[i][3] for i in first if not mask >> i & 1])
        assert delta(choose(ranking)) == best
        if delta(choose(sorted(first, key=lambda i: (price(i)[:2], i)))) != best:
            orient.append(mask)
        if delta(choose(first)) != best:
            miss.append(mask)
    return [s, tag, [ids[i] for i in ranking], len(tied), miss, orient]


def run(times, inputs):
    def get(label):
        return json.loads((inputs / (label + ".json")).read_text())

    data = get("sourcegroups")
    pieces = data["groups"]
    costs = get("pairpatch")
    C = get("pairfloor")
    verified = []
    for G in pieces:
        if tuple(G["group"]) == SPECIAL:
            for case, (s, n, b, d) in zip(G["cases"], costs, strict=True):
                assert [case[0], case[4][0], case[3]] == [s, n, b]
                assert d["spectrum"][0][0] == -3 - int(bool(set(s) & {10854, 11319}))
                verified.append(verify(case))
        else:
            assert all(
                (row[5] is None or row[5] > [0, 0, -4, 1]) and row[6][0][0] >= 0
                for row in G["cases"]
            )
            counts, winners = next((x, y) for g, x, y in C if g == G["group"])
            assert not winners and sum(t for k, t in counts) == sum(
                h[4][0] * (h[4][0] - 1) // 2 for h in G["cases"]
            )
    # All effects are local even where the prefix ordering interleaves.
    position = sum(max(h[4][2] for h in G["cases"]) for G in pieces)
    assert position <= 64
    ranges = []
    for j in range(4):
        groups = [[h[j + 1] if j < 3 else h[4][0] for h in G["cases"]] for G in pieces]
        ranges.append([sum(map(min, groups)), sum(map(max, groups))])
    return {
        "local_cases": sum(len(G["cases"]) for G in pieces),
        "ranges": ranges,
        "last": position,
        "rankings": verified,
        "number_of_tables": 1 << data["total"],
        "per_pattern": 1 << (data["total"] - 3),
        "historical_failure": [
            [s, any(x.bit_count() == 1 for x in fail)]
            for s, b, order, n, fail, o in verified
        ],
    }
