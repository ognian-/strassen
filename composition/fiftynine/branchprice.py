"""A small check on the revised buffer proof and both kinds of late error."""

from collections import Counter
from itertools import product
from math import isqrt

from ..fiftysix.roundlimit import batch, patterns


def run_read(n, B, answer):
    K = max(4, isqrt(B))
    L = (5 * B + 3) // 4
    h = L + K
    assert B >= 6

    def clean(w, k):
        count = min(n - len(w), max(0, k))
        a, b = divmod(n - len(w) - count, 5)
        for g in [1] * count + [2, 3] * a + [1] * b:
            r = answer(batch(w, g, False), "truth")
            w += next(z for z, v in patterns(g).items() if v == r)
        return w, True

    w = ""
    d = s = 0
    chain = 2
    while True:
        finish = n - len(w) < h
        if d and (finish or d >= B + L):
            i = len(w) - d
            k = min(L, d)
            assert n - len(w) >= k
            r = answer(
                tuple(w[:u] + "1" for u in range(i, i + k)),
                "final" if finish else "partial",
            )
            if r != tuple(map(int, w[i : i + k])):
                reserve = 2 * d - s + k
                assert reserve <= d + k <= n - i
                return clean(w[:i], reserve)
            d -= k
            s -= k
            chain = 2
            continue
        if finish:
            break
        assert d <= s and d < B + L
        use = s >= B and d > s - 4
        g = chain if use else 1 if s < B else 2 if s == B else 3
        P = batch(w, g, use)
        assert len(P) <= s + 1
        r = answer(P, "chain" if use else "full")
        chain = 2
        if use:
            if -1 in r or sum(r) > 1:
                return clean(w, 1)
            if not any(r):
                u = "0" * g
                chain = min(K, 2 * g)
            else:
                u = "0" * r.index(1) + "1"
        else:
            u = next((x for x, v in patterns(g).items() if v == r), None)
            if u is None:
                return clean(w, 1)
        w += u
        s += 2 * len(u) - len(P)
        d = len(u) - u.rfind("1") if "1" in u else d + len(u)
        assert d <= s and d < B + L + K and s >= min(B, len(w))
    while len(w) < n:
        a, b = answer((w + "1", w + "1"), "pair")
        if a != b or a < 0:
            return clean(w, n - len(w))
        w += str(a)
    return w, False


def check(t, b, stats):
    n = len(t)

    def trial(which=-1, invalid=0):
        k = g = 0

        def ask(P, mode):
            nonlocal k, g
            R = [int(t.startswith(x)) for x in P]
            if k <= which < k + len(P):
                stats[mode, invalid] += 1
                j = which - k
                R[j] = -1 if invalid else 1 - R[j]
            k += len(P)
            g += 1
            return tuple(R)

        w, spent = run_read(n, b, ask)
        assert w == t and k + (4 if spent else 7) <= 2 * n + 7
        return k, g

    m, peak = trial()
    for pos in range(m):
        for invalid in [0, 1]:
            peak = max(peak, trial(pos, invalid)[1])
    return peak


def run(times=None, inputs=None):
    stats = Counter()
    maxima = []
    for n, b in ((7, 6), (44, 6), (81, 7)):
        cases = (
            map("".join, product("01", repeat=n))
            if n == 7
            else (
                "0" * n,
                "1" * n,
                ("001" * n)[:n],
                ("01" * n)[:n],
                "0" * (n - 1) + "1",
            )
        )
        maxima.append([n, b, max(check(t, b, stats) for t in cases)])
    return {"maxima": maxima, "faults": sorted([*k, z] for k, z in stats.items())}
