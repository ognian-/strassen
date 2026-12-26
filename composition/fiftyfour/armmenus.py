"""Common menus for the historical cube with a disclosed one-bit installation error."""

from itertools import combinations

from ._armbook import Repairs, indices, sources
from .common import old


def four(rows, d):
    for W in combinations(rows, 4):
        if all((x ^ y).bit_count() > 2 * d for x, y in combinations(W, 2)):
            return W
    raise AssertionError


def run(times, inputs):
    p = Repairs()
    S = sources()
    P = old("dispatch")
    K = frozenset(map(tuple, P["splits"]))
    mandatory = frozenset(map(tuple, P["mandatory"]))
    U = list(map(tuple, P["optional"]))
    opts = []
    for f, A in enumerate(P["advice"]):

        def price(I, w, K=K, mandatory=mandatory, U=U, f=f):
            W = mandatory | {U[i] for i in indices(w)}
            assert p.p.audit(K, frozenset(W)) == 1010
            return sum(
                1
                for t, L, R in I
                for i, h in enumerate(p.p.H[t])
                for j, z in enumerate(h)
                if (f or i < 246) and (([i, j] in R) != ((t, i, j) in W))
            )

        histories = []
        absolute = []
        complete = set()
        for i, m, v, h in A["rows"]:
            _, _, _, live = p.source(S[i])
            assert price(S[i], h) == m
            B = sum(1 << j for j, z in enumerate(U) if p.id[z] & live and v >> j & 1)
            # Each source has a sealed, initially correct mandatory bit.
            assert any(
                r in mandatory
                and p.id[r] & live
                and (f or r[1] < 246)
                and [r[1], r[2]] in next(R for t, L, R in S[i] if t == r[0])
                for r in mandatory
            )
            for x in [h] + [h ^ 1 << j for j in indices(B)]:
                histories.append((i, v, x))
                if i >= 8:
                    complete.add(x)
        assert all(any(not (x ^ y) & v for y in complete) for i, v, x in histories)
        first = sorted(complete)
        # One more mismatch than for the clean menu. Give sharp packings.
        rows = []
        for d, n, W in [
            [0, len(first), first],
            *[[q + 1, c, L] for q, c, L in A["excess"]],
        ]:
            D = (
                first
                if d == 0
                else four(first, d)
                if n == 4
                else max(
                    combinations(first, 2), key=lambda p: (p[0] ^ p[1]).bit_count()
                )
            )
            assert all(
                (x ^ y).bit_count() > 2 * (d if n > 1 else d - 1)
                for x, y in combinations(D, 2)
            )
            assert all(
                min(((x ^ y) & v).bit_count() for y in W) <= d for i, v, x in histories
            )
            for y in W:
                price(S[8], y)
            rows.append([d, n, W, D])
        for a, b, W in A["absolute"]:
            worst = max(min(price(S[i], w) for w in W) for i, _, v, h in A["rows"])
            assert a == worst
            absolute.append([a + 1, b, W])
        opts.append(
            {
                "horizon": f,
                "clean": A["excess"],
                "absolute_at_one": absolute,
                "regret_at_one": rows,
                "histories": len(histories),
            }
        )
    return {"menus": opts, "physical": p.p.audit.cache_info().currsize}
