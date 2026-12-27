"""Common local instructions before an individual list is disclosed."""

from fractions import Fraction
from functools import cache
from heapq import heappop, heappush
from itertools import permutations

from ..fiftyfour._writecost import bases, charges, costs, junction, legs, placement
from ..fiftyfour.common import past


class Label:
    def __init__(self, toll, D, S):
        n = next(n for n in (1, 2, 3) if len(bases(n)[0]) == len(D))
        self.start = tuple(i for i, v in S)
        self.weights = tuple(v for i, v in S)
        self.target = D
        self.toll = toll
        self.link = junction(n)[1]
        self.n = n
        self.remainder = cache(self._remainder)
        self.edges = cache(self._edges)

    def _edges(self, x):
        return tuple(
            (
                tuple(int(self.link[i, j]) for i in x),
                sum(
                    int(self.toll[i, j]) * v
                    for i, v in zip(x, self.weights, strict=True)
                ),
            )
            for j in range(self.link.shape[1])
        )

    def _remainder(self, x, k):
        return sum(
            int(self.target[i, k]) * v for i, v in zip(x, self.weights, strict=True)
        )

    def fixed(self):
        # A fixed physical column address gives a common right multiplier.
        _, B, _ = bases(self.n)
        goals = set()
        for H in B:
            for q in permutations(range(self.n)):
                T = H[:, q]
                codes = {
                    tuple(
                        sorted(
                            sum(int(v) << i for i, v in enumerate(col))
                            for col in (B[j] @ T % 2).T
                        )
                    )
                    for j in self.start
                }
                if len(codes) == 1:
                    goals.add(bases(self.n)[0].index(next(iter(codes))))
        return sorted(goals)

    def goal(self, x):
        return x[0] if len(set(x)) == 1 else None

    def common(self):
        dist = {self.start: (0, ())}
        Q = [(0, self.start)]
        targets = {}
        while Q:
            d, x = heappop(Q)
            if d != dist[x][0]:
                continue
            if (g := self.goal(x)) is not None and g not in targets:
                targets[g] = dist[x]
                if len(targets) == len(self.target):
                    break
            for j, (y, t) in enumerate(self.edges(x)):
                if d + t < dist.get(y, (10**18,))[0]:
                    dist[y] = d + t, dist[x][1] + (j,)
                    heappush(Q, (d + t, y))
        return targets, len(dist)

    def prefix(self, k, budget):
        # Excess writes are nonnegative on every path edge by the distance inequality.
        layer = {self.start: (0, ())}
        out = []
        while layer:
            out.append(min(layer.values()))
            nxt = {}
            for x, (a, p) in layer.items():
                for j, (y, t) in enumerate(self.edges(x)):
                    excess = t + self.remainder(y, k) - self.remainder(x, k)
                    assert excess >= 0
                    if a + excess <= budget:
                        nxt[y] = min(nxt.get(y, (10**18,)), (a + excess, p + (j,)))
            layer = nxt
        return out


class Fixed(Label):
    """Start sorted. During the prefix never reorder the physical columns."""

    def __init__(self, src):
        super().__init__(
            src.toll, src.target, list(zip(src.start, src.weights, strict=True))
        )
        self.columns = bases(self.n)[0]
        self.start = tuple(self.columns[j] for j in src.start)

    def decode(self, x):
        return tuple(self.columns.index(tuple(sorted(X))) for X in x)

    def _edges(self, x):
        slots = junction(self.n)[0]
        out = []
        for i, j in slots:
            values = []
            total = 0
            for z, k, r in zip(x, self.weights, self.decode(x), strict=True):
                S = sorted(z)
                total += k * int(
                    self.toll[r, slots.index((S.index(z[i]), S.index(z[j])))]
                )
                t = list(z)
                t[i] ^= t[j]
                values.append(tuple(t))
            out.append((tuple(values), total))
        return out

    def goal(self, x):
        return super().goal(self.decode(x))

    def _remainder(self, x, k):
        return super()._remainder(self.decode(x), k)


def solver(labels, goals, known):
    def curve(budget):
        result = {}
        for i, C in enumerate(goals):
            d = int(known[i])
            if d > min(known) + budget:
                continue
            room = min(known) + budget - d
            frontier = {0: (0, ())}
            for L, k in zip(labels, C, strict=True):
                V = L.prefix(int(k), room)
                new = {}
                for n, (x, path) in frontier.items():
                    for m, (y, word) in enumerate(V):
                        if x + y > room:
                            continue
                        new[n + m] = min(
                            new.get(n + m, (10**18,)), (x + y, path + (word,))
                        )
                frontier = new
            for n, (x, path) in frontier.items():
                result[n] = min(result.get(n, (10**18,)), (d + x, i, path))
        return result

    free = curve(0)
    n = max(free)
    best = free[n][0]
    # Extend one optimal blind word by a single legal call. The extra bill bounds
    # every candidate needed to prove the first strict price.
    guard = 10**18
    for L, k, path in zip(labels, goals[free[n][1]], free[n][2], strict=True):
        x = L.start
        for j in path:
            x = L.edges(x)[j][0]
        for y, t in L.edges(x):
            guard = min(guard, t + L.remainder(y, k) - L.remainder(x, k))
    strict = curve(guard)[n + 1]
    assert strict[0] > best
    complete = [L.common() for L in labels]
    answers = [
        (
            sum(complete[j][0][k][0] for j, k in enumerate(C)),
            i,
            [complete[j][0][k][1] for j, k in enumerate(C)],
        )
        for i, C in enumerate(goals)
        if all(k in complete[j][0] for j, k in enumerate(C))
    ]
    allblind = min(answers, default=None)
    assert allblind is None or allblind[0] >= best
    return {
        "free": n,
        "last": free[n],
        "first": strict,
        "blind": allblind,
        "discovered": [w[1] for w in complete],
    }


def case(row):
    c = tuple(map(int, row["corners"]))
    t = row["dual"]
    x, a, _z = t["edge"]
    y = int(junction(len(c))[1][x, a])
    goals = placement(c)
    results = []
    physical = []
    for h, key in [(x, "from"), (y, "to")]:
        labels = []
        for (s, U, V), S in zip(legs(c), t["groups"], strict=True):
            L = Label(charges(len(c), U, V)[0][h], costs(c)[s][0][h], S)
            labels.append(L)
        known = [
            sum(L.remainder(L.start, k) for L, k in zip(labels, C, strict=True))
            for C in goals
        ]
        assert known == t[key]
        results.append(solver(labels, goals, known))
        physical.append(solver([Fixed(L) for L in labels], goals, known))
    fixed = [L.fixed() for L in labels]
    permitted = [
        i
        for i, C in enumerate(goals)
        if all(k in K for k, K in zip(C, fixed, strict=True))
    ]
    assert all(bool(t["blind"]) == bool(permitted) for t in physical)
    price = t["writes"]
    gap = Fraction(results[0]["blind"][0] - results[1]["blind"][0], price)
    assert Fraction(results[0]["last"][0] - results[1]["last"][0], price) == Fraction(
        row["rate"]
    )
    return {
        "corners": row["corners"],
        "frames": [x, y],
        "catalogue": fixed,
        "admissible": permitted,
        "paths": results,
        "fixed": physical,
        "blind_ratio": str(gap),
    }


def run(times, inputs):
    return [case(row) for row in past(54, "splitduals")["cases"] if row["dual"]]
