"""Known packet priors and paid return traffic over the five-row physical pool."""

from bisect import bisect_right
from functools import cache
from itertools import accumulate, product

import numpy as np

from ..fiftyfour._pack import Price, pools
from ..fiftysix.missbranch import calls
from .calibrations_pascal import address


def membership(weights, bits, price):
    # Hit-branch membership using singleton reads. The only nonsingleton
    # child of any live question is its miss child.
    A, B = [
        sorted((w for w, b in zip(weights, bits, strict=True) if b == q), reverse=True)
        for q in (0, 1)
    ]

    @cache
    def dp(i, j):
        if i == len(A) or j == len(B):
            return 0, ""
        a, b = min(
            (c, q + s) for q, (c, s) in [("0", dp(i + 1, j)), ("1", dp(i, j + 1))]
        )
        return sum(A[i:]) + sum(B[j:]) + price + a, b

    return dp(0, 0)


def alphabetic(weights, bits, price):
    @cache
    def dp(i, j):
        if len(set(bits[i:j])) == 1:
            return 0, []
        a, k = min((dp(i, k)[0] + dp(k, j)[0], k) for k in range(i + 1, j))
        return sum(weights[i:j]) + price + a, [k, dp(i, k)[1], dp(k, j)[1]]

    return dp(0, len(bits))


def weighted(A, w):
    n = A.n
    N = A.U
    V = A.by.astype(np.int64) * np.array(w)[:, None]
    F = [sum(1 << j for j, e in enumerate(A.E) if r in e) for r in range(n)]
    fee = 1 + (n - 1).bit_length()

    @cache
    def indices(M):
        return [i for i in range(len(w)) if M >> i & 1]

    @cache
    def bulk(M):
        return sum(w[i] for i in indices(M)) * A.m

    @cache
    def leaf(M):
        return int(V[indices(M)].sum(axis=0).min()) + A.s + 1

    @cache
    def recv(M):
        return min(
            [leaf(M)]
            + [fee + bulk(M) + recv(z) + recv(z ^ M) for x in F if 0 < (z := x & M) < M]
        )

    menus = []
    for cyclic in (False, True):
        D = [min(b - a, n - b + a) if cyclic else b - a for a, b in A.E]

        @cache
        def cuts(M, D=D):
            c = sorted({D[j] for j in indices(M)})
            h = len(c)
            return [
                (sum(1 << j for j in indices(M) if v >> c.index(D[j]) & 1), h)
                for v in range(1, 1 << (h - 1))
            ]

        def evaluate(cuts):
            @cache
            def pure(M):
                return min(
                    [leaf(M)]
                    + [h + bulk(M) + pure(z) + pure(z ^ M) for z, h in cuts(M)]
                )

            pure_sender = pure(N)
            pure.cache_clear()
            sender = min(h + bulk(N) + recv(z) + recv(z ^ N) for z, h in cuts(N))
            pre = min(
                h
                + fee
                + 2 * bulk(N)
                + sum(recv(y) for m in (X, X ^ N) for b in (z, z ^ N) if (y := m & b))
                for X in F
                for z, h in cuts(N)
            )
            trial = []
            for j, X in enumerate(F):
                options = [
                    [(recv(m), 0)]
                    + [(r + bulk(m) + recv(z) + recv(z ^ m), z) for z, r in cuts(m)]
                    for m in (X, X ^ N)
                ]
                values = min(
                    (x + y + fee + bulk(N), j, a, b, bulk(X), bulk(N ^ X))
                    for (x, a), (y, b) in product(*options)
                    if a or b
                )
                trial.append(values)
            return [pure_sender, sender, pre, trial]

        menus.append(evaluate(cuts))
    control = min([recv(N)] + [x for menu in menus for x in menu[:3]])
    free = min(min(row[3]) for row in menus)
    literal = min(recv(N), free[0] + bulk(N))

    def charge(choice, d):
        # Prepaid prefix table for both flags. Uniform-payload packet,
        # full or terminal short. No silent codeword.
        u, v = choice[-2:]
        return choice[0] + 2 + (u + d - 1) // d + (v + d - 1) // d

    def first(choice):
        g = control - choice[0]
        if g <= 4:
            return 0
        l, r = 0, max(choice[-2:])
        while l + 1 < r:
            m = (l + r) // 2
            if charge(choice, m) < control:
                r = m
            else:
                l = m
        return r

    success = [
        (d, j, i, t, charge(t, d), charge(t, d - 1) if d > 1 else None)
        for j, menu in enumerate(menus)
        for i, t in enumerate(menu[3])
        if (d := first(t))
    ]
    best = min(success) if success else None
    return {
        "prior": w,
        "rows": A.E,
        "receiver": recv(N),
        "controls": menus,
        "minimum": control,
        "free": free,
        "literal": literal,
        "packet": best,
    }


def run(times=None, inputs=None):
    A = Price(5, 5, pools(5))
    H = address(0)[0]
    W = list(accumulate(H))
    _, calls1 = calls(57311, 0, sum(H), 2)
    fresh = [0] * 10
    for v in calls1:
        fresh[bisect_right(W, v) % 10] += 1
    priors = [[1] * 10, H[:10], fresh]
    panels = [weighted(A, w) for w in priors]
    assert [panels[0][q] for q in ("minimum", "literal")] == [28673, 28692] and panels[
        0
    ]["free"][0] == 28600
    scans = []
    for key, bits in [
        ("line-hit", [0, 0, 1]),
        ("line-miss", [1, 0, 1]),
        ("cycle-hit", [1, 0, 0, 0, 1]),
        (
            "cycle-miss",
            [
                int(b - a == 3)
                for a, b in [(i, j) for i in range(1, 6) for j in range(i + 1, 6)]
            ],
        ),
    ]:
        v = []
        for w in priors:
            W = w[: len(bits)]
            v.append([membership(W, bits, 4), alphabetic(W, bits, 4)])
        scans.append([key, bits, v])
    return {"panels": panels, "scans": scans}
