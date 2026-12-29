"""Common fold charts of ordered collisions, specialization chains and integral lifts."""

from collections import Counter
from itertools import combinations, pairwise, permutations, product
from math import comb, gcd, lcm, prod

from . import folded, release


def subsets(s):
    t = s
    while t:
        yield t
        t = (t - 1) & s
    yield 0


def moving_partition(x):
    """Bit m denotes the distinguished site. x lists its value first."""
    return tuple(
        sorted(
            sum(1 << j for j, y in enumerate((*x[1:], x[0])) if y == a) for a in set(x)
        )
    )


def ordered(blocks, order):
    o = 1 << len(order)
    missing = 0
    for b in blocks:
        if not b & o:
            missing |= next(1 << i for i in order if b >> i & 1)
    return o - 1 - missing


def marks(blocks, m, which="minimal"):
    o = 1 << m
    z = [b for b in blocks if not b & o]
    if which == "ordered":
        return set(subsets(ordered(blocks, range(m))))
    if which == "naive":
        return set(subsets(o - 1 - sum(b for b in z if b.bit_count() == 1)))
    if which == "common":
        return set(subsets(o - 1 - sum(z)))
    assert which == "minimal"
    return {s for s in range(o) if all(b & ~s for b in z)}


def numbers(blocks, m):
    root = 1 << m
    a = next(b for b in blocks if b & root)
    t = [b.bit_count() for b in blocks if not b & root]
    return (
        2 ** (a.bit_count() - 1),
        2 ** (m - len(t)),
        2 ** (a.bit_count() - 1) * prod(2**j - 1 for j in t),
        2 ** (m - t.count(1)),
    )


def transfer(cube, remove, v):
    """Pull back a function by simultaneous removal of the indicated marks."""
    return {s: v[s & ~remove] for s in cube}


def projection(cube, m, selectors):
    v = {s: (s + 1) ** (m + 1) - 2 * s for s in cube}
    out = v.copy()
    for b in folded.bits(selectors):
        z = transfer(cube, b, out)
        assert transfer(cube, b, z) == z
        out = {s: out[s] - z[s] for s in cube}
    for s in cube:
        val = sum((-1) ** a.bit_count() * v[s & ~a] for a in subsets(selectors))
        assert val == out[s]
        # Independent reconstruction in the simultaneous eigenbasis.
        val = sum(
            sum((-1) ** ((j ^ i).bit_count()) * v[i] for i in subsets(j))
            for j in subsets(s)
            if (j & selectors) == selectors
        )
        assert out[s] == val
    return sum((s & selectors) == selectors for s in cube)


def incidence(m):
    F = (1 << m) - 1
    simple = []
    for blocks in folded.partitions(m + 1):
        charts = [
            marks(blocks, m, k) for k in ("common", "ordered", "minimal", "naive")
        ]
        assert tuple(map(len, charts)) == numbers(blocks, m)
        assert all(u <= v for u, v in pairwise(charts))
        union = set()
        common = charts[-1]
        for p in permutations(range(m)):
            X = set(subsets(ordered(blocks, p)))
            union.update(X)
            common = common & X
        assert common == charts[0] and union == charts[2]
        diag = int(len(blocks) == 1)
        assert [int(F in v) for v in charts[:3]] == [diag] * 3
        assert projection(union, m, F) == diag
        lost = projection(union, m, F ^ 1)
        simple.append((*map(len, charts), int(F in charts[3]), lost))
    return [m, len(simple), *map(sum, zip(*simple, strict=True))]


def refinement(a, b):
    return all(any(not x & ~y for y in b) for x in a)


