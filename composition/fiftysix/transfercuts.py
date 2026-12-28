"""Distance required to move a first service past a cut in a full calendar."""

from collections import Counter
from functools import lru_cache
from heapq import heappop, heappush

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import read
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from .gateproof import names

INF = 10000


def tree(graph, charged, seeds):
    # The cost of the edge u -> v accounts for the as-yet uncovered
    # original dates bearing v. A path with a chord can be shortened.
    d = {}
    parent = {}
    queue = []
    for x in seeds:
        d[x] = 2 * charged[x].bit_count()
        parent[x] = None
        heappush(queue, (d[x], x))
    while queue:
        v, x = heappop(queue)
        if v != d[x]:
            continue
        for y in graph[x]:
            p = v + 1 + 2 * (charged[y] & ~charged[x]).bit_count()
            if p < d.get(y, INF):
                parent[y] = x
                d[y] = p
                heappush(queue, (p, y))
    return d, parent


def contact(pair, target, charged):
    d, parent = pair
    path = []
    cost, x = min((d.get(t, INF), t) for t in target)
    if cost < INF:
        touches = 0
        while x is not None:
            touches |= charged[x]
            path.append(x)
            x = parent[x]
        assert cost == 2 * touches.bit_count() + len(path) - 1
    return cost, path


class Discounts:
    """All single exemptions from one ordinary shortest-path calculation."""

    def __init__(self, graph, charged, seeds):
        self.graph = graph
        self.charged = charged
        self.seeds = seeds
        self.d = d = tree(graph, charged, seeds)[0]
        self.slots = slots = {x: [0, 0] for x in d}
        order = sorted(d, key=d.get)
        # One sentinel bit marks the existence of a zero-toll path.
        for x in seeds:
            slack = 2 * charged[x].bit_count() - d[x]
            if slack <= 1:
                slots[x][slack] = (1 << 83) | charged[x]
        for extra in range(2):
            for x in order:
                seen = slots[x][extra]
                if not seen:
                    continue
                for y in graph[x]:
                    gap = (
                        extra
                        + d[x]
                        + 1
                        + 2 * (charged[y] & ~charged[x]).bit_count()
                        - d[y]
                    )
                    if gap < 2:
                        slots[y][gap] |= seen | charged[y]

    def distance(self, x, i):
        if x not in self.d:
            return INF
        a, b = self.slots[x]
        return self.d[x] - (2 if a >> i & 1 else b >> i & 1)

    def contact(self, target, i):
        value, x = min((self.distance(v, i), v) for v in target)
        path = []
        if value == INF:
            return value, path
        used = 0
        while True:
            path.append(x)
            used |= self.charged[x]
            now = self.distance(x, i)
            pay = self.charged[x] & ~(1 << i)
            if x in self.seeds and now == 2 * pay.bit_count():
                break
            x = min(
                y
                for y in self.graph[x]
                if now
                == self.distance(y, i) + 1 + 2 * (pay & ~self.charged[y]).bit_count()
            )
        assert value == len(path) - 1 + 2 * (used & ~(1 << i)).bit_count()
        return value, path


class Obstacles:
    def __init__(self, B, no_public):
        self.roots = lru_cache(maxsize=83)(self.roots)
        self.hide = 73 if no_public else -1
        self.graph = graph = {x: set() for x in names(B.initial) if x != self.hide}
        for m in set(B.H.values()):
            if m & ~B.initial:
                continue
            R = self.demand(m)
            for x in R:
                graph[x].update(R - {x})
        self.X = [self.demand(B.H[q]) for q in B.P]
        self.bits = bits = [0] * 224
        for h, g in enumerate(self.X):
            for x in g:
                bits[x] |= 1 << h

    def demand(self, m):
        return set(names(m)) - {self.hide}

    def roots(self, j):
        charged = [m & ((1 << j) - 1) for m in self.bits]
        old = self.X[j]
        later = set().union(*self.X[j + 1 :])
        return Discounts(self.graph, charged, old), Discounts(
            self.graph, charged, later
        )

    def estimate(self, i, j, m):
        z = self.demand(m)
        a, b = self.roots(j)
        q = a.contact(z, i)
        t = b.contact(z, i)
        f = b.contact(self.X[j], i)
        mixed = min(q, max(t, f))
        return min(INF, mixed[0] + 2), [q, f, t]


def selected(B, g):
    # Long LV rows in original archive order. Preserve physical multiplicity.
    keys = sorted(B.unused)
    for i, j, D, path, p, c in past(54, "swaptime")[g]["swaps"]:
        if len(path) <= 4:
            continue
        Q = B.P[:]
        Q[i], Q[j] = B.P[j], B.P[i]
        p0, f, _ = read(Q, B.H, B.initial)
        yield i, j, j, i, len(path), p0, f, 1, B.H[Q[j]]
    for i, j, u, v, m, p, f, D, h in past(55, "peakdates")[g]["long"]:
        yield (
            i,
            j,
            j if u == -2 else u + 83,
            i if v == -1 else v + 83,
            D,
            p,
            f,
            m,
            B.H[B.P[i]] if v == -1 else keys[v],
        )


def study(B, g):
    a = Obstacles(B, False)
    b = Obstacles(B, True)
    distribution = Counter()
    limits = Counter()
    closed = Counter()
    first = {}
    prices = past(55, "longdates")[g]["codes"]
    for row, char in zip(selected(B, g), prices, strict=True):
        i, j, _x, _y, D, p, f, m, z = row
        if p != 95:
            continue
        peak = 95 + ord(char) - 65
        v, cert = a.estimate(i, j, z)
        if f:
            w, dec = v, cert
        else:
            w, dec = b.estimate(i, j, z)
        assert v <= w
        assert peak > 95 or v <= D
        distribution[v, w] += m
        if v == INF:
            closed[D, peak] += m
        limits[D, peak, min(v - D, 100), min(w - D, 100)] += m
        tag = (v, w)
        first.setdefault(tag, [list(row[:-1]), peak, cert, dec])
    return {
        "minimum": sorted(distribution.items()),
        "closed": sorted(closed.items()),
        "margin": sorted(limits.items()),
        "first": sorted(first.items()),
    }


def run(times, inputs):
    P, L = sources()
    return [study(Routes(P, F), g) for g, F in enumerate(L)]
