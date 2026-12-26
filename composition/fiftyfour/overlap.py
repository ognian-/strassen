"""Price joint retention over all the minimal two-window permissions."""

from collections import Counter
from functools import cache

from ..fiftythree._expiry import actual, physical
from ..fortyseven.common import get
from ..thirtytwo.returns import solve
from ._clauses import catalog, contains, price
from ._tworange import positions
from .common import old


def audit(rows, path, c):
    peak = 0
    cost = 0
    detail = []
    for i, (t, _) in enumerate(rows):

        def expired(x, t=t):
            return t > abs(x) - 8

        stored = sum(k for x, k in path[max(0, i - 1) :] if expired(x))
        read = [16 - k for x, k in path[max(0, i - 1) : i + 1] if expired(x)]
        peak = max(peak, stored + len(read))
        assert not read or t >= 50
        cost += sum(read)
        detail.append([t, stored, len(read), sum(read)])
    assert peak <= c
    return cost, detail


def run(times, inputs):
    A = catalog(get("rangebook", inputs))
    T = get("rangevalid", inputs)
    _, _, _, peak, pool = physical()

    @cache
    def offer(moves, c):
        rows = actual(positions(moves))
        bill, path, _ = solve(rows, pool, peak + c - 2)
        value, _detail = audit(rows, path, c)
        assert bill == value
        return bill, path

    scopes = sorted({w for k, w, p, m in A})
    candidate = set(T["valid"])
    chosen = {}
    repair = []
    counts = Counter()
    for w in scopes:
        L = [j for j, (k, r, _, _) in enumerate(A) if contains(w, r)]
        line = []
        for c in (2, 3):
            lower = min(price(A[j][0], c) for j in L)
            P = sorted((price(A[j][0], c), j) for j in L if j in candidate)
            for _, j in P:
                value, path = offer(A[j][3], c)
                assert value >= lower, (w, lower, value, j)
                if value == lower:
                    break
            else:
                raise AssertionError((w, c, lower, P[:6]))
            line.append([lower, j])
            chosen[c, j] = path
        counts[tuple(z[0] for z in line)] += 1
        repair.append([w, line])
    controls = []
    for w in (0, 1):
        H = old("boxes")[w][3]
        L = []
        for idx in (0, len(H["layouts"]) - 1):
            m, rows = H["layouts"][idx]
            v = tuple(map(tuple, m))
            assert actual(positions(v)) == rows
            Q = []
            for c, _, _, _, prices in H["bills"]:
                price0, path = offer(v, c)
                assert price0 == prices[idx]
                Q.append([price0, path, audit(rows, path, c)[1]])
            L.append([m, Q])
        controls.append(L)
    return {
        "permissions": repair,
        "winners": sorted(chosen.items()),
        "counts": sorted(counts.items()),
        "controls": controls,
    }
