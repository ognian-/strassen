"""Degree palettes and a universal tail test at fixed price n-33 for n=572."""

from collections import Counter, defaultdict


def palettes(b):
    def sums(lo, n, slack, seq=()):
        if not n:
            if not slack:
                yield seq
            return
        for step in range(slack // n + 1):
            t = lo + step
            if t <= 65:
                yield from sums(t + 1, n - 1, slack - step * n, seq + (t,))

    def degrees(z, u, v, k, seq=()):
        if z + u + v == 0:
            for a in sums(34, 22, k):
                yield seq, a
        if z:
            yield from degrees(z - 1, u, v, k, seq + (0,))
        if u and k >= z:
            yield from degrees(z, u - 1, v, k - z, seq + (1,))
        if v and k >= 2 * z + u:
            yield from degrees(z, u, v - 1, k - 2 * z - u, seq + (2,))

    yield from degrees(11 - b, 2 * b, 22 - b, 11 - b * b)


def arrange(gaps, marks):
    """Return one internal footprint avoiding marks, or None if impossible."""
    width = [g + 1 for g in gaps]
    failed = set()
    bad = marks | (marks << 1)

    def dfs(p, avail, taken):
        if not avail:
            return taken
        if avail in failed:
            return None
        opts = avail
        while opts:
            bit = opts & -opts
            opts -= bit
            x = p + width[bit.bit_length() - 1]
            if bit == avail:
                return taken
            if not (bad >> x) & 1:
                result = dfs(x, avail ^ bit, taken | (3 << (x - 1)))
                if result is not None:
                    return result
        failed.add(avail)
        return None

    return dfs(0, (1 << len(width)) - 1, 0)


def plausible(points, gaps, seam):
    """Relax to two pieces of the core when at least two long bins occur."""
    a = sorted(points)

    def good(lo, hi):
        for j in range(lo + 1, hi):
            if a[j] - a[j - 1] in gaps or (j > lo + 1 and a[j] - a[j - 2] < 34):
                return False
        return True

    if good(0, len(a)):
        return True
    return seam and any(good(0, i) and good(i, len(a)) for i in range(1, len(a)))


def check(gaps, seam):
    H = sum(gaps) + len(gaps)
    count = 0
    depth = 0

    def go(points, marks, available):
        nonlocal count, depth
        count += 1
        depth = max(depth, len(points))
        witness = arrange(gaps, marks)
        if witness is None:
            return points
        hits = witness & available
        while hits:
            bit = hits & -hits
            hits -= bit
            available ^= bit
            trial = points + (bit.bit_length() - 1,)
            if plausible(trial, gaps, seam):
                result = go(trial, marks | bit, available)
                if result:
                    return result
        return None

    missed = go((), 0, (1 << (H - 1)) - 2)
    return missed, count, depth


def degree_test(b):
    layouts = defaultdict(set)
    by_degree = Counter()
    for seq, a in palettes(b):
        singles, ends, interior = (
            [j for j, t in enumerate(seq, 1) if t == k] for k in range(3)
        )
        assert sum(a) == sum(ends) + 2 * sum(interior)
        assert sum(ends[-2:]) < 34
        if b == 3:
            assert a[-1] <= 57 and set(range(34, 54)) <= set(a)
        layouts[tuple(singles)].add(seq)
        by_degree[seq] += 1
    return by_degree, layouts


def example():
    from itertools import chain, combinations, permutations

    from ..fiftyfive.halfprice import EXPLICIT, placements

    # The earlier four paths. At 540 leave one blank after the long paths.
    for core in permutations(EXPLICIT[32]):
        bins, L = placements(core)
        A = set(chain.from_iterable(bins))
        n = 540
        half = n // 2
        w = tuple(i for i in range(1, 33) if i not in set(chain.from_iterable(core)))
        L += 1
        assert L + sum(w) + len(w) == n
        marks = {u + half - L for u in A if 0 <= u + half - L < n - L}
        unavoidable = sum(u + half in A for u in A) + len(marks & {0, n - L - 1})
        if unavoidable > 1:
            continue
        target = sum(1 << j for j in marks)
        f = arrange(w, target)
        if f is None or f == arrange(w, 0):
            continue
        for perm in permutations(w):
            Y, _ = placements([[s] for s in perm], L)
            U = set(chain.from_iterable(Y))
            if sum(1 << (u - L) for u in U - {L, n - 1}) == f:
                X = A | U
                vals = [v - u for s in bins + Y for u, v in combinations(s, 2)]
                assert len(set(vals)) == len(vals)
                assert sum(u + half in X for u in X) == unavoidable
                return {
                    "paths": core,
                    "short": perm,
                    "marks": sorted(marks),
                    "charge": unavoidable,
                }
    raise AssertionError("no packed control")


def run(times, inputs):
    result = []
    assert arrange((1, 2), 1 << 2) is None
    for b in (1, 2, 3):
        degrees, L = degree_test(b)
        results = []
        for gaps in sorted(L):
            obstruction, count, depth = check(gaps, b > 1)
            assert obstruction is None
            results.append([gaps, len(L[gaps]), count, depth])
        result.append(
            {
                "paths": b,
                "degrees": len(degrees),
                "pairs": sum(degrees.values()),
                "inventories": results,
                "visits": sum(x[2] for x in results),
            }
        )
    return {"test": result, "control": example()}
