"""The two-loss envelope, damaged ternary channels and finite graph controls."""

import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "artifacts"


def prior(n, name):
    return json.loads((ROOT / f"campaign{n}" / (name + ".json")).read_text())


def envelope(v, r, B):
    """Maximum unguarded charge via saved compulsory margin."""
    floor = sum(v)
    extra = B - floor
    if extra < 0:
        return -1
    best = [0] * (extra + 1)
    for f, m in zip(v, r):
        d = max(0, 21 - m - f)
        if f > m and d <= extra:
            for j in range(extra, d - 1, -1):
                best[j] = max(best[j], best[j - d] + f - m)
    return B - floor + sum(r) + best[-1]


def stock():
    import numpy as np

    from ..fiftysix._oriented import board

    _, W, _, _, P = board(7)
    A = W[P[:, 0]]
    V = np.array(prior(56, "radiallag")["14"]["mixed"]["2/8"]["witness"])
    old = prior(57, "allbank")["lifts"]
    units = [1, 2, 4, 5, 8, 10]
    R = np.array([A @ (k * V) % 21 for k in units])
    R = np.minimum(R, 21 - R)
    X = []
    for c, k, z in old:
        assert not np.any((np.array(z) - k * V) % 21)
        x = abs(A @ z)
        assert x.sum() == c
        X.append(x)
    X = np.array(X)
    assert len(X) == 57
    out = []
    for B, fixed in [(852, abs(A[:, -1])), (927, abs(A).max(axis=1))]:
        tested, passed = [], []
        for l in range(1, 7):
            for S in combinations(range(6), l):
                Y = R[list(S)]
                t = np.maximum(Y.min(axis=0), fixed)
                v = np.maximum(t + 2 * (t > 0), Y.max(axis=0))
                row = []
                for i in S:
                    cap = envelope(v.tolist(), R[i].tolist(), B)
                    opts = [
                        j
                        for j, (c, a, _) in enumerate(old)
                        if a == units[i] and np.maximum(v, X[j]).sum() <= B
                    ]
                    row.append([units[i], cap, opts])
                    if cap <= 815 and not opts:
                        break
                else:
                    assert max(k[1] for k in row) <= 815
                    indices = [index for entry in row for index in entry[2]]
                    for size in range(1, len(indices) + 1):
                        for ids in combinations(indices, size):
                            if {old[j][1] for j in ids} != {units[i] for i in S}:
                                continue
                            bank = np.maximum(v, X[list(ids)].max(axis=0))
                            # Concentrate both losses on the same pair first.
                            q = np.maximum(fixed, X[list(ids)].min(axis=0))
                            least = np.maximum(bank, q + 2 * (q > 0))
                            assert least.sum() > B
                            passed.append([list(ids), int(least.sum())])
                tested.append([[units[i] for i in S], row])
        target = np.maximum(fixed, X[0])
        bank = target + 2 * (target > 0)
        assert bank.sum() == B + 1
        margins = {
            key: int((np.array(data["availability"]) - bank).min())
            for key, data in prior(57, "supply")["supply"].items()
        }
        out.append(
            {
                "cap": B,
                "classes": tested,
                "survivors": passed,
                "target": bank.tolist(),
                "margins": margins,
            }
        )
    return out


def taps():
    from ..fiftysix import rewrites

    winners = []
    for i, (order, sample) in enumerate(
        zip(rewrites.assignments(7), prior(56, "rewrites")["all"], strict=True)
    ):
        V = rewrites.reduce_rows(
            [
                tuple(pow(x, j, 7) for x in a)
                for j in range(3)
                for a in (range(7), order)
            ],
            7,
        )
        d = len(V)
        T = [rewrites.lift(V, x) for x in sample["basis"]]
        K = [j for j, t in enumerate(T) if not t[5]]
        price = {
            sum(1 << j for j in H): d + 1 - k + max(2, sum(bool(T[j][6]) for j in H))
            for k in range(min(len(K), d - 1) + 1)
            for H in combinations(K, k)
        }
        opt = min(price.values())
        masks = [h for h in price if price[h] == opt]
        if opt == price[0] or not all(
            any(not (h >> j & 1) for h in masks) for j in range(len(T))
        ):
            continue
        winners.append([i, len(T), opt, masks])
    assert len(winners) == 6
    # Orders are known to the writer. Encode only the lost ordinal.
    full = (1 << max(t[1] for t in winners)) - 1
    valid = [
        s
        for s in range(1, full + 1)
        if all(any(not (s & h) for h in family) for _, _, _, family in winners)
    ]
    dp = [(0, [])]
    for v in range(1, full + 1):
        dp.append(min((1 + dp[v & ~s][0], [s] + dp[v & ~s][1]) for s in valid if s & v))
    return {"charts": winners, "common": valid, "messages": dp[-1]}


