"""Natural read-slot counts and minimal adaptive queries, including conditional exceptions."""

from collections import Counter

from ..fortyseven.common import get
from ._clauses import Table, recover
from ._counttree import depth, flag, panel
from ._cutcounts import Prefixes
from .countpanels import channels


def repair(Y, f, needs, g):
    if not g:
        return 14, Y[f]
    b = 1 << (needs[0][0] - 2)
    u = Y[f + 2 * b]
    # Remove the known occupied position. Restore either literal by
    # picking cross alone whenever the cross is known to be present.
    truth = sum(
        1 << x for x in range(1 << 13) if u >> ((x & (b - 1)) + (x & -b) * 2) & 1
    )
    return 13, truth


def solves(Q, y, strata):
    n = Q.n
    a, _b, p, *_ = Q.solve([y])
    lines = []
    peak = [len(p), 0, 0]
    for t, M in enumerate(strata):
        if not y & M or not M & ~y:
            lines.append(int(bool(y & M)))
            continue
        _, _, P, *_ = Q.solve([y & M])
        k = len(P)
        assert k <= len(p)
        d = k
        opts = []
        tree = None
        if d == 5:
            tree, z = panel(n, y, t, 4, [0] + [j + 1 for j in a])
            assert tree is not None
            opts.append([4, z, True])
            d = 4
        while d > 2:
            u, z = panel(n, y, t, d - 1)
            opts.append([d - 1, z, u is not None])
            if u is None:
                break
            tree = u
            d -= 1
        if tree is not None:
            queries = []
            for x in range(1 << n):
                if x.bit_count() != t:
                    continue
                q, v = depth(tree, x)
                assert v == y >> x & 1
                queries.append(q)
            assert max(queries) == d
        peak[1] = max(k, peak[1])
        peak[2] = max(d, peak[2])
        lines.append([P, d, opts, tree])
    return {"size": n, "peak": peak, "panel": p, "totals": lines}


def run(times, inputs):
    M = get("twoblocks", inputs)["classes"]
    T = Table()
    Q = {n: Prefixes(n) for n in (13, 14)}
    strata = {
        n: [
            sum(1 << x for x in range(1 << n) if x.bit_count() == t)
            for t in range(n + 1)
        ]
        for n in Q
    }
    V = {}
    cases = []
    refs = []
    C = Counter()
    for i, L in enumerate(M):
        S = recover(L, T)
        F = flag(S, T)
        Y = channels(S)
        rows = []
        for f in (0, 1):
            for g in range(1 + len(F)):
                n, truth = repair(Y, f, F, g)
                if (n, truth) not in V:
                    V[n, truth] = len(cases)
                    cases.append(solves(Q[n], truth, strata[n]))
                j = V[n, truth]
                rows.append([f, g, j])
        peak = tuple(
            map(max, zip(*(cases[j]["peak"] for _, _, j in rows), strict=True))
        )
        C[F[0][0] if F else 0, *peak] += L["permissions"]
        refs.append([F, rows, peak])
    return {"permissions": sorted(C.items()), "references": refs, "cases": cases}
