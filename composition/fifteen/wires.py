"""Unequal records at intermediate allowances. Construct independent colours."""

from itertools import combinations_with_replacement, product
from random import Random
from time import perf_counter

from ..fourteen.wires import POINTS, modular_rank, pilot, ranks


def one(m, r, n):
    if n == 1:
        return (m + r - 1) // r
    return (m**n + n * (r - 1)) // (1 + n * (r - 1))


def lower(m, r, n, b):
    return pilot.ceil_ratio(m**n, sum(pilot.power([1, r - 1, m - r], n)[: b + 1]))


def profiles():
    census = {}
    for seq in combinations_with_replacement(range(7), 6):
        h = seq[::-1]
        m = sum(h)
        if m:
            census.setdefault((m, ranks(h)[6]), h)
    return census


def universal(m, r, census):
    # Every k-subset has rank >= the smaller-size grid minimum,
    # and deletion can cost at most one rank per removed column.
    return all(max(t, r - (m - k)) * m >= r * k for k, t in census if k < m)


def points(h):
    return [(x, y) for x, y in POINTS if y <= h[x - 1]]


def columns(h):
    vectors = [
        [x**i * y**j % 7 for i, j in product(range(6), repeat=2) if i + j <= 6]
        for x, y in points(h)
    ]
    return [a + b[1:] for a, b in product(vectors, repeat=2)]


class Colour:
    def __init__(self):
        self.items = []
        self.piv = {}

    def insert(self, k, col):
        d = len(self.items)
        v = col.copy() + [0] * d + [1]
        for j, row in self.piv.items():
            t = v[j]
            if t:
                for i, a in enumerate(row):
                    v[i] = (v[i] - t * a) % 7
        first = next((i for i in range(len(col)) if v[i]), None)
        if first is None:
            return [q for q, z in zip(self.items, v[len(col) :]) if z]
        self.items.append(k)
        a = pow(v[first], -1, 7)
        self.piv[first] = [x * a % 7 for x in v]
        return None


def colour(cols, s):
    # Breadth first paths in the exchange graph. On augmentation
    # rebuild the affected colours and check independence again.
    bins = [Colour() for _ in range(s)]
    order = list(range(len(cols)))
    Random(1507).shuffle(order)
    depths = []
    for step, k in enumerate(order):
        pred = {k: None}
        queue = [k]
        done = False
        for v in queue:
            for j in range(s):
                i = (j + step) % s
                group = bins[i]
                if v in group.items:
                    continue
                circuit = group.insert(v, cols[v])
                if circuit is not None:
                    for z in circuit:
                        if z not in pred:
                            queue.append(z)
                            pred[z] = (v, i)
                    continue
                touched = set()
                depth = 0
                while pred[v] is not None:
                    old = v
                    v, label = pred[v]
                    touched.add(label)
                    g = bins[label].items
                    g[g.index(old)] = v
                    depth += 1
                for label in touched:
                    g = Colour()
                    for z in bins[label].items:
                        if g.insert(z, cols[z]) is not None:
                            raise ArithmeticError("exchange")
                    bins[label] = g
                depths.append(depth)
                done = True
                break
            if done:
                break
        if not done:
            raise ArithmeticError("no colour")
    assignment = [-1] * len(cols)
    for i, g in enumerate(bins):
        if modular_rank([cols[j] for j in g.items], 7) != len(g.items):
            raise ArithmeticError("rank")
        for j in g.items:
            assignment[j] = i
    if -1 in assignment:
        raise ArithmeticError("incomplete")
    return dict(
        colours=assignment,
        loads=[len(g.items) for g in bins],
        exchanges=sum(depths),
        longest=max(depths),
    )


def run(times, inputs):
    census = profiles()
    out = []
    for (m, r), h in sorted(census.items()):
        if 2 * r < m + 1:
            raise ArithmeticError("minimum rank")
        if m < 18:
            continue
        sizes = [1, r - 1, m - r]
        if m == 36:
            other = [0] * 3
        else:
            k = 36 - m
            a = ranks(tuple(6 - v for v in h[::-1]))[6]
            other = [1, a - 1, k - a]
        total = [a + b for a, b in zip(sizes, other)]
        if (
            m < 36
            and pilot.partial([points(h), [v for v in POINTS if v not in points(h)]]) != total
        ):
            raise ArithmeticError("partition")
        free = pilot.power(total, 2)
        two = [
            dict(b=b, free=pilot.ceil_ratio(36**2, sum(free[: b + 1])), record=lower(m, r, 2, b))
            for b in range(5)
        ]
        if two[1]["record"] != one(m, r, 2) or any(z["record"] > 2 for z in two[2:]):
            raise ArithmeticError("two-copy bounds")
        uniform = universal(m, r, census)
        table = []
        for n in (1, 2, 3, 5, 10, 20):
            row = dict(n=n, b1=one(m, r, n))
            if uniform:
                row["all"] = [lower(m, r, n, b) for b in range(2 * n + 1)]
            table.append(row)
        out.append(dict(m=m, r=r, heights=h, uniform_guaranteed=uniform, two=two, powers=table))
    plans = []
    for m, r in [(19, 18), (19, 19), (24, 21), (32, 26), (35, 26), (36, 26)]:
        start = perf_counter()
        h = census[m, r]
        ans = colour(columns(h), one(m, r, 2))
        plans.append(dict(m=m, r=r, **ans))
        times[str((m, r))] = perf_counter() - start
    return dict(shapes=out, schedules=plans)
