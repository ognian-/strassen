"""Exact finite checks of the filtered eigenline and slope calculations.

These polynomial, rank and counting checks have no Galois representation
oracle. The realization step is the classical theorem cited in crystal.md.
"""

from collections import Counter
from itertools import combinations
from math import comb, factorial, lcm

import sympy as sp

from ...lv_pilot import interactions as prior


def labels(m):
    return tuple(map(frozenset, combinations(range(2 * m), m)))


def face(m):
    return tuple(map(frozenset, combinations(range(2 * m), m - 1)))


def sign(t, m):
    return (-1) ** sum(t) if len({i // 2 for i in t}) == m else 0


def toggle(t, m):
    return t ^ frozenset((0, 1)) if sign(t, m) else t


def projection(m):
    points = labels(m)
    price = lcm(*range(1, m + 2))
    seq = [(-1) ** j * (price // ((m + 1) * comb(m, j))) for j in range(m + 1)]
    assert all(abs(n * (m + 1) * comb(m, j)) == price for j, n in enumerate(seq))
    p = sp.Matrix([[seq[len(t - u)] for u in points] for t in points])
    d = sp.Matrix([[int(a <= t) for t in points] for a in face(m)])
    assert d * p == sp.zeros(*d.shape)
    assert p * p == price * p
    assert d.rank() + p.trace() / price == len(points)
    return points, p, price


def matchings(remaining):
    if not remaining:
        yield ()
        return
    a = remaining[0]
    for j, b in enumerate(remaining[1:], 1):
        for rest in matchings(remaining[1:j] + remaining[j + 1 :]):
            yield ((a, b), *rest)


def check_matchings(m):
    points = labels(m)
    covers = {s: set() for s in points}
    masks = set()
    for pos, pairs in enumerate(matchings(tuple(range(2 * m)))):
        cut = frozenset(
            s for s in points if all((a in s) != (b in s) for a, b in pairs)
        )
        assert len(cut) == 2**m
        for s in cut:
            covers[s].add(pos)
        assert cut not in masks
        masks.add(cut)
    assert len(masks) == factorial(2 * m) // (factorial(m) * 2**m)
    for t, u in combinations(points, 2):
        j = len(t - u)
        assert len(covers[t] & covers[u]) == factorial(j) * factorial(m - j)
    changed = 0
    for block in masks:
        new = frozenset(toggle(s, m) for s in block)
        if new not in masks:
            changed += 1
    assert changed
    return {
        "size": 2**m,
        "matchings": len(masks),
        "lost": changed,
        "changed": 2 * changed,
    }


def check_eigenvalues(m, points, level, c):
    """Compare formal exponents of pi with the exact orbit index of each unit."""
    full = frozenset(range(2 * m))
    unique = {}
    lam = {}
    for s in points:
        t = toggle(s, m)
        assert toggle(t, m) == s and sign(t, m) == -sign(s, m)
        assert toggle(full - s, m) == full - t
        u = unique.setdefault(frozenset((s, t)), len(unique) + 1)
        lam[s] = (u, level + c * sign(s, m))
    assert len(set(lam.values())) == len(points)
    assert all(
        lam[toggle(s, m)] == (u, level - c * sign(s, m)) for s, (u, _) in lam.items()
    )
    checks = 0
    for j in range(m):
        for a in map(frozenset, combinations(range(2 * m), j)):
            assert sum(sign(t, m) for t in points if a <= t) == 0
            checks += 1
    assert all(h > 0 for _, h in lam.values())
    out = {
        "unit_labels": len(unique),
        "faces": checks,
        "denominator": (m + 1) * level,
        "valuations": dict(sorted(Counter(v[1] for v in lam.values()).items())),
    }
    if m == 3:
        assert tuple(map(frozenset, prior.TRIPLES)) == points
        assert tuple(sign(t, 3) for t in points) == prior.A
        offsets = []
        for k in range(6):
            row = [prior.offset(t, k) for t in prior.TRIPLES]
            assert prior.dot(row, prior.A) == 0
            offsets.append(sum(x * lam[t][1] for x, t in zip(row, points, strict=True)))
        out["offset_numerators"] = offsets
    return out


def reduced_rank_table():
    """Compute every projection rank from the actual rational kernel."""
    points, p, price = projection(3)
    reps = [t for t in points if 0 in t]
    assert reps == list(points[:10])
    full = frozenset(range(6))
    # A principal Gram minor is positive precisely on an independent family.
    ranks = [0] * (1 << 10)
    for mask in range(1, len(ranks)):
        chosen = [i for i in range(10) if (mask >> i) & 1]
        k = len(chosen)
        r = max(ranks[mask ^ (1 << i)] for i in chosen)
        if r == k - 1 and k <= 5:
            det = p.extract(chosen, chosen).det()
            assert det >= 0
            r += int(det != 0)
        ranks[mask] = r
    assert price == 12 and max(ranks) == 5

    def rep(t):
        return reps.index(t if 0 in t else full - t)

    op = [rep(toggle(t, 3)) for t in reps]
    changed = [
        sum(1 << j for i, j in enumerate(op) if (b >> i) & 1) for b in range(1024)
    ]
    assert all(changed[changed[b]] == b for b in range(1024))
    # Every collection of classes of size four is also tested against
    # the independent face construction.
    blocks = {sum(1 << rep(t) for t in points if a <= t) for a in face(3)}
    assert len(blocks) == 15
    assert blocks == {b for b, r in enumerate(ranks) if b.bit_count() == 4 and r < 4}
    a = next(b for b in blocks if b == sum(1 << rep(t) for t in points if {0, 2} <= t))
    assert (ranks[a], ranks[changed[a]]) == (3, 4)
    return reps, ranks, changed


def all_subsets():
    reps, rank, changed = reduced_rank_table()
    full = 1023
    # One bit per class for triples containing 0, one for their complements.
    num = [
        sum(4 + 3 * sign(t, 3) for i, t in enumerate(reps) if (b >> i) & 1)
        for b in range(1024)
    ]
    opposite = [8 * b.bit_count() - v for b, v in enumerate(num)]
    proj, meet, gap = Counter(), Counter(), Counter()
    for u in range(1024):
        for v in range(1024):
            k = u.bit_count() + v.bit_count()
            a = u | v
            b = full ^ (u & v)
            h = 5 - rank[b]
            if rank[a] != rank[changed[a]]:
                proj[k] += 1
            if rank[b] != rank[changed[b]]:
                meet[k] += 1
            g = num[u] + opposite[v] - 16 * h
            assert g >= 0 and (g == 0) == (k in (0, 20))
            gap[g] += 1
    assert gap.total() == 1 << 20
    assert min(proj) == 4 and min(meet) == 8
    assert proj == {20 - k: n for k, n in meet.items()}
    return {
        "subsets": gap.total(),
        "projection_changed": dict(proj),
        "intersection_changed": dict(meet),
        "gap_numerators": dict(gap),
    }


def run():
    out = {}
    for m in (3, 4, 5):
        points = labels(m)
        r = check_eigenvalues(m, points, *((4, 3) if m == 3 else (2**m, 1)))
        r.update(check_matchings(m))
        if m <= 4:
            pts, p, price = projection(m)
            assert points == pts
            # Test projection of all stars under the prescribed permutation.
            changed = 0
            for a in face(m):
                ix = [points.index(toggle(t, m)) for t in points if a <= t]
                changed += int(p.extract(ix, ix).det() != 0)
            assert changed > 0
            r.update(projector_price=price, lost_projection_blocks=changed)
        out[m] = r
    return {
        "examples": out,
        "six_labels": all_subsets(),
        "denominators": [
            lcm(*((m + 1) * comb(m, j) for j in range(m + 1))) for m in range(1, 33)
        ],
    }
