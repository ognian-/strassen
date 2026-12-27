"""Install a single book. Reveal which bank is legal just after the first answer."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyfour.common import old
from ..fiftyfour.readers import pareto, replay
from ..fiftythree.overlaps import conflicts, edit
from ..fiftytwo.protocols import codes
from ..fortyseven.common import past


def profile(H, P, E, bank, A, B, depth, pad):
    stop = len(A) > len(P)

    def N(x, y, d):
        return (2 * (d + pad) + 1) * x.bit_count() + y.bit_count()

    @cache
    def legal(x, y, d):
        return all((x | y) & e != e for e in E) or bool(d and edges(x, y, d))

    @cache
    def edges(x, y, d):
        out = []
        for i, p in enumerate(P):
            if not bank >> i & 1:
                continue
            children = tuple((x & m, (y & m) | (x & ~m), d - 1) for m in (~p, p, 0))
            if all(legal(*v) for v in children):
                out.append((i, children))
        return out

    @cache
    def price(x, y, d):
        n = N(x, y, d)
        if not n or not d:
            return ((0, 0, ()),)
        rows = []
        if stop and all((x | y) & e != e for e in E):
            rows.append((A[-1], n * A[-1], ()))
            if A[-1] <= min(A) + min(B):
                return tuple(rows)
        for i, v in edges(x, y, d):
            rows.extend(join(i, v))
        return pareto(rows)

    def join(i, v):
        q = [N(*z) for z in v]
        fees = [A[i] + a for a in B]
        for children in product(*(price(*z) for z in v)):
            peak = max(fees[j] + u[0] for j, u in enumerate(children) if q[j])
            total = sum(fees[j] * q[j] + u[1] for j, u in enumerate(children))
            yield peak, total, (P[i], tuple(u[2] for u in children))

    result = {i: pareto(join(i, v)) for i, v in edges(H, 0, depth)}
    for fn in (price, legal, edges):
        fn.cache_clear()
    return result


def compare(h, i, w, c, E, banks, stop, d, pad):
    P = edit(i, w)
    assert E == list(conflicts(h, c)) and len(set(P)) == 3
    H = h | 32
    pairs = list(combinations(banks, 2))
    options = {(p, j): [] for p in pairs for j in (0, 1)}
    for A, B in product(codes(3 + stop), codes(3)):
        R = {b: profile(H, P, E, b, A, B, d, pad) for b in banks}
        for u, v in pairs:
            assert u | v == 7
            for a, x in R[u].items():
                for b, y in R[v].items():
                    for U, V in product(x, y):
                        r = (max(U[0], V[0]), U[1] + V[1], A, B, U, V)
                        options[(u, v), 0].append(r)
                        if a == b:
                            options[(u, v), 1].append(r)
    outputs = {}
    for key, rows in options.items():
        valid = pareto(rows)
        for _, _, A, B, X, Y in valid:
            for bank, (peak, total, tree) in zip(key[0], (X, Y)):

                def walk(t, bank=bank):
                    if t:
                        assert bank >> P.index(t[0]) & 1
                        for z in t[1]:
                            walk(z)

                walk(tree)
                replay(H, P, E, stop, d, pad, (peak, total, A, B, tree))
        outputs[key] = valid
    return outputs


def trial():
    for k, (h, i, w, c, E, cases) in enumerate(old("overlaps")["cases"]):
        banks = tuple(v[0] for v in cases)
        if len(banks) < 2:
            continue
        for stop in (0, 1):
            for d, pad in [(5, 0), (5, 1), (6, 0)]:
                yield k, stop, d, pad, compare(h, i, w, c, E, banks, stop, d, pad)


def run(times, inputs):
    logs = []
    out = Counter()
    r = past(54, "readers")
    for k, stop, d, pad, m in trial():
        tab = r[k][-1]
        for (u, v), mode in sorted(m):
            if mode:
                continue
            X, Y = m[(u, v), 0], m[(u, v), 1]

            def best(b, stop=stop, d=d, pad=pad, tab=tab):
                return [q[4:6] for q in tab if q[:4] == [b, stop, d, pad]]

            early = pareto(
                (max(x, z), y + w) for (x, y), (z, w) in product(best(u), best(v))
            )
            free, late = tuple(tuple(r[:2]) for r in X), tuple(tuple(r[:2]) for r in Y)
            out[stop, d, pad, bool(Y), free != early, free != late] += 1
            logs.append([k, u, v, stop, d, pad, early, free, late])
    return {"fronts": logs, "counts": [[*t, v] for t, v in sorted(out.items())]}
