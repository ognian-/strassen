"""Simultaneous 285 and 286 window lengths before fixing the three paths."""

import json
from argparse import ArgumentParser
from collections import Counter
from itertools import accumulate, product
from pathlib import Path

from ..fiftyseven.rightsets import read
from ..fiftysix.tailguard import palettes


def family(b, regions=None):
    individual = Counter()
    joint = Counter()
    table = Counter()
    summary = Counter()
    for d, s in palettes(b):
        summary["palettes"] += 1
        g, e, c = (
            [i for i, t in enumerate(d, 1) if t in w] for w in [(1, 2), (1,), (2,)]
        )
        lengths = len(c) + 2
        if d[0]:
            # Only a single palette has gap one in a path, as an endpoint.
            assert b == 1 and d[0] == 1 and sum(g) > 286
            summary["one"] += 1
        lo = list(accumulate(s, initial=0))
        hi = list(accumulate(reversed(s), initial=0))
        two = sum(g[:2]), sum(g[-2:])
        cut = (
            min(i + j for i in e for j in g if i != j),
            max(i + j for i in e for j in g if i != j),
        )

        def offered(t, pair, lo=lo, hi=hi, lengths=lengths):
            return [
                n
                for n in range(2, lengths + 1)
                if lo[n - 1] + pair[0] <= 2 * t <= hi[n - 1] + pair[1]
            ]

        X, Y = offered(285, cut), offered(286, two)
        assert set(X) <= {12, 13, 14} and set(Y) <= {11, 12, 13, 14}
        individual[tuple(X), tuple(Y)] += 1
        for a, t in product(X, Y):
            for o in range(max(1, a + t - lengths), min(a, t)):
                h = a + t - o
                i, j = a - o, t - o
                summary["overlapping"] += 1
                table[a, t, 0] += 1
                # P (prefix-only) and Q (second-only) have totals differing by one.
                pm, pM = (
                    (2 * e[0], 2 * e[-1])
                    if i == 1
                    else (e[0] + c[0] + lo[i - 1], e[-1] + c[-1] + hi[i - 1])
                )
                qm, qM = (
                    (2 * g[0], 2 * g[-1])
                    if j == 1
                    else (two[0] + lo[j - 1], two[1] + hi[j - 1])
                )
                if max(pm + 2, qm) > min(pM + 2, qM):
                    continue
                summary["difference"] += 1
                table[a, t, 1] += 1
                # Sum of the two equations. The overlap edges count twice.
                x, X0 = (2 * c[0], 2 * c[-1]) if o == 1 else (sum(c[:2]), sum(c[-2:]))
                union = (
                    lo[h - 1] + lo[o - 1] + cut[0] + x,
                    hi[h - 1] + hi[o - 1] + cut[1] + X0,
                )
                if not union[0] <= 1142 <= union[1]:
                    continue
                summary["price"] += 1
                table[a, t, 2] += 1
                # Total of the whole union equals 286 plus sum(P) and
                # equals 285 plus sum(Q), with an exposed end.
                w, W = lo[h - 1] + cut[0], hi[h - 1] + cut[1]
                if max(w, 572 + pm, 570 + qm) > min(W, 572 + pM, 570 + qM):
                    continue
                summary["joint"] += 1
                table[a, t, 3] += 1
                joint[a, t, o] += 1
                if regions is not None:
                    regions[a, t, o].add(summary["palettes"] - 1)
    return {
        "paths": b,
        "count": summary,
        "single": [[a, t, n] for (a, t), n in sorted(individual.items())],
        "stages": [
            [a, t, *[table[a, t, j] for j in range(4)]]
            for a in range(12, 15)
            for t in range(11, 15)
        ],
        "joint": [[*k, n] for k, n in sorted(joint.items())],
    }


def run():
    data = [family(b) for b in (1, 2, 3)]
    old = read("tailguard", 56)["test"]
    assert [a["count"]["palettes"] for a in data] == [z["pairs"] for z in old]
    return data


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True)
    a = p.parse_args()
    Path(a.out).write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
