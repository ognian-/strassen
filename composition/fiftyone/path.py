"""Bipartite exchange paths and live partial sums in physical column order."""

import json
from itertools import product

from .persistent import (
    SH,
    check,
    children,
    cut,
    cuts,
    host,
    indices,
    join,
    profile,
    routes,
)


def live(w, k):
    total = len(w)

    def union(a):
        s = 0
        for t in a:
            s |= t
        return s

    return max(
        (union(w[:i]) & union(w[i:])).bit_count() + min(k - i % k, total - i)
        for i in range(total)
    )


def run(times, inputs):
    log = json.loads((inputs / "persistent.json").read_text())
    T = host()
    p = T[16]
    z = tuple(log["end"])
    c, _, G = routes(SH, T, 1, 2, *cuts[1:])
    rows = []
    for n in (2, 3, 4, 8, 16):
        sh, S = join(SH, [T] * n, p, True)
        check(sh, S)
        for d in (0, 1, 2):
            a, U = cut(sh, S, d) if d else (sh, S)
            assert profile(a, U) == [[len(U)]] * 3
        if n <= 3:
            H = routes(sh, S, 1, 2, *cuts[1:])[-1]
            for group, R in zip(G, H):
                assert set(R) == {
                    join(c, v, z, True)[1] for v in product(group, repeat=n)
                }

        def shift(m, i, n=n):
            return sum(1 << (j % 4 + i * 4 + n * 4 * (j // 4)) for j in indices(m))

        costs = []
        for group, r in zip(G, log["one"]):
            v = min(group)
            trials = []
            for path in (True, False):
                a, U = join(c, [v] * n, z, path)
                check(a, U)
                assert profile(a, U) == [[len(U)]] * 3 and not list(children(U))
                widths = []
                for k, (_, word, _) in enumerate(r[0][1], 1):
                    assert sorted(word) == sorted(x[2] for x in v)
                    seq = []
                    for i in range(n):
                        L = [shift(t, i) for t in word]
                        if i % 2 == 0 if path else i == 0:
                            j = L.index(shift(z[2], i))
                            for h in [i - 1, i + 1] if path else range(1, n):
                                if 0 <= h < n:
                                    L[j] |= shift(z[2], h)
                        seq += L
                    assert sorted(seq) == sorted(t[2] for t in U)
                    widths.append(live(seq, k))
                trials.append(widths)
            costs.append([len(v), trials])
        rows.append([n, costs])
    return rows
