"""Charge for each gate, freeze on whole earlier groups, report signed losses."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product

from .common import get, past


def incidence():
    get_quotes = get("quotes")
    # Physical bit reads of the two named arrival vectors and the price coordinates.
    data = []
    for j, (i, A, B, r, *_) in enumerate(past(35, "quotes")):
        for f, h in product(range(4), repeat=2):
            _, _, _, _, old, new, _ = get_quotes[j * 16 + 4 * f + h]
            data.append(
                [
                    i,
                    [
                        r,
                        f,
                        h,
                        max(A),
                        max(B),
                        sum(A),
                        sum(B),
                        sum(x != y for x, y in zip(A, B)),
                    ],
                    old - new,
                ]
            )
    out = []
    for held in sorted({i for i, *_ in data}):
        train = [(v, d) for i, v, d in data if i != held]
        test = [(v, d) for i, v, d in data if i == held]

        def score(rows, j, k, inv):
            tp = fp = fn = gain = 0
            for v, d in rows:
                if (v[j] <= k) ^ inv:
                    tp += bool(d)
                    fp += not d
                    gain += d
                else:
                    fn += bool(d)
            return [fp + fn, fp, fn, tp, gain - len(rows)]

        _, j, k, inv = min(
            (score(train, j, k, s)[0], j, k, s)
            for j in range(8)
            for k in {-1, *(v[j] for v, d in train)}
            for s in (False, True)
        )
        out.append(
            [
                held,
                j,
                k,
                inv,
                score(train, j, k, inv),
                score(test, j, k, inv),
                sum(d for v, d in test),
            ]
        )
    return out


def packing():
    cases = [row for panel in past(41, "packing") for row in panel]
    train = [q for q in cases if q[0] < 1000]

    def feature(t):
        return t[0].bit_count(), t[1].bit_length()

    hist = defaultdict(list)
    for k, i, g, *_ in train:
        for t in g:
            hist[feature(t)].append(t[3])

    def pred(t):
        h = hist.get(feature(t), [1])
        return F(sum(h), len(h))

    result = []
    for tick in (1, 16, 128, 1024):

        def play(rows, cap):
            bill = direct = tests = work = 0
            for k, i, g, _, _, _, terminal, _ in rows:
                direct += tick * (1 + terminal)
                for t in sorted(g, key=pred):
                    if pred(t) > cap:
                        bill += tick * (1 + terminal)
                        break
                    tests += 1
                    bill += t[3]
                    work += t[3]
                    if t[2] is not None:
                        bill += tick * t[2]
                        break
                else:
                    bill += tick * (1 + terminal)
            return [bill, direct, tests, work]

        _, cap = min(
            (play(train, h)[0], h)
            for h in {0, *(pred(t) for *_, g, a, b, c, d, e in train for t in g)}
        )
        test = [q for q in cases if q[0] >= 1000]
        result.append(
            [tick, str(cap), play(train, cap), play(test, cap), play(test, 10**9)]
        )
    return result


def comparisons():
    z = past(41, "versions")
    result = []
    for n, law, fee, cap, best, fixed, _ in z["prices"]:
        if best[0] == fixed[0]:
            continue
        groups = [
            v[[0, 1, 16, 64].index(fee)]
            for _, a, b, v in z["rows"]
            if (a, b) == (n, law)
        ]
        costs = [
            [
                min(bill for w, bill, d, m in G if w <= cap and d in (0, date))
                for date in range(1, 9)
            ]
            for G in groups
        ]
        candidates = []
        for j in range(7):
            features = [sum(x >= 48 for x, y in t[j]) for t in z["scripts"]]
            dates = []
            for h in sorted(set(features)):
                for high in (0, 1):
                    ids = [i for i, x in enumerate(features) if (x > h) == high]
                    dates.append(
                        min((sum(costs[i][d] for i in ids), d + 1) for d in range(8))
                    )
                candidates.append([sum(x[0] for x in dates[-2:]), j, h, dates[-2:]])
        result.append(
            [
                n,
                law,
                fee,
                cap,
                best[0],
                fixed[0],
                min(candidates),
                min(t for t in candidates if t[1] == 0),
            ]
        )
    return result


def angles():
    rows = get("angles")
    out = []
    for p in (1, 2):
        for flag in (True, False):
            train = [r for r in rows if r[2] == p and r[0][0] != flag]
            test = [r for r in rows if r[2] == p and r[0][0] == flag]
            # One mode and threshold for all roots. Root address is charged once per group.
            v = [sum(r[-1][i] for r in train) for i in range(4)]
            k = v.index(min(v))
            costs = [
                sum(r[-1][i] for r in test) + (2 * len(test) if i else 0)
                for i in range(4)
            ]
            out.append([p, flag, v, k, costs, costs[k]])
    return out


def run(times, inputs):
    return dict(
        packing=packing(),
        incidence=incidence(),
        angles=angles(),
        comparisons=comparisons(),
    )