def specialize(m):
    """Order chains with the first vertex carrying the coefficient."""
    P = list(folded.partitions(m + 1))
    top = ((1 << (m + 1)) - 1,)
    assert top in P
    after = {a: [b for b in P if len(a) > len(b) and refinement(a, b)] for a in P}
    F = (1 << m) - 1
    stats = []
    for kind in ("ordered", "minimal", "naive"):
        M = {a: marks(a, m, kind) for a in P}
        assert all(M[a] <= M[b] for a in P for b in after[a])

        def chains(start):
            yield (start,)
            for b in after[start]:
                for tail in chains(b):
                    yield (start,) + tail

        allchains = [p for a in P for p in chains(a)]

        def boundary(p):
            if len(p) == 1:
                return {}
            return {p[:i] + p[i + 1 :]: (-1) ** i for i in range(len(p))}

        def cone(p):
            if p[-1] == top:
                return {}
            return {p + (top,): (-1) ** len(p)}

        def add(A, B):
            out = Counter()
            for a, x in A.items():
                for b, y in B(a).items():
                    out[b] += x * y
            return out

        counts = [0] * (m + 1)
        high = counts.copy()
        for p in allchains:
            k = len(p) - 1
            counts[k] += len(M[p[0]])
            high[k] += int(F in M[p[0]])
            assert all(M[p[0]] <= M[q[0]] for q in boundary(p))
            assert not any(add(boundary(p), boundary).values())
            z = add(boundary(p), cone)
            z.update(add(cone(p), boundary))
            if k == 0:
                z[(top,)] += 1
            z[p] -= 1
            assert not any(z.values())
        assert sum((-1) ** i * v for i, v in enumerate(counts)) == 1 << m
        assert sum((-1) ** i * v for i, v in enumerate(high)) == 1
        if kind != "naive":
            assert high == [1] + [0] * m
        stats.append([kind, counts, high])
    return stats


def egf(m, q):
    # Fixed x0, assign each leg one of q values by multinomial expansion.
    r = []
    for f in (
        lambda j: 1,
        lambda j: 1 if not j else 2 ** (j - 1),
        lambda j: max(1, 2**j - 1),
        lambda j: 1 if j == 1 else 2**j,
    ):
        z = [2**i for i in range(m + 1)]
        for _ in range(q - 1):
            z = [
                sum(comb(i, j) * z[i - j] * f(j) for j in range(i + 1))
                for i in range(m + 1)
            ]
        r.append(z[m])
    return r


def catalogue(q, m):
    counts = Counter()
    for y in product(range(q), repeat=m):
        b = moving_partition((0, *y))
        counts[b] += 1
    raw = [
        sum(k * v for k, v in zip(row, counts.values(), strict=True))
        for row in zip(*(numbers(p, m) for p in counts), strict=True)
    ]
    assert raw == egf(m, q)
    return [q, m, *raw]


def trace_direct(p, tau):
    m = len(p)
    q = len(tau)
    numbers = [0, 0, 0, 0]
    for x in product(range(q), repeat=m + 1):
        if tau[x[0]] != x[0] or any(tau[x[i + 1]] != x[j + 1] for i, j in enumerate(p)):
            continue
        b = moving_partition(x)
        for i, k in enumerate(("common", "minimal", "naive")):
            numbers[i] += sum(release.moved(s, p) == s for s in marks(b, m, k))
        numbers[3] += ((1 << m) - 1) in marks(b, m)
    return numbers


def trace_cycles(p, tau):
    lengths = [b.bit_count() for b in release.loops(tau)]
    legs = [b.bit_count() for b in release.loops(p)]
    fixes = lengths.count(1)
    out = [0, 0, 0, 0]
    if fixes:
        root = lengths.index(1)
        for a in product(
            *([i for i, L in enumerate(lengths) if c % L == 0] for c in legs)
        ):
            h = Counter(a)
            scale = fixes * prod(lengths[j] for j in a) * 2 ** h.pop(root, 0)
            out[0] += scale
            out[1] += scale * prod((1 << v) - 1 for v in h.values())
            out[2] += scale * prod(
                1
                if sum(legs[i] for i, b in enumerate(a) if b == j) == lengths[j]
                else 1 << v
                for j, v in h.items()
            )
        out[3] = fixes
    return out


