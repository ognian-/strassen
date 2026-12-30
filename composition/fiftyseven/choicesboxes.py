"""Does an adaptive interval erase the gap between a free bit and a real comparison?

Forecast a drop below six in the middle-rule example, and a failure of uncrossing
when reversals protect expensive early jobs.
"""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfive.windoworder import table
from ..fiftyfour._clauses import Table, unpack_words
from ..fiftyfour.countpanels import channels
from .choicesbase import archive, normalized, past


@cache
def words():
    old = past(55, "windoworder")
    i = next(i for _, i, *_, w in old["groups"] if w == [[65, 70, 3], [68, 71, 3]])
    T = Table()
    K = [tuple(unpack_words(row[0], 4)) for row in old["decisions"]]
    ids = old["triples"][i][1]
    H = [channels(table(K[i], T)) for i in ids]
    assert {a for a, *_ in old["triples"][i][3] if a not in (0, 7)} == {2, 6}
    return [sorted(set(g) - {0}) for g in H]


class Query:
    def __init__(self, panel, anchors):
        self.full = (1 << len(panel)) - 1
        self.panel = panel
        self.channels = [
            [sum(((t >> v) & 1) << i for i, v in enumerate(panel)) for t in s]
            for s in words()
        ]
        self.queries = []
        seen = set()
        for a, b in combinations(anchors, 2):
            key = (1 << b) - (1 << a)
            counts = {}
            for i, v in enumerate(panel):
                h = (v & key).bit_count()
                counts[h] = counts.get(h, 0) | (1 << i)
            t = tuple(sorted(counts.values()))
            if len(t) == 1 or t in seen:
                continue
            seen.add(t)
            self.queries.append(((a, b), list(counts.items())))
        self.response = []
        for i in range(len(panel)):
            self.response.append(
                [
                    sum(((t >> i) & 1) << j for j, t in enumerate(g))
                    for g in self.channels
                ]
            )
        self.cost = cache(self._cost)
        self.feasible = cache(self._feasible)
        self.single = cache(self._single)

    def _cost(self, z):
        return sum(
            1 << j
            for j, g in enumerate(self.channels)
            if any(z & p and z & p != z for p in g)
        )

    def _single(self, z, m):
        for i, (_, items) in enumerate(self.queries):
            if all(not self.cost(z & p) & m for _, p in items):
                return i
        return None

    def _feasible(self, z, m, d, mode):
        if not self.cost(z) & m:
            return ()
        if not d:
            return None
        if mode and m == 7:
            for a in (1, 2, 4) if mode == 2 else (1, 2):
                x = self.feasible(z, 7 - a, d, 0)
                if x is not None:
                    y = self.feasible(z, a, d, 0)
                    if y is not None:
                        return ("rule", a, y, x)
        if d == 1 and not mode:
            q = self.single(z, m)
            if q is None:
                return None
            a, parts = self.queries[q]
            return a, {k: () for k, v in parts if z & v}
        for a, items in self.queries:
            rows = sorted(
                ((z & p, k) for k, p in items if z & p), key=lambda v: -v[0].bit_count()
            )
            if len(rows) < 2:
                continue
            policy = {}
            for p, k in rows:
                child = self.feasible(p, m, d - 1, mode)
                if child is None:
                    break
                policy[k] = child
            else:
                return a, policy
        return None

    def clear(self):
        for f in (self.cost, self.single, self.feasible):
            f.cache_clear()


def response(v):
    return [sum(((t >> v) & 1) << i for i, t in enumerate(s)) for s in words()]


def read(tree, v, m):
    route = []
    while tree:
        (a, b), children = tree
        q = (v & ((1 << b) - (1 << a))).bit_count()
        route.append(q)
        tree = children[q]
    return tuple(route), tuple(c for i, c in enumerate(response(v)) if m >> i & 1)


def box():
    # Ignore the free total for sufficiency. Use one representative for each of 384 count tuples.
    p = [
        (v & 6) + ((v & 120) << 5) + (((1 << a) - 1) << 3)
        for v in range(128)
        if v % 2 == 0
        for a in range(6)
    ]
    Q = Query(p, [1, 2, 3, 8, 9, 10, 11, 12])
    policies = {m: Q.feasible(Q.full, m, d, 0) for m, d in [(7, 5), (3, 4), (4, 4)]}
    # Force a common first interval before the arbitrary bit.
    policies[3] = (
        (1, 3),
        {
            i: (
                (1, 2),
                {
                    b: (
                        (1, 8),
                        {a: ((1, 12), {c: () for c in range(12)}) for a in range(8)},
                    )
                    for b in range(2)
                },
            )
            for i in range(3)
        },
    )
    assert policies[4][0] == (1, 3) and all(policies.values())
    prices = []
    for m, tree in policies.items():
        seen = {}
        depths = Counter()
        for v in range(1 << 14):
            route, out = read(tree, v, m)
            assert seen.setdefault(route, out) == out
            depths[len(route)] += 1
        prices.append((m, len(seen), sorted(depths.items())))
    Q.clear()
    # Hard public total. Ten variable positions, fixed 6 and 7, all others zero.
    P = [
        (v & 7) + ((v >> 3 & 31) << 8) + ((v >> 8) << 3) + 192
        for v in range(1024)
        if v.bit_count() == 5
    ]
    assert len(set(P)) == 252 and all(x.bit_count() == 7 for x in P)
    R = Query(P, range(15))
    assert len(R.queries) == 45
    assert R.feasible(R.full, 4, 3, 0) is None
    assert R.feasible(R.full, 7, 4, 1) is None
    # A failed first interval has at least one branch that still needs four.
    blocked = []
    for q, items in R.queries:
        k, v = next((k, p) for k, p in items if R.feasible(p, 7, 3, 1) is None)
        blocked.append([q, k, v.bit_count()])
    R.clear()
    return {"policies": policies, "upper": prices, "lower": blocked}


def capacity():
    from ..fiftysix.hintcuts import edges, valid
    from ..fiftythree._expiry import actual

    E = edges()

    def valid_order(x):
        return all(x[i] < x[j] for i, j in E)

    root = list(range(74))

    def swap(x, i, j):
        q = x[:]
        q[i], q[j] = q[j], q[i]
        return q

    a, b = 58, 68
    W = (57, 68, 11)
    Z = (58, 59, 1)
    target = swap(root, b, 59)
    middle = swap(target, a, b)
    legal = root[:]
    legal[57], legal[a], legal[b] = 68, 57, 58
    assert (
        valid(root, middle, W) and valid(middle, target, Z) and valid(root, target, W)
    )
    assert valid(root, legal, W) and not valid(legal, target, Z)
    assert not valid_order(middle)
    for x in (target, legal):
        assert valid_order(x)
        actual(x)
    assert middle[b] == legal[b] == 58 and target[b] == 59
    hole = swap(root, 43, 46)
    end = swap(hole, 43, 45)
    assert not valid_order(hole) and valid_order(end)
    assert valid(hole, end, (45, 46, 1)) and not valid(root, end, (45, 46, 1))
    actual(end)
    return {
        "W": W,
        "Z": Z,
        "middle": middle[57:69],
        "target": target[57:69],
        "other": legal[57:69],
        "hole": end[43:47],
    }


def _report():
    return {"box": box(), "capacity": capacity()}


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("boxes", run)
