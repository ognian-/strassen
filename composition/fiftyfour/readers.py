"""Achievable price frontiers for a physical reader with an extra date."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftythree.overlaps import conflicts, edit
from ..fiftytwo.protocols import codes
from .common import old


def pareto(rows):
    out = []
    for r in sorted(rows):
        if not out or r[1] < out[-1][1]:
            out.append(r)
    return tuple(out)


def price(H, P, E, stop, depth, padding):
    @cache
    def ok(S):
        return all(S & e != e for e in E)

    @cache
    def N(x, y, d):
        return (2 * (d + padding) + 1) * x.bit_count() + y.bit_count()

    @cache
    def legal(x, y, d):
        if ok(x | y):
            return True
        return d > 0 and bool(edges(x, y, d))

    @cache
    def edges(x, y, d):
        out = []
        for j, p in enumerate(P):
            children = tuple((x & m, (y & m) | (x & ~m), d - 1) for m in (~p, p, 0))
            if all(legal(*v) for v in children):
                assert sum(N(*v) for v in children) == N(x, y, d)
                out.append((j, children))
        return out

    assert legal(H, 0, depth)
    assert len(P) == len(set(P))
    rows = []
    for A, B in product(codes(len(P) + stop), codes(3)):

        @cache
        def visit(x, y, d, A=A, B=B):
            n = N(x, y, d)
            if not d or not n:
                return ((0, 0, ()),)
            if stop and ok(x | y) and A[-1] <= min(A) + min(B):
                return ((A[-1], n * A[-1], ()),)
            proposals = []
            if stop and ok(x | y):
                proposals.append((A[-1], n * A[-1], ()))
            for j, U in edges(x, y, d):
                W = [visit(*v) for v in U]
                for opt in product(*W):
                    costs = [A[j] + B[b] for b in range(3)]
                    peak = max(l + w[0] for l, w, v in zip(costs, opt, U) if N(*v))
                    total = sum(l * N(*v) + w[1] for l, w, v in zip(costs, opt, U))
                    proposals.append((peak, total, (P[j], tuple(w[2] for w in opt))))
            return pareto(proposals)

        for peak, total, t in visit(H, 0, depth):
            rows.append((peak, total, A, B, t))
        visit.cache_clear()
    return pareto(rows)


def replay(H, P, E, stop, depth, padding, result):
    peak, total, A, B, tree = result
    paid = []
    terminal = {}
    count = Counter()
    for i in range(H.bit_length()):
        if not H >> i & 1:
            continue
        for e in range(2 * (depth + padding) + 1):
            v = tree
            replies = []
            fee = 0
            for t in range(depth):
                if not v:
                    assert stop
                    fee += A[-1]
                    break
                q, U = v
                b = q >> i & 1
                if e == 2 * t:
                    b ^= 1
                if e == 2 * t + 1:
                    b = 2
                fee += A[P.index(q)] + B[b]
                replies.append(b)
                v = U[b]
            paid.append(fee)
            count[len(replies)] += 1
            key = tuple(replies)
            terminal[key] = terminal.get(key, 0) | (1 << i)
    assert all(S & e != e for e in E for S in terminal.values())
    assert max(paid) == peak and sum(paid) == total
    return sorted(count.items())


def run(times, inputs):
    logs = []
    for h, i, w, c, E, banks in old("overlaps")["cases"]:
        assert list(conflicts(h, c)) == E
        H = h | 32
        L = edit(i, w)
        rows = []
        for mask, d, free, stop in banks:
            P = tuple(p for j, p in enumerate(L) if mask >> j & 1)
            assert d[1] == 5
            for symbol in (False, True):
                for horizon, pad in ((5, 0), (5, 1), (6, 0)):
                    z = price(H, P, E, symbol, horizon, pad)
                    if horizon == 5 and not pad:
                        assert list(z[0][:2]) == (stop if symbol else free)[:2]
                    for point in z:
                        dates = replay(H, P, E, symbol, horizon, pad, point)
                        rows.append([mask, int(symbol), horizon, pad, *point, dates])
        logs.append([h, i, w, c, rows])
    return logs
