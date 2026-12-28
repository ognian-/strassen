"""Balanced sparse integer codes on full translates and on the ordered core."""

from collections import Counter, defaultdict
from itertools import product

from ..fiftyfive.turnchart import shell
from ..liv_pilot.shells import index


def central(r, x, y):
    low = r // 2 + 1 - r
    s = (x - low) // r
    t = (y - low) // r
    u = x - r * s
    v = y - r * t
    assert max(abs(s), abs(t)) == 1
    if not s:
        return u - low + (t < 0) * r
    if not t:
        return 2 * r + v - low + (s < 0) * r
    delta = v - u if s == t else v + u
    return (4 if s == t else 6) * r + (delta + r * (s < 0)) % (2 * r)


def patch(r):
    pts = shell(r)
    h = r // 2
    slot = set(range(8 * r))
    count = 0
    for a, b in product(range(-h - 1, h + 2), repeat=2):
        N = [(a + x, b + y) for x, y in pts if index(a + x, b + y) > index(a, b)]
        full = len(N) == 8 * r
        assert full == (h - r < a <= h and h - r < b <= h)
        if full:
            assert {central(r, x, y) for x, y in N} == slot
            count += 1
    return count


def transfer():
    # A row's zero positions in three neighbouring columns of height seven.
    A = {i: [(i >> j & 7).bit_count() for j in range(5)] for i in range(128)}
    central = {
        i: [t - (i >> (j + 1) & 1) for j, t in enumerate(a)] for i, a in A.items()
    }
    sides = defaultdict(list)
    for i, k in product(A, repeat=2):
        sides[tuple(x + y for x, y in zip(A[i], A[k], strict=True))].append((i, k))
    edges = []
    for j, c in central.items():
        valid = [[t - u for t in (1, 4, 6) if 0 <= t - u <= 6] for u in c]
        for q in product(*valid):
            if q not in sides:
                continue
            charge = (
                sum({1: 2, 4: -1, 6: 0}[x + y] for x, y in zip(q, c, strict=True)) - 1
            )
            for i, k in sides[q]:
                edges.append((i * 128 + j, j * 128 + k, charge))
    n = 128**2
    p = [0] * n
    for s in range(n):
        changed = 0
        for i, j, z in edges:
            if p[j] < p[i] + z:
                p[j] = p[i] + z
                changed += 1
        if not changed:
            break
    assert all(p[i] + z <= p[j] for i, j, z in edges)
    return {
        "arcs": len(edges),
        "size": sorted(Counter(p).items()),
        "largest": max(p),
        "checks": s + 1,
        "forbidden_width": 9 * max(p) + 1,
    }


def run(times, inputs):
    result = transfer()
    assert result["arcs"] == 30013 and result["forbidden_width"] == 217
    return {"core": [patch(r) for r in range(1, 17)], "j1": result}
