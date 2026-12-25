"""Intervals of square reservations, two flips and one reusable wait ticket."""

from collections import Counter
from functools import cache
from itertools import product

from .common import past


def physical():
    words = []
    for group in past(49, "menus")["motion"]:
        word = ""
        for row in group:
            a, b = next(v for v in row[4] if len(v) == 2)
            t = (a ^ b).bit_length() - 1
            assert b == 16319 and t in (4, 7)
            word += "A" if t == 4 else "B"
            assert all(
                not set(row[5]) & {a ^ 1 << i, b ^ 1 << i} for i in range(14) if i != t
            )
        words.append(word)
    assert words[0] == words[1]

    def lane(t, j):
        return j if j not in (4, 7) else 4

    def support(t, j):
        return {b ^ 1 << j, b ^ 1 << t ^ 1 << j}

    for t, j, s, i in product((4, 7), range(14), (4, 7), range(14)):
        if t == j or s == i:
            continue
        assert bool(support(t, j) & support(s, i)) == (lane(t, j) == lane(s, i))
    return words[0]


def live(trace):
    return [
        tuple(sum(x <= t < y and a == j for x, y, a in trace) for j in (0, 1))
        for t in sorted({x for x, y, a in trace})
    ]


def series(word, width):
    return tuple((j, j + width, int(x == "B")) for j, x in enumerate(word))


def oracle(trace):
    starts = live(trace)
    peak = max(map(sum, starts))

    @cache
    def assignment(a, b, f):
        if min(a, b, f) < 0 or any(
            x > a + f + 1 or y > b + f + 1 or x + y > a + b + f + 1 for x, y in starts
        ):
            return None
        limits = (a, b, f + 1)

        @cache
        def rec(i, Q):
            if i == len(trace):
                return ()
            x, y, t = trace[i]
            free = tuple(tuple(v for v in w if v > x) for w in Q)
            for k in (t, 2):
                if len(free[k]) == limits[k]:
                    continue
                V = list(free)
                V[k] = tuple(sorted((*V[k], y)))
                if (r := rec(i + 1, tuple(V))) is not None:
                    return (k, *r)
            return None

        seq = rec(0, ((), (), ()))
        if seq is None:
            return
        # Put the wait first among the flexible resources.
        global_ids = [range(a), range(a, a + b), range(a + b, a + b + f + 1)]
        out = []
        finish = {}
        for (x, y, t), k in zip(trace, seq):
            lane = next(i for i in global_ids[k] if finish.get(i, -1) <= x)
            finish[lane] = y
            out.append(-1 if lane == a + b else lane - int(lane > a + b))
        return tuple(out)

    return peak, assignment


def classify(trace, unknown):
    peak, assignment = oracle(trace)
    options = []
    if peak > 13:
        return []
    for r in range(peak - 1, 13 + unknown):
        for a in range(r + 1):
            for b in range(r - a + 1):
                f = r - a - b
                costs = (2 * r + f, r + int(not a + b and r == 13))
                if any(
                    c[0] <= costs[0] and c[1] <= costs[1] and c != costs
                    for c, _, _ in options
                ):
                    continue
                q = (a, b, f)
                for special in (-1,) if r == 0 else (-1, 0, 1, 2):
                    if special >= 0 and not q[special]:
                        continue
                    if r - (special >= 0) > 11 + unknown:
                        continue
                    cap = (2 * r + f, r + int(special == 2))
                    cuts = (
                        ([j for j in range(3) if q[j] > (j == special)] or [-1])
                        if unknown
                        else [-1]
                    )
                    data = []
                    for v in cuts:
                        path = assignment(*(k - (v == j) for j, k in enumerate(q)))
                        if path is None:
                            break
                        data.append([v, path])
                    else:
                        options.append((cap, (*q, special), data))
    feasible = sorted({c for c, _, _ in options})
    return [
        [c, len(groups), *min(groups)]
        for c in feasible
        if not any(d != c and d[0] <= c[0] and d[1] <= c[1] for d in feasible)
        if (groups := [(J, U) for t, J, U in options if t == c])
    ]


def run(times, inputs):
    w = physical()
    z = []
    for h in range(1, 15):
        T = series(w, h)
        mixed = sum(len(set(w[j::h])) == 2 for j in range(h))
        A, B = classify(T, False), classify(T, True)
        if h <= 13:
            _p, assign = oracle(T)
            L = [
                2 * (h - 1) + f
                for f in range(h)
                for a in range(h - f)
                if assign(a, h - 1 - f - a, f) is not None
            ]
            assert min(L) == 2 * (h - 1) + max(0, mixed - 1)
        z.append([h, mixed, A, B])
    # Is there a shortest strict advantage of extra lanes?
    counts = Counter()
    first = None
    for n in range(2, 11):
        for h in range(3, min(n, 7) + 1):
            for rest in product("AB", repeat=n - 1):
                word = "A" + "".join(rest)
                mixed = sum(len(set(word[j::h])) == 2 for j in range(h))
                tied = 2 * (h - 1) + max(0, mixed - 1)
                if mixed <= 3:
                    continue
                v = classify(series(word, h), False)
                saved = tied - v[0][0][0]
                counts[saved] += 1
                if saved and first is None:
                    first = [word, h, v]
        if first is not None:
            break
    sample = ((0, 3, 0), (0, 1, 1), (0, 1, 1), (2, 5, 0), (4, 5, 1), (4, 5, 1))
    peak, f = oracle(sample)
    assert peak == 3 and f(1, 1, 0) is None
    return {
        "word": w,
        "horizons": z,
        "savings": counts,
        "first": first,
        "stagger": [
            sample,
            live(sample),
            classify(sample, False),
            classify(sample, True),
        ],
    }
