"""Timing-independent Pareto curves with optional lookup after a bought prefix."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import chain

from ..fiftythree.pencils import units
from ..fortyseven.common import get
from .screenstacks import CAPS


def add(items):
    return sum((Counter(dict(v)) for v in items), Counter())


def visitation(hist):
    return [sum(c for a, c in hist.items() if a & m == m) for m in range(128)]


def prefixes(T):
    D = [(0, ())]
    for m in range(1, 127):
        opts = []
        for i in units(m):
            p = m ^ (1 << (i - 1))
            cost, order = D[p]
            opts.append((cost + T[p], order + (i,)))
        D.append(min(opts))
    return D


def last(H, w):
    @cache
    def solve(p):
        if p.bit_count() == 6:
            return 0, ()
        options = []
        for i in units(127 ^ p):
            cost, tail = solve(p | (1 << (i - 1)))
            options.append((cost, (i,) + tail))
        best = min(options)
        return best[0] + sum(c for u, c in H.items() if p & u == p), best[1]

    result = solve(w)
    solve.cache_clear()
    return result


def entries(lanes, j):
    hist = add(l["total"] for l in lanes)
    T = visitation(hist)
    Q = prefixes(T)
    best = min(Q[k] for k in range(127) if k.bit_count() == 6)
    assert best == last(hist, 0)
    # row fields: questions including direct tests, accesses, writes,
    # bank (2 means no cache), prefix, suffix ('D' means direct).
    A = [(best[0], 0, 0, 2, best[1], ()), (15 * T[0], 0, 0, 2, (), "D")]
    for w in range(127):
        base, pre = Q[w]
        for s in (0, 1):
            H = Counter()
            for l in lanes:
                row = l["rows"][6 * w + 2 * j + s]
                H.update(dict(zip(row[4::2], row[5::2], strict=True)))
            missed = sum(H.values())
            post, suffix = last(H, w)
            a = (T[w], missed, s, pre)
            A.extend(((base + post, *a, suffix), (base + 15 * missed, *a, "D")))
    return A


def fee(a, p, x):
    return a[0] + p * a[1] + x * a[2]


def best(A, p, x):
    return min(A, key=lambda a: (fee(a, p, x), a[2], a[1], a[3], a[4], str(a[5])))


def envelope(A, p):
    # Slopes decrease from left to right. Endpoints prefer fewer writes.
    winners = {}
    for a in A:
        m = a[2]
        if m not in winners:
            winners[m] = a
        else:
            winners[m] = best((winners[m], a), p, 0)
    hull = []
    for m, a in sorted(winners.items(), reverse=True):
        low = F(0)
        while hull:
            b = hull[-1][1]
            low = F(fee(a, p, 0) - fee(b, p, 0), b[2] - m)
            if low > hull[-1][0]:
                break
            hull.pop()
        hull.append((low if hull else F(0), a))
    for k, (lo, a) in enumerate(hull):
        assert a == best(A, p, lo)
        x = lo + 1 if k + 1 == len(hull) else (lo + hull[k + 1][0]) / 2
        assert a == best(A, p, x)
    assert hull[-1][1][2] == min(a[2] for a in A)
    return [[str(lo), a] for lo, a in hull]


def report(A):
    forced = [a for a in A if a[3] != 2]
    direct = [a for a in A if a[5] == "D"]
    result = []
    for p in (1, 0):
        scope = []
        for group in (A, forced, direct):
            hull = envelope(group, p)
            b = best(group, p, 1)
            scope.append((hull, b, fee(b, p, 1)))
        # Every order, with or without filtering.
        result.append([p, scope])
    return result


def joint(groups):
    # Compare one fixed choice to two different choices at every breakpoint.
    out = []
    for p in (1, 0):
        envelopes = [envelope(A, p) for A in groups]
        bounds = sorted(
            {F(x) for x, _ in chain.from_iterable(envelopes)} | {F(0), F(1)}
        )
        row = []
        for x in bounds:
            bills = [fee(best(A, p, x), p, x) for A in groups]
            gap = bills[2] - sum(bills[:2])
            assert gap >= 0
            row.append([str(x), str(gap)])
        out.append([p, row])
    return out


def run(times, inputs):
    S = get("screenstacks", inputs)["lanes"]
    result = []
    for j, c in enumerate(CAPS):
        groups = [entries(L, j) for L in ([S[0]], [S[1]], [S[2]], S[1:])]
        result.append([c, [report(A) for A in groups], joint(groups[1:])])
    return {"byCapacity": result}
