"""Evaluate all possible penalty coalitions as Boolean bits, no endpoint sets."""

from functools import cache
from itertools import permutations

from ..fortyseven.common import past


def price(case, told):
    w, h, a, b, f = case
    origin = "A" * a + "B" * b + "C" * f + "W"
    J = range(len(origin) - 1)
    bits = [sum(1 << j for j in range(2048) if j & (1 << i)) for i in range(11)]
    actions = []

    @cache
    def allowed(t, L):
        z = w[max(0, t - h + 1) : t + 1]
        return [
            v
            for v in permutations(range(len(L)), len(z))
            if all(L[y] in (x, "C", "W") for x, y in zip(z, v, strict=True))
        ]

    def move(P, R):
        return sum(1 << i for i, x in enumerate(P) if x != R[i])

    def meet(A, maximize):
        # Entries as (ordinary cost, costly coalitions).
        v, m = A[0]
        for x, y in A[1:]:
            if x == v:
                m = m | y if maximize else m & y
            elif (x > v) == maximize:
                v, m = x, y
        return v, m

    def choose(K, t):
        out = [meet([x[i] for x in K], False) for i in (0, 1)]
        if t == 0:
            actions.extend(
                [k, [v[0] for v in z], [int(bool(v[1] >> 144 & 1)) for v in z]]
                for k, z in enumerate(K)
            )
        return out

    def add(out, m, d):
        return [
            (out[i][0] + (d if i == 0 else d & ~m).bit_count(), out[i][1])
            for i in (0, 1)
        ]

    @cache
    def serve(t, P, m, L, k, date):
        if t == len(w):
            return [(0, bits[k])] * 2
        K = []
        for R in allowed(t, L):
            if k == 0 and R[:-1] != P:
                continue
            d = move(P, R)
            K.append(add(answer(t, R, m | d, L, k, date), m, d))
        return choose(K, t)

    def advance(t, P, m, L, k, date):
        j = int(len(P) == h)
        return serve(t + 1, P[j:], m >> j, L, k, date)

    @cache
    def damaged(t, P, m, L, k, date):
        out = []
        for R in allowed(t, L):
            d = move(P, R)
            out.append(add(advance(t, R, m | d, L, k, date), m, d))
        return choose(out, -1)

    @cache
    def answer(t, P, m, L, k, date):
        A = []
        if date[0] != t:
            A.append(advance(t, P, m, L, k, date))
        if not k:
            dates = (
                [(-1, -1)]
                if not told
                else [(-2, -1)] + [(r, j) for r in range(t + 1, len(w)) for j in J]
            )
            for i in J:
                if L[i] != "C":
                    continue
                for c, z in enumerate("AB", 1):
                    for cal in dates:
                        A.append(damaged(t, P, m, L[:i] + z + L[i + 1 :], c, cal))
        elif k < 3:
            for i in J:
                if date in ((-1, -1), (t, i)):
                    j = 3 if L[i] != origin[i] else "ABC".index(L[i])
                    A.append(
                        damaged(
                            t,
                            P,
                            m,
                            L[:i] + "_" + L[i + 1 :],
                            3 + 4 * (k - 1) + j,
                            (-2, -1),
                        )
                    )
        return [meet([x[i] for x in A], True) for i in (0, 1)]

    A = serve(0, (), 0, origin, 0, (-1, -1))
    out = []
    for v, z in A:
        H = []
        for j in range(2048):
            if z >> j & 1 and not any(u & j == u for u in H):
                H.append(j)
        out.append([v, H, z.bit_count()])
    for fn in (serve, damaged, allowed, answer):
        fn.cache_clear()
    return out, actions


def run():
    data = []
    for i, rec in enumerate(past(56, "armrepair")["cases"]):
        mask = sum(1 << v[0] for v in rec["endpoints"])
        rows = []
        for name in ("hidden", "told"):
            a = rec[name]
            obs = []
            if i in (0, 6, 7):
                answers, acts = price(rec["case"], name == "told")
                for j, (v, H, _) in enumerate(answers):
                    assert v == a[j]
                    assert sorted(1 << u for u in a[3 + j]) == [
                        h for h in H if h.bit_count() == 1
                    ]
                obs = [answers, acts]
            rows.append([a[:2], a[3:5], obs])
        data.append([i, mask.bit_count(), rows])
    return data
