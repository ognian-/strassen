"""One and two stays, revisited through the endpoint quotient."""

from collections import Counter, defaultdict
from functools import cache

from ..sixtytwo.issued_pairs import V, fixed, inspect, selection, signature, xors
from ._write import emit
from .issued_four import Four


def projections(adj, n, allow):
    E = {i: sorted(adj[i] & set(V)) for i in V}

    def search(g, bits, r):
        left = n - len(g)
        if bits.bit_count() + left < 12:
            return
        if not left:
            if g[0] not in E[g[-1]]:
                return
            holes = set(V) - set(g)
            if len(holes) == 2 and max(holes) not in E[min(holes)]:
                return
            if any(
                g > L[h:] + L[:h]
                for L in (g, g[::-1])
                for h in range(n)
                if L[h] == g[0]
            ):
                return
            rev = [k for k in range(n) if g[k - 1] == g[(k + 1) % n]]
            if len(rev) <= allow:
                yield g, rev
            return
        for y in E[g[-1]]:
            t = len(g) > 1 and g[-2] == y
            if y >= g[0] and r >= t:
                yield from search(g + [y], bits | 1 << y, r - int(t))

    for i in V:
        yield from search([i], 1 << i, allow)


def visits(s):
    adj, D, z = s.env
    table = {}
    for h in inspect(adj, D, z)[0]:
        for j, y in enumerate(fixed(adj, D, z, h)):
            g = signature(y, D)
            m = [j % 2 ^ (j // 2 * (k % 2)) for k in range(14)]
            for k, i in enumerate(h):
                a, b = h[k - 1], h[(k + 1) % 14]
                u = s.labels[i][g & z[i]]
                for key in [(i, a, b, m[k - 1], m[k]), (i, b, a, m[k], m[k - 1])]:
                    assert table.setdefault(key, u) == u
    return table


def check(s, table, n, allow, e):
    M = (1 << (1 << n)) - 1
    bits = [
        (M // ((1 << (2 << j)) - 1)) * (((1 << (1 << j)) - 1) << (1 << j))
        for j in range(n)
    ]
    tb = [
        [
            (
                x,
                y,
                (bits[k - 1] if x else M ^ bits[k - 1])
                & (bits[k] if y else M ^ bits[k]),
            )
            for x in range(2)
            for y in range(2)
        ]
        for k in range(n)
    ]

    @cache
    def single(k, i, a, b):
        W = {s.base[i] ^ table[i, a, b, x, y]: v for x, y, v in tb[k]}
        assert len(W) == 4
        return W

    adj = s.env[0]
    stats = Counter()
    passes = []
    ends = Counter()
    calls = Counter()
    for g, rev in projections(adj, n, allow):
        w = sum(1 << p for p in {g[k] for k in rev})
        stats[len(rev)] += 1
        A = {i: {s.base[i]: M} for i in V}
        for k, i in enumerate(g):
            if w >> i & 1:
                continue
            B = single(k, i, g[k - 1], g[(k + 1) % n])
            if len(A[i]) == 1:
                A[i] = B
                continue
            q = defaultdict(int)
            for a, t in A[i].items():
                for b, r in B.items():
                    q[a ^ b ^ s.base[i]] |= t & r
            A[i] = q
        states = {w: M}
        pairs = sorted(s.pairs, key=lambda p: len(A[p[0]]) * len(A[p[1]]))
        for d, (i, j) in enumerate(pairs):
            c = (1 << i) | (1 << j)
            if c & w:
                continue
            good = xors(
                v & r
                for a, v in A[i].items()
                for b, r in A[j].items()
                if s.pure(i, j, a, b, e)
            )
            if good == M:
                continue
            new = {}
            for t, r in states.items():
                if t & c:
                    new[t] = new.get(t, 0) | r
                    continue
                if r & good:
                    new[t] = new.get(t, 0) | (r & good)
                if t.bit_count() < allow and (bad := r & ~good):
                    for p in i, j:
                        if p in g:
                            h = t | (1 << p)
                            new[h] = new.get(h, 0) | bad
            states = new
            if not states:
                ends[d] += 1
                break
        for t, r in states.items():
            calls[len(rev), t.bit_count()] += r.bit_count()
            if len(passes) < 40:
                passes.append([g, t, r.bit_count(), next(iter(selection(r)))])
    return {
        "paths": sorted(stats.items()),
        "exclusions": sorted(ends.items()),
        "cover": sorted(calls.items()),
        "examples": passes,
    }


def run():
    s = Four()
    table = visits(s)
    return {
        str(k): check(s, table, *k)
        for k in ((14, 1, 0), (14, 1, 2), (14, 2, 0), (16, 0, 0))
    }


if __name__ == "__main__":
    emit(run)
