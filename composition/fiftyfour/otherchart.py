"""Spend the first signs on one macro shape and apply them to the other."""

from collections import Counter

from ._angles import KEY
from ._signs import observations


def run(times, inputs):
    Z = {j: T for g, j, T in observations(inputs) if g == "ordered"}
    summary = []
    paired = Counter()
    target = Counter()
    allrows = []
    for j in range(242, 306, 2):
        X, Y = [], []
        for a, b in zip(Z[j], Z[j + 1], strict=True):
            assert a[0] == b[0] and a[2:4] == b[2:4] and a[1] != b[1]
            k, t = a[2:4]
            paired[a[4], b[4]] += 1
            if (k, t) == (KEY, 3):
                X.append(a[4])
                Y.append(b[4])
                target[a[4], b[4]] += 1
        allrows.append([j, X, Y])
    for r in (1, 2, 3):
        for direction in (0, 1):
            C = Counter()
            for j, *sides in allrows:
                X, Y = sides[direction], sides[1 - direction]
                h = min(len(X), r)
                flip = 2 * X[:h].count(-1) > h
                C["flips"] += flip
                C["signs"] += h
                C["source_read"] += 2 * 14
                C["dest_read"] += 2 * 14
                for name, T in (
                    ("transfer", Y),
                    ("disjoint", Y[h:]),
                    ("within", X[h:]),
                ):
                    gain = 10 * (T.count(-1) - T.count(1)) * flip
                    # Against an already paid purchase on the destination.
                    C[name] += gain - 5 * h - 2 * 14
                    C[name + "_gross"] += gain
                    C[name + "_tails"] += len(T)
                    C[name + "_wins"] += gain > 5 * h + 2 * 14
            summary.append([r, direction, dict(C)])
    return {
        "all": sorted(paired.items()),
        "key": sorted(target.items()),
        "bills": summary,
        "signs": allrows,
    }