def failure(m):
    allp = list(permutations(range(m)))
    D = {
        (i, j): moving_partition((0, *(1 if u in (i, j) else 0 for u in range(m))))
        for i, j in combinations(range(m), 2)
    }
    bad = 0
    for p in allp:
        witness = [a for (i, j), a in D.items() if p[i] > p[j]]
        if not witness:
            continue
        b = witness[0]
        target = tuple(sorted(release.moved(z, p + (m,)) for z in b))
        assert release.moved(ordered(b, range(m)), p) != ordered(target, range(m))
        assert {release.moved(z, p) for z in marks(b, m)} == marks(target, m)
        bad += 1
    return bad


def cell_gcd(cells, k):
    """Sizes grouped by the set of copies allowing that element as first.

    Zero denotes an uncovered copy. Otherwise compute the gcd of stabilizer
    orbit sizes by an integer weighted-cover recurrence.
    """
    full = (1 << k) - 1
    best = {0: 1}
    for subset, size in enumerate(cells):
        if subset and size:
            for a, x in list(best.items()):
                b = a | subset
                best[b] = gcd(best.get(b, 0), x * size)
    return best.get(full, 0)


def occupancies(s, n):
    if n == 1:
        yield (s,)
    else:
        for i in range(s + 1):
            for tail in occupancies(s - i, n - 1):
                yield (i, *tail)


def demand(s, k):
    # There is no prescribed bound on the number of copies in the theorem.
    ans = 1
    panels = 0
    for a in occupancies(s, 1 << k):
        g = cell_gcd(a, k)
        if g:
            ans = lcm(ans, g)
            panels += 1
    return panels, ans


def exponent(s, k, p):
    r = min(k, s // p)
    if not r:
        return 0
    e = 1
    while r * p ** (e + 1) <= s:
        e += 1
    return r * e + (s - r * p**e) // (p**e * (p - 1))


def multiplier(s, k):
    return prod(
        p ** exponent(s, k, p)
        for p in range(2, s + 1)
        if all(p % j for j in range(2, p))
    )


def prices():
    tab = []
    for s in range(1, 13):
        vals = [multiplier(s, j) for j in range(1, s + 1)]
        assert vals[0] == lcm(*range(1, s + 1))
        assert all(not b % a for a, b in pairwise(vals))
        tests = []
        for k in range(1, min(4 if s <= 5 else 3 if s <= 9 else 2, s) + 1):
            n, cost = demand(s, k)
            assert cost == vals[k - 1]
            tests.append(n)
        tab.append([s, vals, tests])
    assert tab[5][1][:2] == [60, 360]
    return tab


def run():
    trace = []
    for m in range(1, 5):
        for p in permutations(range(m)):
            for tau in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
                a = trace_direct(p, tau)
                assert a == trace_cycles(p, tau)
                trace.append(a)
    special = []
    p = (1, 2, 0, 3)
    for tau in ((0, 1, 2), (0, 2, 1), (1, 2, 0), (0, 2, 3, 1)):
        a = trace_cycles(p, tau)
        assert a == trace_direct(p, tau)
        special.append([tau, a])
    assert numbers(moving_partition((0, 1, 1)), 2) == (1, 2, 3, 4)
    return {
        "three_points": [[t, numbers(t, 2)] for t in folded.partitions(3)],
        "incidence_format": "moving, partitions, common, ordered, minimal, naive, naive full supports, minimal skip first",
        "incidence": [incidence(m) for m in range(1, 6)],
        "refinement_chains": {str(m): specialize(m) for m in range(2, 5)},
        "bad_permutations": [failure(m) for m in range(1, 7)],
        "counts_fixed_x0": [catalogue(q, m) for q in (2, 3) for m in range(1, 7)],
        "trace_checks": len(trace),
        "three_cycle_fixed": [list(p), special],
        "prices": prices(),
    }
