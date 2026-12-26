"""Independent physical version and expiry checks for the eight board pairs."""

from collections import defaultdict
from functools import cache
from itertools import combinations

from ..fiftythree._wrap import empty, graph, subsets
from ..fortyfive.rotations import run as boards


def instances(times, inputs):
    T = []

    def save(*args):
        T.append(args)
        return [0] * 3

    assert len(boards(times, inputs, solver=save)) == 144
    for start in range(0, len(T), 18):
        _A, B, P, _, _ = T[start]
        G, n = graph(B[0], B[1], P)
        tags = B[:2]
        shapes = tuple(
            tuple(tags.index(t) for t in T[start + 6 * i][1]) for i in range(3)
        )
        yield start, shapes, Physical(tags, P, G), n


@cache
def chain(h):
    if not h:
        return frozenset()
    return chain(h[0]) | {h[2]}


class Physical:
    def __init__(self, tags, P, G):
        self.P = P
        self.T = [{h[2]: h for h in row} for row in tags]
        self.K = list(map(set, self.T))
        self.sp = [subsets(P - S) for S in self.K]
        self.G = G
        (self.root,) = {h[2] for h in tags[0] if not h[0]}
        self.options = set(P - self.K[0])
        self.roots = sorted(
            x for x in self.options if self.T[1][x][1] not in self.options
        )
        self.advance = cache(self._advance)
        self.range = cache(self._range)
        self.ends = cache(self._ends)
        self.direct = cache(self._direct)

    def _advance(self, i, j, state, spare, loss=()):
        before = self.K[i] | set(state[0])
        after = self.K[j] | set(spare)
        ready = self.T[i] | dict(state[1])
        y = (before & after) - set(loss)
        valid = {k: h for k, h in ready.items() if chain(h) <= y}
        missing = 0
        for k, t in self.T[j].items():
            if k in before and valid.get(k) != t:
                missing += 1
        left = tuple((k, valid[k]) for k in spare if k in valid)
        return (spare, left), len(after - before), missing

    def check(self):
        for (i, j), M in self.G.items():
            for u, choices in M.items():
                assert choices == [self.advance(i, j, u, s) for s in self.sp[j]]
        hist = defaultdict(int)
        for u in self.G[0, 0]:
            for s in self.sp[0]:
                v, d, m = self.advance(0, 0, u, s)
                assert m == 0
                ideal = set(dict(v[1]))
                active = self.K[0] | ideal
                ready = self.T[0] | dict(v[1])
                singles = {}
                for x in sorted(self.P):
                    w, l, a = self.advance(0, 0, u, s, (x,))
                    assert w[0] == s and l == d
                    effect = {k for k in active if x in chain(ready[k])}
                    assert len(effect) == a + len(v[1]) - len(w[1])
                    singles[x] = effect
                assert singles[self.root] == active
                for x, y in combinations(sorted(self.P), 2):
                    w, l, a = self.advance(0, 0, u, s, (x, y))
                    E = singles[x] | singles[y]
                    assert len(E) == a + len(v[1]) - len(w[1])
                    hist[
                        len(ideal),
                        int(x in self.options and y in self.options),
                        int(self.root in (x, y)),
                        len(singles[x] & singles[y]),
                    ] += 1
        return sorted(hist.items())

    def _range(self, i, j, state, spare, allowed):
        if allowed == "none":
            T = [()]
        elif allowed == "one":
            T = subsets(self.options, 1)
        elif allowed == "split":
            T = subsets(self.options, 2)
        elif allowed == "all":
            T = subsets(self.P, 2)
        else:
            raise ValueError
        return tuple(
            sorted({(*self.advance(i, j, state, spare, x), len(x)) for x in T})
        )

    def _ends(self, shape, price, rent, unit):
        # Forward in the absence of expiry. Preserve the full spare identities.
        dp = {empty: 0}
        for i, j, p in zip(shape, shape[1:] + (0,), price, strict=True):
            new = {}
            for u, x in dp.items():
                for v, d, m in self.G[i, j][u]:
                    z = x + d * p + m * unit + rent * len(v[0])
                    new[v] = min(new.get(v, z), z)
            dp = new
        return tuple(sorted(dp.items()))

    def _direct(self, shape, price, rent, unit, next_price, kind, bud):
        # Exact alternatives when the last one or two steps may be hit.
        # The successor's first switch reads every remaining version.
        offered = {}
        for y in range(bud + 1):
            tail = {
                v: (
                    0
                    if next_price is None
                    else (unit - next_price) * len(v[0]) - unit * len(v[1])
                )
                for v in self.G[0, 0]
            }
            offered[y] = tail
        for t in reversed(range(8)):
            i = shape[t]
            j = shape[(t + 1) % 8]
            allowed = "none"
            if t == 7:
                allowed = "all" if kind == "early" else kind
            if t == 6 and kind == "early":
                allowed = "all"
            new = {b: {} for b in range(bud + 1)}
            for u in self.G[i, j]:
                for b in range(bud + 1):
                    res = []
                    for s in self.sp[j]:
                        pairs = self.range(i, j, u, s, allowed)
                        res.append(
                            rent * len(s)
                            + max(
                                d * price[t] + m * unit + offered[b - n][v]
                                for v, d, m, n in pairs
                                if n <= b
                            )
                        )
                    new[b][u] = min(res)
            offered = new
        return tuple(t[empty] for t in offered.values())

    def choices(self, shape, price, rent, unit, next_price, kind):
        # Exhaust the ancestral deletions on each purchased endpoint separately.
        offers = []
        V = self.ends(shape, price, rent, unit)
        for v, x in V:
            if next_price is not None:
                x += (unit - next_price) * len(v[0]) - unit * len(v[1])
            raise_by = {}
            for w, d, m, n in self.range(0, 0, v, v[0], kind):
                assert w[0] == v[0] and d == 0
                p = m * unit
                if next_price is not None:
                    p += (len(v[1]) - len(w[1])) * unit
                raise_by[n] = max(raise_by.get(n, 0), p)
            offers.append((x, tuple(sorted(raise_by.items()))))
        best = min(x for x, v in offers)
        return best, tuple(sorted({(x - best, v) for x, v in offers}))
