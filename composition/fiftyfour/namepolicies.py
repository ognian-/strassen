"""Minimum advice for attaining the best original naming on each tuple."""

from itertools import combinations

import numpy as np

from ..fiftythree._forests import axes, expand, leaves, unrank
from ..fiftythree.forests import cherry
from ..fortyseven.common import get
from ._reassoc import census, replay
from .common import old


def subsets(t):
    if len(t) == 1:
        return set()
    return {leaves(t)} | subsets(t[0]) | subsets(t[1])


def readings(k, cost):
    chart = np.array([unrank(int(i)) for i in k])
    assert all(cherry(axes()[0][j]) for j in chart[:, 0])
    pairs = list(combinations(range(len(cost)), 2))
    one = []
    values = []
    for i, A in enumerate(axes()):
        slot = chart[:, i]
        groups = np.array([cost[:, slot == j].sum(1) for j in np.unique(slot)])
        optimum = min(
            (int(np.minimum(groups[:, a], groups[:, b]).sum()), a, b) for a, b in pairs
        )
        values.append([i, int(groups.min(1).sum()), *optimum])
        family = [subsets(t) for t in A]
        for S in sorted(set.union(*family)):
            if len(S) == len(leaves(A[0])):
                continue
            yes = np.asarray([S in b for b in family])[slot]
            a, b = (cost[:, m].sum(1) for m in (yes, ~yes))
            one.append(
                [
                    i,
                    list(S),
                    int(yes.sum()),
                    int(a.min() + b.min()),
                    np.flatnonzero(a == 0).tolist(),
                    np.flatnonzero(b == 0).tolist(),
                ]
            )
    good = [r for r in one if not r[3]]
    assert len(good) == 1 and good[0][:2] == [0, [37, 41, 64]]
    return values, one, good[0]


def grammar(V):
    keys = np.asarray(V)
    k, lo, hi, totals, identity = keys.T
    data = replay("namepolicies", "".join(f"{i} {a}\n" for i, a in keys[:, :2]))
    slot, roots = data[:2]
    separator = data.index([0])
    rules = data[2:separator]
    # The uncompressed DP would permit nesting. Verify the observed reduction.
    assert roots == list(range(100, 115)) and len(rules) == 15
    assert all(0 <= j <= 4 for r in rules for j in r[1::2])
    opts = np.asarray(data[separator + 1 :])
    n = opts[:, 0]
    Q = opts[:, 11:]
    A = Q[:, slot]
    w = np.bincount(slot)
    assert n.sum() == 3628800
    assert np.array_equal(A.min(0), np.zeros(len(k))) and np.array_equal(
        A.max(0), hi - lo
    )
    assert np.array_equal(n @ A, totals - lo * n.sum())
    assert np.array_equal(
        np.array([r[r[::2].index(min(r[::2])) * 2 + 1] for r in rules])[slot],
        identity - lo,
    )
    # Verify a physical representative of every observed cost vector.
    mobile = [50, 51, 52, 54, 56, 57, 58, 60, 62, 63]
    named = []
    for row in opts:
        p = dict(zip(mobile, map(int, row[1:11]), strict=True))
        assert sorted(p.values()) == mobile
        named.append([p.get(i, i) for i in range(50, 67)])
        for r, v in zip(rules, row[11:], strict=True):
            i = min(range(0, len(r), 2), key=lambda j, r=r, p=p: p.get(r[j], r[j]))
            assert r[i + 1] == v
    best = Q @ w
    maximum = Q.max(1)
    pairs = [
        (i, j)
        for i, j in combinations(range(len(Q)), 2)
        if not np.minimum(Q[i], Q[j]).any()
    ]
    full, one, t = readings(k, A)
    assert 48 in t[4] and 16 in t[5]
    assert sum(a != b for a, b in zip(named[16], named[48], strict=True)) == 2
    table = {
        "filters": full,
        "subsets": one,
        "rules": rules,
        "counts": w.tolist(),
        "assignment": slot,
        "profiles": opts.tolist(),
        "best": [
            int(best.min()),
            int(n[best == best.min()].sum()),
            int(maximum.min()),
            int(n[maximum == maximum.min()].sum()),
        ],
        "pairs": len(pairs),
        "cheapest": int((w * Q[16]).sum()),
        "first": named[16],
        "second": named[48],
    }
    return table


def run(times, inputs):
    z = get("allnames", inputs)
    out = grammar(z["varying"])
    p = expand(old("forests")["index"]).min(1)
    k = np.flatnonzero(p)
    inside = np.array([(37, 41, 64) in subsets(t) for t in axes()[0]])[
        k // (3 * 105 * 3 * 15)
    ]
    paired = np.array(list(map(cherry, axes()[0])))[k // (3 * 105 * 3 * 15)]
    bit = paired & inside
    names = [out["first"], out["second"]]
    header = "2\n" + "".join(" ".join(map(str, a)) + "\n" for a in names)
    d = census("renamed", k, header, 53, workers=4)[:, 1:].reshape(-1, 2, 26)
    assert (d[:, :, 2] == 48).all()
    active = d[np.arange(len(k)), bit.astype(int)]
    groups = [*d.transpose(1, 0, 2), active]
    out["switches"] = [int(paired.sum()), int(bit.sum())]
    out["physical"] = []
    for r in groups:
        base = r[:, 10:14]
        improved = np.where((r[:, 6] <= 2048)[:, None], r[:, 14:18], base)
        out["physical"].append(
            [
                int(r[:, 0].sum()),
                int(np.minimum(r[:, 6], 2048).sum()),
                base.sum(0).tolist(),
                improved.sum(0).tolist(),
                int((improved[:, :2].sum(1) == p[k]).sum()),
            ]
        )
    minimum = z["best_and_worst"][0]
    assert sum(out["physical"][2][2][:2]) == minimum
    assert all(sum(b[2][:2]) == minimum + out["best"][0] for b in out["physical"][:2])
    return out
