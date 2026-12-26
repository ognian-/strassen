"""Two counts of joint feasibility on three like pairs, including all six label choices."""

from collections import Counter
from itertools import combinations
from math import prod

from ..fortyseven.common import get


def inclusion(rows):
    def common(choice):
        def overlap(D):
            m = D[0]
            for i in D[1:]:
                m &= i
            return m.bit_count()

        return prod(overlap(D) for D in zip(*choice, strict=True))

    return sum(
        (-1) ** (n + 1) * common(S)
        for n in range(1, len(rows) + 1)
        for S in combinations(rows, n)
    )


def partition(B, e, n):
    """For each basis track the subset of common frames still possible."""
    full = (1 << len(B)) - 1
    counts = {(full, 0): 1}
    witnesses = {(full, 0): []}
    for V in zip(*B, strict=True):
        avail = {}
        for i in range(n):
            key = sum(1 << j for j, x in enumerate(V) if x >> i & 1), int(i != e)
            avail.setdefault(key, []).append(i)
        new = Counter()
        remember = {}
        for (m, c), w in counts.items():
            for (p, d), A in avail.items():
                state = (m & p, c + d)
                new[state] += w * len(A)
                remember.setdefault(state, [*witnesses[m, c], A[0]])
        counts = new
        witnesses = remember
    return counts, witnesses


def run(times, inputs):
    T = get("ternary", inputs)
    G = get("framegraphs", inputs)["frames"]
    n = len(T["binary"])
    e = T["binary"].index([1, 2, 4])
    histogram = Counter()
    common = Counter()
    alternate = Counter()
    single = Counter()
    example = {}
    for i, j, *K in T["choices"]:
        cheap = sum(1 << l for l, k in enumerate(K) if G[k][0] == 1)
        exact = [G[k][1] for k in K]
        mod = [G[k][2] for k in K]
        for B in mod:
            # One exact frame must cover the entire modular box.
            good = [
                k
                for k, A in zip(K, exact, strict=True)
                if all(x & y == x for x, y in zip(B, A, strict=True))
            ]
            assert good
            alternate[len(good)] += 1
        counts, memos = partition(exact, e, n)
        a, b = [
            sum(t for (m, c), t in counts.items() if m & z)
            for z in [(1 << len(K)) - 1, cheap]
        ]
        assert a == inclusion(exact) == inclusion(mod)
        assert b == inclusion([G[k][1] for k in K if G[k][0] == 1])
        common[len(K), a, b] += 1
        for (m, c), w in counts.items():
            typ = 0 if m & cheap else (1 if m else 2)
            v = [i, j, *memos[m, c], e]
            level = c + (j != e)
            histogram[level, typ] += w
            histogram[level + 1, typ] += (n - 1) * w
            example.setdefault((level, typ), v)
        for t in range(6):
            if (t == 0) != (j != e):
                continue
            for z in range(n) if t else [j]:
                if z == e:
                    continue
                q = sum(
                    1 << p
                    for p, A in enumerate(exact)
                    if all(y >> (z if t == r + 1 else e) & 1 for r, y in enumerate(A))
                )
                single[t, 0 if q & cheap else (1 if q else 2)] += 1
    totals = [sum(v for (_, t), v in histogram.items() if t == j) for j in range(3)]
    assert sum(totals) == n**7 and all(totals)
    assert all(sum(single[t, j] for j in range(3)) == n * (n - 1) for t in range(6))
    assert all(sum(single[t, j] for t in range(6)) == histogram[1, j] for j in range(3))
    return {
        "by_number": [[i, *[histogram[i, j] for j in range(3)]] for i in range(7)],
        "by_label": [
            [s, *[single[t, j] for j in range(3)]]
            for t, s in enumerate((14, 2, 4, 10, 12, 15))
        ],
        "totals": totals,
        "cover_counts": [[*k, v] for k, v in sorted(common.items())],
        "replacement": sorted(alternate.items()),
        "examples": [[c, t, v] for (c, t), v in sorted(example.items())],
    }
