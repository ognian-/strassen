"""Two named dates as the edges of a bipartite graph."""

from collections import Counter, defaultdict, deque
from functools import cache
from itertools import combinations

from ..fiftythree.owners import dates, table


def read(P, H, required):
    if len(set(P)) != 83:
        return None
    covered, Z = dates(P, H)
    if required & ~covered or any(j + g.bit_count() > 83 for j, g in enumerate(Z)):
        return None
    who = next((j, g) for j, g in enumerate(Z) if g >> 73 & 1)
    return (
        covered.bit_count() - sum(bool(g) for g in Z),
        who[1].bit_length() == 74,
        who[0],
    )


def shortest(vertices, require_free=False, limit=224):
    start = (-1, -2)
    by = defaultdict(list)
    for edge, (mult, cost, free, t) in vertices.items():
        if edge == start or cost <= limit and (not require_free or free):
            for j, x in enumerate(edge):
                by[j, x].append(edge)
    prev = {start: None}
    dist = {start: 0}
    q = deque([start])
    while q:
        edge = q.popleft()
        for j, x in enumerate(edge):
            for a in by.pop((j, x), []):
                if a not in prev:
                    prev[a] = edge
                    dist[a] = dist[edge] + 1
                    q.append(a)
    return dist, prev


class Book:
    def __init__(self, P, F):
        self.P = P
        self.H = H = table(F)
        self.initial = dates(P, H)[0]
        self.unused = defaultdict(list)
        for x in sorted(H.keys() - set(P)):
            self.unused[H[x]].append(x)
        assert (
            len(F) == 224
            and len(self.unused) == 392
            and self.initial.bit_count() == 178
        )
        assert {1 << i for i in range(len(F))} <= set(H.values())
        assert max(g.bit_count() for g in H.values()) == 3

        @cache
        def supply(mask):
            return [q for q in self.unused if not mask & ~q]

        self.supply = supply

    def table(self, i, j):
        P, H = self.P, self.H
        U, V = H[P[i]], H[P[j]]
        after = 0
        for t, x in enumerate(P):
            if t not in (i, j):
                after |= H[x]
        need = self.initial & ~after
        old = {-1: U, -2: V}

        def covers(mask):
            return self.supply(mask) + [k for k, q in old.items() if not mask & ~q]

        missing = 0
        fixed = []
        for t, x in enumerate(P):
            if t not in (i, j):
                fixed.append(H[x] & ~missing)
                missing |= H[x]
            else:
                fixed.append(0)
        # Earliest owner dates ignoring the two free positions.
        pos = {}
        for t, g in enumerate(fixed):
            while g:
                a = g & -g
                pos[a] = t
                g -= a
        base = [q.bit_count() for q in fixed]
        served = sum(bool(g) for g in fixed)
        out = {}
        for u in covers(0):
            A = old.get(u, u)
            for v in covers(need & ~A):
                m = (1 if u < 0 else len(self.unused[u])) * (
                    (1 if v < 0 else len(self.unused[v])) - (u == v)
                )
                if not m:
                    continue
                B = old.get(v, v)
                profile = {}
                for t, q in ((i, A), (j, B & ~A)):
                    while q:
                        a = q & -q
                        q -= a
                        r = pos.get(a, 83)
                        if r < t:
                            continue
                        if r < 83:
                            profile[r] = profile.get(r, fixed[r]) ^ a
                        profile[t] = profile.get(t, 0) | a
                if any(t + profile.get(t, fixed[t]).bit_count() > 83 for t in (81, 82)):
                    continue
                a = 1 << 73
                t = min(pos.get(a, 83), i if A & a else 83, j if B & a else 83)
                assert t < 83
                nonempty = served + sum(
                    bool(h) - bool(base[t]) for t, h in profile.items()
                )
                out[u, v] = (
                    m,
                    (after | A | B).bit_count() - nonempty,
                    profile.get(t, fixed[t]).bit_length() == 74,
                    t,
                )
        return out

    def concrete(self, i, j, edge, prev):
        # Start from an actual endpoint and choose predecessors backwards.
        path = []
        olds = {-1: self.P[i], -2: self.P[j]}
        pair = [None, None]
        while True:
            for d, x in enumerate(edge):
                if pair[d] is None:
                    pair[d] = (
                        olds[x]
                        if x < 0
                        else next(a for a in self.unused[x] if a != pair[1 - d])
                    )
            q = self.P[:]
            q[i], q[j] = pair
            result = read(q, self.H, self.initial)
            assert result is not None
            path.append([*pair, *result])
            if not prev or prev[edge] is None:
                break
            old = prev[edge]
            d = next(t for t, x in enumerate(edge) if x != old[t])
            pair[d] = None
            edge = old
        return path[::-1]


def kind(u, v):
    return int(u == -2) + int(v == -1)


def solve(book):
    hist = Counter()
    target = Counter()
    blocked = Counter()
    examples = {}
    fixed = {}
    total = 0
    far = Counter()
    single = Counter()
    for i, j in combinations(range(83), 2):
        T = book.table(i, j)
        D, W = shortest(T)
        payable, _ = shortest(T, limit=95)
        F, Q = shortest(T, require_free=True)
        for e, (m, b, free, t) in T.items():
            total += 1
            u, v = e
            if u == -1 or v == -2:
                if e != (-1, -2):
                    single[free] += m
                continue
            k = kind(u, v)
            d = D.get(e, -1)
            hist[k, d] += m
            if d < 0:
                blocked[i, j, k] += m
            if b == 95:
                far[k, d, payable.get(e, -1)] += m
            z = (k, d)
            if z not in examples:
                examples[z] = [i, j, book.concrete(i, j, e, W if d >= 0 else None)]
            if free:
                f = F.get(e, -1)
                target[k, d, f, b] += m
                r = (k, d, f, b)
                if r not in fixed:
                    fixed[r] = [
                        i,
                        j,
                        book.concrete(i, j, e, W if d >= 0 else None),
                        book.concrete(i, j, e, Q) if f >= 0 else [],
                    ]
    return {
        "compressed": total,
        "all": sorted(hist.items()),
        "73": sorted(target.items()),
        "peak": sorted(far.items()),
        "single": sorted((a, b // 82) for a, b in single.items()),
        "examples": sorted(examples.items()),
        "priority": sorted(fixed.items()),
        "blocked": sorted(blocked.items()),
    }
