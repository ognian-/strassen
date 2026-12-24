"""A common optimal action for a whole belief or a paid readiness read."""

from functools import cache

from ..fortysix.compiler import graph, model, plan
from .common import old, past


def run(times, inputs):
    p = plan(past(45, "third")["cases"][1874][1:])
    _full, L, E, V = graph(p)

    @cache
    def good(m):
        return {
            i: y
            for i, y in E(m)
            if V(y)[2] + sum(max(0, len(L(m)) - k) for k in (14, 15)) == V(m)[2]
        }

    @cache
    def solve(B):
        if len(B) == 1:
            return (0, 0, 0, ())
        choices = []
        for i in sorted(set.intersection(*(set(good(x)) for x in B))):
            a, b, c, t = solve(tuple(good(x)[i] for x in B))
            if a < 999:
                choices.append((a, b, c - 1, ("do", i, t)))
        for i in sorted(set.union(*(set(dict(E(x))) for x in B))):
            P = tuple(x for x in B if i in dict(E(x)))
            Q = tuple(x for x in B if x not in P)
            if not Q:
                continue
            u, v = solve(P), solve(Q)
            if max(u[0], v[0]) < 999:
                choices.append(
                    (
                        1 + max(u[0], v[0]),
                        len(B) + u[1] + v[1],
                        0,
                        ("ask", i, u[3], v[3]),
                    )
                )
        return min(choices, default=(999, 999, 0, ()))

    @cache
    def splits(B):
        # Exhaust the zero-read prefixes, since a common action need not
        # be postponed until after the first question.
        pending = [B]
        visited = {B}
        cuts = set()
        for G in pending:
            for i in set.union(*(set(dict(E(x))) for x in G)):
                yes = tuple(x for x in G if i in dict(E(x)))
                no = tuple(x for x in G if i not in dict(E(x)))
                if no:
                    cuts.add((i, yes, no))
            for i in set.intersection(*(set(good(x)) for x in G)):
                s = tuple(good(x)[i] for x in G)
                assert len(set(s)) == len(B)
                if s not in visited:
                    pending.append(s)
                    visited.add(s)
        return len(pending), sorted(cuts)

    @cache
    def possible(B, d):
        if len(B) > 1 << d:
            return False
        if len(B) == 1:
            return True
        return any(
            possible(L, d - 1) and possible(R, d - 1) for _, L, R in splits(B)[1]
        )

    from collections import Counter

    out = []
    ops = model(p, 0)[0]
    width = max(ops).bit_length()
    for B, _, ref in old("eml"):
        if len(B) != 7:
            continue
        B = tuple(B)
        full = solve(B)
        assert full[:2] == tuple(ref[:2])
        size, cuts = splits(B)
        C = Counter(
            (len(L), len(R), possible(L, 2), possible(R, 2)) for i, L, R in cuts
        )
        assert possible(B, full[0]) and not possible(B, full[0] - 1)
        opts = []
        for m in range(1, 1 << 6):
            J = tuple(x for j, x in enumerate(B) if m >> j & 1)
            K = tuple(x for j, x in enumerate(B) if not m >> j & 1)
            A, D = solve(J), solve(K)
            if max(A[0], D[0]) < 999:
                opts.append([max(A[0], D[0]), A[1] + D[1], m, A[3], D[3]])
        opt = min(opts)
        charged = [
            [r * (width + 1) + f, a * (width + 1) + f * len(B)]
            for r, a, f in [(*full[:2], 0), (*opt[:2], 1)]
        ]
        out.append([B, size, sorted(C.items()), width, full, opt, charged])
    return out
