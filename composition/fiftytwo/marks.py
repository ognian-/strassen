"""Factor all exchange subsets at the decision tree, retaining physical legality."""

from collections import defaultdict
from functools import cache

from ..fortyeight.marks import renew
from ..fortyeight.marks import run as source


def run(times, inputs):
    def examine(events, audit):
        _, _, nodes = audit()
        below = defaultdict(list)
        for t in nodes:
            if t:
                below[
                    max((p for p in nodes if t[: len(p)] == p and t != p), key=len)
                ].append(t)

        def combine(left, right):
            out = {}
            for (a, k, u), (x, p) in left.items():
                for (b, l, v), (y, q) in right.items():
                    state = max(a, b), k + l, tuple(sorted(u + v))
                    n, best = out.get(state, (0, None))
                    out[state] = n + x * y, min(best or p + q, p + q)
            return out

        @cache
        def walk(t, warm, cert, strict):
            _, _, x, need, keep, reset = nodes[t]
            out = {}
            for k in [keep, 3 - keep] if t in events else [keep]:
                if strict and (k & ~(warm | need) or need and not k):
                    continue
                q = (need | k) & warm & ~cert if reset else 0
                price = (
                    x.bit_count() + bool(k) + (need & ~warm).bit_count() + q.bit_count()
                )
                marks = tuple((t, i) for i in range(2) if q >> i & 1)
                children = {(0, 0, ()): (1, ())}
                for p in below[t]:
                    children = combine(
                        children, walk(p, k, renew(cert, warm, k, reset, 2), strict)
                    )
                for (h, m, D), (n, L) in children.items():
                    tag = (price + h, m + int(k != keep), marks + D)
                    count, best = out.get(tag, (0, None))
                    row = ((t,) if k != keep else ()) + L
                    out[tag] = count + n, min(row, best if best is not None else row)
            return out

        result = []
        for strict in (False, True):
            table = walk((), 1, 0, strict)
            total = sum(x for x, _ in table.values())
            assert strict or total == 2 ** len(events)
            rows = []
            for n in range(len(events) + 1):
                W = [(h, M, x, p) for (h, k, M), (x, p) in table.items() if k == n]
                if not W:
                    continue
                allowed = [r for r in W if r[0] <= 18]
                common = (
                    set.intersection(*(set(M) for _, M, _, _ in allowed))
                    if allowed
                    else set()
                )
                best = min(([len(M), h, p, M] for h, M, _, p in allowed), default=None)
                if best:
                    h, L, N = audit(exchange=best[2])
                    if strict:
                        assert all(
                            not k & ~(w | need) and (not need or k)
                            for w, _, _, need, k, _ in N.values()
                        )
                    assert h == best[1] and sum(q.bit_count() for p, q in L) == best[0]
                rows.append(
                    [
                        n,
                        sum(x for _, _, x, _ in W),
                        sum(x for _, _, x, _ in allowed),
                        min(r[0] for r in W),
                        sorted(common),
                        best,
                    ]
                )
            common = set.intersection(*({tuple(x) for x in r[4]} for r in rows if r[2]))
            private = [
                (
                    p,
                    nodes[p],
                    [(t, nodes[t]) for t in nodes if p[: len(t)] == t and t != p],
                )
                for p, i in sorted(common)
            ]
            result.append(
                {
                    "legal": strict,
                    "total": total,
                    "states": len(table),
                    "rows": rows,
                    "common": sorted(common),
                    "ancestors": private,
                }
            )
        return result

    return source(times, inputs, examine)