def damaged():
    from ..fiftyseven.horizons_branch import corrections, rank3

    a, b = [corrections(n, r, 6)["rows"] for n, r in ((9, 2), (7, 1))]
    diffs = Counter()
    for x, y in zip(a, b, strict=True):
        assert x[0] == y[0]
        diffs[next((i for i in range(6) if x[1][i] != y[1][i]), 6)] += 1
    tests = []
    for n in range(1, 4):
        base = [[int(i == j) for j in range(2 * n)] for i in range(2 * n)]
        checks = [[int(j // 2 == i) for j in range(2 * n)] for i in range(n)]
        code = base + checks + [[1, 2] * n]
        for i, j in combinations(range(len(code)), 2):
            assert (
                rank3([v for k, v in enumerate(code) if k not in (i, j)], 2 * n)
                == 2 * n
            )
        tests.append([n, len(code), len(code) * (len(code) - 1) // 2])
    return {
        "first_difference": sorted(diffs.items()),
        "sample": [a[127][:2], b[127][:2]],
        "tests": tests,
    }


def graph(n, weights, edges):
    rows = []
    for i, j in combinations(range(n), 2):
        v = [w[i] + w[j] - cap for w, cap in weights]
        bad = [i for i, x in enumerate(v) if x > 0]
        bad += [len(v) + i for i, (a, b) in enumerate(edges) if v[a] + v[b] >= 0]
        rows.append([i, j, bad])
    return rows


def incidence():
    from ..fiftyeight._observations_lifts import star

    controls = [[n, d, star(n, 2, d)[0]] for n, d in ((6, 7), (7, 10), (6, 6))]
    rows = []
    for T, X, Y, c in (
        ("01", "01", "23", 2),
        ("23", "3", "0", 1),
        ("34", "4", "0", 1),
        ("24", "4", "1", 1),
        ("35", "5", "1", 1),
    ):
        w = [0 if i in X else 10 if i in T else -c if i in Y else -10 for i in "012345"]
        rows.append([w, sum(w[int(j)] for j in T) - c])
    path = graph(6, rows, [(0, i) for i in range(1, 5)])
    assert sorted(k for _, _, q in path for k in q) == list(range(9))
    # Four private ordinary sets with a path of three edge clients.
    R = []
    for i in range(4):
        # T_i=(0,i+1), P_(i,i+1)=(i+1,i+2).
        w = [0] + [10 if i == j else -1 if abs(i - j) == 1 else -10 for j in range(4)]
        R.append([w, 9])
    p4 = graph(5, R, [(0, 1), (1, 2), (2, 3)])
    assert sorted(k for _, _, q in p4 for k in q) == list(range(7))
    # The centre has three positive ordinary witnesses and twenty-one zeros.
    high = range(3)
    low = range(3, 10)
    families = [[[2] * 3 + [-2] * 7, 0]]
    for i in high:
        for j in low:
            extra = 3 + (j - 3 + i + 1) % 7
            families.append(
                [
                    [
                        10 if k == j else 5 if k == extra else 4 if k == i else 0
                        for k in range(10)
                    ],
                    14,
                ]
            )
    many = graph(10, families, [(0, i) for i in range(1, 22)])
    assert all(len(q) == 1 for _, _, q in many)
    counts = Counter(q[0] for _, _, q in many)
    assert counts == Counter({i: 1 + 2 * (i == 0) for i in range(43)})
    return {"control": controls, "gap": path, "path": p4, "surplus": many}


def axes():
    data = []
    for b, c in ((1, 1), (2, 2), (2, 3), (3, 3), (3, 4)):
        ways = Counter()
        for bits in product(range(2), repeat=b):
            row = (0, *bits)
            for col in product(range(2), repeat=c):
                # normalized column potential zero at the reference.
                dist = sum(
                    (x ^ y ^ (i * j > 0))
                    for i, x in enumerate(row)
                    for j, y in enumerate((0, *col))
                    if i + j
                )
                ways[dist] += 1
        assert min(ways) == min(b, c)
        data.append([b, c, sorted(ways.items())])
    return data


def run(times=None, inputs=None):
    return {
        "stock": stock(),
        "taps": taps(),
        "ternary": damaged(),
        "graph": incidence(),
        "axes": axes(),
    }
