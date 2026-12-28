"""Install a second alphabetic fallback only after a failed predecessor test."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import accumulate
from random import Random

from ..fiftyfour.blockfees import alphabetic, legs
from ..fiftyfour.common import past
from ..fiftyfour.passages import traces

SHIFT = (-2, -1, 0, 1, 1, 2, 7)


def spatial(H):
    n = sum(H)
    k = len(H)
    D = [[0] * k for _ in H]
    a = [i for i, h in enumerate(H) for _ in range(h)]
    for x, i in enumerate(a):
        for r in SHIFT:
            D[i][a[(x + r) % n]] += 1
    assert [sum(row) for row in D] == [7 * t for t in H]
    assert [sum(row) for row in zip(*D)] == [7 * t for t in H]
    return [
        [(8 * x * y, n * w - 7 * x * y) for w, y in zip(row, H, strict=True)]
        for x, row in zip(H, D, strict=True)
    ]


def tree(h):
    """Alphabetic interval DP with monotone roots, first optimal split as tie-break."""
    s = list(accumulate(h, initial=0))
    n = len(h)
    roots = [[0] * (n + 1) for _ in h]
    value = [[0] * (n + 1) for _ in h]
    for i in range(n):
        roots[i][i + 1] = i + 1
    for i in range(n - 2, -1, -1):
        for j in range(i + 2, n + 1):
            lo = roots[i][j - 1]
            hi = min(roots[i + 1][j], j - 1)
            v, c = min((value[i][l] + value[l][j], l) for l in range(lo, hi + 1))
            roots[i][j] = c
            value[i][j] = s[j] - s[i] + v

    def form(i, j):
        if j == i + 1:
            return [i]
        l = roots[i][j]
        return [l, form(i, l), form(l, j)]

    return value[0][n], form(0, n)


def terms(H, Z):
    k = len(H)
    n = sum(H)
    S = list(accumulate(H, initial=0))
    stat, T = alphabetic(H)
    depth = [legs(S, T, x) for x in S[:-1]]
    rows = []
    below = []
    above = []
    for b in range(2):
        test = old = miss = flips = 0
        low = [0] * k
        high = [0] * k
        for i, row in enumerate(Z):
            for j, r in enumerate(row):
                z = r[b]
                test += z * ((i != 0) + (i < k - 1 and j >= i))
                if i != j:
                    (low if j < i else high)[j] += z
                    old += depth[j] * z
                    miss += z
                flips += z * (i ^ j).bit_count()
        rows.append((test, test + old, miss, flips))
        below.append(low)
        above.append(high)
    return 8 * n * n, Q(stat, n), T, rows, below, above


def fit(M, x):
    den, S, _, rows, lower, higher = M
    n, d = x.numerator, x.denominator
    w = d * den
    (test, old, miss, flips) = [a * d + b * n for a, b in zip(*rows, strict=True)]
    left, right = (
        [a * d + b * n for a, b in zip(*L, strict=True)] for L in (lower, higher)
    )
    a, A = tree(left)
    b, B = tree(right)
    assert a + b + test <= old
    return (
        (S, Q(old, w), Q(test + a + b, w), Q(miss, w), Q(flips, w)),
        (A, B),
        left,
        right,
    )


def alternative(Z, M, x):
    (S, old, sign, miss, flips), trees, left, right = fit(M, x)
    v, d = x.numerator, x.denominator
    allw = [a + b for a, b in zip(left, right, strict=True)]
    one, T = alphabetic(allw)
    test = M[3][0][0] * d + M[3][1][0] * v
    assert sum(allw) == miss * d * M[0]
    extra = Q(test + one, d * M[0])
    assert sign <= extra <= old
    lo = [0] * len(allw)
    chosen = None
    for i, row in enumerate(Z[:-1]):
        for j, (a, b) in enumerate(row):
            if i != j:
                lo[j] += d * a + v * b
        hi = [b - a for a, b in zip(lo, allw, strict=True)]
        u, A = tree(lo)
        r, B = tree(hi)
        if chosen is None or u + r < chosen[0]:
            chosen = (u + r, i + 1, A, B)
    w, cut, A, B = chosen
    query = Q(test + w, d * M[0]) + miss
    return (S, old, extra, sign, query, miss, flips), (M[2], T, *trees, A, B, cut)


def earliest(M):
    k = len(M[4][0])
    d = (k - 1).bit_length()
    f = 2 * k - 1

    def delta(x):
        (S, old, *_), *_q = fit(M, x)
        return S - old

    a, b = delta(Q(0)), delta(Q(1))
    assert a < 0 < b

    def probe(inv):
        cross = min(Q(1), (d * inv - a) / (b - a))

        def margin(x):
            (S, old, sign, *_), *_q = fit(M, x)
            return min(S, old + d * inv) - sign - (f + d) * inv

        return max((margin(x), x) for x in (Q(0), cross, Q(1)))

    top, x = probe(Q(0))
    if top <= 0:
        return [str(top), str(x)]
    low, high = 0, int((f + d) / top) + 1
    while low + 1 < high:
        q = (low + high) // 2
        if probe(Q(1, q))[0] > 0:
            high = q
        else:
            low = q
    z, y = probe(Q(1, high))
    prev = probe(Q(1, low))[0]
    assert prev <= 0 < z
    return [str(top), str(x), high, str(y), str(prev), str(z)]


def calls(seed, j, n, p):
    rng = Random(seed + 1000 * j)
    x = rng.randrange(n)
    prev = x
    out = []
    for _ in range(4096):
        mix = rng.randrange(32)
        y = rng.randrange(n)
        step = rng.choice(SHIFT)
        prev = (prev + step) % n if mix < 7 * p else y
        out.append(prev)
    return x, out


def actual(H, plans, start, row):
    S = list(accumulate(H, initial=0))
    T, P, A, B, C, D, cut = plans
    old = one = sign = query = stat = miss = flips = 0
    prev = None if start is None else bisect_right(S, start) - 1
    for x in row:
        j = bisect_right(S, x) - 1
        base = legs(S, T, x)
        stat += base
        if prev is None:
            old += base
            one += legs(S, P, x)
            sign += legs(S, A, x)
            query += legs(S, C, x)
        else:
            flips += (j ^ prev).bit_count()
            first = bool(prev and x < S[prev])
            last = bool(not first and prev + 1 < len(H) and x >= S[prev + 1])
            q = (prev != 0) + (not first and prev + 1 < len(H))
            old += q
            one += q
            sign += q
            query += q
            if first or last:
                assert j != prev
                miss += 1
                old += base
                one += legs(S, P, x)
                sign += legs(S, A if first else B, x)
                query += 1 + legs(S, C if prev < cut else D, x)
            else:
                assert j == prev
        prev = j
    return [stat, old, one, sign, query, miss, flips]


def code(T):
    return "0" if len(T) == 1 else "1" + code(T[1]) + code(T[2])


def solve(j, H, orders):
    Z = spatial(H)
    M = terms(H, Z)
    d = (len(H) - 1).bit_length()
    bit = 2 * len(H) - 1
    result = []
    for q in range(5):
        prices, plans = alternative(Z, M, Q(q, 4))
        S, _old, one, sign, _query, _miss, flips = prices
        horizon = []
        for r in (Q(0), Q(1, 32), Q(1)):
            gain = min(S - r * flips - sign, one - sign)
            if gain <= 0:
                horizon.append(None)
            else:
                horizon.append(
                    int(
                        max(
                            (bit + d + r * d) / (S - r * flips - sign),
                            bit / (one - sign),
                        )
                    )
                    + 1
                )
        measured = [
            actual(H, plans, *calls(seed, j, sum(H), q)) for seed in (56311, 56312)
        ]
        result.append(
            [
                list(map(str, prices)),
                [*(code(t) for t in plans[:-1]), plans[-1]],
                horizon,
                measured,
            ]
        )
    return {
        "size": [sum(H), len(H)],
        "first": earliest(M),
        "rows": result,
        "control": [actual(H, plans, None, order) for order in orders],
    }


def run(times, inputs):
    live = past(54, "twosizes")
    prev = past(55, "addresslaw")["files"]
    fits = past(55, "sloperefit")["files"]
    data = []
    for j, (stream, control, refit) in enumerate(zip(live, prev, fits, strict=True)):
        n, m, N, *_ = stream
        H = [t[0] for t in stream[-1][-1]]
        orders = traces(n, m, j, [(0, 0, False)] * N)[4:6]
        candidates = [H] + [
            [h for h, *_ in row["plan"][2]] for row in refit["fits"][1::2]
        ]
        row = [solve(j, t, orders) for t in candidates]
        for x, y in zip(row[0]["control"], control["rows"][-1]["control"], strict=True):
            assert [x[i] for i in (0, 1, 6)] == [y[i] for i in (0, 3, 4)]
        for x, y in zip(row[0]["rows"], control["rows"], strict=True):
            assert (
                Q(x[0][0]) - Q(x[0][1]) == Q(y["previous"]) and x[0][-1] == y["flips"]
            )
        data.append(row)
    return data
