"""Prune public intervals in a common alphabetic tree. Count actual comparisons."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import accumulate

from ..fiftyfour.common import past
from ..fiftysix.missbranch import calls, code


def kernel(H, q):
    # q/4 is the interpolation. Row and column sums are 32*N*H_i.
    N = sum(H)
    K = len(H)
    assert min(H) >= 7
    z = [[(32 - 7 * q) * x * y for y in H] for x in H]
    for i, x in enumerate(H):
        z[i][i] += q * N * (7 * x - 14)
        z[i][i - 1] += q * N * 3
        z[i][(i + 1) % K] += q * N * 11
    expected = [32 * N * h for h in H]
    assert list(map(sum, z)) == list(map(sum, zip(*z))) == expected
    return z


def alphabet(Z):
    K = len(Z)
    # A cut p separates p-1 from p. Its side is unforced precisely if
    # i>p (lower miss) or i+1<p (upper miss).
    L = [[0] * (K + 1) for i in Z]
    R = [[0] * (K + 1) for i in Z]
    for j in range(K):
        a = b = 0
        for p in range(K - 1, 0, -1):
            if p + 1 < K and j < p + 1:
                a += Z[p + 1][j]
            L[p][j + 1] = L[p][j] + a
        for p in range(1, K):
            if p >= 2 and j > p - 2:
                b += Z[p - 2][j]
            R[p][j + 1] = R[p][j] + b
    A = [[x + y for x, y in zip(l, r, strict=True)] for l, r in zip(L, R, strict=True)]

    def dp(W):
        d = [[0] * (K + 1) for _ in Z]
        t = [[0] * (K + 1) for _ in Z]
        for l in range(K - 2, -1, -1):
            u = d[l]
            for r in range(l + 2, K + 1):
                u[r], t[l][r] = min(
                    (u[p] + d[p][r] + W[p][r] - W[p][l], p) for p in range(l + 1, r)
                )

        def unpack(a, b):
            if b == a + 1:
                return [a]
            p = t[a][b]
            return [p, unpack(a, p), unpack(p, b)]

        return d[0][K], unpack(0, K)

    return list(map(dp, (A, L, R)))


def look(i, j, T, count=False):
    a = 0
    while len(T) > 1:
        p = T[0]
        if count or (j < i and i > p) or (i < j and i + 1 < p):
            a += 1
        T = T[1 + (j >= p)]
    assert j == T[0]
    return a


def address(n):
    live = past(54, "twosizes")
    refits = past(55, "sloperefit")["files"]
    stream = live[n]
    return [[t[0] for t in stream[-1][-1]]] + [
        [h for h, *_ in row["plan"][2]] for row in refits[n]["fits"][1::2]
    ]


@cache
def sample(seed, j, n, q):
    return calls(seed, j, n, q)


def panel(H, j, q, prices, measured, opening):
    S, _old, one, sign, _, miss, flip = map(Q, prices)
    K = len(H)
    N = sum(H)
    den = 32 * N * N
    d = (K - 1).bit_length()
    f = 2 * K - 1
    Z = kernel(H, q)
    ((a, T), (b, L), (c, R)) = alphabet(Z)
    rows = []
    for i in range(K):
        part = []
        for r in range(K):
            test = (i > 0) + (r >= i and i + 1 < K)
            part.append(
                (
                    test,
                    test + look(i, r, T),
                    test + look(i, r, L if r < i else R),
                    int(r != i),
                    (i ^ r).bit_count(),
                )
            )
        rows.append(part)
    amt = [
        sum(Z[i][k] * row[z] for i, u in enumerate(rows) for k, row in enumerate(u))
        for z in range(5)
    ]
    assert amt[0] + a == amt[1] and amt[0] + b + c == amt[2]
    single = Q(amt[1], den)
    double = Q(amt[2], den)
    assert [Q(amt[t], den) for t in [3, 4]] == [miss, flip]
    assert double <= min(single, sign) and single <= one
    bounds = list(accumulate(H))
    results = []
    for k, seed in enumerate((56311, 56312, 57311)):
        x, p = sample(seed, j, N, q)
        h = bisect_right(bounds, x)
        tally = Counter()
        for y in p:
            ix = bisect_right(bounds, y)
            tally[h, ix] += 1
            h = ix
        v = [sum(z * rows[i][r][t] for (i, r), z in tally.items()) for t in range(5)]
        if k < 2:
            assert v[3:] == measured[k][-2:]
        results.append(v)
    # One bit for activating the stored pruning rule. Public i is already
    # in memory, skip tests by arithmetic on a known interval.
    horizons = []
    for rate in [Q(0), Q(1, 32), Q(1)]:

        def pay(gain, cost):
            return 1 + int(cost / gain) if gain > 0 else None

        horizons.append(
            [
                pay(S - single - rate * flip, 1 + d * (1 + rate)),
                pay(single - double, f),
                pay(single - sign, f - 1),
            ]
        )
    # Is it worth storing the rank to avoid all forced descriptor reads?
    # Extra rank storage 8*rs bits, price one per read and one per bit.
    _, _, rs, words, m, maskbits, _, forward, back = opening["access"]
    raw = opening["raw_words"]
    premium = [
        (8 * rs) // (raw - words) + 1 if raw > words else None,
        raw,
        words,
        rs,
        m,
        maskbits,
        forward,
        back,
    ]
    # Between two fresh openings, retain a block number only while its
    # address hits. A miss now forces one full descriptor pass.
    rank_threshold = (
        (1 + int(8 * rs / (miss * (raw - words)))) if raw > words and miss > 0 else None
    )
    if rank_threshold:
        assert (
            (rank_threshold - 1) * miss * (raw - words)
            <= 8 * rs
            < rank_threshold * miss * (raw - words)
        )
    return {
        "cold": rank_threshold,
        "cost": [str(single), str(double)],
        "codes": list(map(code, (T, L, R))),
        "samples": results,
        "first": horizons,
        "descriptor": premium,
    }


def run(times=None, inputs=None):
    miss = past(56, "missbranch")
    opening = past(56, "endletters")
    rec = []
    for j, old in enumerate(miss):
        for i, H in enumerate(address(j)):
            assert old[i]["size"] == [sum(H), len(H)] == opening[j][i]["lengths"][-2:]
            rec.append(
                [
                    panel(H, j, q, prices, measured, opening[j][i])
                    for q, (prices, T, t, measured) in enumerate(old[i]["rows"])
                ]
            )
    sample.cache_clear()
    return rec
