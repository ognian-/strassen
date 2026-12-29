"""An integral basis and its dual from actual oriented apartments."""

from collections import Counter, defaultdict, deque
from itertools import permutations, product
from math import prod

from .chambers import building
from .sp4 import Gallery


def flags4():
    """The 64 apartments through the standard flag in the A3 building over F2."""
    for extra in product(range(1), range(2), range(4), range(8)):
        basis = [(1 << j) ^ u for j, u in enumerate(extra)]
        apartment = []
        for p in permutations(basis):
            span = [0]
            flag = []
            for x in p[:-1]:
                span.extend([y ^ x for y in span])
                flag.append(sum(1 << u for u in span))
            apartment.append(tuple(flag))
        yield apartment


def all_through():
    edges, apartments = building()
    origin = edges[0]
    yield "A2 apartment", [apartments[0]], apartments[0][0]
    yield "A2(2)", [w for w in apartments if origin in w], origin
    for q in (2, 3):
        g = Gallery(q)
        yield f"C2({q})", g.legs, g.origin
    apartments = list(flags4())
    yield "A3(2)", apartments, apartments[0][0]


def check(aps, origin, scales):
    n = len(origin)
    assert len(scales) == n
    full = (1 << n) - 1
    chambers = sorted({c for A in aps for c in A})
    assert all(len(set(A)) == len(A) == len(aps[0]) for A in aps)
    face_types = range(full + 1)
    contain = defaultdict(set)
    ns = range(n)

    def face(c, h):
        return tuple(v if h >> i & 1 else None for i, v in enumerate(c))

    for c in chambers:
        for h in face_types:
            contain[face(c, h)].add(c)
    dist = {origin: 0}
    queue = deque(dist)
    while queue:
        c = queue.popleft()
        for i in ns:
            for d in contain[face(c, full ^ (1 << i))]:
                if d not in dist:
                    dist[d] = dist[c] + 1
                    queue.append(d)
    assert len(dist) == len(chambers)
    chambers.sort(key=lambda c: (dist[c], c))
    ds = {}
    pivots = {}
    for c in chambers:
        h = sum(
            1 << i
            for i in ns
            if any(dist[u] < dist[c] for u in contain[face(c, full ^ (1 << i))])
        )
        ds[c] = h
        for g in face_types:
            if not h & ~g:
                u = face(c, g)
                assert u not in pivots
                assert all(d == c or dist[d] > dist[c] for d in contain[u])
                pivots[u] = c
    assert len(pivots) == len(contain)
    opp = {c for c in chambers if ds[c] == full}
    assert opp == {c for c in chambers if dist[c] == max(dist.values())}
    assert len(aps) == len(opp)
    through = {}
    for A in aps:
        assert origin in A
        assert len(set(A) & opp) == 1
        for c in A:
            through[c] = A
            for i in ns:
                R = set(A) & contain[face(c, full ^ (1 << i))]
                assert len(R) == 2 and sum((-1) ** dist[d] for d in R) == 0
    assert all(len(set(A) & opp) == 1 for A in aps)
    assert {next(iter(set(A) & opp)) for A in aps} == opp
    mult = [prod(a for i, a in enumerate(scales) if h >> i & 1) for h in face_types]
    # The dual test for c is its complementary face in an apartment through c.
    checks = unit = 0
    for j, c in enumerate(chambers):
        other = full ^ ds[c]
        D = contain[face(c, other)] & set(through[c])
        assert all(t == c or dist[t] < dist[c] for t in D)
        for k, d in enumerate(chambers):
            v = (
                mult[other]
                * mult[ds[d]]
                * sum((-1) ** dist[t] for t in D & contain[face(d, ds[d])])
            )
            assert v % mult[full] == 0
            if j < k:
                assert v == 0
            if j == k:
                assert abs(v) == mult[full]
            checks += 1
            unit += int(abs(v) == mult[full])
    return {
        "size": len(chambers),
        "scales": scales,
        "distances": Counter(dist.values()),
        "graded": Counter(h.bit_count() for h in ds.values()),
        "inclusion": Counter(mult[h] for h in ds.values()),
        "directions": {
            "".join(str(int(h >> i & 1)) for i in ns): sum(u == h for u in ds.values())
            for h in face_types
        },
        "antipodes": len(opp),
        "entries": checks,
        "unit_entries": unit,
    }


def run():
    data = {
        name: check(aps, origin, (4, 16) if len(origin) == 2 else (2, 4, 8))
        for name, aps, origin in all_through()
    }
    assert [r["antipodes"] for r in data.values()] == [1, 8, 16, 81, 64]
    assert data["A3(2)"]["graded"] == {0: 1, 1: 62, 2: 188, 3: 64}
    return data
