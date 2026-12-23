"""Joint residue and clock costs for two-step to one-step joins."""

from collections import Counter
from itertools import combinations, product
from ..thirtythree.rival import word, lift


def inputs_and_periods():
    bound = 6 * 3**9
    pairs, periods = [], []
    period = 2**7 * 3**4
    for sign in (-1, 1):
        p = []
        first = {}
        for x in range(3, bound, 6):
            a = word(x, sign, 2)
            y = lift(a[1], sign)
            b = word(y, sign, 1)
            assert a[1] == b[1]
            if x // 6 < period and a[-1] <= 9:
                for u in range(5):
                    for v in range(5 - u):
                        k = (u, v, (x // 6) % 3**u, (y // 6) % 3**v, a[-1], b[-1])
                        first[k] = min(max(x, y), first.get(k, max(x, y)))
            if y < bound:
                p.append((max(a[-1], b[-1]), x // 6, y // 6, a[-1], b[-1], a[1]))
        assert max(first.values()) < bound
        for u in range(5):
            for v in range(5 - u):
                sizes = [h for k, h in first.items() if k[:2] == (u, v)]
                periods.append([sign, u, v, len(sizes), max(sizes)])
        pairs.append(p)
    return pairs, periods


def group(pairs, minimum_depth=1, extra=0):
    def bits(x):
        return (x - 1).bit_length()

    # The archived (7,1,2,[4],[4]) witness bounds the price.
    best = 7
    timed = []
    tested = Counter()
    for ca, cb in product([5 + 2 * extra, 7 + 2 * extra, 9 + 2 * extra], repeat=2):
        c = (ca, cb)
        best = 7
        ticksA, ticksB = [
            sorted({q[i] for P in pairs for q in P if q[3] <= ca and q[4] <= cb})[:-1]
            for i in [3, 4]
        ]
        for u, v in sorted(product(range(minimum_depth, 7), repeat=2), key=sum):
            if bits(3 ** (u + v)) > best:
                continue
            base = [
                sorted(
                    {
                        (x % 3**u, y % 3**v, a, b): (t, x, y, a, b, h)
                        for t, x, y, a, b, h in p
                        if a <= ca and b <= cb
                    }.values()
                )
                for p in pairs
            ]
            for i, j in product(range(len(ticksA) + 1), range(len(ticksB) + 1)):
                if minimum_depth == 0 and u and v:
                    continue
                cost = bits(3 ** (u + v) * (i + 1) * (j + 1))
                if cost > best:
                    continue
                for L, R in product(combinations(ticksA, i), combinations(ticksB, j)):
                    tested[c, cost] += 1

                    def partition(p):
                        ids = {}

                        def root(i):
                            while i != ids.setdefault(i, i):
                                ids[i] = ids[ids[i]]
                                i = ids[i]
                            return i

                        E = {}
                        for t, x, y, a, b, h in p:
                            if a > ca or b > cb:
                                continue
                            left = (
                                0,
                                x % 3**u,
                                sum(a > d for d in L),
                            )
                            r = (1, y % 3**v, sum(b > d for d in R))
                            E.setdefault((left, r), [6 * x + 3, 6 * y + 3, h])
                            ids[root(left)] = root(r)
                        return E, {i: root(i) for i in ids}

                    A, B = map(partition, base)
                    info = []

                    for (E, X), (F, Y) in ((A, B), (B, A)):
                        sizes = Counter(X.values())
                        bad = [
                            [sizes[X[i]], i, j, z]
                            for (i, j), z in E.items()
                            if Y.get(i, i) != Y.get(j, j)
                        ]
                        shared = [q for q in bad if q[1] in Y and q[2] in Y]

                        # Test the same literal pair under the other map.
                        def example(L):
                            if not L:
                                return None
                            n, i, j, (x, y, h) = min(L)
                            s = 1 if E is A[0] else -1
                            return [
                                n,
                                i,
                                j,
                                [x, y, h],
                                word(x, s, 2 + extra)[1],
                                word(y, s, 1 + extra)[1],
                            ]

                        info.append(
                            [
                                len(E),
                                len(sizes),
                                len(bad),
                                example(bad),
                                len(shared),
                                example(shared),
                            ]
                        )
                    if all(r[-2] and r[-1][0] == 2 for r in info):
                        best = min(best, cost)
                        timed.append(
                            [
                                cost,
                                bits(3**u * (i + 1)) + bits(3**v * (j + 1)),
                                c,
                                u,
                                v,
                                L,
                                R,
                                info,
                            ]
                        )
    return dict(trials=sorted(tested.items()), winners=sorted(timed))


def run(times, inputs):
    pairs, periods = inputs_and_periods()

    result = []
    for extra in range(1, 10):
        pairs = [
            [
                (t + r, x, y, a + r, b + r, m)
                for t, x, y, a, b, h in p
                for info in [word(h, sign, 1)]
                for m, r in [(info[1], info[-1])]
            ]
            for sign, p in zip((-1, 1), pairs)
        ]
        if extra < 4:
            continue
        for minimum in [0, 1]:
            z = group(pairs, minimum, extra)
            if not z["winners"]:
                result.append([extra, minimum, None, None, z])
                continue
            best = z["winners"][0][0]
            wins = [row for row in z["winners"] if row[0] == best]
            common = [
                sorted(set.intersection(*(set(r[i]) for r in wins))) for i in [5, 6]
            ]
            result.append([extra, minimum, best, common, z])
    return result
