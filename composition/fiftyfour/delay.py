"""The rule-12 delay from a marked run, plus intersecting requirements."""

from collections import Counter
from itertools import combinations

from ._chronos import D, N, block, pilot


def runs(r, w):
    out = {}
    for i, rule in enumerate(w):
        if rule != 1:
            continue
        k = 0
        while i >= 2 * k + 2 and w[i - 2 * k - 2 : i - 2 * k] == (1, 2):
            k += 1
        if not k:
            continue
        x, y, z, t = r[i][:4]
        assert x >= k and y >= k
        K = out.setdefault(
            k, {"complete": 0, "censored": 0, "sharp": [], "minimum": None}
        )
        expected = y == k and z == t == 1
        predicted = (1, 2, 10) + (5, 6) * (k + 1) + (11, 1, 9, 12)
        if expected:
            assert w[i : i + len(predicted)] == predicted[: len(w) - i]
        j = next((j for j in range(i, len(w)) if w[j] == 12), None)
        if j is None:
            K["censored"] += 1
            continue
        delta = j - i
        C = Counter(w[i:j])
        assert C[9] == 1 and not (C[13] or C[14]) and C[3] == C[8] and C[5] == C[6]
        assert C[1] == C[2] + C[3] + 1 and C[11] == C[3] + C[10] and C[4] == C[7]
        assert C[5] + C[3] == y + C[2] and C[2] == z + C[4]
        assert delta == 2 + 2 * y + 4 * C[2] + 2 * C[3] + 2 * C[4] + 2 * C[10]
        assert delta >= 2 * k + 8 and (delta == 2 * k + 8) == expected
        K["complete"] += 1
        if expected:
            K["sharp"].append(i)
        if not K["minimum"] or delta < K["minimum"][0]:
            K["minimum"] = [delta, i, list(r[i])]
    return out


def overlaps(w):
    requests = [(0, 1), (2, 1)] + [(k, 12) for k in range(4, 12)]
    codes = [
        sum((w[i + j] != c) << k for k, (j, c) in enumerate(requests)) for i in range(N)
    ]
    # Forbid summing overlapping obstructions. All three minimal hitting
    # sets are attained by actual names, with no change of population.
    index = {}
    for i, c in enumerate(codes):
        index.setdefault(c, []).append(i)
    frontier = sorted(c for c in index if not any(d != c and d & c == d for d in index))
    assert frontier == [1, 2, 1020]
    witnesses = {}
    for c in frontier:
        v = index[c]
        witnesses[c] = [len(v), v[0], v[len(v) // 2], v[-1]]
    weighted = []
    for a, b in ((1, 1), (3, 7), (8, 8), (9, 9), (7, 8), (10, 9)):
        actual = [(q & 1) * a + bool(q & 2) * b + (q >> 2).bit_count() for q in codes]
        target = min(a, b, 8)
        ties = [i for i, c in enumerate(actual) if c == target]
        assert min(actual) == target and len(ties) == sum(
            len(index[c]) for c, f in zip(frontier, (a, b, 8)) if f == target
        )
        weighted.append([a, b, target, len(ties), ties[0], ties[-1]])
    controls = []
    for j in range(4, 13):
        R = [(0, 1), (2, 1), (j, 12)]
        sets = [{i for i in range(N) if w[i + u] == v} for u, v in R]
        pairs = [
            set.intersection(*[sets[k] for k in range(3) if k != i]) for i in range(3)
        ]
        inter = set.intersection(*sets)
        assert j == 12 or all(pairs) and not inter
        assert len(set.union(*sets)) == sum(map(len, sets)) - sum(
            len(x & y) for x, y in combinations(sets, 2)
        ) + len(inter)
        controls.append(
            [j, len(inter), [[len(q), min(q) if q else None] for q in pairs]]
        )
    return {"frontier": witnesses, "linear_prices": weighted, "offsets": controls}


def run(times, inputs):
    result = []
    for off in (0, D):
        _, r, w, _ = block(off)
        assert all(sum(x[4:]) <= 1 for x in r)
        for i, k in enumerate(w):
            if k == 1 and i + 2 < D and w[i + 2] == 1:
                assert w[i + 1] == 2
            assert bool(sum(r[i][4:])) == (k <= 11)
        result.append(
            {
                "start": off,
                "delay": runs(r, w),
                "triple": pilot.triple(w),
                "overlap": overlaps(w),
            }
        )
    return result
